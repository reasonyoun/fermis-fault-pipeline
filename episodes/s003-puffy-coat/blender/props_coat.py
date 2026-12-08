"""s003 set pieces for the shared paper stage. S["scene"] picks one: bus | pockets | squash | bulbs | wet | twist | end.
Globals from shot.py: bpy, K, P, S, N, sc, HANDS."""
import math, random
from paper3d import cut, circ, rrect, limb, blob, wave_rect, leaf

SCENE = S.get("scene", "bus")
rnd = random.Random(7)


def snow(n=26, z0=0.4, z1=3.3, xr=2.2, depth=(0.2, 2.2)):
    for _ in range(n):
        cut(circ(rnd.uniform(-xr, xr), rnd.uniform(z0, z1), rnd.uniform(0.012, 0.03)), rnd.uniform(*depth), "#FFFFFF", thick=0.003, jitter=0.0005, tilt=0)


def hills(col1="#DCE8F3", col2="#C9D9EA"):
    cut(blob(-1.2, 0.9, 1.5, bumps=4, amp=0.08, sx=2.0, seed=3), 2.6, col2, tilt=0)
    cut(blob(1.3, 0.8, 1.6, bumps=4, amp=0.08, sx=2.0, seed=5), 2.5, col1, tilt=0)


def house(x, z, w, h, col, roof):
    cut(rrect(x, z + h / 2, w, h, 0.02), 2.45, col)
    cut([(x - w * 0.6, z + h), (x + w * 0.6, z + h), (x, z + h + w * 0.45)], 2.42, roof)
    cut(rrect(x, z + h * 0.55, w * 0.22, w * 0.22, 0.01), 2.4, "#FFD774", thick=0.003, core=False)


def coat(cx, cz, w, h, body, line, rows=4, puff=1.0, sleeves=True):
    """front view of a quilted coat: puff=1 fluffy tubes, puff<1 squashed flat"""
    cut(rrect(cx, cz, w, h, 0.06), 1.2, body)
    if sleeves:
        for sx in (-1, 1):
            cut(limb((cx + sx * w * 0.5, cz + h * 0.42), (cx + sx * w * 0.78, cz - h * 0.25), 0.16 * w * puff + 0.03), 1.22, body)
    rh = h / rows
    for i in range(rows):
        z = cz - h / 2 + rh * (i + 0.5)
        cut(rrect(cx, z, w * 0.96, rh * 0.86 * puff + 0.01, 0.05), 1.15, body if i % 2 else line, thick=0.01 * puff + 0.003, tilt=0)
    cut(rrect(cx, cz, 0.025, h, 0.01), 1.1, "#5A5A6E", thick=0.004, core=False)   # zipper


def arrows_heat(x0, x1, z, n, col="#FF5D4D", gap=0.18, size=0.05):
    for i in range(n):
        cut(circ(x0 + (x1 - x0) * i / max(1, n - 1), z + (0.03 if i % 2 else -0.03), size), 0.9, col, thick=0.004, tilt=0)


# ------------------------------------------------------------------ scenes
if SCENE == "bus":
    hills()
    for (x, w, h, c, r) in ((-1.5, 0.5, 0.45, "#F2C9A0", "#B65C4A"), (-0.7, 0.45, 0.35, "#CFE0D2", "#7A5A8A"), (1.5, 0.55, 0.5, "#EBD6A8", "#9C4F43")):
        house(x, 0.9, w, h, c, r)
    # bus stop pole + sign
    cut(limb((1.25, 0.35), (1.25, 2.1), 0.04), 1.9, "#5A5F72", thick=0.01)
    cut(circ(1.25, 2.15, 0.2), 1.85, "#2D7FD8")
    cut(rrect(1.25, 2.15, 0.22, 0.14, 0.03), 1.8, "#FFFFFF", thick=0.004)
    cut(circ(1.18, 2.07, 0.025), 1.78, "#2A2430", thick=0.003)
    cut(circ(1.32, 2.07, 0.025), 1.78, "#2A2430", thick=0.003)
    # bench + snow cap
    cut(rrect(-1.45, 0.62, 0.7, 0.08, 0.02), 1.7, "#B97A46")
    cut(rrect(-1.45, 0.5, 0.06, 0.2, 0.01), 1.7, "#7E5534")
    cut(rrect(-1.45, 0.69, 0.72, 0.04, 0.02), 1.68, "#FFFFFF", thick=0.004)
    # thermometer
    cut(rrect(-1.75, 1.8, 0.12, 0.7, 0.05), 1.5, "#FFFFFF")
    cut(rrect(-1.75, 1.62, 0.05, 0.28, 0.02), 1.45, "#3B8FE0", thick=0.004)
    cut(circ(-1.75, 1.4, 0.09), 1.5, "#3B8FE0")
    snow()
