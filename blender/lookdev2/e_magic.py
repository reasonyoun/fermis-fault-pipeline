"""Look E: photoreal tabletop + magic-style VFX layer (rune rings, light pillar, swirl ribbons, glowing node paths)
(technique study after a user reference; own scene, own characters).
Based on look D: photoreal tabletop macro (Cycles) - the experiment shot like a real product/food film.

Real-scale ceramic mug of cocoa with marshmallows on an oak table, wispy volumetric steam lit from behind by a
window, spoon, cookies, fairy-light bokeh, f/1.6 macro depth of field, slow push-in with a focus pull.

Run: blender -b -P blender/lookdev2/d_macro.py -- OUT W H FRAMES CYCLES [first last]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import ff3d as K

out, W, H, N, extra = K.args()
F0, F1 = (int(extra[0]), int(extra[1])) if len(extra) > 1 else (1, N)
sc = K.setup(out, W, H, N, samples=64)
sc.render.fps = 24; sc.frame_start, sc.frame_end = F0, F1
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("FF_SAMPLES", 64))
sc.cycles.use_denoising = os.environ.get("FF_DENOISE", "1") == "1"
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 2.0
sc.view_settings.look = "AgX - Medium High Contrast" if sc.view_settings.view_transform == "AgX" else "None"
hx = K.hexc
U = 0.01   # 1 cm


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def principled(name, color, rough=0.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hx(color); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m, b


# ---------------------------------------------------------------- world: dim warm room
K.world(sc, hx("#2A2220"), 0.25)

# ---------------------------------------------------------------- oak table with procedural grain + varnish
oak, ob = principled("Oak", "#A9733F", 0.32, **{"Coat Weight": 0.6, "Coat Roughness": 0.08})
nt = oak.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1.0, 14.0, 1.0)
wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "RINGS"; wave.inputs["Scale"].default_value = 3.0
wave.inputs["Distortion"].default_value = 9.0; wave.inputs["Detail"].default_value = 6
rmp = nt.nodes.new("ShaderNodeValToRGB")
rmp.color_ramp.elements[0].color = hx("#7A4A24"); rmp.color_ramp.elements[1].color = hx("#C08A52")
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
nt.links.new(wave.outputs["Fac"], rmp.inputs["Fac"]); nt.links.new(rmp.outputs["Color"], ob.inputs["Base Color"])
bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.08
nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], ob.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tbl = bpy.context.active_object
tbl.scale = (3, 3, 1); tbl.data.materials.append(oak)

# ---------------------------------------------------------------- ceramic mug (lathe profile via Screw)
cer, cb = principled("Ceramic", "#E8505E", 0.18, **{"Coat Weight": 1.0, "Coat Roughness": 0.03})
prof = [(0.0, 0.0), (4.0, 0.0), (4.3, 0.3), (4.4, 1.0), (4.5, 9.2), (4.35, 9.6), (4.0, 9.5), (3.95, 1.2), (0.0, 1.0)]
me = bpy.data.meshes.new("mugp"); verts = [(x * U, 0, z * U) for x, z in prof]; edges = [(i, i + 1) for i in range(len(prof) - 1)]
me.from_pydata(verts, edges, []); mug = bpy.data.objects.new("Mug", me); bpy.context.collection.objects.link(mug)
scr = mug.modifiers.new("lathe", "SCREW"); scr.steps = 96; scr.render_steps = 96; scr.axis = "Z"
sub = mug.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
mug.data.materials.append(cer); smooth(mug)
bpy.ops.mesh.primitive_torus_add(major_radius=2.6 * U, minor_radius=0.55 * U, location=(5.6 * U, 0, 5.0 * U), rotation=(math.pi / 2, 0, 0))
hdl = bpy.context.active_object; hdl.scale = (0.75, 1, 1.15); hdl.data.materials.append(cer); smooth(hdl)
# cocoa surface + foam ring + marshmallows
coc, cc = principled("Cocoa", "#3E1C0E", 0.12, **{"Coat Weight": 0.5})
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.98 * U, depth=0.2 * U, location=(0, 0, 8.6 * U)); s_ = bpy.context.active_object
s_.data.materials.append(coc)
mar, _ = principled("Marsh", "#FFF7EE", 0.55, **{"Subsurface Weight": 0.5, "Subsurface Radius": (0.004, 0.004, 0.004)})
rnd = random.Random(2)
MARSH = []
for i in range(6):
    a = i / 6 * 6.28 + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.8, 2.6) * U
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.9 * U, depth=1.1 * U, location=(r * math.cos(a), r * math.sin(a), 9.05 * U),
                                        rotation=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))
    m = bpy.context.active_object; bv = m.modifiers.new("b", "BEVEL"); bv.width = 0.35 * U; bv.segments = 4
    m.data.materials.append(mar); smooth(m); MARSH.append(m)
# spoon
steel, _ = principled("Steel", "#D8D8DC", 0.12, **{"Metallic": 1.0})
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.6 * U, location=(8.5 * U, -7.5 * U, 0.35 * U))
sp = bpy.context.active_object; sp.scale = (1.0, 1.5, 0.22); sp.data.materials.append(steel); smooth(sp)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.35 * U, depth=11 * U, location=(10.5 * U, -14.0 * U, 0.35 * U), rotation=(math.pi / 2, 0, 0.3))
st_ = bpy.context.active_object; st_.scale = (1.6, 1, 0.4); st_.data.materials.append(steel); smooth(st_)
# plate + cookies
plate, _ = principled("Plate", "#F4F4F0", 0.2, **{"Coat Weight": 1.0})
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=9 * U, depth=0.8 * U, location=(-13 * U, 6 * U, 0.4 * U)); pl = bpy.context.active_object
bv = pl.modifiers.new("b", "BEVEL"); bv.width = 0.35 * U; bv.segments = 3; pl.data.materials.append(plate); smooth(pl)
cook, ck = principled("Cookie", "#C98A4A", 0.75)
ntc = cook.node_tree; nz = ntc.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; nz.inputs["Detail"].default_value = 8
bm2 = ntc.nodes.new("ShaderNodeBump"); bm2.inputs["Strength"].default_value = 0.6
ntc.links.new(nz.outputs["Fac"], bm2.inputs["Height"]); ntc.links.new(bm2.outputs["Normal"], ck.inputs["Normal"])
choc, _ = principled("Choc", "#3A1C10", 0.3)
for (x, y, z, rz) in ((-14, 4, 1.4, 0.0), (-10, 8, 1.4, 0.2), (-12.5, 6, 2.6, 0.1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=3.6 * U, depth=0.9 * U, location=(x * U, y * U, z * U), rotation=(0.05, 0.08, rz))
    c = bpy.context.active_object; bv = c.modifiers.new("b", "BEVEL"); bv.width = 0.4 * U; bv.segments = 3
    c.data.materials.append(cook); smooth(c)
    for k in range(6):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.5, 2.8) * U
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.45 * U, location=(x * U + r * math.cos(a), y * U + r * math.sin(a), (z + 0.45) * U))
        bpy.context.active_object.data.materials.append(choc)

# ---------------------------------------------------------------- steam: animated wispy volume
stm = bpy.data.materials.new("Steam"); stm.use_nodes = True
sn = stm.node_tree; sn.nodes.remove(sn.nodes["Principled BSDF"])
pv = sn.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = hx("#FFFFFF")
tco = sn.nodes.new("ShaderNodeTexCoord"); mapn = sn.nodes.new("ShaderNodeMapping")
n1 = sn.nodes.new("ShaderNodeTexNoise"); n1.noise_dimensions = "4D"; n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 6
n1.inputs["Distortion"].default_value = 1.4
ramp = sn.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[1].position = 0.75
grad = sn.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
mul = sn.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
dens = sn.nodes.new("ShaderNodeMath"); dens.operation = "MULTIPLY"; dens.inputs[1].default_value = 18.0
sn.links.new(tco.outputs["Object"], mapn.inputs["Vector"]); sn.links.new(mapn.outputs["Vector"], n1.inputs["Vector"])
sn.links.new(n1.outputs["Fac"], ramp.inputs["Fac"]); sn.links.new(tco.outputs["Object"], grad.inputs["Vector"])
sn.links.new(ramp.outputs["Color"], mul.inputs[0]); sn.links.new(grad.outputs["Fac"], mul.inputs[1])
sn.links.new(mul.outputs[0], dens.inputs[0]); sn.links.new(dens.outputs[0], pv.inputs["Density"])
sn.links.new(pv.outputs[0], sn.nodes["Material Output"].inputs["Volume"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(0, 0, 17 * U))
steam = bpy.context.active_object; steam.scale = (4.5 * U, 4.5 * U, 9 * U); steam.data.materials.append(stm)
T = max(N, 2)
n1.inputs["W"].default_value = 0.0; n1.inputs["W"].keyframe_insert("default_value", frame=1)
n1.inputs["W"].default_value = 1.2; n1.inputs["W"].keyframe_insert("default_value", frame=T)
mapn.inputs["Location"].default_value = (0, 0, 0); mapn.inputs["Location"].keyframe_insert("default_value", frame=1)
mapn.inputs["Location"].default_value = (0, 0, -0.9); mapn.inputs["Location"].keyframe_insert("default_value", frame=T)

# ---------------------------------------------------------------- bokeh fairy lights far behind
bulb, _ = principled("Bulb", "#FFC27A", 0.5, **{"Emission Color": hx("#FFB766"), "Emission Strength": 40.0})
for i in range(22):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.6 * U, location=(rnd.uniform(-70, 70) * U, rnd.uniform(90, 140) * U, rnd.uniform(15, 75) * U))
    bpy.context.active_object.data.materials.append(bulb)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 160 * U, 50 * U), rotation=(math.pi / 2, 0, 0)); wall = bpy.context.active_object
wall.scale = (4, 2, 1); wall.data.materials.append(principled("Wall", "#5A4034", 0.9)[0])

# ---------------------------------------------------------------- light: window backlight (rims the steam) + soft key
K.area("Window", (-25 * U, 60 * U, 40 * U), (0, 0, 12 * U), 90, 0.35, hx("#DCE8FF"))
K.area("Key", (-35 * U, -30 * U, 35 * U), (0, 0, 6 * U), 22, 0.4, hx("#FFE2C2"))
K.area("Fill", (40 * U, -30 * U, 15 * U), (0, 0, 6 * U), 6, 0.6, hx("#FFD7B0"))

# ---------------------------------------------------------------- camera: low macro push-in, focus pulls from mug rim to steam
cam, tgt = K.camera((16 * U, -46 * U, 14 * U), (0, 0, 10 * U), lens=70)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.6
foc = K.empty("Focus", (0, -3 * U, 9 * U)); cam.data.dof.focus_object = foc
K.key_loc(cam, 1, (22 * U, -62 * U, 17 * U)); K.key_loc(cam, T, (14 * U, -50 * U, 18 * U))
K.key_loc(tgt, 1, (-2 * U, 0, 7 * U)); K.key_loc(tgt, T, (-2 * U, 0, 10 * U))
K.key_loc(foc, 1, (0, -3 * U, 9 * U)); K.key_loc(foc, T, (0, 0, 14 * U))
K.ease_all()


# ================================================================ daylight: turn the dim room into a sunny kitchen
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("Bulb"):
        bpy.data.objects.remove(o)
    elif o.type == "LIGHT":
        bpy.data.objects.remove(o)
wall.data.materials[0] = principled("WallDay", "#F3DDBE", 0.9)[0]
K.world(sc, hx("#CFE6FF"), 0.9)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 1))
sun = bpy.context.active_object; sun.data.energy = 4.2; sun.data.color = hx("#FFE4BF")[:3]; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
K.area("Sky", (30 * U, -40 * U, 60 * U), (0, 0, 8 * U), 25, 1.2, hx("#CFE2FF"))
# back window glow so the wall isn't flat
bpy.ops.mesh.primitive_plane_add(size=1, location=(-30 * U, 158 * U, 60 * U), rotation=(math.pi / 2, 0, 0))
win = bpy.context.active_object; win.scale = (0.9, 0.7, 1)
win.data.materials.append(principled("Win", "#FFFFFF", 0.5, **{"Emission Color": hx("#FFF3DA"), "Emission Strength": 1.3})[0])


# ================================================================ VFX layer
def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree; n.nodes.remove(n.nodes["Principled BSDF"])
    em = n.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hx(color); em.inputs["Strength"].default_value = strength
    n.links.new(em.outputs[0], n.nodes["Material Output"].inputs["Surface"])
    return m, em


def soft_emit(name, color, strength, power=3.0):
    """Additive glow: emission scaled by facing^power, fully see-through (a soft light beam)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.blend_method = "BLEND"
    n = m.node_tree; n.nodes.remove(n.nodes["Principled BSDF"])
    em = n.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hx(color)
    tr = n.nodes.new("ShaderNodeBsdfTransparent"); lw = n.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = n.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = n.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    mul = n.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    add = n.nodes.new("ShaderNodeAddShader")
    n.links.new(lw.outputs["Fresnel"], inv.inputs[1]); n.links.new(inv.outputs[0], pw.inputs[0])
    n.links.new(pw.outputs[0], mul.inputs[0]); n.links.new(mul.outputs[0], em.inputs["Strength"])
    n.links.new(tr.outputs[0], add.inputs[0]); n.links.new(em.outputs[0], add.inputs[1])
    n.links.new(add.outputs[0], n.nodes["Material Output"].inputs["Surface"])
    return m, mul


