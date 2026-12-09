"""s004 shots (1080x1920, vertical), drawn with the L003 paper/pixel kit. Each shot: fn(c, t, X)."""
import math, sys
from pathlib import Path
L3 = Path(__file__).resolve().parent.parent / "l003-only-chocolate"
if str(L3) not in sys.path: sys.path.insert(0, str(L3))
import art
from art import *
from comps import *
from scenes import Ctx
from shorts_scenes import vkitchen

SHOTS = {}


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def earth(c, cx, cy, R, hot=0.0, t=0.0):
    cpaper(c, cx, cy, R, "#5E9B3E", depth=16)                       # crust
    cpaper(c, cx, cy, R * .95, "#D9873B", depth=0, shadow=False)   # mantle
    cpaper(c, cx, cy, R * .55, "#F2B13E" if hot < .5 else "#FF8A2E", depth=0, shadow=False)
    cpaper(c, cx, cy, R * .2, "#FFE08A", depth=0, shadow=False, edge=False)
    for k in range(6):                                               # continents on the crust ring
        a = k * 1.05 + 0.3
        cpaper(c, cx + math.cos(a) * R * .975, cy + math.sin(a) * R * .975, R * .035, "#7BC46A", depth=0, shadow=False, edge=False)


def marble(c, x, y, r=26, color="#4FA3E0"):
    cpaper(c, x, y, r, color, depth=5)
    cpaper(c, x - r * .3, y - r * .3, r * .28, "#FFFFFF", depth=0, shadow=False, edge=False)


def arrow(c, x, y, ln, color, vertical=True, up=False):
    sgn = -1 if up else 1
    if ln < 8: return
    if vertical:
        c.drawLine(x, y, x, y + sgn * ln, P(color, "stroke", 14))
        c.drawPath(poly_path([(x - 24, y + sgn * ln), (x + 24, y + sgn * ln), (x, y + sgn * (ln + 36))]), P(color))
    else:
        c.drawLine(x, y, x + sgn * ln, y, P(color, "stroke", 14))
        c.drawPath(poly_path([(x + sgn * ln, y - 24), (x + sgn * ln, y + 24), (x + sgn * (ln + 36), y)]), P(color))


def sky_bg(c, X, c0="#2B2F6B", c1="#4B3F8F"):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P(c0, shader=vgrad(0, 0, 0, X.H, c0, c1)))
    for i in range(26):
        x = (i * 211) % X.W; y = (i * 337) % (X.H - 500)
        spark(c, x, y, .22 + (i % 3) * .08, rot=i * 20, a=int(120 + 80 * math.sin(i + 2)))


# ---------------------------------------------------------------- 1 hook: a marble through the paper Earth
@shot("open", ["hook"])
def open_(c, t, X):
    sky_bg(c, X)
    cx, cy, R = X.W / 2, 880, 420
    earth(c, cx, cy, R, t=t)
    rpaper(c, cx - 28, cy - R, 56, 2 * R, 10, "#3A2A24", depth=0, shadow=False)
    u = prog(t, 0.5, 3.2)
    y = cy - (R - 30) * math.cos(math.pi * u) if u > 0 else cy - R - 120 * (1 - eout(prog(t, 0, .5)))
    marble(c, cx, y)
    e = eback(prog(t, 0.0, 0.5), 2.0)
    text(c, "40", cx, 330, int(250 * (.6 + .4 * e)), "#FFE08A", shadow=8)
    text(c, "MINUTES", cx, 450, 90, "#FFFFFF", shadow=6)
    if u >= 1: label(c, "to the other side!", cx, 1500 - 60, 56, a=int(255 * eout(prog(t, 3.2, 3.5))))


# ---------------------------------------------------------------- 2 Mia + Leo, Grandma
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    # framed Grandma photo on the wall
    with T(c, 330, 380, 1.0, rot=-3):
        rpaper(c, -130, -150, 260, 300, 14, "#9E6B3F", depth=10)
        rpaper(c, -108, -128, 216, 256, 8, "#FFF1D6", depth=0, shadow=False)
        opaper(c, 0, -30, 62, 70, "#FFDCC0", depth=3)
        opaper(c, 0, -70, 70, 56, "#C9C5D6", depth=2)          # grey hair
        for ex in (-24, 24): cpaper(c, ex, -28, 9, "#2A2230", depth=0, shadow=False, edge=False)
        c.drawArc(skia.Rect.MakeLTRB(-22, -4, 22, 24), 20, 140, False, P("#7A2D2D", "stroke", 5))
        paper(c, rrect_path(-70, 40, 140, 70, 30), "#C77DB0", depth=3)
        text(c, "Grandma", 0, 170, 36, "#3B2616")
    # Mia (shovel up) and Leo (marble)
    jump = abs(wob(t, 1.2, 14)) if t > ma[0] else 0
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(160, 1), arm_r=(160, 1), bob=-jump, look=(0, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(120, 1) if t > la[0] else (20, 0), look=(-.3, -.2))
    if t > la[0] + .3:
        m_t = eback(prog(t, la[0] + .3, la[0] + .8), 2)
        marble(c, 790 + 170, 1480 - 640 * 0.0 - 520 - (1 - m_t) * -20, 30 * m_t + 1)
    label(c, "Dig to Grandma!", X.W / 2, 220, 64, a=int(255 * eout(prog(t, ma[0] + .2, ma[0] + .6))))