elif SCENE == "pockets":
    # cross-section of a coat: body | puffy layer of air pockets | cold outside
    cut(rrect(0, 1.6, 4.2, 3.0, 0.02), 2.4, "#CFE3F5", tilt=0)
    cut(rrect(-1.15, 1.6, 1.3, 3.0, 0.02), 2.3, "#FBD9BF", tilt=0)       # warm body side
    cut(rrect(1.3, 1.6, 1.3, 3.0, 0.02), 2.3, "#A9C8EA", tilt=0)         # cold outside
    for r in range(5):
        for c in range(3):
            cx, cz = -0.38 + c * 0.38, 0.55 + r * 0.46
            cut(circ(cx, cz, 0.19), 1.8, "#FFF6D5", thick=0.012)
            cut(circ(cx, cz, 0.12), 1.7, "#E7F3FF", thick=0.005, core=False)
    for i in range(7):
        cut(circ(-1.1 + (i % 2) * 0.2, 0.5 + i * 0.32, 0.05), 1.4, "#FF5D4D", thick=0.006, tilt=0)
    for i in range(3):   # a few heat dots that make it slowly through the pocket wall
        cut(circ(-0.55 + i * 0.35, 1.0 + i * 0.5, 0.04), 1.5, "#FF8A4D", thick=0.005, tilt=0)
elif SCENE == "squash":
    cut(rrect(0, 1.6, 4.2, 3.0, 0.02), 2.4, "#E9E2F3", tilt=0)
    coat(-0.75, 1.6, 1.0, 1.2, "#F46B6B", "#FF8F8F", rows=5, puff=1.0)
    coat(0.75, 1.15, 1.0, 0.3, "#F46B6B", "#FF8F8F", rows=5, puff=0.35, sleeves=False)
    arrows_heat(-1.2, -0.3, 2.45, 3)
    arrows_heat(0.3, 1.4, 1.65, 8, size=0.04)
elif SCENE == "bulbs":
    cut(rrect(0, 1.6, 4.2, 3.0, 0.02), 2.4, "#1E2440", tilt=0)
    def bulb(x, z, s=1.0):
        cut(circ(x, z, 0.16 * s), 1.4, "#FFE680", thick=0.01)
        cut(rrect(x, z - 0.2 * s, 0.1 * s, 0.1 * s, 0.01), 1.45, "#8A8A99", thick=0.006)
        cut(circ(x, z, 0.26 * s), 1.6, "#FFE680", thick=0.002, core=False)
    bulb(-0.95, 2.0, 1.3)
    for i in range(10):
        bulb(0.0 + (i % 5) * 0.3, 2.3 - (i // 5) * 0.45, 0.6)
    cut(rrect(-0.95, 1.1, 0.6, 0.06, 0.02), 1.5, "#FFFFFF")
    cut(rrect(0.6, 1.1, 1.5, 0.06, 0.02), 1.5, "#FFFFFF")
    K.point("BulbGlow", (0, 0.5, 2.0), 40, K.hexc("#FFE0A0"), 0.1)
elif SCENE == "wet":
    cut(rrect(0, 1.6, 4.2, 3.0, 0.02), 2.4, "#CFE0EE", tilt=0)
    coat(0, 1.5, 1.5, 1.7, "#4A78B8", "#5C8CCC", rows=5, puff=0.55)
    for i in range(16):   # raindrops
        x, z = rnd.uniform(-1.9, 1.9), rnd.uniform(0.3, 3.0)
        cut([(x, z + 0.1), (x - 0.03, z), (x + 0.03, z)], 1.0, "#3B8FE0", thick=0.004, tilt=0)
        cut(circ(x, z, 0.03), 1.0, "#3B8FE0", thick=0.004, tilt=0)
    arrows_heat(-0.6, 0.6, 2.7, 6, size=0.05)
elif SCENE == "twist":
    cut(rrect(0, 1.6, 4.2, 3.0, 0.02), 2.4, "#FBE3C4", tilt=0)
    K.point("HeaterGlow", (0, 0.4, 1.8), 55, K.hexc("#FFB070"), 0.12)
    for i in range(5):   # warm glow rings around Mia
        cut(circ(-0.45, 1.45, 0.5 + i * 0.22), 2.0 - i * 0.05, ["#FFE1C0", "#FFD3A6", "#FFC48C", "#FFB478", "#FFA464"][i], thick=0.004, tilt=0, core=False)
    cut(rrect(1.25, 0.95, 0.5, 0.5, 0.08), 1.0, "#3B8FE0")       # thermos
    cut(rrect(1.25, 1.3, 0.54, 0.1, 0.03), 0.98, "#2A6AB0")
elif SCENE == "end":
    hills()
    house(-1.4, 0.9, 0.55, 0.45, "#F2C9A0", "#B65C4A")
    house(1.5, 0.9, 0.55, 0.5, "#EBD6A8", "#9C4F43")
    snow(18)
    # one fluffy glove (Mia's) lent to Leo
    cut(rrect(0.05, 1.5, 0.3, 0.34, 0.1), 0.3, "#F46B6B")
    cut(limb((-0.05, 1.5), (0.1, 1.72), 0.06), 0.3, "#FF8F8F")
