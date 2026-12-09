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


# ------------------------------------------------------------------ captions (crisp craft-paper pill + active-word gold highlight + speaker badge)
SPEAKER_BADGE_COLORS = {
    "MIA": ("#E8503A", "#FFFFFF"),
    "LEO": ("#2563EB", "#FFFFFF"),
}


def _speaker_at(t, beats, span):
    if not beats or not span:
        return None
    for b in beats:
        v = (b.get("voice") or "").strip().upper()
        if v in SPEAKER_BADGE_COLORS:
            s0, e0 = span.get(b["id"], (0, 0))
            if s0 - 0.05 <= t <= e0 + 0.05:
                return v
    return None


def draw_caption(c, t, lines, W_, H_, vertical=False, beats=None, span=None):
    line = None
    for k, l in enumerate(lines):
        e0 = l["e"] + 0.25
        if k + 1 < len(lines): e0 = min(e0, lines[k + 1]["s"] - 0.08)
        e0 = max(e0, l["e"] + 0.04)
        if l["s"] - 0.03 <= t < e0:
            line = (l, e0); break
    if not line: return
    l, e0 = line
    pop = eback(prog(t, l["s"] - 0.03, l["s"] + 0.14), 1.45)
    fade = 1 - prog(t, e0 - 0.10, e0)
    fs = 54 if vertical else 48
    f = art.font_aa(fs, display=False)
    m = f.getMetrics()
    cap_h = abs(m.fCapHeight) if m.fCapHeight else fs * 0.72
    words = [w["w"] for w in l["words"]]
    ws = [f.measureText(w) for w in words]
    gap = fs * 0.28
    total = sum(ws) + gap * (len(ws) - 1)
    maxw = W_ * (0.84 if vertical else 0.80)
    rows = [list(range(len(words)))]
    if total > maxw:
        h = len(words) // 2 or 1
        rows = [list(range(h)), list(range(h, len(words)))]
    cx = W_ / 2
    by = H_ * (0.83 if vertical else 0.915)
    rowh = fs * 1.32
    spk = (l.get("spk") or "").upper() or _speaker_at((l["s"] + l["e"]) * 0.5, beats, span)

    def fn():
        c.save()
        c.translate(cx, by - rowh * (len(rows) - 1) * 0.5 + (1 - pop) * 16)
        sc = 0.90 + 0.10 * pop
        c.scale(sc, sc)
        wmax = max(sum(ws[i] for i in r) + gap * (len(r) - 1) for r in rows)
        bw_ = max(280.0, wmax + 86)
        bh_ = rowh * len(rows) + 38
        rect = skia.Rect.MakeXYWH(-bw_ / 2, -bh_ / 2, bw_, bh_)
        rr = skia.RRect.MakeRectXY(rect, 26, 26)

        # Soft layered craft-paper shadow
        sp = skia.Paint(AntiAlias=True, Color=col("#241810", 56))
        sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0))
        c.save(); c.translate(0, 10); c.drawRRect(rr, sp); c.restore()

        # Crisp warm craft-white pill card + bold dark espresso border
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col("#FFFDF7")))
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col(art.UI_INK), Style=skia.Paint.kStroke_Style, StrokeWidth=4.2))

        # Optional floating speaker pill (MIA / LEO)
        if spk in SPEAKER_BADGE_COLORS:
            sbg, sfg = SPEAKER_BADGE_COLORS[spk]
            art.draw_label_fullres(c, spk, -bw_ / 2 + 78, -bh_ / 2 - 4, size=25, color=sbg, ink=sfg, pad=(22, 8), border=art.UI_INK)

        # Words with clean straight golden pill highlight
        for ri, r in enumerate(rows):
            rw = sum(ws[i] for i in r) + gap * (len(r) - 1)
            x = -rw / 2
            row_center = (ri - (len(rows) - 1) / 2) * rowh
            y = row_center + cap_h * 0.5 - 1.0
            for i in r:
                w = l["words"][i]
                on = prog(t, w["s"], w["s"] + 0.08)
                done = t > w["e"] + 0.02
                if on > 0 and not done:
                    hl_h = fs * 1.12
                    hl_w = (ws[i] + 18) * on
                    c.drawRoundRect(
                        skia.Rect.MakeXYWH(x - 9, row_center - hl_h * 0.5, hl_w, hl_h),
                        12, 12,
                        skia.Paint(AntiAlias=True, Color=col("#FCD34D")),
                    )
                c.drawString(words[i], x, y, f, skia.Paint(AntiAlias=True, Color=col("#1E1916")))
                x += ws[i] + gap
        c.restore()
    with_alpha(c, clamp(fade), fn)