def keyv(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)


T = max(N, 2)
CYAN, GOLD = "#3FF5D8", "#FFD27A"
cyan_m, cyan_e = emit_mat("Cyan", CYAN, 4.0)
gold_m, gold_e = soft_emit("Gold", GOLD, 3.0, 4.0)
core_m, _ = soft_emit("Core", "#FFF1C9", 9.0, 2.0)
rg = random.Random(9)

# 1) science "glyph ring": two rings + thermometer-style ticks and tiny molecule dots, spinning, popping in
ring = bpy.data.objects.new("GlyphRing", None); bpy.context.collection.objects.link(ring)
ring.location = (0, 0, 5 * U); ring.rotation_euler = (math.radians(10), 0, 0)
for rr in (8.4, 10.6):
    bpy.ops.mesh.primitive_torus_add(major_radius=rr * U, minor_radius=0.07 * U, major_segments=128, minor_segments=8)
    t = bpy.context.active_object; t.data.materials.append(cyan_m); t.parent = ring
NG = 72
for i in range(NG):
    a = i / NG * 2 * math.pi
    if i % 6 == 0:   # molecule: 3 dots
        for dx in (-0.35, 0, 0.35):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.18 * U,
                location=((9.5 * math.cos(a) + dx * math.sin(a)) * U, (9.5 * math.sin(a) - dx * math.cos(a)) * U, (0.25 if dx == 0 else 0) * U))
            bpy.context.active_object.data.materials.append(cyan_m); bpy.context.active_object.parent = ring
    else:            # tick mark, long every 3rd
        bpy.ops.mesh.primitive_cube_add(size=1)
        g = bpy.context.active_object; ln = 1.3 if i % 3 == 0 else 0.6
        g.scale = (ln * U, 0.09 * U, 0.09 * U)
        g.location = ((9.5 + (0.0 if ln > 1 else 0.35)) * U * math.cos(a), (9.5 + (0.0 if ln > 1 else 0.35)) * U * math.sin(a), 0)
        g.rotation_euler = (0, 0, a); g.data.materials.append(cyan_m); g.parent = ring
