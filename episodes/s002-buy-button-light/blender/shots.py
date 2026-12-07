"""s002 paper-diorama shots. blender -b -P shots.py -- OUT W H FRAMES BLENDER_EEVEE <shot>
Shots: record tap glass pool race blink datacenter twist ending. Rendered at 15 fps (stop-motion feel)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "blender"))
import bpy
import ff3d as K
import paper as P
from paper import cut, circ, rrect, keyv

out, w, h, N, extra = K.args()
SHOT = extra[0] if extra else "tap"
sc = K.setup(out, w, h, N, samples=int(os.environ.get("FF_SAMPLES", "16")))
sc.render.fps = 15
sc.render.use_overwrite = False; sc.render.use_placeholder = True   # resumable: skip frames already on disk
sc.eevee.use_shadow_high_bitdepth = True
sc.eevee.light_threshold = 0.001
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
TEX = os.path.join(HERE, "..", "..", "..", "blender", "tex")


def text(s, x, z, y, size, color="#FFFFFF", emit=0.0, align="CENTER"):
    bpy.ops.object.text_add(location=(x, y, z), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object; t.data.body = s; t.data.size = size; t.data.extrude = 0.008
    t.data.align_x = align; t.data.align_y = "CENTER"
    try:
        t.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    t.data.materials.append(P.pm(color, emit))
    return t


def pop(o, f, s=1.0, dur=4):
    """scale in with a little overshoot (stop-motion snap)."""
    for ff, k in ((f - 1, 0.001), (f, 0.001), (f + dur // 2, 1.15 * s), (f + dur, s)):
        o.scale = (k, k, k); o.keyframe_insert("scale", frame=ff)


def hide_until(o, f):
    o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f - 1)


def cam(loc, tgt, lens=36, f2=None, loc2=None, tgt2=None, fstop=2.2, focus=3.5):
    c, t = K.camera(loc, tgt, lens=lens)
    c.data.dof.use_dof = True; c.data.dof.focus_distance = focus; c.data.dof.aperture_fstop = fstop
    if f2:
        K.key_loc(c, 1, loc); K.key_loc(t, 1, tgt); K.key_loc(c, f2, loc2 or loc); K.key_loc(t, f2, tgt2 or tgt)
    return c, t


def house(x, z, y, s, body, roof, lit_at=None, seed=0):
    cut(rrect(x, z + 0.25 * s, 0.5 * s, 0.5 * s, 0.02), y, body)
    cut([(x - 0.32 * s, z + 0.48 * s), (x + 0.32 * s, z + 0.48 * s), (x, z + 0.8 * s)], y - 0.01, roof)
    wins = []
    for wx in (-0.12, 0.12):
        o = cut(rrect(x + wx * s, z + 0.3 * s, 0.11 * s, 0.11 * s, 0.01), y - 0.012, "#FFD66B", emit=3.0)
        wins.append(o)
        if lit_at is not None:
            pop(o, lit_at + (seed % 5) * 2, dur=2)
    cut(rrect(x, z + 0.08 * s, 0.1 * s, 0.16 * s, 0.02), y - 0.012, "#7A4E2D")
    return wins


def living_room():
    K.world(sc, K.hexc("#2B2236"), 0.25)
    cut(rrect(0, 2.2, 7, 5, 0.0), 2.6, "#E9D6C0")
    cut(rrect(0.7, 2.25, 1.3, 1.1, 0.06), 2.5, "#22305E")
    cut(circ(1.0, 2.5, 0.13), 2.45, "#FFF1CF", emit=1.0)
    P.stars(6, 0.15, 1.25, 1.85, 2.7, 2.45)
    for (x, z, ww, hh) in ((0.7, 2.82, 1.45, 0.08), (0.7, 1.68, 1.5, 0.09), (0.02, 2.25, 0.08, 1.2), (1.38, 2.25, 0.08, 1.2)):
        cut(rrect(x, z, ww, hh, 0.02), 2.4, "#FFF7EA")
    # framed picture + garland
    cut(rrect(-0.75, 2.35, 0.55, 0.42, 0.02), 2.45, "#C98B57"); cut(rrect(-0.75, 2.35, 0.45, 0.32, 0.02), 2.42, "#7FC8A9")
    cut(circ(-0.68, 2.33, 0.08), 2.4, "#FFC233")
    for i in range(9):
        cut(circ(-1.0 + i * 0.26, 2.95 - 0.06 * math.sin(i * 0.9), 0.04, n=6), 2.38, ("#F2545B", "#5CC98A", "#FFC233")[i % 3], emit=0.6)
    # floor + rug
    f = cut(rrect(0, 0, 9, 9, 0), -2.0, "#C9945E"); f.rotation_euler.x = math.radians(90); f.location.z = -0.01
    rg = cut(circ(0, 0.2, 0.9, sx=1.6), -0.3, "#D96B4A", thick=0.006); rg.rotation_euler.x = math.radians(90); rg.location.z = 0.0
    # sofa
    cut(rrect(0, 0.75, 2.1, 0.7, 0.18), 0.75, "#5B6FB5")          # back
    cut(rrect(0, 0.42, 2.3, 0.34, 0.1), 0.45, "#4A5DA0")          # seat front
    for x in (-1.08, 1.08):
        cut(rrect(x, 0.55, 0.28, 0.6, 0.12), 0.4, "#4A5DA0")
    cut(rrect(-0.55, 0.78, 0.55, 0.42, 0.14), 0.62, "#F6E7CF")    # cushion
    P.lights_warm(560)
    K.point("Lamp", (-1.3, 1.0, 1.9), 60, K.hexc("#FFD28A"), 0.2)


def tablet(x, z, y, parent=None):
    t = K.empty("Tablet", (x, 0, z)); bpy.context.view_layer.update()
    body = cut(rrect(x, z, 0.36, 0.26, 0.03), y, "#2A2C36", parent=t)
    scr = cut(rrect(x, z, 0.31, 0.21, 0.02), y - 0.008, "#8FD3FF", emit=2.5, parent=t)
    btn = cut(rrect(x, z - 0.03, 0.16, 0.06, 0.02), y - 0.014, "#FFC233", emit=1.5, parent=t)
    tx = text("BUY", x, z - 0.03, y - 0.02, 0.04, "#22252E"); P.attach(tx, t)
    return t, scr, btn


def sparks(cx, cz, y, f, n=10, r=0.35, color="#FFE08A"):
    for i in range(n):
        a = 2 * math.pi * i / n
        o = cut(circ(0, 0, 0.028, n=5), 0, color, emit=4.0, thick=0.004)
        o.location = (cx, y, cz); o.scale = (0.001,) * 3
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f - 1)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f)
        o.location = (cx + r * math.cos(a), y, cz + r * math.sin(a)); o.keyframe_insert("location", frame=f + 6)
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f + 9)


# ======================================================================================= shots
def shot_record():
    K.world(sc, K.hexc("#141B3A"), 0.4)
    cut(rrect(0, 2.0, 8, 6, 0), 3.2, "#1C2752")
    cut(circ(0.95, 3.4, 0.2), 3.1, "#FFF1CF", emit=1.5)
    P.stars(30, -1.3, 1.3, 2.0, 3.4, 3.1, seed=3)
    cut(circ(-0.9, 0.9, 1.3, sx=1.4), 2.4, "#2E4A6B")                     # far hills
    cut(circ(1.1, 0.7, 1.2, sx=1.5), 2.2, "#26405E")
    rnd = random.Random(7)
    cols = [("#F2545B", "#7A2E35"), ("#4FB6F0", "#1F5C85"), ("#FFC233", "#9C6B12"), ("#5CC98A", "#2B6B49"), ("#F6E7CF", "#B9814F")]
    k = 0
    for row, (y, z0, s, n) in enumerate(((1.8, 1.25, 0.42, 7), (1.2, 0.85, 0.55, 5), (0.6, 0.35, 0.7, 4))):
        for i in range(n):
            x = -1.3 + (2.6 / (n - 1)) * i + rnd.uniform(-0.08, 0.08)
            b, r = cols[(i + row) % len(cols)]
            house(x, z0, y, s, b, r, lit_at=4 + k * 2, seed=k); k += 1
    cut(circ(0, -0.75, 1.2, sx=1.9), 0.3, "#3F7D5A")                        # front hill
    # 'Buy' sparks rising from rooftops like fireflies
    for i in range(26):
        x = rnd.uniform(-1.2, 1.2); z = rnd.uniform(0.6, 1.4); f0 = rnd.randint(10, 60)
        o = cut(circ(0, 0, 0.03, n=5), 0, "#FFE08A", emit=5.0, thick=0.004)
        o.location = (x, 1.0, z); o.keyframe_insert("location", frame=f0)
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f0 - 1); o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f0)
        o.location = (x + rnd.uniform(-0.2, 0.2), 1.0, z + rnd.uniform(1.2, 2.0)); o.keyframe_insert("location", frame=f0 + 30)
    t1 = text("$15.6 BILLION", 0, 2.55, 0.2, 0.26, "#FFC233", emit=0.4); pop(t1, 38)
    t2 = text("IN ONE DAY", 0, 2.25, 0.2, 0.17, "#FFFFFF", emit=0.3); pop(t2, 76)
    K.area("Moon", (1.5, -2.0, 3.5), (0, 1, 1.3), 260, 2.0, K.hexc("#B9C8FF"))
    K.area("Warm", (-2.5, -2.5, 1.5), (0, 1, 1.0), 140, 2.0, K.hexc("#FFD9A0"))
    cam((0, -3.4, 1.7), (0, 1, 1.7), 34, N, (0, -2.9, 1.75), (0, 1, 1.8), fstop=2.8, focus=3.6)


MIA_V = {"hold": dict(mood="smile", arm_l=40, arm_r=40), "o": dict(mood="o", arm_l=40, arm_r=40),
         "tap": dict(mood="smile", arm_l=40, arm_r=70), "grin": dict(mood="grin", arm_l=40, arm_r=40),
         "blink": dict(mood="happy", arm_l=40, arm_r=40)}
LEO_V = {"grin": dict(mood="grin", arm_l=20, arm_r=20), "o": dict(mood="o", arm_l=20, arm_r=20),
         "happy": dict(mood="happy", arm_l=20, arm_r=20), "point": dict(mood="o", arm_l=20, arm_r=120)}


def kids_room():
    living_room()
    mia = P.AnimeRig("mia", -0.3, 0.3, 1.0, MIA_V)
    (hl, hr) = mia.hands["hold"]
    tx, tz = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2 + 0.06
    tab, scr, btn = tablet(tx, tz, min(hl[2], hr[2]) - 0.03)
    leo = P.AnimeRig("leo", 0.8, 0.2, 1.15, LEO_V)
    return mia, leo, tab, scr, btn, (tx, tz)


def shot_tap():
    mia, leo, tab, scr, btn, (tx, tz) = kids_room()
    leo.move(1, 0.8); leo.move(14, 0.8); leo.move(24, 0.0); leo.hop(24, dx=0.0)       # peeks in
    leo.show(1, "grin"); leo.show(28, "o"); leo.move(40, 0.0); leo.move(50, 0.9)          # ...and leaves
    tab.rotation_euler = (0, 0, 0); tab.keyframe_insert("rotation_euler", frame=24)
    tab.rotation_euler = (0, math.radians(-14), 0); tab.keyframe_insert("rotation_euler", frame=28)   # hide it
    tab.rotation_euler = (0, 0, 0); tab.keyframe_insert("rotation_euler", frame=48)
    mia.show(1, "hold"); mia.show(26, "o"); mia.show(46, "hold")
    f = 52                                                                                  # "Tap!"
    mia.show(f - 1, "tap"); mia.show(f + 2, "grin")
    btn.scale = (1, 1, 1); btn.keyframe_insert("scale", frame=f - 1)
    btn.scale = (0.85, 1, 0.8); btn.keyframe_insert("scale", frame=f); btn.scale = (1, 1, 1); btn.keyframe_insert("scale", frame=f + 2)
    sparks(tx, tz, 0.0, f, 12, 0.32)
    mia.show(62, "o"); mia.show(88, "blink"); mia.show(90, "hold")
    q = text("?", 0.3, 1.85, 0.05, 0.45, "#FFC233", emit=0.5); pop(q, 62)
    mia.bake(); leo.bake()
    cam((0, -3.0, 1.15), (0, 0.6, 1.1), 36, N, (-0.1, -2.4, 1.05), (-0.1, 0.6, 1.0), focus=2.7)


def shot_ending():
    mia, leo, tab, scr, btn, (tx, tz) = kids_room()
    leo.move(1, 0.8); leo.move(20, 0.8); leo.move(36, -0.1); leo.hop(36, dx=-0.1)
    leo.show(1, "grin")
    for k, fr in enumerate(range(40, 58, 3)):
        leo.show(fr, "o" if k % 2 == 0 else "grin")
    leo.show(58, "point"); leo.show(70, "happy"); leo.show(72, "grin")
    tab.scale = (1, 1, 1); tab.keyframe_insert("scale", frame=30)
    tab.scale = (1, 1, 0.08); tab.keyframe_insert("scale", frame=33)                       # slam it shut
    mia.show(1, "hold"); mia.show(31, "o"); mia.show(34, "grin"); mia.show(60, "hold"); mia.show(74, "blink"); mia.show(76, "grin")
    mia.hop(33, 0.04, 4)
    gift = cut(rrect(-0.95, 0.7, 0.3, 0.28, 0.02), 0.5, "#F2545B")
    rib = cut(rrect(-0.95, 0.7, 0.05, 0.28, 0.0), 0.49, "#FFC233")
    hide_until(gift, 80); pop(gift, 80); hide_until(rib, 80); pop(rib, 80)
    mia.bake(); leo.bake()
    cam((0, -3.4, 1.2), (0, 0.6, 1.15), 34, N, (0, -3.1, 1.2), (0.05, 0.6, 1.15), focus=3.2)


def shot_glass():
    K.world(sc, K.hexc("#1C2752"), 0.3)
    cut(rrect(0, 3.5, 8, 4, 0), 3.0, "#8FC9F0")                               # sky
    cut(rrect(0, 1.7, 8, 0.2, 0), 1.0, "#5CC98A")                              # grass strip
    for i, (z, c) in enumerate(((1.25, "#B9814F"), (0.75, "#9A6A44"), (0.25, "#7A4E2D"), (-0.3, "#5E3B22"), (-1.2, "#4A2E1B"))):
        cut(rrect(0, z, 8, 0.52, 0), 1.0 + 0.02 * i, c)
    for i in range(14):                                                        # pebbles
        r = random.Random(i)
        cut(circ(r.uniform(-1.3, 1.3), r.uniform(-0.4, 1.3), r.uniform(0.03, 0.07), n=7), 0.95, "#C9B79C")
    house(-0.75, 1.78, 1.05, 0.55, "#F6E7CF", "#F2545B")
    # glowing cable path (down from the house, across, down)
    path = [(-0.75, 1.8), (-0.75, 1.0), (0.2, 1.0), (0.2, 0.4), (1.4, 0.4)]
    for (a, b) in zip(path, path[1:]):
        x0, z0 = a; x1, z1 = b
        cut(rrect((x0 + x1) / 2, (z0 + z1) / 2, abs(x1 - x0) + 0.05, abs(z1 - z0) + 0.05, 0.02), 0.9, "#3A3F55")
        cut(rrect((x0 + x1) / 2, (z0 + z1) / 2, abs(x1 - x0) + 0.015, abs(z1 - z0) + 0.015, 0.0), 0.88, "#FFE08A", emit=2.0)
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]; total = sum(seg)
    for p in range(4):                                                         # light pulses
        o = cut(circ(0, 0, 0.045, n=12), 0, "#FFFFFF", emit=12.0, thick=0.004); o.location.y = 0.86
        f0 = 4 + p * 14
        for j in range(16):
            d = total * j / 15; acc = 0; x, z = path[0]
            for (a, b), L in zip(zip(path, path[1:]), seg):
                if d <= acc + L:
                    t = (d - acc) / L; x = a[0] + (b[0] - a[0]) * t; z = a[1] + (b[1] - a[1]) * t; break
                acc += L
            else:
                x, z = path[-1]
            o.location.x, o.location.z = x, z; o.keyframe_insert("location", frame=f0 + j * 2)
    # magnifier: a hair vs the glass thread
    mag = K.empty("Mag", (0.55, 0, 2.55)); bpy.context.view_layer.update()
    for o in (cut(circ(0.55, 2.55, 0.5), 0.3, "#FFF7EA"), cut(circ(0.55, 2.55, 0.46), 0.29, "#EAF4FB")):
        P.attach(o, mag)
    hair = [(0.2 + i * 0.035, 2.72 + 0.035 * math.sin(i * 0.7)) for i in range(21)]
    hair += [(x, z - 0.03) for (x, z) in reversed(hair)]
    P.attach(cut(hair, 0.27, "#5A3622"), mag)
    P.attach(cut(rrect(0.55, 2.42, 0.72, 0.028, 0.01), 0.27, "#FFE08A", emit=3.0), mag)
    for s_, z in (("HAIR", 2.84), ("GLASS FIBER", 2.28)):
        t = text(s_, 0.55, z, 0.25, 0.07, "#22252E"); P.attach(t, mag)
    hide_until(mag, 50); pop(mag, 50, dur=5)
    K.area("Sun", (-2.0, -2.5, 3.8), (0, 1, 1.2), 520, 1.5, K.hexc("#FFE9D0"))
    K.area("Fill", (2.5, -2.5, 1.0), (0, 1, 1.0), 120, 3.0, K.hexc("#B9C8FF"))
    cam((0, -3.5, 1.5), (0, 1, 1.5), 34, N, (0.1, -3.2, 1.4), (0.1, 1, 1.45), fstop=3.5, focus=3.8)


def shot_pool():
    K.world(sc, K.hexc("#0E2440"), 0.3)
    cut(rrect(0, 3.4, 8, 3.0, 0), 2.6, "#F6E7CF")                               # poolside wall
    for i in range(6):
        cut(rrect(-1.25 + i * 0.5, 2.5, 0.46, 0.46, 0.02), 2.55, "#E6F2F8")    # tiles
    water = [("#2D7FB8", 2.0), ("#3A93CF", 1.2), ("#4FB6F0", 0.4)]
    for c, y in water:
        cut(rrect(0, 0.9, 8, 2.3, 0), y, c)
    for i in range(10):
        r = random.Random(30 + i)
        b = cut(circ(0, 0, r.uniform(0.02, 0.05)), 0, "#E8F6FF", thick=0.004); b.location = (r.uniform(-0.5, 0.5), 0.15, r.uniform(0.2, 1.0))
        b.keyframe_insert("location", frame=1); b.location.z += 1.0; b.keyframe_insert("location", frame=N)
    leo = P.AnimeRig("leo", 0.0, 0.2, 1.0, {"a": dict(mood="o", arm_l=60, arm_r=60), "b": dict(mood="o", arm_l=85, arm_r=85),
                                            "g": dict(mood="grin", arm_l=120, arm_r=120)})
    for k, fr in enumerate(range(1, 40, 5)):
        leo.show(fr, "a" if k % 2 == 0 else "b")
    leo.show(42, "g"); leo.move(1, 0, 0.5); leo.move(N, 0, 0.6); leo.bake()
    # sight lines up to the surface at a low angle
    for sx in (-1, 1):
        ln = cut(rrect(0, 0, 0.9, 0.012, 0), 0.0, "#FFFFFF", emit=2.0, thick=0.004)
        ln.location = (sx * 0.45, 0.1, 1.85); ln.rotation_euler.y = math.radians(sx * 30)
        hide_until(ln, 18); pop(ln, 18)
    # the surface: plain water line, then a silver mirror sweeps across
    cut(rrect(0, 2.06, 8, 0.07, 0), 0.05, "#BFE8FF")
    mir = cut(rrect(0, 2.06, 3.0, 0.1, 0.0), 0.03, "#FFFFFF", mat=K.mat("Mirror", K.hexc("#E8EEF5"), rough=0.08, metal=1.0, emit=0.6))
    mir.scale = (0.001, 1, 1); mir.keyframe_insert("scale", frame=30); mir.scale = (1, 1, 1); mir.keyframe_insert("scale", frame=40)
    # reflected Leo (faint, upside down above the line)
    t = text("MIRROR!", 0, 2.45, 0.0, 0.2, "#FFC233", emit=0.4); hide_until(t, 44); pop(t, 44)
    K.area("Top", (0, -2.0, 4.0), (0, 1, 1.5), 400, 3.0, K.hexc("#DFF2FF"))
    cam((0, -3.3, 1.55), (0, 1, 1.6), 34, N, (0, -3.0, 1.6), (0, 1, 1.65), focus=3.3)


def skyline(cx, z, y, s, color, seed):
    r = random.Random(seed)
    x = cx - 0.6 * s
    while x < cx + 0.6 * s:
        bw = r.uniform(0.1, 0.2) * s; bh = r.uniform(0.25, 0.75) * s
        cut(rrect(x + bw / 2, z + bh / 2, bw, bh, 0.005), y, color)
        for wz in range(int(bh / (0.08 * s))):
            if r.random() < 0.5:
                cut(rrect(x + bw / 2, z + 0.06 * s + wz * 0.08 * s, bw * 0.4, 0.03 * s, 0), y - 0.006, "#FFD66B", emit=2.0, thick=0.004)
        x += bw + 0.015 * s


def shot_race():
    K.world(sc, K.hexc("#1C2752"), 0.3)
    cut(rrect(0, 1.9, 8, 8, 0), 2.0, "#CFE6C9")                                  # map paper
    for i in range(8):
        r = random.Random(50 + i)
        cut(circ(r.uniform(-1, 1), r.uniform(0.2, 3.2), r.uniform(0.15, 0.3), sx=1.4), 1.98, "#A9D4A0")
    lake = cut(circ(-0.55, 2.6, 0.3, sx=1.6), 1.97, "#7FC0E8")
    road = [(-0.3, 0.5), (0.4, 1.0), (-0.2, 1.6), (0.5, 2.2), (0.1, 2.9)]
    for (a, b) in zip(road, road[1:]):
        L = math.dist(a, b); ang = math.atan2(b[1] - a[1], b[0] - a[0])
        o = cut(rrect(0, 0, L + 0.08, 0.09, 0.04), 1.96, "#8A8F9E"); o.location.x = (a[0] + b[0]) / 2; o.location.z = (a[1] + b[1]) / 2
        o.rotation_euler.y = -ang
    skyline(-0.3, 0.32, 1.9, 0.8, "#4A5DA0", 1); skyline(0.1, 2.95, 1.9, 0.7, "#B5536B", 2)
    for s_, x, z in (("NEW YORK", -0.3, 0.2), ("CHICAGO", 0.1, 3.55)):
        text(s_, x, z, 1.96, 0.13, "#22252E")
    # toy car: crawls a tiny bit along the first road segment
    car = K.empty("Car", (-0.3, 1.8, 0.5)); bpy.context.view_layer.update(); car.scale = (2.2, 2.2, 2.2); bpy.context.view_layer.update()
    for o in (cut(rrect(-0.3, 0.52, 0.16, 0.07, 0.03), 1.8, "#F2545B"), cut(rrect(-0.31, 0.57, 0.09, 0.05, 0.02), 1.79, "#FFE8E0"),
              cut(circ(-0.35, 0.48, 0.022), 1.78, "#22252E"), cut(circ(-0.25, 0.48, 0.022), 1.78, "#22252E")):
        P.attach(o, car)
    car.location = (-0.3, 1.8, 0.5); car.keyframe_insert("location", frame=1)
    car.location = (-0.22, 1.8, 0.55); car.keyframe_insert("location", frame=N)
    tc = text("HALF A DAY", -0.55, 1.05, 1.9, 0.12, "#F2545B"); hide_until(tc, 42); pop(tc, 42)
    # the light: a streak that snaps NY -> Chicago in 2 frames
    f = 64
    streak = cut(rrect(0, 0, 2.6, 0.03, 0.01), 0, "#FFF3B0", emit=10.0, thick=0.004)
    streak.location = (-0.1, 1.75, 1.6); streak.rotation_euler.y = -math.atan2(2.6, 0.4)
    streak.scale = (0.001, 1, 1); streak.keyframe_insert("scale", frame=f - 1)
    streak.scale = (1, 1, 1); streak.keyframe_insert("scale", frame=f + 1)
    sparks(0.1, 2.95, 1.7, f + 2, 12, 0.3)
    tl = text("0.006 SECONDS", 0.55, 3.25, 1.7, 0.09, "#FFC233", emit=0.4); hide_until(tl, f + 4); pop(tl, f + 4)
    K.area("Key", (-2, -2.5, 4.5), (0, 1, 1.6), 560, 2.0, K.hexc("#FFF0DC"))
    cam((0, -3.6, 1.75), (0, 1.9, 1.85), 36, N, (0, -3.3, 1.8), (0, 1.9, 1.9), fstop=4.0, focus=5.3)


def shot_blink():
    K.world(sc, K.hexc("#141B3A"), 0.3)
    cut(rrect(0, 1.5, 8, 6, 0), 2.0, "#22305E")
    leo = P.AnimeRig("leo", 0.0, 0.5, 2.2, {"open": dict(mood="o", arm_l=20, arm_r=20), "shut": dict(mood="happy", arm_l=20, arm_r=20)})
    leo.move(1, 0, -1.05); leo.show(1, "open"); leo.show(8, "shut"); leo.show(36, "open"); leo.bake()
    # light streaks zipping behind him, 10 times
    for i in range(10):
        f = 6 + i * 3
        o = cut(rrect(0, 0, 1.4, 0.025, 0.01), 0, "#FFF3B0", emit=10.0, thick=0.004)
        z = 1.4 + (i % 5) * 0.22; o.location = (-2.0 if i % 2 == 0 else 2.0, 1.5, z)
        o.keyframe_insert("location", frame=f); o.location.x *= -1; o.keyframe_insert("location", frame=f + 2)
        n = text(str(i + 1), 0.55, 2.95, 0.3, 0.22, "#FFC233", emit=0.5)
        n.scale = (0.001,) * 3; n.keyframe_insert("scale", frame=1); n.keyframe_insert("scale", frame=f - 1)
        n.scale = (1, 1, 1); n.keyframe_insert("scale", frame=f)
        if i < 9:
            n.keyframe_insert("scale", frame=f + 2); n.scale = (0.001,) * 3; n.keyframe_insert("scale", frame=f + 3)
    tb = text("ONE BLINK", -0.55, 2.95, 0.3, 0.11, "#FFFFFF"); pop(tb, 3)
    K.area("Key", (-1.5, -2.5, 3.0), (0, 0.5, 1.4), 420, 1.5, K.hexc("#FFE2BE"))
    K.area("Rim", (1.8, 1.0, 2.5), (0, 0.5, 1.4), 200, 1.0, K.hexc("#8FB6FF"))
    cam((0, -2.9, 1.7), (0, 0.5, 1.75), 36, focus=3.4)


def shot_datacenter():
    K.world(sc, K.hexc("#0B1226"), 0.4)
    cut(rrect(0, 2.0, 9, 6, 0), 4.0, "#13204A")
    rnd = random.Random(9)
    for row, y in enumerate((3.2, 2.4, 1.6, 0.8)):
        sp = 0.42 + row * 0.08
        for side in (-1, 1):
            for k in range(4 - row // 2):
                x = side * (0.35 + k * sp * 0.9)
                hh = 1.5 - row * 0.15
                cut(rrect(x, hh / 2 + 0.05, sp * 0.8, hh, 0.02), y, "#2E3448")
                for j in range(7):
                    led = cut(circ(x - sp * 0.25 + (j % 3) * sp * 0.12, 0.25 + j * hh / 8, 0.018, n=8), y - 0.01,
                              rnd.choice(["#5BE49B", "#4CC9F0", "#5BE49B", "#FFB020"]), emit=6.0, thick=0.004)
                    for f in range(1, N, rnd.randint(3, 7)):
                        led.scale = (1, 1, 1) if rnd.random() < 0.7 else (0.001,) * 3; led.keyframe_insert("scale", frame=f)
                        for fc in (led.animation_data.action.fcurves if led.animation_data else []):
                            for kp in fc.keyframe_points:
                                kp.interpolation = "CONSTANT"
    # the order arrives: a pulse flies in, a card pops "GOT IT"
    o = cut(circ(0, 0, 0.06, n=12), 0, "#FFFFFF", emit=14.0, thick=0.004)
    o.location = (-1.4, 0.3, 1.0); o.keyframe_insert("location", frame=10); o.location = (0, 0.3, 1.1); o.keyframe_insert("location", frame=16)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=16); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=18)
    sparks(0, 1.1, 0.25, 17, 12, 0.3, "#5BE49B")
    card = K.empty("Card", (0, 0, 1.45)); bpy.context.view_layer.update()
    for c in (cut(rrect(0, 1.45, 1.1, 0.42, 0.08), 0.0, "#5BE49B"), cut(rrect(0, 1.45, 1.02, 0.34, 0.06), -0.008, "#FFFFFF")):
        P.attach(c, card)
    P.attach(text("GOT IT!", 0, 1.45, -0.02, 0.16, "#1F7A4C"), card)
    hide_until(card, 40); pop(card, 40, dur=5)
    K.area("Blue", (0, -2.0, 3.5), (0, 2, 1.0), 420, 3.0, K.hexc("#7FB2FF"))
    K.point("Glow", (0, 0.5, 0.8), 30, K.hexc("#5BE49B"), 0.3)
    cam((0, -2.8, 1.1), (0, 2, 1.25), 30, N, (0, -2.2, 1.15), (0, 2, 1.3), fstop=3.0, focus=3.0)


def shot_twist():
    K.world(sc, K.hexc("#0B1226"), 0.4)
    cut(rrect(0, 2.0, 9, 6, 0), 3.5, "#141B3A")
    P.stars(40, -1.5, 1.5, 0.5, 3.6, 3.4, seed=5)
    # Earth: real texture, papery roughness
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.62, location=(0, 1.2, 2.25))
    earth = bpy.context.object
    for p in earth.data.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("Earth"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.9
    tx = m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX, "earth_atmos_2048.jpg"))
    m.node_tree.links.new(tx.outputs["Color"], b.inputs["Base Color"]); earth.data.materials.append(m)
    earth.rotation_euler = (math.radians(15), 0, 0); earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (math.radians(15), 0, math.radians(25)); earth.keyframe_insert("rotation_euler", frame=N)
    # orbiting light: 5 laps in 1 second (15 frames at 15 fps) -> 1 lap per 3 frames, drawn as a ring trail
    ring = K.empty("Orbit", (0, 1.2, 2.25)); ring.rotation_euler = (math.radians(70), math.radians(15), 0)
    bpy.context.view_layer.update()
    for i in range(36):
        a = 2 * math.pi * i / 36
        d = K.sphere((0.72 * math.cos(a), 0.72 * math.sin(a) + 1.2 - 1.2, 0), 0.012, K.mat("Trail", K.hexc("#FFF3B0"), emit=8.0), seg=8)
        d.parent = ring
    head = K.sphere((0.72, 0, 0), 0.04, K.mat("LightHead", (1, 1, 0.9, 1), emit=40.0)); head.parent = ring
    spin = K.empty("Spin", (0, 0, 0)); spin.parent = ring; head.parent = spin
    spin.rotation_euler.z = 0; spin.keyframe_insert("rotation_euler", frame=1)
    spin.rotation_euler.z = 2 * math.pi * N / 3; spin.keyframe_insert("rotation_euler", frame=N)
    for fc in spin.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    t1 = text("5 LAPS", 0, 3.25, 0.3, 0.17, "#FFC233", emit=0.4); hide_until(t1, 20); pop(t1, 20)
    t2 = text("IN 1 SECOND", 0, 3.02, 0.3, 0.1, "#FFFFFF", emit=0.3); hide_until(t2, 26); pop(t2, 26)
    # road + delivery truck with the box (barely moves)
    cut(rrect(0, 0.55, 6, 0.16, 0), 0.6, "#3A3F55")
    for i in range(8):
        cut(rrect(-1.4 + i * 0.4, 0.55, 0.16, 0.025, 0), 0.59, "#FFE08A", thick=0.004)
    truck = K.empty("Truck", (0, 0, 0)); bpy.context.view_layer.update()
    for o in (cut(rrect(-0.3, 0.83, 0.62, 0.42, 0.04), 0.5, "#F6E7CF"), cut(rrect(0.13, 0.76, 0.26, 0.28, 0.05), 0.5, "#4FB6F0"),
              cut(rrect(0.16, 0.82, 0.14, 0.1, 0.02), 0.49, "#DFF2FF"), cut(circ(-0.42, 0.6, 0.08), 0.48, "#22252E"),
              cut(circ(0.1, 0.6, 0.08), 0.48, "#22252E"), cut(rrect(-0.3, 0.86, 0.22, 0.2, 0.01), 0.48, "#C98B57"),
              cut(rrect(-0.3, 0.86, 0.04, 0.2, 0.0), 0.47, "#F2545B")):
        P.attach(o, truck)
    truck.location = (-0.6, 0, 0); truck.keyframe_insert("location", frame=1)
    truck.location = (-0.52, 0, 0); truck.keyframe_insert("location", frame=N)
    tt = text("THE SLOW PART", 0.25, 1.35, 0.3, 0.1, "#F2545B"); hide_until(tt, 44); pop(tt, 44)
    K.area("Sun", (-2.5, -2.5, 3.0), (0, 1, 2.0), 520, 1.0, K.hexc("#FFF0DC"))
    K.area("Fill", (2.5, -2.0, 1.0), (0, 1, 1.0), 120, 3.0, K.hexc("#B9C8FF"))
    cam((0, -3.4, 1.9), (0, 1.2, 1.9), 34, N, (0, -3.1, 1.75), (0, 1.2, 1.7), fstop=4.0, focus=4.0)


globals()["shot_" + SHOT]()

still = os.environ.get("FF_STILL")
if still:
    sc.frame_set(int(still)); sc.render.filepath = f"{out}/{SHOT}_{still}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
