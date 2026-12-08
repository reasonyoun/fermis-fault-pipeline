"""HyperFrames composition (opaque) for the L002 friction explanation: why1..why3 as geometric paper-cut diagrams.

    python3 hf/gen_friction.py timing.json out_dir  ->  out_dir/index.html, prints "start duration"
"""
import json, sys
from pathlib import Path

T = json.loads(Path(sys.argv[1]).read_text())["beats"]
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
st, t = {}, 0.0
for b in T:
    st[b["id"]] = (t, b["dur"]); t += b["dur"]
s0 = st["why1"][0]; e0 = st["why3"][0] + st["why3"][1]; dur = e0 - s0
a1, a2, a3 = st["why1"][0] - s0, st["why2"][0] - s0, st["why3"][0] - s0
d1, d2, d3 = st["why1"][1], st["why2"][1], st["why3"][1]
N = 8; X0, X1 = 360, 1560; YC = 560; GAP = 46; G0 = 10
pages = []
for i in range(N):
    yl = YC + (i - (N - 1) / 2) * GAP
    pages.append(f'<rect class="pg" id="pg{i}" x="{X0}" y="{yl - 19:.1f}" width="{X1 - X0}" height="38" rx="6" fill="url(#pg)" stroke="#CDB98C" stroke-width="3"/>')
pull = N // 2  # highlighted page index
pages[pull] = pages[pull].replace('fill="url(#pg)" stroke="#CDB98C"', 'fill="#BFE0F7" stroke="#2A3F8F"')
js = []
# state A (why1): pages bunch at the spine -> left ends close together, rotation fan
for i in range(N):
    ang = ((i - (N - 1) / 2) * (GAP - G0)) / (X1 - X0) * 57.3
    dy = (i - (N - 1) / 2) * (G0 - GAP)
    js.append(f'gsap.set("#pg{i}",{{y:{dy:.1f},rotation:{ang:.2f},svgOrigin:"{X0} {YC + (i - (N - 1) / 2) * GAP:.1f}"}});')
    js.append(f'tl.to("#pg{i}",{{y:0,rotation:0,duration:{max(1.2, d2 * 0.45):.2f},ease:"power2.inOut"}},{a2 + d2 * 0.28:.2f});')
