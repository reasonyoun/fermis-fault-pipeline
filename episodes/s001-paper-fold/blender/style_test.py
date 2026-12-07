"""Three look-dev options for the same moment (Mia holds up the sheet, Leo laughs, kitchen at night).
Run: blender -b -P style_test.py -- OUT W H 1 BLENDER_EEVEE paper|clay|toon"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "blender"))
import bpy, bmesh
from mathutils import Vector
import ff3d as K

out, w, h, N, extra = K.args()
STYLE = extra[0] if extra else "paper"
sc = K.setup(out, w, h, 1, samples=32)
sc.eevee.use_shadow_high_bitdepth = True
sc.eevee.light_threshold = 0.001


# ------------------------------------------------------------------------------------------- paper
def paper_mat(name, color, fiber=0.06):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = 0.92
    b.inputs["Subsurface Weight"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 220; n.inputs["Detail"].default_value = 8
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 8
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.3
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = fiber
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n2.outputs["Fac"], add.inputs[0]); nt.links.new(n.outputs["Fac"], add.inputs[2])
    nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


PM = {}
def pm(color):
    if color not in PM:
        PM[color] = paper_mat("P" + color, K.hexc(color))
    return PM[color]


def cut(points, y, color, thick=0.012, z0=0.0, x0=0.0, name="cut"):
    """A paper cut-out: 2D outline (x,z) placed at depth y, with real thickness and soft edges."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x0 + p[0], 0, z0 + p[1])) for p in points]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location.y = y
    me.materials.append(pm(color))
    sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness = thick; sd.offset = 0
    bv = o.modifiers.new("b", "BEVEL"); bv.width = thick * 0.35; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def circ(cx, cz, r, n=48, sx=1.0, a0=0.0, a1=2 * math.pi):
    return [(cx + sx * r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 6.28 else 1))]


