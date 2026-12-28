"""Material ("재질") post-pass for Fermi's Fault frames (design lab 01, 2026-12-28). Works on uint8 RGB arrays (H, W, 3).

Default on since 2026-12-28: the shared renderer applies AC_paperlight unless FF_LOOK says otherwise
(A_paper | B_riso | C_light | AC_paperlight, or none/0 to turn it off).
Textures are built for 1080x1920.

  python3 -m ff.look stills <in_dir> <out_dir>                       compare looks on PNG stills
  python3 -m ff.look video <look> <in.mp4> <out.mp4> [start] [dur]   re-texture a finished video (keeps its audio)
"""
import sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
rng = np.random.default_rng(7)


def up(a, w=W, h=H):
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))


def noise(w, h, scale, seed):
    r = np.random.default_rng(seed)
    small = (r.random((max(2, h // scale), max(2, w // scale))) * 255).astype(np.uint8)
    return up(small, w, h).astype(np.float32) / 255.0


def paper_tex():
    """cream paper: soft blotches + fine fibres (multiply map, ~0.86..1.0)."""
    blot = noise(W, H, 160, 1) * 0.6 + noise(W, H, 40, 2) * 0.4
    fib = np.asarray(Image.fromarray((rng.random((H // 2, W // 2)) * 255).astype(np.uint8))
                     .filter(ImageFilter.GaussianBlur(0.6)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    # streaky fibres: stretch noise horizontally
    st = np.asarray(Image.fromarray((rng.random((H // 3, W // 24)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    m = 1.0 - 0.07 * blot - 0.05 * (fib - 0.5) ** 2 * 4 - 0.035 * st
    return np.clip(m, 0.8, 1.0)


def canvas_tex():
    """gouache/canvas weave + brush directions (overlay map centred on 0.5)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = 0.5 + 0.06 * np.sin(x * 0.9) * np.sin(y * 0.9)
    brush = np.asarray(Image.fromarray((rng.random((H // 6, W // 60)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    brush2 = np.asarray(Image.fromarray((rng.random((H // 60, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    return np.clip(weave + 0.16 * (brush - 0.5) + 0.10 * (brush2 - 0.5), 0, 1)


def vignette(strength=0.28, cx=0.5, cy=0.45):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x / W - cx) * 1.0) ** 2 + ((y / H - cy) * 0.62) ** 2) / 0.62
    return np.clip(1 - strength * np.clip(d - 0.25, 0, 1) ** 1.6 * 1.8, 0, 1)


def keylight():
    """warm light from the top-left, cool falloff bottom-right (multiply RGB)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - (x / W * 0.45 + y / H * 0.75), 0, 1)
    warm = np.stack([1.0 + 0.06 * g, 1.0 + 0.03 * g, 1.0 - 0.04 * g], -1)
    cool = np.stack([1.0 - 0.05 * (1 - g), 1.0 - 0.02 * (1 - g), 1.0 + 0.02 * (1 - g)], -1)
    return warm * cool * (0.93 + 0.09 * g)[..., None]


GRAIN = None


def grain(i, amt):
    global GRAIN
    if GRAIN is None:
        r = np.random.default_rng(11)
        GRAIN = [np.asarray(Image.fromarray((r.normal(128, 40, (H // 2, W // 2))).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5 for _ in range(6)]
    return GRAIN[(i // 2) % 6] * amt   # changes every 2 frames (15 fps boil)


def halftone_mask(spacing=7):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    xr = (x + y) / 1.4142; yr = (x - y) / 1.4142   # 45-degree screen
    d = np.sqrt(((xr % spacing) - spacing / 2) ** 2 + ((yr % spacing) - spacing / 2) ** 2) / (spacing / 2)
    return d  # 0 centre .. ~1.4 corner


CACHE = {}


def get(name, fn):
    if name not in CACHE: CACHE[name] = fn()
    return CACHE[name]


def look_paper(a, i):
    """A 종이 인쇄: paper fibre multiply + slight ink bleed + vignette + light grain."""
    f = a.astype(np.float32)
    bleed = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    f = f * 0.7 + np.minimum(f, bleed) * 0.3                      # ink spreads into the paper a little
    f = f * get("paper", paper_tex)[..., None] * get("vig", lambda: vignette(0.22))[..., None]
    f += grain(i, 14)[..., None]
    f = f * np.array([1.0, 0.985, 0.95]) + np.array([4, 3, 0])   # warm print tone
    return f.clip(0, 255).astype(np.uint8)


def look_riso(a, i):
    """B 리소 인쇄: 2-ink misregistration, halftone in shadows, paper grain."""
    f = a.astype(np.float32)
    out = f.copy()
    out[..., 0] = np.roll(f[..., 0], (1, 1), (0, 1))              # red plate shifted
    out[..., 2] = np.roll(f[..., 2], (-1, 0), (0, 1))            # blue plate shifted
    lum = out.mean(-1) / 255
    ht = get("ht", halftone_mask)
    dot = (ht < (1 - lum) * 1.25).astype(np.float32)               # bigger dots where darker
    shade = 1 - 0.10 * dot * np.clip((0.75 - lum) * 2, 0, 1)
    out = out * shade[..., None] * get("paper", paper_tex)[..., None]
    out = out * 0.92 + 255 * 0.08 * np.array([1.0, 0.96, 0.88])   # soy-ink, lifted blacks
    out += grain(i, 18)[..., None]
    return out.clip(0, 255).astype(np.uint8)


def look_light(a, i):
    """C 디오라마 조명: warm key light, soft bloom on highlights, deeper vignette, film grain."""
    f = a.astype(np.float32)
    small = Image.fromarray(a).resize((W // 4, H // 4), Image.BILINEAR)
    hi = np.asarray(small).astype(np.float32)
    hi = np.clip(hi - 170, 0, 255) * 1.6
    bloom = up(np.asarray(Image.fromarray(hi.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)))).astype(np.float32)
    f = 255 - (255 - f) * (255 - bloom * 0.45) / 255               # screen
    f = f * get("key", keylight) * get("vig2", lambda: vignette(0.34))[..., None]
    f += grain(i, 12)[..., None]
    return f.clip(0, 255).astype(np.uint8)


def look_gouache(a, i):
    """D 과슈 붓칠: canvas weave + brush streak overlay, slightly softened colour edges."""
    f = np.asarray(Image.fromarray(a).filter(ImageFilter.ModeFilter(5))).astype(np.float32) * 0.5 + a.astype(np.float32) * 0.5
    t = get("canvas", canvas_tex)[..., None]
    lo = 2 * f * t; hi = 255 - 2 * (255 - f) * (1 - t)               # overlay blend
    f = np.where(f < 128, lo, hi)
    f = f * get("vig", lambda: vignette(0.22))[..., None] + grain(i, 8)[..., None]
    return f.clip(0, 255).astype(np.uint8)


def look_paperlight(a, i):
    """A+C 종이+조명: paper print first, then the warm key light and bloom."""
    return look_light(look_paper(a, i), i + 1)


LOOKS = {"A_paper": look_paper, "B_riso": look_riso, "C_light": look_light, "AC_paperlight": look_paperlight}


def stills(src, dst):
    dst = Path(dst); dst.mkdir(parents=True, exist_ok=True)
    files = sorted(Path(src).glob("*.png"), key=lambda p: float(p.stem.split("_")[1]))
    rows = []
    for p in files:
        a = np.asarray(Image.open(p).convert("RGB"))
        row = [a] + [fn(a, 0) for fn in LOOKS.values()]
        for k, im in zip(["0_now"] + list(LOOKS), row):
            Image.fromarray(im).save(dst / f"{p.stem}_{k}.png")
        rows.append(row)
    return rows


def video(look, src, out, start=0.0, length=None):
    fn = LOOKS[look]
    dec = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", src] + (["-t", str(length)] if length else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    enc = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
           "-ss", str(start)] + (["-t", str(length)] if length else []) + ["-i", src, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out]
    d = subprocess.Popen(dec, stdout=subprocess.PIPE); e = subprocess.Popen(enc, stdin=subprocess.PIPE)
    n = W * H * 3; i = 0
    while True:
        buf = d.stdout.read(n)
        if len(buf) < n: break
        e.stdin.write(fn(np.frombuffer(buf, np.uint8).reshape(H, W, 3), i).tobytes()); i += 1
    e.stdin.close(); e.wait(); d.wait()
    print("frames", i)


def apply(a, i, name=None):
    """RGB uint8 frame -> textured RGB uint8 frame; unchanged if no look is selected or the size isn't 1080x1920."""
    import os
    name = name or os.environ.get("FF_LOOK", "AC_paperlight")
    if not name or name not in LOOKS or a.shape[:2] != (H, W):
        return a
    return LOOKS[name](a, i)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        stills(sys.argv[2], sys.argv[3])
    else:
        video(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 0.0, float(sys.argv[6]) if len(sys.argv) > 6 else None)
