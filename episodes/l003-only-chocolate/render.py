"""L003 frame renderer (Skia, CPU). Shared by the long-form and the two Shorts.

  python3 render.py still <shot> <t> <out.png> [--est]            one preview frame
  python3 render.py sheet <out.png> [--est]                       contact sheet, 3 frames per shot
  python3 render.py video <prep_dir|estimate> <out.mp4> [--lines lines.json] [--only a,b] [--workers 4]

prep_dir holds timing.json (+ manifest) from ci prep; 'estimate' uses word-count timing.
"""
import json, os, subprocess, sys, math
from multiprocessing import Pool
from pathlib import Path
import yaml
import skia

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import art
from art import *
import scenes
import scenes_b  # noqa: F401  (registers shots)

FPS = 30


def load_beats(path=None):
    spec = yaml.safe_load((Path(path or HERE) / "episode.yaml").read_text(encoding="utf-8"))
    return spec["beats"]


def episode(key):
    """-> (beats, shots dict, W, H, vertical) for 'long', 'a' or 'b'."""
    if key == "long":
        return load_beats(), scenes.SHOTS, 1920, 1080, False
    import shorts_scenes
    allb = load_beats(HERE.parent / "l003-shorts")
    return [b for b in allb if b["id"].startswith(key + "_")], shorts_scenes.SHOTS[key], 1080, 1920, True


def beat_spans(beats, timing=None):
    """-> {id: (start, end)} absolute seconds on the full narration timeline."""
    span, t = {}, 0.0
    if timing and timing != "estimate":
        d = {b["id"]: float(b["dur"]) for b in json.load(open(timing))["beats"]}
        for b in beats:
            span[b["id"]] = (t, t + d[b["id"]]); t += d[b["id"]]
    else:
        for b in beats:
            dur = len(b["say"].split()) / 2.15 + 0.45 + float(b.get("pad", .25)) + float(b.get("lead", 0))
            span[b["id"]] = (t, t + dur); t += dur
    return span, t


def plan(beats, span, shots=None):
    shots = shots or scenes.SHOTS
    out, covered = [], []
    for name, (ids, fn) in shots.items():
        s = span[ids[0]][0]; e = span[ids[-1]][1]
        out.append(dict(name=name, beats=ids, start=s, end=e, fn=fn))
        covered += ids
    assert covered == [b["id"] for b in beats], "shots must cover every beat once, in order: %s" % (set(b["id"] for b in beats) ^ set(covered))
    return out


def make_ctx(sh, span, W_, H_, vertical=False):
    b = {i: (span[i][0] - sh["start"], span[i][1] - sh["start"]) for i in sh["beats"]}
    return scenes.Ctx(W_, H_, b, sh["end"] - sh["start"], vertical)


# ------------------------------------------------------------------ captions (paper label + current-word highlighter)
def draw_caption(c, t, lines, W_, H_, vertical=False):
    line = None
    for k, l in enumerate(lines):
        e0 = l["e"] + 0.25
        if k + 1 < len(lines): e0 = min(e0, lines[k + 1]["s"] - 0.08)
        e0 = max(e0, l["e"] + 0.04)
        if l["s"] - 0.03 <= t < e0:
            line = (l, e0); break
    if not line: return
    l, e0 = line
    pop = eback(prog(t, l["s"] - 0.03, l["s"] + 0.17), 2.2)
    fade = 1 - prog(t, e0 - 0.12, e0)
    fs = 62 if vertical else 54
    f = font(fs)
    words = [w["w"] for w in l["words"]]
    ws = [f.measureText(w) for w in words]
    gap = fs * 0.28
    total = sum(ws) + gap * (len(ws) - 1)
    maxw = W_ * (0.92 if vertical else 0.86)
    rows = [list(range(len(words)))]
    if total > maxw:
        h = len(words) // 2 or 1
        rows = [list(range(h)), list(range(h, len(words)))]
    cx = W_ / 2; by = H_ * (0.82 if vertical else 0.925)
    rowh = fs * 1.35
    def fn():
        nonlocal by
        c.save(); c.translate(cx, by - rowh * (len(rows) - 1) * 0.5 - (1 - pop) * -20); c.scale(.86 + .14 * pop, .86 + .14 * pop); c.rotate(-0.8)
        wmax = max(sum(ws[i] for i in r) + gap * (len(r) - 1) for r in rows)
        bw_ = wmax + 78; bh_ = rowh * len(rows) + 28
        paper(c, rrect_path(-bw_ / 2, -bh_ / 2 - fs * .05, bw_, bh_, 18), "#FFF6E0", depth=7)
        for ri, r in enumerate(rows):
            rw = sum(ws[i] for i in r) + gap * (len(r) - 1)
            x = -rw / 2; y = (ri - (len(rows) - 1) / 2) * rowh + fs * 0.36
            for i in r:
                w = l["words"][i]
                on = prog(t, w["s"], w["s"] + .1)
                done = t > w["e"]
                if on > 0 and not done:
                    c.save(); c.translate(x, y - fs * .8)
                    c.rotate(-1.2)
                    c.drawRoundRect(skia.Rect.MakeXYWH(-6, 0, (ws[i] + 12) * on, fs * 1.0), 8, 8, P("#FFC233"))
                    c.restore()
                c.drawString(words[i], x, y, f, P("#22252E"))
                x += ws[i] + gap
        c.restore()
    with_alpha(c, clamp(fade), fn)


