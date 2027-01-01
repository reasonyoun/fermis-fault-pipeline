"""Look B: low-poly 3D miniature room, seen isometrically, slowly orbiting.

A cut-away kitchen floats on a soft gradient: faceted (flat-shaded) furniture, real 3D chibi Mia/Leo
at the table, sun through the window with volumetric shafts, ambient occlusion, soft shadows, bloom.

Run: xvfb-run -a blender -b -P blender/lookdev2/b_diorama.py -- OUT W H FRAMES BLENDER_EEVEE [first last]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy, bmesh
from mathutils import Vector
import ff3d as K

out, W, H, N, extra = K.args()
F0, F1 = (int(extra[0]), int(extra[1])) if len(extra) > 1 else (1, N)
sc = K.setup(out, W, H, N, samples=48)
sc.render.fps = 24; sc.frame_start, sc.frame_end = F0, F1
e = sc.eevee
e.use_gtao = True; e.gtao_distance = 0.5; e.gtao_factor = 1.4
e.use_soft_shadows = True; e.shadow_cube_size = "2048"; e.shadow_cascade_size = "4096"
e.use_bloom = True; e.bloom_intensity = 0.05; e.bloom_threshold = 1.0
e.use_volumetric_lights = True; e.volumetric_tile_size = "4"; e.volumetric_samples = 64
e.use_ssr = True
hx = K.hexc
M = {}


def mat(name, color, rough=0.6, emit=0.0, coat=0.0, metal=0.0):
    if name not in M:
        M[name] = K.mat(name, hx(color), rough=rough, emit=emit, coat=coat, metal=metal)
    return M[name]


def flat(o):
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def box(loc, size, m, bevel=0.0, name=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 1
    o.data.materials.append(m)
    if name:
        o.name = name
    return flat(o)


def ico(loc, r, m, sub=2, scale=(1, 1, 1), name=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.active_object; o.scale = scale; o.data.materials.append(m)
    if name:
        o.name = name
    return flat(o)


def uvs(loc, r, m, seg=16, rings=10, scale=(1, 1, 1), smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.active_object; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = smooth
    return o


def cyl(loc, r, d, m, v=10, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(m)
    return flat(o)


def parent(objs, pivot, name):
    em = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(em); em.location = pivot
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy(); o.parent = em; o.matrix_world = mw
    return em


def collect(fn):
    before = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in before]


# ---------------------------------------------------------------- world: soft sky gradient behind the island
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True
wn = w.node_tree; bgn = wn.nodes["Background"]
grad = wn.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "LINEAR"
tco = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0)
rmp = wn.nodes.new("ShaderNodeValToRGB")
rmp.color_ramp.elements[0].color = hx("#FFC9A3"); rmp.color_ramp.elements[1].color = hx("#7FC4F0")
wn.links.new(tco.outputs["Generated"], mp.inputs["Vector"]); wn.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
bgn.inputs["Color"].default_value = hx("#9FD3F2")
bgn.inputs["Strength"].default_value = 0.35
vol = wn.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.0

# ---------------------------------------------------------------- island + room shell (cut away toward camera)
box((0, 0, -0.35), (3.2, 3.2, 0.5), mat("Soil", "#8A5A3C", 0.9), bevel=0.04)
box((0, 0, -0.06), (3.2, 3.2, 0.08), mat("Grass", "#79C36A", 0.8), bevel=0.02)
floor = box((0, 0, 0.0), (3.0, 3.0, 0.06), mat("Floor", "#E3B47E", 0.5), bevel=0.01)
for i in range(6):                                                            # planks
    box((-1.5 + 0.25 + i * 0.5, 0, 0.032), (0.02, 3.0, 0.004), mat("Seam", "#C9945E", 0.6))
WALL = mat("Wall", "#F6E3C5", 0.8)
box((0, 1.48, 1.0), (3.0, 0.08, 2.0), WALL, bevel=0.01)                    # back wall
box((-1.48, 0, 1.0), (0.08, 3.0, 2.0), WALL, bevel=0.01)                   # left wall
box((0, 1.43, 0.08), (3.0, 0.04, 0.14), mat("Skirt", "#FFF6E6", 0.5))
# window in the back wall (frame + glowing sky pane) and the sun shaft
box((0.45, 1.44, 1.25), (1.0, 0.02, 0.8), mat("SkyPane", "#BFE6FF", 0.3, emit=2.5))
for (x, z, sx, sz) in ((0.45, 1.67, 1.1, 0.06), (0.45, 0.83, 1.1, 0.06), (-0.07, 1.25, 0.06, 0.9), (0.97, 1.25, 0.06, 0.9), (0.45, 1.25, 0.04, 0.8)):
    box((x, 1.42, z), (sx, 0.06, sz), mat("Frame", "#FFFFFF", 0.4), bevel=0.01)
box((0.45, 1.36, 0.82), (1.2, 0.16, 0.04), mat("Frame", "#FFFFFF", 0.4), bevel=0.01)
# shelf + jars on the left wall, clock
box((-1.4, 0.3, 1.35), (0.14, 0.9, 0.04), mat("Wood", "#B97A46", 0.5), bevel=0.01)
for i, c in enumerate(("#E96A5F", "#6CCB92", "#5A9FE6")):
    cyl((-1.38, 0.0 + i * 0.28, 1.47), 0.07, 0.2, mat(f"Jar{i}", c, 0.15, coat=0.8), v=12)
    cyl((-1.38, 0.0 + i * 0.28, 1.59), 0.075, 0.04, mat("Lid", "#FFF6E6", 0.4), v=12)
cyl((-0.7, 1.43, 1.55), 0.2, 0.04, mat("Clock", "#FFFFFF", 0.3), v=20, rot=(math.pi / 2, 0, 0))
box((-0.7, 1.4, 1.6), (0.015, 0.01, 0.12), mat("Ink", "#2A2430", 0.5))
box((-0.66, 1.4, 1.55), (0.1, 0.01, 0.015), mat("Ink", "#2A2430", 0.5))
# counter + fridge along the left wall
box((-1.15, -0.6, 0.45), (0.55, 1.1, 0.9), mat("Counter", "#5FA8D3", 0.5), bevel=0.02)
box((-1.15, -0.6, 0.93), (0.6, 1.15, 0.06), mat("Top", "#FFF6E6", 0.3), bevel=0.01)
box((-1.15, 0.75, 0.75), (0.6, 0.6, 1.5), mat("Fridge", "#F2F2EE", 0.25, coat=0.5), bevel=0.04)
box((-0.84, 0.95, 0.95), (0.02, 0.05, 0.35), mat("Handle", "#B0B6C0", 0.2, metal=1.0))
# plant + rug
cyl((1.2, 1.15, 0.2), 0.18, 0.36, mat("Pot", "#D96B4A", 0.7), v=8)
for i in range(6):
    a = i / 6 * 2 * math.pi
    ico((1.2 + 0.13 * math.cos(a), 1.15 + 0.13 * math.sin(a), 0.5 + 0.08 * (i % 3)), 0.15, mat("Leaf", "#3FA060", 0.6), sub=1, scale=(0.7, 0.7, 1.3))
cyl((0.1, -0.1, 0.04), 1.0, 0.01, mat("Rug", "#F2C14E", 0.9), v=24)

# ---------------------------------------------------------------- table, mug, cookies
TOP = mat("Table", "#C98A52", 0.45, coat=0.2)
box((0.1, -0.1, 0.72), (1.3, 0.8, 0.06), TOP, bevel=0.02)
for x in (-0.5, 0.7):
    for y in (-0.4, 0.2):
        box((x, y, 0.36), (0.06, 0.06, 0.7), TOP)
mug = cyl((0.15, -0.25, 0.83), 0.08, 0.16, mat("Mug", "#EE5A68", 0.25, coat=0.6), v=14)
cyl((0.15, -0.25, 0.9), 0.068, 0.01, mat("Cocoa", "#5A2E1A", 0.15), v=14)
bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.014, location=(0.25, -0.25, 0.83), rotation=(math.pi / 2, 0, 0))
h = bpy.context.active_object; h.data.materials.append(M["Mug"])
cyl((-0.3, -0.2, 0.77), 0.16, 0.04, mat("Plate", "#F4F7FA", 0.3), v=16)
for (x, y) in ((-0.34, -0.22), (-0.24, -0.18), (-0.3, -0.12)):
    cyl((x, y, 0.81), 0.06, 0.025, mat("Cookie", "#D99A58", 0.7), v=10)


# ---------------------------------------------------------------- chibi kids (real 3D)
SKIN = mat("Skin", "#FBE1CC", 0.55)
HAIR = mat("Hair", "#2A2236", 0.45)
EYE = mat("Eye", "#1A1420", 0.2)
WHITE = mat("White", "#FFFFFF", 0.3, emit=0.6)


def eyes(hx_, hy, hz, r, iris, face_dir):
    fx, fy = face_dir
    for side in (-1, 1):
        px = hx_ + side * r * 0.36 * fy * -1 + fx * r * 0.0
        py = hy + side * r * 0.36 * fx
        ex = hx_ + fx * r * 0.93 + (-fy) * side * r * 0.36
        ey = hy + fy * r * 0.93 + fx * side * r * 0.36
        uvs((ex, ey, hz - r * 0.08), r * 0.22, mat("Iris" + iris, iris, 0.2), seg=12, rings=8, scale=(1, 1, 1.35))
        uvs((ex + fx * 0.02, ey + fy * 0.02, hz - r * 0.13), r * 0.13, EYE, seg=10, rings=6, scale=(1, 1, 1.3))
        uvs((ex + fx * 0.02 - fy * 0.02, ey + fy * 0.02 + fx * 0.02, hz - r * 0.02), r * 0.045, WHITE, seg=8, rings=6)
        uvs((hx_ + fx * r * 0.85 + (-fy) * side * r * 0.62, hy + fy * r * 0.85 + fx * side * r * 0.62, hz - r * 0.42), r * 0.1,
            mat("Cheek", "#F59C93", 0.6), seg=10, rings=6, scale=(1.3, 1.3, 0.7))


def chibi(x, y, face, who):
    """Big head on a small body, seated at the table, turned toward `face` (unit x,y)."""
    fx, fy = face
    r = 0.26
    hz = 1.33
    body_c = "#FBFAF5" if who == "mia" else "#6EC1F0"
    body = cyl((x, y, 0.95), 0.17, 0.42, mat("Body" + who, body_c, 0.55), v=12, r2=0.12)
    if who == "mia":
        cyl((x, y, 1.08), 0.135, 0.08, mat("Collar", "#2F3B6B", 0.5), v=12)
        box((x - fx * 0.17, y - fy * 0.17, 1.0), (0.3, 0.3, 0.32), mat("Rando", "#D93A3A", 0.35, coat=0.6), bevel=0.04)
    else:
        box((x + fx * 0.15, y + fy * 0.15, 0.98), (0.03, 0.03, 0.3), mat("Zip", "#FFFFFF", 0.4))
    head = uvs((x, y, hz), r, SKIN, seg=24, rings=16)
    # hair: cap + fringe spikes + style
    uvs((x - fx * 0.03, y - fy * 0.03, hz + 0.05), r * 1.07, HAIR, seg=24, rings=16, scale=(1, 1, 0.92))
    cap_cut = bpy.context.active_object
    bl = cap_cut.modifiers.new("cut", "BOOLEAN")   # keep the face open
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + fx * 0.5, y + fy * 0.5, hz - 0.2))
    cutter = bpy.context.active_object; cutter.scale = (0.62 if abs(fx) < 0.5 else 0.7, 0.62 if abs(fy) < 0.5 else 0.7, 0.42)
    cutter.rotation_euler.z = math.atan2(fy, fx); cutter.hide_render = True; cutter.display_type = "WIRE"
    bl.object = cutter; bl.operation = "DIFFERENCE"
    if who == "mia":
        for side in (-1, 1):
            tx = x + (-fy) * side * r * 1.15 - fx * 0.05; ty = y + fx * side * r * 1.15 - fy * 0.05
            uvs((tx, ty, hz - 0.08), 0.1, HAIR, seg=12, rings=8, scale=(0.8, 0.8, 1.9))
            uvs((tx, ty, hz + 0.12), 0.045, mat("Tie", "#E8475A", 0.4), seg=10, rings=6)
        eyes(x, y, hz, r, "#B5652B", face)
    else:
        for k in range(7):
            a = k / 7 * math.pi * 2
            cyl((x + math.cos(a) * r * 0.55 - fx * 0.05, y + math.sin(a) * r * 0.55 - fy * 0.05, hz + r * 0.95), 0.08, 0.22, HAIR, v=4, r2=0.0,
                rot=(math.cos(a + math.pi / 2) * 0.6, math.sin(a + math.pi / 2) * -0.6 * 0 + math.cos(a) * 0.6, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.02, minor_radius=0.018, location=(x, y, hz + r * 0.42))
        band = bpy.context.active_object; band.data.materials.append(mat("Band", "#3A3A44", 0.4))
        for side in (-1, 1):
            gx = x + fx * r * 0.88 + (-fy) * side * r * 0.34; gy = y + fy * r * 0.88 + fx * side * r * 0.34
            bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.02, location=(gx, gy, hz + r * 0.5),
                                             rotation=(math.pi / 2, 0, math.atan2(fy, fx) + math.pi / 2))
            t = bpy.context.active_object; t.data.materials.append(mat("Gog", "#F2B33D", 0.25, metal=0.6))
            uvs((gx, gy, hz + r * 0.5), 0.055, mat("Lens", "#9FD8F5", 0.05, emit=0.4), seg=12, rings=8, scale=(1, 1, 1))
        eyes(x, y, hz, r, "#2E5E9E", face)
    # mouth
    uvs((x + fx * r * 0.97, y + fy * r * 0.97, hz - r * 0.45), 0.03, mat("Mouth", "#5A1E22", 0.5), seg=8, rings=6, scale=(1.4, 1.4, 0.7))
    for side in (-1, 1):                                                  # arms resting on the table
        ax = x + (-fy) * side * 0.2 + fx * 0.12; ay = y + fx * side * 0.2 + fy * 0.12
        cyl((ax, ay, 0.9), 0.045, 0.3, mat("Body" + who, body_c, 0.55), v=8, rot=(0.0, 0.0, 0.0))
        uvs((ax + fx * 0.05, ay + fy * 0.05, 0.78), 0.05, SKIN, seg=10, rings=6)
    return head


def face_to(x, y, tx, ty):
    d = Vector((tx - x, ty - y, 0)).normalized(); return (d.x, d.y)


FACE = (0.62, -0.79)
mia_objs = collect(lambda: chibi(-0.32, 0.42, FACE, "mia"))
leo_objs = collect(lambda: chibi(0.52, 0.42, FACE, "leo"))
MIA = parent(mia_objs, (-0.32, 0.42, 0.6), "MiaRig")
LEO = parent(leo_objs, (0.52, 0.42, 0.6), "LeoRig")

# steam: soft translucent puffs rising from the mug
STEAM = []
sm = mat("Steam", "#FFFFFF", 0.9, emit=0.8)
for k in range(4):
    STEAM.append(uvs((0.15, -0.25, 1.0), 0.05, sm, seg=10, rings=8))

# ---------------------------------------------------------------- lights: sun through the window (with shafts) + sky fill
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 7.0; sun.angle = math.radians(3); sun.color = hx("#FFE6C2")[:3]
sun.volume_factor = 2.0
so = bpy.data.objects.new("Sun", sun); bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(0), math.radians(200))
K.area("Key", (3.5, -3.5, 4.5), (0, 0.2, 0.7), 900, 2.0, hx("#FFE2C0"))
K.area("Fill", (-1.0, -4.0, 2.0), (0, 0, 0.6), 200, 5.0, hx("#CFE3FF"))
K.point("Lamp", (0.1, 0.0, 1.9), 60, hx("#FFC27A"), 0.2)
haze = bpy.data.materials.new("Haze"); haze.use_nodes = True
hn = haze.node_tree; hn.nodes.remove(hn.nodes["Principled BSDF"])
pv = hn.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.012
hn.links.new(pv.outputs[0], hn.nodes["Material Output"].inputs["Volume"])
box((0, 0, 1.0), (2.9, 2.9, 1.95), haze).name = "RoomHaze"


# ---------------------------------------------------------------- animation
def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


T = max(N, 2)
for f in range(1, T + 1, 3):
    ph = (f - 1) / 24.0
    key(MIA, f, location=Vector((-0.32, 0.42, 0.6 + 0.02 * math.sin(ph * 6))), rotation_euler=(0, 0, math.radians(6 * math.sin(ph * 2.2))))
    key(LEO, f, location=Vector((0.52, 0.42, 0.6 + 0.02 * math.sin(ph * 6 + 1.4))), rotation_euler=(0, 0, math.radians(-7 * math.sin(ph * 2.0 + 0.5))))
    for k, o in enumerate(STEAM):
        u = ((f - 1) / 40 + k / 4.0) % 1.0
        s = math.sin(math.pi * u) * (0.6 + 1.2 * u)
        key(o, f, location=Vector((0.15 + 0.05 * math.sin(u * 7 + k), -0.25, 1.0 + 0.7 * u)), scale=Vector((max(0.01, s),) * 3))

# orthographic isometric camera orbiting 25 degrees
rig = bpy.data.objects.new("Orbit", None); bpy.context.collection.objects.link(rig); rig.location = (0.0, 0.1, 0.55)
cam_d = bpy.data.cameras.new("Cam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = 5.2
cam = bpy.data.objects.new("Cam", cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.parent = rig; cam.location = (0, -12, 0)
cam.rotation_euler = (math.radians(90), 0, 0)
rig.rotation_euler = (math.radians(-33), 0, math.radians(38))
key(rig, 1, rotation_euler=(math.radians(-33), 0, math.radians(30)))
key(rig, T, rotation_euler=(math.radians(-33), 0, math.radians(50)))
key(cam_d, 1, ortho_scale=5.3); key(cam_d, T, ortho_scale=4.7)

sc.view_settings.look = "AgX - Medium High Contrast" if sc.view_settings.view_transform == "AgX" else "None"
sc.render.filepath = f"{out}/dio_"
st = os.environ.get("FF_STILLS")
if st:
    for f in [int(x) for x in st.split(",")]:
        sc.frame_set(f); sc.render.filepath = f"{out}/dio_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