# ---------------------------------------------------------------- 3 the fall = a swing
@shot("fall", ["fall1", "fall2", "fall3"])
def fall(c, t, X):
    sky_bg(c, X, "#233A6B", "#3F5FA8")
    a1, a2, a3 = X.b["fall1"], X.b["fall2"], X.b["fall3"]
    cx, cy, R = X.W / 2, 840, 440
    earth(c, cx, cy, R)
    rpaper(c, cx - 28, cy - R, 56, 2 * R, 10, "#3A2A24", depth=0, shadow=False)
    t0, t1 = a1[0] + 0.5, a3[1] - 0.15
    u = prog(t, t0, t1)
    pos = -math.cos(math.pi * u)            # -1 top, 0 middle, +1 far side
    sp = abs(math.sin(math.pi * u))
    my = cy + pos * (R - 30)
    # trail of ghost marbles
    for k in range(1, 6):
        uk = max(0.0, u - k * .018)
        if u > 0 and u < 1: marble(c, cx, cy - (R - 30) * math.cos(math.pi * uk), 26 - k * 2.5, "#9CCBEE")
    marble(c, cx, my)
    # speed arrow beside the tunnel
    if 0 < u < 1:
        down = u < .5
        arrow(c, cx + 110, my - (60 if down else -60) * 0 + (-40 if down else 40) * 0, 40 + 180 * sp, "#E8503A", up=not down)
    # labels
    lab = "speeding up" if u < .45 else "fastest!" if u < .58 else "slowing down" if u < .97 else "stop!"
    if t > t0 - .1: label(c, lab, cx, 190, 64)
    # swing icon on the last beat
    s3 = eout(prog(t, a3[0], a3[0] + .5))
    if s3 > 0:
        with T(c, 190, 1450, 0.9 * s3):
            rpaper(c, -110, -330, 220, 20, 8, "#9E6B3F", depth=5)
            ang = math.sin(t * 3.2) * 0.5
            with T(c, 0, -310, 1.0, rot=ang):
                c.drawLine(-40, 0, -40, 250, P("#5B4037", "stroke", 6)); c.drawLine(40, 0, 40, 250, P("#5B4037", "stroke", 6))
                rpaper(c, -64, 245, 128, 22, 8, "#E8503A", depth=5)
        label(c, "like a swing", X.W / 2, 1420, 52, a=int(255 * s3))


# ---------------------------------------------------------------- 4 long tunnel vs short tunnel
@shot("race", ["twist1", "twist2", "twist3"])
def race(c, t, X):
    sky_bg(c, X, "#3B2F6B", "#6B4F9F")
    b1, b2, b3 = X.b["twist1"], X.b["twist2"], X.b["twist3"]
    cx, cy, R = X.W / 2, 900, 400
    earth(c, cx, cy, R)
    rpaper(c, cx - 22, cy - R, 44, 2 * R, 10, "#3A2A24", depth=0, shadow=False)         # long (diameter) tunnel
    yc = cy - 250; hw = math.sqrt(R * R - 250 * 250)
    rpaper(c, cx - hw, yc - 20, 2 * hw, 40, 10, "#3A2A24", depth=0, shadow=False)        # short chord tunnel
    r0, r1 = b1[0] + 1.2, b3[0] + 0.2
    u = prog(t, r0, r1)
    ph = -math.cos(math.pi * u)
    marble(c, cx, cy + ph * (R - 30), 26, "#4FA3E0")                                      # long tunnel marble (blue)
    marble(c, cx + ph * (hw - 30), yc, 26, "#E8503A")                                     # short tunnel marble (red)
    # clock on top
    with T(c, X.W / 2, 330, 1.0):
        cpaper(c, 0, 0, 120, "#FFF8EA", depth=10)
        for k in range(12):
            a = k * math.pi / 6; c.drawLine(math.cos(a) * 96, math.sin(a) * 96, math.cos(a) * 112, math.sin(a) * 112, P("#8A7A66", "stroke", 5))
        hand = u * 2 * math.pi * (40 / 60.0)
        c.drawLine(0, 0, 90 * math.sin(hand), -90 * math.cos(hand), P("#E8503A", "stroke", 10))
        cpaper(c, 0, 0, 12, "#2A2230", depth=0, shadow=False)
    text(c, "about 40 min", X.W / 2, 482, 62, "#FFE08A", shadow=6) if t > b1[0] + .2 else None
    if t > b2[0]:
        a = eout(prog(t, b2[0], b2[0] + .4)) * 255
        label(c, "short = gentle", cx + 250, yc - 85, 40, color="#FEE2E2", ink="#B91C1C", border="#DC2626", a=int(a))
        label(c, "long = steep", cx + 230, cy + 190, 40, color="#E0F2FE", ink="#0369A1", border="#0284C7", a=int(a))
    if u >= 1:
        e = eback(prog(t, r1, r1 + .4), 2)
        for k in range(6): spark(c, cx + math.cos(k * 1.05 + t * 2) * 330, 1500 - 130 + math.sin(k * 1.05 + t * 2) * 40, .7 * e, rot=t * 90)
        label(c, "same time!", X.W / 2, 1425, 64, color="#FEF3C7", ink="#B45309", border="#D97706", a=int(255 * e))


