"""Free narration on GitHub Actions with Qwen3-TTS (the open-source engine Voicebox uses).
jobs/tts.json:
{"id":"vo1", "speaker":"Ryan", "language":"English",
 "model":"Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", "instruct":"",
 "lines":["First line.", "Second line."]}
Output: output/<id>/line_01.wav ... plus words.json (word timings for captions) and log.txt
"""
import json, os, time, traceback
import numpy as np, soundfile as sf

r = json.load(open("jobs/tts.json"))
out = os.path.join("output", r["id"]); os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, "log.txt"), "w")
def L(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)

try:
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    name = r.get("model", "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice")
    model = Qwen3TTSModel.from_pretrained(name, device_map="cpu", dtype=torch.float32)
    L("MODEL", name, "loaded in", round(time.time() - t0), "s")
    try:
        L("SPEAKERS", model.model.get_supported_speakers())
    except Exception:
        pass
    total = 0.0
    # optional "variants": several voices/models in one job (voice tests). Files: v<k>_line_XX.wav
    variants = r.get("variants") or [None]
    models = {name: model}; del model
    for k, v in enumerate(variants, 1):
      try:
            v = v or {}
            mname = v.get("model", name)
            if mname not in models:
                t2 = time.time()
                for _k in [x for x in models if x != mname]:
                    del models[_k]
                    import shutil  # free disk too: the runner has little space for several big models
                    shutil.rmtree(os.path.expanduser('~/.cache/huggingface/hub/models--' + _k.replace('/', '--')), ignore_errors=True)
                import gc; gc.collect()
                models[mname] = Qwen3TTSModel.from_pretrained(mname, device_map="cpu", dtype=torch.float32)
                L("MODEL", mname, "loaded in", round(time.time() - t2), "s")
            mdl = models[mname]
            prefix = f"v{k}_" if r.get("variants") else ""
            for i, text in enumerate(v.get("lines", r["lines"]), 1):
                t1 = time.time()
                lang = v.get("language", r.get("language", "English"))
                ins = v.get("instruct", r.get("instruct", ""))
                if v.get("design"):
                    wavs, sr = mdl.generate_voice_design(text=text, language=lang, instruct=v["design"])
                else:
                    kw = dict(text=text, speaker=v.get("speaker", r.get("speaker", "Ryan")), language=lang)
                    if ins:
                        kw["instruct"] = ins
                    wavs, sr = mdl.generate_custom_voice(**kw)
                wav = np.asarray(wavs[0], dtype=np.float32)
                sf.write(os.path.join(out, f"{prefix}line_{i:02d}.wav"), wav, sr)
                total += len(wav) / sr
                L(f"{prefix}line {i}: {len(wav)/sr:.1f}s audio in {time.time()-t1:.0f}s")
      except Exception:
        L('VARIANT FAILED', k); L(traceback.format_exc()[-1500:])
    L("TOTAL audio", round(total, 1), "s; time", round(time.time() - t0), "s")
except Exception:
    L("TTS FAILED"); L(traceback.format_exc()[-2500:])

try:  # word timings for captions ("whisper": "none" skips)
    if r.get("whisper") == "none":
        raise SystemExit
    from faster_whisper import WhisperModel
    m = WhisperModel(r.get("whisper", "small.en"), device="cpu", compute_type="int8")
    words = {}
    for f in sorted(x for x in os.listdir(out) if x.endswith(".wav")):
        segs, _ = m.transcribe(os.path.join(out, f), word_timestamps=True)
        words[f] = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
    json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=1)
    L("WORDS done")
except SystemExit:
    L("WORDS skipped")
except Exception:
    L("WORDS FAILED"); L(traceback.format_exc()[-1500:])

# robust save: commit + push this job's output with retries (GitHub sometimes answers 503)
try:
    import subprocess, time as _t
    if os.environ.get("GITHUB_ACTIONS"):
        subprocess.run(["git", "config", "user.name", "voice-bot"]); subprocess.run(["git", "config", "user.email", "bot@users.noreply.github.com"])
        subprocess.run(["git", "add", out]); subprocess.run(["git", "commit", "-q", "-m", "voice output " + r["id"]])
        for k in range(30):
            subprocess.run(["git", "fetch", "-q", "--depth", "20", "origin", "main"])
            if subprocess.run(["git", "rebase", "-q", "origin/main"]).returncode == 0 and subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0:
                break
            subprocess.run(["git", "rebase", "--abort"]); _t.sleep(15)
except Exception:
    pass
