"""L001 diorama shots. blender -b -P shots.py -- OUT W H FRAMES BLENDER_EEVEE <shot>
env FF_RANGE=a-b renders only those frames; FF_STILL=n renders one still. Rendered at 15 fps (shown on twos)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
import world as W
import ff3d as K
import paper as P
from paper3d import cut, circ, rrect
from paper import keyv
from world import Fleet, cam_track, tmap_from, box, text

import json
sys.path.insert(0, os.path.join(HERE, ".."))
import plan as PLAN
out, w, h, N, extra = K.args()
SHOT = extra[0] if extra else "hook"
_man = json.load(open(os.environ["FF_MANIFEST"])) if os.environ.get("FF_MANIFEST") else PLAN.build("estimate")
_me = next(s_ for s_ in _man["shots"] if s_["name"] == SHOT)
MARKS = _me["marks"]
N = _me["frames"]
sc = K.setup(out, w, h, N, samples=int(os.environ.get("FF_SAMPLES", "12")))
sc.render.fps = 15
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.eevee.light_threshold = 0.001
sc.eevee.use_gtao = False   # AO smudges on big flat paper; keep soft shadows only
sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.04; sc.eevee.bloom_threshold = 0.9

MIA_V = {"smile": dict(mood="smile", arm_l=40, arm_r=40), "grin": dict(mood="grin", arm_l=40, arm_r=40),
         "o": dict(mood="o", arm_l=40, arm_r=40), "happy": dict(mood="happy", arm_l=40, arm_r=40),
         "wave": dict(mood="grin", arm_l=40, arm_r=130)}
LEO_V = {"grin": dict(mood="grin", arm_l=20, arm_r=20), "o": dict(mood="o", arm_l=20, arm_r=20),
         "smile": dict(mood="smile", arm_l=20, arm_r=20), "happy": dict(mood="happy", arm_l=20, arm_r=20),
         "point": dict(mood="o", arm_l=20, arm_r=120)}


def fb(beat, p=0.0):
    """frame at fraction p of a beat (marks come from the real narration timing)"""
    a, b = MARKS[beat]
    return int(round(a + (b - a) * p))


def talk(rig, f0, f1, a="grin", b="o", every=4):
    f, o = f0, True
    while f < f1:
        rig.show(f, a if o else b); o = not o; f += every
    rig.show(f1, a)


def X(case, i, t):
    d = np.load(os.path.join(W.DATA, case + ".npz"))["X"]
    k = t / W.REC; i0 = int(min(d.shape[0] - 2, k)); a = k - i0
    return float(d[i0, i] * (1 - a) + d[i0 + 1, i] * a)


def finish():
    rng = os.environ.get("FF_RANGE")
    if rng:
        a, b = map(int, rng.split("-")); sc.frame_start, sc.frame_end = a, b
    still = os.environ.get("FF_STILL")
    if os.environ.get("FF_DEBUG"):
        sc.frame_set(int(still or 1))
        for o in bpy.data.objects:
            if o.name in ("car0", "car1", "Cam", "CamTarget"):
                print("DBG", o.name, tuple(round(v, 1) for v in o.matrix_world.translation))
    if still:
        sc.frame_set(int(still)); sc.render.filepath = f"{out}/{SHOT}_{still}.png"; bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


# ===================================================================================== shots
BASE = "base"


def line_world(case, ranges, side=True, lanes=1, idx=None, figures=(), heat=False, mia=0, leo=None, scen_density=0.8, halo=False, **kw):
    W.setup_world(sc, **kw)
    lo = min(r[0] for r in ranges); hi = max(r[1] for r in ranges)
    rw = W.ground_and_road(lo, hi, lanes=lanes)
    for (a, b) in ranges:
        W.scenery(a, b, side_view=side, density=scen_density, rw=rw, seed=int(a) % 97)
    return Fleet(case, idx if idx is not None else [], mia=mia, leo=leo, heat=heat, figures=figures, halo=halo)


def wave_front(case, t, thr=12.0):
    """x of the farthest car back that has already slowed below thr (m/s) by sim time t."""
    d = np.load(os.path.join(W.DATA, case + ".npz"))
    k = int(t / W.REC); mv = d["V"][:k + 1].min(0)
    i = int(np.max(np.where(mv < thr)[0])) if (mv < thr).any() else 0
    return X(case, i, t), i


def shot_hook():
    """Cold open: Mia taps her brakes; the red lights chain backwards along the line, then we land far behind, stopped."""
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(-300, 600), (c100 - 250, c100 + 250)], side=False, idx=range(0, 110), figures=range(0, 8), leo=100, mia=0)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35)
    leo = fl.kid(100, "leo", {"o": LEO_V["o"]}, s=1.35); leo.show(1, "o"); leo.bake()
    f_tap, f_a, f_cut = 22, 70, int(N * 0.62)
    mia.show(1, "smile"); mia.show(f_tap, "o"); mia.show(f_tap + 16, "smile"); mia.bake()
    fl.tmap = tmap_from([(1, 3.5), (f_tap, 5.0), (f_tap + 12, 7.0), (f_cut - 1, 62.0), (f_cut, 157.5), (N, 160.0)])
    m = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    fr = lambda f: wave_front(case, fl.tmap(f))[0]  # noqa: E731
    keys = [dict(f=1, loc=(m(1) - 9, -7.5, 2.4), tgt=(m(1) - 0.5, 0, 1.3), lens=38),
            dict(f=f_tap + 6, loc=(m(f_tap + 6) - 8, -7.0, 2.3), tgt=(m(f_tap + 6) - 2.0, 0, 1.0), lens=38),
            dict(f=f_tap + 22, loc=(fr(f_tap + 22) + 18, -26, 9), tgt=(fr(f_tap + 22) - 40, 0, 1), lens=34),
            dict(f=f_cut - 1, loc=(fr(f_cut - 1) + 30, -45, 14), tgt=(fr(f_cut - 1) - 90, 0, 1), lens=32),
            dict(f=f_cut, loc=(c100 + 85, -70, 38), tgt=(c100 - 40, 0, 0), lens=34, cut=True),
            dict(f=N, loc=(c100 + 15, -17, 4.4), tgt=(c100 - 1.0, 0, 1.5), lens=38)]
    cam_track(keys)
    fl.heat = True
    finish()


def shot_turn():
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(100, 500), (c100 - 300, c100 + 200), (-900, 100)], side=True, idx=range(0, 110), figures=range(0, 10), leo=100)
    mia = fl.kid(0, "mia", {"grin": MIA_V["grin"], "wave": MIA_V["wave"]}, s=1.35)
    leo = fl.kid(100, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"]}, s=1.35)
    a1, cut1, cut2 = fb("turn1", 0.0), fb("turn1", 0.42), fb("turn2", 0.0)
    for k, f in enumerate(range(a1, cut1, 8)):
        mia.show(f, "wave" if k % 2 == 0 else "grin")
    mia.show(cut1, "grin"); mia.bake()
    leo.show(1, "o"); leo.bake()
    fl.tmap = tmap_from([(1, 9.0), (cut1 - 1, 17.0), (cut1, 157.0), (cut2 - 1, 163.0), (cut2, 62.0), (N, 70.0)])
    m = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    keys = W.follow(1, cut1 - 1, lambda f: ((m(f) + 3, -9.5, 2.0), (m(f) + 0.5, 0, 1.3), 36))
    keys += [dict(f=cut1, loc=(c100 + 60, -62, 30), tgt=(c100 - 50, 0, 0), lens=34, cut=True),
             dict(f=cut2 - 1, loc=(c100 + 40, -48, 20), tgt=(c100 - 50, 0, 0), lens=34),
             dict(f=cut2, loc=(X(case, 20, 62) + 90, -100, 55), tgt=(X(case, 20, 62) - 70, 0, 0), lens=34, cut=True),
             dict(f=N, loc=(X(case, 20, 70) + 70, -95, 50), tgt=(X(case, 20, 70) - 70, 0, 0), lens=34)]
    cam_track(keys)
    fl.heat = False
    # heat only in the far-back shot (so the line of red roofs reads)
    fl.extra.append(lambda f, t, x, v: setattr(fl, "heat", cut1 <= f < cut2))
    finish()


def shot_leo_stuck():
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(c100 - 300, c100 + 200)], side=True, idx=range(92, 108), figures=range(92, 108), leo=100, heat=False)
    leo = fl.kid(100, "leo", {"grin": LEO_V["grin"], "o": LEO_V["o"], "point": LEO_V["point"]}, s=1.35)
    leo.show(1, "o"); talk(leo, 6, N - 3, "grin", "o", 4); leo.show(N, "point"); leo.bake()
    fl.tmap = tmap_from([(1, 157.0), (N, 161.5)])
    cx = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 5 - 1.5 * f / N, -9.5 + f / N, 2.4), (cx(f) - 0.5, 0, 1.4), 40)))
    finish()


def cork_board(xo):
    """Suspect board at world x offset xo (looking along +y)."""
    cut(rrect(xo, 0, 9.0, 5.6, 0.1), 0.0, "#6B4A2E", thick=0.15, jitter=0.0, tilt=0.0)      # frame
    cut(rrect(xo, 0, 8.5, 5.1, 0.1), -0.1, "#D9A86C", thick=0.1, jitter=0.0, tilt=0.0)       # cork
    rnd = random.Random(4)
    for _ in range(90):
        cut(circ(xo + rnd.uniform(-4.1, 4.1), rnd.uniform(-2.4, 2.4), rnd.uniform(0.04, 0.12), n=6), -0.16, rnd.choice(["#C48B52", "#B87A45", "#E2B77F"]),
            thick=0.02, jitter=0.0, tilt=0.0)


def suspect_cards(xo, appear):
    """3 paper cards: crashed car, cone, slow truck. appear = frames at which each pops in. Returns (cards, pins)."""
    cards = []
    spec = [(-2.6, 0.35, -6, "#FFF6E0"), (0.1, 0.1, 4, "#FFF6E0"), (2.7, 0.3, -3, "#FFF6E0")]
    for k, (x, z, rot, col) in enumerate(spec):
        root = P.piv(f"card{k}", (xo + x, 0, z)); root.rotation_euler = (0, math.radians(rot), 0)
        P.attach(cut(rrect(xo + x, z, 2.2, 2.6, 0.06), -0.3, col, thick=0.05, jitter=0.0, tilt=0.0), root)
        if k == 0:    # crashed car: tilted paper car, crumpled, with a cloud of smoke
            c = cut(rrect(xo + x, z - 0.2, 1.6, 0.7, 0.18), -0.35, "#E8433F", thick=0.04, jitter=0.0, tilt=0.0, pivot=(xo + x, z - 0.2), rot=14)
            P.attach(c, root)
            P.attach(cut(rrect(xo + x + 0.1, z + 0.1, 0.8, 0.4, 0.1), -0.36, "#FFD3D0", thick=0.03, jitter=0.0, tilt=0.0), root)
            for dx, dz in ((-0.6, 0.55), (-0.3, 0.8), (-0.8, 0.9)):
                P.attach(cut(circ(xo + x + dx, z + dz, 0.2), -0.36, "#B9BCC6", thick=0.03, jitter=0.0, tilt=0.0), root)
        if k == 1:    # traffic cone
            P.attach(cut([(xo + x - 0.35, z - 0.75), (xo + x + 0.35, z - 0.75), (xo + x, z + 0.7)], -0.35, "#FF8A2A", thick=0.04, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x, z - 0.05, 0.42, 0.14, 0.0), -0.37, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x, z - 0.8, 0.9, 0.12, 0.03), -0.35, "#E56A17", thick=0.04, jitter=0.0, tilt=0.0), root)
        if k == 2:    # slow truck
            P.attach(cut(rrect(xo + x - 0.1, z - 0.2, 1.4, 0.85, 0.06), -0.35, "#5B7FD6", thick=0.04, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x + 0.85, z - 0.35, 0.55, 0.55, 0.06), -0.35, "#F4B860", thick=0.04, jitter=0.0, tilt=0.0), root)
            for wx in (-0.55, 0.0, 0.85):
                P.attach(cut(circ(xo + x + wx, z - 0.7, 0.18), -0.37, "#333844", thick=0.04, jitter=0.0, tilt=0.0), root)
        pin = cut(circ(xo + x, z + 1.2, 0.1), -0.45, "#E8433F", thick=0.05, jitter=0.0, tilt=0.0); P.attach(pin, root)
        cards.append((root, pin))
        W_pop(root, appear[k])
    return cards


def W_pop(o, f, s=1.0, dur=4):
    for ff, k in ((f - 1, 0.001), (f, 0.001), (f + dur // 2, 1.15 * s), (f + dur, s)):
        o.scale = (k, k, k); o.keyframe_insert("scale", frame=ff)


def W_gone(o, f, dur=5):
    for ff, k in ((f - 1, 1.0), (f, 1.0), (f + dur, 0.001)):
        o.scale = (k, k, k); o.keyframe_insert("scale", frame=ff)


def yarn(a, b, z0=0.0, color="#D5322D"):
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    o = cut(rrect((ax + bx) / 2, (az + bz) / 2, L, 0.06, 0.0), -0.5, color, thick=0.03, jitter=0.0, tilt=0.0)
    o.rotation_euler = (0, math.radians(-math.degrees(math.atan2(bz - az, bx - ax))), 0)
    return o


def board_cam(xo, f_end=None):
    cam_track([dict(f=1, loc=(xo, -13.5, 0.3), tgt=(xo, 0, 0.2), lens=36), dict(f=N, loc=(xo + 0.3, -12.0, 0.2), tgt=(xo, 0, 0.2), lens=36)])


def shot_board():
    xo = 5000.0
    K.world(sc, K.hexc("#3A2F2A"), 0.4)
    cut(rrect(xo, 3, 40, 24, 0.0), 1.0, "#E9D6C0", thick=0.2, jitter=0.0, tilt=0.0)
    cork_board(xo)
    a = [fb("wrong2", 0.28), fb("wrong2", 0.46), fb("wrong2", 0.64)]
    cards = suspect_cards(xo, a)
    lines = [yarn((xo - 2.6, 1.55), (xo + 0.1, 1.3)), yarn((xo + 0.1, 1.3), (xo + 2.7, 1.5))]
    for l_, f in zip(lines, (a[1] + 3, a[2] + 3)):
        W_pop(l_, f)
    K.area("Key", (xo - 3, -9, 6), (xo, 0, 0), 900, 6, K.hexc("#FFE8C8")); K.area("Fill", (xo + 5, -8, 1), (xo, 0, 0), 250, 8, K.hexc("#C8D8FF"))
    board_cam(xo)
    finish()


def shot_board2():
    xo = 5000.0
    K.world(sc, K.hexc("#3A2F2A"), 0.4)
    cut(rrect(xo, 3, 40, 24, 0.0), 1.0, "#E9D6C0", thick=0.2, jitter=0.0, tilt=0.0)
    cork_board(xo)
    cards = suspect_cards(xo, [1, 1, 1])
    lines = [yarn((xo - 2.6, 1.55), (xo + 0.1, 1.3)), yarn((xo + 0.1, 1.3), (xo + 2.7, 1.5))]
    f0 = fb("wrong4", 0.0) + 6
    for k, (root, pin) in enumerate(cards):
        W_gone(root, f0 + 8 * k)
    for l_ in lines:
        W_gone(l_, f0)
    # "who did it?": a big paper question mark, then a whole row of small paper cars joined by yarn (everybody)
    q = text("?", (xo, -0.6, 0.0), 3.2, "#FFC233", 0.3, rot=(90, 0, 0)); W_pop(q, fb("wrong4", 0.5), dur=6); W_gone(q, fb("wrong5", 0.45))
    cols = ["#F4A6B7", "#8FD3F4", "#FFD36B", "#A8E0A5", "#C9B6F0", "#FFB38A", "#E8433F", "#3FA7E8"]
    pts = []
    for k, c in enumerate(cols):
        x = xo - 3.5 + k * 1.0; z = -0.2 + 0.25 * math.sin(k * 1.3)
        car = P.piv(f"mini{k}", (x, 0, z))
        P.attach(cut(rrect(x, z, 0.8, 0.34, 0.1), -0.4, c, thick=0.04, jitter=0.0, tilt=0.0), car)
        P.attach(cut(rrect(x - 0.05, z + 0.2, 0.42, 0.2, 0.08), -0.42, c, thick=0.04, jitter=0.0, tilt=0.0), car)
        for wx in (-0.25, 0.25):
            P.attach(cut(circ(x + wx, z - 0.17, 0.09), -0.43, "#333844", thick=0.04, jitter=0.0, tilt=0.0), car)
        f = fb("wrong5", 0.5) + k * 3
        W_pop(car, f)
        pts.append((x, z + 0.3))
    for k in range(len(pts) - 1):
        W_pop(yarn(pts[k], pts[k + 1]), fb("wrong5", 0.5) + 3 * k + 4)
    K.area("Key", (xo - 3, -9, 6), (xo, 0, 0), 900, 6, K.hexc("#FFE8C8")); K.area("Fill", (xo + 5, -8, 1), (xo, 0, 0), 250, 8, K.hexc("#C8D8FF"))
    board_cam(xo)
    finish()


def shot_leo_past():
    case = BASE
    c0 = X(case, 100, 159.0)
    fl = line_world(case, [(c0 - 200, c0 + 450)], side=True, idx=range(90, 108), figures=range(90, 108), leo=100)
    leo = fl.kid(100, "leo", {"o": LEO_V["o"], "grin": LEO_V["grin"], "smile": LEO_V["smile"]}, s=1.35)
    leo.show(1, "o"); leo.show(fb("wrong3", 0.25), "smile"); leo.show(fb("wrong3", 0.6), "o"); leo.show(fb("wrong3", 0.8), "grin"); leo.bake()
    fl.tmap = tmap_from([(1, 161.0), (N, 190.0)])
    cx = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 6, -10.5, 2.4), (cx(f) + 1, 0, 1.4), 36)))
    finish()


# ------------------------------------------------------------------ B: lunch line, driver's view, desk, 4 car lengths
def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def shot_lunch():
    K.world(sc, K.hexc("#F3E6D2"), 0.9)
    LEN = 130
    cut(rrect(15, 4.5, LEN, 9, 0), 2.8, "#F4E7CF", thick=0.2, jitter=0.0, tilt=0.0)
    box("floor", 15, -6.5, -0.1, LEN, 16, 0.2, "#D3A874")
    cut(rrect(15, 0.18, LEN, 0.36, 0), 2.7, "#B98A5C", thick=0.15, jitter=0.0, tilt=0.0)
    cols = ["#6BB5E8", "#F4B860", "#E86F6B", "#8FD3A4", "#C9A0E8"]
    for i in range(-20, 62):
        cut(rrect(i * 1.2, 1.4, 1.05, 2.5, 0.05), 2.5, cols[(i + 20) % 5], thick=0.08, jitter=0.0, tilt=0.0)
        cut(rrect(i * 1.2, 2.1, 0.7, 0.1, 0.02), 2.45, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0)
    for x in range(-18, 60, 7):
        cut(rrect(x + 0.6, 3.1, 1.6, 1.3, 0.06), 2.4, "#9CD3F0", thick=0.06, jitter=0.0, tilt=0.0)
        cut(rrect(x + 0.6, 3.1, 0.06, 1.3, 0.0), 2.38, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0)
    cut(circ(12.0, 3.6, 0.42), 2.4, "#FFFFFF", thick=0.06, jitter=0.0, tilt=0.0)
    # lunch tables far down the hall (right)
    for tx in (40.0, 44.5):
        cut(rrect(tx, 0.75, 3.6, 0.16, 0.05), 0.9, "#9A6A44", thick=0.1, jitter=0.0, tilt=0.0)
        cut(rrect(tx, 0.32, 3.2, 0.6, 0.0), 0.95, "#7E5534", thick=0.1, jitter=0.0, tilt=0.0)
        for k in range(3):
            cut(rrect(tx - 1.0 + k * 1.0, 0.86, 0.6, 0.05, 0.02), 0.85, "#E86F6B" if k % 2 else "#6BB5E8", thick=0.04, jitter=0.0, tilt=0.0)
    # the line: Mia in front, 7 paper kids behind her
    v, gap, n = 0.8, 0.8, 8
    tM = fb("lunch2", 0.18) / 15.0
    stop_len = [1.4] + [1.4 + 0.35 * i for i in range(1, n)]
    delay = [0.0] + [0.5 * i for i in range(1, n)]
    SK = ["#F6CFAE", "#D9A07A", "#A8714F", "#F3D9C0"]
    cl = [("#E86F6B", "#3A2519"), ("#6BB5E8", "#17151B"), ("#F4B860", "#5A3622"), ("#8FD3A4", "#2B1D17"), ("#C9A0E8", "#17151B"),
          ("#F4A6B7", "#3A2519"), ("#7FC8A9", "#5A3622")]
    mia = P.AnimeRig("mia", 0.0, 0.0, 1.0, {"walk": dict(mood="smile", arm_l=25, arm_r=25), "o": dict(mood="o", arm_l=25, arm_r=25),
                                            "grab": dict(mood="grin", arm_l=25, arm_r=95)})
    kids = []
    for i in range(1, n):
        c, hr = cl[i - 1]
        kids.append(P.PaperKid(f"k{i}", 0.95, c, SK[i % 4], hr, "bob" if i % 2 else "curly"))
    x0 = [-gap * i for i in range(n)]
    pencil = cut(rrect(0, 0.04, 0.3, 0.04, 0.01), -0.1, "#FFC233", thick=0.02, jitter=0.0, tilt=0.0)
    for f in range(1, N + 1):
        t = (f - 1) / 15.0
        for i in range(n):
            s0 = tM + delay[i]; d = stop_len[i]
            st = 0.0
            if t > s0:
                st = min(t - s0, d)
            xpos = x0[i] + v * (t - st)
            moving = not (s0 < t < s0 + d)
            z = 0.04 * abs(math.sin(t * 6.0 + i)) if moving else 0.0
            if i == 0:
                mia.move(f, xpos - mia.x, z)
            else:
                k = kids[i - 1]
                k.root.location = (xpos, 0.15, z); k.root.keyframe_insert("location", frame=f)
    a = int(tM * 15) + 1
    mia.show(1, "walk"); mia.show(a, "grab"); mia.show(a + int(stop_len[0] * 15), "walk"); mia.bake()
    px = x0[0] + v * tM
    pencil.location = (px + 0.4, 0.04, 0.05); pencil.keyframe_insert("location", frame=a)
    pencil.location = (px + 0.2, 0.04, 0.55); pencil.keyframe_insert("location", frame=a + 12)
    pencil.scale = (1, 1, 1); pencil.keyframe_insert("scale", frame=a + 12); pencil.scale = (0.001,) * 3; pencil.keyframe_insert("scale", frame=a + 18)
    K.area("Key", (-3, -9, 7), (0, 0, 1), 900, 8, K.hexc("#FFF0D8")); K.area("Fill", (8, -8, 3), (0, 0, 1), 300, 8, K.hexc("#D8E4FF"))
    cx = lambda f: v * (f - 1) / 15.0 - 3.0  # noqa: E731    camera rides along with the line
    cam_track(W.follow(1, N, lambda f: ((cx(f), -12.5, 1.5), (cx(f), 0, 1.2), 33), step=10))
    finish()


def shot_foot_a():
    """Camera at the driver's eye in the car behind Mia: her tail lights light up."""
    case = BASE
    c0 = X(case, 1, 5.0)
    fl = line_world(case, [(c0 - 100, c0 + 200)], side=True, idx=range(0, 4), figures=(0, 2, 3), heat=False, scen_density=0.6)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35); mia.show(1, "smile"); mia.show(int(N * 0.2), "o"); mia.bake()
    fl.tmap = tmap_from([(1, 4.2), (N, 8.4)])
    c1 = lambda f: X(case, 1, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c1(f) - 0.4, 0.0, 2.0), (c1(f) + 40, 0, 1.1), 46)))
    finish()