# ---------------------------------------------------------------- 5 real life: air + heat
@shot("real", ["real1"])
def real(c, t, X):
    sky_bg(c, X, "#3A2A5B", "#7A3A4B")
    cx, cy, R = X.W / 2, 900, 440
    hot = prog(t, 0.6, 1.4)
    earth(c, cx, cy, R, hot=hot)
    # the deepest hole ever: a tiny dent
    d = eout(prog(t, 1.4, 2.4))
    rpaper(c, cx - 8, cy - R, 16, 34 * d, 4, "#3A2A24", depth=0, shadow=False)
    drill = eout(prog(t, 1.4, 2.4))
    if d > 0:
        label(c, "deepest hole ever", cx + 20, cy - R - 78, 40, a=int(255 * d))
        c.drawLine(cx, cy - R - 40, cx, cy - R + 4, P("#FFFFFF", "stroke", 4))
    # hot core flames + label
    if hot > 0:
        for k in range(4):
            icon_flame(c, cx + (k - 1.5) * 70, cy + wob(t, 2.2, 8, k), .62 * hot, "#FF7A2E")
        label(c, "very hot!", cx, cy + 195, 52, color="#FEE2E2", ink="#B91C1C", border="#DC2626", a=int(255 * hot))
    # air puffs near the surface
    for k in range(5):
        px = 140 + k * 200; py = 270 + math.sin(t * 2 + k) * 14
        for j in range(3): cpaper(c, px + j * 34, py - (j % 2) * 16, 30 - j * 4, "#E7F1FF", depth=0, shadow=False, edge=False)
    label(c, "air + heat stop you", X.W / 2, 150, 54, a=int(255 * eout(prog(t, .2, .6))))


# ---------------------------------------------------------------- 6 ending: plane + cheese bread
def bread(c, x, y, s=1.0):
    with T(c, x, y, s):
        cpaper(c, 0, 0, 70, "#E9B45A", depth=8)
        for k in range(7):
            a = k * 0.9; cpaper(c, math.cos(a) * 34, math.sin(a) * 30, 9, "#FFE9A8", depth=0, shadow=False, edge=False)
        cpaper(c, -22, -24, 14, "#F6CF86", depth=0, shadow=False, edge=False)


@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    # paper plane crossing the window area
    u = prog(t, 0, X.dur)
    px = lerp(-200, X.W + 200, eio(u)); py = 620 - 90 * math.sin(u * 3.0)
    with T(c, px, py, 1.1, rot=-0.25):
        paper(c, poly_path([(-90, 0), (90, -20), (-20, 50)]), "#FFFFFF", depth=6)
        paper(c, poly_path([(-90, 0), (90, -20), (-10, -40)]), "#DCE9F7", depth=3)
    kid(c, 330, 1480, 1.65, "mia", "smile" if t < e1[0] else "big", arm_l=(40, .2), arm_r=(150, 1) if t > e1[0] else (20, 0), bob=wob(t, 1.4, 6), look=(.3, -.3))
    bu = eback(prog(t, e1[0] + .8, e1[0] + 1.4), 2)
    bread(c, 560, 1260 - 30 * (1 - bu) + wob(t, 1.5, 6), 1.1 * bu + .01)
    bread(c, 700, 1300 + wob(t, 1.5, 6, 1), .8 * bu + .01)
    lu = eout(prog(t, e2[0], e2[0] + .4))
    kid(c, 800, 1480, 1.5, "leo", "big" if lu > .1 else "smile", arm_l=(155, 1) if lu > .1 else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    label(c, "plane > tunnel", X.W / 2, 215, 56, color="#E0F2FE", ink="#0369A1", border="#0284C7", a=int(255 * eout(prog(t, e1[0], e1[0] + .4))))
