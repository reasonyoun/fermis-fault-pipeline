"""s005 shots (1080x1920, vertical), L003 paper/pixel kit. Each shot: fn(c, t, X)."""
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


def night_bg(c, X, c0="#1E2556", c1="#3A3F86"):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P(c0, shader=vgrad(0, 0, 0, X.H, c0, c1)))
    for i in range(30):
        spark(c, (i * 211) % X.W, (i * 337) % (X.H - 600), .2 + (i % 3) * .08, rot=i * 20, a=int(110 + 90 * math.sin(i + 2)))


def house(c, x, y, s=1.0, lit=0.0, col="#E8C9A0"):
    with T(c, x, y, s):
        rpaper(c, -50, -50, 100, 80, 6, col, depth=6)
        paper(c, poly_path([(-66, -50), (66, -50), (0, -112)]), "#B5453A", depth=5)
        rpaper(c, -14, -6, 28, 36, 4, "#FFE08A" if lit > .5 else "#6B5A4A", depth=0, shadow=False)


def sleigh(c, x, y, s=1.0, rot=0.0):
    with T(c, x, y, s, rot=rot):
        paper(c, poly_path([(-90, 0), (90, 0), (70, 50), (-70, 50)]), "#C0392B", depth=6)
        rpaper(c, -100, 52, 200, 10, 5, "#E8C070", depth=2)
        cpaper(c, -20, -22, 26, "#FFFFFF", depth=3)             # Santa head blob
        paper(c, poly_path([(-44, -26), (4, -26), (-20, -70)]), "#C0392B", depth=2)   # hat


def cup(c, x, y, s=1.0, filled=False):
    with T(c, x, y, s):
        paper(c, poly_path([(-40, -70), (40, -70), (30, 40), (-30, 40)]), "#F4F0E6", depth=5)
        rpaper(c, -40, -30, 80, 22, 0, "#E8503A", depth=0, shadow=False)
        if filled: cpaper(c, 0, -76, 18, "#F2A13A", depth=3)


# ---------------------------------------------------------------- 1 hook: houses whizzing under the sleigh
@shot("open", ["hook"])
def open_(c, t, X):
    night_bg(c, X)
    rpaper(c, 0, 1150, X.W, 800, 0, "#2B3A6B", depth=0, shadow=False)
    sp = 1400
    for k in range(9):
        x = (k * 230 - (t * sp)) % (X.W + 460) - 230
        house(c, x, 1330, 1.6, lit=1.0 if (k + int(t * 12)) % 2 else 0.0)
    sleigh(c, X.W / 2, 820 + wob(t, 2, 10), 2.6, rot=-.05)
    e = eback(prog(t, 0.0, 0.5), 2.0)
    text(c, "800", X.W / 2, 330, int(260 * (.6 + .4 * e)), "#FFE08A", shadow=8)
    text(c, "HOMES / SECOND", X.W / 2, 450, 76, "#FFFFFF", shadow=6)


# ---------------------------------------------------------------- 2 kids: counting + candy
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    # Mia's list on the wall
    with T(c, 330, 420, 1.0, rot=-3):
        rpaper(c, -150, -170, 300, 340, 10, "#FFF8EA", depth=10)
        for k in range(6): c.drawLine(-110, -110 + k * 46, 110, -110 + k * 46, P("#8A7A66", "stroke", 5))
        text(c, "100,000,000", 0, -140, 40, "#C0392B")
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1), arm_r=(150, 1), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(0, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(120, 1) if t > la[0] else (20, 0), look=(-.3, -.2))
    if t > la[0] + .2:
        e = eback(prog(t, la[0] + .2, la[0] + .7), 2)
        for k in range(3): cup(c, 620 + k * 90, 1180, .55 * e + .01)
    label(c, "Candy in every cup!", X.W / 2, 150, 60, a=int(255 * eout(prog(t, la[0] + .2, la[0] + .6))))


# ---------------------------------------------------------------- 3 the cup test (try1, try2)
@shot("cups", ["try1", "try2"])
def cups(c, t, X):
    vkitchen(c, t, X, shelf=False)
    a1, a2 = X.b["try1"], X.b["try2"]
    n = 9
    t0, t1 = a1[0] + .3, a2[1] - .3
    u = prog(t, t0, t1)
    done = int(u * n)
    for k in range(n):
        cup(c, 130 + k * 100, 1100, .8, filled=k < done)
    kid(c, 540, 1500, 1.55, "leo", "big", arm_l=(20, 0), arm_r=(110 + 40 * math.sin(t * 14), 1), bob=wob(t, 6, 8), look=(.2, .2))
    cnt = min(3, int((t - t0) * 3)) if t > t0 else 0
    text(c, "3 / sec", X.W / 2, 380, 130, "#C0392B", shadow=0)
    label(c, "Leo's max", X.W / 2, 500, 54)
    if t > a2[0]:
        e = eout(prog(t, a2[0], a2[0] + .5))
        with T(c, X.W / 2 + 330, 760, e):
            for k in range(3): spark(c, k * 28 - 28, -k * 18, .5, rot=t * 80)
        label(c, "phew...", 800, 760, 48, a=int(255 * e))


