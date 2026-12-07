"""Final Fermi's Fault kids (chosen 2026-12-07): anime-style Japanese kids in cut paper.
mia = school look (sailor blouse, red randoseru, twin tails); leo = adventure look (sky-blue jacket, goggles).
Use: anime_kid.build("mia", x, y, s, mood="smile|grin|o|happy", arm_l=25, arm_r=35) -> hand positions.
Older look-dev options live in char_options.py."""
import math
import paper3d as P
from paper3d import circ, rrect, limb, leaf

INK = "#1C1A22"; WHITE = "#FFFFFF"; CHEEK = "#F59C93"; MOUTH = "#5A1E22"
YEL, YEL_D = "#FFC93C", "#E8A82A"
BLU, BLU_D = "#6EC1F0", "#3E95CF"


def cut(pts, y, color, **kw):
    kw.setdefault("tilt", 0.0)          # face layers must not tilt into each other
    return P.cut(pts, y, color, **kw)


def oval(cx, cz, rx, rz, n=36):
    return circ(cx, cz, rx, n=n, rz=rz)


def anime_eye(cx, cz, R, iris, L, base, wink=False):
    w, h = R * 0.2, R * 0.27
    cut(circ(cx, cz, w, rz=h, n=30), L(base), WHITE, thick=0.004)
    cut(circ(cx, cz - h * 0.12, w * 0.82, rz=h * 0.82, n=30), L(base + 0.4), iris, thick=0.004)
    cut(circ(cx, cz - h * 0.25, w * 0.55, rz=h * 0.48, n=24), L(base + 0.7), "#2A1E2A", thick=0.003)
    cut(circ(cx, cz - h * 0.45, w * 0.5, rz=h * 0.22, n=20, a0=math.pi, a1=2 * math.pi), L(base + 0.75), _lighter(iris), thick=0.002)
    cut(circ(cx - w * 0.3, cz + h * 0.2, w * 0.3, rz=w * 0.36), L(base + 1.0), WHITE, thick=0.002)
    cut(circ(cx + w * 0.35, cz - h * 0.35, w * 0.13), L(base + 1.0), WHITE, thick=0.002)
    # thick upper lash line with a flick at the outer corner
    side = 1 if cx > 0 and False else 0
    top = circ(cx, cz, w * 1.12, rz=h * 1.1, n=24, a0=0.2, a1=math.pi - 0.2)
    lash = top + [(x, z - h * 0.16) for x, z in top[::-1]]
    cut(lash, L(base + 1.1), "#1A1420", thick=0.004)


def _lighter(c):
    r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
    return "#%02X%02X%02X" % tuple(min(255, int(v * 0.5 + 128)) for v in (r, g, b))


def face_AN(cx, hz, R, who, L, mood="smile"):
    skin = "#FBE1CC" if who == "mia" else "#F5D2B4"
    pts = circ(cx, hz, R, n=48, sx=1.0)
    pts = [(x, z if z > hz - R * 0.3 else z - (R - abs(x - cx)) * 0.12) for x, z in pts]   # soft pointed chin
    cut(pts, L(3.0), skin)
    ey = hz - R * 0.12
    iris = "#B5652B" if who == "mia" else "#2E5E9E"
    for x in (-0.38, 0.38):
        if mood == "happy":
            cut(circ(cx + x * R, ey - R * 0.05, R * 0.17, n=16, a0=0.2, a1=math.pi - 0.2, rz=R * 0.14) +
                circ(cx + x * R, ey - R * 0.05, R * 0.12, n=16, a0=math.pi - 0.2, a1=0.2, rz=R * 0.09), L(3.6), "#1A1420", thick=0.004)
        else:
            anime_eye(cx + x * R, ey, R, iris, L, 3.6)
        cut(oval(cx + x * R * 1.45, ey - R * 0.33, R * 0.15, R * 0.06), L(3.3), CHEEK, thick=0.002)
        by = R * (0.46 if mood == "o" else 0.36)
        cut(limb((cx + x * R - R * 0.13, ey + by), (cx + x * R + R * 0.13, ey + by + R * 0.02), R * 0.035), L(4.9), "#2A2030", thick=0.002)
    cut(limb((cx + R * 0.01, ey - R * 0.27), (cx - R * 0.02, ey - R * 0.32), R * 0.025), L(3.4), "#E3A88A", thick=0.002)   # tiny nose
    if mood == "o":
        cut(circ(cx, ey - R * 0.47, R * 0.08, rz=R * 0.1, n=20), L(3.6), MOUTH, thick=0.004)
    elif mood in ("grin", "happy"):
        cut(circ(cx, ey - R * 0.44, R * 0.17, n=24, a0=math.pi, a1=2 * math.pi, rz=R * 0.15), L(3.6), MOUTH, thick=0.004)
        cut(circ(cx, ey - R * 0.53, R * 0.08, n=16, a0=math.pi * 1.1, a1=math.pi * 1.9, rz=R * 0.04), L(3.9), "#E8707A", thick=0.002)
    else:
        cut(circ(cx, ey - R * 0.45, R * 0.08, n=16, a0=math.pi, a1=2 * math.pi, rz=R * 0.07), L(3.6), MOUTH, thick=0.004)