def shot_desk(variant="a"):
    K.world(sc, K.hexc("#C79C6A"), 0.9)
    cut(rrect(0, 0, 60, 40, 0), 2.0, "#CFA472", thick=0.2, jitter=0.0, tilt=0.0)                 # kraft table
    sh = cut(rrect(0.0, 0.2, 15.0, 8.4, 0.1), 0.4, "#FBF6EA", thick=0.12, jitter=0.0, tilt=0.0)   # paper sheet
    for i in range(-6, 7):
        cut(rrect(i * 1.15, 0.2, 0.02, 8.0, 0), 0.3, "#D8E4F2", thick=0.01, jitter=0.0, tilt=0.0)
    for j in range(-3, 4):
        cut(rrect(0, 0.2 + j * 1.15, 14.5, 0.02, 0), 0.3, "#D8E4F2", thick=0.01, jitter=0.0, tilt=0.0)
    rnd = random.Random(sum(map(ord, variant)))
    cols = ["#F4A6B7", "#8FD3F4", "#FFD36B", "#A8E0A5", "#C9B6F0", "#FFB38A", "#E8433F", "#3FA7E8"]
    for k in range(6):                       # little paper cars parked around the edges of the sheet
        x = rnd.choice([-1, 1]) * rnd.uniform(6.2, 8.2); z = rnd.uniform(-3.6, 3.8); c = cols[k % 8]
        cut(rrect(x, z, 1.1, 0.46, 0.14), 0.2, c, thick=0.07, jitter=0.0, tilt=0.0)
        cut(rrect(x - 0.05, z + 0.26, 0.6, 0.26, 0.1), 0.15, c, thick=0.07, jitter=0.0, tilt=0.0)
        for wx in (-0.34, 0.34):
            cut(circ(x + wx, z - 0.22, 0.12), 0.1, "#333844", thick=0.06, jitter=0.0, tilt=0.0)
    K.area("Key", (-4, -9, 9), (0, 0, 0), 1300, 10, K.hexc("#FFF0D8")); K.area("Fill", (8, -9, 3), (0, 0, 0), 300, 8, K.hexc("#D8E4FF"))
    cam_track([dict(f=1, loc=(-0.6, -13, 0.5), tgt=(-0.6, 0, 0.2), lens=36), dict(f=N, loc=(0.6, -12.6, 0.4), tgt=(0.6, 0, 0.2), lens=36)])
    finish()