# ------------------------------------------------------------------ frame
class Renderer:
    def __init__(s, W_, H_, shots, span, lines=None, vertical=False, black_tail=None, beats=None):
        s.W, s.H, s.shots, s.span, s.lines, s.vertical, s.beats = W_, H_, shots, span, lines or [], vertical, beats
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
            if captions and s.lines:
                draw_caption(c, t, s.lines, s.W, s.H, s.vertical, s.beats, s.span)
            return s.surf.makeImageSnapshot()
        img = s.surf.makeImageSnapshot()
        bc = s.big.getCanvas()
        bc.drawImageRect(img, skia.Rect.MakeWH(s.W, s.H), skia.SamplingOptions(skia.CubicResampler.Mitchell()) if art.SOFT_EDGES else skia.SamplingOptions(skia.FilterMode.kNearest, skia.MipmapMode.kNone))
        # Crisp full-res text & pill badges on top of the soft 16-bit picture, then the craft-paper captions
        queued, art.DEFER[0] = art.DEFER[0], None
        art.PIXEL[0] = False
        try:
            for item in queued:
                if item[0] == "label":
                    _, txt, cx_, cy_, size, bgc, ink, rot, pad, a, border, m = item
                    bc.save(); bc.setMatrix(skia.Matrix.Scale(art.DIV, art.DIV)); bc.concat(m)
                    art.draw_label_fullres(bc, txt, cx_, cy_, size, bgc, ink, rot, pad, a, border)
                    bc.restore()
                elif item[0] == "str":
                    _, txt, x, y, size, paint, m, disp = item
                    bc.save(); bc.setMatrix(skia.Matrix.Scale(art.DIV, art.DIV)); bc.concat(m)
                    bc.drawString(txt, x, y, art.font_aa(size, display=disp), paint)
                    bc.restore()
                else:
                    txt, x, y, size, paint, m = item
                    bc.save(); bc.setMatrix(skia.Matrix.Scale(art.DIV, art.DIV)); bc.concat(m)
                    bc.drawString(txt, x, y, art.font_aa(size), paint)
                    bc.restore()
            if captions and s.lines:
                bc.save(); bc.resetMatrix(); draw_caption(bc, t, s.lines, s.W, s.H, s.vertical, s.beats, s.span); bc.restore()
        finally:
            art.PIXEL[0] = True
        return s.big.makeImageSnapshot()


def rgb_bytes(img):
    return img.toarray(colorType=skia.kRGB_888x_ColorType).tobytes() if False else img.tobytes() if False else None


def raw_frame(img, W_, H_):
    import numpy as np
    a = img.toarray(colorType=skia.kBGRA_8888_ColorType)
    return a.tobytes()


def render_chunk(args):
    (a, b, key, out, span_json, lines) = args
    sys.path.insert(0, str(HERE))
    beats, shot_defs, W_, H_, vert = episode(key)
    span = {k: tuple(v) for k, v in span_json.items()}
    shots = plan(beats, span, shot_defs)
    r = Renderer(W_, H_, shots, span, lines, vertical=vert, beats=beats)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(raw_frame(r.frame(f / FPS), W_, H_))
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