S0 = Vector((0.01, 0.01, 0.01))
keyv(ring, "scale", 1, S0); keyv(ring, "scale", 8, S0)
keyv(ring, "scale", 20, Vector((1.06,) * 3)); keyv(ring, "scale", 26, Vector((1,) * 3))
ring.keyframe_insert("rotation_euler", frame=1)
ring.rotation_euler.z = math.radians(60); ring.keyframe_insert("rotation_euler", frame=T)

# 2) golden heat column rising from the cocoa
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2 * U, depth=1.0)
pil = bpy.context.active_object; pil.data.materials.append(gold_m)
for p in pil.data.polygons:
    p.use_smooth = True
pil.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5)))
pil.location = (0, 0, 9 * U)
keyv(pil, "scale", 1, Vector((1, 1, 0.001))); keyv(pil, "scale", 14, Vector((1, 1, 0.001)))
keyv(pil, "scale", 34, Vector((0.8, 0.8, 0.9))); keyv(pil, "scale", T, Vector((1, 1, 1.0)))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.7 * U, depth=1.0)
core = bpy.context.active_object; core.data.materials.append(core_m)
core.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5))); core.location = (0, 0, 9 * U)
keyv(core, "scale", 1, Vector((1, 1, 0.001))); keyv(core, "scale", 16, Vector((1, 1, 0.001))); keyv(core, "scale", 36, Vector((1, 1, 1.0)))

