#!/usr/bin/env python3
"""Free reel maker: long 16:9 video -> 9:16 reels (title on top, video in the middle, captions below).
Usage:
  python clipper.py SOURCE segments.json OUTDIR
SOURCE = YouTube/Kick link or a video file path.
segments.json = [{"title":"THE IFRIT","start":"0:00","end":"1:34"}, ...]
"""
import json, os, subprocess, sys, shutil, re

W, H = 1080, 1920
FONT = os.environ.get("CLIP_FONT", "Poppins")
VIDEO_H = 608  # 16:9 at 1080 wide


def secs(t):
    if isinstance(t, (int, float)):
        return float(t)
    p = [float(x) for x in str(t).split(":")]
    s = 0
    for x in p:
        s = s * 60 + x
    return s


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def get_source(src, workdir):
    if os.path.exists(src):
        return src
    out = os.path.join(workdir, "source.mp4")
    cmd = ["yt-dlp", "-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4", "-o", out]
    if os.environ.get("CLIP_LIVE_SECONDS"):
        cmd += ["--downloader", "ffmpeg", "--downloader-args", "ffmpeg:-t " + os.environ["CLIP_LIVE_SECONDS"]]
    elif os.environ.get("CLIP_SECTION"):
        cmd += ["--download-sections", "*" + os.environ["CLIP_SECTION"], "--force-keyframes-at-cuts"]
    subprocess.run(cmd + [src], check=True)
    return out


def transcribe(path, fake=False):
    """returns list of (word, start, end) relative to the clip file"""
    if fake:
        return [(w, i * 0.4, i * 0.4 + 0.35) for i, w in enumerate(
            "This is a test caption showing how the words appear below the video in groups".split())]
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("CLIP_MODEL", "small.en"), device="auto", compute_type="int8")
    segs, _ = model.transcribe(path, word_timestamps=True, vad_filter=True)
    words = []
    for s in segs:
        for w in s.words:
            words.append((w.word.strip(), w.start, w.end))
    return [(censor(w), a, b) for (w, a, b) in words]


def censor(w):
    import re
    return re.sub(r"(?i)(f)u(c)k", r"\1**\2k", re.sub(r"(?i)(s)h(i)t", r"\1**\2t", re.sub(r"(?i)(b)it(c)h", r"\1**\2h",
           re.sub(r"(?i)(a)ss", r"\1**", w))))


