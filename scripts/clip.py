"""free-ai-clipper: long video -> ready-to-post vertical Shorts. Runs on your own computer (ffmpeg + faster-whisper), free.

Step 1  python clip.py find  <video>            -> <video>_clips/transcript.txt + candidates.md (for the AI to read)
Step 2  the AI (Claude Code / OpenCode) reads candidates.md and writes <video>_clips/picks.json:
        [{"start": 812.4, "end": 841.0, "title": "He did NOT expect that", "caption": "post caption #hashtags"}, ...]
Step 3  python clip.py make  <video>            -> <video>_clips/clip_01.mp4 ... (1080x1920, word captions, hook title)
"""
import json, os, re, subprocess, sys
import numpy as np

SR = 16000


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def audio(path):
    raw = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def workdir(video):
    d = os.path.splitext(video)[0] + "_clips"; os.makedirs(d, exist_ok=True); return d


def find(video, model="small", language=None):
    from faster_whisper import WhisperModel
    a = audio(video); d = workdir(video)
    def listen(device):
        segs, _ = WhisperModel(model, device=device, compute_type="int8").transcribe(a, language=language, word_timestamps=True, vad_filter=True)
        return [dict(w=w.word.strip(), a=round(w.start, 2), b=round(w.end, 2)) for s in segs for w in s.words if w.word.strip()]
    try:
        words = listen("auto")
    except RuntimeError:  # a GPU without the CUDA libraries: use the CPU (slower, works everywhere)
        words = listen("cpu")
    json.dump(words, open(os.path.join(d, "words.json"), "w"))
    # loud moments: 0.5 s windows clearly louder than the video's normal level
    win = SR // 2; n = len(a) // win
    rms = 20 * np.log10(np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(1)) + 1e-9)
    loud = [i * .5 for i in range(n) if rms[i] > np.percentile(rms, 92) + 2]
    # sentences with times, marked when they contain a loud moment
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.!?]$", w["w"]) or (len(cur) > 1 and w["a"] - cur[-2]["b"] > .8):
            sents.append(cur); cur = []
    if cur: sents.append(cur)
    lines = []
    for s in sents:
        a0, b0 = s[0]["a"], s[-1]["b"]; hot = any(a0 <= t <= b0 + .5 for t in loud)
        lines.append(f"[{a0:7.1f} - {b0:7.1f}]{' 🔥' if hot else '   '} {' '.join(x['w'] for x in s)}")
    open(os.path.join(d, "transcript.txt"), "w", encoding="utf-8").write("\n".join(lines))
    open(os.path.join(d, "candidates.md"), "w", encoding="utf-8").write(
        "# Pick the clips\nRead transcript.txt (🔥 = the voice got loud). Pick 3-8 moments people would SHARE: a reaction, a surprise, a fail, a hot take, "
        "a clear tip. Each 15-60 s, starting ON the moment (no warm-up), ending right after the payoff. Reject anything that needs context.\n"
        "Write picks.json: [{\"start\": s, \"end\": s, \"title\": \"hook, max 7 words\", \"caption\": \"post caption + 3 hashtags\"}]\n")
    print(f"{len(words)} words, {len(loud)} loud moments -> {d}\\transcript.txt + candidates.md")


def ass_time(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def make(video):
    d = workdir(video)
    words = json.load(open(os.path.join(d, "words.json")))
    picks = json.load(open(os.path.join(d, "picks.json"), encoding="utf-8"))
    for i, p in enumerate(picks, 1):
        s, e = float(p["start"]), float(p["end"])
        ws = [w for w in words if w["a"] >= s - .05 and w["b"] <= e + .05]
        ev = []
        for k in range(0, len(ws), 3):  # 3 words at a time, the spoken word in yellow
            grp = ws[k:k + 3]
            for j, w in enumerate(grp):
                t0 = w["a"] - s; t1 = (grp[j + 1]["a"] if j + 1 < len(grp) else w["b"]) - s
                txt = " ".join(("{\\c&H00D7FF&}" + x["w"].upper() + "{\\c&HFFFFFF&}") if x is w else x["w"].upper() for x in grp)
                ev.append(f"Dialogue: 0,{ass_time(max(t0, 0))},{ass_time(max(t1, t0 + .05))},Cap,,0,0,0,,{txt}")
        title = p.get("title", "").upper().replace(",", "\\,")
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(e - s)},Title,,0,0,0,,{title}")
        ass = os.path.join(d, f"clip_{i:02d}.ass")
        open(ass, "w", encoding="utf-8").write(
            "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
            "Style: Cap,Arial Black,78,&H00FFFFFF,&H00000000,&H64000000,1,1,6,2,2,60,60,520\n"
            "Style: Title,Arial Black,62,&H00000000,&H00FFFFFF,&H00FFFFFF,1,3,18,0,8,70,70,230\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
        out = os.path.join(d, f"clip_{i:02d}.mp4")
        assp = ass.replace("\\", "/").replace(":", "\\:")
        vf = (f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.12[bg];"
              f"[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,ass='{assp}'[v]")
        run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", f"{s:.2f}", "-t", f"{e - s:.2f}", "-i", video, "-filter_complex", vf, "-map", "[v]", "-map", "0:a?",
             "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", out])
        open(os.path.join(d, f"clip_{i:02d}_caption.txt"), "w", encoding="utf-8").write(p.get("caption", ""))
        print("made", out)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("find", "make"):
        print(__doc__); sys.exit(1)
    (find if sys.argv[1] == "find" else make)(sys.argv[2])
