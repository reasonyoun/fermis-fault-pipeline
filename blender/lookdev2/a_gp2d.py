"""Look A: hand-drawn 2D animation made with Blender Grease Pencil.

Every shape of the kitchen and of Mia/Leo becomes a Grease Pencil stroke with an ink outline and a flat
fill; a Noise modifier re-draws the lines every 3 frames (line boil), motion is animated on twos, and the
background is a soft watercolour wash. Flat, drawn, 2D: no lighting, no 3D shading.

Run: xvfb-run -a blender -b -P blender/lookdev2/a_gp2d.py -- OUT W H FRAMES BLENDER_EEVEE [first last]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy
from mathutils import Vector
import ff3d as K
import paper3d as P
import anime_kid as AK

out, W, H, N, extra = K.args()
F0, F1 = (int(extra[0]), int(extra[1])) if len(extra) > 1 else (1, N)
sc = K.setup(out, W, H, N, samples=16)
sc.render.fps = 24; sc.frame_start, sc.frame_end = F0, F1
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.eevee.use_bloom = False; sc.eevee.use_gtao = False
K.world(sc, K.hexc("#FFFFFF"), 1.0)

GPMATS = {}
TARGET = {}


def gp_object(name, ink="#3A2A2A", width_scale=1.0, boil=True):
    gpd = bpy.data.grease_pencils.new(name)
    gpd.stroke_depth_order = "3D"
    gpd.pixel_factor = 1.0
    o = bpy.data.objects.new(name, gpd); bpy.context.collection.objects.link(o)
    lay = gpd.layers.new("ink", set_active=True)
    lay.use_lights = False
    fr = lay.frames.new(1)
    if boil:
        nz = o.grease_pencil_modifiers.new("boil", "GP_NOISE")
        nz.factor = 0.025; nz.factor_strength = 0.0; nz.factor_thickness = 0.15; nz.noise_scale = 0.4
        nz.step = 3; nz.seed = random.randint(0, 99)
    return {"obj": o, "gpd": gpd, "frame": fr, "ink": ink, "ws": width_scale}


def gp_mat(gpd, fill, ink):
    key = (gpd.name, fill, ink)
    if key not in GPMATS:
        m = bpy.data.materials.new(f"G{fill}{ink}")
        bpy.data.materials.create_gpencil_data(m)
        g = m.grease_pencil
        g.show_stroke = True; g.color = K.hexc(ink)
        g.show_fill = True; g.fill_color = K.hexc(fill)
        gpd.materials.append(m)
        GPMATS[key] = len(gpd.materials) - 1
    return GPMATS[key]


def ink_of(fill, base):
    c = K.hexc(fill)
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    if lum < 0.03:
        return "#120C14"
    return base


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, z1 = pts[i]; x2, z2 = pts[(i + 1) % len(pts)]
        a += x1 * z2 - x2 * z1
    return abs(a) / 2


def gp_cut(points, y, color, thick=0.008, jitter=0.0, tilt=0.0, name="cut", pivot=None, rot=0.0, core=True):
    t = TARGET["cur"]
    idx = gp_mat(t["gpd"], color, ink_of(color, t["ink"]))
    s = t["frame"].strokes.new()
    s.display_mode = "3DSPACE"; s.use_cyclic = True; s.material_index = idx
    area = poly_area(points)
    s.line_width = int(max(3, min(26, 36 * math.sqrt(area) + 3)) * t["ws"])
    s.points.add(len(points))
    for i, (x, z) in enumerate(points):
        p = s.points[i]; p.co = (x, y, z); p.pressure = 1.0; p.strength = 1.0
    return s


P.cut = gp_cut
cut = gp_cut
circ, rrect, limb, blob, wave_rect, leaf = P.circ, P.rrect, P.limb, P.blob, P.wave_rect, P.leaf

# ---------------------------------------------------------------- watercolour wash behind everything
wash = bpy.data.materials.new("Wash"); wash.use_nodes = True
nt = wash.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission"); tc = nt.nodes.new("ShaderNodeTexCoord")
n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 6
n1.inputs["Distortion"].default_value = 0.6
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = K.hexc("#F9E9CF")
ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = K.hexc("#F3D3A8")
nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3.2, 1.6), rotation=(math.pi / 2, 0, 0))
bg = bpy.context.active_object; bg.scale = (9, 9, 1); bg.data.materials.append(wash)

# ---------------------------------------------------------------- set (thin soft brown lines)
TARGET["cur"] = gp_object("Set", ink="#7A5238", width_scale=0.55)
for i in range(-6, 7):
    cut(rrect(i * 0.5, 2.6, 0.03, 5.0, 0.01), 2.86, "#EBC99E")
WX, WZ, WW, WH = 0.62, 2.15, 1.25, 1.2
cut(rrect(WX, WZ, WW, WH, 0.05), 2.82, "#8FD0F2")
CLOUDS = gp_object("Clouds", ink="#7FA9C9", width_scale=0.5)
TARGET["cur"] = CLOUDS
for (x, z, r, sx, seed) in ((-0.3, 0.25, 0.16, 1.7, 2), (0.3, -0.05, 0.14, 1.9, 4), (-0.05, -0.38, 0.12, 2.2, 6)):
    pts = blob(WX + x, WZ + z, r, bumps=6, amp=0.28, seed=seed, sx=sx)
    cut(pts, 2.8, "#FFFFFF")
TARGET["cur"] = gp_object("Set2", ink="#7A5238", width_scale=0.55)
cut(circ(WX + 0.38, WZ + 0.33, 0.13), 2.79, "#FFE27A")
for (x, z, ww, hh) in ((WX, WZ + WH / 2, WW + 0.14, 0.09), (WX, WZ - WH / 2, WW + 0.14, 0.09), (WX - WW / 2, WZ, 0.09, WH + 0.1),
                       (WX + WW / 2, WZ, 0.09, WH + 0.1), (WX, WZ, 0.06, WH), (WX, WZ + 0.02, WW, 0.06)):
    cut(rrect(x, z, ww, hh, 0.02), 2.7, "#FFF8EC")
cut(wave_rect(WX - WW / 2 - 0.28, WX - WW / 2 + 0.06, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.6, "#E96A5F")
cut(wave_rect(WX + WW / 2 - 0.06, WX + WW / 2 + 0.28, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.6, "#E96A5F")
cut(rrect(-1.2, 2.05, 1.1, 0.07, 0.025), 2.6, "#C98B57")
for (x, c, hh) in ((-1.55, "#E96A5F", 0.3), (-1.25, "#6CCB92", 0.36), (-0.95, "#5A9FE6", 0.27)):
    cut(rrect(x, 2.085 + hh / 2, 0.2, hh, 0.06), 2.58, c)
    cut(rrect(x, 2.09 + hh, 0.23, 0.06, 0.02), 2.56, "#F7F1E3")
cut(circ(-1.2, 2.85, 0.24), 2.6, "#FFFAF0")
cut(limb((-1.2, 2.85), (-1.2, 3.0), 0.03), 2.55, "#2A2430")
cut(limb((-1.2, 2.85), (-1.1, 2.8), 0.03), 2.55, "#2A2430")

# ---------------------------------------------------------------- kids (bold dark ink)
MIA = gp_object("Mia", ink="#2A1A22", width_scale=1.0)
TARGET["cur"] = MIA
AK.build("mia", -0.36, y=0.75, s=1.45, mood="smile", arm_l=20, arm_r=150)
LEO = gp_object("Leo", ink="#2A1A22", width_scale=1.0)
TARGET["cur"] = LEO
AK.build("leo", 0.42, y=0.82, s=1.55, mood="grin", arm_l=25, arm_r=30)

# ---------------------------------------------------------------- table + mug + cookies
TARGET["cur"] = gp_object("Table", ink="#6B4226", width_scale=0.8)
cut(rrect(0, 0.62, 3.0, 0.11, 0.04), 0.35, "#F0B57A")
cut(rrect(0, 0.28, 2.7, 0.56, 0.05), 0.38, "#C98A52")
MX, MZ = 0.04, 0.8
cut(rrect(MX, MZ, 0.28, 0.32, 0.05), 0.2, "#EE5A68")
cut(circ(MX + 0.17, MZ + 0.02, 0.085), 0.21, "#EE5A68"); cut(circ(MX + 0.17, MZ + 0.02, 0.045), 0.19, "#F6E3C4")
cut(rrect(MX, MZ + 0.15, 0.24, 0.045, 0.02), 0.185, "#7A4128")
cut(circ(-0.68, 0.7, 0.24, n=28, a0=math.pi, a1=2 * math.pi), 0.22, "#F2F6FA")
for (x, z) in ((-0.78, 0.76), (-0.6, 0.77), (-0.69, 0.83)):
    cut(circ(x, z, 0.085), 0.24, "#D99A58")
STEAM = []
for k in range(3):
    g = gp_object(f"Steam{k}", ink="#B9A89A", width_scale=0.6)
    TARGET["cur"] = g
    cut(blob(0, 0, 0.07, bumps=5, amp=0.3, seed=10 + k), 0.0, "#FFFFFF")
    STEAM.append(g["obj"])


# ---------------------------------------------------------------- animation on twos
def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


T = max(N, 2)
for f in range(1, T + 1, 2):
    ph = (f - 1) / 24.0
    key(MIA["obj"], f, location=Vector((0, 0, 0.014 * math.sin(ph * 5.0))), rotation_euler=(0, math.radians(1.5 * math.sin(ph * 2.5)), 0))
    key(LEO["obj"], f, location=Vector((0, 0, 0.016 * math.sin(ph * 5.0 + 1.3))), rotation_euler=(0, math.radians(-1.3 * math.sin(ph * 2.5 + 0.7)), 0))
    key(CLOUDS["obj"], f, location=Vector((0.15 * (f - 1) / T, 0, 0)))
    for k, o in enumerate(STEAM):
        u = ((f - 1) / 36 + k / 3.0) % 1.0
        s = math.sin(math.pi * u) * (0.7 + 0.6 * u)
        key(o, f, location=Vector((MX - 0.02 + 0.06 * math.sin(u * 6 + k), 0.16, MZ + 0.22 + 0.75 * u)), scale=Vector((max(0.01, s),) * 3))
for a in bpy.data.actions:
    for fc in K.fcurves(a):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"

cam, tgt = K.camera((0.08, -4.0, 1.5), (0.08, 0.8, 1.5), lens=50)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 4.4
cam.constraints.clear(); cam.rotation_euler = (math.pi / 2, 0, 0)
for f in range(1, T + 1, 2):       # slow push done as an ortho zoom, on twos
    u = (f - 1) / max(1, T - 1)
    cam.data.ortho_scale = 4.4 - 0.4 * u * u * (3 - 2 * u); cam.data.keyframe_insert("ortho_scale", frame=f)

sc.render.filepath = f"{out}/gp2d_"
st = os.environ.get("FF_STILLS")
if st:
    for f in [int(x) for x in st.split(",")]:
        sc.frame_set(f); sc.render.filepath = f"{out}/gp2d_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