# ---------------------------------------------------------------- 4 time zones: night band rolls west
@shot("zones", ["twist1", "twist2"])
def zones(c, t, X):
    night_bg(c, X, "#16204A", "#2E3E7A")
    b1, b2 = X.b["twist1"], X.b["twist2"]
    cx, cy, R = X.W / 2, 880, 440
    cpaper(c, cx, cy, R, "#3B7DB8", depth=14)
    for k, (dx, dy, r) in enumerate([(-170, -150, 130), (150, -90, 150), (-60, 150, 120), (210, 170, 90)]):
        cpaper(c, cx + dx, cy + dy, r, "#7BC46A", depth=0, shadow=False, edge=False)
    # night band (dark half) sliding west (left)
    u = prog(t, b1[0], b2[1])
    bx = cx + R * .8 - u * R * 1.6
    c.save(); c.clipPath(circle_path(cx, cy, R))
    rpaper(c, bx - R * .7, cy - R, R * 1.4, 2 * R, 0, "#0B1030", depth=0, shadow=False)
    c.restore()
    cpaper(c, bx, cy, 30, "#C0392B", depth=4)           # sleigh rides the night edge
    text(c, "35 hours", X.W / 2, 330, 120, "#FFE08A", shadow=8) if t > b1[0] + .3 else None
    label(c, "night rolls west", X.W / 2, 1480, 60, a=int(255 * eout(prog(t, b2[0], b2[0] + .4))))


# ---------------------------------------------------------------- 5 still crazy: speed bars
@shot("speed", ["calc1", "calc2"])
def speed(c, t, X):
    night_bg(c, X, "#2B1E56", "#5A3A86")
    c1, c2 = X.b["calc1"], X.b["calc2"]
    e1 = eout(prog(t, c1[0] + .2, c1[0] + 1.6))
    text(c, "800", X.W / 2, 300, 200, "#FFE08A", shadow=8)
    label(c, "homes every second", X.W / 2, 420, 56)
    # blink: ~120 houses in one blink
    for k in range(18):
        house(c, 90 + (k % 9) * 112, 640 + (k // 9) * 120, .5, lit=1.0 if (k + int(t * 10)) % 2 else 0.0)
    label(c, "~120 homes in one blink", X.W / 2, 910, 44, a=int(255 * e1))
    # bars: ISS vs sleigh
    e2 = eout(prog(t, c2[0] + .1, c2[0] + 1.4))
    rpaper(c, 120, 1180, 80, 40, 6, "#9CCBEE", depth=4)
    label(c, "space station", 420, 1200, 44)
    rpaper(c, 120, 1330, 80 + 800 * e2, 40, 6, "#E8503A", depth=4)
    sleigh(c, 140 + 800 * e2, 1300, .7 if e2 > 0 else .01)
    label(c, "sleigh: 100x faster", X.W / 2, 1480, 56, a=int(255 * e2))


# ---------------------------------------------------------------- 6 ending: star cookies
def star_cookie(c, x, y, s=1.0):
    with T(c, x, y, s):
        pts = []
        for k in range(10):
            r = 60 if k % 2 == 0 else 28; a = -math.pi / 2 + k * math.pi / 5
            pts.append((math.cos(a) * r, math.sin(a) * r))
        paper(c, poly_path(pts), "#E9B45A", depth=6)
        cpaper(c, 0, 4, 8, "#7A4A2A", depth=0, shadow=False, edge=False)


@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 330, 1480, 1.65, "mia", "smile" if t < e1[0] else "big", arm_l=(40, .2), arm_r=(150, 1) if t > e1[0] else (20, 0), bob=wob(t, 1.4, 6), look=(.3, -.3))
    bu = eback(prog(t, e1[0] + 1.6, e1[0] + 2.3), 2)
    for k, (x, y) in enumerate([(560, 1400), (640, 1440), (590, 1330)]):
        star_cookie(c, x, y + wob(t, 1.5, 5, k), (1.0 - .15 * k) * bu + .01)
    lu = eout(prog(t, e2[0], e2[0] + .4))
    kid(c, 800, 1480, 1.5, "leo", "big" if lu > .1 else "smile", arm_l=(155, 1) if lu > .1 else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    label(c, "Grandma's star cookies", X.W / 2, 150, 56, a=int(255 * eout(prog(t, e1[0] + 1.0, e1[0] + 1.5))))
