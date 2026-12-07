"""Hero shot: a spiral galaxy, slowly turning, and a strip of paper stretching
across it and past the far edge (107,000 ly vs ~100,000 ly).
Run: blender -b -P blender/galaxy_strip.py -- OUT_DIR W H FRAMES ENGINE [STILLS]
Procedural only."""
import bpy, sys, math, random
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ff3d as K
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/galaxy"
W, H = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1080, 1920)
FR = int(argv[3]) if len(argv) > 3 else 240
ENGINE = argv[4] if len(argv) > 4 else "BLENDER_EEVEE"
STILLS = argv[5] if len(argv) > 5 else ""

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.frame_start, sc.frame_end = 1, FR
sc.render.fps = 30
sc.render.engine = ENGINE
if ENGINE == "BLENDER_EEVEE":
    sc.eevee.use_bloom = True
    sc.eevee.bloom_intensity = 0.08
    sc.eevee.bloom_radius = 5
    sc.eevee.taa_render_samples = 16
else:
    sc.cycles.samples = 32
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "/f_"

w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.015, 1)

R = 10.0  # galaxy radius (50,000 ly)

# --- stars: one mesh, instanced tiny spheres via geometry nodes
random.seed(7)
verts = []
for _ in range(14000):
    arm = random.randrange(2)
    r = R * random.random() ** 0.75
    th = arm * math.pi + 3.2 * math.log(1 + 3 * r / R) + random.gauss(0, 0.22 + 0.15 * (1 - r / R))
    z = random.gauss(0, 0.25 * (1 - r / R) + 0.05)
    verts.append((r * math.cos(th), r * math.sin(th), z))
for _ in range(2500):  # bulge
    r = abs(random.gauss(0, 1.3))
    a, b = random.uniform(0, 2 * math.pi), random.uniform(-1, 1)
    verts.append((r * math.cos(a) * math.sqrt(1 - b * b), r * math.sin(a) * math.sqrt(1 - b * b), 0.6 * r * b))
me = bpy.data.meshes.new("stars"); me.from_pydata(verts, [], []); me.update()
stars = bpy.data.objects.new("stars", me); sc.collection.objects.link(stars)

star_m = bpy.data.materials.new("Star"); star_m.use_nodes = True
nt = star_m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
geo = nt.nodes.new("ShaderNodeNewGeometry"); vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"
div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = R
ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
e[0].position, e[0].color = 0.0, (1.0, 0.78, 0.45, 1)
e[1].position, e[1].color = 0.55, (0.55, 0.7, 1.0, 1)
nt.links.new(geo.outputs["Position"], vl.inputs[0]); nt.links.new(vl.outputs["Value"], div.inputs[0])
nt.links.new(div.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 4
nt.links.new(em.outputs[0], out.inputs[0])

gn = stars.modifiers.new("inst", "NODES")
tree = bpy.data.node_groups.new("inst", "GeometryNodeTree")
gn.node_group = tree
tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi = tree.nodes.new("NodeGroupInput"); go = tree.nodes.new("NodeGroupOutput")
ico = tree.nodes.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.05; ico.inputs["Subdivisions"].default_value = 1
iop = tree.nodes.new("GeometryNodeInstanceOnPoints")
rnd = tree.nodes.new("FunctionNodeRandomValue"); rnd.inputs[2].default_value = 0.4; rnd.inputs[3].default_value = 1.8
sm = tree.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = star_m
real = tree.nodes.new("GeometryNodeRealizeInstances")
tree.links.new(gi.outputs[0], iop.inputs["Points"]); tree.links.new(ico.outputs["Mesh"], iop.inputs["Instance"])
tree.links.new(rnd.outputs[1], iop.inputs["Scale"])
tree.links.new(iop.outputs[0], real.inputs[0]); tree.links.new(real.outputs[0], sm.inputs["Geometry"])
tree.links.new(sm.outputs[0], go.inputs[0])

# glowing core
core_m = bpy.data.materials.new("Core"); core_m.use_nodes = True
cn = core_m.node_tree; cn.nodes.clear(); co = cn.nodes.new("ShaderNodeOutputMaterial"); ce = cn.nodes.new("ShaderNodeEmission")
ce.inputs["Color"].default_value = (1, 0.75, 0.4, 1); ce.inputs["Strength"].default_value = 6
cn.links.new(ce.outputs[0], co.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(0, 0, 0)); core = bpy.context.object
core.scale = (1, 1, 0.55); core.data.materials.append(core_m)

# slow rotation
for ob in (stars, core):
    ob.rotation_euler = (0, 0, 0); ob.keyframe_insert("rotation_euler", frame=1)
    ob.rotation_euler = (0, 0, math.radians(-25)); ob.keyframe_insert("rotation_euler", frame=FR)
    for fc in K.fcurves(ob.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"

# --- the paper strip: from one edge, across, and 7% past the other edge
pm = bpy.data.materials.new("Paper"); pm.use_nodes = True
pn = pm.node_tree; pn.nodes.clear(); po = pn.nodes.new("ShaderNodeOutputMaterial"); pe = pn.nodes.new("ShaderNodeEmission")
pe.inputs["Color"].default_value = (1, 0.93, 0.8, 1); pe.inputs["Strength"].default_value = 3
pn.links.new(pe.outputs[0], po.inputs[0])
bpy.ops.mesh.primitive_cube_add(size=1); strip = bpy.context.object
for v in strip.data.vertices: v.co.x += 0.5          # origin at the left end
strip.data.update()
strip.location = (-R, -R * 1.05, 0.0)
strip.data.materials.append(pm)
L = 2 * R * 1.0705
strip.scale = (0.001, 0.3, 0.06); strip.keyframe_insert("scale", frame=1)
strip.keyframe_insert("scale", frame=int(FR * 0.25))
strip.scale = (L, 0.3, 0.06); strip.keyframe_insert("scale", frame=int(FR * 0.65))
for fc in K.fcurves(strip.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = "SINE"; k.easing = "EASE_IN_OUT"
# tick marks at the galaxy's edges
for x in (-R, R):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -R * 1.05, 0)); t = bpy.context.object
    t.scale = (0.12, 1.4, 0.1); t.data.materials.append(core_m)

# --- camera: tilted view, slow push-in then settle
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 30
bpy.ops.object.empty_add(location=(0, -2, 0)); tgt = bpy.context.object
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.location = (0, -44, 40); cam.keyframe_insert("location", frame=1)
cam.location = (1.5, -41, 34); cam.keyframe_insert("location", frame=FR)

if STILLS:
    for f in map(int, STILLS.split(",")):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/still_{f:04d}"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
