"""Paper-craft diorama kit for s002 (style A, chosen 2026-12-07).
Copied from episodes/s001-paper-fold/blender/style_test.py (cut/circ/rrect/paper_kid) and made animatable:
every kid is parented to empties (root, head, eyes, mouth, arms). Swap to the shared kit once it exists."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
import ff3d as K
import paper3d as P3   # shared paper look (jittered edges, mottling, light core on the rim)

PM = {}


def paper_mat(name, color, fiber=0.06, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = 0.92
    b.inputs["Subsurface Weight"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = color; b.inputs["Emission Strength"].default_value = emit
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 220; n.inputs["Detail"].default_value = 8
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 8
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.3
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = fiber
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n2.outputs["Fac"], add.inputs[0]); nt.links.new(n.outputs["Fac"], add.inputs[2])
    nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def pm(color, emit=0.0):
    k = (color, emit)
    if k not in PM:
        PM[k] = paper_mat(f"P{color}{emit}", K.hexc(color), emit=emit)
    return PM[k]


def cut(points, y, color, thick=0.012, emit=0.0, name="cut", parent=None, mat=None):
    """Paper cut-out: 2D outline (x,z) at depth y, real thickness, soft edges. Coords are world coords;
    if parent is given the object keeps its world placement."""
    if not emit and mat is None:
        o = P3.cut(points, y, color, thick=thick, name=name, tilt=0.3)
        if parent is not None:
            attach(o, parent)
        return o
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((p[0], 0, p[1])) for p in points]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location.y = y
    me.materials.append(mat or pm(color, emit))
    sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness = thick; sd.offset = 0
    bv = o.modifiers.new("b", "BEVEL"); bv.width = thick * 0.35; bv.segments = 2; bv.limit_method = "ANGLE"
    if parent is not None:
        attach(o, parent)
    return o


def attach(o, parent):
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()


def piv(name, loc, parent=None):
    e = K.empty(name, loc)
    bpy.context.view_layer.update()
    if parent is not None:
        attach(e, parent)
    bpy.context.view_layer.update()
    return e


def circ(cx, cz, r, n=48, sx=1.0, a0=0.0, a1=2 * math.pi):
    full = a1 - a0 >= 6.28
    return [(cx + sx * r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + (0 if full else 1))]


def rrect(cx, cz, w_, h_, r, n=8):
    r = min(r, w_ / 2 - 1e-4, h_ / 2 - 1e-4) if r > 0 else 0
    if r <= 0:
        return [(cx + w_ / 2, cz + h_ / 2), (cx - w_ / 2, cz + h_ / 2), (cx - w_ / 2, cz - h_ / 2), (cx + w_ / 2, cz - h_ / 2)]
    pts = []
    for (qx, qz, a) in ((cx + w_ / 2 - r, cz + h_ / 2 - r, 0), (cx - w_ / 2 + r, cz + h_ / 2 - r, 90),
                        (cx - w_ / 2 + r, cz - h_ / 2 + r, 180), (cx + w_ / 2 - r, cz - h_ / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n); pts.append((qx + r * math.cos(t), qz + r * math.sin(t)))
    return pts


MIA = dict(shirt="#FFC233", skin="#F6CFAE", hair="#3A2519", style="bob")
LEO = dict(shirt="#4FB6F0", skin="#A8714F", hair="#17151B", style="curly")


class PaperKid:
    """Built at the origin, then moved with .root. Parts: root, body, head, eyes, mouth_c/mouth_o, arm_l, arm_r."""

    def __init__(self, name, s, shirt, skin, hair, style, legs=True):
        d = 0.018
        L = lambda k: -k * d  # noqa: E731
        self.root = piv(name, (0, 0, 0))
        self.body = piv(name + "_body", (0, 0, 0), self.root)
        R = self.root if False else self.body
        if legs:
            for x in (-0.07, 0.07):
                cut(rrect(x * s, 0.2 * s, 0.075 * s, 0.32 * s, 0.03 * s), L(0), "#2F3B57", parent=R)
                cut(rrect(x * s + 0.01 * s, 0.04 * s, 0.13 * s, 0.07 * s, 0.03 * s), L(1), "#FAF7F0", parent=R)
        cut(rrect(0, 0.5 * s, 0.32 * s, 0.38 * s, 0.09 * s), L(1), shirt, parent=R)
        self.arm_l = piv(name + "_armL", (-0.19 * s, 0, 0.62 * s), R)
        self.arm_r = piv(name + "_armR", (0.19 * s, 0, 0.62 * s), R)
        for a, x in ((self.arm_l, -0.19), (self.arm_r, 0.19)):
            cut(rrect(x * s, 0.5 * s, 0.075 * s, 0.28 * s, 0.035 * s), L(2), shirt, parent=a)
            cut(circ(x * s, 0.35 * s, 0.045 * s), L(2.5), skin, parent=a)
        hz = 0.95 * s; Rr = 0.24 * s
        self.head = piv(name + "_head", (0, 0, 0.72 * s), R)
        H = self.head
        if style == "bob":
            cut(circ(0, hz + 0.02 * s, Rr * 1.2), L(0.5), hair, parent=H)
            cut(rrect(0, hz - 0.12 * s, Rr * 2.35, Rr * 1.1, Rr * 0.4), L(0.5), hair, parent=H)
        else:
            for i in range(9):
                a = math.radians(20 + i * 17.5)
                cut(circ(Rr * 0.95 * math.cos(a), hz + Rr * 0.85 * math.sin(a), Rr * 0.36), L(0.5), hair, parent=H)
        cut(circ(0, hz, Rr), L(1.5), skin, parent=H)
        for x in (-1, 1):
            cut(circ(x * Rr * 0.98, hz - 0.01 * s, Rr * 0.2), L(1.0), skin, parent=H)
        if style == "bob":
            cut(circ(0, hz + Rr * 0.55, Rr * 0.95, n=32, sx=1.05, a0=0, a1=math.pi), L(2.5), hair, parent=H)
            cut(circ(Rr * 0.6, hz + Rr * 0.62, Rr * 0.13), L(3.2), "#F2545B", parent=H)
        else:
            cut(circ(0, hz + Rr * 0.62, Rr * 0.85, n=32, sx=1.1, a0=0, a1=math.pi), L(2.5), hair, parent=H)
        self.eyes = piv(name + "_eyes", (0, 0, hz - Rr * 0.02), H)
        for x in (-0.36, 0.36):
            cut(circ(x * Rr, hz - Rr * 0.02, Rr * 0.12, sx=0.85), L(2.6), "#1C1A22", parent=self.eyes)
            cut(circ(x * Rr + Rr * 0.04, hz + Rr * 0.04, Rr * 0.04), L(3.2), "#FFFFFF", parent=self.eyes)
            cut(circ(x * Rr * 1.55, hz - Rr * 0.3, Rr * 0.13), L(2.4), "#F7A1A0", parent=H)
        self.mouth = piv(name + "_mouth", (0, 0, hz - Rr * 0.32), H)
        cut(circ(0, hz - Rr * 0.32, Rr * 0.12, n=20, a0=math.pi, a1=2 * math.pi), L(2.6), "#5A1E22", parent=self.mouth)
        self.s, self.hz, self.R = s, hz, Rr

    def place(self, x, y, z=0.0, f=None):
        self.root.location = (x, y, z)
        if f is not None:
            self.root.keyframe_insert("location", frame=f)
        bpy.context.view_layer.update()

    # animation helpers -------------------------------------------------------------------
    def blink(self, f, hold=1):
        for ff, z in ((f - 1, 1.0), (f, 0.1), (f + hold, 0.1), (f + hold + 1, 1.0)):
            self.eyes.scale = (1, 1, z); self.eyes.keyframe_insert("scale", frame=ff)

    def talk(self, f0, f1, rate=3):
        f, o = f0, True
        while f < f1:
            self.mouth.scale = (1.15, 1, 2.2) if o else (1, 1, 1); self.mouth.keyframe_insert("scale", frame=f)
            o = not o; f += rate
        self.mouth.scale = (1, 1, 1); self.mouth.keyframe_insert("scale", frame=f1)

    def smile(self, f, big=2.4):
        self.mouth.scale = (1.4, 1, big); self.mouth.keyframe_insert("scale", frame=f)

    def arm(self, f, side, deg):
        a = self.arm_r if side == "r" else self.arm_l
        a.rotation_euler = (0, math.radians(-deg if side == "r" else deg), 0); a.keyframe_insert("rotation_euler", frame=f)

    def tilt(self, f, deg):
        self.head.rotation_euler = (0, math.radians(deg), 0); self.head.keyframe_insert("rotation_euler", frame=f)

    def hop(self, f, h=0.06, dur=6):
        z0 = self.root.location.z
        for ff, z in ((f, z0), (f + dur // 2, z0 + h), (f + dur, z0)):
            self.root.location.z = z; self.root.keyframe_insert("location", index=2, frame=ff)


def keyv(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)


def lights_warm(key=520):
    K.area("Key", (-2.2, -2.6, 3.6), (0, 0.5, 1.2), key, 1.2, K.hexc("#FFE2BE"))
    K.area("Fill", (2.5, -3.0, 1.5), (0, 0.5, 1.0), 120, 4.0, K.hexc("#B9C8FF"))


def stars(n, x0, x1, z0, z1, y, seed=1, color="#FFF1CF"):
    import random
    r = random.Random(seed)
    for _ in range(n):
        cut(circ(r.uniform(x0, x1), r.uniform(z0, z1), r.uniform(0.012, 0.03), n=5), y, color, thick=0.004, emit=2.0)


class AnimeRig:
    """Final Mia/Leo (blender/anime_kid.py) made animatable the paper way: replacement animation.
    Each pose/face variant is built once and parented to its own root; show(f, name) swaps them on frame f
    (stop-motion). rig moves the whole kid."""

    def __init__(self, who, x, y, s, variants):
        import anime_kid as AK
        self.x, self.y = x, y
        self.rig = K.empty(who + "_rig", (x, y, 0))
        self.v, self.hands = {}, {}
        inv = Matrix.Translation((-x, -y, 0))
        for name, kw in variants.items():
            before = set(bpy.data.objects)
            self.hands[name] = AK.build(who, x, y, s, **kw)
            root = K.empty(f"{who}_{name}", (x, y, 0)); root.parent = self.rig; root.matrix_parent_inverse = inv
            for o in set(bpy.data.objects) - before - {root}:
                if o.parent is None:
                    o.parent = root; o.matrix_parent_inverse = inv
            self.v[name] = root
        self.names = list(variants)
        self.schedule = []

    def show(self, f, name):
        self.schedule.append((f, name))

    def bake(self):
        sch = sorted(self.schedule) or [(1, self.names[0])]
        if sch[0][0] > 1:
            sch.insert(0, (1, sch[0][1]))
        for n, root in self.v.items():
            for f, cur in sch:
                k = 1.0 if cur == n else 0.001
                root.scale = (k, k, k); root.keyframe_insert("scale", frame=f)
            if root.animation_data:
                for fc in root.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"

    def move(self, f, dx=0.0, dz=0.0):
        self.rig.location = (self.x + dx, self.y, dz); self.rig.keyframe_insert("location", frame=f)

    def hop(self, f, h=0.06, dur=6, dx=0.0):
        for ff, z in ((f, 0), (f + dur // 2, h), (f + dur, 0)):
            self.move(ff, dx, z)
