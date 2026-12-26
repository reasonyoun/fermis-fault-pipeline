"""s007 shots (1080x1920, vertical), L003 paper/pixel kit. Each shot: fn(c, t, X). Topic: snow melt / roof load."""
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


def space_bg(c, X, c0="#10163A", c1="#2A2F6E"):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P(c0, shader=vgrad(0, 0, 0, X.H, c0, c1)))
    for i in range(34):
        spark(c, (i * 211) % X.W, (i * 337) % (X.H - 400), .2 + (i % 3) * .08, rot=i * 20, a=int(100 + 90 * math.sin(i + 2)))


def sun(c, x, y, r=120, t=0.0):
    for k in range(12):
        a = k * math.pi / 6 + t * .3
        c.drawLine(x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15, x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5, P("#FFC233", "stroke", 10))
    cpaper(c, x, y, r, "#FFD84A", depth=8)
    cpaper(c, x - r * .25, y - r * .25, r * .45, "#FFF0A0", depth=0, shadow=False, edge=False)


def globe(c, x, y, R, tilt_deg, light_from_left=True, north_mark=True):
    """Paper globe whose axis leans by tilt_deg (clockwise). Equator line + continents + pole pin."""
    with T(c, x, y, 1.0, rot=tilt_deg):
        cpaper(c, 0, 0, R, "#3B7DB8", depth=14)
        for dx, dy, r in ((-.35, -.35, .30), (.25, -.15, .28), (-.1, .45, .24), (.4, .4, .14)):
            cpaper(c, dx * R, dy * R, r * R, "#7BC46A", depth=0, shadow=False, edge=False)
        c.drawLine(-R, 0, R, 0, P("#FFFFFF", "stroke", 5, a=160))          # equator
        c.drawLine(0, -R * 1.25, 0, R * 1.25, P("#E8503A", "stroke", 8))   # axis
        cpaper(c, 0, -R * 1.25, 16, "#FFFFFF", depth=2)
        c.save(); c.clipPath(circle_path(0, 0, R))
        if light_from_left:
            pass
        c.restore()


def beam(c, x0, y0, x1, y1, x2, y2, a=90):
    c.drawPath(poly_path([(x0, y0), (x1, y1), (x2, y2)]), P("#FFF1A8", a=a))


def torch(c, x, y, s=1.0, rot=0.0):
    with T(c, x, y, s, rot=rot):
        rpaper(c, -70, -26, 110, 52, 10, "#5B6BB5", depth=6)
        rpaper(c, 34, -36, 34, 72, 8, "#FFD84A", depth=4)
        rpaper(c, -40, -26, 20, 52, 0, "#3D4A8C", depth=0, shadow=False)


def mug(c, x, y, s=1.0, steam_t=None):
    with T(c, x, y, s):
        rpaper(c, -45, -60, 90, 90, 14, "#E8503A", depth=7)
        c.drawOval(skia.Rect.MakeLTRB(75, -42, 115, 6), P("#E8503A", "stroke", 10))
        rpaper(c, -37, -56, 74, 16, 6, "#6B3F22", depth=0, shadow=False)
        if steam_t is not None:
            for k in range(3):
                yy = -90 - ((steam_t * 40 + k * 22) % 60)
                c.drawLine(-22 + k * 22, yy, -22 + k * 22 + 6, yy - 24, P("#FFFFFF", "stroke", 6, a=int(190 - ((steam_t * 40 + k * 22) % 60) * 2.6)))



def snowflake(c, x, y, s=1.0, rot=0.0, a=255):
    with T(c, x, y, s, rot=rot):
        for k in range(3):
            ang = k * math.pi / 3
            c.drawLine(-math.cos(ang) * 30, -math.sin(ang) * 30, math.cos(ang) * 30, math.sin(ang) * 30, P("#FFFFFF", "stroke", 6, a=a))