# ------------------------------------------------------------------ captions v2 (2026-12-29, user: "자막이 너무 구려")
# Drawn AFTER the material pass so letters stay crisp and the box keeps its colour. FF_CAP picks the style:
#   paper = old paper label + highlighter (drawn before the material pass), outline | sticker | comic = v2 styles.
CAP = os.environ.get("FF_CAP", "sticker")
_CAPF = {}


def _cap_face(kind):
    if kind not in _CAPF:
        paths = {"lilita": [str(HERE.parent.parent / "assets" / "fonts" / "LilitaOne-Regular.ttf")],
                 "inter": ["/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/inter/Inter-Black.ttf"]}[kind]
        tf = None
        for q in paths:
            if os.path.exists(q): tf = skia.Typeface.MakeFromFile(q); break
        _CAPF[kind] = tf or art.typeface()
    return _CAPF[kind]


def _cap_paint(color, a=255, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True); p.setColor(art.col(color, int(a)))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def active_line(t, lines):
    for k, l in enumerate(lines):
        e0 = l["e"] + 0.25
        if k + 1 < len(lines): e0 = min(e0, lines[k + 1]["s"] - 0.08)
        e0 = max(e0, l["e"] + 0.04)
        if l["s"] - 0.03 <= t < e0:
            return l, e0
    return None