for _v in "abcd":
    globals()["shot_desk_" + _v] = (lambda v=_v: shot_desk(v))


def shot_foot_c():
    """1 second at 40 mph = 18 m = four 4.5 m cars in a row (slow motion)."""
    W.setup_world(sc)
    rw = W.ground_and_road(-60, 80, lanes=1)
    W.scenery(-60, 80, side_view=True, density=0.5, rw=rw, seed=3)
    fl = Fleet(None, [0], mia=None, leo=0)
    car = fl.cars[0]
    leo = fl.kid(0, "leo", {"o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35); leo.show(1, "grin"); leo.bake()
    start = fb("foot3", 0.18); end = fb("foot3", 0.5)
    def pos(f):
        return 18.0 * smooth((f - start) / max(1, end - start))
    fl.extra.append(lambda f, t, x, v: setattr(car["root"], "location", (pos(f), 0.0, 0.0)))
    # start / finish paper flags + 4 ghost cars
    for xx, col in ((0.0, "#3FA7E8"), (18.0 + 2.5, "#E8433F")):
        box("pole", xx - 2.4 if xx == 0 else xx - 2.4, -2.8, 1.6, 0.12, 0.12, 3.2, "#FFFFFF"); box("flag", xx - 2.4 + 0.7, -2.8, 2.7, 1.4, 0.08, 0.9, col)
    for k in range(4):
        ghost = None
        g = Fleet.__new__(Fleet)
    ghosts = []
    for k in range(4):
        root = W.K.empty(f"ghost{k}", (0, 0, 0))
        col = ["#F4A6B7", "#FFD36B", "#A8E0A5", "#C9B6F0"][k]
        box("g", 0, 0, 0.62, 4.5, 1.9, 0.65, col, bevel=0.07, parent=root)
        for sx in (-1.4, 1.4):
            for sy in (-1.0, 1.0):
                W.cyl("wh", sx, sy, 0.4, 0.42, 0.28, "#4A5DA0", parent=root)
        root.location = (-2.25 + 4.5 * k + 0.0, -4.2, 0.0)
        root.location.x = -2.25 + 4.5 * k + 0.0
        ghosts.append(root)
        f0 = fb("foot3", 0.62 + 0.07 * k)
        W_pop(root, f0)
    cam_track([dict(f=1, loc=(-3, -20, 3.5), tgt=(8, 0, 1.2), lens=34), dict(f=end, loc=(9, -30, 6), tgt=(9, 0, 1.0), lens=30), dict(f=N, loc=(9, -34, 7), tgt=(9, 0, 1.0), lens=30)])
    finish()


def shot_foot_d():
    """The gap shrinks: lead car brakes, follower reacts 1 s late and has to brake harder."""
    W.setup_world(sc)
    rw = W.ground_and_road(-80, 120, lanes=1)
    W.scenery(-80, 120, side_view=True, density=0.5, rw=rw, seed=8)
    fl = Fleet(None, [0, 1], mia=0, leo=1)
    lead, foll = fl.cars[0], fl.cars[1]
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35); mia.show(1, "smile"); mia.bake()
    leo = fl.kid(1, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"]}, s=1.35)
    t_brake, t_react = 0.22, 0.52
    leo.show(1, "smile"); leo.show(fb("foot4", t_react), "o"); leo.bake()
    # simple kinematics on a slowed clock (1 s of story = 0.08 of the shot)
    dur = N / 15.0
    def pos(f):
        tt = (f - 1) / 15.0 / dur * 8.0 - 1.5          # story seconds; brake at 2.0 s
        xl, vl = 0.0, 18.0
        x1, v1 = -30.0, 18.0
        dt = 0.05; tcur = -1.5
        a_l = -6.0
        while tcur < tt:
            al = a_l if (tcur >= 2.0 and vl > 0) else 0.0
            vl = max(0, vl + al * dt)
            a1 = 0.0
            if tcur >= 3.0 and v1 > 0:   # reacts 1 s later, brakes harder
                a1 = -9.0
            v1 = max(0, v1 + a1 * dt)
            xl += vl * dt; x1 += v1 * dt; tcur += dt
        return xl, x1, tcur
    def cb(f, t, x, v):
        xl, x1, tc = pos(f)
        lead["root"].location = (xl, 0, 0); foll["root"].location = (x1, 0, 0)
        for L in lead["lights"]:
            s_ = 1.0 if tc >= 2.0 else 0.001; L.scale = (s_, s_, s_)
        for L in foll["lights"]:
            s_ = 1.0 if tc >= 3.0 else 0.001; L.scale = (s_, s_, s_)
        gp = bar
        gap = xl - 2.25 - (x1 + 2.25)
        gp.location = (x1 + 2.25 + gap / 2, -3.2, 0.12); gp.scale = (max(gap, 0.01) / 10.0, 1, 1)
    bar = box("gapbar", 0, -3.2, 0.12, 10.0, 0.5, 0.12, "#FFC233", bevel=0.02)
    fl.extra.append(cb)
    def mid(f):
        xl, x1, tc = pos(f)
        c = (xl + x1) / 2
        return ((c + 4, -42, 7.0), (c, 0, 1.2), 34)
    cam_track(W.follow(1, N, mid, step=5))
    finish()


# ------------------------------------------------------------------ C: the model, the backward wave, the ring
def jam_center(case, t, thr=0.5):
    d = np.load(os.path.join(W.DATA, case + ".npz"))
    k = int(min(t / W.REC, d["V"].shape[0] - 1)); idx = np.where(d["V"][k] < thr * 18)[0]
    idx = idx[idx > 0]
    if len(idx) == 0:
        return X(case, 5, t)
    return float(d["X"][k][idx].mean())


def shot_model_a():
    case = BASE
    c0 = X(case, 0, 12.0)
    fl = line_world(case, [(c0 - 700, c0 + 300)], side=True, idx=range(0, 16), figures=range(0, 16), scen_density=0.6)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35)
    fl.tmap = tmap_from([(1, 1.0), (N, 12.0)])
    mia.show(1, "smile"); mia.show(int(N * 0.55), "o"); mia.show(int(N * 0.7), "smile"); mia.bake()
    # a paper bracket + "1.5 s" between car 3 and car 4 (the following gap)
    br = box("bracket", 0, -2.6, 0.2, 10.0, 0.4, 0.2, "#FFC233", bevel=0.03)
    tx = text("1.5 s gap", (0, -2.6, 5.5), 6.0, "#FFFFFF", 0.8, rot=(90, 0, 0))
    def cb(f, t, x, v):
        xa, xb = x[4] - 2.5, x[3] - 2.5 - 5.0 + 0.0
        L = max(1.0, (x[3] - 2.25) - (x[4] + 2.25)); mid = (x[3] - 2.25 + x[4] + 2.25) / 2
        br.location = (mid, -2.6, 0.2); br.scale = (L / 10.0, 1, 1)
        tx.location = (mid, -2.6, 5.5)
    fl.extra.append(cb)
    cx = lambda f: X(case, 3, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 70 - 40 * f / N, -75, 20), (cx(f) - 5, 0, 2), 34), step=8))
    finish()