# 3) cyan swirl ribbons spiralling up around the column
for k in range(2):
    cu = bpy.data.curves.new(f"sw{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.09 * U; cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS"); n = 48; sp.points.add(n - 1)
    for j in range(n):
        t_ = j / (n - 1); a = t_ * 5.0 * math.pi + k * math.pi; r = (4.0 + 1.8 * math.sin(t_ * 3.1)) * U
        sp.points[j].co = (r * math.cos(a), r * math.sin(a), (10 + 45 * t_) * U, 1)
    sp.use_endpoint_u = True; sp.order_u = 4
    ob = bpy.data.objects.new(f"sw{k}", cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(cyan_m)
    for f in range(1, T + 1, 2):
        u = max(0.0, (f - 16 - 6 * k) / 45.0)
        cu.bevel_factor_start = max(0.0, min(1.0, u - 0.4)); cu.bevel_factor_end = max(0.001, min(1.0, u))
        cu.keyframe_insert("bevel_factor_start", frame=f); cu.keyframe_insert("bevel_factor_end", frame=f)

# 4) glowing node paths across the table: heat flowing from the cup out to spoon / cookies / hands
for k, (sx, sy) in enumerate(((-30, -10), (28, -14), (-24, 20), (24, 18))):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.2 * U, minor_radius=0.08 * U, location=(sx * U, sy * U, 0.12 * U))
    node = bpy.context.active_object; node.data.materials.append(cyan_m)
    keyv(node, "scale", 1, S0); keyv(node, "scale", 6 + k * 3 + 18, S0); keyv(node, "scale", 6 + k * 3 + 24, Vector((1,) * 3))
    nd = 14
    for j in range(nd):
        t_ = (j + 1) / (nd + 1)
        x = (11 * math.copysign(1, sx) * (1 - t_) + sx * t_) * U; y = (sy * t_) * U
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.16 * U, location=(x, y, 0.15 * U))
        dot = bpy.context.active_object; dot.data.materials.append(cyan_m)
        f_on = 4 + k * 3 + j * 1.3
        keyv(dot, "scale", 1, S0); keyv(dot, "scale", int(f_on), S0)
        keyv(dot, "scale", int(f_on) + 3, Vector((1.5,) * 3)); keyv(dot, "scale", int(f_on) + 6, Vector((1,) * 3))

