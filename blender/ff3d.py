"""Fermis Fault 3D kit for Blender 4.x (headless, Eevee).

Look: soft "designer toy" figures (vinyl/clay), warm practical lighting, shallow depth of field.
No realistic humans: characters are stylised toys built from rounded primitives.

Use from a scene script:
    import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import ff3d as K
    sc = K.setup(out, w, h, frames)
    mia = K.kid("Mia", shirt=K.YELLOW, skin=K.SKIN[0], hair=K.HAIR_DARK, style="bob", height=1.0)
"""
import bpy, math, sys, os
from mathutils import Vector, Euler

# ------------------------------------------------------------------ palette (linear-ish sRGB tuples)
def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)

YELLOW = hexc("#FFC233"); SKY = hexc("#4FB6F0"); RED = hexc("#F2545B"); GREEN = hexc("#5CC98A")
CREAM = hexc("#F6E7CF"); WOOD = hexc("#B9814F"); WOOD_DARK = hexc("#7A4E2D"); NAVY = hexc("#141B3A")
PAPER = hexc("#FBF8F1"); INK = hexc("#22252E")
SKIN = [hexc("#F6CFAE"), hexc("#D9A07A"), hexc("#A8714F"), hexc("#6E4630")]
HAIR_DARK = hexc("#2B1D17"); HAIR_BROWN = hexc("#5A3622"); HAIR_BLACK = hexc("#15141A")


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = a[0] if a else "/tmp/ff3d"
    w, h = (int(a[1]), int(a[2])) if len(a) > 2 else (720, 1280)
    fr = int(a[3]) if len(a) > 3 else 1
    extra = a[5:] if len(a) > 5 else []
    return out, w, h, fr, extra


# ------------------------------------------------------------------ scene
def setup(out, w, h, frames, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.frame_start, sc.frame_end = 1, max(1, frames)
    sc.render.fps = 30
    sc.render.engine = "BLENDER_EEVEE"
    e = sc.eevee
    e.taa_render_samples = samples
    e.use_gtao = True; e.gtao_distance = 0.6; e.gtao_factor = 1.2
    e.use_soft_shadows = True
    e.shadow_cube_size = "1024"; e.shadow_cascade_size = "2048"
    e.use_ssr = True; e.use_ssr_refraction = False
    e.use_bloom = True; e.bloom_intensity = 0.03; e.bloom_threshold = 1.2
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in
        sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.look = "AgX - Medium High Contrast" if sc.view_settings.view_transform == "AgX" else "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out + "/f_"
    world(sc, hexc("#2A2F45"), 0.35)
    return sc


def world(sc, color, strength):
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = color; bg.inputs["Strength"].default_value = strength


# ------------------------------------------------------------------ materials
_mats = {}

def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0, sss=0.0, alpha=1.0):
    key = (name, tuple(color), rough, metal, coat, emit, sss, alpha)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = color
        b.inputs["Emission Strength"].default_value = emit
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.15, 0.08)
        b.inputs["Subsurface Scale"].default_value = 0.05
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    _mats[key] = m
    return m