def shot_model_b():
    case = BASE
    c0 = X(case, 0, 20.0)
    fl = line_world(case, [(c0 - 400, c0 + 100)], side=True, idx=range(0, 8), figures=range(0, 8), scen_density=0.7)
    fl.minlabels = True
    for i in range(0, 7):
        W.add_label(fl, i, size=6.5, dz=5.2, emit=1.2)
    fl.tmap = tmap_from([(1, 4.0), (N, 17.5)])
    stop = box("STOP", 0, -1.0, 9.5, 7.0, 0.3, 2.6, "#E8433F", bevel=0.1)
    stext = text("STOP", (0, -1.3, 9.5), 2.0, "#FFFFFF", 0.4, rot=(90, 0, 0))
    def cb(f, t, x, v):
        on = 1.0 if t > 15.75 else 0.001
        stop.scale = (on, on, on); stext.scale = (on, on, on)
        stop.location = (x[5], -1.0, 9.5); stext.location = (x[5], -1.3, 9.5)
    fl.extra.append(cb)
    def cam_f(f):
        p = (f - 1) / (N - 1)
        i = 0.3 + 4.8 * smooth(p)
        t = fl.tmap(f)
        k = int(t / W.REC)
        xs = fl.X[k]
        cx = float(np.interp(i, np.arange(len(xs)), -np.sort(-xs))) if False else float(np.interp(i, [0, 1, 2, 3, 4, 5, 6], [xs[0], xs[1], xs[2], xs[3], xs[4], xs[5], xs[6]]))
        return ((cx + 14, -58, 11), (cx - 4, 0, 3), 34)
    cam_track(W.follow(1, N, cam_f, step=6))
    finish()


