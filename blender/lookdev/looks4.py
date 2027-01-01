"""Four material looks for the same kitchen moment (design lab 05, 2027-01-01).

Same shot, same layered geometry (Mia + Leo at the table, cocoa steaming, clouds drifting, slow push-in);
only the material system, lighting, render engine and post change:
  felt    - wool felt applique: sheen + fibre bump, real hair fuzz, running stitches, tilt-shift DOF (Cycles)
  toon    - anime cel shading: Shader-to-RGB bands, Line Art outlines, hard sun, bloom (Eevee)
  acrylic - edge-lit acrylic slabs: glowing cut edges, glossy coat, volumetric light shafts, glare (Cycles)
  clay    - plasticine relief: puffy rounded slabs, fingerprint bumps, subsurface, 12 fps boiling (Cycles)

Run:  blender -b -P blender/lookdev/looks4.py -- OUT W H FRAMES ENGINE STYLE [first last]
      (toon needs a display: xvfb-run -a blender ...)
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy, bmesh
from mathutils import Vector
import ff3d as K
import paper3d as P
import anime_kid as AK

out, W, H, N, extra = K.args()
STYLE = extra[0] if extra else "felt"
F0, F1 = (int(extra[1]), int(extra[2])) if len(extra) > 2 else (1, N)
N = max(1, N)
RND = random.Random(7)

sc = K.setup(out, W, H, N, samples=64)
sc.render.fps = 24
sc.frame_start, sc.frame_end = F0, F1

_orig_cut = P.cut
PIECES = []          # (object, color, area) for every cut piece
MATS = {}


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, z1 = pts[i]; x2, z2 = pts[(i + 1) % len(pts)]
        a += x1 * z2 - x2 * z1
    return abs(a) / 2


def lin(color):
    return K.hexc(color)


def lighter(c, k=0.45):
    return tuple(min(1, x * (1 - k) + k) for x in c[:3]) + (1,)


def darker(c, k=0.6):
    return tuple(x * k for x in c[:3]) + (1,)


# ============================================================================ materials per style
def m_felt(color):
    c = lin(color)
    m = bpy.data.materials.new("Felt" + color); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Sheen Weight"].default_value = 1.0
    b.inputs["Sheen Roughness"].default_value = 0.35
    b.inputs["Sheen Tint"].default_value = lighter(c, 0.6)
    b.inputs["Specular IOR Level"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # colour mottling
    mot = nt.nodes.new("ShaderNodeTexNoise"); mot.inputs["Scale"].default_value = 18; mot.inputs["Detail"].default_value = 6
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = c; mix.inputs[7].default_value = darker(c, 0.8)
    nt.links.new(tc.outputs["Object"], mot.inputs["Vector"]); nt.links.new(mot.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    # matted fibres: stretched voronoi + fine noise
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420; vor.feature = "DISTANCE_TO_EDGE"
    fn = nt.nodes.new("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = 900; fn.inputs["Detail"].default_value = 12
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"]); nt.links.new(tc.outputs["Object"], fn.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], add.inputs[0]); nt.links.new(fn.outputs["Fac"], add.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.003
    nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def m_thread(color):
    m = bpy.data.materials.new("Thread" + color); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = 0.6; b.inputs["Sheen Weight"].default_value = 0.6
    return m


def m_toon(color, rim=False):
    c = lin(color)
    m = bpy.data.materials.new(("ToonR" if rim else "Toon") + color); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    outn = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    d = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = darker(c, 0.62) if not rim else darker(c, 0.5)
    el[1].position = 0.16; el[1].color = c
    e3 = el.new(0.75); e3.color = lighter(c, 0.22)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(d.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], outn.inputs["Surface"])
    return m


def m_acrylic(color):
    c = lin(color)
    m = bpy.data.materials.new("Acr" + color); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.02)
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = 0.12
    return m


def m_acrylic_edge(color):
    c = lin(color)
    m = bpy.data.materials.new("AcrE" + color); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lighter(c, 0.3)
    b.inputs["Emission Color"].default_value = lighter(c, 0.35)
    b.inputs["Emission Strength"].default_value = 4.5
    return m


def m_clay(color):
    c = lin(color)
    m = bpy.data.materials.new("Clay" + color); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.34
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (0.006, 0.003, 0.002)
    b.inputs["Specular IOR Level"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mot = nt.nodes.new("ShaderNodeTexNoise"); mot.inputs["Scale"].default_value = 9; mot.inputs["Detail"].default_value = 3
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = c; mix.inputs[7].default_value = darker(c, 0.88)
    nt.links.new(tc.outputs["Object"], mot.inputs["Vector"]); nt.links.new(mot.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    # fingerprints: distorted concentric rings in small patches + soft dents
    fpv = nt.nodes.new("ShaderNodeTexVoronoi"); fpv.inputs["Scale"].default_value = 14
    ring = nt.nodes.new("ShaderNodeTexWave"); ring.wave_type = "RINGS"; ring.inputs["Scale"].default_value = 60
    ring.inputs["Distortion"].default_value = 6; ring.inputs["Detail"].default_value = 2
    mask = nt.nodes.new("ShaderNodeMapRange"); mask.inputs["From Min"].default_value = 0.0; mask.inputs["From Max"].default_value = 0.35
    mask.inputs["To Min"].default_value = 1.0; mask.inputs["To Max"].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    dent = nt.nodes.new("ShaderNodeTexNoise"); dent.inputs["Scale"].default_value = 30; dent.inputs["Detail"].default_value = 2
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.35
    for a_, b_ in ((tc.outputs["Object"], fpv.inputs["Vector"]), (tc.outputs["Object"], ring.inputs["Vector"]),
                   (tc.outputs["Object"], dent.inputs["Vector"]), (fpv.outputs["Distance"], mask.inputs["Value"]),
                   (ring.outputs["Fac"], mul.inputs[0]), (mask.outputs["Result"], mul.inputs[1]),
                   (mul.outputs[0], add.inputs[0]), (dent.outputs["Fac"], add.inputs[2])):
        nt.links.new(a_, b_)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.006
    nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_for(color, rim=False):
    key = (STYLE, color, rim)
    if key in MATS:
        return MATS[key]
    if STYLE == "felt":
        m = m_felt(color)
    elif STYLE == "toon":
        m = m_toon(color, rim)
    elif STYLE == "acrylic":
        m = m_acrylic_edge(color) if rim else m_acrylic(color)
    else:
        m = m_clay(color)
    MATS[key] = m
    return m


CLAY_TEX = None
if STYLE == "clay":
    CLAY_TEX = bpy.data.textures.new("Lumps", "CLOUDS"); CLAY_TEX.noise_scale = 0.12


def clay_dome(me, outline, H, rings=5):
    n = len(outline)
    if n < 3:
        return
    cx = sum(p[0] for p in outline) / n; cz = sum(p[1] for p in outline) / n
    bm = bmesh.new()
    back = [bm.verts.new((x, 0.0, z)) for x, z in outline]
    prev = back
    rows = []
    for k in range(rings + 1):
        t = k / rings
        shrink = 0.06 + 0.56 * (1 - math.cos(t * math.pi / 2)) ** 1.6 if k else 0.0
        h = H * math.sin(t * math.pi / 2) ** 0.6 if k else H * 0.15
        row = [bm.verts.new((cx + (x - cx) * (1 - shrink), -h, cz + (z - cz) * (1 - shrink))) for x, z in outline]
        rows.append(row)
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((back[i], back[j], rows[0][j], rows[0][i]))
        except ValueError:
            pass
        for r in range(rings):
            try:
                bm.faces.new((rows[r][i], rows[r][j], rows[r + 1][j], rows[r + 1][i]))
            except ValueError:
                pass
    try:
        bm.faces.new(rows[-1])
    except ValueError:
        pass
    try:
        bm.faces.new(back[::-1])
    except ValueError:
        pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me.clear_geometry()
    bm.to_mesh(me); bm.free()


# ============================================================================ the styled cut
def styled_cut(points, y, color, thick=0.008, jitter=0.0025, tilt=0.6, name="cut", pivot=None, rot=0.0, core=True):
    if STYLE == "toon":
        jitter, tilt = 0.0, 0.0
    elif STYLE == "acrylic":
        jitter, tilt = 0.0, 0.0
    elif STYLE == "felt":
        jitter = jitter * 1.6
    o = _orig_cut(points, y, color, thick=thick, jitter=jitter, tilt=tilt, name=name, pivot=pivot, rot=rot, core=True)
    me = o.data
    me.materials.clear()
    me.materials.append(mat_for(color)); me.materials.append(mat_for(color, rim=True))
    sd, bv = o.modifiers["t"], o.modifiers["b"]
    if STYLE == "felt":
        sd.thickness = thick * 0.8; bv.width = thick * 0.3; bv.segments = 3
        sd.material_offset_rim = 0
    elif STYLE == "toon":
        sd.thickness = thick * 0.6; bv.width = 0.0001; bv.segments = 1
        sd.material_offset_rim = 1
    elif STYLE == "acrylic":
        sd.thickness = thick * 0.95; bv.width = thick * 0.08; bv.segments = 2
        sd.material_offset_rim = 1
    else:   # clay: rebuild as a domed pillow (flat back, rounded front)
        o.modifiers.remove(sd); o.modifiers.remove(bv)
        outline = [(v.co.x, v.co.z) for v in me.vertices]
        clay_dome(me, outline, min(0.03, max(thick * 2.2, 0.35 * math.sqrt(poly_area(outline)) * 0.18)))
        sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
        dp = o.modifiers.new("d", "DISPLACE"); dp.texture = CLAY_TEX; dp.strength = 0.003; dp.texture_coords = "GLOBAL"
    for p in me.polygons:
        p.use_smooth = True
    PIECES.append((o, color, poly_area(points), points, y, thick))
    return o


P.cut = styled_cut
cut = styled_cut
circ, rrect, limb, blob, wave_rect, leaf = P.circ, P.rrect, P.limb, P.blob, P.wave_rect, P.leaf

# ============================================================================ set
DAY_SKY = {"felt": "#9ED3F0", "toon": "#5DB8F5", "acrylic": "#243A7A", "clay": "#9FD0EA"}[STYLE]
WALL = {"felt": "#F3D9B4", "toon": "#F7E3C2", "acrylic": "#2B2F55", "clay": "#F0D2A8"}[STYLE]
STRIPE = {"felt": "#EBCB9E", "toon": "#F0D6AE", "acrylic": "#343A66", "clay": "#E8C595"}[STYLE]

cut(rrect(0, 2.2, 8, 5.2, 0.01), 2.9, WALL, jitter=0, tilt=0)
for i in range(-8, 9):
    cut(rrect(i * 0.36, 2.2, 0.16, 5.0, 0.01), 2.86, STRIPE, thick=0.003, jitter=0.001, tilt=0, core=False)
WX, WZ, WW, WH = 0.62, 2.15, 1.25, 1.2
cut(rrect(WX, WZ, WW, WH, 0.05), 2.82, DAY_SKY, tilt=0)
CLOUDS = []
for (x, z, r, sx, seed) in ((-0.3, 0.25, 0.16, 1.7, 2), (0.3, -0.05, 0.14, 1.9, 4), (-0.05, -0.38, 0.12, 2.2, 6)):
    o = cut(blob(0, 0, r, bumps=6, amp=0.28, seed=seed, sx=sx), 2.78, "#FFFFFF" if STYLE != "acrylic" else "#8FA6E8")
    o.location.x = WX + x; o.location.z = WZ + z
    CLOUDS.append(o)
sun = cut(circ(WX + 0.38, WZ + 0.33, 0.13), 2.77, "#FFE27A" if STYLE != "acrylic" else "#FFF1C9")
for (x, z, ww, hh) in ((WX, WZ + WH / 2, WW + 0.14, 0.09), (WX, WZ - WH / 2, WW + 0.14, 0.09), (WX - WW / 2, WZ, 0.09, WH + 0.1),
                       (WX + WW / 2, WZ, 0.09, WH + 0.1), (WX, WZ, 0.06, WH), (WX, WZ + 0.02, WW, 0.06)):
    cut(rrect(x, z, ww, hh, 0.02), 2.66, "#FFF8EC")
cut(rrect(WX, WZ - WH / 2 - 0.07, WW + 0.35, 0.08, 0.03), 2.6, "#FFF8EC")
CURT = "#E35D55"
cut(wave_rect(WX - WW / 2 - 0.28, WX - WW / 2 + 0.06, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.55, CURT)
cut(wave_rect(WX + WW / 2 - 0.06, WX + WW / 2 + 0.28, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.55, CURT)
cut(rrect(WX, WZ + WH / 2 + 0.16, WW + 0.75, 0.05, 0.02), 2.5, "#8C5A36")
# shelf + jars + clock
cut(rrect(-1.2, 2.05, 1.1, 0.07, 0.025), 2.6, "#C98B57")
for (x, c, hh) in ((-1.55, "#E35D55", 0.3), (-1.25, "#5CC98A", 0.36), (-0.95, "#3B8FE0", 0.27)):
    cut(rrect(x, 2.085 + hh / 2, 0.2, hh, 0.06), 2.55, c)
    cut(rrect(x, 2.09 + hh, 0.23, 0.06, 0.02), 2.52, "#F7F1E3")
cut(circ(-1.2, 2.85, 0.24), 2.6, "#FFFAF0")
cut(circ(-1.2, 2.85, 0.205), 2.57, "#F2E6CF", thick=0.004)
cut(limb((-1.2, 2.85), (-1.2, 3.0), 0.03), 2.54, "#2A2430", thick=0.004)
cut(limb((-1.2, 2.85), (-1.1, 2.8), 0.03), 2.54, "#2A2430", thick=0.004)
# floor + back counter
f = cut(rrect(0, 0, 9, 9, 0), -2.0, "#C68F5C", jitter=0, tilt=0); f.rotation_euler.x = math.radians(90); f.location.z = -0.02
cut(rrect(0, 0.9, 8, 0.12, 0.02), 2.4, "#B37A48", tilt=0)


# ============================================================================ kids (each grouped under an empty so it can breathe)
def group(build):
    before = set(bpy.data.objects)
    build()
    new = [o for o in bpy.data.objects if o not in before]
    return new


def parent_to(objs, name, pivot):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = pivot
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy(); o.parent = e; o.matrix_world = mw
    return e


mia_objs = group(lambda: AK.build("mia", -0.36, y=0.75, s=1.45, mood="smile", arm_l=20, arm_r=150))
leo_objs = group(lambda: AK.build("leo", 0.42, y=0.82, s=1.55, mood="grin", arm_l=25, arm_r=30))
mia = parent_to(mia_objs, "MiaRig", (-0.36, 0.75, 0.6))
leo = parent_to(leo_objs, "LeoRig", (0.42, 0.82, 0.6))
# spread the kid layers in depth so thick materials (clay, felt, acrylic) don't collide
SPREAD = {"felt": 2.0, "toon": 1.0, "acrylic": 2.0, "clay": 2.8}[STYLE]
for o in mia_objs + leo_objs:
    o.location.y *= SPREAD
    # thickness can grow with the gap
    if "t" in o.modifiers:
        o.modifiers["t"].thickness *= SPREAD
        o.modifiers["b"].width *= SPREAD

# ============================================================================ table + cocoa experiment
cut(rrect(0, 0.62, 3.0, 0.11, 0.04), 0.35, "#E2A86F")
cut(rrect(0, 0.56, 2.9, 0.05, 0.02), 0.33, "#C48650")
cut(rrect(0, 0.28, 2.7, 0.56, 0.05), 0.38, "#B97A46")
for i in range(4):
    cut(rrect(-0.9 + i * 0.6, 0.28, 0.012, 0.52, 0.004), 0.36, "#9E6436", thick=0.003, core=False)
# mug of cocoa (front centre-right) + plate of cookies (left)
MX, MZ = 0.04, 0.8
cut(rrect(MX, MZ, 0.28, 0.32, 0.05), 0.2, "#E8475A")
cut(circ(MX + 0.17, MZ + 0.02, 0.085), 0.21, "#E8475A"); cut(circ(MX + 0.17, MZ + 0.02, 0.045), 0.195, "#F0D2A8", thick=0.004)
cut(rrect(MX, MZ + 0.15, 0.24, 0.045, 0.02), 0.185, "#6B3A22")
cut(rrect(MX, MZ + 0.03, 0.18, 0.045, 0.02), 0.18, "#FFFFFF", thick=0.004)         # white band on the mug
cut(circ(-0.68, 0.7, 0.24, n=28, a0=math.pi, a1=2 * math.pi), 0.22, "#E8EEF5")
cut(rrect(-0.68, 0.68, 0.52, 0.03, 0.015), 0.2, "#CBD5E2", thick=0.004)
for (x, z) in ((-0.78, 0.76), (-0.6, 0.77), (-0.69, 0.83)):
    cut(circ(x, z, 0.085), 0.24, "#C98B4E")
    for k in range(3):
        cut(circ(x + 0.03 * math.cos(k * 2.1), z + 0.03 * math.sin(k * 2.1), 0.014), 0.23, "#4A2A1A", thick=0.003)

# steam puffs: rise, grow, then shrink away (staggered so it loops)
STEAM = []
for k in range(3):
    o = cut(blob(0, 0, 0.07, bumps=5, amp=0.3, seed=10 + k), 0.16, "#FFFFFF" if STYLE != "acrylic" else "#CFE3FF")
    STEAM.append(o)

# foreground leaves (out of focus)
for i, (x, z, L, Wd, a) in enumerate(((-1.15, -0.1, 0.75, 0.26, 70), (-1.25, -0.1, 0.65, 0.22, 100),
                                       (1.2, -0.1, 0.7, 0.24, 105), (1.1, -0.1, 0.55, 0.2, 75))):
    cut(leaf(x, z, L, Wd, a), -0.55 - 0.03 * i, "#3F9E5F" if i % 2 else "#2E7D4A")


# ============================================================================ animation (same for every look)
def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


T = max(N, 2)
STEP = 2 if STYLE == "clay" else 4
for f in range(1, T + 1, STEP):
    ph = (f - 1) / 24.0
    key(mia, f, location=Vector((-0.36, 0.75, 0.45 + 0.012 * math.sin(ph * 5.0))),
        rotation_euler=(0, math.radians(1.6 * math.sin(ph * 2.5)), 0))
    key(leo, f, location=Vector((0.42, 0.82, 0.45 + 0.014 * math.sin(ph * 5.0 + 1.3))),
        rotation_euler=(0, math.radians(-1.4 * math.sin(ph * 2.5 + 0.7)), 0))
for i, o in enumerate(CLOUDS):
    x0 = o.location.x
    key(o, 1, location=Vector((x0, o.location.y, o.location.z)))
    key(o, T, location=Vector((x0 + 0.12 + 0.04 * i, o.location.y, o.location.z)))
for k, o in enumerate(STEAM):
    period = 36
    for f in range(1, T + 1, 2 if STYLE == "clay" else 3):
        u = ((f - 1) / period + k / 3.0) % 1.0
        s = math.sin(math.pi * u) * (0.7 + 0.6 * u)
        key(o, f, location=Vector((MX - 0.02 + 0.06 * math.sin(u * 6 + k), 0.16, MZ + 0.22 + 0.75 * u)),
            scale=Vector((max(0.01, s),) * 3))

cam, tgt = K.camera((0.2, -3.0, 1.45), (0.03, 0.8, 1.45), lens=36)
c0, c1 = Vector((0.2, -3.05, 1.43)), Vector((0.05, -2.65, 1.5))
for f in (list(range(1, T + 1, 2)) + [T] if STYLE == "clay" else (1, T)):
    u = (f - 1) / max(1, T - 1); u = u * u * (3 - 2 * u)
    key(cam, f, location=c0.lerp(c1, u))
cam.data.dof.use_dof = True
cam.data.dof.focus_object = tgt

# ============================================================================ per-look lighting, engine, post
sc.render.film_transparent = False
vt = sc.view_settings


def cycles(samples):
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = os.environ.get("FF_DENOISE", "1") == "1"
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
    sc.cycles.device = "CPU"
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03


def compositor_glare(kind="FOG_GLOW", threshold=0.9, size=7, mix=0.0, lens_dist=0.0):
    sc.use_nodes = True
    nt = sc.node_tree
    rl = nt.nodes.get("Render Layers") or nt.nodes.new("CompositorNodeRLayers")
    comp = nt.nodes.get("Composite") or nt.nodes.new("CompositorNodeComposite")
    g = nt.nodes.new("CompositorNodeGlare"); g.glare_type = kind; g.threshold = threshold; g.size = size; g.mix = mix
    last = g
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    if lens_dist:
        ld = nt.nodes.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = lens_dist
        nt.links.new(g.outputs["Image"], ld.inputs["Image"]); last = ld
    nt.links.new(last.outputs["Image"], comp.inputs["Image"])


def stitches():
    """Running stitch in a contrasting thread, inset from the edge of the bigger felt pieces."""
    thread = m_thread("#FFF6E0"); dark = m_thread("#3A2A22")
    for (o, color, area, pts, y, thick) in list(PIECES):
        if area < 0.012 or area > 2.0 or len(pts) < 8:
            continue
        cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
        c = lin(color); lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        tm = dark if lum > 0.55 else thread
        # walk the outline, drop a dash every ~0.05
        L = 0.0; acc = 0.0; on = True
        inset = 0.022
        for i in range(len(pts)):
            x1, z1 = pts[i]; x2, z2 = pts[(i + 1) % len(pts)]
            seg = math.hypot(x2 - x1, z2 - z1)
            if seg < 1e-6:
                continue
            acc += seg
            if acc < 0.045:
                continue
            acc = 0.0
            on = not on
            if not on:
                continue
            mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
            dx, dz = cx - mx, cz - mz; dl = math.hypot(dx, dz) or 1
            mx += dx / dl * inset; mz += dz / dl * inset
            ang = math.atan2(z2 - z1, x2 - x1)
            loc = o.matrix_world @ Vector((mx, -thick * 0.55, mz))
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0042, depth=0.028, location=loc,
                                                rotation=(0, math.pi / 2 - ang, 0))
            s = bpy.context.active_object; s.data.materials.append(tm)
            s.parent = o; s.matrix_parent_inverse = o.matrix_world.inverted()


def fuzz():
    """Short hair fibres on the felt pieces (real geometry, rendered as Cycles curves)."""
    for (o, color, area, pts, y, thick) in PIECES:
        if area < 0.004 or area > 3.0 or o.matrix_world.translation.y < 0.1:
            continue
        ps = o.modifiers.new("fuzz", "PARTICLE_SYSTEM").particle_system
        st = ps.settings
        st.type = "HAIR"; st.count = int(min(3000, 1800 * area + 60)); st.hair_length = 0.005
        st.use_advanced_hair = False; st.emit_from = "FACE"
        st.brownian_factor = 0.0; st.factor_random = 0.5; st.normal_factor = 1.0
        st.rendered_child_count = 0
        st.root_radius = 0.0004; st.tip_radius = 0.00005 if hasattr(st, "tip_radius") else 0
        st.material = 1
        st.use_hair_bspline = False
        try:
            st.radius_scale = 0.0006; st.root_radius = 1.0; st.tip_radius = 0.1
        except Exception:
            pass


if STYLE == "felt":
    cycles(int(os.environ.get("FF_SAMPLES", 96)))
    K.world(sc, K.hexc("#CFE6F5"), 0.55)
    K.area("Window", (WX + 0.2, 4.5, 3.4), (0, 0.6, 1.0), 900, 2.5, K.hexc("#FFF2DD"))
    K.area("Key", (-2.6, -3.0, 3.8), (0, 0.9, 1.2), 650, 2.2, K.hexc("#FFE0B8"))
    K.area("Fill", (3.0, -3.0, 1.6), (0, 0.9, 1.2), 160, 4.0, K.hexc("#CAD8FF"))
    cam.data.dof.aperture_fstop = 1.4          # tilt-shift miniature
    bpy.context.view_layer.update()
    stitches()
    if os.environ.get("FF_FUZZ", "0") == "1":
        fuzz()
    vt.look = "AgX - Base Contrast" if vt.view_transform == "AgX" else "None"
elif STYLE == "toon":
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.06; sc.eevee.bloom_threshold = 0.95
    sc.eevee.use_gtao = False
    vt.view_transform = "Standard"; vt.look = "None"
    K.world(sc, K.hexc("#FFFFFF"), 0.25)
    sunl = bpy.data.lights.new("Sun", "SUN"); sunl.energy = 3.2; sunl.angle = math.radians(1.5)
    so = bpy.data.objects.new("Sun", sunl); bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), math.radians(-25), math.radians(20))
    cam.data.dof.use_dof = False
    # Line Art outlines over the whole scene
    gpd = bpy.data.grease_pencils.new("Lines")
    gpo = bpy.data.objects.new("Lines", gpd); bpy.context.collection.objects.link(gpo)
    gmat = bpy.data.materials.new("Ink"); bpy.data.materials.create_gpencil_data(gmat)
    gmat.grease_pencil.color = K.hexc("#1A1624")
    gpd.materials.append(gmat)
    lay = gpd.layers.new("Lines"); lay.frames.new(1)
    la = gpo.grease_pencil_modifiers.new("LineArt", "GP_LINEART")
    la.source_type = "SCENE"; la.target_layer = "Lines"; la.target_material = gmat
    la.thickness = max(2, int(4 * W / 1080)); la.opacity = 1.0
    la.use_crease = False; la.use_contour = True; la.use_intersection = False; la.use_material = False
    la.use_edge_mark = False; la.use_loose = False
    try:
        la.use_fuzzy_intersections = False; la.use_overlap_edge_type_support = False
    except Exception:
        pass
    sc.render.line_thickness_mode = "ABSOLUTE"
elif STYLE == "acrylic":
    cycles(int(os.environ.get("FF_SAMPLES", 128)))
    K.world(sc, K.hexc("#0E1230"), 0.25)
    # light through the window + a warm pendant, with room haze to show the shafts
    sp = bpy.data.lights.new("Beam", "SPOT"); sp.energy = 2600; sp.spot_size = math.radians(28); sp.spot_blend = 0.3
    sp.color = K.hexc("#BFD4FF")[:3]; sp.shadow_soft_size = 0.05
    spo = bpy.data.objects.new("Beam", sp); bpy.context.collection.objects.link(spo); spo.location = (WX + 0.6, 5.5, 4.2)
    K.look_at(spo, (0.0, 0.3, 0.7))
    K.point("Pendant", (-0.2, 0.2, 2.8), 120, K.hexc("#FFC98A"), 0.1)
    K.area("Front", (0.5, -3.5, 2.0), (0, 0.8, 1.2), 140, 3.0, K.hexc("#9DB6FF"))
    vol = bpy.data.materials.new("Haze"); vol.use_nodes = True
    vnt = vol.node_tree; vnt.nodes.remove(vnt.nodes["Principled BSDF"])
    pv = vnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.022
    vnt.links.new(pv.outputs[0], vnt.nodes["Material Output"].inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.6, 1.6)); hz = bpy.context.active_object
    hz.scale = (6, 5.0, 5); hz.data.materials.append(vol); hz.visible_camera = True
    # a few drifting sparkles in the beam
    smat = bpy.data.materials.new("Spark"); smat.use_nodes = True
    sb = smat.node_tree.nodes["Principled BSDF"]; sb.inputs["Emission Color"].default_value = K.hexc("#FFE9B0")
    sb.inputs["Emission Strength"].default_value = 12
    rs = random.Random(3)
    for i in range(26):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.008, subdivisions=1,
                                              location=(rs.uniform(-0.6, 1.4), rs.uniform(-0.2, 1.8), rs.uniform(0.9, 2.6)))
        s = bpy.context.active_object; s.data.materials.append(smat)
        z0 = s.location.z
        key(s, 1, location=Vector(s.location)); key(s, T, location=Vector((s.location.x + 0.05, s.location.y, z0 + 0.12)))
    cam.data.dof.aperture_fstop = 2.2
    sc.use_nodes = True
    nt = sc.node_tree
    rl = nt.nodes.get("Render Layers"); comp = nt.nodes.get("Composite")
    sob = nt.nodes.new("CompositorNodeFilter"); sob.filter_type = "SOBEL"
    gain = nt.nodes.new("CompositorNodeMixRGB"); gain.blend_type = "MULTIPLY"; gain.inputs[2].default_value = (2.2, 2.2, 2.6, 1)
    glow = nt.nodes.new("CompositorNodeGlare"); glow.glare_type = "FOG_GLOW"; glow.threshold = 0.25; glow.size = 6; glow.mix = 0.2
    add = nt.nodes.new("CompositorNodeMixRGB"); add.blend_type = "ADD"; add.inputs[0].default_value = 0.42
    g2 = nt.nodes.new("CompositorNodeGlare"); g2.glare_type = "FOG_GLOW"; g2.threshold = 0.85; g2.size = 8; g2.mix = 0.0
    nt.links.new(rl.outputs["Image"], sob.inputs["Image"]); nt.links.new(sob.outputs[0], gain.inputs[1])
    nt.links.new(gain.outputs[0], glow.inputs["Image"])
    nt.links.new(rl.outputs["Image"], g2.inputs["Image"])
    nt.links.new(g2.outputs[0], add.inputs[1]); nt.links.new(glow.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], comp.inputs["Image"])
    vt.look = "AgX - High Contrast" if vt.view_transform == "AgX" else "None"
else:   # clay
    cycles(int(os.environ.get("FF_SAMPLES", 96)))
    K.world(sc, K.hexc("#D9E6F0"), 0.45)
    k = K.area("Key", (-2.4, -2.2, 3.2), (0, 0.9, 1.2), 1300, 0.35, K.hexc("#FFE3C4"))
    K.area("Window", (WX + 0.2, 4.5, 3.4), (0, 0.6, 1.0), 500, 2.0, K.hexc("#FFF4E0"))
    K.area("Bounce", (2.6, -2.2, 0.6), (0, 0.9, 1.2), 120, 3.0, K.hexc("#FFD2B0"))
    cam.data.dof.aperture_fstop = 2.8
    # stop-motion: 12 fps holds + every piece "boils" a hair between holds
    rb = random.Random(5)
    movers = [p[0] for p in PIECES if p[2] > 0.002]
    for o in movers[::2]:
        base = o.location.copy(); rz = o.rotation_euler.copy()
        for f in range(1, T + 1, 2):
            o.location = base + Vector((rb.uniform(-1, 1) * 0.0012, 0, rb.uniform(-1, 1) * 0.0012))
            o.keyframe_insert("location", frame=f)
    vt.look = "AgX - Medium High Contrast" if vt.view_transform == "AgX" else "None"
    sc.render.fps = 24

if STYLE == "clay":
    # hold every other frame (12 fps feel) for all animated things, including the camera
    for a in bpy.data.actions:
        for fc in K.fcurves(a):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    sc.frame_step = 1

sc.render.image_settings.file_format = "PNG"
sc.render.filepath = f"{out}/{STYLE}_"
stills = os.environ.get("FF_STILLS")
if os.environ.get("FF_NORENDER"):
    pass
elif stills:
    for f in [int(x) for x in stills.split(",")]:
        sc.frame_set(f)
        sc.render.filepath = f"{out}/{STYLE}_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
