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


def make_reel(src, seg, out, work, fake=False):
    st, en = secs(seg["start"]), secs(seg["end"])
    dur = en - st
    raw = os.path.join(work, "cut.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-i", src, "-t", str(dur),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", raw], check=True)
    words = transcribe(raw, fake)
    ass = os.path.join(work, "cap.ass")
    build_ass(words, seg["title"], dur, ass, group=3)
    top_y = (H - VIDEO_H) // 2
    fonts = os.environ.get("CLIP_FONTDIR", "/usr/share/fonts/truetype/google-fonts")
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
