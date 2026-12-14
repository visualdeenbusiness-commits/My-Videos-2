import shutil
import json, os, subprocess, sys
r = json.load(open("jobs/request.json"))
out = os.path.join("output", r["id"]); os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, "log.txt"), "w")
def L(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)
if os.path.exists("/tmp/yt_cookies.txt"):
    _c = open("/tmp/yt_cookies.txt", errors="ignore").read().splitlines()
    L("COOKIES file present:", len(_c), "lines,", sum(".youtube.com" in x for x in _c), "youtube lines, header ok:", bool(_c) and _c[0].startswith("#"))
    L("COOKIE NAMES (no values):", sorted(set(x.split("\t")[5] for x in _c if x.count("\t") >= 6)))
else:
    L("COOKIES file missing (secret YT_COOKIES empty or not set)")
for u in r.get("probe", []):
    ck = ["--cookies", "/tmp/yt_cookies.txt"] if os.path.exists("/tmp/yt_cookies.txt") else []
    p = subprocess.run(["yt-dlp", "-s", "-f", "b"] + ck + [u], capture_output=True, text=True, timeout=120)
    last = (p.stdout + p.stderr).strip().splitlines()
    msg = [x for x in last if x.startswith("ERROR")]
    for w in [x for x in last if "WARNING" in x][:6]:
        L("  ", w[:300])
    L("PROBE", u, "->", "OK (can download)" if p.returncode == 0 else (msg[-1][:220] if msg else "FAILED"))
for u in r.get("list", []):
    p = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", "25", "--no-warnings", "--print",
                        "%(id)s | %(upload_date)s | %(duration)s | %(title)s", u], capture_output=True, text=True, timeout=300)
    L("LIST", u, "exit", p.returncode); L(p.stdout[-6000:]); L(p.stderr[-800:])
def download(url, out, section=None, part_seconds=None, transcribe=False):
    h = os.environ.get("DL_HEIGHT", "720")
    cmd = ["yt-dlp", "-f", f"bv*[height<={h}]+ba/b[height<={h}]/b", "--merge-output-format", "mp4", "-o", os.path.join(out, "video.%(ext)s")]
    if section:
        cmd += ["--download-sections", "*" + section]
        if os.environ.get("EXACT_CUTS"):
            cmd += ["--force-keyframes-at-cuts"]
    yt = ("youtube.com" in url) or ("youtu.be" in url)
    if yt and os.path.exists("/tmp/yt_cookies.txt"):
        cmd += ["--cookies", "/tmp/yt_cookies.txt"]
    # YouTube blocks datacenter IPs: try several player clients (PO tokens come from the bgutil service in the workflow)
    tries = [["--extractor-args", "youtube:player_client=" + c] for c in ("default", "tv", "web_safari", "mweb", "tv_embedded,web_embedded")] if yt else [[]]
    for extra in tries:
        d = subprocess.run(cmd + extra + [url], capture_output=True, text=True)
        L("DOWNLOAD", " ".join(extra), "exit", d.returncode); L((d.stdout + d.stderr)[-800:])
        if d.returncode == 0:
            break
    vid = os.path.join(out, "video.mp4")
    got = sorted(f for f in os.listdir(out) if f.startswith("video.") and not f.endswith((".part", ".ytdl")))
    src = os.path.join(out, got[0]) if got else None
    if src and src != vid:
        # Archive.org often gives .ogv/.ogg/.webm: convert to a normal H.264 MP4
        c = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                            "-movflags", "+faststart", vid], capture_output=True, text=True)
        L("CONVERT", os.path.basename(src), "-> video.mp4 exit", c.returncode, c.stderr[-400:])
        if c.returncode == 0:
            os.remove(src)
    LIMIT = 85 * 1024 * 1024  # stay under GitHub's 100 MB file limit
    if os.path.exists(vid) and os.path.getsize(vid) > LIMIT:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid],
                                   capture_output=True, text=True).stdout.strip() or 0)
        part = part_seconds
        if not part:  # pick a part length so each part is about 80 MB
            part = max(60, int(dur * (80 * 1024 * 1024) / os.path.getsize(vid))) if dur else 300
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-c", "copy", "-map", "0", "-f", "segment",
                        "-segment_time", str(part), "-reset_timestamps", "1",
                        os.path.join(out, "part_%03d.mp4")])
        os.remove(vid)
        big = [f for f in os.listdir(out) if f.startswith("part_") and os.path.getsize(os.path.join(out, f)) > 95 * 1024 * 1024]
        L(f"split into {part}s parts" + (f"; WARNING too big for GitHub: {big}" if big else ""))
    files = [f for f in sorted(os.listdir(out)) if f.endswith(".mp4")]
    L("FILES", files if files else "none")
    if transcribe:
        import json as _j
        from faster_whisper import WhisperModel
        m = WhisperModel(os.environ.get("CLIP_MODEL", "small.en"), device="cpu", compute_type="int8")
        res = []
        for f in files:
            try:
                segs, _ = m.transcribe(os.path.join(out, f), word_timestamps=True, vad_filter=True)
            except Exception as e:  # silent film / no audio track
                L("NO TRANSCRIPT", f, repr(e)); continue
            res.append({"file": f, "segments": [{"start": round(x.start, 2), "end": round(x.end, 2), "text": x.text.strip()} for x in segs]})
        _j.dump(res, open(os.path.join(out, "transcript.json"), "w"), indent=1)
        L("TRANSCRIBED", len(res), "files")
if r.get("exact"):
    os.environ["EXACT_CUTS"] = "1"
