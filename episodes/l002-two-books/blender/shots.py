"""L002 two-books diorama shots.  blender -b -P shots.py -- OUT W H FRAMES BLENDER_EEVEE <shot>
env FF_MANIFEST (marks from real narration), FF_RANGE=a-b, FF_STILL=n.  15 fps.  Flat layered paper, units ~ metres."""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(HERE, "..")
L1 = os.path.join(HERE, "..", "..", "l001-phantom-traffic", "blender")
sys.path.insert(0, EP); sys.path.insert(0, L1); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "blender"))
import bpy
import world as W
import ff3d as K
import paper as P
from paper3d import cut, circ, rrect
from world import cam_track

import plan as PLAN
out, w, h, N, extra = K.args()
SHOT = extra[0] if extra else "hook"
_man = json.load(open(os.environ["FF_MANIFEST"])) if os.environ.get("FF_MANIFEST") else PLAN.build("estimate")
_me = next(s_ for s_ in _man["shots"] if s_["name"] == SHOT)
MARKS = _me["marks"]; N = _me["frames"]
import re
_txt = open(os.path.join(EP, "episode.yaml"), encoding="utf-8").read()
SAY = {m.group(1): m.group(2).lower() for m in re.finditer(r'\{id: (\w+), say: "(.*?)"(?:, |\})', _txt)}
sc = K.setup(out, w, h, N, samples=int(os.environ.get("FF_SAMPLES", "12")))
sc.render.fps = 15
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.eevee.light_threshold = 0.001
sc.eevee.use_gtao = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.15
sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.03; sc.eevee.bloom_threshold = 0.95

MIA_V = {"idle": dict(mood="smile", arm_l=40, arm_r=40), "o": dict(mood="o", arm_l=40, arm_r=40), "grin": dict(mood="grin", arm_l=40, arm_r=40),
         "pull": dict(mood="o", arm_l=75, arm_r=75), "happy": dict(mood="happy", arm_l=40, arm_r=40), "wave": dict(mood="grin", arm_l=40, arm_r=130)}
LEO_V = {"idle": dict(mood="smile", arm_l=20, arm_r=20), "o": dict(mood="o", arm_l=20, arm_r=20), "grin": dict(mood="grin", arm_l=20, arm_r=20),
         "hold": dict(mood="smile", arm_l=60, arm_r=60), "happy": dict(mood="happy", arm_l=20, arm_r=20), "point": dict(mood="o", arm_l=20, arm_r=120)}

NAVY, RED, CREAM, BLUE_P, PINK_P = "#2A3F8F", "#D9453F", "#FBF1DC", "#BFE0F7", "#F7C6CF"


def fb(beat, p=0.0):
    a, b = MARKS[beat]
    return int(round(a + (b - a) * p))


def fw(beat, needle, lead_p=0.0):
    """frame at which `needle` is spoken in `beat` (by character position)"""
    txt = SAY[beat]; i = txt.find(needle.lower())
    return fb(beat, max(0.0, min(0.97, (i / max(1, len(txt))) * 0.9 + lead_p))) if i >= 0 else fb(beat, 0.5)


def grp(name, loc=(0, 0, 0)):
    return K.empty(name, loc)


def piece(pts, y, color, g=None, thick=0.05):
    o = cut(pts, y, color, thick=thick, jitter=0.0, tilt=0.0)
    if g is not None:
        o.parent = g
    return o


def key(o, f, **kw):
    if "loc" in kw: o.location = kw["loc"]; o.keyframe_insert("location", frame=f)
    if "scale" in kw: o.scale = kw["scale"]; o.keyframe_insert("scale", frame=f)
    if "rot" in kw: o.rotation_euler = kw["rot"]; o.keyframe_insert("rotation_euler", frame=f)


def vis(o, f, on):
    k = 1.0 if on else 0.001
    key(o, f, scale=(k, k, k))
    if o.animation_data:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == "scale":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def lights(power=1.0):
    K.area("Key", (-4, -9, 9), (0, 0, 2), 1500 * power, 10, K.hexc("#FFF0D8")); K.area("Fill", (8, -9, 3), (0, 0, 2), 380 * power, 8, K.hexc("#D8E4FF"))


def room(wall="#F3E2C4", table="#C99A63", tz=1.0, x0=-14, x1=14):
    K.world(sc, K.hexc("#EAD9BC"), 0.9)
    piece(rrect(0, 4, x1 - x0, 14, 0), 4.0, wall, thick=0.2)                       # back wall
    piece(rrect(0, 0.5, x1 - x0, 1.0, 0), 3.9, "#E5CFA6", thick=0.1)               # skirting stripe
    piece(rrect(-8.5, 5.2, 3.0, 2.6, 0.08), 3.85, "#BFE4F7", thick=0.1)            # window
    piece(rrect(-8.5, 5.2, 0.1, 2.6, 0), 3.8, "#FFFFFF", thick=0.05); piece(rrect(-8.5, 5.2, 3.0, 0.1, 0), 3.8, "#FFFFFF", thick=0.05)
    piece(rrect(8.8, 4.8, 2.6, 1.8, 0.08), 3.85, "#F4B860", thick=0.1)               # poster
    piece(rrect(0, tz - 1.6, x1 - x0, 3.2, 0), -0.6, table, thick=0.25)             # table front
    piece(rrect(0, tz + 0.04, x1 - x0, 0.12, 0), -0.3, "#E6BE88", thick=0.18)       # table top edge


