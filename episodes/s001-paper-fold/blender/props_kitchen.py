"""s001 kitchen set pieces for the shared paper stage (run by blender/templates/shot.py as the spec's "props").
Globals from shot.py: bpy, K, P, S, N, sc, HANDS (hand positions of the kids in this shot)."""
import math
from paper3d import cut, circ, rrect, limb, blob, wave_rect, leaf

# ---------------------------------------------------------------- back layers (furthest first)
cut(rrect(0, 2.2, 8, 5.2, 0.01), 2.9, "#F0D2A8", jitter=0, tilt=0)                       # wall card
for i in range(-8, 9):                                                                       # wallpaper stripes
    cut(rrect(i * 0.36, 2.2, 0.16, 5.0, 0.01), 2.86, "#E8C595", thick=0.003, jitter=0.001, tilt=0, core=False)
# window: deep night sky with layered clouds + moon + stars
WX, WZ, WW, WH = 0.62, 2.05, 1.25, 1.2
cut(rrect(WX, WZ, WW, WH, 0.05), 2.82, "#1E2A5E", tilt=0)
cut(blob(WX - 0.25, WZ - 0.45, 0.22, bumps=6, amp=0.25, seed=2, sx=1.6), 2.78, "#2E3D7A")
cut(blob(WX + 0.35, WZ - 0.5, 0.2, bumps=5, amp=0.25, seed=4, sx=1.8), 2.76, "#3A4A8C")
cut(circ(WX + 0.3, WZ + 0.28, 0.17), 2.74, "#FFF1C9")
cut(circ(WX + 0.25, WZ + 0.33, 0.035), 2.72, "#EBD9A8", thick=0.003)
cut(circ(WX + 0.36, WZ + 0.2, 0.025), 2.72, "#EBD9A8", thick=0.003)
for (x, z, r) in ((-0.42, 0.35, 0.022), (-0.15, 0.12, 0.016), (0.0, 0.45, 0.02), (-0.5, -0.05, 0.014), (0.48, -0.1, 0.015), (0.12, 0.3, 0.012)):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = math.pi / 2 + k * math.pi / 5
        pts.append((WX + x + rr * math.cos(a), WZ + z + rr * math.sin(a)))
    cut(pts, 2.72, "#FFF6DA", thick=0.004, jitter=0.0005)
# frame + mullions + sill
for (x, z, ww, hh) in ((WX, WZ + WH / 2, WW + 0.14, 0.09), (WX, WZ - WH / 2, WW + 0.14, 0.09), (WX - WW / 2, WZ, 0.09, WH + 0.1),
                       (WX + WW / 2, WZ, 0.09, WH + 0.1), (WX, WZ, 0.06, WH), (WX, WZ + 0.02, WW, 0.06)):
    cut(rrect(x, z, ww, hh, 0.02), 2.66, "#FFF8EC")