def rrect(cx, cz, w_, h_, r, n=8):
    pts = []
    for (qx, qz, a) in ((cx + w_ / 2 - r, cz + h_ / 2 - r, 0), (cx - w_ / 2 + r, cz + h_ / 2 - r, 90),
                        (cx - w_ / 2 + r, cz - h_ / 2 + r, 180), (cx + w_ / 2 - r, cz - h_ / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n); pts.append((qx + r * math.cos(t), qz + r * math.sin(t)))
    return pts


def paper_kid(cx, y, s, shirt, skin, hair, style, laugh=False, arm_up=False):
    d = 0.018   # layer gap so each piece casts a little shadow on the one behind
    L = lambda k: y - k * d
    # legs + shoes
    for x in (-0.07, 0.07):
        cut(rrect(cx + x * s, 0.2 * s, 0.075 * s, 0.32 * s, 0.03 * s), L(0), "#2F3B57")
        cut(rrect(cx + x * s + 0.01 * s, 0.04 * s, 0.13 * s, 0.07 * s, 0.03 * s), L(1), "#FAF7F0")
    # body (rounded trapezoid tunic)
    body = [(cx - 0.17 * s, 0.32 * s), (cx + 0.17 * s, 0.32 * s), (cx + 0.13 * s, 0.68 * s), (cx - 0.13 * s, 0.68 * s)]
    cut(rrect(cx, 0.5 * s, 0.32 * s, 0.38 * s, 0.09 * s), L(1), shirt)
    # arms
    if arm_up:
        arm = cut(rrect(cx + 0.27 * s, 0.86 * s, 0.075 * s, 0.34 * s, 0.035 * s), L(3.4), shirt)
        cut(circ(cx + 0.3 * s, 1.04 * s, 0.05 * s), L(3.5), skin)
    else:
        cut(rrect(cx + 0.19 * s, 0.5 * s, 0.075 * s, 0.28 * s, 0.035 * s), L(2), shirt)
        cut(circ(cx + 0.19 * s, 0.35 * s, 0.045 * s), L(2.5), skin)
    cut(rrect(cx - 0.19 * s, 0.5 * s, 0.075 * s, 0.28 * s, 0.035 * s), L(2), shirt)
    cut(circ(cx - 0.19 * s, 0.35 * s, 0.045 * s), L(2.5), skin)
    # head
    hz = 0.95 * s; R = 0.24 * s
    if style == "bob":
        cut(circ(cx, hz + 0.02 * s, R * 1.2), L(0.5), hair)            # hair behind
        cut(rrect(cx, hz - 0.12 * s, R * 2.35, R * 1.1, R * 0.4), L(0.5), hair)
    else:
        for i in range(9):
            a = math.radians(20 + i * 17.5)
            cut(circ(cx + R * 0.95 * math.cos(a), hz + R * 0.85 * math.sin(a), R * 0.36), L(0.5), hair)
    cut(circ(cx, hz, R), L(1.5), skin)
    for x in (-1, 1):
        cut(circ(cx + x * R * 0.98, hz - 0.01 * s, R * 0.2), L(1.0), skin)
    if style == "bob":
        cut(circ(cx, hz + R * 0.55, R * 0.95, n=32, sx=1.05, a0=0, a1=math.pi), L(2.5), hair)   # fringe
        cut(circ(cx + R * 0.6, hz + R * 0.62, R * 0.13), L(3.2), "#F2545B")                     # clip
    else:
        cut(circ(cx, hz + R * 0.62, R * 0.85, n=32, sx=1.1, a0=0, a1=math.pi), L(2.5), hair)
    # face
    for x in (-0.36, 0.36):
        cut(circ(cx + x * R, hz - R * 0.02, R * 0.12, sx=0.85), L(2.6), "#1C1A22")
        cut(circ(cx + x * R + R * 0.04, hz + R * 0.04, R * 0.04), L(3.2), "#FFFFFF")
        cut(circ(cx + x * R * 1.55, hz - R * 0.3, R * 0.13), L(2.4), "#F7A1A0")
    if laugh:
        cut(circ(cx, hz - R * 0.3, R * 0.24, n=24, a0=math.pi, a1=2 * math.pi), L(2.6), "#5A1E22")
    else:
        cut(circ(cx, hz - R * 0.32, R * 0.12, n=20, a0=math.pi, a1=2 * math.pi), L(2.6), "#5A1E22")


def paper_scene():
    K.world(sc, K.hexc("#2B2236"), 0.25)
    # back wall layers (stacked cards with real gaps)
    cut(rrect(0, 2.2, 7, 5, 0.0), 2.6, "#EBD3B2")
    cut(rrect(0.75, 2.15, 1.5, 1.25, 0.06), 2.5, "#22305E")                        # night window
    cut(circ(1.1, 2.45, 0.16), 2.45, "#FFF1CF")                                     # moon
    for (x, z) in ((0.25, 2.6), (0.45, 1.85), (1.3, 1.9), (0.7, 2.6), (1.35, 2.62)):
        cut(circ(x, z, 0.018, n=5), 2.45, "#FFF1CF", thick=0.006)
    for (x, z, ww, hh) in ((0.75, 2.8, 1.7, 0.09), (0.75, 1.5, 1.8, 0.1), (-0.05, 2.15, 0.09, 1.35),
                           (1.55, 2.15, 0.09, 1.35), (0.75, 2.15, 0.06, 1.25)):
        cut(rrect(x, z, ww, hh, 0.02), 2.4, "#FFF7EA")
    # wall shelf with jars
    cut(rrect(-1.25, 2.3, 1.1, 0.06, 0.02), 2.4, "#C98B57")
    for i, (x, c) in enumerate(((-1.6, "#F2545B"), (-1.3, "#5CC98A"), (-1.0, "#4FB6F0"))):
        cut(rrect(x, 2.47, 0.18, 0.28, 0.05), 2.35, c)
    # lamp
    cut(rrect(0, 3.2, 0.02, 1.0, 0.005), 1.6, "#2A2A30")
    cut([(-0.38, 2.55), (0.38, 2.55), (0.12, 2.8), (-0.12, 2.8)], 1.6, "#F0B23A")
    cut(circ(0, 2.53, 0.07), 1.62, "#FFE8B5")
    # floor (paper strip on a slight tilt so it reads as ground)
    f = cut(rrect(0, 0, 9, 9, 0), -2.0, "#C9945E"); f.rotation_euler.x = math.radians(90); f.location.z = -0.01
    for i in range(7):
        st = cut(rrect(-3 + i, 0, 0.012, 3.2, 0), 1.0, "#A8743F", thick=0.004)
        st.rotation_euler.x = math.radians(90); st.location.z = -0.002
    # table: top slab + legs, in front of the kids' bodies
    cut(rrect(0, 0.78, 2.4, 0.09, 0.03), -0.2, "#D9A46E")
    cut(rrect(0, 0.7, 2.3, 0.08, 0.02), -0.18, "#B8834F")
    for x in (-1.0, 1.0):
        cut(rrect(x, 0.36, 0.08, 0.72, 0.02), -0.19, "#A06C3E")
    # mug + fruit bowl on the table
    cut(rrect(-0.7, 0.9, 0.14, 0.17, 0.03), -0.05, "#F2545B")
    cut(circ(1.0, 0.86, 0.17, n=24, a0=math.pi, a1=2 * math.pi), -0.05, "#E8EEF5")
    for (x, c) in ((0.92, "#F2545B"), (1.05, "#5CC98A"), (0.99, "#FFC233")):
        cut(circ(x, 0.9, 0.06), -0.0, c)
    # kids stand behind the table
    paper_kid(-0.5, 0.25, 1.15, "#FFC233", "#F6CFAE", "#3A2519", "bob", arm_up=True)
    paper_kid(0.55, 0.25, 1.3, "#4FB6F0", "#A8714F", "#17151B", "curly", laugh=True)
    # held sheet (real white paper rectangle in Mia's raised hand)
    sh = cut(rrect(-0.16, 1.38, 0.24, 0.32, 0.005), 0.12, "#FFFDF8", thick=0.004)
    sh.rotation_euler.y = math.radians(-8)
    # foreground plant cut-outs (out of focus)
    for i, (x, z, r) in enumerate(((-1.25, 0.15, 0.32), (-1.05, 0.35, 0.25), (-1.4, 0.45, 0.22), (1.3, 0.1, 0.3), (1.15, 0.3, 0.22))):
        lf = cut(circ(x, z, r, sx=0.5), -1.1 - 0.05 * i, "#3F9E5F" if i % 2 else "#2E7D4A")
        lf.rotation_euler.y = math.radians(25 * (1 if i % 2 else -1))
    # light: one warm key from upper left gives the stacked-card shadows; cool window fill; lamp glow
    K.area("Key", (-2.2, -2.6, 3.6), (0, 0.5, 1.2), 520, 1.2, K.hexc("#FFE2BE"))
    K.area("Fill", (2.5, -3.0, 1.5), (0, 0.5, 1.0), 120, 4.0, K.hexc("#B9C8FF"))
    K.point("LampGlow", (0, 1.3, 2.45), 40, K.hexc("#FFD28A"), 0.1)
    cam, tgt = K.camera((0.05, -3.3, 1.25), (0.0, 0.3, 1.25), lens=36)
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 3.5; cam.data.dof.aperture_fstop = 2.0


# ------------------------------------------------------------------------------------- clay / toon
def solid_scene(style):
    K.kitchen()
    mia = K.Kid("Mia", K.YELLOW, K.SKIN[0], K.HAIR_DARK, "bob", 1.0, loc=(-0.5, -0.95, 0), rot_z=math.radians(-12))
    leo = K.Kid("Leo", K.SKY, K.SKIN[2], K.HAIR_BLACK, "curly", 1.15, loc=(0.55, -0.85, 0), rot_z=math.radians(14))
    mia.arm_r.rotation_euler = (0, math.radians(-145), 0)
    sh = K.sheet((0, 0, 0), size=(0.21, 0.30), thick=0.003); sh.parent = mia.arm_r
    sh.location = (0.07, -0.06, -0.46); sh.rotation_euler = (math.radians(90), 0, 0)
    mia.head.rotation_euler = (0, math.radians(-8), math.radians(-20))
    leo.head.rotation_euler = (math.radians(-18), 0, math.radians(15))
    leo.mouth.scale = (1.3, 1, 2.6)
    leo.arm_l.rotation_euler = (0, math.radians(35), 0); leo.arm_r.rotation_euler = (0, math.radians(-35), 0)
    if style == "clay":
        K.to_clay()
        K.world(sc, K.hexc("#3A3346"), 0.5)
    else:
        K.to_toon(outline=0.02, bands=(0.0, 0.25, 0.55))
        K.world(sc, K.hexc("#6B6F9A"), 0.8)
    cam, tgt = K.camera((0.1, -3.8, 1.2), (0.0, -0.7, 0.95), lens=28)
    cam.data.dof.use_dof = style == "clay"; cam.data.dof.focus_distance = 2.9; cam.data.dof.aperture_fstop = 2.4


if STYLE == "paper":
    paper_scene()
else:
    solid_scene(STYLE)
sc.render.filepath = f"{out}/{STYLE}.png"
bpy.ops.render.render(write_still=True)