def img_plane(path, cx, cz, w, h, g):
    """upright textured plane (alpha) facing the camera, bottom edge at z=cz"""
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.scale = (w, h, 1); o.rotation_euler = (math.radians(90), 0, 0); o.location = (cx, -0.3, cz + h / 2)
    m = bpy.data.materials.new("img"); m.use_nodes = True; m.blend_method = "BLEND"
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path)
    em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs[0])
    o.data.materials.append(m)
    if g is not None:
        o.parent = g
    return o


def stack_img(gL, gR, cx, cz, width=4.8):
    h = width * 883 / 1040
    tex = os.path.join(HERE, "tex")
    img_plane(os.path.join(tex, "books_L.png"), cx - width / 4, cz - 0.05, width / 2, h, gL)
    img_plane(os.path.join(tex, "books_R.png"), cx + width / 4, cz - 0.05, width / 2, h, gR)


def stack(gL, gR, cx, cz, vertical, n, y0=0.0, half=1.7, spine=4.4, T=1.1, interleave=True, real=False):
    """two books face to face. u = long axis (book L/A at u<0, book R/B at u>0), v = stack axis (up). Covers, page blocks, sheets."""
    if real:
        return stack_img(gL, gR, cx, cz)
    def X(u, v):
        return (cx + v, cz - u) if vertical else (cx + u, cz + v)

    def poly(pts):
        return [X(u, v) for u, v in pts]
    for sgn, col, g in ((-1, NAVY, gL), (1, RED, gR)):
        u_sp, u_in = sgn * spine, sgn * half
        lo, hi = sorted((u_sp, u_in))
        piece(poly([(lo, -0.14), (hi, -0.14), (hi, 0.0), (lo, 0.0)]), y0 - 0.01, col, g)
        piece(poly([(lo, T), (hi, T), (hi, T + 0.14), (lo, T + 0.14)]), y0 - 0.01, col, g)
        s0, s1 = (u_sp, u_sp + 0.2) if sgn < 0 else (u_sp - 0.2, u_sp)
        piece(poly([(s0, -0.14), (s1, -0.14), (s1, T + 0.14), (s0, T + 0.14)]), y0 - 0.01, col, g)
        b0, b1 = sorted((s1 if sgn < 0 else s0, u_in))
        piece(poly([(b0, 0.0), (b1, 0.0), (b1, T), (b0, T)]), y0, CREAM, g)
        for q in range(1, 9):
            piece(poly([(b0, T * q / 9 - 0.012), (b1, T * q / 9 - 0.012), (b1, T * q / 9 + 0.012), (b0, T * q / 9 + 0.012)]), y0 - 0.015, "#D9C7A0", g, 0.01)
    nv = max(2, min(n, 22)); dz = T / nv
    for i in range(nv):
        v0 = i * dz; sgn = -1 if i % 2 == 0 else 1
        col, g = (BLUE_P, gL) if sgn < 0 else (PINK_P, gR)
        if interleave:
            a, b = -half, half
        else:
            a, b = (-half, -0.05) if sgn < 0 else (0.05, half)
        piece(poly([(a, v0), (b, v0), (b, v0 + dz * 0.8), (a, v0 + dz * 0.8)]), y0 - 0.02 - 0.004 * i, col, g, 0.02)


def kids(mia_x=-4.4, leo_x=4.4, y=1.6, s=3.2, mia_v=("idle", "pull", "o", "happy", "grin"), leo_v=("idle", "hold", "o", "happy", "grin")):
    mia = P.AnimeRig("mia", mia_x, y, s, {k: MIA_V[k] for k in mia_v})
    leo = P.AnimeRig("leo", leo_x, y, s, {k: LEO_V[k] for k in leo_v})
    return mia, leo


def finish():
    rng = os.environ.get("FF_RANGE")
    if rng:
        a, b = map(int, rng.split("-")); sc.frame_start, sc.frame_end = a, b
    still = os.environ.get("FF_STILL")
    if still:
        sc.frame_set(int(still)); sc.render.filepath = f"{out}/{SHOT}_{still}.png"; bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


def desk_scene(cam_a, cam_b=None, kid_s=3.2):
    room(); lights()
    gL, gR = grp("bookL"), grp("bookR")
    stack(gL, gR, 0, 1.0, False, 22, spine=3.3, half=1.3, T=1.5, real=True)
    mia, leo = kids(s=kid_s)
    return gL, gR, mia, leo