def draw_caption_v2(c, t, lines, W_, H_, style=None):
    style = style or CAP
    hit = active_line(t, lines)
    if not hit: return
    l, e0 = hit
    pop = eback(prog(t, l["s"] - 0.03, l["s"] + 0.16), 2.0)
    fade = 1 - prog(t, e0 - 0.10, e0)
    if fade <= 0: return
    words = [w["w"] for w in l["words"]]
    if style == "outline":
        f = skia.Font(_cap_face("inter"), 86); words = [w.upper() for w in words]
    else:
        f = skia.Font(_cap_face("lilita"), 86)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    fs = f.getSize()
    ws = [f.measureText(w) for w in words]; gap = fs * 0.26
    rows = [list(range(len(words)))]
    if sum(ws) + gap * (len(ws) - 1) > W_ * 0.80 and len(words) > 1:
        best = min(range(1, len(words)), key=lambda h: abs(sum(ws[:h]) - sum(ws[h:])))
        rows = [list(range(best)), list(range(best, len(words)))]
    rowh = fs * 1.12
    rw = [sum(ws[i] for i in r) + gap * (len(r) - 1) for r in rows]
    bw, bh = max(rw) + 76, rowh * len(rows) + 40
    cx, cy = W_ / 2, H_ * 0.815
    cur = None
    for i, w in enumerate(l["words"]):
        if w["s"] - 0.02 <= t: cur = i
    sc = 0.82 + 0.18 * pop
    c.save(); c.translate(cx, cy + (1 - pop) * 26); c.scale(sc, sc)
    if style == "sticker": c.rotate(-1.5)
    a = 255 * fade
    box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh), 30, 30)
    if style == "sticker":
        c.save(); c.translate(0, 10); c.drawRRect(box, _cap_paint("#0B1020", a * .45, blur=10)); c.restore()
        c.drawRRect(box, _cap_paint("#1D2B53", a))
        c.drawRRect(box, _cap_paint("#FFF6E0", a, stroke=7))
        ink, hi, outl = "#FFFFFF", "#FFD23F", None
    elif style == "comic":
        c.save(); c.translate(11, 11); c.drawRRect(box, _cap_paint("#14110F", a)); c.restore()
        c.drawRRect(box, _cap_paint("#FFD23F", a))
        c.drawRRect(box, _cap_paint("#14110F", a, stroke=8))
        ink, hi, outl = "#14110F", "#E8503A", None
    else:
        ink, hi, outl = "#FFFFFF", "#FFD23F", "#14213D"
    for ri, r in enumerate(rows):
        x = -rw[ri] / 2; y = (ri - (len(rows) - 1) / 2) * rowh + fs * 0.36
        for i in r:
            colr = hi if i == cur else ink
            if outl:
                c.save(); c.translate(0, 7); c.drawString(words[i], x, y, f, _cap_paint("#000000", a * .35, blur=6)); c.restore()
                c.drawString(words[i], x, y, f, _cap_paint(outl, a, stroke=15))
            c.drawString(words[i], x, y, f, _cap_paint(colr, a))
            x += ws[i] + gap
    c.restore()


