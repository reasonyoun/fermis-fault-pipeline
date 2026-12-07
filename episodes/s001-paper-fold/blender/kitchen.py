"""s001 kitchen scenes in 3D: bet | stuck | ending.
Run: blender -b -P kitchen.py -- OUT W H FRAMES ENGINE SCENE
All timing is in fractions of the beat, so a new narration length just stretches the action."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "blender"))
import bpy
import ff3d as K

out, w, h, N, extra = K.args()
SCENE = extra[0] if extra else "bet"
STILL = len(extra) > 1 and extra[1] == "still"
sc = K.setup(out, w, h, N, samples=16)
F = lambda x: max(1, int(round(1 + x * (N - 1))))   # fraction of beat -> frame
set_ = K.kitchen()
TZ = set_["table_z"]

mia = K.Kid("Mia", K.YELLOW, K.SKIN[0], K.HAIR_DARK, "bob", 1.0, loc=(-0.5, -0.95, 0), rot_z=math.radians(-12))
leo = K.Kid("Leo", K.SKY, K.SKIN[2], K.HAIR_BLACK, "curly", 1.15, loc=(0.55, -0.85, 0), rot_z=math.radians(14))
for k in (mia, leo):
    k.key_mouth(1, 1.0); k.key_head(1); k.key_arm(1, "l", 8); k.key_arm(1, "r", 8)


def blinks(k, fracs):
    for f in fracs:
        k.key_blink(F(f))


def held_sheet(kid, side="r"):
    """A sheet in the kid's hand, facing the camera."""
    piv = kid.arm_r if side == "r" else kid.arm_l
    sx = 1 if side == "r" else -1
    s = K.sheet((0, 0, 0), size=(0.21, 0.30), name="HeldSheet")
    s.parent = piv
    s.location = (sx * 0.07 * kid.s, -0.06, -0.42 * kid.s)
    s.rotation_euler = (math.radians(90), 0, 0)
    return s


if SCENE == "bet":
    # Mia lifts the sheet and makes the bet; Leo laughs; both look at us: "Who's right?"
    held_sheet(mia, "r")
    mia.key_arm(F(0.02), "r", 8); mia.key_arm(F(0.10), "r", 150); mia.key_arm(F(0.45), "r", 140)
    mia.key_bounce(F(0.10), 0.07)
    K.talk(mia, F(0.04), F(0.40))
    mia.key_head(F(0.04), tilt=0, turn=0); mia.key_head(F(0.12), tilt=-8, turn=-25); mia.key_head(F(0.42), tilt=-6, turn=-25)
    leo.key_head(F(0.04), turn=20); leo.key_head(F(0.40), turn=20, nod=0)
    # laugh: head back, shake, hands to belly
    leo.key_head(F(0.47), nod=-22, turn=15); leo.key_head(F(0.53), nod=-14, turn=10); leo.key_head(F(0.58), nod=-22, turn=15)
    leo.key_arm(F(0.44), "l", 8); leo.key_arm(F(0.49), "l", 35); leo.key_arm(F(0.44), "r", 8); leo.key_arm(F(0.49), "r", 35)
    leo.key_bounce(F(0.46), 0.05, 6); leo.key_bounce(F(0.53), 0.05, 6)
    leo.key_mouth(F(0.45), 1.0); leo.key_mouth(F(0.47), 3.0); leo.key_mouth(F(0.60), 3.0); leo.key_mouth(F(0.64), 1.0)
    # both face camera for the question
    for k in (mia, leo):
        k.key_head(F(0.68), nod=0, turn=0, tilt=6 if k is mia else -6)
        k.key_head(F(0.95), nod=0, turn=0, tilt=10 if k is mia else -10)
    leo.key_arm(F(0.66), "l", 8); leo.key_arm(F(0.66), "r", 8)
    blinks(mia, [0.3, 0.75]); blinks(leo, [0.2, 0.8])
    cam, tgt = K.camera((0.15, -3.9, 1.2), (0.0, -0.7, 0.95), lens=26)
    K.key_loc(cam, 1, (0.15, -3.9, 1.2)); K.key_loc(cam, N, (0.0, -3.2, 1.12))
    K.key_loc(tgt, 1, (0.0, -0.6, 1.0)); K.key_loc(tgt, N, (0.0, -0.7, 1.0))

