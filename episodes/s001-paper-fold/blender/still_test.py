import sys, os
sys.path.insert(0, "/home/user/ffp/blender")
import ff3d as K, bpy, math
out, w, h, fr, extra = K.args()
sc = K.setup(out, w, h, 1, samples=16)
k = K.kitchen()
mia = K.Kid("Mia", K.YELLOW, K.SKIN[0], K.HAIR_DARK, "bob", 1.0, loc=(-0.55, -0.85, 0), rot_z=math.radians(-12))
leo = K.Kid("Leo", K.SKY, K.SKIN[2], K.HAIR_BLACK, "curly", 1.15, loc=(0.6, -0.8, 0), rot_z=math.radians(14))
s = K.sheet((-0.25, -0.2, 0.77))
cam, tgt = K.camera((0.0, -4.6, 1.25), (0.0, -0.3, 1.05), lens=32, dof_obj=None)
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 3.9; cam.data.dof.aperture_fstop = 2.8
shots = {"wide": ((0.0, -3.6, 1.15), (0.0, -0.4, 0.95), 30), "mia": ((-0.45, -2.4, 1.1), (-0.55, -0.85, 1.0), 45),
         "leo": ((0.5, -2.4, 1.25), (0.6, -0.8, 1.15), 45)}
for n, (l, t, lens) in shots.items():
    cam.location = l; tgt.location = t; cam.data.lens = lens
    cam.data.dof.focus_distance = (cam.location - bpy.data.objects["CamTarget"].location).length
    sc.render.filepath = f"{out}/{n}.png"
    bpy.ops.render.render(write_still=True)