# 5) a few sparkles drifting up + ripple on the cocoa
for i in range(18):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rg.uniform(0.06, 0.12) * U,
                                          location=(rg.uniform(-5, 5) * U, rg.uniform(-5, 5) * U, rg.uniform(12, 22) * U))
    s = bpy.context.active_object; s.data.materials.append(cyan_m)
    x0, y0, z0 = s.location
    keyv(s, "location", 1, Vector((x0, y0, z0))); keyv(s, "location", T, Vector((x0 * 1.6, y0 * 1.6, z0 + rg.uniform(10, 25) * U)))
bpy.ops.mesh.primitive_torus_add(major_radius=1.0 * U, minor_radius=0.05 * U, location=(0, 0, 8.75 * U))
rip = bpy.context.active_object; rip.data.materials.append(cyan_m)
keyv(rip, "scale", 1, Vector((0.3, 0.3, 1))); keyv(rip, "scale", 30, Vector((3.8, 3.8, 1)))
steam.hide_render = True

# soft bloom only
sc.use_nodes = True
ntc = sc.node_tree
rl = ntc.nodes.get("Render Layers"); comp = ntc.nodes.get("Composite")
for nd_ in list(ntc.nodes):
    if nd_ not in (rl, comp):
        ntc.nodes.remove(nd_)