def shot_model_c():
    case = BASE
    fl = line_world(case, [(-2200, 1200)], side=False, idx=range(0, 45), heat=True, halo=True, scen_density=0.4, mia=0)
    fl.tmap = tmap_from([(1, 13.0), (fb("model3", 1.0), 30.0), (N, 64.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 8, t) if f < fb("model4", 0.0) else X(case, 14, t)
        a = fb("model3", 1.0)
        # model3: close on the first stops; model4: pull back so Mia drives off the frame
        p = smooth((f - a) / max(1, N - a))
        h = 70 + 190 * p
        return ((xc - 10, -0.30 * h - 8, h), (xc - 10 + 0.0, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=6))
    finish()


def shot_back_a():
    case = BASE
    fl = line_world(case, [(-1100, 400)], side=False, idx=range(0, 100), heat=True, halo=True, scen_density=0.3)
    fl.tmap = tmap_from([(1, 55.0), (N, 125.0)])
    xc = jam_center(case, 90.0)
    arrows = [text("40 mph  >", (0, 0, 0.3), 14, "#FFFFFF", 0.6, rot=(0, 0, 0)), text("<  12 mph", (0, 0, 0.3), 14, "#FFFFFF", 0.6, rot=(0, 0, 0))]
    def cb(f, t, x, v):
        j = jam_center(case, t)
        arrows[0].location = (j + 120, -22, 0.4); arrows[1].location = (j - 35, 22, 0.4)
    fl.extra.append(cb)
    cam_track([dict(f=1, loc=(xc, -90, 300), tgt=(xc, 0, 0), lens=34), dict(f=N, loc=(xc - 20, -90, 300), tgt=(xc - 20, 0, 0), lens=34)])
    finish()


def stadium(xo):
    box("stand", xo, 7.0, 1.0, 40, 12, 2.0, "#B9814F")
    for r in range(3):
        box("step", xo, 3.0 + r * 3.2, 0.5 + r * 1.2, 40, 3.0, 1.0 + r * 2.4, ["#E7C99A", "#D9B77E", "#C9A468"][r])
    cut(rrect(xo, 12, 60, 14, 0), 20.0, "#BFE3F5", thick=0.3, jitter=0.0, tilt=0.0)
    ppl = []
    rnd = random.Random(3)
    cols = ["#E86F6B", "#6BB5E8", "#F4B860", "#8FD3A4", "#C9A0E8", "#F4A6B7", "#FFD36B"]
    for r in range(3):
        for k in range(17):
            x = xo - 16 + k * 2.0 + (r % 2); y = 1.6 + r * 3.2; z0 = 1.0 + r * 2.4
            root = K.empty(f"p{r}_{k}", (x, y, z0))
            c = rnd.choice(cols)
            box("b", 0, 0, 0.8, 0.9, 0.5, 1.3, c, bevel=0.1, parent=root)
            W.cyl("h", 0, 0, 1.85, 0.42, 0.8, rnd.choice(["#F6CFAE", "#D9A07A", "#A8714F"]), axis="z", parent=root)
            arms = []
            for sx in (-1, 1):
                piv_ = K.empty("arm", (sx * 0.55, 0, 1.3), parent=root)
                box("a", 0, 0, 0.5, 0.25, 0.25, 1.0, c, bevel=0.05, parent=piv_)
                arms.append(piv_)
            ppl.append((x, arms))
    return ppl


def shot_back_b():
    case = BASE
    fl = line_world(case, [(-1100, 400)], side=False, idx=range(30, 100), heat=True, halo=True, scen_density=0.3)
    xs = 8000.0
    ppl = stadium(xs)
    cut_f = fb("back2", 0.55)
    fl.tmap = tmap_from([(1, 96.0), (cut_f, 126.0), (N, 126.0)])
    wave_t0 = (cut_f + 8) / 15.0
    def cb(f, t, x, v):
        for (px, arms) in ppl:
            ph = (f / 15.0 - wave_t0) - (px - (xs - 17)) / 14.0
            up = max(0.0, math.sin(ph * 2 * math.pi / 1.6)) if 0 <= ph < 1.6 * 2 else 0.0
            for a, sgn in zip(arms, (-1, 1)):
                a.rotation_euler = (0, math.radians(sgn * (-165 * up)), 0)
    fl.extra.append(cb)
    def cf(f):
        j = jam_center(case, fl.tmap(f))
        return ((j, -22, 70), (j, 0, 0), 34)
    keys = W.follow(1, cut_f - 1, cf, step=6)
    keys += [dict(f=cut_f, loc=(xs, -26, 7), tgt=(xs, 0, 4.5), lens=34, cut=True), dict(f=N, loc=(xs, -24, 6), tgt=(xs, 0, 4.2), lens=34)]
    cam_track(keys)
    finish()


def shot_back_c():
    case = BASE
    fl = line_world(case, [(-1400, -300)], side=True, idx=range(86, 108), figures=range(86, 108), heat=True, leo=100, scen_density=0.8)
    leo = fl.kid(100, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("back3", 0.6), "o"); leo.bake()
    fl.tmap = tmap_from([(1, 128.0), (N, 166.0)])
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    def cf(f):
        p = (f - 1) / (N - 1)
        return ((c(f) - 20 + 14 * p, -26 + 10 * p, 9 - 5 * p), (c(f) + 10, 0, 1.5), 36)
    cam_track(W.follow(1, N, cf, step=6))
    finish()


def shot_back_d():
    case = BASE
    c0 = X(case, 100, 159.0)
    fl = line_world(case, [(c0 - 300, c0 + 200)], side=True, idx=range(92, 106), figures=range(92, 106), heat=True, leo=100)
    fl.tmap = lambda f: 159.0
    leo = fl.kid(100, "leo", {"a": dict(mood="o", arm_l=60, arm_r=60), "b": dict(mood="o", arm_l=60, arm_r=100),
                              "c": dict(mood="o", arm_l=100, arm_r=60), "d": dict(mood="smile", arm_l=20, arm_r=20)}, s=1.35)
    f = 1; seq = ["a", "b", "a", "c"]; k = 0
    while f < fb("back6", 0.0):
        leo.show(f, seq[k % 4]); k += 1; f += 5
    leo.show(fb("back6", 0.0), "d"); leo.bake()
    cam_track([dict(f=1, loc=(c0 + 6.0, -7.5, 2.2), tgt=(c0 - 0.2, 0, 1.55), lens=46), dict(f=N, loc=(c0 + 4.6, -6.5, 2.1), tgt=(c0 - 0.2, 0, 1.55), lens=46)])
    finish()


def shot_ring():
    W.setup_world(sc)
    R = 230.0 / (2 * math.pi)
    W.ring_track(R)
    for k in range(40):   # paper trees outside the track
        a = k * 2 * math.pi / 40; rr = R + 16 + 8 * (k % 3)
        W.cone("t", rr * math.cos(a), rr * math.sin(a), 0, 3.2, 8.0, "#4FA66A", n=7)
    fl = Fleet("ring", range(22), mia=None, leo=None, heat=True, halo=True)
    fl.ring_R = R
    fl.heat_thr = 0.75
    for i in range(22):  # heat reference speed for ring cars = 7 m/s start
        pass
    # flag "JAPAN 2008" at the edge
    box("pole", R + 14, -6, 4.0, 0.2, 0.2, 8.0, "#FFFFFF"); box("flag", R + 14, -9.4, 7.0, 0.1, 6.6, 2.4, "#F2F2F2")
    cut(circ(R + 14, 7.0, 0.8), -9.5, "#E8433F", thick=0.1, jitter=0.0, tilt=0.0).rotation_euler = (0, 0, 0)
    f2, f3, f4, f5 = fb("ring2", 0.0), fb("ring3", 0.0), fb("ring4", 0.0), fb("ring5", 0.0)
    fl.tmap = tmap_from([(1, 0.0), (f2, 2.0), (f3, 26.0), (f4, 48.0), (f5, 100.0), (N, 140.0)])
    marker = box("jam", 0, 0, 3.0, 1.0, 1.0, 6.0, "#E8433F", bevel=0.1)
    def cb(f, t, x, v):
        on = f >= f4 - 20
        k = int(min(t / W.REC, fl.V.shape[0] - 1)); idx = np.where(fl.V[k] < 2.0)[0]
        if on and len(idx):
            ang = np.angle(np.exp(2j * np.pi * (fl.X[k][idx] % 230.0) / 230.0).mean())
            marker.location = ((R + 9) * math.cos(ang), (R + 9) * math.sin(ang), 3.0); marker.scale = (1, 1, 1)
        else:
            marker.scale = (0.001,) * 3
    fl.extra.append(cb)
    cam_track([dict(f=1, loc=(R + 40, -70, 24), tgt=(R * 0.4, 0, 0), lens=36),
               dict(f=f2, loc=(0, -60, 110), tgt=(0, 0, 0), lens=34),
               dict(f=N, loc=(0, -35, 130), tgt=(0, 0, 0), lens=34)])
    finish()


def shot_ring_absorb():
    W.setup_world(sc)
    R = 230.0 / (2 * math.pi)
    W.ring_track(R)
    for k in range(40):
        a = k * 2 * math.pi / 40; rr = R + 16 + 8 * (k % 3)
        W.cone("t", rr * math.cos(a), rr * math.sin(a), 0, 3.2, 8.0, "#4FA66A", n=7)
    fl = Fleet("ring_absorb", range(22), mia=None, leo=0, heat=True, halo=True)
    fl.ring_R = R; fl.heat_thr = 0.75
    fl.tmap = tmap_from([(1, 40.0), (N, 120.0)])
    flag = text("1 smooth car", (0, -R - 14, 0.3), 9.0, "#FFFFFF", 0.7, rot=(0, 0, 0))
    cam_track([dict(f=1, loc=(0, -35, 130), tgt=(0, 0, 0), lens=34), dict(f=N, loc=(0, -30, 120), tgt=(0, 0, 0), lens=34)])
    finish()


# ------------------------------------------------------------------ D: react, gap, absorb, ending
def goggles_down(rig, s, f_on):
    """Leo pulls his goggles down over his eyes at frame f_on (paper lenses + strap, in front of the face layers)."""
    d = 0.014 * s
    R = 0.29 * s; hz = 0.6 * s + R * 0.98; ey = hz - R * 0.12
    objs = []
    for x in (-0.38, 0.38):
        for rr, col, k in ((R * 0.27, "#D9A93A", 7.0), (R * 0.2, "#BFE6F5", 7.4)):
            o = cut(circ(x * R, ey, rr, n=24), -k * d, col, thick=0.004, jitter=0.0, tilt=0.0); objs.append(o)
    objs.append(cut(rrect(0, ey, R * 2.15, R * 0.09, 0.0), -6.6 * d, "#3A3F4C", thick=0.004, jitter=0.0, tilt=0.0))
    for o in objs:
        o.parent = rig.rig; o.matrix_parent_inverse.identity()
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f_on - 1)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f_on)
    return objs


