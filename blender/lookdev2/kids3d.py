"""3D chibi Mia/Leo (shared by the look-dev scripts)."""
import bpy, math
from mathutils import Vector
import ff3d as K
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


