"""Character redesign options for Mia (younger sister, yellow) and Leo (big brother, sky blue), cut-paper world.
Run: blender -b -P char_options.py -- OUT W H 1 BLENDER_EEVEE A|B|C
  A  picture-book kids  : big heads, dot eyes, strong silhouettes (Mia top bun + bow, Leo beanie + round glasses)
  B  folded origami     : faceted folded-paper bodies and heads (Mia crane hair clip, Leo folded newspaper hat)
  C  paper animal kids  : Mia a fox kit, Leo a bear cub, same colours
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ff3d as K
import paper3d as P
from paper3d import circ, rrect, limb, blob, leaf
_cut = P.cut
def cut(pts, y, color, **kw):
    kw.setdefault("tilt", 0.0 if y < 0.3 else 0.6)
    return _cut(pts, y, color, **kw)

out, w, h, N, extra = K.args()
OPT = (extra[0] if extra else "A").upper()
sc = K.setup(out, w, h, 1, samples=48)
e = sc.eevee
e.use_soft_shadows = True; e.shadow_cube_size = "2048"; e.shadow_cascade_size = "4096"
e.use_shadow_high_bitdepth = True; e.gtao_distance = 0.25; e.gtao_factor = 1.4
K.world(sc, K.hexc("#3A3046"), 0.35)

INK = "#1C1A22"; WHITE = "#FFFFFF"; CHEEK = "#F59C93"; MOUTH = "#5A1E22"
YEL, YEL_D = "#FFC93C", "#E8A82A"
BLU, BLU_D = "#6EC1F0", "#3E95CF"

# ------------------------------------------------------------------ backdrop (same for all options)
cut(rrect(0, 1.6, 7, 4.6, 0.01), 1.2, "#F6E7CC", jitter=0, tilt=0)
for i, (x, z, r, c) in enumerate(((-1.1, 2.55, 0.32, "#FFFFFF"), (1.05, 2.8, 0.28, "#FFFFFF"), (0.1, 3.05, 0.22, "#FFF6E6"))):
    cut(blob(x, z, r, bumps=5, amp=0.28, seed=i + 2, sx=1.7), 1.1, c)
cut(circ(1.2, 3.35, 0.2), 1.12, "#FFD66B")                                          # paper sun
for k in range(3):                                                                    # rolling hills
    pts = [(-3.5, -0.2)] + [(-3.5 + 7 * t / 40, 0.55 - 0.12 * k + 0.12 * math.sin(t / 40 * 6.28 * 1.3 + k * 1.7)) for t in range(41)] + [(3.5, -0.2)]
    cut(pts, 0.9 - 0.25 * k, ("#BFE3A0", "#9ED487", "#84C46F")[k])
cut(rrect(0, -0.9, 7, 2.0, 0.01), 0.05, "#F1D9AE", jitter=0.001)                      # stage floor strip
for (x, s, a) in ((-1.35, 0.5, 15), (-1.5, 0.38, -20), (1.4, 0.45, -12), (1.55, 0.32, 25)):   # foreground leaves
    cut(leaf(x, 0.05, s, s * 0.32, 90 + a), -0.55, "#5DAA5A")


def oval(cx, cz, rx, rz, n=36):
    return circ(cx, cz, rx, n=n, rz=rz)


def tri(pts):
    return list(pts)


# ================================================================== A: picture-book kids
def kid_A(cx, s, who):
    d = 0.014 * s
    L = lambda k: 0.0 - k * d
    shirt, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    skin = "#F6C9A6" if who == "mia" else "#C98E64"
    hair = "#6B3B22" if who == "mia" else "#2B1D18"
    # legs + shoes
    for x in (-0.07, 0.07):
        cut(limb((cx + x * s, 0.07 * s), (cx + x * s, 0.24 * s), 0.07 * s), L(0), "#2F3B57" if who == "leo" else skin)
        cut(rrect(cx + x * s + 0.015 * s, 0.045 * s, 0.13 * s, 0.07 * s, 0.035 * s), L(1), "#E05A47" if who == "mia" else "#F7F4EC")
    # arms
    for side in (-1, 1):
        ang = 25 if side < 0 else (40 if who == "mia" else 20)
        a = math.radians(ang); sx, sz = cx + side * 0.15 * s, 0.5 * s
        ex, ez = sx + side * math.sin(a) * 0.22 * s, sz - math.cos(a) * 0.22 * s
        cut(limb((sx, sz), (ex, ez), 0.075 * s), L(0.5), shirt)
        cut(circ(ex, ez - 0.02 * s, 0.045 * s), L(1.0), skin)
    # A-line body
    body = [(cx - 0.22 * s, 0.2 * s), (cx + 0.22 * s, 0.2 * s), (cx + 0.15 * s, 0.58 * s), (cx - 0.15 * s, 0.58 * s)]
    cut(body, L(1.2), shirt)
    if who == "mia":       # overall bib + buttons
        cut(rrect(cx, 0.37 * s, 0.2 * s, 0.2 * s, 0.03 * s), L(1.8), dark)
        for x in (-0.06, 0.06):
            cut(circ(cx + x * s, 0.45 * s, 0.018 * s), L(2.3), WHITE, thick=0.004)
    else:                  # hoodie pocket + star patch
        cut(rrect(cx, 0.3 * s, 0.24 * s, 0.09 * s, 0.03 * s), L(1.8), dark)
        st = [(cx + 0.07 * s + (0.04 if k % 2 == 0 else 0.017) * s * math.cos(math.pi / 2 + k * math.pi / 5),
               0.47 * s + (0.04 if k % 2 == 0 else 0.017) * s * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]
        cut(st, L(1.9), "#FFE08A", thick=0.004)
    # big head
    R = 0.34 * s; hz = 0.58 * s + R * 0.88
    if who == "mia":
        cut(circ(cx + 0.02 * s, hz + R * 1.12, R * 0.42), L(2.0), hair)                      # top bun
        bz = hz + R * 1.45
        cut([(cx, bz), (cx - R * 0.5, bz + R * 0.25), (cx - R * 0.5, bz - R * 0.22)], L(1.6), "#F2545B")   # bow
        cut([(cx, bz), (cx + R * 0.5, bz + R * 0.25), (cx + R * 0.5, bz - R * 0.22)], L(1.6), "#F2545B")
        cut(circ(cx, bz, R * 0.1), L(1.5), "#D63E48")
        cut(circ(cx, hz + R * 0.05, R * 1.1, sx=1.02), L(2.4), hair)                         # hair back
    cut(circ(cx, hz, R, sx=1.08), L(3.0), skin)                                              # face
    if who == "mia":   # blunt fringe + side locks
        fr = circ(cx, hz + R * 0.02, R * 1.1, a0=0.15, a1=math.pi - 0.15, n=34) + [(cx - R * 1.0, hz + R * 0.32), (cx + R * 1.0, hz + R * 0.32)]
        fr = fr[:-2] + [(cx - R * 0.98, hz + R * 0.3), (cx + R * 0.98, hz + R * 0.3)][::-1][::-1]
        cut(circ(cx, hz + R * 0.02, R * 1.1, a0=0.15, a1=math.pi - 0.15, n=34) + [(cx - R * 0.95, hz + R * 0.33), (cx + R * 0.95, hz + R * 0.33)], L(3.6), hair)
        for x in (-1, 1):
            cut(rrect(cx + x * R * 1.02, hz - R * 0.2, R * 0.3, R * 1.0, R * 0.14), L(3.6), hair)
    else:              # beanie with cuff + pompom, sideburn tufts
        for x in (-1, 1):
            cut(rrect(cx + x * R * 0.98, hz + R * 0.05, R * 0.22, R * 0.5, R * 0.1), L(3.4), hair)
        cut(circ(cx, hz + R * 0.35, R * 1.08, a0=0, a1=math.pi, n=34), L(3.8), BLU_D)
        cut(rrect(cx, hz + R * 0.38, R * 2.25, R * 0.3, R * 0.12), L(4.2), "#2F6FA6")
        for k in range(9):
            x = cx - R * 0.95 + k * R * 0.237
            cut(limb((x, hz + R * 0.27), (x, hz + R * 0.49), R * 0.035), L(4.6), "#245A8A", thick=0.003)
        cut(blob(cx, hz + R * 1.5, R * 0.22, bumps=8, amp=0.2, seed=4), L(3.6), "#FFE08A")
    # eyes: tall dots with a highlight
    ey = hz - R * 0.05
    for x in (-0.36, 0.36):
        if who == "leo":   # big round glasses
            cut(circ(cx + x * R, ey, R * 0.28), L(4.0), "#2A2430", thick=0.005)
            cut(circ(cx + x * R, ey, R * 0.22), L(4.4), "#E6F4FF", thick=0.004)
        cut(oval(cx + x * R, ey, R * 0.085, R * 0.12), L(4.8), INK, thick=0.004)
        cut(circ(cx + x * R + R * 0.03, ey + R * 0.05, R * 0.03), L(5.2), WHITE, thick=0.003)
        cut(oval(cx + x * R * 1.55, ey - R * 0.3, R * 0.13, R * 0.09), L(3.4), CHEEK, thick=0.003)
    if who == "leo":
        cut(limb((cx - R * 0.08, ey), (cx + R * 0.08, ey), R * 0.04), L(4.0), "#2A2430", thick=0.004)
    # mouth: Mia small open smile, Leo grin
    if who == "mia":
        cut(circ(cx, ey - R * 0.34, R * 0.12, n=20, a0=math.pi, a1=2 * math.pi, rz=R * 0.13), L(4.0), MOUTH, thick=0.004)
    else:
        cut(circ(cx, ey - R * 0.33, R * 0.2, n=24, a0=math.pi * 1.05, a1=math.pi * 1.95, rz=R * 0.12)
            + circ(cx, ey - R * 0.33, R * 0.14, n=24, a0=math.pi * 1.9, a1=math.pi * 1.1, rz=R * 0.05), L(4.0), MOUTH, thick=0.004)


# ================================================================== B: folded origami figures
def facet_mesh(name, verts, faces, color, loc):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; me.materials.append(P.paper(color))
    return o


def cone(name, r0, r1, hgt, n, color, loc, rot_z=0.0, sx=1.0, sy=1.0):
    vs, fs = [], []
    for k in range(n):
        a = rot_z + 2 * math.pi * k / n
        vs.append((r0 * math.cos(a) * sx, r0 * math.sin(a) * sy, 0))
    for k in range(n):
        a = rot_z + 2 * math.pi * k / n
        vs.append((r1 * math.cos(a) * sx, r1 * math.sin(a) * sy, hgt))
    for k in range(n):
        fs.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range(n, 2 * n)))
    return facet_mesh(name, vs, fs, color, loc)


def gem(name, R, color, loc, sub=1, sz=1.0, sy=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=R)
    for v in bm.verts:
        v.co.z *= sz; v.co.y *= sy
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; me.materials.append(P.paper(color))
    o.rotation_euler = (0.3, 0.0, 0.2)
    return o


def sticker(points, y, color, thick=0.004):
    return cut(points, y, color, thick=thick, jitter=0.001, tilt=0)


def kid_B(cx, s, who):
    shirt, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    skin = "#FCE3CC" if who == "mia" else "#E0AC82"
    hair = "#7A4426" if who == "mia" else "#2B1D18"
    y0 = 0.15
    # folded legs (square prisms) + body (6-sided folded skirt/coat cone)
    for x in (-0.06, 0.06):
        cone("leg", 0.035 * s, 0.035 * s, 0.2 * s, 4, "#34405E" if who == "leo" else "#F7F4EC", (cx + x * s, y0, 0.02 * s), rot_z=math.pi / 4)
    cone("body", 0.24 * s, 0.11 * s, 0.42 * s, 6, shirt, (cx, y0, 0.2 * s), rot_z=math.pi / 6, sy=0.75)
    cone("collar", 0.11 * s, 0.05 * s, 0.05 * s, 6, dark, (cx, y0, 0.61 * s), rot_z=math.pi / 6, sy=0.75)
    # arms: thin triangular prisms angled out
    for side in (-1, 1):
        a = cone("arm", 0.035 * s, 0.03 * s, 0.26 * s, 3, dark, (cx + side * 0.12 * s, y0 - 0.02, 0.58 * s))
        a.rotation_euler = (0, math.radians(180 - side * 28), 0)
    # faceted head
    R = 0.25 * s; hz = 0.66 * s + R * 0.95
    gem("head", R, skin, (cx, y0, hz), sub=2, sy=0.9)
    if who == "mia":
        gem("hair", R * 1.12, hair, (cx, y0 + 0.07 * s, hz + 0.07 * s), sub=1, sy=0.9)
        # folded fringe: three triangles across the forehead
        for k in range(3):
            x0 = cx - R * 0.75 + k * R * 0.5
            sticker([(x0 - R * 0.05, hz + R * 0.75), (x0 + R * 0.6, hz + R * 0.75), (x0 + R * 0.15, hz + R * 0.3)],
                    y0 - R * 0.86, hair, thick=0.01)
        # paper crane hair clip
        cx2, cz2 = cx + R * 0.75, hz + R * 0.75
        sticker([(cx2 - R * 0.35, cz2), (cx2, cz2 + R * 0.22), (cx2 + R * 0.35, cz2 - R * 0.02), (cx2, cz2 - R * 0.1)], y0 - R * 0.8, "#F2545B", thick=0.01)
        sticker([(cx2 - R * 0.05, cz2), (cx2 + R * 0.1, cz2 + R * 0.4), (cx2 + R * 0.12, cz2)], y0 - R * 0.85, "#D63E48", thick=0.01)
    else:
        gem("hair", R * 1.1, hair, (cx, y0 + 0.07 * s, hz + 0.08 * s), sub=1, sy=0.9)
        # folded newspaper hat: triangular prism, with print lines
        hat = facet_mesh("hat", [(-R * 1.05, -R * 0.35, 0), (R * 1.05, -R * 0.35, 0), (0, -R * 0.35, R * 0.95),
                                  (-R * 1.05, R * 0.35, 0), (R * 1.05, R * 0.35, 0), (0, R * 0.35, R * 0.95)],
                         [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "#F4EEDD", (cx, y0, hz + R * 0.6))
        hat.rotation_euler = (0, math.radians(-6), 0)
        for k in range(4):
            zz = hz + R * 0.75 + k * R * 0.14
            half = R * (0.85 - k * 0.17)
            sticker(rrect(cx - R * 0.07, zz, half * 1.3, R * 0.035, R * 0.01), y0 - R * 0.37, "#8F8A80", thick=0.002)
        sticker(rrect(cx, hz + R * 0.66, R * 2.1, R * 0.14, R * 0.02), y0 - R * 0.38, BLU_D, thick=0.008)
    # face stickers sit on the front of the faceted head
    fy = y0 - R * 0.86
    ey = hz - R * 0.02
    for x in (-0.36, 0.36):
        sticker(oval(cx + x * R, ey, R * 0.08, R * 0.11), fy, INK)
        sticker(circ(cx + x * R + R * 0.025, ey + R * 0.04, R * 0.028), fy - 0.004, WHITE, thick=0.003)
        sticker(oval(cx + x * R * 1.5, ey - R * 0.32, R * 0.12, R * 0.08), fy + 0.01, CHEEK)
    # little folded triangle nose + mouth
    sticker([(cx - R * 0.06, ey - R * 0.16), (cx + R * 0.06, ey - R * 0.16), (cx, ey - R * 0.08)], fy - 0.006, "#E9A98B")
    if who == "mia":
        sticker(circ(cx, ey - R * 0.34, R * 0.1, n=20, a0=math.pi, a1=2 * math.pi, rz=R * 0.12), fy - 0.004, MOUTH)
    else:
        sticker(circ(cx + R * 0.05, ey - R * 0.33, R * 0.17, n=24, a0=math.pi * 1.1, a1=math.pi * 1.9, rz=R * 0.09)
                + circ(cx + R * 0.05, ey - R * 0.33, R * 0.12, n=24, a0=math.pi * 1.85, a1=math.pi * 1.15, rz=R * 0.03), fy - 0.004, MOUTH)


# ================================================================== C: paper animal kids
def kid_C(cx, s, who):
    d = 0.014 * s
    L = lambda k: 0.0 - k * d
    shirt, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    fur, fur_d = ("#F08A3C", "#C9632A") if who == "mia" else ("#A4704A", "#7A4E31")
    light = "#FFF4E6" if who == "mia" else "#E8C9A4"
    # tail behind (fox: big brush with white tip; bear: little stub)
    if who == "mia":
        cut(leaf(cx - 0.27 * s, 0.32 * s, 0.42 * s, 0.17 * s, 145), L(-1), fur)
        cut(leaf(cx - 0.38 * s, 0.47 * s, 0.14 * s, 0.1 * s, 145), L(-1.6), light)
    else:
        cut(circ(cx + 0.2 * s, 0.25 * s, 0.06 * s), L(-1), fur)
    # legs / feet
    for x in (-0.07, 0.07):
        cut(limb((cx + x * s, 0.06 * s), (cx + x * s, 0.24 * s), 0.08 * s), L(0), fur)
        cut(oval(cx + x * s, 0.05 * s, 0.065 * s, 0.04 * s), L(0.6), fur_d)
    # arms (paws)
    for side in (-1, 1):
        ang = 22 if who == "leo" else (30 if side < 0 else 150)
        a = math.radians(ang); sx, sz = cx + side * 0.15 * s, 0.52 * s
        ex, ez = sx + side * math.sin(a) * 0.22 * s, sz - math.cos(a) * 0.22 * s
        cut(limb((sx, sz), (ex, ez), 0.075 * s), L(0.5 if ang < 90 else 4.2), shirt)
        cut(circ(ex, ez, 0.045 * s), L(1.0 if ang < 90 else 4.6), fur)
    # clothes: Mia yellow dress, Leo sky-blue hoodie
    if who == "mia":
        cut([(cx - 0.23 * s, 0.2 * s), (cx + 0.23 * s, 0.2 * s), (cx + 0.14 * s, 0.6 * s), (cx - 0.14 * s, 0.6 * s)], L(1.2), shirt)
        for k in range(5):
            cut(circ(cx - 0.12 * s + k * 0.06 * s, 0.26 * s + (k % 2) * 0.1 * s, 0.017 * s), L(1.7), WHITE, thick=0.003)
    else:
        cut(rrect(cx, 0.42 * s, 0.38 * s, 0.4 * s, 0.07 * s), L(1.2), shirt)
        cut(rrect(cx, 0.31 * s, 0.24 * s, 0.09 * s, 0.03 * s), L(1.8), dark)
        cut(circ(cx, 0.6 * s, 0.1 * s, a0=math.pi, a1=2 * math.pi, n=20), L(1.8), dark)
    # head
    R = 0.3 * s; hz = 0.6 * s + R * 0.9
    if who == "mia":
        for x in (-1, 1):   # tall pointy ears
            base = cx + x * R * 0.55
            cut([(base - R * 0.33, hz + R * 0.55), (base + R * 0.33, hz + R * 0.55), (base + x * R * 0.18, hz + R * 1.45)], L(1.8), fur)
            cut([(base - R * 0.18, hz + R * 0.65), (base + R * 0.18, hz + R * 0.65), (base + x * R * 0.14, hz + R * 1.25)], L(2.2), "#3A2430")
        face = circ(cx, hz, R, sx=1.12, n=48)
        face = [(x, z) if z > hz - R * 0.2 else (cx + (x - cx) * (1 + 0.25 * (hz - R * 0.2 - z) / R), z) for x, z in face]
        cut(face, L(2.6), fur)
        cut(blob(cx, hz - R * 0.42, R * 0.62, bumps=6, amp=0.08, seed=8, sx=1.35, a_range=(math.pi, 2 * math.pi), n=30)
            + [(cx + R * 0.83, hz - R * 0.28), (cx, hz - R * 0.05), (cx - R * 0.83, hz - R * 0.28)], L(3.0), light)
        cut(limb((cx - R * 0.3, hz + R * 0.7), (cx + R * 0.25, hz + R * 0.82), R * 0.12), L(3.0), fur_d, thick=0.004)   # forehead tuft
        cut([(cx + R * 0.45, hz + R * 0.72), (cx + R * 0.85, hz + R * 0.95), (cx + R * 0.82, hz + R * 0.55)], L(3.2), "#F2545B")   # bow
        cut([(cx + R * 0.45, hz + R * 0.72), (cx + R * 0.1, hz + R * 1.0), (cx + R * 0.12, hz + R * 0.55)], L(3.2), "#F2545B")
    else:
        for x in (-1, 1):   # round ears
            cut(circ(cx + x * R * 0.78, hz + R * 0.72, R * 0.3), L(1.8), fur)
            cut(circ(cx + x * R * 0.78, hz + R * 0.72, R * 0.17), L(2.2), light)
        cut(circ(cx, hz, R * 1.02, sx=1.1), L(2.6), fur)
        cut(oval(cx, hz - R * 0.33, R * 0.42, R * 0.3), L(3.0), light)
    ey = hz + R * 0.05
    for x in (-0.4, 0.4):
        if who == "mia":
            cut(oval(cx + x * R, ey, R * 0.085, R * 0.12), L(3.6), INK, thick=0.004)
            cut(circ(cx + x * R + R * 0.03, ey + R * 0.05, R * 0.032), L(4.0), WHITE, thick=0.003)
        else:   # happy closed eyes, he's laughing
            cut(circ(cx + x * R, ey - R * 0.03, R * 0.12, n=16, a0=0.15, a1=math.pi - 0.15) +
                circ(cx + x * R, ey - R * 0.03, R * 0.075, n=16, a0=math.pi - 0.15, a1=0.15), L(3.6), INK, thick=0.004)
        cut(oval(cx + x * R * 1.55, ey - R * 0.3, R * 0.12, R * 0.08), L(3.4), CHEEK, thick=0.003)
    cut(oval(cx, ey - R * 0.28, R * 0.1, R * 0.07), L(3.8), INK, thick=0.004)                 # nose
    cut(circ(cx - R * 0.02, ey - R * 0.25, R * 0.025), L(4.2), WHITE, thick=0.002)
    if who == "mia":
        cut(circ(cx, ey - R * 0.48, R * 0.1, n=20, a0=math.pi, a1=2 * math.pi, rz=R * 0.1), L(3.8), MOUTH, thick=0.004)
    else:
        cut(circ(cx, ey - R * 0.47, R * 0.2, n=24, a0=math.pi, a1=2 * math.pi, rz=R * 0.2), L(3.8), MOUTH, thick=0.004)
        cut(circ(cx, ey - R * 0.6, R * 0.1, n=16, a0=math.pi * 1.1, a1=math.pi * 1.9, rz=R * 0.05), L(4.2), "#E8707A", thick=0.003)


# ================================================================== J: Japanese-motif kids (Mio-chan & Ren-kun look)
HAIR_J = "#221B1F"; HAIR_HI = "#4A3A44"


def face_J(cx, hz, R, who, L, mood="smile"):
    skin = "#F7D7BC" if who == "mia" else "#F0C8A4"
    cut(circ(cx, hz, R, sx=1.06), L(3.0), skin)
    ey = hz - R * 0.08
    for x in (-0.36, 0.36):
        cut(oval(cx + x * R, ey, R * 0.08, R * 0.11), L(4.8), INK, thick=0.004)
        cut(circ(cx + x * R + R * 0.028, ey + R * 0.045, R * 0.03), L(5.2), WHITE, thick=0.003)
        cut(oval(cx + x * R * 1.5, ey - R * 0.3, R * 0.14, R * 0.085), L(3.4), CHEEK, thick=0.003)
        cut(limb((cx + x * R - R * 0.09, ey + R * 0.24), (cx + x * R + R * 0.09, ey + R * 0.24), R * 0.035), L(4.6), HAIR_J, thick=0.003)
    if mood == "grin":
        cut(circ(cx, ey - R * 0.33, R * 0.19, n=24, a0=math.pi, a1=2 * math.pi, rz=R * 0.17), L(4.0), MOUTH, thick=0.004)
        cut(rrect(cx, ey - R * 0.37, R * 0.22, R * 0.06, R * 0.02), L(4.4), WHITE, thick=0.003)
    else:
        cut(circ(cx, ey - R * 0.34, R * 0.11, n=20, a0=math.pi, a1=2 * math.pi, rz=R * 0.12), L(4.0), MOUTH, thick=0.004)
    return skin


def hair_J(cx, hz, R, who, L, style):
    if who == "mia":
        if style == "bun":                                                   # festival bun + flower pin
            cut(circ(cx, hz + R * 1.1, R * 0.38), L(2.0), HAIR_J)
            for k in range(5):
                a = k * 2 * math.pi / 5
                cut(circ(cx + R * 0.42 + R * 0.12 * math.cos(a), hz + R * 1.05 + R * 0.12 * math.sin(a), R * 0.1), L(1.6), "#F58FA8", thick=0.004)
            cut(circ(cx + R * 0.42, hz + R * 1.05, R * 0.06), L(1.4), "#FFE08A", thick=0.003)
            cut(circ(cx, hz + R * 0.1, R * 1.06), L(2.4), HAIR_J)
        else:                                                                # straight bob, blunt fringe
            cut(rrect(cx, hz - R * 0.1, R * 2.35, R * 2.2, R * 0.9), L(2.4), HAIR_J)
        cut(circ(cx, hz + R * 0.02, R * 1.08, a0=0.12, a1=math.pi - 0.12, n=34) + [(cx - R * 0.98, hz + R * 0.36), (cx + R * 0.98, hz + R * 0.36)], L(3.6), HAIR_J)
        cut(limb((cx - R * 0.55, hz + R * 0.85), (cx + R * 0.05, hz + R * 0.95), R * 0.07), L(3.9), HAIR_HI, thick=0.003)
        if style != "bun":
            for x in (-1, 1):
                cut(rrect(cx + x * R * 0.98, hz - R * 0.3, R * 0.3, R * 1.0, R * 0.14), L(3.6), HAIR_J)
    else:                                                                    # Ren: short spiky crop with a cowlick
        pts = circ(cx, hz + R * 0.12, R * 1.08, a0=-0.15, a1=math.pi + 0.15, n=30)
        cut(pts, L(2.4), HAIR_J)
        fr = [(cx + R * 1.0, hz + R * 0.25)]
        for k in range(7):
            t = k / 6
            fr.append((cx + R * 1.0 - 2 * R * t, hz + R * (0.55 if k % 2 else 0.4)))
        cut(circ(cx, hz + R * 0.12, R * 1.08, a0=0.0, a1=math.pi, n=30)[::-1][::-1] + fr[::-1][:0] + [(cx - R * 1.05, hz + R * 0.3)] + fr[1:][::-1][::-1][::-1][::-1], L(3.6), HAIR_J)
        cut([(cx + R * 0.1, hz + R * 1.15), (cx + R * 0.35, hz + R * 1.5), (cx + R * 0.32, hz + R * 1.1)], L(3.6), HAIR_J)


# ---------- anime-style head (generic, no specific character)
def anime_eye(cx, cz, R, iris, L, base, wink=False):
    w, h = R * 0.2, R * 0.27
    cut(circ(cx, cz, w, rz=h, n=30), L(base), WHITE, thick=0.004)
    cut(circ(cx, cz - h * 0.12, w * 0.82, rz=h * 0.82, n=30), L(base + 0.4), iris, thick=0.004)
    cut(circ(cx, cz - h * 0.25, w * 0.55, rz=h * 0.48, n=24), L(base + 0.7), "#2A1E2A", thick=0.003)
    cut(circ(cx, cz - h * 0.45, w * 0.5, rz=h * 0.22, n=20, a0=math.pi, a1=2 * math.pi), L(base + 0.75), _lighter(iris), thick=0.002)
    cut(circ(cx - w * 0.3, cz + h * 0.2, w * 0.3, rz=w * 0.36), L(base + 1.0), WHITE, thick=0.002)
    cut(circ(cx + w * 0.35, cz - h * 0.35, w * 0.13), L(base + 1.0), WHITE, thick=0.002)
    # thick upper lash line with a flick at the outer corner
    side = 1 if cx > 0 and False else 0
    top = circ(cx, cz, w * 1.12, rz=h * 1.1, n=24, a0=0.2, a1=math.pi - 0.2)
    lash = top + [(x, z - h * 0.16) for x, z in top[::-1]]
    cut(lash, L(base + 1.1), "#1A1420", thick=0.004)


def _lighter(c):
    r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
    return "#%02X%02X%02X" % tuple(min(255, int(v * 0.5 + 128)) for v in (r, g, b))


def face_AN(cx, hz, R, who, L, mood="smile"):
    skin = "#FBE1CC" if who == "mia" else "#F5D2B4"
    pts = circ(cx, hz, R, n=48, sx=1.0)
    pts = [(x, z if z > hz - R * 0.3 else z - (R - abs(x - cx)) * 0.12) for x, z in pts]   # soft pointed chin
    cut(pts, L(3.0), skin)
    ey = hz - R * 0.12
    iris = "#B5652B" if who == "mia" else "#2E5E9E"
    for x in (-0.38, 0.38):
        if mood == "happy":
            cut(circ(cx + x * R, ey - R * 0.05, R * 0.17, n=16, a0=0.2, a1=math.pi - 0.2, rz=R * 0.14) +
                circ(cx + x * R, ey - R * 0.05, R * 0.12, n=16, a0=math.pi - 0.2, a1=0.2, rz=R * 0.09), L(3.6), "#1A1420", thick=0.004)
        else:
            anime_eye(cx + x * R, ey, R, iris, L, 3.6)
        cut(oval(cx + x * R * 1.45, ey - R * 0.33, R * 0.15, R * 0.06), L(3.3), CHEEK, thick=0.002)
        by = R * (0.46 if mood == "o" else 0.36)
        cut(limb((cx + x * R - R * 0.13, ey + by), (cx + x * R + R * 0.13, ey + by + R * 0.02), R * 0.035), L(4.9), "#2A2030", thick=0.002)
    cut(limb((cx + R * 0.01, ey - R * 0.27), (cx - R * 0.02, ey - R * 0.32), R * 0.025), L(3.4), "#E3A88A", thick=0.002)   # tiny nose
    if mood == "o":
        cut(circ(cx, ey - R * 0.47, R * 0.08, rz=R * 0.1, n=20), L(3.6), MOUTH, thick=0.004)
    elif mood in ("grin", "happy"):
        cut(circ(cx, ey - R * 0.44, R * 0.17, n=24, a0=math.pi, a1=2 * math.pi, rz=R * 0.15), L(3.6), MOUTH, thick=0.004)
        cut(circ(cx, ey - R * 0.53, R * 0.08, n=16, a0=math.pi * 1.1, a1=math.pi * 1.9, rz=R * 0.04), L(3.9), "#E8707A", thick=0.002)
    else:
        cut(circ(cx, ey - R * 0.45, R * 0.08, n=16, a0=math.pi, a1=2 * math.pi, rz=R * 0.07), L(3.6), MOUTH, thick=0.004)


def bangs(cx, top_z, R, spikes, L, k, color):
    """Anime fringe: pointed locks hanging from the hairline. spikes = list of (x_rel, length_rel, lean_rel)."""
    for (xr, lr, lean) in spikes:
        x = cx + xr * R
        cut([(x - R * 0.2, top_z), (x + R * 0.2, top_z), (x + lean * R, top_z - lr * R)], L(k), color)


def hair_AN(cx, hz, R, who, L, style):
    H = "#2A2236" ; HI = "#4E5D9A"
    if who == "mia":
        if style == "bun":
            cut(circ(cx, hz + R * 1.15, R * 0.36), L(2.0), H)
            for k in range(5):
                a = k * 2 * math.pi / 5
                cut(circ(cx + R * 0.42 + R * 0.12 * math.cos(a), hz + R * 1.1 + R * 0.12 * math.sin(a), R * 0.1), L(1.6), "#F58FA8", thick=0.004)
            cut(circ(cx + R * 0.42, hz + R * 1.1, R * 0.06), L(1.4), "#FFE08A", thick=0.003)
        else:   # twin tails with red ties
            for x in (-1, 1):
                tail = [(cx + x * R * 0.85, hz + R * 0.6), (cx + x * R * 1.45, hz + R * 0.2), (cx + x * R * 1.6, hz - R * 0.6),
                        (cx + x * R * 1.4, hz - R * 1.3), (cx + x * R * 1.2, hz - R * 0.7), (cx + x * R * 1.05, hz + R * 0.15)]
                cut(tail, L(1.9), H)
                cut(circ(cx + x * R * 1.0, hz + R * 0.55, R * 0.12), L(2.6), "#E8475A")
        cut(circ(cx, hz + R * 0.12, R * 1.12, n=40), L(2.4), H)                      # back of head
        for x in (-1, 1):                                                              # long side locks
            cut([(cx + x * R * 1.06, hz + R * 0.4), (cx + x * R * 0.84, hz + R * 0.3), (cx + x * R * 0.98, hz - R * 0.75)], L(3.7), H)
        cut(circ(cx, hz + R * 0.12, R * 1.1, a0=0.35, a1=math.pi - 0.35, n=30) + [(cx - R * 0.9, hz + R * 0.55), (cx + R * 0.9, hz + R * 0.55)][::-1], L(3.6), H)
        bangs(cx, hz + R * 0.62, R, [(-0.6, 0.38, -0.75), (-0.25, 0.48, -0.32), (0.1, 0.42, 0.05), (0.42, 0.46, 0.5), (0.7, 0.35, 0.85)], L, 3.65, H)
    else:   # Ren: spiky shonen crop
        crown = []
        n = 9
        for k in range(n + 1):
            a = math.pi * (0.05 + 0.9 * k / n)
            r = R * (1.18 if k % 2 == 0 else 1.45)
            crown.append((cx + r * math.cos(a) * (0.95 if k % 2 else 1.0), hz + R * 0.1 + r * math.sin(a)))
        crown = [(cx + R * 1.08, hz - R * 0.05)] + crown + [(cx - R * 1.08, hz - R * 0.05)]
        cut(crown, L(2.4), H)
        cut(circ(cx, hz + R * 0.1, R * 1.1, a0=0.3, a1=math.pi - 0.3, n=30) + [(cx - R * 0.95, hz + R * 0.5), (cx + R * 0.95, hz + R * 0.5)][::-1], L(3.6), H)
        bangs(cx, hz + R * 0.6, R, [(-0.65, 0.5, -0.85), (-0.3, 0.68, -0.45), (0.05, 0.55, -0.1), (0.38, 0.62, 0.25), (0.7, 0.45, 0.9)], L, 3.65, H)
        for x in (-1, 1):
            cut([(cx + x * R * 1.0, hz + R * 0.35), (cx + x * R * 0.78, hz + R * 0.3), (cx + x * R * 0.95, hz - R * 0.35)], L(3.7), H)
    # glossy highlight band ("angel ring")
    cut(circ(cx - R * 0.05, hz + R * 0.95, R * 0.5, rz=R * 0.09, n=24), L(3.75), HI, thick=0.002)


def kid_J(cx, s, who, variant, mood=None):
    d = 0.014 * s
    L = lambda k: 0.0 - k * d
    main, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    R = 0.29 * s; hz = 0.6 * s + R * 0.98
    # ---- behind the body
    if variant == "school":
        bag = "#D93A3A" if who == "mia" else "#2A2A33"
        cut(rrect(cx, 0.43 * s, 0.4 * s, 0.34 * s, 0.07 * s), L(-1.2), bag)                 # randoseru peeking out
        cut(rrect(cx, 0.6 * s, 0.42 * s, 0.06 * s, 0.03 * s), L(-1.4), bag)
    if variant == "festival" and who == "mia":
        for x in (-1, 1):                                                                       # obi bow wings
            cut([(cx, 0.4 * s), (cx + x * 0.3 * s, 0.5 * s), (cx + x * 0.3 * s, 0.3 * s)], L(-1.2), "#E8475A")
    # ---- legs
    for x in (-0.07, 0.07):
        leg = "#F7D7BC" if who == "mia" else "#F0C8A4"
        cut(limb((cx + x * s, 0.07 * s), (cx + x * s, 0.24 * s), 0.07 * s), L(0), leg)
        if variant == "festival":   # geta sandals
            cut(rrect(cx + x * s, 0.035 * s, 0.13 * s, 0.03 * s, 0.01 * s), L(1), "#C9905A")
            cut(rrect(cx + x * s, 0.012 * s, 0.11 * s, 0.025 * s, 0.005 * s), L(1.2), "#8A5A33")
        else:
            cut(rrect(cx + x * s + 0.015 * s, 0.045 * s, 0.13 * s, 0.07 * s, 0.035 * s), L(1), "#F7F4EC")
            cut(rrect(cx + x * s + 0.015 * s, 0.018 * s, 0.135 * s, 0.022 * s, 0.01 * s), L(1.3), "#E05A47" if who == "mia" else "#3E95CF")
    # ---- arms
    for side in (-1, 1):
        ang = 25 if side < 0 else (35 if who == "mia" else 20)
        if variant == "festival" and who == "leo" and side > 0:
            ang = 120
        a = math.radians(ang); sx, sz = cx + side * 0.15 * s, 0.5 * s
        ex, ez = sx + side * math.sin(a) * 0.22 * s, sz - math.cos(a) * 0.22 * s
        k = 0.5 if ang < 90 else 4.0
        cut(limb((sx, sz), (ex, ez), 0.08 * s), L(k), main)
        cut(circ(ex, ez, 0.045 * s), L(k + 0.5), "#F7D7BC" if who == "mia" else "#F0C8A4")
        if variant == "festival" and who == "leo" and side > 0:      # uchiwa fan
            cut(limb((ex, ez), (ex + 0.02 * s, ez + 0.16 * s), 0.02 * s), L(k + 0.3), "#C9905A", thick=0.004)
            cut(circ(ex + 0.03 * s, ez + 0.25 * s, 0.11 * s), L(k + 0.2), "#FFFFFF")
            cut(circ(ex + 0.03 * s, ez + 0.25 * s, 0.07 * s), L(k + 0.1), "#E8475A", thick=0.004)
        if variant == "school":
            cut(limb((sx - side * 0.04 * s, 0.6 * s), (sx - side * 0.02 * s, 0.3 * s), 0.035 * s), L(2.0), "#D93A3A" if who == "mia" else "#2A2A33", thick=0.005)
    # ---- body
    if variant == "school":
        if who == "mia":
            cut(rrect(cx, 0.48 * s, 0.32 * s, 0.22 * s, 0.05 * s), L(1.2), "#FBFAF5")                    # sailor blouse
            cut([(cx - 0.17 * s, 0.6 * s), (cx + 0.17 * s, 0.6 * s), (cx + 0.1 * s, 0.52 * s), (cx, 0.44 * s), (cx - 0.1 * s, 0.52 * s)], L(1.8), "#2F3B6B")
            cut([(cx - 0.06 * s, 0.47 * s), (cx + 0.06 * s, 0.47 * s), (cx, 0.36 * s)], L(2.3), main)            # yellow scarf
            cut([(cx - 0.21 * s, 0.2 * s), (cx + 0.21 * s, 0.2 * s), (cx + 0.15 * s, 0.4 * s), (cx - 0.15 * s, 0.4 * s)], L(1.4), "#2F3B6B")  # pleated skirt
            for k in range(5):
                x = cx - 0.14 * s + k * 0.07 * s
                cut(limb((x, 0.38 * s), (x * 1.0 + (x - cx) * 0.25, 0.22 * s), 0.006 * s), L(1.8), "#232C52", thick=0.002)
        else:
            cut(rrect(cx, 0.45 * s, 0.32 * s, 0.3 * s, 0.05 * s), L(1.2), main)
            cut(rrect(cx, 0.27 * s, 0.32 * s, 0.12 * s, 0.03 * s), L(1.4), "#2F3B6B")
        cut(rrect(cx + 0.08 * s, 0.5 * s, 0.07 * s, 0.035 * s, 0.01 * s), L(2.2), WHITE, thick=0.003)            # name tag
        cut(rrect(cx + 0.08 * s, 0.5 * s, 0.05 * s, 0.006 * s, 0.002 * s), L(2.5), "#D93A3A", thick=0.002)
    elif variant == "adventure":
        if who == "mia":   # yellow hooded raincoat
            cut([(cx - 0.21 * s, 0.18 * s), (cx + 0.21 * s, 0.18 * s), (cx + 0.15 * s, 0.6 * s), (cx - 0.15 * s, 0.6 * s)], L(1.2), main)
            for k in range(3):
                cut(circ(cx, 0.28 * s + k * 0.1 * s, 0.018 * s), L(1.8), "#2F3B6B", thick=0.003)
            cut(rrect(cx - 0.12 * s, 0.3 * s, 0.08 * s, 0.07 * s, 0.02 * s), L(1.7), dark)
        else:              # sky-blue jacket, zip, navy shorts
            cut(rrect(cx, 0.46 * s, 0.34 * s, 0.3 * s, 0.05 * s), L(1.2), main)
            cut(limb((cx, 0.6 * s), (cx, 0.32 * s), 0.012 * s), L(1.8), "#F7F4EC", thick=0.003)
            cut(rrect(cx, 0.27 * s, 0.33 * s, 0.12 * s, 0.03 * s), L(1.4), "#2F3B6B")
            cut(rrect(cx + 0.1 * s, 0.5 * s, 0.06 * s, 0.06 * s, 0.015 * s), L(1.8), "#FFC93C", thick=0.004)
    else:   # festival: yukata (Mio) / jinbei (Ren), wrap collar
        if who == "mia":
            cut([(cx - 0.19 * s, 0.17 * s), (cx + 0.19 * s, 0.17 * s), (cx + 0.16 * s, 0.6 * s), (cx - 0.16 * s, 0.6 * s)], L(1.2), main)
            for (x, z) in ((-0.1, 0.25), (0.08, 0.32), (-0.05, 0.48), (0.1, 0.52), (0.0, 0.22)):
                cut(circ(cx + x * s, z * s, 0.025 * s), L(1.7), "#FFFFFF", thick=0.003)
            cut(rrect(cx, 0.41 * s, 0.33 * s, 0.07 * s, 0.01 * s), L(2.0), "#E8475A")                       # obi
        else:
            cut(rrect(cx, 0.46 * s, 0.33 * s, 0.28 * s, 0.05 * s), L(1.2), main)
            cut(rrect(cx, 0.27 * s, 0.33 * s, 0.12 * s, 0.03 * s), L(1.4), BLU_D)
            for k in range(4):
                cut(limb((cx - 0.15 * s, 0.36 * s + k * 0.05 * s), (cx + 0.15 * s, 0.36 * s + k * 0.05 * s), 0.006 * s), L(1.7), "#5AA8DC", thick=0.002)
        cut(limb((cx - 0.09 * s, 0.6 * s), (cx + 0.05 * s, 0.4 * s), 0.03 * s), L(2.2), WHITE, thick=0.004)      # left-over-right collar
        cut(limb((cx + 0.09 * s, 0.6 * s), (cx + 0.0 * s, 0.47 * s), 0.03 * s), L(2.1), WHITE, thick=0.004)
    # ---- head
    hair_AN(cx, hz, R, who, L, "bun" if (variant == "festival") else "tails")
    face_AN(cx, hz, R, who, L, mood or ("grin" if who == "leo" else "smile"))
    if variant == "adventure" and who == "leo":     # goggles pushed up on the forehead
        cut(rrect(cx, hz + R * 0.72, R * 2.2, R * 0.1, R * 0.04), L(5.5), "#3A3A44")
        for x in (-0.35, 0.35):
            cut(circ(cx + x * R, hz + R * 0.75, R * 0.24), L(5.8), "#F2B33D")
            cut(circ(cx + x * R, hz + R * 0.75, R * 0.17), L(6.1), "#9FD8F5")
            cut(circ(cx + x * R - R * 0.05, hz + R * 0.8, R * 0.05), L(6.3), WHITE, thick=0.002)
    if variant == "adventure" and who == "mia":     # big headphones
        cut(circ(cx, hz + R * 0.2, R * 1.22, a0=0.15, a1=math.pi - 0.15, n=30, rz=R * 1.25) + circ(cx, hz + R * 0.2, R * 1.1, a0=math.pi - 0.15, a1=0.15, n=30, rz=R * 1.13), L(5.4), "#E8475A")
        for x in (-1, 1):
            cut(rrect(cx + x * R * 1.12, hz + R * 0.05, R * 0.28, R * 0.48, R * 0.12), L(5.6), "#FFD23C")


def kid_K(cx, s, who):
    """Japanese folklore animals: Mio the kitsune (red shrine bib), Ren the tanuki (leaf on head)."""
    d = 0.014 * s
    L = lambda k: 0.0 - k * d
    main, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    fur, fur_d = ("#F4A04A", "#D27A2E") if who == "mia" else ("#9A7A62", "#5E4636")
    light = "#FFF6EA" if who == "mia" else "#E9D6BF"
    if who == "mia":
        cut(leaf(cx - 0.27 * s, 0.34 * s, 0.44 * s, 0.17 * s, 145), L(-1), fur)
        cut(leaf(cx - 0.4 * s, 0.5 * s, 0.14 * s, 0.1 * s, 145), L(-1.6), light)
    else:
        cut(leaf(cx + 0.26 * s, 0.26 * s, 0.3 * s, 0.15 * s, 30), L(-1), fur)
        for k in range(2):
            cut(rrect(cx + (0.24 + 0.08 * k) * s, (0.25 + 0.045 * k) * s, 0.04 * s, 0.1 * s, 0.01 * s), L(-1.5), fur_d, thick=0.003, rot=60, pivot=(cx + (0.24 + 0.08 * k) * s, (0.25 + 0.045 * k) * s))
    for x in (-0.07, 0.07):
        cut(limb((cx + x * s, 0.06 * s), (cx + x * s, 0.24 * s), 0.08 * s), L(0), fur_d if who == "leo" else fur)
        cut(rrect(cx + x * s, 0.035 * s, 0.13 * s, 0.03 * s, 0.01 * s), L(1), "#C9905A")
    for side in (-1, 1):
        ang = 25 if side < 0 else (150 if who == "mia" else 22)
        a = math.radians(ang); sx, sz = cx + side * 0.15 * s, 0.52 * s
        ex, ez = sx + side * math.sin(a) * 0.22 * s, sz - math.cos(a) * 0.22 * s
        k = 0.5 if ang < 90 else 4.2
        cut(limb((sx, sz), (ex, ez), 0.08 * s), L(k), main)
        cut(circ(ex, ez, 0.045 * s), L(k + 0.5), fur)
    if who == "mia":    # happi coat
        cut([(cx - 0.2 * s, 0.2 * s), (cx + 0.2 * s, 0.2 * s), (cx + 0.15 * s, 0.6 * s), (cx - 0.15 * s, 0.6 * s)], L(1.2), main)
        cut(rrect(cx, 0.36 * s, 0.32 * s, 0.05 * s, 0.01 * s), L(1.8), "#E8475A")
    else:               # jinbei
        cut(rrect(cx, 0.43 * s, 0.4 * s, 0.38 * s, 0.07 * s), L(1.2), main)
        cut(limb((cx - 0.09 * s, 0.6 * s), (cx + 0.05 * s, 0.38 * s), 0.03 * s), L(2.2), WHITE, thick=0.004)
    R = 0.3 * s; hz = 0.6 * s + R * 0.9
    if who == "mia":
        for x in (-1, 1):
            base = cx + x * R * 0.55
            cut([(base - R * 0.33, hz + R * 0.55), (base + R * 0.33, hz + R * 0.55), (base + x * R * 0.18, hz + R * 1.45)], L(1.8), fur)
            cut([(base - R * 0.18, hz + R * 0.65), (base + R * 0.18, hz + R * 0.65), (base + x * R * 0.14, hz + R * 1.25)], L(2.2), "#3A2430")
        face = circ(cx, hz, R, sx=1.12, n=48)
        face = [(x, z) if z > hz - R * 0.2 else (cx + (x - cx) * (1 + 0.25 * (hz - R * 0.2 - z) / R), z) for x, z in face]
        cut(face, L(2.6), light)
        for x in (-1, 1):   # kitsune face markings
            cut([(cx + x * R * 0.25, hz + R * 0.55), (cx + x * R * 0.55, hz + R * 0.35), (cx + x * R * 0.4, hz + R * 0.6)], L(3.1), "#E8475A", thick=0.003)
        cut([(cx - R * 0.7, hz + R * 0.15), (cx - R * 0.95, hz + R * 0.6), (cx - R * 0.4, hz + R * 0.85), (cx + R * 0.4, hz + R * 0.85), (cx + R * 0.95, hz + R * 0.6), (cx + R * 0.7, hz + R * 0.15), (cx, hz + R * 0.55)], L(2.9), fur)
        cut(circ(cx, 0.6 * s + 0.01 * s, 0.17 * s, a0=math.pi, a1=2 * math.pi, n=24), L(3.0), "#E8475A")   # shrine bib
    else:
        for x in (-1, 1):
            cut(circ(cx + x * R * 0.75, hz + R * 0.75, R * 0.26), L(1.8), fur_d)
            cut(circ(cx + x * R * 0.75, hz + R * 0.75, R * 0.14), L(2.2), light)
        cut(circ(cx, hz, R * 1.04, sx=1.12), L(2.6), fur)
        cut(oval(cx, hz - R * 0.38, R * 0.55, R * 0.4), L(3.0), light)
        for x in (-1, 1):   # tanuki eye mask
            cut(oval(cx + x * R * 0.42, hz + R * 0.02, R * 0.3, R * 0.2), L(3.1), fur_d)
        cut(leaf(cx + R * 0.1, hz + R * 1.15, R * 0.75, R * 0.35, 75), L(3.3), "#5DAA5A")
        cut(limb((cx + R * 0.0, hz + R * 0.85), (cx + R * 0.2, hz + R * 1.45), R * 0.03), L(3.5), "#3E7F3D", thick=0.003)
    ey = hz + R * 0.03
    for x in (-0.4, 0.4):
        if who == "mia":
            cut(circ(cx + x * R, ey, R * 0.12, n=16, a0=0.15, a1=math.pi - 0.15) + circ(cx + x * R, ey, R * 0.075, n=16, a0=math.pi - 0.15, a1=0.15), L(3.6), INK, thick=0.004)
        else:
            cut(oval(cx + x * R, ey, R * 0.085, R * 0.11), L(3.6), INK, thick=0.004)
            cut(circ(cx + x * R + R * 0.03, ey + R * 0.04, R * 0.032), L(4.0), WHITE, thick=0.003)
        cut(oval(cx + x * R * 1.5, ey - R * 0.32, R * 0.12, R * 0.08), L(3.4), CHEEK, thick=0.003)
    cut(oval(cx, ey - R * 0.3, R * 0.1, R * 0.07), L(3.8), INK, thick=0.004)
    if who == "mia":
        cut(circ(cx, ey - R * 0.5, R * 0.1, n=20, a0=math.pi, a1=2 * math.pi, rz=R * 0.1), L(3.8), MOUTH, thick=0.004)
    else:
        cut(circ(cx, ey - R * 0.48, R * 0.18, n=24, a0=math.pi, a1=2 * math.pi, rz=R * 0.18), L(3.8), MOUTH, thick=0.004)


MOOD = extra[1] if len(extra) > 1 else None
build = {"F": lambda cx, s, who: kid_J(cx, s, who, "school" if who == "mia" else "adventure", MOOD),
         "A": kid_A, "B": kid_B, "C": kid_C,
         "J1": lambda cx, s, who: kid_J(cx, s, who, "school"),
         "J2": lambda cx, s, who: kid_J(cx, s, who, "festival"),
         "J3": kid_K,
         "J4": lambda cx, s, who: kid_J(cx, s, who, "adventure")}[OPT]
build(-0.42, 1.0, "mia")
build(0.45, 1.25, "leo")

key = K.area("Key", (-2.2, -3.4, 3.8), (0, 0.5, 0.9), 700, 0.7, K.hexc("#FFE6C8"))
try:
    key.data.use_contact_shadow = True
except Exception:
    pass
K.area("Fill", (2.8, -3.2, 1.6), (0, 0.5, 0.8), 160, 5.0, K.hexc("#C4D2FF"))
K.camera((0.0, -3.9, 1.0), (0.0, 0.3, 1.05), lens=36)
sc.render.filepath = f"{out}/char_{OPT}{'_' + MOOD if MOOD else ''}.png"
bpy.ops.render.render(write_still=True)