if r.get("items"):
    # several downloads in one job: [{"name":"x","url":"...","section":"0:00-1:00"}]
    for it in r["items"]:
        sub = os.path.join(out, it["name"]); os.makedirs(sub, exist_ok=True)
        L("=== ITEM", it["name"], it["url"])
        try:
            download(it["url"], sub, it.get("section"), it.get("part_seconds"), r.get("transcribe", False))
        except Exception as e:
            L("ITEM FAILED", it["name"], repr(e))
elif r.get("phone_src"):
    src = r["phone_src"]
    if not os.path.exists(src):
        L("NO PHONE FILE", src)
    elif r.get("transcribe_only"):
        import numpy as np
        from faster_whisper import WhisperModel
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "/tmp/a.raw"])
        a = np.fromfile("/tmp/a.raw", dtype=np.float32); L("AUDIO SECONDS", len(a) / 16000)
        m = WhisperModel(r.get("model", "small.en"), device="cpu", compute_type="int8")
        segs, _ = m.transcribe(a, vad_filter=True, word_timestamps=False)
        with open(os.path.join(out, "transcript.txt"), "w") as f:
            for sg in segs:
                t = int(sg.start); f.write(f"[{t//3600}:{t%3600//60:02d}:{t%60:02d}] {sg.text.strip()}\n")
        L("TRANSCRIPT DONE")
    elif r.get("frames"):
        fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"fps=1/{r.get('every', 3)},scale=640:-1", "-q:v", "5", os.path.join(fr, "f_%03d.jpg")])
        L("FRAMES", len(os.listdir(fr)))
    else:
        json.dump(r["segments"], open("segments.json", "w"))
        p = subprocess.run(["python3", "tools/clipper.py", src, "segments.json", out], capture_output=True, text=True)
        L("JOB exit", p.returncode); L((p.stdout + p.stderr)[-1500:])
elif r.get("transcribe_only"):
    import json as _j
    u = r["url"]
    i = subprocess.run(["yt-dlp", "-J", "--no-download", u], capture_output=True, text=True)
    try:
        info = _j.loads(i.stdout); L("TITLE", info.get("title"), "DURATION", info.get("duration"), "UPLOADER", info.get("uploader"))
    except Exception:
        info = {}; L("INFO FAILED", (i.stderr or "")[-400:])
    d = subprocess.run(["yt-dlp", "-f", "ba/worst", "-o", os.path.join(out, "audio.%(ext)s"), u], capture_output=True, text=True)
    L("AUDIO exit", d.returncode, (d.stderr or "")[-300:])
    aud = [f for f in os.listdir(out) if f.startswith("audio.")]
    if aud:
        ap = os.path.join(out, aud[0])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ap, "-ac", "1", "-ar", "16000", "-f", "f32le", "/tmp/a.raw"])
        import numpy as np
        from faster_whisper import WhisperModel
        a = np.fromfile("/tmp/a.raw", dtype=np.float32)
        L("AUDIO SECONDS", len(a) / 16000)
        m = WhisperModel(r.get("model", "base.en"), device="cpu", compute_type="int8")
        segs, _ = m.transcribe(a, vad_filter=True)
        with open(os.path.join(out, "transcript.txt"), "w") as f:
            for sg in segs:
                t = int(sg.start); f.write(f"[{t//3600}:{t%3600//60:02d}:{t%60:02d}] {sg.text.strip()}\n")
        os.remove(ap); L("TRANSCRIPT DONE")
elif r.get("download_only") and r.get("url"):
    os.environ["DL_HEIGHT"] = str(r.get("height", 720))
    download(r["url"], out, r.get("section"), r.get("part_seconds"), r.get("transcribe", False))
elif r.get("gdrive_folder"):
    d = subprocess.run(["gdown", "--folder", "https://drive.google.com/drive/folders/" + r["gdrive_folder"], "-O", "/tmp/gd"], capture_output=True, text=True)
    L("GDOWN exit", d.returncode); L((d.stdout + d.stderr)[-1500:])
    for root, _, fs in os.walk("/tmp/gd"):
        for f in fs:
            fp = os.path.join(root, f); L("FILE", fp, os.path.getsize(fp))
            if r.get("copy_small") and os.path.getsize(fp) < 5_000_000:
                os.makedirs(os.path.join(out, "files"), exist_ok=True); shutil.copy(fp, os.path.join(out, "files", f))
elif r.get("frames") and r.get("url"):
    os.makedirs("/tmp/src", exist_ok=True)
    d = subprocess.run(["yt-dlp", "-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4", "--download-sections", "*" + r["section"],
                        "--force-keyframes-at-cuts", "-o", "/tmp/src/f.mp4", r["url"]], capture_output=True, text=True)
    L("DOWNLOAD exit", d.returncode)
    fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/src/f.mp4", "-vf", f"fps=1/{r.get('every', 4)},scale=640:-1", "-q:v", "5", os.path.join(fr, "f_%03d.jpg")])
    L("FRAMES", len(os.listdir(fr)))
elif r.get("url"):
    json.dump(r["segments"], open("segments.json", "w"))
    env = dict(os.environ, CLIP_SECTION=r.get("section", ""), CLIP_LIVE_SECONDS=str(r.get("live_seconds", "")))
    os.makedirs("/tmp/src", exist_ok=True); src = os.path.join("/tmp/src", "source.mp4")
    d = subprocess.run(["python3", "-c", "import sys; sys.path.insert(0,'tools'); import clipper, shutil, os; p=clipper.get_source(sys.argv[1], sys.argv[2]); print(p)", r["url"], "/tmp/src"], env=env, capture_output=True, text=True)
    L("DOWNLOAD exit", d.returncode); L((d.stdout + d.stderr)[-1200:])
    p = subprocess.run(["python3", "tools/clipper.py", src if os.path.exists(src) else r["url"], "segments.json", out], env=env, capture_output=True, text=True)
    L("JOB exit", p.returncode); L((p.stdout + p.stderr)[-1500:])