def build_ass(words, title, dur, path, group=3):
    esc = lambda s: s.replace("{", "(").replace("}", ")")
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Title,{FONT},70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,0,0,8,70,70,0,1",
        f"Style: Cap,{FONT},76,&H0000E0FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,8,60,60,0,1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
    ]
    top_y = (H - VIDEO_H) // 2
    # title sits in the space above the video
    lines.append(f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Title,,0,0,0,,{{\\an5\\pos({W//2},{top_y//2})}}{esc(title.upper())}")
    cap_y = top_y + VIDEO_H + 150
    chunks = [words[i:i + group] for i in range(0, len(words), group)]
    for k, ch in enumerate(chunks):
        st = ch[0][1]
        en = chunks[k + 1][0][1] if k + 1 < len(chunks) else ch[-1][2] + 0.4
        en = min(en, st + 2.5)
        txt = " ".join(esc(w[0]) for w in ch).upper()
        lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{{\\an8\\pos({W//2},{cap_y})}}{txt}")
    open(path, "w", encoding="utf-8").write("\n".join(lines))


YEL = "&H0000E6FF&"; WHT = "&H00FFFFFF&"
EMPH = {"rip", "hell", "reverse", "please", "up", "highs", "no", "down", "bro"}
BOX_Y, BOX_H = 870, 540


def smooth(keys, t):
    """keys: [(t, cx, cy, z)] -> smoothstep interpolation"""
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1:
            p = (t - t0) / (t1 - t0); p = p * p * (3 - 2 * p)
            return tuple(x + (y - x) * p for x, y in zip(a, b))
    return keys[-1][1:]


def camera_pass(raw, out, keys, work):
    import cv2, numpy as np
    cap = cv2.VideoCapture(raw)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    SW = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); SH = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    WH = SH * 486 / 720  # screen part only (facecam sits below this line)
    ww = WH * 1080 / BOX_H
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"1080x{BOX_H}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        cx, cy, z = smooth(keys, i / fps)
        w = ww / z; h = WH / z
        x = min(max(cx - w / 2, 0), SW - w); y = min(max(cy - h / 2, 0), WH - h)
        sc = 1080 / w
        M = np.float32([[sc, 0, -x * sc], [0, sc, -y * sc]])
        pr.stdin.write(cv2.warpAffine(fr, M, (1080, BOX_H), flags=cv2.INTER_CUBIC).tobytes())
        i += 1
    pr.stdin.close(); pr.wait()


def build_ass_ref(words, seg, dur, path):
    FM, FB, FK = "PJS Medium", "PJS Bold", "PJS Black"
    l1 = seg.get("hook1", ""); l2 = seg.get("hook2", ""); hl = seg.get("hl", "")
    IM, IB = "Inter Display Medium", "Inter Display ExtraBold"
    def paint(t, back):
        if hl and hl in t:
            x, y = t.split(hl, 1)
            return x + "{\\c" + YEL + "\\fn" + IB + "}" + hl + "{\\c" + WHT + "\\fn" + back + "}" + y
        return t
    l1, l2 = paint(l1, IM), paint(l2, IB)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Hook,{FM},58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1",
        f"Style: Cap,{FM},90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
    ]
    lines.append(f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Hook,,0,0,0,,{{\\an5\\pos({W//2},150)\\fn{IM}\\fs84\\fsp-1.5}}{l1}")
    lines.append(f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Hook,,0,0,0,,{{\\an5\\pos({W//2},246)\\fn{IB}\\fs118\\fsp-3.5}}{l2}")
    clean = lambda w: re.sub(r"[,.;:!?\"]+$", "", w.replace("{", "(").replace("}", ")"))
    # phrases: up to 3 words, break on pauses / sentence ends
    ph, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        gap = (words[k + 1][1] - w[2]) if k + 1 < len(words) else 9
        if len(cur) >= 3 or gap > 0.35 or re.search(r"[.?!]$", w[0]):
            ph.append(cur); cur = []
    if cur: ph.append(cur)
    cy = 1500
    for k, g in enumerate(ph):
        st = g[0][1]
        en = ph[k + 1][0][1] if k + 1 < len(ph) else g[-1][2] + 0.4
        en = min(en, g[-1][2] + 0.6)
        done = False; parts = []
        for w in g:
            t = clean(w[0])
            emph = (not done) and (re.search(r"\d", t) or t.lower() in EMPH)
            if emph:
                done = True
                parts.append(f"{{\\fn{FK}\\fs156}}{t}{{\\fn{FM}\\fs90}}")
            else:
                parts.append(t)
        txt = " ".join(parts)
        lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{{\\an5\\pos({W//2},{cy})\\fad(60,0)\\fscx92\\fscy92\\t(0,140,\\fscx100\\fscy100)}}{txt}")
    open(path, "w", encoding="utf-8").write("\n".join(lines))


def camera_box(raw, out, keys, BW, BH):
    """Smooth keyframed camera over the whole frame into a BWxBH panel. keys: [t, cx, cy, zoom]; zoom 1 = full height."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(raw)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    SW = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); SH = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{BW}x{BH}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        cx, cy, z = smooth(keys, i / fps)
        h = SH / z; w = h * BW / BH
        if w > SW: w = SW; h = w * BH / BW
        x = min(max(cx - w / 2, 0), SW - w); y = min(max(cy - h / 2, 0), SH - h)
        sc = BW / w
        M = np.float32([[sc, 0, -x * sc], [0, sc, -y * sc]])
        pr.stdin.write(cv2.warpAffine(fr, M, (BW, BH), flags=cv2.INTER_CUBIC).tobytes())
        i += 1
    pr.stdin.close(); pr.wait()


def merge_tokens(words):
    out = []
    for w in words:
        if out and re.match(r"^[,.]?\d", w[0]) and re.search(r"\d$", out[-1][0]) and w[0][0] in ",.":
            out[-1] = (out[-1][0] + w[0], out[-1][1], w[2])
        else:
            out.append(tuple(w))
    return out


def build_ass_speed(words, seg, dur, path):
    """Speed Expedia edit: TJR-style title, one 1:1 panel, captions under it; brand word in yellow."""
    FM, FK = "PJS Medium", "PJS Black"
    IM, IB = "Inter Display Medium", "Inter Display ExtraBold"
    l1 = seg.get("hook1", ""); l2 = seg.get("hook2", ""); hl = seg.get("hl", "")
    def paint(t, back):
        if hl and hl in t:
            x, y = t.split(hl, 1)
            return x + "{\\c" + YEL + "\\fn" + IB + "}" + hl + "{\\c" + WHT + "\\fn" + back + "}" + y
        return t
    f1 = seg.get("fs1", 84)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Hook,{IM},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,20,20,0,1",
        f"Style: Cap,{FM},86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
        f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Hook,,0,0,0,,{{\\an5\\pos({W//2},150)\\fn{IM}\\fs{f1}\\fsp-1.5}}{paint(l1, IM)}",
        f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Hook,,0,0,0,,{{\\an5\\pos({W//2},246)\\fn{IB}\\fs118\\fsp-3.5}}{paint(l2, IB)}",
    ]
    words = merge_tokens(words)
    # "ten thousand" -> "$10,000"
    fixed = []
    for w in words:
        if fixed and fixed[-1][0].lower().strip(",.") == "ten" and w[0].lower().startswith("thousand"):
            fixed[-1] = ("$10,000" + w[0][8:], fixed[-1][1], w[2]); continue
        if re.fullmatch(r"10,000[,.!?]?", w[0]): w = ("$" + w[0], w[1], w[2])
        if fixed and fixed[-1][0].startswith("$") and w[0].lower().startswith("dollar"):
            fixed[-1] = (fixed[-1][0], fixed[-1][1], w[2]); continue
        fixed.append(tuple(w))
    words = fixed
    emph = set(seg.get("emph", ["hong", "kong", "japan", "travel", "dreams", "winner", "packing", "congratulations"]))
    clean = lambda w: re.sub(r"[,;:!?\"]+$|\.$", "", w.replace("{", "(").replace("}", ")"))
    ph, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        gap = (words[k + 1][1] - w[2]) if k + 1 < len(words) else 9
        if len(cur) >= 3 or gap > 0.35 or re.search(r"[.?!]$", w[0]):
            ph.append(cur); cur = []
    if cur: ph.append(cur)
    cy = seg.get("cap_y", 1565)
    brand = [b.lower() for b in seg.get("brand", ["expedia"])]
    for k, g in enumerate(ph):
        st = g[0][1]
        en = ph[k + 1][0][1] if k + 1 < len(ph) else g[-1][2] + 0.4
        en = min(en, g[-1][2] + 0.6)
        done = False; parts = []
        for w in g:
            t = clean(w[0])
            low = re.sub(r"[^a-z0-9$]", "", t.lower())
            if low in brand:
                parts.append(f"{{\\fn{FK}\\fs120\\c{YEL}}}{t}{{\\fn{FM}\\fs86\\c{WHT}}}"); done = True
            elif (not done) and (re.search(r"\d", t) or low in emph):
                done = True
                parts.append(f"{{\\fn{FK}\\fs150}}{t}{{\\fn{FM}\\fs86}}")
            else:
                parts.append(t)
        lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{{\\an5\\pos({W//2},{cy})\\fad(60,0)\\fscx92\\fscy92\\t(0,140,\\fscx100\\fscy100)}}{' '.join(parts)}")
    open(path, "w", encoding="utf-8").write("\n".join(lines))


def make_reel(src, seg, out, work, fake=False):
    st, en = secs(seg["start"]), secs(seg["end"])
    dur = en - st
    raw = os.path.join(work, "cut.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-i", src, "-t", str(dur),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", raw], check=True)
    words = transcribe(raw, fake)
    ass = os.path.join(work, "cap.ass")
    fonts = os.environ.get("CLIP_FONTDIR", "/usr/share/fonts/truetype/google-fonts")
    if seg.get("style") == "speed":
        build_ass_speed(words, seg, dur, ass)
        PB = seg.get("panel", 1080); PY = 330
        cam = os.path.join(work, "cam.mp4")
        camera_box(raw, cam, [tuple(k) for k in seg["camera"]], 1080, PB)
        logo = seg.get("logo", "assets/expedia_lockup.png"); lh = seg.get("logo_h", 66); ly = seg.get("logo_y", 1760)
        fc = (f"[0:v]pad={W}:{H}:0:{PY}:color=black[bg];[2:v]scale=-1:{lh}[lg];[bg][lg]overlay=(W-w)/2:{ly}[b2];"
              f"[b2]ass={ass}:fontsdir={fonts}[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", cam, "-i", raw, "-i", logo, "-filter_complex", fc,
                        "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", out], check=True)
        return
    if seg.get("style") == "ref":
        build_ass_ref(words, seg, dur, ass)
        keys = [tuple(k) for k in seg["camera"]]
        cam = os.path.join(work, "cam.mp4")
        camera_pass(raw, cam, keys, work)
        fc = (f"[1:v]crop=iw*0.2656:ih*0.236:iw*0.0234:ih*0.735,scale=1080:540:flags=lanczos,unsharp=5:5:0.8[f];"
              f"[0:v]pad={W}:{H}:0:{BOX_Y}:color=black[bg];[bg][f]overlay=0:330,ass={ass}:fontsdir={fonts}[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", cam, "-i", raw, "-filter_complex", fc, "-map", "[v]", "-map", "1:a?",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
        return
    build_ass(words, seg["title"], dur, ass, group=3)
    top_y = (H - VIDEO_H) // 2
    vf = (f"scale={W}:{VIDEO_H}:force_original_aspect_ratio=decrease,"
          f"pad={W}:{H}:(ow-iw)/2:{top_y}:color=0x0b0b10,"
          f"ass={ass}:fontsdir={fonts}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf", vf, "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True)


def main():
    src_arg, segs_file, outdir = sys.argv[1:4]
    fake = os.environ.get("CLIP_FAKE") == "1"
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, "_work"); os.makedirs(work, exist_ok=True)
    src = get_source(src_arg, work)
    segs = json.load(open(segs_file))
    for i, seg in enumerate(segs, 1):
        name = re.sub(r"[^A-Za-z0-9]+", "_", seg["title"]).strip("_")
        out = os.path.join(outdir, f"{i:02d}_{name}.mp4")
        print("making", out, flush=True)
        make_reel(src, seg, out, work, fake)
    shutil.rmtree(work, ignore_errors=True)
    print("done")


if __name__ == "__main__":
    main()
