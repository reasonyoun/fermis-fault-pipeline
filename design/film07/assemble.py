"""Design lab 07: re-cut an existing episode (same narration + captions) with Gemini film-style stills and Veo clips.
usage: python3 assemble.py EPISODE_YAML SRT AUDIO_MP4 IMG_DIR OUT.mp4
IMG_DIR holds b01.png.. (one per beat) and optional vNN.mp4 (Veo clip replacing bNN)."""
import os, re, subprocess, sys, math
import numpy as np, skia, yaml
from PIL import Image

EP, SRT, AUD, IMG, OUT = sys.argv[1:6]
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "LilitaOne-Regular.ttf")


def ts(x):
    h, m, s = x.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


subs = []
for blk in open(SRT, encoding="utf-8").read().strip().split("\n\n"):
    ln = blk.strip().split("\n")
    a, b = ln[1].split(" --> "); subs.append((ts(a), ts(b), " ".join(ln[2:])))

# caption lines with evenly spread word times
lines = []
for s, e, txt in subs:
    ws = txt.split(); n = len(ws); d = (e - s) / n
    lines.append({"s": s, "e": e, "words": [{"w": w, "s": s + i * d, "e": s + (i + 1) * d} for i, w in enumerate(ws)]})

# beat boundaries: walk beats, consume srt words
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
beats = yaml.safe_load(open(EP))["beats"]
flat = [(w["s"], w["e"], norm(w["w"])) for l in lines for w in l["words"]]
k = 0; starts = []
for bt in beats:
    nw = len([w for w in bt["say"].split() if norm(w)])
    starts.append(flat[min(k, len(flat) - 1)][0]); k += nw
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUD]).decode())
cuts = [max(0.0, s - 0.15) for s in starts]; cuts[0] = 0.0
cuts.append(dur)
print("cuts", [round(c, 2) for c in cuts])


def load(p):
    im = Image.open(p).convert("RGB")
    sc = max(W * 1.25 / im.width, H * 1.25 / im.height)
    return np.asarray(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS))


MOVES = ["push", "panup", "pull", "pandown", "push", "pull", "push", "panup", "pull", "push", "pull"]


def still_frame(arr, u, mv):
    h, w = arr.shape[:2]
    z = {"push": 1.0 + 0.18 * u, "pull": 1.18 - 0.18 * u}.get(mv, 1.1)
    cw = w / z; ch = cw * H / W
    cx, cy = w / 2, h / 2
    if mv == "panup": cy = h / 2 + (h - ch) / 2 * (0.6 - 1.2 * u)
    if mv == "pandown": cy = h / 2 - (h - ch) / 2 * (0.6 - 1.2 * u)
    x0 = int(np.clip(cx - cw / 2, 0, w - cw)); y0 = int(np.clip(cy - ch / 2, 0, h - ch))
    crop = Image.fromarray(arr[y0:y0 + int(ch), x0:x0 + int(cw)])
    return np.asarray(crop.resize((W, H), Image.BILINEAR))


def veo_frames(p, n):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < n:   # hold last frame
        fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr


# ---------------- sticker caption (same look as the daily renderer FF_CAP=sticker)
tf = skia.Typeface.MakeFromFile(FONT)
def paint(color, a=255, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True); c = skia.Color4f.FromColor(skia.Color(int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)))
    p.setColor(skia.Color(int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16), int(a)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
prog = lambda t, a, b: min(1.0, max(0.0, (t - a) / max(1e-6, b - a)))
def eback(x, s=1.7): x -= 1; return x * x * ((s + 1) * x + s) + 1
def caption(c, t):
    hit = None
    for k, l in enumerate(lines):
        e0 = l["e"] + 0.25
        if k + 1 < len(lines): e0 = min(e0, lines[k + 1]["s"] - 0.08)
        e0 = max(e0, l["e"] + 0.04)
        if l["s"] - 0.03 <= t < e0: hit = (l, e0); break
    if not hit: return
    l, e0 = hit
    pop = eback(prog(t, l["s"] - 0.03, l["s"] + 0.16), 2.0); fade = 1 - prog(t, e0 - 0.10, e0)
    words = [w["w"] for w in l["words"]]
    f = skia.Font(tf, 86); f.setEdging(skia.Font.Edging.kAntiAlias); fs = 86
    ws = [f.measureText(w) for w in words]; gap = fs * 0.26
    rows = [list(range(len(words)))]
    if sum(ws) + gap * (len(ws) - 1) > W * 0.80 and len(words) > 1:
        best = min(range(1, len(words)), key=lambda h: abs(sum(ws[:h]) - sum(ws[h:])))
        rows = [list(range(best)), list(range(best, len(words)))]
    rowh = fs * 1.12; rw = [sum(ws[i] for i in r) + gap * (len(r) - 1) for r in rows]
    bw, bh = max(rw) + 76, rowh * len(rows) + 40
    cur = max([i for i, w in enumerate(l["words"]) if w["s"] - 0.02 <= t] or [0])
    sc = 0.82 + 0.18 * pop; a = 255 * fade
    c.save(); c.translate(W / 2, H * 0.815 + (1 - pop) * 26); c.scale(sc, sc); c.rotate(-1.5)
    box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh), 30, 30)
    c.save(); c.translate(0, 10); c.drawRRect(box, paint("#0B1020", a * .45, blur=10)); c.restore()
    c.drawRRect(box, paint("#1D2B53", a)); c.drawRRect(box, paint("#FFF6E0", a, stroke=7))
    for ri, r in enumerate(rows):
        x = -rw[ri] / 2; y = (ri - (len(rows) - 1) / 2) * rowh + fs * 0.36
        for i in r:
            c.drawString(words[i], x, y, f, paint("#FFD23F" if i == cur else "#FFFFFF", a)); x += ws[i] + gap
    c.restore()


enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", AUD, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], stdin=subprocess.PIPE)
surf = skia.Surface(W, H); cv = surf.getCanvas()
# beat -> picture number (FF_IMGMAP="1,2,...", default one picture per beat, last picture reused)
nimg = len([f for f in os.listdir(IMG) if re.match(r"b\d\d\.png", f)])
imap = [int(x) for x in os.environ.get("FF_IMGMAP", "").split(",") if x] or [min(i + 1, nimg) for i in range(len(beats))]
segs = []
for bi, im in enumerate(imap):
    if segs and segs[-1][0] == im: segs[-1][2] = cuts[bi + 1]
    else: segs.append([im, cuts[bi], cuts[bi + 1]])
for im, t0, t1 in segs:
    bi = im - 1; n = int(round(t1 * FPS)) - int(round(t0 * FPS))
    vp = os.path.join(IMG, f"v{bi + 1:02d}.mp4")
    if os.path.exists(vp):
        frames = veo_frames(vp, n); get = lambda j: frames[j]
        print("beat", bi + 1, "veo", n)
    else:
        arr = load(os.path.join(IMG, f"b{bi + 1:02d}.png")); mv = MOVES[bi % len(MOVES)]
        get = lambda j, arr=arr, mv=mv: still_frame(arr, j / max(1, n - 1), mv)
        print("beat", bi + 1, mv, n)
    for j in range(n):
        t = t0 + j / FPS
        fr = np.dstack([get(j), np.full((H, W), 255, np.uint8)])
        img = skia.Image.fromarray(np.ascontiguousarray(fr), colorType=skia.kRGBA_8888_ColorType)
        cv.clear(skia.Color(0, 0, 0)); cv.drawImage(img, 0, 0)
        caption(cv, t)
        enc.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
enc.stdin.close(); enc.wait()
print("done", OUT)
