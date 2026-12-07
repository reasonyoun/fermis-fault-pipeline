"""Shot plan: which beats each Blender shot covers, and frame marks derived from the narration timing.

    python3 plan.py <timing.json|estimate> <manifest.json>

timing.json = {"beats":[{"id","dur"}...]} (same file ff.produce writes). 'estimate' uses 2.45 words/s.
manifest = {"fps":15, "shots":[{"name","beats":[...],"start":s,"end":e (seconds),"frames":n,"marks":{beat:[f0,f1]}}]}
Frame numbers inside a shot start at 1.
"""
import json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 15
SHOTS = [  # (shot name, beats)
    ("hook", ["hook"]), ("turn", ["turn1", "turn2"]),
    ("leo_stuck", ["wrong1"]), ("board", ["wrong2"]), ("leo_past", ["wrong3"]), ("board2", ["wrong4", "wrong5"]),
    ("lunch", ["lunch1", "lunch2", "lunch3"]),
    ("foot_a", ["foot1"]), ("desk_a", ["foot2"]), ("foot_c", ["foot3"]), ("foot_d", ["foot4"]),
    ("model_a", ["model1"]), ("model_b", ["model2"]), ("model_c", ["model3", "model4"]),
    ("back_a", ["back1"]), ("back_b", ["back2"]), ("back_c", ["back3", "back4"]), ("back_d", ["back5", "back6"]),
    ("ring", ["ring1", "ring2", "ring3", "ring4", "ring5"]),
    ("leo_goggles", ["react1"]), ("desk_b", ["react2", "react3"]), ("leo_close", ["react4", "react5"]),
    ("gap_a", ["gap1"]), ("desk_c", ["gap2"]), ("gap_b", ["gap3"]), ("desk_d", ["gap4"]),
    ("absorb_a", ["absorb1"]), ("ring_absorb", ["absorb2"]), ("absorb_c", ["absorb3"]),
    ("end", ["end1"]), ("close", ["close1"]),
]


def durations(src):
    import yaml
    spec = yaml.safe_load(open(os.path.join(HERE, "episode.yaml"), encoding="utf-8"))
    pad = {b["id"]: float(b.get("pad", 0.25)) for b in spec["beats"]}
    lead = {b["id"]: float(b.get("lead", 0.0)) for b in spec["beats"]}
    if src == "estimate":
        d = {b["id"]: len(b["say"].split()) / 2.45 + 0.45 for b in spec["beats"]}
    else:
        d = {b["id"]: float(b["dur"]) for b in json.load(open(src))["beats"]}   # timing.json already includes pad/lead
        pad = {k: 0.0 for k in pad}; lead = {k: 0.0 for k in lead}
    return spec["beats"], d, pad, lead


def build(src="estimate"):
    beats, d, pad, lead = durations(src)
    order = [b["id"] for b in beats]
    span = {}
    t = 0.0
    for i in order:
        dur = d[i] + pad[i] + lead[i]
        span[i] = (t, t + dur); t += dur
    shots = []
    for name, ids in SHOTS:
        s, e = span[ids[0]][0], span[ids[-1]][1]
        n = max(2, round((e - s) * FPS))
        marks = {i: [1 + round((span[i][0] - s) * FPS), 1 + round((span[i][1] - s) * FPS)] for i in ids}
        shots.append(dict(name=name, beats=ids, start=round(s, 3), end=round(e, 3), frames=n, marks=marks))
    return dict(fps=FPS, total=round(t, 3), shots=shots)


if __name__ == "__main__":
    m = build(sys.argv[1] if len(sys.argv) > 1 else "estimate")
    json.dump(m, open(sys.argv[2] if len(sys.argv) > 2 else "manifest.json", "w"), indent=1)
    print("total", m["total"], "s", sum(s["frames"] for s in m["shots"]), "frames")