def snow_cup(c, x, y, fill, s=1.0, melt=0.0):
    """Paper cup 150 wide x 200 tall. fill = 0..1 of cup height; snow (white heap) shrinks as melt -> 1, water (blue) fills the bottom."""
    with T(c, x, y, s):
        h = 200
        snow_h = h * fill * (1 - melt)
        wat_h = h * fill * 0.1 * melt + h * fill * 0.0
        rpaper(c, -75, -h, 150, h, 14, "#FFF8EA", depth=8)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-70, -h + 6, 70, -4))
        if wat_h > 0: c.drawRect(skia.Rect.MakeLTRB(-70, -wat_h, 70, 0), P("#6FC3F0"))
        if snow_h > 0:
            c.drawRect(skia.Rect.MakeLTRB(-70, -wat_h - snow_h, 70, -wat_h), P("#FFFFFF"))
            for k in range(7): cpaper(c, -55 + k * 18, -wat_h - snow_h, 16, "#FFFFFF", depth=0, shadow=False, edge=False)
        c.restore()
        c.drawLine(-75, -h * .1, 75, -h * .1, P("#E8503A", "stroke", 6))


def snow_car(c, x, y, s=1.0, col="#E8503A"):
    with T(c, x, y, s):
        rpaper(c, -90, -40, 180, 40, 10, col, depth=6)
        rpaper(c, -50, -78, 100, 40, 12, col, depth=4)
        rpaper(c, -40, -70, 36, 28, 4, "#BFE6F7", depth=0, shadow=False); rpaper(c, 4, -70, 36, 28, 4, "#BFE6F7", depth=0, shadow=False)
        cpaper(c, -50, 0, 18, "#22252E", depth=3); cpaper(c, 50, 0, 18, "#22252E", depth=3)


def snow_house(c, x, y, s=1.0, snow=1.0, bend=0.0):
    with T(c, x, y, s):
        rpaper(c, -190, -190, 380, 190, 6, "#E8C9A0", depth=8)
        rpaper(c, -50, -110, 100, 110, 4, "#8A5A34", depth=0, shadow=False)
        rpaper(c, -160, -150, 70, 60, 4, "#BFE6F7", depth=0, shadow=False); rpaper(c, 90, -150, 70, 60, 4, "#BFE6F7", depth=0, shadow=False)
        roof = [(-230, -190), (230, -190 + bend), (0, -340 + bend * 1.6)]
        paper(c, poly_path(roof), "#B5453A", depth=8)
        if snow > 0:
            th = 90 * snow
            paper(c, poly_path([(-206, -202), (206, -202 + bend), (0, -332 + bend * 1.6 - th * .1), (0, -332 + bend * 1.6 - th), (-206 + 12, -202 - th * .6)]), "#FFFFFF", depth=0, shadow=False)


def snowman(c, x, y, s=1.0, bob=0.0):
    with T(c, x, y + bob, s):
        cpaper(c, 0, -90, 110, "#FFFFFF", depth=8); cpaper(c, 0, -250, 80, "#FFFFFF", depth=8); cpaper(c, 0, -360, 56, "#FFFFFF", depth=8)
        for k in range(3): cpaper(c, 0, -110 + k * 4 - 70 + k * 40, 8, "#22252E", depth=0, shadow=False, edge=False)
        cpaper(c, -18, -372, 6, "#22252E", depth=0, shadow=False, edge=False); cpaper(c, 18, -372, 6, "#22252E", depth=0, shadow=False, edge=False)
        paper(c, poly_path([(0, -360), (60, -352), (0, -346)]), "#F28A1E", depth=2)


def fall_snow(c, t, X, n=18, y0=0, y1=None):
    y1 = y1 or X.H
    for k in range(n):
        x = (k * 173 + math.sin(t * 1.3 + k) * 30) % X.W
        y = y0 + ((k * 97 + t * 160) % (y1 - y0))
        snowflake(c, x, y, .5 + (k % 3) * .15, rot=k * 25 + t * 40, a=190)


