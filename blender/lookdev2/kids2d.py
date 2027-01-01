"""Grease Pencil 2D drawing helpers (shared)."""
import bpy, math, random
import ff3d as K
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



