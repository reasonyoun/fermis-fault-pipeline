"""Write a HyperFrames composition for animated boxed captions (transparent overlay).

    python3 hf/gen_captions.py lines.json out_dir [W H] [--start S --end E]

lines.json = [{"s","e","words":[{"w","s","e"}]}] from Whisper word timing. Each phrase pops in inside a paper-style
colour box, the word being spoken turns yellow-on-navy, then the box drops out. Background stays unpainted (alpha).
"""
import html, json, shutil, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opts = dict(zip([a for a in sys.argv[1:] if a.startswith("--")], [None] * 9))
lines = json.loads(Path(args[0]).read_text())
out = Path(args[1]); out.mkdir(parents=True, exist_ok=True)
W = int(args[2]) if len(args) > 2 else 1920
H = int(args[3]) if len(args) > 3 else 1080
t0 = 0.0; t1 = None
for i, a in enumerate(sys.argv):
    if a == "--start": t0 = float(sys.argv[i + 1])
    if a == "--end": t1 = float(sys.argv[i + 1])
if t1 is None:
    t1 = max(l["e"] for l in lines) + 0.5
lines = [l for l in lines if l["e"] > t0 and l["s"] < t1]
dur = t1 - t0
vertical = H > W
fs = 64 if vertical else 56
bottom = int(H * (0.30 if vertical else 0.075))
els, js = [], []
prev_end = -1.0
for k, l in enumerate(lines):
    s0 = max(l["s"] - 0.08, prev_end + 0.02)
    e0 = l["e"] + 0.25
    if k + 1 < len(lines):
        e0 = min(e0, lines[k + 1]["s"] - 0.1)
    e0 = max(e0, l["e"] + 0.04)
    prev_end = e0
    ws = "".join(f'<span class="w" id="w{k}_{j}">{html.escape(w["w"])}</span>' for j, w in enumerate(l["words"]))
    els.append(f'<div class="cap clip" id="c{k}" data-start="{max(0, s0 - t0):.3f}" data-duration="{(e0 - s0):.3f}" data-track-index="{k % 2 + 1}">{ws}</div>')
    s = s0 - t0; e = e0 - t0
    js.append(f'tl.fromTo("#c{k}",{{opacity:0,y:26,scale:.86}},{{opacity:1,y:0,scale:1,duration:.2,ease:"back.out(2.2)"}},{max(0, s):.3f});')
    for j, w in enumerate(l["words"]):
        ws_, we_ = w["s"] - t0, w["e"] - t0
        js.append(f'tl.to("#w{k}_{j}",{{color:"#FFC233",duration:.06}},{max(0, ws_):.3f});tl.to("#w{k}_{j}",{{color:"#FFFFFF",duration:.12}},{max(0, we_):.3f});')
    js.append(f'tl.to("#c{k}",{{opacity:0,y:14,duration:.12,ease:"power2.in"}},{max(0, e - .12):.3f});')
(out / "index.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={H}">
<script src="./gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
#root{{position:relative;width:{W}px;height:{H}px;font-family:'Inter','Helvetica Neue',Arial,sans-serif}}
.cap{{position:absolute;left:50%;bottom:{bottom}px;transform:translateX(-50%);white-space:nowrap;opacity:0;
 background:#1F2A55;border-radius:22px;padding:14px 34px 18px;font-weight:800;font-size:{fs}px;color:#fff;letter-spacing:.01em;
 box-shadow:0 7px 0 rgba(0,0,0,.28);border:3px solid rgba(255,255,255,.14)}}
.w{{display:inline-block;margin:0 .14em}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="{W}" data-height="{H}">
{chr(10).join(els)}
</div>
<script>const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>""", encoding="utf-8")
print("wrote", out / "index.html", len(lines), "lines", round(dur, 2), "s")
