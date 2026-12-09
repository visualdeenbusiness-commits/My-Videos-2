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
    for i, text in enumerate(r["lines"], 1):
        t1 = time.time()
        kw = dict(text=text, speaker=r.get("speaker", "Ryan"), language=r.get("language", "English"))
        if r.get("instruct"):
            kw["instruct"] = r["instruct"]
        wavs, sr = model.generate_custom_voice(**kw)
        wav = np.asarray(wavs[0], dtype=np.float32)
        sf.write(os.path.join(out, f"line_{i:02d}.wav"), wav, sr)
        total += len(wav) / sr
        L(f"line {i}: {len(wav)/sr:.1f}s audio in {time.time()-t1:.0f}s")
    L("TOTAL audio", round(total, 1), "s; time", round(time.time() - t0), "s")
except Exception:
    L("TTS FAILED"); L(traceback.format_exc()[-2500:])

try:  # word timings for captions
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    words = {}
    for f in sorted(x for x in os.listdir(out) if x.endswith(".wav")):
        segs, _ = m.transcribe(os.path.join(out, f), word_timestamps=True)
        words[f] = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
    json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=1)
    L("WORDS done")
except Exception:
    L("WORDS FAILED"); L(traceback.format_exc()[-1500:])