def leo_highway(case, t0, t1, cam_off, lens=44, who_vars=None, goggles_at=None, beats=(), idx=None, seat_leo=100, lookz=1.5):
    fl = line_world(case, [(X(case, seat_leo, t0) - 300, X(case, seat_leo, t1) + 300)], side=True,
                    idx=idx or range(max(0, seat_leo - 6), seat_leo + 4), figures=range(0, 200), leo=seat_leo, mia=None)
    leo = fl.kid(seat_leo, "leo", who_vars, s=1.35)
    fl.tmap = tmap_from([(1, t0), (N, t1)])
    return fl, leo


def shot_leo_goggles():
    case = BASE
    fl, leo = leo_highway(case, 159.0, 160.0, None, who_vars={"grin": LEO_V["grin"], "smile": LEO_V["smile"]})
    leo.show(1, "grin"); leo.bake()
    goggles_down(leo, 1.35, int(N * 0.45))
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 3.0 - 0.8 * f / N, -5.2, 2.15), (c(f) - 0.1, 0, 1.75), 46), step=4))
    finish()


def shot_leo_close():
    case = BASE
    fl, leo = leo_highway(case, 168.0, 176.0, None, who_vars={"grin": LEO_V["grin"], "o": LEO_V["o"], "smile": LEO_V["smile"], "happy": LEO_V["happy"]})
    leo.show(1, "o"); talk(leo, fb("react4", 0.1), fb("react4", 0.9), "o", "smile", 4); leo.show(fb("react5", 0.0), "smile"); leo.show(fb("react5", 0.6), "happy"); leo.bake()
    goggles_down(leo, 1.35, 1)
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 5.0, -8.0, 2.4), (c(f) - 0.1, 0, 1.6), 42), step=5))
    finish()


