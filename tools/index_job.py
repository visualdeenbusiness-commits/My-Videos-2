"""Index archive films for footage matching: frames every 2 s -> CLIP embeddings + small thumbnails + cut times.
jobs/index.json: {"id": "x", "items": [{"name": "a", "url": "https://archive.org/download/ID/FILE.mp4"}]}
Output: output/<id>/<name>.npz (t, emb float16, thumbs jpeg bytes, cuts) and log.txt"""
import json, os, subprocess, glob, io, traceback, re
import numpy as np, torch, open_clip
from PIL import Image
r = json.load(open("jobs/index.json")); out = os.path.join("output", r["id"]); os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, "log.txt"), "w")
def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
torch.set_num_threads(os.cpu_count() or 4)
model, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k"); model.eval()
STEP = float(r.get("step", 2.0))
for it in r["items"]:
    try:
        src = "/tmp/src.mp4"
        if os.path.exists(src): os.remove(src)
        d = subprocess.run(["curl", "-sSL", "--retry", "3", "-o", src, it["url"]], capture_output=True, text=True)
        if d.returncode or not os.path.exists(src): L("DLFAIL", it["name"], d.stderr[-300:]); continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip() or 0)
        fd = "/tmp/fr"; subprocess.run(["rm", "-rf", fd]); os.makedirs(fd)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"fps=1/{STEP},scale=224:168", "-q:v", "4", f"{fd}/f_%05d.jpg"])
        fs = sorted(glob.glob(f"{fd}/*.jpg")); ts = np.array([STEP / 2 + i * STEP for i in range(len(fs))], np.float32)
        embs, thumbs = [], []
        for k in range(0, len(fs), 64):
            ims = [Image.open(f).convert("RGB") for f in fs[k:k + 64]]
            with torch.no_grad():
                e = model.encode_image(torch.stack([pre(im) for im in ims])); e = e / e.norm(dim=-1, keepdim=True)
            embs.append(e.numpy().astype(np.float16))
            for im in ims:
                b = io.BytesIO(); im.resize((160, 120)).save(b, "JPEG", quality=60); thumbs.append(np.frombuffer(b.getvalue(), np.uint8))
        sc = subprocess.run(["ffmpeg", "-i", src, "-vf", "scale=160:-2,select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        cuts = np.array([float(x) for x in re.findall(r"pts_time:([\d.]+)", sc)], np.float32)
        tb = np.empty(len(thumbs), object); tb[:] = thumbs
        np.savez_compressed(os.path.join(out, it["name"] + ".npz"), t=ts, emb=np.concatenate(embs) if embs else np.zeros((0, 512), np.float16), thumbs=tb, cuts=cuts, dur=np.float32(dur))
        L("OK", it["name"], round(dur), "s", len(fs), "frames", len(cuts), "cuts")
    except Exception:
        L("FAIL", it["name"], traceback.format_exc()[-600:])
L("DONE")
