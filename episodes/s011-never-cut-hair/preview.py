"""python3 preview.py <out_dir> : contact sheet of every shot using estimated timing (no narration needed)."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
L3 = HERE.parent / "l003-only-chocolate"
sys.path.insert(0, str(L3)); sys.path.insert(0, str(HERE))
import render, s11scenes as S11, yaml
from PIL import Image


def episode(key):
    spec = yaml.safe_load((HERE / "episode.yaml").read_text(encoding="utf-8"))
    return spec["beats"], S11.SHOTS, 1080, 1920, True


render.episode = episode
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    beats, shots_d, W, H, v = episode("s")
    span, total = render.beat_spans(beats, "estimate")
    shots = render.plan(beats, span, shots_d)
    r = render.Renderer(W, H, shots, span, None, vertical=True)
    print("estimated total", round(total, 1))
    ims = []
    for sh in shots:
        d = sh["end"] - sh["start"]
        for f in (0.15, 0.5, 0.92):
            ims.append(Image.fromarray(r.frame(sh["start"] + d * f, False).toarray()[:, :, :3][:, :, ::-1]).resize((324, 576)))
    cols = 6; rows = math.ceil(len(ims) / cols)
    sh_ = Image.new("RGB", (cols * 324, rows * 576))
    for i, im in enumerate(ims): sh_.paste(im, ((i % cols) * 324, (i // cols) * 576))
    sh_.save(out / "sheet.png")