def shot_gap_a():
    case = "gap3"
    c0 = X(case, 10, 14.0)
    fl = line_world(case, [(c0 - 300, c0 + 400)], side=True, idx=range(6, 14), figures=range(6, 14), leo=10, mia=None)
    leo = fl.kid(10, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("gap1", 0.5), "o"); leo.show(fb("gap1", 0.75), "grin"); leo.bake()
    fl.tmap = tmap_from([(1, 2.0), (N, 14.0)])
    c = lambda f: X(case, 10, fl.tmap(f))  # noqa: E731
    # camera behind-left of Leo, looking ahead down the empty road between him and the next car
    cam_track(W.follow(1, N, lambda f: ((c(f) - 11, -9.0, 2.7), (c(f) + 45, 0, 1.2), 34), step=8))
    finish()


def shot_gap_b():
    case = "gap3"
    fl = line_world(case, [(-1200, 800)], side=False, idx=range(0, 20), heat=True, halo=True, scen_density=0.4, mia=0)
    fl.heat_thr = 0.965
    fl.tmap = tmap_from([(1, 3.0), (N, 38.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 4, t) - 25.0
        return ((xc, -55, 150), (xc, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=8))
    finish()


def shot_absorb_a():
    case = "absorb"
    c0 = X(case, 10, 16.0)
    fl = line_world(case, [(c0 - 300, c0 + 400)], side=True, idx=range(7, 14), figures=range(7, 14), leo=10, mia=None)
    leo = fl.kid(10, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "happy": LEO_V["happy"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("absorb1", 0.6), "happy"); leo.bake()
    fl.tmap = tmap_from([(1, 3.0), (N, 40.0)])
    c = lambda f: X(case, 10, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) - 18, -20, 6.5), (c(f) + 25, 0, 1.4), 34), step=8))
    finish()


