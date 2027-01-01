"""Look C: glossy 3D science motion graphic (no characters) - why hot cocoa cools.

A mug cut in half shows the cocoa inside as hundreds of jiggling molecules coloured by speed; the fastest
ones escape from the surface as steam, glowing heat ribbons curl away, a 3D thermometer drops. Dark studio
backdrop, emissive materials + bloom, depth of field, slow orbiting camera (Eevee).

Run: xvfb-run -a blender -b -P blender/lookdev2/c_science.py -- OUT W H FRAMES BLENDER_EEVEE [first last]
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
sc = K.setup(out, W, H, N, samples=48)
sc.render.fps = 24; sc.frame_start, sc.frame_end = F0, F1
e = sc.eevee
e.use_bloom = True; e.bloom_intensity = 0.09; e.bloom_threshold = 0.8; e.bloom_radius = 6.5
e.use_gtao = True; e.use_ssr = True; e.use_ssr_refraction = True; e.use_soft_shadows = True
hx = K.hexc
sc.view_settings.look = "AgX - Punchy" if sc.view_settings.view_transform == "AgX" else "None"

# ---------------------------------------------------------------- backdrop: dark blue studio with a soft spot
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = hx("#0B1030")
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
floor = bpy.context.active_object; floor.scale = (30, 30, 1)
fm = bpy.data.materials.new("Floor"); fm.use_nodes = True
fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Base Color"].default_value = hx("#151B45"); fb.inputs["Roughness"].default_value = 0.25
floor.data.materials.append(fm)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 6, 5), rotation=(math.pi / 2, 0, 0))
back = bpy.context.active_object; back.scale = (30, 12, 1)
bm_ = bpy.data.materials.new("Back"); bm_.use_nodes = True
nt = bm_.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission"); tc = nt.nodes.new("ShaderNodeTexCoord")
gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.5, 0.35, 0); mp.inputs["Scale"].default_value = (1.2, 2.2, 1)
rp = nt.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color = hx("#0B1030"); rp.color_ramp.elements[1].position = 0.9; rp.color_ramp.elements[1].color = hx("#2C3A8C")
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
nt.links.new(gr.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
back.data.materials.append(bm_)

# ---------------------------------------------------------------- the mug, cut in half
R_OUT, R_IN, HGT = 1.05, 0.92, 2.0
mug_m = K.mat("Ceramic", hx("#EE5A68"), rough=0.18, coat=0.8)
in_m = K.mat("Inner", hx("#FFF4E6"), rough=0.35)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R_OUT, depth=HGT, location=(0, 0, HGT / 2))
mug = bpy.context.active_object; mug.data.materials.append(mug_m); mug.data.materials.append(in_m)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R_IN, depth=HGT, location=(0, 0, HGT / 2 + 0.12))
hole = bpy.context.active_object; hole.hide_render = True; hole.display_type = "WIRE"; hole.data.materials.append(in_m)
b1 = mug.modifiers.new("hole", "BOOLEAN"); b1.object = hole; b1.operation = "DIFFERENCE"
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1.5, 1.0))
half = bpy.context.active_object; half.scale = (3.2, 3.0, 3.0); half.hide_render = True; half.display_type = "WIRE"
half.data.materials.append(in_m)
b2 = mug.modifiers.new("half", "BOOLEAN"); b2.object = half; b2.operation = "DIFFERENCE"
bv = mug.modifiers.new("bev", "BEVEL"); bv.width = 0.02; bv.segments = 3; bv.limit_method = "ANGLE"
for p in mug.data.polygons:
    p.use_smooth = True
mug.data.use_auto_smooth = True if hasattr(mug.data, "use_auto_smooth") else None
# handle (half torus on the right)
bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.11, location=(R_OUT + 0.15, 0.4, 1.05), rotation=(math.pi / 2, 0, 0))
hd = bpy.context.active_object; hd.data.materials.append(mug_m)
for p in hd.data.polygons:
    p.use_smooth = True
# cocoa: translucent brown half-disc filling the cut
LIQ_TOP = 1.7
cocoa = bpy.data.materials.new("Cocoa"); cocoa.use_nodes = True; cocoa.blend_method = "BLEND"
cb = cocoa.node_tree.nodes["Principled BSDF"]
cb.inputs["Base Color"].default_value = hx("#6B3A22"); cb.inputs["Roughness"].default_value = 0.1; cb.inputs["Alpha"].default_value = 0.55
cb.inputs["Emission Color"].default_value = hx("#8A3E1A"); cb.inputs["Emission Strength"].default_value = 0.35
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R_IN - 0.01, depth=LIQ_TOP - 0.13, location=(0, 0, 0.13 + (LIQ_TOP - 0.13) / 2))
liq = bpy.context.active_object; liq.data.materials.append(cocoa)
b3 = liq.modifiers.new("half", "BOOLEAN"); b3.object = half; b3.operation = "DIFFERENCE"

# ---------------------------------------------------------------- molecules
rnd = random.Random(4)
COL = [("#4AA8FF", 2.0), ("#B86BFF", 2.2), ("#FF8A3D", 3.5), ("#FFD23F", 5.0)]   # slow -> fast
mols = []
mmats = []
for c, st in COL:
    m = bpy.data.materials.new("Mol" + c); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = hx(c); b.inputs["Roughness"].default_value = 0.2
    b.inputs["Emission Color"].default_value = hx(c); b.inputs["Emission Strength"].default_value = st
    b.inputs["Coat Weight"].default_value = 1.0
    mmats.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.05)
proto = bpy.context.active_object
for p in proto.data.polygons:
    p.use_smooth = True
proto.hide_render = True; proto.hide_viewport = True
T = max(N, 2)
NM = 260
for i in range(NM):
    o = bpy.data.objects.new(f"m{i}", proto.data.copy()); bpy.context.collection.objects.link(o)
    lvl = rnd.choices(range(4), weights=(4, 3, 2, 1))[0]
    o.data.materials.append(mmats[lvl])
    s = 0.7 + 0.12 * lvl
    o.scale = (s, s, s)
    a = rnd.uniform(math.pi * 0.02, math.pi * 0.98)       # back half only (cut side faces camera)
    r = math.sqrt(rnd.random()) * (R_IN - 0.1)
    pos = Vector((r * math.cos(a), r * math.sin(a), rnd.uniform(0.22, LIQ_TOP - 0.05)))
    vel = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * (0.02 + 0.03 * lvl)
    escape = lvl == 3 and rnd.random() < 0.55
    mols.append((o, pos, vel, lvl, escape))
for (o, pos, vel, lvl, escape) in mols:
    p = pos.copy(); v = vel.copy(); gone = False
    for f in range(1, T + 1, 2):
        if escape and p.z > LIQ_TOP - 0.12 and not gone:
            gone = True
        if gone:
            v = Vector((v.x * 0.9 + rnd.gauss(0, 0.01), v.y * 0.9, 0.07))
        else:
            v = (v + Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * 0.012 * (1 + lvl)).normalized() * (0.02 + 0.03 * lvl)
            if escape:
                v.z += 0.02
        p = p + v
        if not gone:
            rr = math.hypot(p.x, p.y)
            if rr > R_IN - 0.08:
                p.x *= (R_IN - 0.08) / rr; p.y *= (R_IN - 0.08) / rr; v.x, v.y = -v.x, -v.y
            if p.y < 0.03:
                p.y = 0.03; v.y = abs(v.y)
            if p.z < 0.2:
                p.z = 0.2; v.z = abs(v.z)
            if p.z > LIQ_TOP - 0.04 and not escape:
                p.z = LIQ_TOP - 0.04; v.z = -abs(v.z)
        o.location = p; o.keyframe_insert("location", frame=f)

# ---------------------------------------------------------------- heat ribbons curling up + thermometer
rib = bpy.data.materials.new("Rib"); rib.use_nodes = True
rb = rib.node_tree.nodes["Principled BSDF"]; rb.inputs["Emission Color"].default_value = hx("#FF7A3D"); rb.inputs["Emission Strength"].default_value = 4.0
rb.inputs["Base Color"].default_value = hx("#FF7A3D")
RIBS = []
for k in range(3):
    cu = bpy.data.curves.new(f"rib{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.035; cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(3)
    x0 = -0.45 + 0.45 * k
    for j, bp in enumerate(sp.bezier_points):
        z = LIQ_TOP + 0.15 + j * 0.5
        bp.co = (x0 + 0.22 * math.sin(j * 1.9 + k), 0.2, z)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(f"rib{k}", cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(rib)
    cu.bevel_factor_mapping_start = "SPLINE"; cu.bevel_factor_mapping_end = "SPLINE"
    RIBS.append(cu)
    for f in range(1, T + 1, 2):
        u = ((f - 1) / 48 + k / 3) % 1.0
        cu.bevel_factor_start = max(0.0, u - 0.45); cu.bevel_factor_end = min(1.0, u + 0.05)
        cu.keyframe_insert("bevel_factor_start", frame=f); cu.keyframe_insert("bevel_factor_end", frame=f)
glass = bpy.data.materials.new("Glass"); glass.use_nodes = True; glass.blend_method = "BLEND"
gb = glass.node_tree.nodes["Principled BSDF"]; gb.inputs["Base Color"].default_value = hx("#DDEBFF"); gb.inputs["Alpha"].default_value = 0.25
gb.inputs["Roughness"].default_value = 0.05; gb.inputs["Coat Weight"].default_value = 1.0
TX = -1.6
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.13, depth=2.4, location=(TX, 0.1, 1.5)); tb = bpy.context.active_object
tb.data.materials.append(glass)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.22, location=(TX, 0.1, 0.3))
bulb = bpy.context.active_object; red = K.mat("Red", hx("#FF3B3B"), rough=0.2, emit=2.5); bulb.data.materials.append(red)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.07, depth=1.0, location=(TX, 0.1, 0.5))
col = bpy.context.active_object; col.data.materials.append(red)
for k in range(7):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(TX + 0.16, 0.0, 0.7 + k * 0.28)); t = bpy.context.active_object
    t.scale = (0.08, 0.01, 0.015); t.data.materials.append(K.mat("Tick", hx("#DDEBFF"), emit=1.0))
col.location.z = 0.3; col.scale.z = 1.0
for f, zs in ((1, 2.0), (T, 1.25)):
    col.scale = (1, 1, zs); col.location = (TX, 0.1, 0.3 + 0.5 * zs); col.keyframe_insert("scale", frame=f); col.keyframe_insert("location", frame=f)

# ---------------------------------------------------------------- lights + camera
K.area("Key", (-3.5, -4.5, 5.0), (0, 0, 1.0), 900, 3.0, hx("#FFE0C8"))
K.area("Rim", (3.5, 3.5, 3.5), (0, 0, 1.2), 700, 2.0, hx("#7FA8FF"))
K.point("Inside", (0, 0.4, 1.0), 120, hx("#FF9A5A"), 0.4)
cam, tgt = K.camera((2.6, -7.0, 4.2), (-0.3, 0.1, 1.5), lens=42)
cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 2.8
K.key_loc(cam, 1, (3.2, -7.0, 4.4)); K.key_loc(cam, T, (1.4, -6.2, 3.6))
K.ease_all()

KIDS = os.environ.get("FF_KIDS", "")
if KIDS:
    import paper3d as P, anime_kid as AK
    cam.animation_data_clear()
    cam.data.lens = 32
    K.key_loc(cam, 1, (1.6, -10.0, 3.6)); K.key_loc(cam, T, (0.6, -9.0, 3.3))
    tgt.location = (0, -0.6, 1.35)
    cam.data.dof.aperture_fstop = 4.0
    K.ease_all()
if KIDS == "2d":
    import kids2d as G
    P.cut = G.gp_cut
    G.TARGET["cur"] = G.gp_object("Mia", ink="#2A1A22", width_scale=1.0)
    AK.build("mia", -1.25, y=-2.0, s=1.5, mood="o", arm_l=20, arm_r=150)
    G.TARGET["cur"] = G.gp_object("Leo", ink="#2A1A22", width_scale=1.0)
    AK.build("leo", 1.35, y=-2.0, s=1.6, mood="grin", arm_l=25, arm_r=140)
elif KIDS == "3d":
    import kids3d as C3
    for (x, who) in ((-1.25, "mia"), (1.35, "leo")):
        before = set(bpy.data.objects)
        C3.chibi(0, 0, (0.15 if x < 0 else -0.2, -0.98), who)
        new = [o for o in bpy.data.objects if o not in before]
        rig = bpy.data.objects.new("rig" + who, None); bpy.context.collection.objects.link(rig)
        bpy.context.view_layer.update()
        for o in new:
            mw = o.matrix_world.copy(); o.parent = rig; o.matrix_world = mw
        rig.scale = (1.7, 1.7, 1.7); rig.location = (x, -2.0, -0.55 * 1.7 + 0.0)
        # seated chibis stand on the floor here: lift nothing, add a small stool
    K.area("KidKey", (0, -5, 4), (0, 0.5, 1.2), 400, 4.0, hx("#FFE6CC"))
sc.render.filepath = f"{out}/sci_"
st = os.environ.get("FF_STILLS")
if st:
    for f in [int(x) for x in st.split(",")]:
        sc.frame_set(f); sc.render.filepath = f"{out}/sci{os.environ.get("FF_KIDS","")}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
