"""Encode the four looks: one mp4 per look, a 2x2 comparison mp4 and a labelled still sheet.
python3 assemble4.py FRAMES_DIR OUT_DIR stills|full"""
import os, sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFont

src, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
LOOKS = [("gp2d", "A  2D hand-drawn"), ("dio", "B  3D mini room"), ("sci", "C  3D science graphic"), ("macro", "D  Photoreal macro")]
_f = sorted(glob.glob("/usr/share/fonts/**/Inter*Bold*.*", recursive=True)) + sorted(glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True))
FONT = ImageFont.truetype(_f[0], 44) if _f else ImageFont.load_default()


def label(im, text):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=FONT)
    d.rounded_rectangle((24, 24, 24 + w + 40, 24 + 76), 18, fill=(29, 43, 83))
    d.text((44, 36), text, font=FONT, fill=(255, 210, 63))
    return im


def frames_of(st):
    return sorted(glob.glob(os.path.join(src, f"{st}_*.png")))


# still sheet (frame 36 or the middle frame)
tiles = []
for st, name in LOOKS:
    fs = frames_of(st)
    if not fs:
        continue
    pick = [f for f in fs if f.endswith("0036.png")] or [fs[len(fs) // 2]]
    im = Image.open(pick[0]).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    tiles.append(label(im.copy(), name))
    im.save(os.path.join(out, f"{st}_still.jpg"), quality=92)
if tiles:
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), (20, 20, 30))
    for i, t in enumerate(tiles):
        sheet.paste(t.resize((w, h)), ((i % 2) * w, (i // 2) * h))
    sheet.resize((w, h)).save(os.path.join(out, "looks2_sheet.jpg"), quality=90)

if mode == "full":
    for st, name in LOOKS:
        fs = frames_of(st)
        if len(fs) < 2:
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-pattern_type", "glob", "-i",
                        os.path.join(src, f"{st}_*.png"), "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-preset", "slow", os.path.join(out, f"look_{st}.mp4")], check=True)
    # 2x2 comparison, each tile labelled, looped twice
    tmp = os.path.join(out, "_grid"); os.makedirs(tmp, exist_ok=True)
    n = max(len(frames_of(st)) for st, _ in LOOKS)
    for i in range(n):
        tl = []
        for st, name in LOOKS:
            fs = frames_of(st)
            tl.append(label(Image.open(fs[min(i, len(fs) - 1)]).convert("RGB").resize((1080, 1920), Image.LANCZOS), name) if fs else Image.new("RGB", (1080, 1920)))
        w, h = tl[0].size
        g = Image.new("RGB", (w * 2, h * 2))
        for k, t in enumerate(tl):
            g.paste(t.resize((w, h)), ((k % 2) * w, (k // 2) * h))
        g.resize((w, h)).save(os.path.join(tmp, f"g_{i:04d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tmp, "g_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", os.path.join(out, "looks2_compare.mp4")], check=True)
    for f in glob.glob(os.path.join(tmp, "*")):
        os.remove(f)
    os.rmdir(tmp)
