import json, os, subprocess, sys
r = json.load(open("jobs/request.json"))
out = os.path.join("output", r["id"]); os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, "log.txt"), "w")
def L(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)
for u in r.get("probe", []):
    p = subprocess.run(["yt-dlp", "-s", "--no-warnings", "-f", "b", u], capture_output=True, text=True, timeout=120)
    last = (p.stdout + p.stderr).strip().splitlines()
    msg = [x for x in last if x.startswith("ERROR")]
    L("PROBE", u, "->", "OK (can download)" if p.returncode == 0 else (msg[-1][:220] if msg else "FAILED"))
if r.get("download_only") and r.get("url"):
    cmd = ["yt-dlp", "-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4", "-o", os.path.join(out, "video.%(ext)s")]
    if r.get("section"):
        cmd += ["--download-sections", "*" + r["section"]]
    d = subprocess.run(cmd + [r["url"]], capture_output=True, text=True)
    L("DOWNLOAD exit", d.returncode); L((d.stdout + d.stderr)[-800:])
    vid = os.path.join(out, "video.mp4")
    if os.path.exists(vid) and os.path.getsize(vid) > 90 * 1024 * 1024:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-c", "copy", "-map", "0", "-f", "segment",
                        "-segment_time", str(r.get("part_seconds", 600)), "-reset_timestamps", "1",
                        os.path.join(out, "part_%03d.mp4")])
        os.remove(vid); L("split into parts")
elif r.get("url"):
    json.dump(r["segments"], open("segments.json", "w"))
    env = dict(os.environ, CLIP_SECTION=r.get("section", ""), CLIP_LIVE_SECONDS=str(r.get("live_seconds", "")))
    src = os.path.join(out, "source.mp4")
    d = subprocess.run(["python3", "-c", "import sys; sys.path.insert(0,'tools'); import clipper, shutil, os; p=clipper.get_source(sys.argv[1], sys.argv[2]); print(p)", r["url"], out], env=env, capture_output=True, text=True)
    L("DOWNLOAD exit", d.returncode); L((d.stdout + d.stderr)[-1200:])
    p = subprocess.run(["python3", "tools/clipper.py", src if os.path.exists(src) else r["url"], "segments.json", out], env=env, capture_output=True, text=True)
    L("JOB exit", p.returncode); L((p.stdout + p.stderr)[-1500:])