def wood_mat(name="Wood", base=WOOD, dark=WOOD_DARK, scale=6.0, rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 12, 1)
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = 6; wave.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = dark; ramp.color_ramp.elements[1].color = base
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def plank_mat():
    m = bpy.data.materials.new("Planks"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexc("#C8955F"); br.inputs["Color2"].default_value = hexc("#B98352")
    br.inputs["Mortar"].default_value = hexc("#7A4E2D"); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.004; br.inputs["Brick Width"].default_value = 1.6
    br.inputs["Row Height"].default_value = 0.18; br.offset = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    return m


def paper_mat():
    m = bpy.data.materials.new("Paper"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = PAPER; b.inputs["Roughness"].default_value = 0.8
    b.inputs["Subsurface Weight"].default_value = 0.15
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ primitives
def _finish(o, m=None, sub=0, smooth=True, name=None, parent=None):
    if name:
        o.name = name
    if m:
        o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True
    if sub:
        md = o.modifiers.new("sub", "SUBSURF"); md.levels = sub; md.render_levels = sub
    if parent:
        o.parent = parent
    return o


def sphere(loc, r, m=None, scale=(1, 1, 1), name=None, parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale
    return _finish(o, m, 0, True, name, parent)


def box(loc, size, m=None, bevel=0.02, name=None, parent=None, segs=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = segs; md.limit_method = "ANGLE"
    _finish(o, m, 0, True, name, parent)
    if bevel:
        o.data.use_auto_smooth = True if hasattr(o.data, "use_auto_smooth") else None
    return o


def cyl(loc, r, depth, m=None, name=None, parent=None, rot=(0, 0, 0), verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 4; md.limit_method = "ANGLE"
    return _finish(o, m, 0, True, name, parent)


def capsule(a, b, r, m=None, name=None, parent=None):
    """Rounded limb between points a and b."""
    a, b = Vector(a), Vector(b)
    d = b - a; L = d.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=L, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    _finish(o, m, 0, True, name, parent)
    sphere(a, r, m, parent=parent); sphere(b, r, m, parent=parent)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


# ------------------------------------------------------------------ character
class Kid:
    """Designer-toy kid: big head, glossy eyes, small body. Root empty at the feet.

    Parts you can animate: .root (move), .head (tilt/nod), .eyes (scale z to blink), .mouth (scale to open),
    .arm_l/.arm_r (pivot empties at shoulders), .body (squash)."""

    def __init__(self, name, shirt, skin, hair, style="bob", height=1.0, loc=(0, 0, 0), rot_z=0.0, pants=None):
        s = height
        self.root = empty(name, loc); self.root.rotation_euler = (0, 0, rot_z)
        skin_m = mat(name + "Skin", skin, rough=0.55, sss=0.3, coat=0.0)
        shirt_m = mat(name + "Shirt", shirt, rough=0.55)
        pants_m = mat(name + "Pants", pants or hexc("#33415C"), rough=0.6)
        hair_m = mat(name + "Hair", hair, rough=0.5, coat=0.1)
        eye_m = mat("EyeBlack", hexc("#0E0E12"), rough=0.08, coat=1.0)
        white_m = mat("EyeHi", (1, 1, 1, 1), rough=0.2, emit=2.0)
        cheek_m = mat(name + "Cheek", hexc("#FF8A80", 1), rough=0.6, alpha=0.55)
        mouth_m = mat("Mouth", hexc("#5A1E22"), rough=0.5)

        self.body = empty(name + "_body", (0, 0, 0), self.root)
        # legs + shoes
        for x in (-0.09, 0.09):
            capsule((x * s, 0, 0.08 * s), (x * s, 0, 0.30 * s), 0.065 * s, pants_m, parent=self.body)
            sphere((x * s, -0.03 * s, 0.05 * s), 0.08 * s, mat("Shoe", hexc("#F4F4F4"), 0.4), scale=(1, 1.35, 0.7),
                   parent=self.body)
        # torso (rounded)
        torso = sphere((0, 0, 0.47 * s), 0.21 * s, shirt_m, scale=(1.0, 0.82, 1.15), parent=self.body, name=name + "_torso")
        # arms on shoulder pivots
        self.arm_l = empty(name + "_armL", (-0.2 * s, 0, 0.6 * s), self.body)
        self.arm_r = empty(name + "_armR", (0.2 * s, 0, 0.6 * s), self.body)
        for piv, sx in ((self.arm_l, -1), (self.arm_r, 1)):
            capsule((0, 0, 0), (sx * 0.06 * s, 0, -0.26 * s), 0.055 * s, shirt_m, parent=piv)
            sphere((sx * 0.07 * s, 0, -0.33 * s), 0.062 * s, skin_m, parent=piv)
        # head on neck pivot
        self.head = empty(name + "_head", (0, 0, 0.72 * s), self.body)
        H = 0.30 * s
        sphere((0, 0, H), H, skin_m, scale=(1.0, 0.92, 0.95), parent=self.head, name=name + "_skull")
        for x in (-1, 1):
            sphere((x * H * 0.98, 0, H * 0.95), H * 0.18, skin_m, scale=(0.6, 1, 1), parent=self.head)  # ears
        # eyes (group so we can blink)
        self.eyes = empty(name + "_eyes", (0, -H * 0.86, H * 1.02), self.head)
        for x in (-0.36, 0.36):
            sphere((x * H, 0, 0), H * 0.17, eye_m, scale=(0.85, 0.5, 1.15), parent=self.eyes)
            sphere((x * H + H * 0.05, -H * 0.07, H * 0.07), H * 0.05, white_m, parent=self.eyes)
        for x in (-0.55, 0.55):
            sphere((x * H, -H * 0.8, H * 0.78), H * 0.13, cheek_m, scale=(1, 0.3, 0.7), parent=self.head)
        # mouth: small dark smile (squashed half torus)
        self.mouth = empty(name + "_mouth", (0, -H * 0.9, H * 0.66), self.head)
        sphere((0, 0, 0), H * 0.11, mouth_m, scale=(1.3, 0.35, 0.55), parent=self.mouth)
        sphere((0, -H * 0.02, -H * 0.025), H * 0.06, mat("Tongue", hexc("#E8707A"), 0.5), scale=(1.3, 0.35, 0.5),
               parent=self.mouth)
        # hair
        if style == "bob":
            sphere((0, H * 0.2, H * 1.3), H * 1.0, hair_m, scale=(1.1, 1.0, 0.88), parent=self.head)
            for x in (-1, 1):   # full bob sides down to the jaw
                sphere((x * H * 0.86, H * 0.08, H * 0.6), H * 0.42, hair_m, scale=(0.5, 1.0, 1.4), parent=self.head)
            sphere((0, -H * 0.55, H * 1.68), H * 0.55, hair_m, scale=(1.35, 0.5, 0.34), parent=self.head)  # fringe
            sphere((H * 0.6, -H * 0.72, H * 1.52), H * 0.11, mat("Clip", RED, 0.3, coat=0.6), scale=(1.6, 0.6, 0.8),
                   parent=self.head)  # hair clip
        else:  # short curly cap of bumps
            sphere((0, H * 0.25, H * 1.2), H * 0.97, hair_m, scale=(1.03, 1.0, 0.85), parent=self.head)
            import random
            rnd = random.Random(len(name))
            for i in range(30):
                th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(0.0, 1.05)
                p = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
                if p.y < -0.35:          # keep the forehead clear
                    continue
                sphere((p.x * H * 0.98, p.y * H * 0.98 + H * 0.2, p.z * H * 0.8 + H * 1.25), H * rnd.uniform(0.2, 0.28),
                       hair_m, parent=self.head, seg=24)
        self.H = H; self.s = s

    # ---- animation helpers (frame numbers) -------------------------------------------------------
    def key_blink(self, f):
        e = self.eyes
        for ff, z in ((f - 1, 1.0), (f + 1, 0.08), (f + 3, 1.0)):
            e.scale = (1, 1, z); e.keyframe_insert("scale", frame=ff)

    def key_bounce(self, f, h=0.08, dur=8):
        r = self.root; z0 = r.location.z
        for ff, z in ((f, z0), (f + dur // 2, z0 + h * self.s), (f + dur, z0)):
            r.location.z = z; r.keyframe_insert("location", index=2, frame=ff)
        b = self.body
        for ff, sz in ((f, 1.0), (f + 1, 0.92), (f + dur // 2, 1.05), (f + dur, 0.94), (f + dur + 3, 1.0)):
            b.scale = (1 / sz ** 0.5, 1 / sz ** 0.5, sz); b.keyframe_insert("scale", frame=ff)

    def key_arm(self, f, side, angle_deg, hold=None):
        a = self.arm_l if side == "l" else self.arm_r
        sgn = 1 if side == "l" else -1
        a.rotation_euler = (0, math.radians(sgn * angle_deg), 0); a.keyframe_insert("rotation_euler", frame=f)

    def key_head(self, f, tilt=0.0, nod=0.0, turn=0.0):
        self.head.rotation_euler = (math.radians(nod), math.radians(tilt), math.radians(turn))
        self.head.keyframe_insert("rotation_euler", frame=f)

    def key_mouth(self, f, open_=1.0):
        self.mouth.scale = (1.0 + 0.2 * (open_ - 1), 1, open_); self.mouth.keyframe_insert("scale", frame=f)

    def key_turn(self, f, rot_z_deg):
        self.root.rotation_euler = (0, 0, math.radians(rot_z_deg)); self.root.keyframe_insert("rotation_euler", frame=f)


def talk(kid, f0, f1, rate=5):
    """Mouth flaps between frames f0..f1."""
    f = f0; o = True
    while f < f1:
        kid.key_mouth(f, 2.2 if o else 1.0); o = not o; f += rate
    kid.key_mouth(f1, 1.0)


# ------------------------------------------------------------------ lights / camera
def area(name, loc, target, power, size, color=(1, 1, 1, 1), shape="DISK"):
    l = bpy.data.lights.new(name, "AREA"); l.energy = power; l.size = size; l.shape = shape
    l.color = color[:3]
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc
    look_at(o, target); return o


def point(name, loc, power, color=(1, 1, 1, 1), radius=0.1):
    l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = color[:3]; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc; return o


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")


def camera(loc, target, lens=50, dof_obj=None, fstop=2.8):
    c = bpy.data.cameras.new("Cam"); c.lens = lens; c.sensor_width = 36
    o = bpy.data.objects.new("Cam", c); bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    o.location = loc
    tgt = empty("CamTarget", target)
    tc = o.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    if dof_obj is not None:
        c.dof.use_dof = True; c.dof.focus_object = dof_obj; c.dof.aperture_fstop = fstop
    return o, tgt


def key_loc(o, f, loc, interp="BEZIER"):
    o.location = loc; o.keyframe_insert("location", frame=f)


def fcurves(a):
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    out = []
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for slot in a.slots:
                cb = strip.channelbag(slot)
                if cb:
                    out += list(cb.fcurves)
    return out


def ease_all(interp="BEZIER"):
    def curves(a):
        if hasattr(a, "fcurves"):                       # Blender < 4.4
            return list(a.fcurves)
        out = []                                         # Blender 4.4+ layered actions
        for layer in getattr(a, "layers", []):
            for strip in layer.strips:
                for slot in a.slots:
                    cb = strip.channelbag(slot)
                    if cb:
                        out += list(cb.fcurves)
        return out
    for a in bpy.data.actions:
        for fc in curves(a):
            for k in fc.keyframe_points:
                k.interpolation = interp
                k.easing = "AUTO"


# ------------------------------------------------------------------ sets
def kitchen(night=True):
    """Warm kitchen corner: floor, back wall with window (night + moon), table, pendant lamp, props."""
    wall_m = mat("Wall", hexc("#EED9BC"), rough=0.9)
    trim_m = mat("Trim", hexc("#FFF6E8"), rough=0.6)
    floor_m = plank_mat()
    box((0, 0, -0.05), (12, 10, 0.1), floor_m, bevel=0)
    box((0, 2.2, 2.5), (12, 0.2, 5.2), wall_m, bevel=0)
    box((0, 2.08, 0.08), (12, 0.06, 0.16), trim_m, bevel=0.01)
    # window: frame + night sky panel + moon
    win_x, win_z = 0.9, 2.35
    sky_m = mat("NightSky", hexc("#1C2752"), rough=1, emit=1.2)
    box((win_x, 2.12, win_z), (1.6, 0.05, 1.3), sky_m, bevel=0)
    for (x, z, sx, sz) in ((win_x, win_z + 0.68, 1.76, 0.08), (win_x, win_z - 0.68, 1.76, 0.08),
                           (win_x - 0.84, win_z, 0.08, 1.44), (win_x + 0.84, win_z, 0.08, 1.44), (win_x, win_z, 0.05, 1.3)):
        box((x, 2.06, z), (sx, 0.1, sz), trim_m, bevel=0.015)
    box((win_x, 1.98, win_z - 0.74), (1.9, 0.26, 0.06), trim_m, bevel=0.015)  # sill
    moon = sphere((win_x + 0.4, 2.09, win_z + 0.28), 0.16, mat("MoonEmit", hexc("#FFF3D6"), emit=6.0), scale=(1, 0.2, 1))
    for i, (x, z) in enumerate(((-0.4, 0.4), (-0.1, -0.2), (0.25, 0.45), (-0.55, -0.35), (0.55, -0.3))):
        sphere((win_x + x, 2.095, win_z + z), 0.012, mat("Star", (1, 1, 1, 1), emit=8.0), seg=8)
    # table
    top_m = mat("TableTop", hexc("#D9A46E"), rough=0.35, coat=0.3)
    leg_m = mat("Leg", hexc("#8A5A37"), 0.5)
    box((0, 0, 0.74), (2.2, 1.1, 0.06), top_m, bevel=0.025, name="TableTop")
    for x in (-1.0, 1.0):
        for y in (-0.45, 0.45):
            cyl((x, y, 0.37), 0.035, 0.72, leg_m)
    # pendant lamp
    shade_m = mat("Shade", hexc("#F0B23A"), rough=0.35, coat=0.4)
    cyl((0, 0, 2.6), 0.008, 1.0, mat("Cord", INK, 0.5))
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.34, radius2=0.08, depth=0.26, location=(0, 0, 2.05))
    sh = bpy.context.object; _finish(sh, shade_m)
    md = sh.modifiers.new("solid", "SOLIDIFY"); md.thickness = 0.01
    sphere((0, 0, 1.95), 0.07, mat("Bulb", hexc("#FFE6B0"), emit=12.0))
    # props on table
    cyl((-0.75, 0.25, 0.83), 0.06, 0.12, mat("Mug", RED, 0.3, coat=0.5), bevel=0.01)
    bowl_m = mat("Bowl", hexc("#E8EEF5"), 0.25, coat=0.6)
    sphere((0.75, 0.25, 0.80), 0.16, bowl_m, scale=(1, 1, 0.45))
    for i, (x, y, c) in enumerate(((0.7, 0.22, RED), (0.82, 0.3, GREEN), (0.76, 0.16, YELLOW))):
        sphere((x, y, 0.87), 0.055, mat(f"Fruit{i}", c, 0.35, coat=0.4))
    # potted plant
    cyl((-1.9, 1.7, 0.2), 0.18, 0.4, mat("Pot", hexc("#D96B4A"), 0.6), bevel=0.02)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        sphere((-1.9 + 0.12 * math.cos(a), 1.7 + 0.12 * math.sin(a), 0.55 + 0.1 * (i % 3)), 0.14,
               mat("Leaf", hexc("#3F9E5F"), 0.5), scale=(0.6, 0.6, 1.2), seg=24)
    # lights: warm lamp + cool window + soft fill
    point("LampLight", (0, 0, 1.9), 160, hexc("#FFD9A0"), 0.12)
    area("WindowLight", (win_x, 1.9, win_z), (0, -1, 0.8), 60, 1.4, hexc("#8FA8FF"), "RECTANGLE")
    area("Key", (-2.5, -3.0, 3.0), (0, 0, 0.9), 220, 3.0, hexc("#FFE9D0"))
    area("Rim", (2.5, 1.5, 2.6), (0, 0, 1.0), 120, 1.5, hexc("#FFD6B0"))
    return {"table_z": 0.77, "window": (win_x, 2.1, win_z), "moon": moon}


def sheet(loc, size=(0.30, 0.21), thick=0.002, name="Sheet"):
    o = box((loc[0], loc[1], loc[2] + thick / 2), (size[0], size[1], thick), paper_mat(), bevel=0, name=name)
    return o


# ================================================================== style kit (2026-12-07 style tests)
def meta_kid(name, shirt, skin, hair, style="bob", height=1.0, loc=(0, 0, 0), rot_z=0.0, arm_up=0.0):
    """Organic clay-like kid from metaballs (parts melt together instead of intersecting spheres)."""
    s = height
    root = empty(name, loc); root.rotation_euler = (0, 0, rot_z)

    def mb(fam, m):
        d = bpy.data.metaballs.new(fam); d.resolution = 0.03; d.render_resolution = 0.012; d.threshold = 0.6
        o = bpy.data.objects.new(fam, d); bpy.context.collection.objects.link(o); o.parent = root
        d.materials.append(m); return d

    skin_m = mat(name + "Skin", skin, rough=0.6, sss=0.3)
    shirt_m = mat(name + "Shirt", shirt, rough=0.7)
    hair_m = mat(name + "Hair", hair, rough=0.55)
    pants_m = mat(name + "Pants", hexc("#2F3B57"), rough=0.7)
    shoe_m = mat(name + "Shoe", hexc("#F3F1EC"), rough=0.5)

    def ball(d, co, r, kind="BALL", size=None, rot=None, stiff=2.0):
        e = d.elements.new(); e.type = kind; e.co = Vector(co) * 1.0; e.radius = r; e.stiffness = stiff
        if size:
            e.size_x, e.size_y, e.size_z = size
        if rot:
            e.rotation = Euler(rot).to_quaternion()
        return e

    H = 0.3 * s
    hz = 0.72 * s + H                      # head centre height
    sk = mb(name + "SkinMB", skin_m)
    ball(sk, (0, 0, hz), H * 1.05)
    ball(sk, (0, 0, hz - H * 0.15), H * 0.95)                    # jaw/cheeks fuller
    for x in (-1, 1):
        ball(sk, (x * H * 0.95, 0.02, hz), H * 0.22, stiff=1.5)  # ears
    sh = mb(name + "ShirtMB", shirt_m)
    ball(sh, (0, 0, 0.47 * s), 0.17 * s, "ELLIPSOID", (1.25, 0.95, 1.45))
    ball(sh, (0, 0, 0.62 * s), 0.12 * s)
    # arms: down by default, arm_up degrees raises the right arm
    for side in (-1, 1):
        ang = math.radians(arm_up if side == 1 else 12)
        sx, sz = 0.2 * s * side, 0.62 * s
        for i in range(1, 6):
            t = i / 5 * 0.3 * s
            ball(sh, (sx + side * math.sin(ang) * t, 0, sz - math.cos(ang) * t), 0.055 * s, stiff=1.2)
        hx, hz2 = sx + side * math.sin(ang) * 0.34 * s, sz - math.cos(ang) * 0.34 * s
        ball(sk, (hx, 0, hz2), 0.06 * s)
    pa = mb(name + "PantsMB", pants_m)
    for x in (-0.085, 0.085):
        for z in (0.12, 0.2, 0.28):
            ball(pa, (x * s, 0, z * s), 0.065 * s, stiff=1.4)
    so = mb(name + "ShoeMB", shoe_m)
    for x in (-0.09, 0.09):
        ball(so, (x * s, -0.03 * s, 0.05 * s), 0.07 * s, "ELLIPSOID", (1.0, 1.5, 0.75))
    hr = mb(name + "HairMB", hair_m)
    if style == "bob":
        ball(hr, (0, H * 0.18, hz + H * 0.22), H * 1.02, "ELLIPSOID", (1.12, 1.05, 0.95))
        for x in (-1, 1):
            ball(hr, (x * H * 0.88, H * 0.12, hz - H * 0.35), H * 0.42, "ELLIPSOID", (0.6, 1.0, 1.3))
        ball(hr, (0, -H * 0.62, hz + H * 0.62), H * 0.5, "ELLIPSOID", (1.5, 0.55, 0.5))
    else:
        import random
        rnd = random.Random(7)
        ball(hr, (0, H * 0.2, hz + H * 0.28), H * 0.98, "ELLIPSOID", (1.06, 1.0, 0.88))
        for i in range(22):
            th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(0, 1.05)
            p = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
            if p.y < -0.3:
                continue
            ball(hr, (p.x * H, p.y * H + H * 0.15, hz + p.z * H * 0.9 + H * 0.12), H * 0.3, stiff=1.6)
    # face details (real meshes so they stay crisp)
    eye_m = mat("EyeBlack", hexc("#0E0E12"), rough=0.08, coat=1.0)
    hi_m = mat("EyeHi", (1, 1, 1, 1), rough=0.2, emit=2.0)
    fy = -H * 1.0
    for x in (-0.36, 0.36):
        sphere((x * H, fy, hz + H * 0.02), H * 0.16, eye_m, scale=(0.85, 0.45, 1.15), parent=root)
        sphere((x * H + H * 0.05, fy - H * 0.06, hz + H * 0.09), H * 0.045, hi_m, parent=root, seg=16)
    for x in (-0.6, 0.6):
        sphere((x * H, fy + H * 0.12, hz - H * 0.28), H * 0.13, mat(name + "Cheek", hexc("#FF8A80"), 0.7, alpha=0.6),
               scale=(1, 0.3, 0.7), parent=root)
    sphere((0, fy + H * 0.03, hz - H * 0.36), H * 0.1, mat("Mouth", hexc("#5A1E22"), 0.5), scale=(1.4, 0.35, 0.6),
           parent=root)
    return root


def to_clay():
    """Matte plasticine: rough, fingerprint-ish bump on every surface."""
    for m in list(bpy.data.materials):
        if not m.use_nodes or "Principled BSDF" not in m.node_tree.nodes:
            continue
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        if b.inputs["Emission Strength"].default_value > 0 or m.name.startswith(("Eye", "Mouth")):
            continue
        b.inputs["Roughness"].default_value = 0.72
        if "Coat Weight" in b.inputs:
            b.inputs["Coat Weight"].default_value = 0.0
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 18; n1.inputs["Detail"].default_value = 6
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 40
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        nt.links.new(n1.outputs["Fac"], add.inputs[0]); nt.links.new(vo.outputs["Distance"], add.inputs[1])
        nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])


def to_toon(outline=0.012, bands=(0.0, 0.42, 0.75)):
    """Cel shading (Shader to RGB + constant ramp) + inverted-hull outlines."""
    line = bpy.data.materials.new("Outline"); line.use_nodes = True; line.use_backface_culling = True
    lb = line.node_tree.nodes["Principled BSDF"]; lb.inputs["Base Color"].default_value = hexc("#1A1420")
    lb.inputs["Roughness"].default_value = 1; lb.inputs["Emission Color"].default_value = hexc("#1A1420")
    lb.inputs["Emission Strength"].default_value = 1.0
    for m in list(bpy.data.materials):
        if m is line or not m.use_nodes or "Principled BSDF" not in m.node_tree.nodes:
            continue
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        if b.inputs["Emission Strength"].default_value > 0:
            continue
        col = b.inputs["Base Color"].default_value[:]
        if b.inputs["Base Color"].is_linked:
            col = (0.45, 0.28, 0.16, 1)
        outn = nt.nodes["Material Output"]
        dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2r = nt.nodes.new("ShaderNodeShaderToRGB")
        ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
        e = ramp.color_ramp.elements
        e[0].position = bands[0]; e[0].color = tuple(c * 0.35 for c in col[:3]) + (1,)
        e[1].position = bands[1]; e[1].color = tuple(c * 0.7 for c in col[:3]) + (1,)
        e3 = e.new(bands[2]); e3.color = tuple(min(1, c * 1.15) for c in col[:3]) + (1,)
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(dif.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], outn.inputs["Surface"])
        if m.name.startswith("EyeBlack"):
            em.inputs["Color"].default_value = (0.01, 0.01, 0.012, 1)
            for l in list(nt.links):
                if l.to_socket == em.inputs["Color"]:
                    nt.links.remove(l)
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH", "META") or o.name.startswith(("Star", "Bulb", "MoonEmit", "NightSky")):
            continue
        if o.type == "META":
            continue   # handled after conversion
        o.data.materials.append(line)
        md = o.modifiers.new("outline", "SOLIDIFY"); md.thickness = -outline; md.use_flip_normals = True
        md.material_offset = len(o.data.materials) - 1; md.use_rim = False
    return line


def meta_to_mesh():
    """Convert metaball families to meshes (needed for outlines)."""
    bpy.ops.object.select_all(action="DESELECT")
    metas = [o for o in bpy.context.scene.objects if o.type == "META"]
    for o in metas:
        o.data.resolution = o.data.render_resolution
    for o in metas:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        par = o.parent
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.select_all(action="DESELECT")