elif SCENE == "stuck":
    # Close on the table: the sheet folds in half again and again, then won't budge.
    t0 = 0.0004 * 2.5   # thickness exaggerated 2.5x so the doubling reads on screen
    sheet = K.sheet((0, -0.45, TZ), size=(0.30, 0.21), thick=t0, name="FoldSheet")
    sheet.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -t0 / 2)))  # pivot at the bottom face
    sheet.location = (-0.05, -0.45, TZ)
    folds = [0.06, 0.15, 0.24, 0.33, 0.43, 0.52]          # "easy, easy, harder..." (6 folds land)
    sx, sy, sz = 1.0, 1.0, 1.0
    sheet.scale = (1, 1, 1); sheet.keyframe_insert("scale", frame=1)
    sheet.rotation_euler = (0, 0, 0); sheet.keyframe_insert("rotation_euler", frame=1)
    for i, f in enumerate(folds):
        if i % 2 == 0:
            sx /= 2
        else:
            sy /= 2
        sz *= 2
        sheet.scale = sheet.scale; sheet.keyframe_insert("scale", frame=F(f))
        sheet.location.z = TZ; sheet.keyframe_insert("location", index=2, frame=F(f))
        sheet.location.z = TZ + 0.04; sheet.keyframe_insert("location", index=2, frame=F(f) + 4)
        sheet.scale = (sx, sy, sz); sheet.keyframe_insert("scale", frame=F(f) + 6)
        sheet.location.z = TZ; sheet.keyframe_insert("location", index=2, frame=F(f) + 9)
        sheet.rotation_euler = (0, 0, math.radians(18 * (1 if i % 2 else -1))); sheet.keyframe_insert("rotation_euler", frame=F(f) + 6)
    # the 7th fold fails: squeeze, wobble, spring back
    for j, f in enumerate([0.60, 0.63, 0.66, 0.69]):
        sheet.scale = (sx * (0.92 if j % 2 == 0 else 1.0), sy, sz * (1.04 if j % 2 == 0 else 1.0))
        sheet.keyframe_insert("scale", frame=F(f))
    # Mia strains at the table, Leo watches with a grin
    mia.root.location = (-0.1, 0.05, 0); mia.root.rotation_euler = (0, 0, math.radians(-5))   # behind the table
    leo.root.location = (0.95, 0.2, 0); leo.root.rotation_euler = (0, 0, math.radians(30))
    for f in folds:
        mia.key_arm(F(f) - 3, "l", 25); mia.key_arm(F(f) + 3, "l", 55); mia.key_arm(F(f) + 8, "l", 25)
        mia.key_arm(F(f) - 3, "r", 25); mia.key_arm(F(f) + 3, "r", 55); mia.key_arm(F(f) + 8, "r", 25)
    for j, f in enumerate([0.58, 0.61, 0.64, 0.67]):
        mia.body.scale = (1.06, 1.06, 0.9) if j % 2 == 0 else (1, 1, 1); mia.body.keyframe_insert("scale", frame=F(f))
        mia.key_arm(F(f), "l", 70 if j % 2 == 0 else 45); mia.key_arm(F(f), "r", 70 if j % 2 == 0 else 45)
    mia.key_head(F(0.05), nod=25); mia.key_head(F(0.70), nod=25); mia.key_head(F(0.78), nod=0, turn=-20, tilt=-10)
    mia.key_mouth(F(0.58), 1.0); mia.key_mouth(F(0.60), 0.4); mia.key_mouth(F(0.70), 0.4); mia.key_mouth(F(0.75), 1.6)
    leo.key_head(F(0.05), turn=-30, nod=15); leo.key_head(F(0.72), turn=-30, nod=15); leo.key_head(F(0.8), turn=-10, nod=0, tilt=12)
    blinks(leo, [0.25, 0.6]); blinks(mia, [0.85])
    cam, tgt = K.camera((-0.05, -1.55, 1.25), (-0.05, -0.45, TZ + 0.03), lens=55)
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = sheet; cam.data.dof.aperture_fstop = 2.2
    K.key_loc(cam, 1, (0.05, -1.6, 1.28)); K.key_loc(cam, F(0.70), (-0.1, -1.15, 1.08)); K.key_loc(cam, N, (-0.15, -1.25, 1.12))

elif SCENE == "ending":
    # Leo celebrates; Mia shrugs, then lifts a finger: a new bet. Both look at us.
    leo.key_arm(F(0.02), "l", 8); leo.key_arm(F(0.12), "l", 160); leo.key_arm(F(0.12), "r", 160); leo.key_arm(F(0.02), "r", 8)
    leo.key_arm(F(0.40), "l", 150); leo.key_arm(F(0.40), "r", 150); leo.key_arm(F(0.50), "l", 10); leo.key_arm(F(0.50), "r", 10)
    leo.key_bounce(F(0.10), 0.1); leo.key_bounce(F(0.25), 0.08)
    K.talk(leo, F(0.08), F(0.28))
    mia.key_head(F(0.05), nod=12, tilt=8, turn=-15); mia.key_head(F(0.40), nod=12, tilt=8, turn=-15)
    mia.key_arm(F(0.30), "l", 8); mia.key_arm(F(0.36), "l", 40); mia.key_arm(F(0.46), "l", 8)   # shrug
    mia.key_arm(F(0.30), "r", 8); mia.key_arm(F(0.36), "r", 40)
    mia.key_arm(F(0.50), "r", 40); mia.key_arm(F(0.58), "r", 165)                                 # finger up: new idea
    mia.key_head(F(0.55), nod=-6, tilt=-6, turn=0); mia.key_bounce(F(0.56), 0.1)
    K.talk(mia, F(0.55), F(0.80))
    leo.key_head(F(0.55), turn=-25, tilt=10); leo.key_head(F(0.85), turn=0, tilt=-8)
    mia.key_head(F(0.9), turn=0, tilt=8)
    blinks(mia, [0.2, 0.7]); blinks(leo, [0.45, 0.9])
    cam, tgt = K.camera((0.0, -3.2, 1.15), (0.0, -0.8, 0.95), lens=26)
    K.key_loc(cam, 1, (0.0, -3.2, 1.15)); K.key_loc(cam, N, (-0.1, -3.8, 1.2))

K.ease_all()
if STILL:
    for fr in (F(0.1), F(0.5), F(0.9)):
        sc.frame_set(fr); sc.render.filepath = f"{out}/{SCENE}_{fr:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
