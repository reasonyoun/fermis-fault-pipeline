"""L001 diorama shots. blender -b -P shots.py -- OUT W H FRAMES BLENDER_EEVEE <shot>
env FF_RANGE=a-b renders only those frames; FF_STILL=n renders one still. Rendered at 15 fps (shown on twos)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
import world as W
import ff3d as K
import paper as P
from paper3d import cut, circ, rrect
from paper import keyv
from world import Fleet, cam_track, tmap_from, box, text

import json
sys.path.insert(0, os.path.join(HERE, ".."))
import plan as PLAN
out, w, h, N, extra = K.args()
SHOT = extra[0] if extra else "hook"
_man = json.load(open(os.environ["FF_MANIFEST"])) if os.environ.get("FF_MANIFEST") else PLAN.build("estimate")
_me = next(s_ for s_ in _man["shots"] if s_["name"] == SHOT)
MARKS = _me["marks"]
N = _me["frames"]
sc = K.setup(out, w, h, N, samples=int(os.environ.get("FF_SAMPLES", "12")))
sc.render.fps = 15
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.eevee.light_threshold = 0.001
sc.eevee.use_gtao = False   # AO smudges on big flat paper; keep soft shadows only
sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.04; sc.eevee.bloom_threshold = 0.9

MIA_V = {"smile": dict(mood="smile", arm_l=40, arm_r=40), "grin": dict(mood="grin", arm_l=40, arm_r=40),
         "o": dict(mood="o", arm_l=40, arm_r=40), "happy": dict(mood="happy", arm_l=40, arm_r=40),
         "wave": dict(mood="grin", arm_l=40, arm_r=130)}
LEO_V = {"grin": dict(mood="grin", arm_l=20, arm_r=20), "o": dict(mood="o", arm_l=20, arm_r=20),
         "smile": dict(mood="smile", arm_l=20, arm_r=20), "happy": dict(mood="happy", arm_l=20, arm_r=20),
         "point": dict(mood="o", arm_l=20, arm_r=120)}


def fb(beat, p=0.0):
    """frame at fraction p of a beat (marks come from the real narration timing)"""
    a, b = MARKS[beat]
    return int(round(a + (b - a) * p))


def talk(rig, f0, f1, a="grin", b="o", every=4):
    f, o = f0, True
    while f < f1:
        rig.show(f, a if o else b); o = not o; f += every
    rig.show(f1, a)


def X(case, i, t):
    d = np.load(os.path.join(W.DATA, case + ".npz"))["X"]
    k = t / W.REC; i0 = int(min(d.shape[0] - 2, k)); a = k - i0
    return float(d[i0, i] * (1 - a) + d[i0 + 1, i] * a)


def finish():
    rng = os.environ.get("FF_RANGE")
    if rng:
        a, b = map(int, rng.split("-")); sc.frame_start, sc.frame_end = a, b
    still = os.environ.get("FF_STILL")
    if os.environ.get("FF_DEBUG"):
        sc.frame_set(int(still or 1))
        for o in bpy.data.objects:
            if o.name in ("car0", "car1", "Cam", "CamTarget"):
                print("DBG", o.name, tuple(round(v, 1) for v in o.matrix_world.translation))
    if still:
        sc.frame_set(int(still)); sc.render.filepath = f"{out}/{SHOT}_{still}.png"; bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


