"""L002 shot plan: manifest = {"fps":15,"shots":[{name,beats,start,end,frames,marks}]} from real narration timing."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 15
SHOTS = [
    ("hook", ["hook1"]), ("tow", ["hook2"]),
    ("shuffle", ["mia1", "wrong1"]), ("air", ["leo1", "wrong2"]), ("weird", ["wrong3"]),
    ("bench", ["leo2", "test1", "test2"]), ("unshuffle", ["leo3", "test3"]),
    ("side", ["why1", "why2", "why3"]), ("finger", ["leo4", "why4"]),
    ("board", ["num1", "num2"]), ("closer", ["num3"]),
    ("harbor_a", ["sail1"]), ("harbor_b", ["sail2", "sail3"]), ("montage", ["sail4"]),
    ("end", ["end1", "end2", "mia2"]),
]


def durations(src):
    import yaml
    spec = yaml.safe_load(open(os.path.join(HERE, "episode.yaml"), encoding="utf-8"))
    pad = {b["id"]: float(b.get("pad", 0.25)) for b in spec["beats"]}
    lead = {b["id"]: float(b.get("lead", 0.0)) for b in spec["beats"]}
    if src == "estimate":
        d = {b["id"]: len(b["say"].split()) / 2.2 + 0.45 for b in spec["beats"]}
    else:
        d = {b["id"]: float(b["dur"]) for b in json.load(open(src))["beats"]}
        pad = {k: 0.0 for k in pad}; lead = {k: 0.0 for k in lead}
    return spec["beats"], d, pad, lead


def build(src="estimate"):
    beats, d, pad, lead = durations(src)
    span, t = {}, 0.0
    for b in beats:
        i = b["id"]; dur = d[i] + pad[i] + lead[i]
        span[i] = (t, t + dur); t += dur
    shots = []
    covered = [i for _, ids in SHOTS for i in ids]
    assert covered == [b["id"] for b in beats], "every beat must be in exactly one shot, in order"
    for name, ids in SHOTS:
        s, e = span[ids[0]][0], span[ids[-1]][1]
        n = max(2, round((e - s) * FPS))
        marks = {i: [1 + round((span[i][0] - s) * FPS), 1 + round((span[i][1] - s) * FPS)] for i in ids}
        shots.append(dict(name=name, beats=ids, start=round(s, 3), end=round(e, 3), frames=n, marks=marks))
    return dict(fps=FPS, total=round(t, 3), shots=shots)


if __name__ == "__main__":
    m = build("estimate")
    for s in m["shots"]:
        print(s["name"], s["frames"], round(s["end"] - s["start"], 1))
    print("total", m["total"])