gl = ntc.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.threshold = 1.5; gl.size = 7; gl.mix = -0.55
ntc.links.new(rl.outputs["Image"], gl.inputs["Image"]); ntc.links.new(gl.outputs[0], comp.inputs["Image"])

# Mia and Leo (2D ink drawing, same rig every cut) standing on the table, tiny next to the giant mug
KIDS = os.environ.get("FF_KIDS", "2d")
if KIDS == "2d":
    import paper3d as P, anime_kid as AK, kids2d as G
    P.cut = G.gp_cut
    for who, x, y, s, mood, arms in (("mia", -9, -13, 0.11, "o", (20, 150)), ("leo", 9, -12, 0.12, "grin", (140, 25))):
        G.TARGET["cur"] = gp = G.gp_object(who, ink="#2A1A22", width_scale=0.45)
        AK.build(who, 0, y=0, s=s, mood=mood, arm_l=arms[0], arm_r=arms[1])
        gp["obj"].location = (x * U, y * U, 0)

# ================================================================ three cuts, same set + light (consistency test)
CUT = os.environ.get("FF_CUT", "1")
cam.animation_data_clear(); tgt.animation_data_clear(); foc.animation_data_clear()
if CUT == "1":     # close on the mug, ring appears
    cam.data.lens = 42; cam.data.dof.aperture_fstop = 2.8
    K.key_loc(cam, 1, (4 * U, -34 * U, 27 * U)); K.key_loc(cam, T, (1 * U, -29 * U, 25 * U))
    K.key_loc(tgt, 1, (0, 0, 9 * U)); K.key_loc(tgt, T, (0, 0, 13 * U))
    K.key_loc(foc, 1, (0, -6 * U, 7 * U)); K.key_loc(foc, T, (0, -6 * U, 9 * U))
elif CUT == "2":   # low angle behind the kids, looking up at the column
    cam.data.lens = 28; cam.data.dof.aperture_fstop = 4.0
    K.key_loc(cam, 1, (2 * U, -52 * U, 3 * U)); K.key_loc(cam, T, (-1 * U, -46 * U, 3 * U))
    K.key_loc(tgt, 1, (0, 0, 16 * U)); K.key_loc(tgt, T, (0, 0, 26 * U))
    K.key_loc(foc, 1, (0, -12 * U, 5 * U)); K.key_loc(foc, T, (0, -12 * U, 5 * U))
else:              # high wide crane: paths across the table
    cam.data.lens = 28; cam.data.dof.aperture_fstop = 5.6
    K.key_loc(cam, 1, (6 * U, -42 * U, 50 * U)); K.key_loc(cam, T, (12 * U, -52 * U, 62 * U))
    K.key_loc(tgt, 1, (0, 0, 2 * U)); K.key_loc(tgt, T, (0, 2 * U, 6 * U))
    K.key_loc(foc, 1, (0, 0, 2 * U)); K.key_loc(foc, T, (0, 0, 2 * U))
K.ease_all()

name = f"film{CUT}"
sc.render.filepath = f"{out}/{name}_"
st = os.environ.get("FF_STILLS")
if st:
    for f in [int(x) for x in st.split(",")]:
        sc.frame_set(f); sc.render.filepath = f"{out}/{name}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