def shot_absorb_c():
    case = "absorb"
    fl = line_world(case, [(-1400, 500)], side=False, idx=range(0, 60), heat=True, halo=True, leo=10, mia=None, scen_density=0.4)
    fl.heat_thr = 0.62
    fl.tmap = tmap_from([(1, 20.0), (N, 120.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 10, t) - 120
        return ((xc, -105, 230), (xc, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=8))
    finish()


def street_lamp(x, y):
    box("lamp_pole", x, y, 3.0, 0.2, 0.2, 6.0, "#4A4F5C")
    box("lamp_head", x, y, 6.2, 1.0, 0.7, 0.35, "#FFE2A0", emit=8.0)


def shot_end():
    case = "gap3"
    W.setup_world(sc, sky="#F7B27A", strength=0.75, sun_strength=3.4, sun_rot=(72, 0, 75), sun_color="#FFC890")
    lo, hi = X(case, 0, 14.0) - 400, X(case, 0, 30.0) + 300
    rw = W.ground_and_road(lo, hi, lanes=2, grass="#93BE7C")
    for xx in range(int(lo), int(hi), 45):
        street_lamp(xx, -rw / 2 - 1.0)
    W.scenery(lo, hi, side_view=True, density=0.5, rw=rw, seed=9)
    fl = Fleet(case, range(0, 9), lane_y={i: 2.2 for i in range(9)}, mia=0, leo=1, figures=range(0, 9))
    fl.lane_y[1] = -2.2
    fl.xshift[1] = X(case, 0, 0.0) - X(case, 1, 0.0)   # put Leo exactly beside Mia in the other lane
    fl.tmap = tmap_from([(1, 14.0), (N, 30.0)])
    fl.xshift[1] = 0.0
    fl.xshift = {1: 0.0}
    # constant offset so Leo sits beside Mia
    off = float(X(case, 0, 14.0) - X(case, 1, 14.0)); fl.xshift[1] = off
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "wave": MIA_V["wave"], "grin": MIA_V["grin"]}, s=1.35)
    for k, f in enumerate(range(fb("end1", 0.45), N, 9)):
        mia.show(f, "wave" if k % 2 == 0 else "grin")
    mia.show(1, "smile"); mia.bake()
    leo = fl.kid(1, "leo", {"smile": LEO_V["smile"], "happy": LEO_V["happy"]}, s=1.35, seat=(0.25, 0.0, 0.62))
    leo.show(1, "smile"); leo.show(fb("end1", 0.5), "happy"); leo.bake()
    c = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 2.5 - 14 * f / N, -13.5 + 2.5 * f / N, 2.4 + 1.2 * f / N), (c(f) - 1.0, 0, 1.4), 38), step=6))
    finish()


def shot_close():
    case = "gap3"
    W.setup_world(sc)
    c0 = X(case, 3, 6.0)
    lo, hi = c0 - 300, c0 + 500
    rw = W.ground_and_road(lo, hi, lanes=1)
    W.scenery(lo, hi, side_view=True, density=0.6, rw=rw, seed=4)
    fl = Fleet(case, range(2, 6), mia=3, leo=None, figures=(2, 3, 4, 5))
    fl.tmap = tmap_from([(1, 2.0), (N, 14.0)])
    one = dict(mood="smile", arm_l=40, arm_r=100); two = dict(mood="grin", arm_l=40, arm_r=120); three = dict(mood="happy", arm_l=40, arm_r=140)
    mia = fl.kid(3, "mia", {"idle": dict(mood="smile", arm_l=40, arm_r=40), "one": one, "two": two, "three": three}, s=1.35, seat=(-0.95, 0.0, 0.62))
    t0 = fb("close1", 0.55); st = (fb("close1", 0.95) - t0) // 3
    mia.show(1, "idle"); mia.show(t0, "one"); mia.show(t0 + st, "two"); mia.show(t0 + 2 * st, "three"); mia.show(fb("close1", 0.98), "idle"); mia.bake()
    c = lambda f: X(case, 3, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 3.5, -8.8 + 1.0 * f / N, 2.35), (c(f) - 0.6, 0, 1.55), 42), step=8))
    finish()


globals()["shot_" + SHOT]()
