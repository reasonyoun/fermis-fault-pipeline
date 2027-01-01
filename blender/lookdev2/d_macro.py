"""Look D: photoreal tabletop macro (Cycles) - the experiment shot like a real product/food film.

Real-scale ceramic mug of cocoa with marshmallows on an oak table, wispy volumetric steam lit from behind by a
window, spoon, cookies, fairy-light bokeh, f/1.6 macro depth of field, slow push-in with a focus pull.

Run: blender -b -P blender/lookdev2/d_macro.py -- OUT W H FRAMES CYCLES [first last]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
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

sc.render.filepath = f"{out}/macro_"
st = os.environ.get("FF_STILLS")
if st:
    for f in [int(x) for x in st.split(",")]:
        sc.frame_set(f); sc.render.filepath = f"{out}/macro_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