js.append(f'tl.fromTo("#spine",{{opacity:0,scale:.8,transformOrigin:"center"}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},{a1 + .3:.2f});')
js.append(f'tl.fromTo("#lab1",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.35}},{a1 + .5:.2f});tl.to("#lab1",{{opacity:0,duration:.25}},{a2 - .15:.2f});')
js.append(f'tl.fromTo("#fan",{{opacity:0}},{{opacity:1,duration:.4}},{a1 + d1 * 0.5:.2f});tl.to("#fan",{{opacity:0,duration:.25}},{a2 - .15:.2f});')
js.append(f'tl.fromTo("#pullA",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.4,ease:"back.out(2)"}},{a2 + .1:.2f});')
js.append(f'tl.fromTo(".sq",{{opacity:0,y:-80}},{{opacity:1,y:0,duration:.4,stagger:.12,ease:"back.out(2)"}},{a2 + d2 * 0.62:.2f});')
js.append(f'tl.fromTo("#fr",{{opacity:0,x:60,scaleX:.3,transformOrigin:"right center"}},{{opacity:1,x:0,scaleX:1,duration:.5}},{a2 + d2 * 0.72:.2f});')
js.append(f'tl.fromTo("#lab2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.35}},{a2 + .3:.2f});tl.to("#lab2",{{opacity:0,duration:.25}},{a3 - .15:.2f});')
js.append(f'tl.to(".sq",{{scale:1.18,transformOrigin:"center",duration:.5,stagger:.1,yoyo:true,repeat:1}},{a3 + .2:.2f});')
js.append(f'tl.to("#fr",{{scaleX:1.5,transformOrigin:"right center",duration:.6,ease:"power2.out"}},{a3 + .5:.2f});')
js.append(f'tl.fromTo("#lab3",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.35}},{a3 + .4:.2f});')
js.append(f'tl.fromTo(".chip",{{opacity:0,y:30,scale:.8}},{{opacity:1,y:0,scale:1,duration:.4,stagger:.45,ease:"back.out(2)"}},{a3 + d3 * 0.35:.2f});')
sq = "".join(f'<polygon class="sq" points="{x-30},170 {x+30},170 {x+30},300 {x+70},300 {x},390 {x-70},300 {x-30},300" fill="#D9453F" filter="url(#sh)"/>' for x in (560, 840, 1120))
(out / "index.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=1920, height=1080">
<script src="./gsap.min.js"></script>
<style>*{{margin:0;padding:0}}html,body{{width:1920px;height:1080px;overflow:hidden;background:#F6E6C8}}
#root{{position:relative;width:1920px;height:1080px;font-family:'Inter','Helvetica Neue',Arial,sans-serif;background:radial-gradient(ellipse at 50% 40%,#FBEFD6 0%,#F1DDB4 100%)}}
svg{{position:absolute;left:0;top:0}} text{{font-weight:900}}
.lab{{opacity:0}} .chip{{opacity:0}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="1920" data-height="1080"><div class="clip" data-start="0" data-duration="{dur:.3f}" data-track-index="1">
<svg width="1920" height="1080" viewBox="0 0 1920 1080">
<defs>
<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="9" stdDeviation="5" flood-color="#5a3b16" flood-opacity=".38"/></filter>
<linearGradient id="pg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF8E6"/><stop offset="1" stop-color="#F1DFB6"/></linearGradient>
<linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9A66B"/><stop offset="1" stop-color="#B9834A"/></linearGradient>
<linearGradient id="sp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2A3F8F"/><stop offset="1" stop-color="#3C57B8"/></linearGradient>
</defs>
<rect x="140" y="800" width="1640" height="120" rx="14" fill="url(#tb)" filter="url(#sh)"/>
<g filter="url(#sh)">{''.join(pages)}</g>
<g id="spine"><rect x="330" y="{YC - 4 * GAP - 30}" width="40" height="{8 * GAP + 60}" rx="8" fill="url(#sp)" filter="url(#sh)"/><text x="350" y="{YC + 4 * GAP + 100}" font-size="40" text-anchor="middle" fill="#2A3F8F">spine</text></g>
<g id="fan" opacity="0"><path d="M 1590 {YC - 200} q 40 200 0 400" fill="none" stroke="#D9453F" stroke-width="8" stroke-dasharray="14 10"/><text x="1600" y="{YC - 220}" font-size="40" fill="#D9453F">fan out</text></g>
{sq}
<g id="pullA" opacity="0" filter="url(#sh)"><polygon points="1560,{YC - 20} 1690,{YC - 20} 1690,{YC - 60} 1800,{YC + 2} 1690,{YC + 64} 1690,{YC + 24} 1560,{YC + 24}" fill="#2A3F8F" transform="translate(0,{(pull - (N - 1) / 2) * GAP})"/><text x="1690" y="{YC + 160}" font-size="48" text-anchor="middle" fill="#2A3F8F">pull</text></g>
<g id="fr" opacity="0" filter="url(#sh)"><polygon points="560,{YC + 22} 380,{YC + 22} 380,{YC + 60} 290,{YC} 380,{YC - 60} 380,{YC - 22} 560,{YC - 22}" fill="#FFC233" transform="translate(0,{(pull - (N - 1) / 2) * GAP})"/><text x="330" y="{YC - 90}" font-size="48" fill="#8A5A00">friction</text></g>
<g class="lab" id="lab1"><rect x="420" y="70" width="1080" height="96" rx="16" fill="#FFF6E0" stroke="#fff" stroke-width="5" filter="url(#sh)"/><text x="960" y="136" font-size="50" text-anchor="middle" fill="#22252E">Bunched at the spine, fanned in the middle</text></g>
<g class="lab" id="lab2"><rect x="380" y="46" width="1160" height="96" rx="16" fill="#FFF6E0" stroke="#fff" stroke-width="5" filter="url(#sh)"/><text x="960" y="112" font-size="50" text-anchor="middle" fill="#22252E">Pull: each page straightens and squeezes</text></g>
<g class="lab" id="lab3"><rect x="380" y="46" width="1160" height="96" rx="16" fill="#FFF6E0" stroke="#fff" stroke-width="5" filter="url(#sh)"/><text x="960" y="112" font-size="50" text-anchor="middle" fill="#22252E">Pull harder, squeeze harder, grip harder</text></g>
<g class="chip" filter="url(#sh)"><rect x="470" y="930" width="300" height="84" rx="14" fill="#D9453F"/><text x="620" y="990" font-size="46" text-anchor="middle" fill="#fff">PULL</text></g>
<g class="chip" filter="url(#sh)"><rect x="810" y="930" width="300" height="84" rx="14" fill="#FFC233"/><text x="960" y="990" font-size="46" text-anchor="middle" fill="#22252E">SQUEEZE</text></g>
<g class="chip" filter="url(#sh)"><rect x="1150" y="930" width="300" height="84" rx="14" fill="#43B57A"/><text x="1300" y="990" font-size="46" text-anchor="middle" fill="#fff">GRIP</text></g>
</svg></div></div>
<script>const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>""", encoding="utf-8")
print(f"{s0:.3f} {dur:.3f}")
