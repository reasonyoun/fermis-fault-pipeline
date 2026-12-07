"""s002 hero shot: a light pulse zig-zags down a glass fiber (total internal reflection).
blender -b -P fiber_bounce.py -- OUTDIR W H FRAMES
Style-independent (no characters), dark studio, glowing glass.
"""
import bpy, math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "blender"))
import ff3d as K

out, w, h, n, _ = K.args()
sc = K.setup(out, w, h, n, samples=int(os.environ.get("FF_SAMPLES", "12")))
K.world(sc, K.hexc("#05070F"), 1.0)
sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.12; sc.eevee.bloom_threshold = 0.8
sc.eevee.use_ssr_refraction = True

L, R = 14.0, 0.45            # fiber length / core radius
# glass core: transmissive
core = K.cyl((0, 0, 0), R, L, None, rot=(0, math.pi / 2, 0), verts=96)
m = bpy.data.materials.new("Core"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = K.hexc("#BFE8FF")
b.inputs["Roughness"].default_value = 0.05
b.inputs["Transmission Weight"].default_value = 1.0
b.inputs["IOR"].default_value = 1.47
b.inputs["Alpha"].default_value = 0.25
m.blend_method = "BLEND"; m.use_screen_refraction = True; m.show_transparent_back = False
core.data.materials.append(m)
# cladding: thin glowing shell (fresnel rim)
clad = K.cyl((0, 0, 0), R * 1.18, L, None, rot=(0, math.pi / 2, 0), verts=96)
mc = bpy.data.materials.new("Clad"); mc.use_nodes = True
nt = mc.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = K.hexc("#4FB6F0"); em.inputs["Strength"].default_value = 1.6
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
ramp = nt.nodes.new("ShaderNodeMath"); ramp.operation = "POWER"; ramp.inputs[1].default_value = 2.0
nt.links.new(lw.outputs["Facing"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], mix.inputs["Fac"])
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs[0])
mc.blend_method = "BLEND"; mc.shadow_method = "NONE"
clad.data.materials.append(mc)
# end caps glow (tiny "laser" source on the left)
K.sphere((-L / 2 - 0.05, 0, 0), 0.22, K.mat("Src", K.hexc("#FFD36B"), emit=30.0))

# zig-zag path inside the core (bounces alternate top/bottom, slight spiral for depth)
pts, k, x = [], 0, -L / 2
step = 1.05
while x < L / 2:
    z = (0.82 if k % 2 else -0.82) * R
    y = 0.35 * R * math.sin(k * 1.3)
    pts.append((x, y, z if k else 0.0)); x += step; k += 1
cu = bpy.data.curves.new("Ray", "CURVE"); cu.dimensions = "3D"
sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
for p, c in zip(sp.points, pts):
    p.co = (*c, 1)
cu.bevel_depth = 0.035; cu.bevel_resolution = 3; cu.use_fill_caps = True
ray = bpy.data.objects.new("Ray", cu); bpy.context.collection.objects.link(ray)
ray.data.materials.append(K.mat("RayM", K.hexc("#FFE08A"), emit=18.0))
cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=1)
cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=int(n * 0.85))
cu.bevel_factor_start = 0.0; cu.keyframe_insert("bevel_factor_start", frame=int(n * 0.35))
cu.bevel_factor_start = 0.75; cu.keyframe_insert("bevel_factor_start", frame=n)
# bright head that rides the path
head = K.sphere((0, 0, 0), 0.09, K.mat("Head", (1, 1, 0.9, 1), emit=60.0))
fp = head.constraints.new("FOLLOW_PATH"); fp.target = ray; fp.use_fixed_location = True
fp.offset_factor = 0.0; fp.keyframe_insert("offset_factor", frame=1)
fp.offset_factor = 1.0; fp.keyframe_insert("offset_factor", frame=int(n * 0.85))
# bounce flashes: small rings at each wall hit, pop when the head passes
for i, p in enumerate(pts[1:-1], start=1):
    f = 1 + int((i / (len(pts) - 1)) * n * 0.85)
    fl = K.sphere(p, 0.16, K.mat("Flash", K.hexc("#FFF2C0"), emit=25.0), scale=(1, 1, 0.25), seg=24)
    for ff, s in ((f - 2, 0.001), (f, 1.0), (f + 8, 0.001)):
        fl.scale = (s, s, s * 0.25); fl.keyframe_insert("scale", frame=ff)

# camera: low 3/4 view, dolly along the fiber with the pulse
cam, tgt = K.camera((-5.2, -3.6, 1.2), (-4.0, 0, 0), lens=32)
K.key_loc(cam, 1, (-5.6, -3.4, 1.4)); K.key_loc(tgt, 1, (-4.2, 0, 0))
K.key_loc(cam, n, (3.4, -3.0, 0.9)); K.key_loc(tgt, n, (5.2, 0, 0))
cam.data.dof.use_dof = True; cam.data.dof.focus_object = head; cam.data.dof.aperture_fstop = 2.2
# floor reflection hint
K.box((0, 0, -1.6), (40, 40, 0.02), K.mat("Floor", K.hexc("#0A0E1C"), rough=0.25), bevel=0)
K.area("Top", (0, 0, 5), (0, 0, 0), 120, 6, K.hexc("#6FA8FF"))
K.ease_all()
still = os.environ.get("FF_STILL")
if still:
    sc.frame_set(int(still)); sc.render.filepath = out + "/still.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