# ---------------------------------------------------------------- 1 hook: 30 -> 3 bars
@shot("open", ["hook"])
def open_(c, t, X):
    space_bg(c, X, "#25306E", "#4A5EA8")
    fall_snow(c, t, X, 24)
    u = eio(prog(t, 0.5, 1.5))
    base = 1500
    # snow column (30) shrinks into water column (3)
    rpaper(c, 120, base - 900, 280, 900, 10, "#FFFFFF", depth=10)
    rpaper(c, 680, base - 90, 280, 90, 10, "#6FC3F0", depth=10)
    text(c, "30 cm", 260, base - 940, 90, "#FFFFFF", shadow=6)
    text(c, "snow", 260, base + 90, 64, "#FFE08A", shadow=4)
    text(c, "3 cm", 820, base - 130, 90, "#BFE6F7", shadow=6)
    text(c, "water", 820, base + 90, 64, "#FFE08A", shadow=4)
    ax = eout(prog(t, 0.2, 0.9))
    text(c, "melts to", 540, 1000, 70, "#FFFFFF", shadow=6, a=int(255 * ax))
    c.drawLine(440, 1060, 640, 1060, P("#FFE08A", "stroke", 10, a=int(255 * ax)))


# ---------------------------------------------------------------- 2 kids
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    fall_snow(c, t, X, 12, 120, 760)
    with T(c, 790, 480, 1.0, rot=4):
        rpaper(c, -140, -100, 280, 200, 8, "#FFFFFF", depth=10)
        rpaper(c, -126, -86, 252, 100, 4, "#7FD0F0", depth=0, shadow=False)
        rpaper(c, -126, 14, 252, 72, 4, "#F2D58A", depth=0, shadow=False)
        cpaper(c, 70, -42, 22, "#FFD84A", depth=0, shadow=False, edge=False)
        text(c, "BRAZIL", 0, 62, 34, "#22252E")
    label(c, "never seen snow!", 330, 330, 56, a=int(255 * eout(prog(t, ma[0] + .8, ma[0] + 1.4))))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(130, 1) if t > la[0] else (20, 0), look=(-.3, -.2))
    if t > la[0] + .1:
        k = eout(prog(t, la[0] + .1, la[0] + .7))
        snow_cup(c, 620, 1130, 1.0, .9 * k + .05)


# ---------------------------------------------------------------- 3 melt in the kitchen cup
@shot("melt", ["try1", "try2"])
def melt(c, t, X):
    vkitchen(c, t, X, shelf=False)
    a1, a2 = X.b["try1"], X.b["try2"]
    m = eio(prog(t, a1[0] + .2, a2[0] + .9))
    snow_cup(c, 540, 1000, 1.0, 2.6, melt=m)
    # drips + warm lines
    for k in range(3):
        yy = 1010 + ((t * 120 + k * 60) % 200)
        if m > .05 and m < .98: drop(c, 330 + k * 210, yy, .7, color="#6FC3F0", a=200)
    for k in range(3):
        c.drawLine(280 + k * 260, 380 - ((t * 50 + k * 30) % 60), 300 + k * 260, 330 - ((t * 50 + k * 30) % 60), P("#E8503A", "stroke", 8, a=140))
    label(c, "warm kitchen", 540, 260, 58, a=int(255 * eout(prog(t, a1[0], a1[0] + .5))))
    if m > .6:
        label(c, "red line = a tenth", 540, 1180 + 0, 54, a=int(255 * eout(prog(t, a2[0] + .2, a2[0] + .8))))
    kid(c, 230, 1720, 1.0, "leo", "big", arm_l=(20, 0), arm_r=(100, 1), look=(.4, -.3))