def bangs(cx, top_z, R, spikes, L, k, color):
    """Anime fringe: pointed locks hanging from the hairline. spikes = list of (x_rel, length_rel, lean_rel)."""
    for (xr, lr, lean) in spikes:
        x = cx + xr * R
        cut([(x - R * 0.2, top_z), (x + R * 0.2, top_z), (x + lean * R, top_z - lr * R)], L(k), color)


def hair_AN(cx, hz, R, who, L, style):
    H = "#2A2236" ; HI = "#3E3A5E"
    if who == "mia":
        if style == "bun":
            cut(circ(cx, hz + R * 1.15, R * 0.36), L(2.0), H)
            for k in range(5):
                a = k * 2 * math.pi / 5
                cut(circ(cx + R * 0.42 + R * 0.12 * math.cos(a), hz + R * 1.1 + R * 0.12 * math.sin(a), R * 0.1), L(1.6), "#F58FA8", thick=0.004)
            cut(circ(cx + R * 0.42, hz + R * 1.1, R * 0.06), L(1.4), "#FFE08A", thick=0.003)
        else:   # twin tails with red ties
            for x in (-1, 1):
                tail = [(cx + x * R * 0.85, hz + R * 0.6), (cx + x * R * 1.45, hz + R * 0.2), (cx + x * R * 1.6, hz - R * 0.6),
                        (cx + x * R * 1.4, hz - R * 1.3), (cx + x * R * 1.2, hz - R * 0.7), (cx + x * R * 1.05, hz + R * 0.15)]
                cut(tail, L(1.9), H)
                cut(circ(cx + x * R * 1.0, hz + R * 0.55, R * 0.12), L(2.6), "#E8475A")
        cut(circ(cx, hz + R * 0.12, R * 1.12, n=40), L(2.4), H)                      # back of head
        for x in (-1, 1):                                                              # long side locks
            cut([(cx + x * R * 1.06, hz + R * 0.4), (cx + x * R * 0.84, hz + R * 0.3), (cx + x * R * 0.98, hz - R * 0.75)], L(3.7), H)
        cut(circ(cx, hz + R * 0.12, R * 1.1, a0=0.35, a1=math.pi - 0.35, n=30) + [(cx - R * 0.9, hz + R * 0.55), (cx + R * 0.9, hz + R * 0.55)][::-1], L(3.6), H)
        bangs(cx, hz + R * 0.62, R, [(-0.6, 0.38, -0.75), (-0.25, 0.48, -0.32), (0.1, 0.42, 0.05), (0.42, 0.46, 0.5), (0.7, 0.35, 0.85)], L, 3.65, H)
    else:   # Ren: spiky shonen crop
        crown = []
        n = 9
        for k in range(n + 1):
            a = math.pi * (0.05 + 0.9 * k / n)
            r = R * (1.18 if k % 2 == 0 else 1.45)
            crown.append((cx + r * math.cos(a) * (0.95 if k % 2 else 1.0), hz + R * 0.1 + r * math.sin(a)))
        crown = [(cx + R * 1.08, hz - R * 0.05)] + crown + [(cx - R * 1.08, hz - R * 0.05)]
        cut(crown, L(2.4), H)
        cut(circ(cx, hz + R * 0.1, R * 1.1, a0=0.3, a1=math.pi - 0.3, n=30) + [(cx - R * 0.95, hz + R * 0.5), (cx + R * 0.95, hz + R * 0.5)][::-1], L(3.6), H)
        bangs(cx, hz + R * 0.6, R, [(-0.65, 0.5, -0.85), (-0.3, 0.68, -0.45), (0.05, 0.55, -0.1), (0.38, 0.62, 0.25), (0.7, 0.45, 0.9)], L, 3.65, H)
        for x in (-1, 1):
            cut([(cx + x * R * 1.0, hz + R * 0.35), (cx + x * R * 0.78, hz + R * 0.3), (cx + x * R * 0.95, hz - R * 0.35)], L(3.7), H)
    # glossy highlight band ("angel ring")
    cut(circ(cx - R * 0.15, hz + R * 1.0, R * 0.38, rz=R * 0.05, n=24), L(3.75), HI, thick=0.002)