# ------------------------------------------------------------------ frame
class Renderer:
    def __init__(s, W_, H_, shots, span, lines=None, vertical=False, black_tail=None):
        s.W, s.H, s.shots, s.span, s.lines, s.vertical = W_, H_, shots, span, lines or [], vertical
        s.px = art.PIXEL[0]
        s.surf = skia.Surface(W_ // art.DIV, H_ // art.DIV) if s.px else skia.Surface(W_, H_)
        s.big = skia.Surface(W_, H_) if s.px else None
        s.c = s.surf.getCanvas()
        s.ctx = {sh["name"]: make_ctx(sh, span, W_, H_, vertical) for sh in shots}

    def frame(s, t, captions=True):
        c = s.c
        sh = s.shots[-1]
        for x in s.shots:
            if x["start"] <= t < x["end"]:
                sh = x; break
        c.save(); c.clear(skia.Color(0, 0, 0)); c.resetMatrix()
        art.DEFER[0] = [] if s.px else None
        if s.px: c.scale(1.0 / art.DIV, 1.0 / art.DIV)
        sh["fn"](c, t - sh["start"], s.ctx[sh["name"]])
        c.restore()
        finish(c, s.W, s.H, 0.28)
        if not s.px:
            if captions and s.lines and CAP == "paper":
                draw_caption(c, t, s.lines, s.W, s.H, s.vertical)
            return s.surf.makeImageSnapshot()
        img = s.surf.makeImageSnapshot()
        bc = s.big.getCanvas()
        bc.drawImageRect(img, skia.Rect.MakeWH(s.W, s.H), skia.SamplingOptions(skia.CubicResampler.Mitchell()) if art.SOFT_EDGES else skia.SamplingOptions(skia.FilterMode.kNearest, skia.MipmapMode.kNone))
        # crisp text on top of the pixel picture: queued scene text, then the paper-label captions
        queued, art.DEFER[0] = art.DEFER[0], None
        for (txt, x, y, size, paint, m) in queued:
            bc.save(); bc.setMatrix(skia.Matrix.Scale(art.DIV, art.DIV)); bc.concat(m)
            bc.drawString(txt, x, y, art.font_aa(size), paint)
            bc.restore()
        if captions and s.lines and CAP == "paper":
            art.PIXEL[0] = False
            try:
                bc.save(); bc.resetMatrix(); draw_caption(bc, t, s.lines, s.W, s.H, s.vertical); bc.restore()
            finally:
                art.PIXEL[0] = True
        return s.big.makeImageSnapshot()


def rgb_bytes(img):
    return img.toarray(colorType=skia.kRGB_888x_ColorType).tobytes() if False else img.tobytes() if False else None


def raw_frame(img, W_, H_, i=0, t=None, lines=None):
    import numpy as np
    a = img.toarray(colorType=skia.kBGRA_8888_ColorType)
    if os.environ.get("FF_LOOK", "AC_paperlight") not in ("", "0", "none"):   # material pass, default paper+light (2026-12-28), FF_LOOK=none turns it off; see ff/look.py
        sys.path.insert(0, str(HERE.parent.parent))
        from ff import look
        rgb = np.ascontiguousarray(a[:, :, 2::-1])
        a = np.dstack([look.apply(rgb, i)[:, :, ::-1], a[:, :, 3:]])
    if lines and t is not None and CAP != "paper":   # v2 captions go on top of the material pass
        a = np.ascontiguousarray(a)
        surf = skia.Surface(a, colorType=skia.kBGRA_8888_ColorType)
        draw_caption_v2(surf.getCanvas(), t, lines, W_, H_)
        surf.flushAndSubmit()
    return a.tobytes()


def render_chunk(args):
    (a, b, key, out, span_json, lines) = args
    sys.path.insert(0, str(HERE))
    beats, shot_defs, W_, H_, vert = episode(key)
    span = {k: tuple(v) for k, v in span_json.items()}
    shots = plan(beats, span, shot_defs)
    r = Renderer(W_, H_, shots, span, lines, vertical=vert)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(raw_frame(r.frame(f / FPS), W_, H_, f, f / FPS, lines))
    p.stdin.close(); p.wait()
    return out


def render_video(key, span, total, out, lines=None, workers=4, chunk=300, tail=0.0):
    n = int(math.ceil((total + tail) * FPS))
    tmp = Path(out).with_suffix(".parts"); tmp.mkdir(parents=True, exist_ok=True)
    jobs, parts = [], []
    for i, a in enumerate(range(0, n, chunk)):
        b = min(n, a + chunk); p = str(tmp / f"p{i:04d}.mp4"); parts.append(p)
        jobs.append((a, b, key, p, {k: list(v) for k, v in span.items()}, lines))
    with Pool(workers) as pool:
        for k, _ in enumerate(pool.imap_unordered(render_chunk, jobs)):
            print("chunk", k + 1, "/", len(jobs), flush=True)
    lst = tmp / "list.txt"; lst.write_text("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", out], check=True)


def main():
    argv = sys.argv[1:]
    est = "--est" in argv
    argv = [a for a in argv if a != "--est"]
    beats = load_beats()
    cmd = argv[0]
    if cmd in ("still", "sheet"):
        span, total = beat_spans(beats, "estimate")
        shots = plan(beats, span)
        r = Renderer(1920, 1080, shots, span, None)
        if cmd == "still":
            name, t = argv[1], float(argv[2])
            sh = next(x for x in shots if x["name"] == name)
            r.frame(sh["start"] + t, False).save(argv[3])
        else:
            from PIL import Image
            ims = []
            for sh in shots:
                d = sh["end"] - sh["start"]
                for f in (0.12, 0.5, 0.9):
                    ims.append(Image.fromarray(r.frame(sh["start"] + d * f, False).toarray()[:, :, :3][:, :, ::-1]).resize((480, 270)))
            cols = 3 * 2; rows = math.ceil(len(ims) / cols)
            sheet = Image.new("RGB", (cols * 480, rows * 270))
            for i, im in enumerate(ims):
                sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
            sheet.save(argv[1])
    elif cmd == "video":
        key, src, out = argv[1], argv[2], argv[3]
        beats_k = episode(key)[0]
        lines = None
        if "--lines" in argv: lines = json.load(open(argv[argv.index("--lines") + 1]))
        workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 4
        span, total = beat_spans(beats_k, "estimate" if src == "estimate" else str(Path(src) / "timing.json"))
        render_video(key, span, total, out, lines, workers)


if __name__ == "__main__":
    main()