cut(rrect(WX, WZ - WH / 2 - 0.07, WW + 0.35, 0.08, 0.03), 2.6, "#FFF8EC")
# curtains (wavy cut paper) + tie-backs
cut(wave_rect(WX - WW / 2 - 0.28, WX - WW / 2 + 0.06, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.55, "#E35D55")
cut(wave_rect(WX + WW / 2 - 0.06, WX + WW / 2 + 0.28, WZ + WH / 2 + 0.12, WZ - WH / 2 - 0.25, waves=4, amp=0.03), 2.55, "#E35D55")
for x in (WX - WW / 2 - 0.11, WX + WW / 2 + 0.11):
    for k in range(3):
        cut(limb((x - 0.08 + k * 0.08, WZ + WH / 2 + 0.08), (x - 0.08 + k * 0.08, WZ - WH / 2 - 0.2), 0.012), 2.53, "#C84840", thick=0.003)
cut(rrect(WX, WZ + WH / 2 + 0.16, WW + 0.75, 0.05, 0.02), 2.5, "#8C5A36")                   # rod
# shelf, jars, clock, plant on the left wall
cut(rrect(-1.2, 2.05, 1.1, 0.07, 0.025), 2.6, "#C98B57")
cut(rrect(-1.2, 2.0, 1.1, 0.03, 0.01), 2.62, "#9C6638")
for (x, c, hh) in ((-1.55, "#E35D55", 0.3), (-1.25, "#5CC98A", 0.36), (-0.95, "#3B8FE0", 0.27)):
    cut(rrect(x, 2.085 + hh / 2, 0.2, hh, 0.06), 2.55, c)
    cut(rrect(x, 2.09 + hh, 0.23, 0.06, 0.02), 2.52, "#F7F1E3")
    cut(rrect(x - 0.04, 2.085 + hh * 0.55, 0.04, hh * 0.6, 0.02), 2.5, "#FFFFFF", thick=0.003, core=False)
cut(circ(-1.2, 2.85, 0.24), 2.6, "#FFFAF0")
cut(circ(-1.2, 2.85, 0.205), 2.57, "#F2E6CF", thick=0.004)
cut(limb((-1.2, 2.85), (-1.2, 3.0), 0.03), 2.54, "#2A2430", thick=0.004)
cut(limb((-1.2, 2.85), (-1.1, 2.8), 0.03), 2.54, "#2A2430", thick=0.004)
cut(circ(-1.2, 2.85, 0.025), 2.52, "#E35D55", thick=0.004)
# pendant lamp (hangs in the middle depth)
cut(limb((0, 4.0), (0, 2.95), 0.02), 1.5, "#2A2430", thick=0.005)
cut([(-0.42, 2.55), (0.42, 2.55), (0.14, 2.95), (-0.14, 2.95)], 1.5, "#F2B52A")
cut([(-0.42, 2.55), (0.42, 2.55), (0.38, 2.6), (-0.38, 2.6)], 1.47, "#D99A1E", thick=0.004)
cut(circ(0, 2.52, 0.08, a0=math.pi, a1=2 * math.pi, n=24), 1.52, "#FFF1C4")

# ---------------------------------------------------------------- floor + counter (back)
f = cut(rrect(0, 0, 9, 9, 0), -2.0, "#C68F5C", jitter=0, tilt=0); f.rotation_euler.x = math.radians(90); f.location.z = -0.02
cut(rrect(0, 0.9, 8, 0.12, 0.02), 2.4, "#B37A48", tilt=0)                                   # skirting / back counter


# the folded-paper sheet in Mia's raised hand (if she raises one)
if S.get("sheet") and "mia" in HANDS:
    hx, hz, hy = HANDS["mia"][1]
    sheet = cut(rrect(hx + 0.12, hz + 0.2, 0.27, 0.36, 0.01), hy - 0.03, "#FFFDF7", thick=0.003, tilt=0)
    sheet.rotation_euler.y = math.radians(-10)
    for i in range(1, 8):
        ln = cut(rrect(hx + 0.12, hz + 0.05 + i * 0.04, 0.22, 0.006, 0.002), hy - 0.034, "#9AB8E0", thick=0.001, jitter=0, tilt=0, core=False)
        ln.rotation_euler.y = math.radians(-10)

# ---------------------------------------------------------------- table (in front of the kids)
cut(rrect(0, 0.62, 3.0, 0.11, 0.04), 0.35, "#E2A86F")
cut(rrect(0, 0.56, 2.9, 0.05, 0.02), 0.33, "#C48650")
cut(rrect(0, 0.28, 2.7, 0.56, 0.05), 0.38, "#B97A46")
for i in range(4):
    cut(rrect(-0.9 + i * 0.6, 0.28, 0.012, 0.52, 0.004), 0.36, "#9E6436", thick=0.003, core=False)
# props on the table
cut(rrect(-1.05, 0.77, 0.17, 0.2, 0.04), 0.25, "#E35D55")
cut(circ(-0.94, 0.78, 0.055), 0.27, "#E35D55")
cut(circ(-0.94, 0.78, 0.03), 0.245, "#F0D2A8", thick=0.004)
cut(circ(1.05, 0.7, 0.2, n=28, a0=math.pi, a1=2 * math.pi), 0.22, "#E8EEF5")
cut(rrect(1.05, 0.68, 0.42, 0.03, 0.015), 0.2, "#CBD5E2", thick=0.004)
for (x, z, c) in ((0.97, 0.74, "#E6453C"), (1.12, 0.75, "#56B85A"), (1.04, 0.8, "#FFC233")):
    cut(circ(x, z, 0.07), 0.24, c)
cut(leaf(1.12, 0.81, 0.12, 0.05, 60), 0.235, "#3F9E5F", thick=0.004)

# ---------------------------------------------------------------- foreground plant (out of focus)
for i, (x, z, L, Wd, a) in enumerate(((-1.15, -0.1, 0.75, 0.26, 70), (-1.25, -0.1, 0.65, 0.22, 100), (-1.05, -0.1, 0.55, 0.2, 50),
                                       (1.2, -0.1, 0.7, 0.24, 105), (1.1, -0.1, 0.55, 0.2, 75))):
    cut(leaf(x, z, L, Wd, a), -0.55 - 0.03 * i, "#3F9E5F" if i % 2 else "#2E7D4A")

K.point("LampGlow", (0, 1.4, 2.45), 60, K.hexc("#FFD28A"), 0.15)
K.point("MoonGlow", (WX + 0.3, 2.6, WZ + 0.28), 8, K.hexc("#CFD8FF"), 0.1)


# the "she tries" shot: one sheet on the table halves fold by fold, getting thicker, then stalls
if S.get("fold_anim"):
    w, h, th = 0.9, 1.15, 0.004
    pieces = []
    for i in range(8):
        o = cut(rrect(0.35, 0.68 + h / 2, w, h, 0.012), 0.42, "#FFFDF7", thick=min(th * 3, 0.3), tilt=0, jitter=0.0015)
        o.location.y = 0.42 - min(th * 3, 0.3) / 2
        pieces.append(o)
        if i % 2 == 0:
            h /= 2
        else:
            w /= 2
        th *= 2
    starts = [1] + [int(N * (0.08 + 0.72 * i / 7)) for i in range(1, 8)] + [N + 1]
    for i, o in enumerate(pieces):
        keys = {1: i != 0, starts[i]: False}
        if i < 7:
            keys[starts[i + 1]] = True
        for f in sorted(keys):
            o.hide_render = keys[f]; o.keyframe_insert("hide_render", frame=f)