def kid_J(cx, s, who, variant, mood=None, y=0.0, arm_l=25, arm_r=None):
    d = 0.014 * s
    L = lambda k: y - k * d
    hands = []
    main, dark = (YEL, YEL_D) if who == "mia" else (BLU, BLU_D)
    R = 0.29 * s; hz = 0.6 * s + R * 0.98
    # ---- behind the body
    if variant == "school":
        bag = "#D93A3A" if who == "mia" else "#2A2A33"
        cut(rrect(cx, 0.43 * s, 0.4 * s, 0.34 * s, 0.07 * s), L(-1.2), bag)                 # randoseru peeking out
        cut(rrect(cx, 0.6 * s, 0.42 * s, 0.06 * s, 0.03 * s), L(-1.4), bag)
    if variant == "festival" and who == "mia":
        for x in (-1, 1):                                                                       # obi bow wings
            cut([(cx, 0.4 * s), (cx + x * 0.3 * s, 0.5 * s), (cx + x * 0.3 * s, 0.3 * s)], L(-1.2), "#E8475A")
    # ---- legs
    for x in (-0.07, 0.07):
        leg = "#F7D7BC" if who == "mia" else "#F0C8A4"
        cut(limb((cx + x * s, 0.07 * s), (cx + x * s, 0.24 * s), 0.07 * s), L(0), leg)
        if variant == "festival":   # geta sandals
            cut(rrect(cx + x * s, 0.035 * s, 0.13 * s, 0.03 * s, 0.01 * s), L(1), "#C9905A")
            cut(rrect(cx + x * s, 0.012 * s, 0.11 * s, 0.025 * s, 0.005 * s), L(1.2), "#8A5A33")
        else:
            cut(rrect(cx + x * s + 0.015 * s, 0.045 * s, 0.13 * s, 0.07 * s, 0.035 * s), L(1), "#F7F4EC")
            cut(rrect(cx + x * s + 0.015 * s, 0.018 * s, 0.135 * s, 0.022 * s, 0.01 * s), L(1.3), "#E05A47" if who == "mia" else "#3E95CF")
    # ---- arms
    for side in (-1, 1):
        ang = arm_l if side < 0 else (arm_r if arm_r is not None else (35 if who == "mia" else 20))
        if variant == "festival" and who == "leo" and side > 0:
            ang = 120
        a = math.radians(ang); sx, sz = cx + side * 0.15 * s, 0.5 * s
        ex, ez = sx + side * math.sin(a) * 0.22 * s, sz - math.cos(a) * 0.22 * s
        k = 0.5 if ang < 90 else 4.0
        cut(limb((sx, sz), (ex, ez), 0.08 * s), L(k), main)
        cut(circ(ex, ez, 0.045 * s), L(k + 0.5), "#F7D7BC" if who == "mia" else "#F0C8A4")
        hands.append((ex, ez, L(k + 0.5)))
        if variant == "festival" and who == "leo" and side > 0:      # uchiwa fan
            cut(limb((ex, ez), (ex + 0.02 * s, ez + 0.16 * s), 0.02 * s), L(k + 0.3), "#C9905A", thick=0.004)
            cut(circ(ex + 0.03 * s, ez + 0.25 * s, 0.11 * s), L(k + 0.2), "#FFFFFF")
            cut(circ(ex + 0.03 * s, ez + 0.25 * s, 0.07 * s), L(k + 0.1), "#E8475A", thick=0.004)
        if variant == "school":
            cut(limb((sx - side * 0.04 * s, 0.6 * s), (sx - side * 0.02 * s, 0.3 * s), 0.035 * s), L(2.0), "#D93A3A" if who == "mia" else "#2A2A33", thick=0.005)
    # ---- body
    if variant == "school":
        if who == "mia":
            cut(rrect(cx, 0.48 * s, 0.32 * s, 0.22 * s, 0.05 * s), L(1.2), "#FBFAF5")                    # sailor blouse
            cut([(cx - 0.17 * s, 0.6 * s), (cx + 0.17 * s, 0.6 * s), (cx + 0.1 * s, 0.52 * s), (cx, 0.44 * s), (cx - 0.1 * s, 0.52 * s)], L(1.8), "#2F3B6B")
            cut([(cx - 0.06 * s, 0.47 * s), (cx + 0.06 * s, 0.47 * s), (cx, 0.36 * s)], L(2.3), main)            # yellow scarf
            cut([(cx - 0.21 * s, 0.2 * s), (cx + 0.21 * s, 0.2 * s), (cx + 0.15 * s, 0.4 * s), (cx - 0.15 * s, 0.4 * s)], L(1.4), "#2F3B6B")  # pleated skirt
            for k in range(5):
                x = cx - 0.14 * s + k * 0.07 * s
                cut(limb((x, 0.38 * s), (x * 1.0 + (x - cx) * 0.25, 0.22 * s), 0.006 * s), L(1.8), "#232C52", thick=0.002)
        else:
            cut(rrect(cx, 0.45 * s, 0.32 * s, 0.3 * s, 0.05 * s), L(1.2), main)
            cut(rrect(cx, 0.27 * s, 0.32 * s, 0.12 * s, 0.03 * s), L(1.4), "#2F3B6B")
        cut(rrect(cx + 0.08 * s, 0.5 * s, 0.07 * s, 0.035 * s, 0.01 * s), L(2.2), WHITE, thick=0.003)            # name tag
        cut(rrect(cx + 0.08 * s, 0.5 * s, 0.05 * s, 0.006 * s, 0.002 * s), L(2.5), "#D93A3A", thick=0.002)
    elif variant == "adventure":
        if who == "mia":   # yellow hooded raincoat
            cut([(cx - 0.21 * s, 0.18 * s), (cx + 0.21 * s, 0.18 * s), (cx + 0.15 * s, 0.6 * s), (cx - 0.15 * s, 0.6 * s)], L(1.2), main)
            for k in range(3):
                cut(circ(cx, 0.28 * s + k * 0.1 * s, 0.018 * s), L(1.8), "#2F3B6B", thick=0.003)
            cut(rrect(cx - 0.12 * s, 0.3 * s, 0.08 * s, 0.07 * s, 0.02 * s), L(1.7), dark)
        else:              # sky-blue jacket, zip, navy shorts
            cut(rrect(cx, 0.46 * s, 0.34 * s, 0.3 * s, 0.05 * s), L(1.2), main)
            cut(limb((cx, 0.6 * s), (cx, 0.32 * s), 0.012 * s), L(1.8), "#F7F4EC", thick=0.003)
            cut(rrect(cx, 0.27 * s, 0.33 * s, 0.12 * s, 0.03 * s), L(1.4), "#2F3B6B")
            cut(rrect(cx + 0.1 * s, 0.5 * s, 0.06 * s, 0.06 * s, 0.015 * s), L(1.8), "#FFC93C", thick=0.004)
    else:   # festival: yukata (Mio) / jinbei (Ren), wrap collar
        if who == "mia":
            cut([(cx - 0.19 * s, 0.17 * s), (cx + 0.19 * s, 0.17 * s), (cx + 0.16 * s, 0.6 * s), (cx - 0.16 * s, 0.6 * s)], L(1.2), main)
            for (x, z) in ((-0.1, 0.25), (0.08, 0.32), (-0.05, 0.48), (0.1, 0.52), (0.0, 0.22)):
                cut(circ(cx + x * s, z * s, 0.025 * s), L(1.7), "#FFFFFF", thick=0.003)
            cut(rrect(cx, 0.41 * s, 0.33 * s, 0.07 * s, 0.01 * s), L(2.0), "#E8475A")                       # obi
        else:
            cut(rrect(cx, 0.46 * s, 0.33 * s, 0.28 * s, 0.05 * s), L(1.2), main)
            cut(rrect(cx, 0.27 * s, 0.33 * s, 0.12 * s, 0.03 * s), L(1.4), BLU_D)
            for k in range(4):
                cut(limb((cx - 0.15 * s, 0.36 * s + k * 0.05 * s), (cx + 0.15 * s, 0.36 * s + k * 0.05 * s), 0.006 * s), L(1.7), "#5AA8DC", thick=0.002)
        cut(limb((cx - 0.09 * s, 0.6 * s), (cx + 0.05 * s, 0.4 * s), 0.03 * s), L(2.2), WHITE, thick=0.004)      # left-over-right collar
        cut(limb((cx + 0.09 * s, 0.6 * s), (cx + 0.0 * s, 0.47 * s), 0.03 * s), L(2.1), WHITE, thick=0.004)
    # ---- head
    hair_AN(cx, hz, R, who, L, "bun" if (variant == "festival") else "tails")
    face_AN(cx, hz, R, who, L, mood or ("grin" if who == "leo" else "smile"))
    if variant == "adventure" and who == "leo":     # goggles pushed up on the forehead
        cut(rrect(cx, hz + R * 0.72, R * 2.2, R * 0.1, R * 0.04), L(5.5), "#3A3A44")
        for x in (-0.35, 0.35):
            cut(circ(cx + x * R, hz + R * 0.75, R * 0.24), L(5.8), "#F2B33D")
            cut(circ(cx + x * R, hz + R * 0.75, R * 0.17), L(6.1), "#9FD8F5")
            cut(circ(cx + x * R - R * 0.05, hz + R * 0.8, R * 0.05), L(6.3), WHITE, thick=0.002)
    if variant == "adventure" and who == "mia":     # big headphones
        cut(circ(cx, hz + R * 0.2, R * 1.22, a0=0.15, a1=math.pi - 0.15, n=30, rz=R * 1.25) + circ(cx, hz + R * 0.2, R * 1.1, a0=math.pi - 0.15, a1=0.15, n=30, rz=R * 1.13), L(5.4), "#E8475A")
        for x in (-1, 1):
            cut(rrect(cx + x * R * 1.12, hz + R * 0.05, R * 0.28, R * 0.48, R * 0.12), L(5.6), "#FFD23C")
    return hands


OUTFIT = {"mia": "school", "leo": "adventure"}


def build(who, x, y=0.0, s=1.0, mood=None, arm_l=25, arm_r=None, outfit=None):
    return kid_J(x, s, who, outfit or OUTFIT[who], mood, y=y, arm_l=arm_l, arm_r=arm_r)