# ---------------------------------------------------------------- 4 mostly air + deep snow thin puddle
@shot("air", ["calc1", "calc2"])
def air(c, t, X):
    space_bg(c, X, "#1B2A5C", "#3B5AA0")
    c1, c2 = X.b["calc1"], X.b["calc2"]
    # 10x10-ish: 10 cells, 1 ice
    e = eout(prog(t, c1[0], c1[0] + .7))
    text(c, "zoom in", X.W / 2, 240, 70, "#FFE08A", shadow=6, a=int(255 * e))
    gx, gy, sq = 140, 330, 160
    rpaper(c, gx - 20, gy - 20, 5 * sq + 40, 2 * sq + 40, 14, "#BFE6F7", depth=10)
    for i in range(10):
        r_, q = divmod(i, 5)
        u = eout(prog(t, c1[0] + .3 + i * .08, c1[0] + .6 + i * .08))
        col = "#FFFFFF" if i == 4 else "#DDEFFA"
        with T(c, gx + q * sq + sq / 2, gy + r_ * sq + sq / 2, u + .01):
            c.drawRect(skia.Rect.MakeXYWH(-sq / 2 + 4, -sq / 2 + 4, sq - 8, sq - 8), P(col))
            if i == 4: snowflake(c, 0, 0, 1.8, a=255)
    label(c, "9 air + 1 ice", X.W / 2, 800, 60, a=int(255 * eout(prog(t, c1[0] + 1.0, c1[0] + 1.6))))
    # deep snow -> thin puddle
    k = eio(prog(t, c2[0], c2[0] + 1.2))
    base = 1560
    th = 520 - 450 * k
    rpaper(c, 150, base - th, 330, th, 10, "#FFFFFF" if k < .98 else "#6FC3F0", depth=8)
    rpaper(c, 600, base - 70, 330, 70, 10, "#6FC3F0", depth=8)
    text(c, "deep snow", 315, base + 70, 54, "#FFFFFF", shadow=4); text(c, "thin puddle", 765, base + 70, 54, "#BFE6F7", shadow=4)


# ---------------------------------------------------------------- 5 roof weight
@shot("roof", ["twist1", "twist2"])
def roof(c, t, X):
    space_bg(c, X, "#2A3A78", "#6A7FC0")
    t1, t2 = X.b["twist1"], X.b["twist2"]
    fall_snow(c, t, X, 16, 0, 1000)
    u = eout(prog(t, t1[0], t1[0] + .8))
    snow_house(c, 540, 1620, 1.6, snow=u)
    if t > t2[0]:
        for k in range(3):
            v = eback(prog(t, t2[0] + .3 + k * .5, t2[0] + .8 + k * .5), 2)
            snow_car(c, 220 + k * 320, 1000, 1.6 * (v + .01), col=("#E8503A", "#3B7DB8", "#7BC46A")[k])
        label(c, "melted snow = about 3 tonnes", X.W / 2, 560, 56, a=int(255 * eout(prog(t, t2[0], t2[0] + .6))))
    label(c, "100 m² roof", X.W / 2, 1800, 54, a=int(255 * u))


# ---------------------------------------------------------------- 6 wet snow doubles
@shot("wet", ["real"])
def wet(c, t, X):
    space_bg(c, X, "#2A3A78", "#6A7FC0")
    k = eio(prog(t, 0.2, 1.6))
    snow_house(c, 540, 1600, 1.6, snow=1.0 + .6 * k, bend=26 * k)
    text(c, "wet snow", X.W / 2, 330, 120, "#FFE08A", shadow=8)
    text(c, "= 2x heavier", X.W / 2, 480, 100, "#FFFFFF", shadow=8, a=int(255 * eout(prog(t, 0.8, 1.5))))
    for q in range(4):
        yy = 760 + q * 60
        c.drawLine(300 + q * 160, yy - 120 + k * 80, 300 + q * 160, yy + k * 80, P("#E8503A", "stroke", 10, a=int(220 * k)))


# ---------------------------------------------------------------- 7 ending: snowman cloud
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    fall_snow(c, t, X, 10, 100, 700)
    snowman(c, 540, 1150, 1.0, bob=wob(t, 1.3, 6))
    kid(c, 200, 1560, 1.3, "mia", "smile" if t < e2[0] else "big", arm_l=(20, 0), arm_r=(150, 1) if t > e2[0] + .8 else (20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "big", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e2[0] + .5:
        with T(c, 540, 330, eout(prog(t, e2[0] + .5, e2[0] + 1.1)) + .01, rot=-3):
            rpaper(c, -190, -110, 380, 220, 8, "#FFFFFF", depth=10)
            snowman(c, 0, 80, .28)
            text(c, "photo!", 0, 100, 44, "#22252E")
