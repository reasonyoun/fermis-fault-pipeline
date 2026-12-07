"""Toy-town paper world for L001 (units = metres). Cars are driven by the sim trajectories (sim/export.py).

Everything is paper: road = grey card, lane dashes = white paper strips, cars = folded paper tubs with paper wheels,
trees = cone folds, hills = layered cut-outs. The cars move through a frame_change handler, so every render job
(any frame range) reproduces exactly the same picture.
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "blender"))
import ff3d as K
import paper3d as P3
import paper as P
from paper3d import cut, circ, rrect
from paper import keyv

DATA = os.path.join(HERE, "..", "sim", "data")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
REC = 0.25
CAR_COLORS = ["#F4A6B7", "#8FD3F4", "#FFD36B", "#A8E0A5", "#F6E7CF", "#C9B6F0", "#FFB38A", "#9DE0D6"]
MIA_RED, LEO_BLUE = "#E8433F", "#3FA7E8"
_mesh_cache = {}


# ---------------------------------------------------------------- mesh helpers
def _bm_box(bm, cx, cy, cz, sx, sy, sz):
    r = bmesh.ops.create_cube(bm, size=1.0)
    verts = r["verts"]
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=verts)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=verts)
    return verts


def mesh_from(name, build, bevel=0.0):
    key = name
    if key in _mesh_cache:
        return _mesh_cache[key]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    build(bm)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    _mesh_cache[key] = me
    return me


def obj(name, me, color=None, loc=(0, 0, 0), parent=None, mat=None):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc
    if not me.materials:
        me.materials.append(mat or P3.paper(color))
    elif mat is not None:      # shared mesh, per-object material (e.g. each car's heat-coloured deck)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    if parent is not None:
        o.parent = parent
    return o


def box(name, cx, cy, cz, sx, sy, sz, color, bevel=0.0, parent=None, emit=0.0):
    key = f"box{sx:.3f},{sy:.3f},{sz:.3f},{bevel},{color},{emit}"
    me = mesh_from(key, lambda bm: _bm_box(bm, 0, 0, 0, sx, sy, sz), bevel)
    if not me.materials and emit:
        me.materials.append(P.pm(color, emit))
    return obj(name, me, color, (cx, cy, cz), parent)


def cone(name, cx, cy, cz, r, h, color, n=7, parent=None):
    key = f"cone{r:.2f},{h:.2f},{color},{n}"

    def b(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=0.0, depth=h)
    me = mesh_from(key, b)
    return obj(name, me, color, (cx, cy, cz + h / 2), parent)


def cyl(name, cx, cy, cz, r, w, color, axis="y", n=14, parent=None):
    key = f"cyl{r:.2f},{w:.2f},{color},{axis}"

    def b(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=w)
        if axis == "y":
            bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
    me = mesh_from(key, b)
    return obj(name, me, color, (cx, cy, cz), parent)


# ---------------------------------------------------------------- text
def text(s, loc, size, color="#FFFFFF", emit=0.0, rot=(90, 0, 0), align="CENTER", parent=None):
    bpy.ops.object.text_add(location=loc, rotation=tuple(math.radians(a) for a in rot))
    t = bpy.context.object; t.data.body = s; t.data.size = size; t.data.extrude = size * 0.06
    t.data.align_x = align; t.data.align_y = "CENTER"
    try:
        t.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    t.data.materials.append(P.pm(color, emit))
    if parent is not None:
        t.parent = parent
    return t


# ---------------------------------------------------------------- the scene
def sun(strength=3.2, rot=(50, 0, 25), color="#FFF1D6"):
    l = bpy.data.lights.new("Sun", "SUN"); l.energy = strength; l.angle = math.radians(4); l.color = K.hexc(color)[:3]
    o = bpy.data.objects.new("Sun", l); bpy.context.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def setup_world(sc, sky="#8EC5EE", strength=0.8, sun_strength=4.5, sun_rot=(48, 0, 28), sun_color="#FFF1D6"):
    K.world(sc, K.hexc(sky), strength)
    sun(sun_strength, sun_rot, sun_color)
    sc.eevee.use_soft_shadows = True
    sc.eevee.shadow_cascade_size = "2048"


def ground_and_road(x0, x1, lanes=1, grass="#8CCB7A", road="#6E7380", dash_gap=14.0, quilt=True, seed=2, half_w=120.0):
    rnd = random.Random(seed)
    cx, sx = (x0 + x1) / 2, (x1 - x0) + 60
    box("Ground", cx, 0, -0.5, sx + 6000, 6000, 1.0, grass)
    if quilt:  # paper quilt of fields
        gs = ["#9AD68A", "#7FC070", "#A8DD94", "#86C97E", "#B7E0A0"]
        for i in range(int(sx / 55) + 4):
            x = x0 - 30 + rnd.uniform(0, sx); y = rnd.choice([-1, 1]) * rnd.uniform(14, 70)
            box("Field", x, y, 0.02 + 0.004 * (i % 5), rnd.uniform(25, 70), rnd.uniform(14, 40), 0.05, rnd.choice(gs))
    rw = 4.0 * lanes + 1.0
    box("Road", cx, 0, 0.02, sx, rw, 0.08, road)
    box("Shoulder", cx, rw / 2 + 0.2, 0.06, sx, 0.25, 0.04, "#E8E2D2"); box("Shoulder", cx, -rw / 2 - 0.2, 0.06, sx, 0.25, 0.04, "#E8E2D2")
    for ln in range(1, lanes):
        y = -rw / 2 + 4.0 * ln + 0.5
        n = int(sx / dash_gap) + 1
        for i in range(n):
            box("Dash", x0 - 30 + i * dash_gap, y, 0.08, 4.0, 0.22, 0.03, "#FFFFFF")
    for sgn in (-1, 1):
        n = int(sx / dash_gap) + 1
        for i in range(n):
            pass
    return rw


def scenery(x0, x1, side_view=True, seed=5, density=1.0, rw=5.0):
    rnd = random.Random(seed)
    greens = ["#4FA66A", "#5CB878", "#3F9460", "#6CC48A"]
    x = x0 - 20
    while x < x1 + 20:
        for sgn in (-1, 1):
            if rnd.random() < 0.75 * density:
                y = sgn * rnd.uniform(rw / 2 + 4, 26)
                h = rnd.uniform(5, 9)
                box("Trunk", x, y, h * 0.15, 0.5, 0.5, h * 0.3, "#9A6A44")
                cone("Tree", x, y, h * 0.25, h * 0.32, h * 0.9, rnd.choice(greens), n=rnd.choice([6, 7, 8]))
        x += rnd.uniform(9, 24) / max(density, 0.2)
    if side_view:
        rcol = ["#E86F6B", "#F4B860", "#6BB5E8", "#C9A0E8"]
        x = x0 - 40
        while x < x1 + 40:
            y = rnd.uniform(34, 70)
            w, h = rnd.uniform(9, 14), rnd.uniform(6, 10)
            box("House", x, y, h / 2, w, 8, h, rnd.choice(["#F6E7CF", "#FFE1B3", "#DDEBF5", "#F8D9D3"]))
            roof = box("Roof", x, y, h + 2.2, w + 1.2, 9, 0.5, rnd.choice(rcol)); roof.rotation_euler = (math.radians(0), 0, 0)
            cone("Roof2", x, y, h, w * 0.78, 4.4, rnd.choice(rcol), n=4).rotation_euler = (0, 0, math.radians(45))
            x += rnd.uniform(40, 90)
        # layered paper hills + sky card, far behind the houses
        for i, (yy, col, hh) in enumerate(((120, "#8CCB9A", 22), (150, "#6DB587", 34), (185, "#4F9C74", 48))):
            xx = x0 - 200
            while xx < x1 + 200:
                w = rnd.uniform(140, 260)
                cut(P3.circ(xx, -8, w / 2, n=40, rz=hh * rnd.uniform(0.7, 1.0)), yy, col, thick=0.6, jitter=0.0, tilt=0.0)
                xx += w * 0.7
        cut(rrect((x0 + x1) / 2, 60, (x1 - x0) + 700, 260, 0), 230, "#BFE3F5", thick=0.5, jitter=0.0, tilt=0.0)
        for i in range(10):
            cx = x0 - 150 + rnd.uniform(0, (x1 - x0) + 300); cz = rnd.uniform(60, 110)
            cut(P3.blob(cx, cz, rnd.uniform(14, 26), bumps=6, amp=0.2, sx=1.8), 215, "#FFFFFF", thick=0.6, jitter=0.0, tilt=0.0)


# ---------------------------------------------------------------- cars
class Fleet:
    """Cars driven from a sim case. Index 0 = Mia. Cars are built only for the indices given (cheap)."""

    def __init__(self, case, indices, lane_y=None, mia=0, leo=None, heat=False, seed=1, spd_mph_labels=None, figures=(), halo=False):
        if case:
            d = np.load(os.path.join(DATA, case + ".npz"))
            self.X, self.V = d["X"], d["V"]
            self.n = self.X.shape[1]
        else:
            self.X = self.V = None; self.n = 0
        self.ring = bool(case) and case.startswith("ring")
        self.lane_y = lane_y or {}
        self.heat = heat
        self.mia, self.leo = mia, leo
        rnd = random.Random(seed)
        self.halo_on = halo
        self.cars = {}
        for i in indices:
            col = MIA_RED if i == mia else (LEO_BLUE if i == leo else rnd.choice(CAR_COLORS))
            self.cars[i] = self._build(i, col, i in figures or i in (mia, leo))
        self.tmap = lambda f: 0.0
        self.labels = {}
        bpy.app.handlers.frame_change_pre.clear()
        bpy.app.handlers.frame_change_pre.append(self._update)
        self.extra = []  # callbacks f(frame, t) for scene-specific per-frame logic
        self.xshift = {}; self.heat_thr = 0.88; self.minlabels = False
        self.ring_R = None

    # -- build
    def _build(self, i, col, figure):
        root = K.empty(f"car{i}", (0, 0, 0))
        body = box(f"tub{i}", 0, 0, 0.62, 4.5, 1.9, 0.65, col, bevel=0.07, parent=root)
        box(f"dash{i}", 0.9, 0, 1.05, 0.5, 1.7, 0.4, "#FBF6EA", bevel=0.05, parent=root)
        box(f"wind{i}", 1.15, 0, 1.35, 0.1, 1.6, 0.5, "#BFE6F5", bevel=0.02, parent=root).rotation_euler = (0, math.radians(-25), 0)
        for sx in (-1.4, 1.4):
            for sy in (-1.0, 1.0):
                w = cyl(f"wh{i}", sx, sy, 0.4, 0.42, 0.28, "#4A4F5C", parent=root)
                cyl(f"hub{i}", sx, sy * 1.07, 0.4, 0.2, 0.06, "#F6E7CF", parent=root)
        dm = mesh_from("deckmesh", lambda bm: _bm_box(bm, 0, 0, 0, 1.9, 1.7, 0.05))
        if not dm.materials:
            dm.materials.append(self._mat("deckdefault", "#FFFFFF"))
        deck = obj(f"deck{i}", dm, None, (-1.15, 0, 0.97), root, mat=self._mat(f"deckmat{i}", col))
        halo = None
        if self.halo_on:
            halo = cyl(f"halo{i}", 0, 0, 0.14, 7.0, 0.04, "#FFFFFF", axis="z", n=20, parent=root)
            halo.material_slots[0].link = "OBJECT"; halo.material_slots[0].material = self._mat(f"halomat{i}", col)
            halo.hide_render = True
        lights = []
        for sy in (-0.6, 0.6):
            lights.append(box(f"tl{i}", -2.28, sy, 0.78, 0.08, 0.34, 0.22, "#FF3B30", parent=root, emit=7.0))
        figure_obj = None
        if figure:
            figure_obj = self._figure(i, root, col)
        return dict(root=root, deck=deck, lights=lights, base=col, fig=figure_obj, mat=deck.material_slots[0].material, rig=None, halo=halo)

    def _mat(self, name, color):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = K.hexc(color); b.inputs["Roughness"].default_value = 0.9
        return m

    def _figure(self, i, root, col):
        # faceless paper driver (everyone except Mia and Leo)
        tc = random.Random(i).choice(["#7B8FD6", "#D68FA8", "#8FC9A0", "#D6B87B", "#9C8FD6"])
        t = box(f"torso{i}", 0.2, 0, 1.25, 0.55, 0.6, 0.6, tc, bevel=0.1, parent=root)
        h = cyl(f"head{i}", 0.2, 0, 1.85, 0.3, 0.6, "#F3D9C0", axis="z", parent=root)
        return (t, h)

    # -- placing kids in cars
    def kid(self, i, who, variants, s=1.35, seat=(0.25, 0.0, 0.62)):
        seat_e = K.empty(f"seat{i}", seat); seat_e.parent = self.cars[i]["root"]
        rig = P.AnimeRig(who, 0.0, 0.0, s, variants)
        rig.rig.parent = seat_e
        rig.rig.matrix_parent_inverse = seat_e.matrix_world.inverted() if False else rig.rig.matrix_parent_inverse
        # AnimeRig builds in world coords at (0,0); parent with identity inverse so it follows the seat
        rig.rig.matrix_parent_inverse.identity()
        f = self.cars[i]["fig"]
        if f:
            for o in f:
                o.hide_render = True; o.hide_viewport = True
        self.cars[i]["rig"] = rig
        return rig

    # -- per frame
    def _update(self, scene, *a):
        f = scene.frame_current
        t = self.tmap(f)
        if self.X is None:
            for cb in self.extra:
                cb(f, t, None, None)
            return
        k = t / REC; i0 = int(max(0, min(self.X.shape[0] - 2, math.floor(k)))); a_ = min(1.0, max(0.0, k - i0))
        x = self.X[i0] * (1 - a_) + self.X[i0 + 1] * a_
        v = self.V[i0] * (1 - a_) + self.V[i0 + 1] * a_
        dv = (self.V[min(i0 + 2, self.V.shape[0] - 1)] - self.V[i0]) / (2 * REC)
        for i, c in self.cars.items():
            if self.ring:
                R = self.ring_R; ang = (x[i] / 230.0) * 2 * math.pi
                c["root"].location = (R * math.cos(ang), R * math.sin(ang), 0.0)
                c["root"].rotation_euler = (0, 0, ang + math.pi / 2)
            else:
                c["root"].location = (float(x[i]) + self.xshift.get(i, 0.0), self.lane_y.get(i, 0.0), 0.0)
            braking = (dv[i] < -0.7) or (v[i] < 0.6)
            for L in c["lights"]:
                s_ = 1.0 if braking else 0.001
                L.scale = (s_, s_, s_)
            if self.heat:
                fr = max(0.0, min(1.0, v[i] / max(1e-3, float(self.V[0, i]))))
                col = self._heat(fr, c["base"], self.heat_thr)
                c["mat"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = K.hexc(col)
                if c.get("halo") is not None:
                    slow = fr <= self.heat_thr
                    c["halo"].hide_render = not slow
                    if slow:
                        bsdf = c["halo"].material_slots[0].material.node_tree.nodes["Principled BSDF"]
                        bsdf.inputs["Base Color"].default_value = K.hexc(col)
                        bsdf.inputs["Emission Color"].default_value = K.hexc(col); bsdf.inputs["Emission Strength"].default_value = 1.2
            if i in self.labels:
                lab = self.labels[i]
                vv = float(self.V[:i0 + 2, i].min()) if self.minlabels else float(v[i])
                lab.data.body = f"{vv * 2.23694:.0f}"
        for cb in self.extra:
            cb(f, t, x, v)

    @staticmethod
    def _heat(fr, base, thr=0.88):
        if fr > thr:
            return base
        # slow = yellow/orange, stopped = red
        r = (1 - fr / thr)
        a = (0xFF, 0xD2, 0x3A); b = (0xE0, 0x2F, 0x2F)
        c = tuple(int(a[j] * (1 - r) + b[j] * r) for j in range(3))
        return "#%02X%02X%02X" % c


def add_label(fleet, i, size=1.1, dz=3.0, color="#FFFFFF", emit=1.0, rot=(90, 0, 0)):
    t = text("0", (0, 0, dz), size, color, emit, rot=rot)
    t.parent = fleet.cars[i]["root"]
    t.rotation_euler = tuple(math.radians(a) for a in rot)
    fleet.labels[i] = t
    return t


# ---------------------------------------------------------------- camera
def cam_track(keys, fstop=11.0, focus=30.0, dof=False):
    """keys: list of dict(f=frame, loc=(..), tgt=(..), lens=36, cut=False). cut=True: jump to this pose at frame f."""
    c, t = K.camera(keys[0]["loc"], keys[0]["tgt"], lens=keys[0].get("lens", 36))
    c.data.dof.use_dof = dof
    if dof:
        c.data.dof.focus_distance = focus; c.data.dof.aperture_fstop = fstop
    c.data.clip_start = 0.1; c.data.clip_end = 3000
    prev = None
    for k in keys:
        if k.get("cut") and prev is not None:
            K.key_loc(c, k["f"] - 1, prev["loc"], interp="LINEAR"); K.key_loc(t, k["f"] - 1, prev["tgt"], interp="LINEAR")
            c.data.lens = prev.get("lens", 36); c.data.keyframe_insert("lens", frame=k["f"] - 1)
        K.key_loc(c, k["f"], k["loc"]); K.key_loc(t, k["f"], k["tgt"])
        c.data.lens = k.get("lens", 36); c.data.keyframe_insert("lens", frame=k["f"])
        prev = k
    # hold previous pose across cuts: constant interpolation on the key before each cut
    for ob in (c, t):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in K.fcurves(ad.action):
                pts = fc.keyframe_points
                for j, kp in enumerate(pts):
                    kp.interpolation = "BEZIER"
                for k in keys:
                    if k.get("cut"):
                        for kp in pts:
                            if abs(kp.co[0] - (k["f"] - 1)) < 0.01:
                                kp.interpolation = "CONSTANT"
    if c.data.animation_data and c.data.animation_data.action:
        for fc in K.fcurves(c.data.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
            for k in keys:
                if k.get("cut"):
                    for kp in fc.keyframe_points:
                        if abs(kp.co[0] - (k["f"] - 1)) < 0.01:
                            kp.interpolation = "CONSTANT"
    return c, t


def tmap_from(points):
    """points: [(frame, sim_seconds), ...] piecewise-linear (clamped)."""
    fs = [p[0] for p in points]; ts = [p[1] for p in points]
    return lambda f: float(np.interp(f, fs, ts))


def follow(f0, f1, fn, step=6):
    """camera keys sampled every `step` frames from fn(f) -> (loc, tgt, lens): exact tracking of moving subjects."""
    ks = []
    f = f0
    while f < f1:
        loc, tgt, lens = fn(f); ks.append(dict(f=f, loc=loc, tgt=tgt, lens=lens)); f += step
    loc, tgt, lens = fn(f1); ks.append(dict(f=f1, loc=loc, tgt=tgt, lens=lens))
    return ks


def ring_track(R=36.6, width=9.0, grass="#8CCB7A"):
    """Annulus road (paper card) + centre island, flat on the ground."""
    box("RingGround", 0, 0, -0.5, 400, 400, 1.0, grass)
    n = 96
    def b(bm):
        vs_o, vs_i = [], []
        for k in range(n):
            a = 2 * math.pi * k / n
            vs_o.append(bm.verts.new(((R + width / 2) * math.cos(a), (R + width / 2) * math.sin(a), 0.09)))
            vs_i.append(bm.verts.new(((R - width / 2) * math.cos(a), (R - width / 2) * math.sin(a), 0.09)))
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((vs_o[k], vs_o[k2], vs_i[k2], vs_i[k]))
    me = mesh_from("ringroad", b)
    obj("RingRoad", me, "#6E7380")
    def b2(bm):
        for rr, z in ((R - width / 2 - 0.2, 0.1), (R + width / 2 + 0.2, 0.1)):
            vs_o = [bm.verts.new(((rr + 0.35) * math.cos(2 * math.pi * k / n), (rr + 0.35) * math.sin(2 * math.pi * k / n), z + 0.02)) for k in range(n)]
            vs_i = [bm.verts.new(((rr - 0.35) * math.cos(2 * math.pi * k / n), (rr - 0.35) * math.sin(2 * math.pi * k / n), z + 0.02)) for k in range(n)]
            for k in range(n):
                k2 = (k + 1) % n
                bm.faces.new((vs_o[k], vs_o[k2], vs_i[k2], vs_i[k]))
    obj("RingEdges", mesh_from("ringedges", b2), "#F3EEDF")
    cyl("Island", 0, 0, 0.05, R - width / 2 - 0.9, 0.12, "#A8DD94", axis="z", n=64)