def tug(mia, leo, gL, gR, f0, n=4, amp=0.5, step=5):
    """Mia leans back n times; the books shiver but stay together."""
    mia.move(1, 0); mia.show(f0, "pull")
    for k in range(n):
        mia.move(f0 + k * step * 2, 0); mia.move(f0 + k * step * 2 + step, -amp)
        key(gL, f0 + k * step * 2 + step, loc=(-0.05, 0, 0)); key(gL, f0 + k * step * 2, loc=(0, 0, 0))
    mia.move(f0 + n * step * 2, 0); mia.show(f0 + n * step * 2 + 4, "o")
    key(gL, f0 + n * step * 2, loc=(0, 0, 0))


def shot_hook():
    gL, gR, mia, leo = desk_scene(None)
    mia.show(1, "idle"); leo.show(1, "hold"); tug(mia, leo, gL, gR, fb("hook1", 0.45))
    leo.show(fb("hook1", 0.7), "o"); mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(0, -12.5, 2.7), tgt=(0, 0, 2.4), lens=36), dict(f=N, loc=(0, -10.5, 2.5), tgt=(0, 0, 2.2), lens=36)])
    finish()


def shot_shuffle():
    gL, gR, mia, leo = desk_scene(None)
    mia.show(1, "idle"); leo.show(1, "hold"); mia.bake_later = True
    tug(mia, leo, gL, gR, fb("mia1", 0.55), n=3, amp=0.55)
    mia.show(fb("wrong1", 0.55), "idle"); leo.show(fb("wrong1", 0.2), "grin"); mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(-0.5, -11.5, 2.6), tgt=(-0.5, 0, 2.3), lens=36), dict(f=N, loc=(0.5, -9.8, 2.4), tgt=(0, 0, 2.1), lens=36)])
    finish()


def shot_air():
    gL, gR, mia, leo = desk_scene(None)
    mia.show(1, "idle"); leo.show(1, "idle"); leo.show(fb("leo1", 0.1), "point"); leo.show(fb("wrong2", 0.4), "o")
    mia.show(fb("wrong2", 0.6), "o"); mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(2.5, -11.5, 2.7), tgt=(1.5, 0, 2.3), lens=36), dict(f=fb("wrong2", 0.3), loc=(0, -8.5, 2.2), tgt=(0, 0, 2.0), lens=36),
               dict(f=N, loc=(0, -7.5, 2.1), tgt=(0, 0, 1.9), lens=36)])
    finish()


def shot_weird():
    room(); lights()
    gL, gR = grp("bookL"), grp("bookR")
    stack(gL, gR, 0, 1.0, False, 22, spine=2.4, half=1.0, T=1.2, real=True)
    mia = P.AnimeRig("mia", -1.8, 1.6, 3.8, {"o": MIA_V["o"], "grin": MIA_V["grin"], "idle": MIA_V["idle"]})
    leo = P.AnimeRig("leo", 1.8, 1.6, 3.8, {"o": LEO_V["o"], "grin": LEO_V["grin"], "idle": LEO_V["idle"]})
    mia.show(1, "idle"); leo.show(1, "idle")
    mia.show(fw("wrong3", "wildly"), "o"); leo.show(fw("wrong3", "wildly"), "o"); mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(0, -10.5, 3.0), tgt=(0, 0, 2.9), lens=36), dict(f=N, loc=(0, -8.8, 3.0), tgt=(0, 0, 2.9), lens=36)])
    finish()


def paper_car(g, cx, z, flip=1, col="#F4A6B7"):
    piece(rrect(cx, z + 0.45, 2.4, 0.8, 0.2), 0.3, col, g); piece(rrect(cx - 0.1 * flip, z + 1.0, 1.2, 0.55, 0.2), 0.3, "#BFE0F7", g)
    ws = []
    for dx in (-0.75, 0.75):
        ws.append(piece(circ(cx + dx, z + 0.2, 0.32), 0.25, "#333844", g))
        piece(circ(cx + dx, z + 0.2, 0.12), 0.2, "#CBD0DA", g)
    return ws


def paper_tank(g, cx, z, flip=1):
    piece(rrect(cx, z + 0.3, 3.0, 0.6, 0.28), 0.3, "#3F4638", g)
    piece(rrect(cx, z + 0.72, 2.3, 0.55, 0.12), 0.3, "#5C7A3B", g)
    piece(rrect(cx, z + 1.15, 1.3, 0.45, 0.2), 0.28, "#6E9345", g)
    piece(rrect(cx + 1.2 * flip, z + 1.2, 1.5, 0.12, 0.04), 0.27, "#46602D", g)


def rope(name, y, col="#D9B66F"):
    return cut([(0, -0.05), (1, -0.05), (1, 0.05), (0, 0.05)], y, col, thick=0.05, jitter=0.0, tilt=0.0, name=name)


def rope_set(o, f, p0, p1):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz); ang = math.atan2(dz, dx)
    o.location = (p0[0], o.location.y, p0[1]); o.scale = (L, 1, 1); o.rotation_euler = (0, -ang, 0)
    for p in ("location", "scale", "rotation_euler"):
        o.keyframe_insert(p, frame=f)


