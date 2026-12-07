"""Hero shot: a paper stack grows from Earth to the Moon while the camera pulls back.
Run: blender -b -P blender/earth_moon_tower.py -- OUT_DIR W H FRAMES ENGINE
Procedural only (no downloaded textures) so it runs anywhere."""
import bpy, sys, math, os
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ff3d as K
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/hero"
W, H = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1080, 1920)
FR = int(argv[3]) if len(argv) > 3 else 180
ENGINE = argv[4] if len(argv) > 4 else "CYCLES"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.frame_start, sc.frame_end = 1, FR
sc.render.fps = 30
if ENGINE == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24
    sc.cycles.use_denoising = False
    sc.cycles.samples = 48
    sc.cycles.device = "CPU"
else:
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.use_bloom = True
    sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "/f_"

def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    build(nt, out); return m

# --- world: dark navy + procedural stars
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 900
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
ramp.color_ramp.elements[1].position = 0.04; ramp.color_ramp.elements[1].color = (0.004, 0.006, 0.02, 1)
nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg.outputs[0], o.inputs[0])

# --- Earth
def earth_build(nt, out):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    def img(name):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, name)); return t
    day, clouds = img("earth_atmos_2048.jpg"), img("earth_clouds_1024.png")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(clouds.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(day.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nm = img("earth_normal_2048.jpg"); nm.image.colorspace_settings.name = "Non-Color"
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.6
    nt.links.new(nm.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.6
    # atmosphere rim: add blue emission at grazing angles
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.65, 1, 1); em.inputs["Strength"].default_value = 2.0
    add = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], add.inputs[0]); nt.links.new(b.outputs[0], add.inputs[1]); nt.links.new(em.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=2, segments=96, ring_count=48, location=(0, 0, 0))
earth = bpy.context.object; earth.data.materials.append(mat("Earth", earth_build)); bpy.ops.object.shade_smooth()
earth.rotation_euler = (0, 0, math.radians(200))
earth.rotation_euler[2] = math.radians(200); earth.keyframe_insert("rotation_euler", frame=1)
earth.rotation_euler[2] = math.radians(215); earth.keyframe_insert("rotation_euler", frame=FR)
# atmosphere shell
def atmo_build(nt, out):
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.3, 0.6, 1, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.12
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    em.inputs["Strength"].default_value = 1.2
    nt.links.new(mix.outputs[0], out.inputs[0])
# --- Moon (real ratio: distance ≈ 60 Earth radii → 120 units; radius 0.27 R)
MOON_Z = 40  # stylised: real ratio is ~60 Earth radii; we keep the story, not the scale
def moon_build(nt, out):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, "moon_1024.jpg"))
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    nt.links.new(b.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, segments=96, ring_count=48, location=(0, 0, MOON_Z))
moon = bpy.context.object; moon.data.materials.append(mat("Moon", moon_build)); bpy.ops.object.shade_smooth()

# --- the paper stack: glowing white column from Earth's north pole, grows to the Moon
def paper_build(nt, out):
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 0.93, 0.8, 1); em.inputs["Strength"].default_value = 2.5
    nt.links.new(em.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
col = bpy.context.object
col.scale = (0.22, 0.22, 1)
bpy.ops.object.transform_apply(scale=True)
# origin at the bottom so scaling z grows upward
for v in col.data.vertices: v.co.z += 0.5
col.location = (0, 0, 1.98)
col.data.materials.append(mat("Paper", paper_build))
col.scale = (1, 1, 0.001); col.keyframe_insert("scale", frame=1)
col.scale = (1, 1, MOON_Z - 1.5 - 2.0); col.keyframe_insert("scale", frame=int(FR * 0.75))
for fc in K.fcurves(col.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = "SINE"; k.easing = "EASE_IN_OUT"

# --- sun light
bpy.ops.object.light_add(type="SUN", location=(-6, -20, 12))
sun = bpy.context.object; sun.data.energy = 5; sun.data.angle = math.radians(2)
bpy.ops.object.empty_add(location=(0, 0, 0)); sun_t = bpy.context.object
tc = sun.constraints.new("TRACK_TO"); tc.target = sun_t; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
# soft fill so the night side is not pure black
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(-120), 0, 0)); bpy.context.object.data.energy = 0.4

# --- camera follows the tip, then pulls back to show Earth + Moon
bpy.ops.object.camera_add()
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 35
def cam_at(f, loc, target):
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    tgt.location = target; tgt.keyframe_insert("location", frame=f)
bpy.ops.object.empty_add(); tgt = bpy.context.object
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam_at(1, (8, -8, 2.0), (0, 0, 3.2))
cam_at(int(FR * 0.45), (8, -8, 6), (0, 0, 12))
cam_at(int(FR * 0.8), (30, -30, 15), (0, 0, 20))
cam_at(FR, (33, -33, 15), (0, 0, 20.5))
for ob in (cam, tgt):
    for fc in K.fcurves(ob.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = "BEZIER"
STILLS = argv[5] if len(argv) > 5 else ""
if STILLS:
    for f in map(int, STILLS.split(",")):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/still_{f:04d}"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