def shot_tow():
    K.world(sc, K.hexc("#CFE8F7"), 0.9)
    piece(rrect(0, 4, 40, 14, 0), 4.0, "#BFE4F7", thick=0.2)
    for hx, hz, hr, c in ((-7, 0.6, 3.2, "#8FD3A4"), (3, 0.3, 4.2, "#7FC8A9"), (9, 0.7, 3.0, "#8FD3A4")):
        piece(circ(hx, hz, hr, rz=hr * 0.55), 3.9, c, thick=0.12)
    piece(rrect(0, 0.6, 40, 1.2, 0), 1.0, "#9ACD7A", thick=0.2)
    piece(rrect(0, 0.45, 40, 0.9, 0), -0.4, "#7BB45F", thick=0.2)
    gL, gR = grp("bookL"), grp("bookR")
    stack(gL, gR, 0, 1.25, False, 22, spine=3.1, half=1.2, T=1.5, real=True)
    piece(rrect(0, 0.95, 8.4, 0.6, 0.08), 0.6, "#B98A5C", thick=0.15); piece(rrect(-3.4, 0.5, 0.5, 0.5, 0), 0.6, "#8A6240"); piece(rrect(3.4, 0.5, 0.5, 0.5, 0), 0.6, "#8A6240")
    asm = {}
    for side, sgn in (("L", -1), ("R", 1)):
        gc, gt = grp("car" + side), grp("tank" + side)
        ws = paper_car(gc, sgn * 5.9, 0.9, flip=sgn, col="#F4A6B7" if sgn < 0 else "#8FD3F4")
        paper_tank(gt, sgn * 5.2, 0.9, flip=-sgn)
        asm[side] = (gc, gt, ws)
        r = rope("rope" + side, -0.2)
        rope_set(r, 1, (sgn * 3.3, 2.0), (sgn * (5.9 - 1.2), 1.4))
        r.parent = gL if sgn < 0 else gR; key(r, 1, loc=r.location)
    tS = fb("hook2", 0.42)
    for side, sgn in (("L", -1), ("R", 1)):
        gc, gt, ws = asm[side]
        vis(gt, 1, False); vis(gt, tS, True); vis(gc, 1, True); vis(gc, tS, False)
        for k in range(0, tS, 4):
            key(gc, k + 1, loc=(sgn * 0.08 * (1 if (k // 4) % 2 else -1), 0, 0))
        key(gc, tS, loc=(0, 0, 0)); key(gt, tS, loc=(0, 0, 0))
        T1, T2 = tS + 6, tS + 34
        for g in (gt, gL if sgn < 0 else gR):
            key(g, T1, loc=(0, 0, 0)); key(g, T2, loc=(sgn * 2.6, 0, 0))
    cam_track([dict(f=1, loc=(0, -12.5, 2.5), tgt=(0, 0, 2.3), lens=30), dict(f=N, loc=(0, -12.0, 2.5), tgt=(0, 0, 2.3), lens=30)])
    finish()



# ------------------------------------------------------------------ bench: hanging books + bucket + coins
BENCH_DX = {0: 0.0, 1: 30.0, 2: 60.0, 3: 90.0}


def bench(i, n, interleave=True, zero=2.9):
    """books hang vertically from a hook; bucket under the lower book. returns (gA, gR, bucket group, coin factory)."""
    dx = BENCH_DX[i]
    gA, gB = grp(f"A{i}"), grp(f"B{i}")
    # back wall + beam
    if i == 0:
        piece(rrect(45, 4, 200, 14, 0), 4.0, "#EAD3A8", thick=0.2)
    piece(rrect(dx, 7.0, 9, 0.5, 0.05), 1.0, "#B98A5C", thick=0.2)
    piece(rrect(dx - 1.6, 6.5, 0.12, 0.8, 0), 0.9, "#555B6B", gA)                         # hook stem
    stack(gA, gB, dx, zero, True, n, spine=2.3, half=0.95, T=1.3, interleave=interleave)
    # clip at top of book A and at bottom of book B, bucket hung from B
    piece(rrect(dx, zero + 2.45, 1.6, 0.26, 0.06), 0.5, "#9AA3B5", gA)
    gb = grp(f"bucket{i}"); gb.parent = gB
    piece(rrect(dx, zero - 2.45, 1.6, 0.26, 0.06), 0.5, "#9AA3B5", gB)
    piece([(dx - 0.55, zero - 2.6), (dx + 0.5, zero - 2.6), (dx + 0.4, zero - 2.85), (dx - 0.4, zero - 2.85)], 0.3, "#999FAE", gb)
    piece([(dx - 0.9, zero - 2.85), (dx + 0.8, zero - 2.85), (dx + 0.6, zero - 4.0), (dx - 0.6, zero - 4.0)], 0.2, "#E8433F", gb)
    return gA, gB, gb, dx


def coin(dx, z0, z1, f0, f1, x=0.0, gb=None):
    o = piece(circ(dx + x, z0, 0.16), 0.15, "#FFC233", None, 0.05)
    key(o, 1, scale=(0.001,) * 3); key(o, f0 - 1, scale=(0.001,) * 3); key(o, f0, scale=(1, 1, 1), loc=(0, o.location.y, 0))
    key(o, f1, loc=(0, o.location.y, z1 - z0))
    key(o, f1 + 1, scale=(1, 1, 1))
    return o


def fall(gB, f0, dist=6.5, f1=None):
    f1 = f1 or f0 + 14
    key(gB, f0, loc=(0, 0, 0)); key(gB, f1, loc=(0, 0, -dist))


def shot_bench():
    K.world(sc, K.hexc("#EAD9BC"), 0.9); lights()
    A = bench(0, 2); B = bench(1, 20); C = bench(2, 100)
    for (gA, gB, gb, dx) in (A, B, C):
        pass
    gA, gB, gb, dx = A
    coin(dx, 5.2, 0.0, fw("test1", "one coin"), fw("test1", "one coin") + 12)
    fall(gB, fw("test1", "slide apart"))
    gA, gB, gb, dx = B
    t0 = fw("test1", "twenty pages")
    for k in range(5):
        coin(dx, 5.2, 0.0, t0 + 10 + k * 6, t0 + 22 + k * 6, x=(k - 2) * 0.12)
    fall(gB, fw("test1", "they slide"))
    gA, gB, gb, dx = C
    t1 = fb("test2", 0.12)
    for k in range(26):
        coin(dx, 5.2, 0.0, t1 + k * 3, t1 + 12 + k * 3, x=((k % 5) - 2) * 0.13)
    for k, f in enumerate(range(t1 + 20, N, 6)):                                    # the bucket swings
        key(gb, f, rot=(0, 0.04 * (1 if k % 2 else -1), 0)); key(gB, f, loc=(0, 0, -0.03 * min(k, 6)))
    cam_track([dict(f=1, loc=(0, -14, 2.9), tgt=(0, 0, 2.7), lens=36),
               dict(f=fw("test1", "twenty pages") - 8, loc=(30, -14, 2.9), tgt=(30, 0, 2.7), lens=36, cut=True),
               dict(f=fw("test1", "a hundred pages") - 6, loc=(60, -14, 2.9), tgt=(60, 0, 2.7), lens=36, cut=True),
               dict(f=N, loc=(60, -11.0, 2.2), tgt=(60, 0, 1.9), lens=36)])
    leo = P.AnimeRig("leo", -4.6, 1.6, 3.2, {"o": LEO_V["o"], "grin": LEO_V["grin"]}); leo.show(1, "grin"); leo.bake()
    finish()


def shot_unshuffle():
    K.world(sc, K.hexc("#EAD9BC"), 0.9); lights()
    D1 = bench(0, 100); D2 = bench(1, 8, interleave=False)
    tS = fb("leo3", 0.8)
    cam_track([dict(f=1, loc=(0, -14, 2.9), tgt=(0, 0, 2.7), lens=36), dict(f=tS, loc=(30, -14, 2.9), tgt=(30, 0, 2.7), lens=36, cut=True),
               dict(f=N, loc=(30, -12.0, 2.6), tgt=(30, 0, 2.4), lens=36)])
    coin(30.0, 5.2, 0.0, fw("test3", "one coin"), fw("test3", "one coin") + 12)
    fall(D2[1], fw("test3", "fall apart"))
    finish()



# ------------------------------------------------------------------ side cutaway: fanned sheets
def fan_state(gL, gR, factor, spine=4.2, n=12, cz=2.4, shift=0.0, y0=0.0):
    """sheets as thin slanted bars; the angle grows toward the top and bottom of the stack. factor scales the fan angle."""
    T = 1.7
    for sgn, col, g in ((-1, NAVY, gL), (1, RED, gR)):
        u_sp = sgn * spine
        lo, hi = sorted((u_sp, sgn * 1.6))
        piece([(lo, cz - 0.2), (hi, cz - 0.2), (hi, cz), (lo, cz)], y0 - 0.01, col, g)
        piece([(lo, cz + T), (hi, cz + T), (hi, cz + T + 0.2), (lo, cz + T + 0.2)], y0 - 0.01, col, g)
        s0, s1 = (u_sp, u_sp + 0.25) if sgn < 0 else (u_sp - 0.25, u_sp)
        piece([(s0, cz - 0.2), (s1, cz - 0.2), (s1, cz + T + 0.2), (s0, cz + T + 0.2)], y0 - 0.01, col, g)
    for i in range(n):
        sgn = -1 if i % 2 == 0 else 1
        col, g = (BLUE_P, gL) if sgn < 0 else (PINK_P, gR)
        v_mid = cz + T * (i + 0.5) / n
        c = (i + 0.5) / n - 0.5            # -0.5 .. 0.5
        u0 = sgn * (spine - 0.25); u1 = -sgn * 1.9
        v0 = cz + T * 0.5 + c * T * 0.55     # tight at the spine
        v1 = v_mid + c * 0.35 * factor        # fanned out where they overlap
        v0 = cz + T * 0.5 + (v_mid - cz - T * 0.5) * 0.55
        th = 0.07
        piece([(u0, v0), (u1, v1), (u1, v1 + th), (u0, v0 + th)], y0 - 0.02 - 0.004 * i, col, g, 0.02)


def shot_side():
    room(); lights()
    st = []
    for k, (factor, spine, shift) in enumerate(((1.0, 4.2, 0.0), (0.4, 4.2, 0.0))):
        gL, gR = grp(f"sL{k}"), grp(f"sR{k}")
        fan_state(gL, gR, factor, spine)
        st.append((gL, gR))
    (aL, aR), (bL, bR) = st
    t_pull = fb("why2", 0.18); t_back = fb("why3", 0.1)
    vis(aL, 1, True); vis(aR, 1, True); vis(bL, 1, False); vis(bR, 1, False)
    vis(bL, t_pull, True); vis(bR, t_pull, True); vis(aL, t_pull, False); vis(aR, t_pull, False)
    vis(bL, t_back, False); vis(bR, t_back, False); vis(aL, t_back, True); vis(aR, t_back, True)
    for f, dx in ((t_pull, 0.0), (t_pull + 10, -0.5), (t_pull + 22, -0.9)):
        key(bL, f, loc=(dx, 0, 0)); key(bR, f, loc=(-dx, 0, 0))
    mia = P.AnimeRig("mia", -6.0, 3.2, 2.6, {"idle": MIA_V["idle"], "pull": MIA_V["pull"]}); mia.show(1, "idle"); mia.show(t_pull, "pull"); mia.show(t_back, "idle")
    leo = P.AnimeRig("leo", 6.0, 3.2, 2.6, {"idle": LEO_V["idle"], "hold": LEO_V["hold"]}); leo.show(1, "idle"); leo.show(t_pull, "hold"); leo.show(t_back, "idle")
    mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(0, -11.5, 3.2), tgt=(0, 0, 3.2), lens=36), dict(f=N, loc=(0, -11.0, 3.2), tgt=(0, 0, 3.2), lens=36)])
    finish()


def shot_closer():
    room(); lights()
    gL, gR = grp("cL"), grp("cR")
    fan_state(gL, gR, 1.0, spine=4.2)
    g2L, g2R = grp("c2L"), grp("c2R")
    fan_state(g2L, g2R, 2.4, spine=3.0)
    t1 = fb("num3", 0.35)
    vis(gL, 1, True); vis(gR, 1, True); vis(g2L, 1, False); vis(g2R, 1, False); vis(g2L, t1 + 14, True); vis(g2R, t1 + 14, True); vis(gL, t1 + 14, False); vis(gR, t1 + 14, False)
    for f, dx in ((t1, 0.0), (t1 + 14, 0.0)):
        key(gL, f, loc=(dx, 0, 0)); key(gR, f, loc=(-dx, 0, 0))
    key(gL, t1 + 8, loc=(0.9, 0, 0)); key(gR, t1 + 8, loc=(-0.9, 0, 0))
    leo = P.AnimeRig("leo", -6.2, 3.2, 2.6, {"idle": LEO_V["idle"], "point": LEO_V["point"]}); leo.show(1, "idle"); leo.show(t1, "point"); leo.bake()
    cam_track([dict(f=1, loc=(0, -11.5, 3.2), tgt=(0, 0, 3.2), lens=36), dict(f=N, loc=(0, -11.0, 3.2), tgt=(0, 0, 3.2), lens=36)])
    finish()


def shot_finger():
    room(); lights()
    leo = P.AnimeRig("leo", 0.0, 1.6, 4.4, {"idle": LEO_V["idle"], "hold": dict(mood="grin", arm_l=75, arm_r=75), "o": LEO_V["o"]})
    leo.show(1, "idle"); leo.show(fb("leo4", 0.2), "hold"); leo.show(fb("why4", 0.0), "o"); leo.bake()
    tubes = []
    for k, (L, H) in enumerate(((3.2, 0.9), (4.6, 0.55))):
        g = grp(f"tube{k}")
        piece(rrect(0, 1.9, L, H, H / 2.2), -0.5, "#F4B860", g)
        for j in range(-int(L), int(L) + 1):
            x = j * 0.42
            if abs(x) < L / 2 - 0.2:
                piece([(x - 0.12, 1.9 - H / 2 + 0.03), (x + 0.12, 1.9 - H / 2 + 0.03), (x + 0.42, 1.9 + H / 2 - 0.03), (x + 0.18, 1.9 + H / 2 - 0.03)], -0.52, "#E8433F", g, 0.02)
        tubes.append(g)
    tP = fb("leo4", 0.55)
    vis(tubes[0], 1, True); vis(tubes[1], 1, False); vis(tubes[1], tP, True); vis(tubes[0], tP, False)
    cam_track([dict(f=1, loc=(0, -9.5, 2.6), tgt=(0, 0, 2.6), lens=36), dict(f=N, loc=(0, -8.2, 2.6), tgt=(0, 0, 2.6), lens=36)])
    finish()


def shot_board():
    K.world(sc, K.hexc("#EAD9BC"), 0.9); room(); lights()
    piece(rrect(0, 3.8, 9.6, 5.4, 0.15), 0.9, "#B98A5C", thick=0.3)
    piece(rrect(0, 3.8, 9.0, 4.8, 0.1), 0.8, "#2F5D50", thick=0.12)
    piece(rrect(0, 1.05, 9.6, 0.3, 0.05), 0.7, "#B98A5C", thick=0.3)
    leo = P.AnimeRig("leo", -6.1, 1.6, 3.2, {"idle": LEO_V["idle"], "point": LEO_V["point"], "grin": LEO_V["grin"]})
    leo.show(1, "grin"); leo.show(fb("num1", 0.3), "point"); leo.show(fb("num2", 0.55), "grin"); leo.bake()
    mia = P.AnimeRig("mia", 6.1, 1.6, 3.2, {"idle": MIA_V["idle"], "o": MIA_V["o"], "grin": MIA_V["grin"]})
    mia.show(1, "idle"); mia.show(fb("num2", 0.05), "o"); mia.show(fb("num2", 0.9), "grin"); mia.bake()
    for f, dz in ((fb("num2", 0.0), 0.0), (fb("num2", 0.9), 0.9)):
        mia.move(f, 0.0, dz)
    cam_track([dict(f=1, loc=(0, -14.5, 3.9), tgt=(0, 0, 3.7), lens=36), dict(f=N, loc=(0, -14.0, 3.9), tgt=(0, 0, 3.7), lens=36)])
    finish()


# ------------------------------------------------------------------ harbor: rope around a post
def harbor_base(boat_x0, boat_x1, t0, t1):
    K.world(sc, K.hexc("#CFE8F7"), 0.9); lights(1.1)
    piece(rrect(0, 4.5, 40, 14, 0), 4.0, "#BFE4F7", thick=0.2)
    for hx, hz, hr, c in ((-4, 2.6, 2.4, "#E9F4FB"), (6, 3.6, 3.0, "#E9F4FB")):
        piece(circ(hx, hz + 3, hr, rz=hr * 0.5), 3.9, c, thick=0.1)
    piece(rrect(2, 0.7, 30, 1.8, 0), 1.0, "#5BA9D6", thick=0.2)
    for xw in range(-12, 16, 3):
        piece(rrect(xw, 1.45, 1.8, 0.12, 0.05), 0.6, "#9AD0EE", thick=0.05)
    piece(rrect(-5.4, 0.9, 6.2, 0.9, 0), 0.5, "#B98A5C", thick=0.25)                 # dock
    for xp in (-7.6, -3.2):
        piece(rrect(xp, 0.4, 0.35, 1.2, 0), 0.5, "#8A6240", thick=0.2)
    post = grp("post"); piece(rrect(-3.7, 2.0, 0.55, 1.6, 0.2), 0.4, "#8A6240", post, 0.25)
    boat = grp("boat")
    piece([(-1.6, 1.6), (1.6, 1.6), (1.1, 1.0), (-1.1, 1.0)], 0.4, "#F4A6B7", boat, 0.25)
    piece([(0.0, 1.7), (0.0, 4.2), (1.3, 1.8)], 0.5, "#FFFFFF", boat, 0.05)
    piece([(-0.05, 1.7), (0.05, 1.7), (0.05, 4.3), (-0.05, 4.3)], 0.55, "#8A6240", boat, 0.05)
    key(boat, 1, loc=(boat_x0, 0, 0)); key(boat, N, loc=(boat_x1, 0, 0))
    key(boat, t0, loc=(boat_x0 + (boat_x1 - boat_x0) * 0.0, 0, 0))
    return post, boat


def shot_harbor_a():
    post, boat = harbor_base(2.2, 4.4, 1, N)
    mia = P.AnimeRig("mia", -4.4, 1.2, 2.8, {"idle": MIA_V["idle"], "pull": MIA_V["pull"], "o": MIA_V["o"]})
    mia.show(1, "idle"); mia.show(fb("sail1", 0.45), "pull"); mia.show(fb("sail1", 0.8), "o"); mia.bake()
    mia.move(1, 0, 0.8); mia.move(fb("sail1", 0.45), 0.0, 0.8); mia.move(N, 1.6, 0.8)
    r = rope("rope", 0.7)
    for f in range(1, N + 1, 3):
        bx = 2.2 + 2.2 * (f - 1) / max(1, N - 1)
        mx = -4.4 + (1.6 * max(0, f - fb("sail1", 0.45)) / max(1, N - fb("sail1", 0.45)))
        rope_set(r, f, (mx + 0.7, 2.0), (bx - 1.2, 1.5))
    cam_track([dict(f=1, loc=(0, -13.5, 3.0), tgt=(0, 0, 2.7), lens=36), dict(f=N, loc=(0.5, -12.5, 3.0), tgt=(0.5, 0, 2.7), lens=36)])
    finish()


def shot_harbor_b():
    post, boat = harbor_base(3.4, 3.6, 1, N)
    mia = P.AnimeRig("mia", -5.6, 1.2, 2.8, {"idle": MIA_V["idle"], "grin": MIA_V["grin"], "o": MIA_V["o"]}); mia.move(1, 0, 0.8)
    mia.show(1, "o"); mia.show(fb("sail2", 0.45), "idle"); mia.show(fb("sail3", 0.5), "grin"); mia.bake()
    # wraps around the post appear one by one (stop motion), rope runs hand -> post -> boat
    w1 = fw("sail2", "wrap the rope") if False else fb("sail1" if False else "sail2", 0.05)
    wraps = []
    for k in range(3):
        wr = grp(f"wrap{k}")
        piece([(-4.05, 1.4 + 0.33 * k), (-3.35, 1.4 + 0.33 * k + 0.12), (-3.35, 1.4 + 0.33 * k + 0.30), (-4.05, 1.4 + 0.33 * k + 0.18)], 0.2, "#D9B66F", wr, 0.08)
        vis(wr, 1, False); wraps.append(wr)
    tw = [fb("sail2", 0.12), fb("sail2", 0.3), fb("sail2", 0.5)]
    for wr, f in zip(wraps, tw):
        vis(wr, f, True)
    r1, r2 = rope("ropeA", 0.7), rope("ropeB", 0.7)
    rope_set(r1, 1, (-3.9, 2.0), (-4.0, 1.6)); rope_set(r2, 1, (-3.4, 1.6), (2.2, 1.5))
    r1.location = (-3.9, r1.location.y, 2.0)
    cam_track([dict(f=1, loc=(-1.2, -11.5, 3.0), tgt=(-1.2, 0, 2.6), lens=36), dict(f=fb("sail3", 0.0), loc=(-1.0, -10.5, 2.9), tgt=(-1.0, 0, 2.6), lens=36),
               dict(f=N, loc=(-1.0, -12.5, 3.0), tgt=(-1.0, 0, 2.7), lens=36)])
    finish()


def shot_montage():
    K.world(sc, K.hexc("#EAD9BC"), 0.9); lights()
    # vignette 1 (x=0): boot with a bow;  2 (x=24): rope swing;  3 (x=48): crane drum
    piece(rrect(0, 4, 90, 14, 0), 4.0, "#F3E2C4", thick=0.2); piece(rrect(0, 0.6, 90, 1.6, 0), 3.5, "#C99A63", thick=0.2)
    piece([(-1.8, 1.4), (1.4, 1.4), (1.4, 2.0), (0.4, 2.2), (0.0, 3.4), (-1.6, 3.4), (-1.8, 2.4)], 3.0, "#8A6240", thick=0.3)
    for sx in (-0.4, 0.2):
        piece(circ(sx + 0.0, 2.9, 0.34, sx=1.4), 2.9, "#E8433F", thick=0.1)
    piece([(-0.3, 2.9), (0.3, 2.9), (0.55, 2.1), (0.1, 2.0)], 2.95, "#E8433F", thick=0.1)
    piece(rrect(24, 5.4, 6, 0.3, 0.05), 3.0, "#8A6240", thick=0.3)
    sw = grp("swing"); key(sw, 1, rot=(0, 0.35, 0))
    piece(rrect(24, 4.0, 0.06, 2.8, 0), 2.9, "#D9B66F", sw); piece(rrect(24, 2.5, 0.9, 0.16, 0.05), 2.9, "#B98A5C", sw)
    sw.location = (24, 0, 5.4)
    for f, a in ((1, 0.4), (fb("sail4", 0.25), -0.4), (fb("sail4", 0.55), 0.4), (N, -0.2)):
        key(sw, f, rot=(0, a, 0))
    for o in sw.children:
        o.location = (o.location.x - 24, o.location.y, o.location.z - 5.4)
    piece(circ(48, 2.7, 1.4), 3.0, "#9AA3B5", thick=0.3); piece(circ(48, 2.7, 0.5), 2.9, "#555B6B", thick=0.2)
    piece(rrect(48 + 1.3, 1.6, 0.08, 2.3, 0), 2.9, "#D9B66F", thick=0.1); piece(rrect(48 + 1.3, 0.3, 1.0, 0.8, 0.05), 2.9, "#E8433F", thick=0.2)
    c = [dict(f=1, loc=(0, -9.5, 2.6), tgt=(0, 0, 2.6), lens=36),
         dict(f=fb("sail4", 0.33), loc=(24, -9.5, 3.2), tgt=(24, 0, 3.2), lens=36, cut=True),
         dict(f=fb("sail4", 0.66), loc=(48, -9.5, 2.4), tgt=(48, 0, 2.4), lens=36, cut=True), dict(f=N, loc=(48, -9.0, 2.4), tgt=(48, 0, 2.4), lens=36)]
    cam_track(c)
    finish()


def shot_end():
    gL, gR, mia, leo = desk_scene(None)
    mia.show(1, "grin"); leo.show(1, "grin")
    f0 = fb("end2", 0.1)
    mia.show(f0, "idle"); leo.show(f0, "happy"); mia.show(fb("mia2", 0.0), "wave"); mia.bake(); leo.bake()
    cam_track([dict(f=1, loc=(0, -10.5, 2.6), tgt=(0, 0, 2.3), lens=36), dict(f=N, loc=(0, -13.5, 2.9), tgt=(0, 0, 2.5), lens=36)])
    finish()


globals()["shot_" + SHOT]()
