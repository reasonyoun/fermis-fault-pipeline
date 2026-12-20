"""s006 shots (1080x1920, vertical), L003 paper/pixel kit. Each shot: fn(c, t, X). Topic: Earth tilt / seasons."""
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


# ---------------------------------------------------------------- 1 hook: tilted globe, 23 degrees
@shot("open", ["hook"])
def open_(c, t, X):
    space_bg(c, X)
    sun(c, 120, 220, 80, t)
    u = eback(prog(t, 0.0, 0.8), 1.6)
    globe(c, X.W / 2 + 120, 1010, 330, 23.4 * u)
    # axis reference (vertical) + angle arc
    c.drawLine(X.W / 2 + 120, 560, X.W / 2 + 120, 700, P("#FFFFFF", "stroke", 6, a=120))
    e = eback(prog(t, 0.1, 0.7), 2.0)
    text(c, "23°", X.W / 2, 330, int(300 * (.6 + .4 * e)), "#FFE08A", shadow=8)
    label(c, "= why winter exists", X.W / 2, 470, 66, a=int(255 * eout(prog(t, 0.9, 1.6))))
    for k in range(6):
        x = (k * 190 + t * 60) % X.W; y = 1500 + (k * 71 + t * 150) % 300
        spark(c, x, y, .35, rot=k * 40 + t * 90, color="#FFFFFF", a=160)


# ---------------------------------------------------------------- 2 kids: shortest day + Brazil beach
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    # wall calendar: shortest day
    with T(c, 300, 450, 1.0, rot=-3):
        rpaper(c, -150, -170, 300, 340, 10, "#FFF8EA", depth=10)
        rpaper(c, -150, -170, 300, 70, 10, "#E8503A", depth=0, shadow=False)
        text(c, "DEC 21", 0, -110, 52, "#FFFFFF")
        text(c, "shortest", 0, -10, 52, "#22252E"); text(c, "day!", 0, 50, 70, "#C0392B")
    # beach postcard from Grandma
    with T(c, 790, 520, 1.0, rot=4):
        rpaper(c, -140, -100, 280, 200, 8, "#FFFFFF", depth=10)
        rpaper(c, -126, -86, 252, 100, 4, "#7FD0F0", depth=0, shadow=False)
        rpaper(c, -126, 14, 252, 72, 4, "#F2D58A", depth=0, shadow=False)
        cpaper(c, 70, -42, 22, "#FFD84A", depth=0, shadow=False, edge=False)
        text(c, "BRAZIL", 0, 62, 34, "#22252E")
    a = eout(prog(t, ma[0] + 1.0, ma[0] + 1.6))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(130, 1) if t > la[0] else (20, 0), look=(-.3, -.2))
    if t > la[0] + .1:
        torch(c, 640, 1130, .9, rot=-25)


# ---------------------------------------------------------------- 3 flashlight on grid card: 4 squares vs 8
@shot("flash", ["try1", "try2"])
def flash(c, t, X):
    vkitchen(c, t, X, shelf=False)
    a1, a2 = X.b["try1"], X.b["try2"]
    sq = 100
    gx, gy = 540 - 3 * sq, 640                       # 6 x 6 grid card
    k = eio(prog(t, a2[0] + .1, a2[0] + 1.2))         # 0 = straight, 1 = tilted
    rpaper(c, gx - 30, gy - 30, 6 * sq + 60, 6 * sq + 60, 14, "#FFF8EA", depth=12)
    cols = 2 + int(round(2 * k)); rows = 2
    lit = "#FFE98A" if k < .5 else "#FFF3B8"
    for r_ in range(6):
        for q in range(6):
            on = q >= 2 and q < 2 + cols and r_ >= 2 and r_ < 2 + rows
            col_ = (lit if on else "#F0E4C8")
            c.drawRect(skia.Rect.MakeXYWH(gx + q * sq + 3, gy + r_ * sq + 3, sq - 6, sq - 6), P(col_))
    for i in range(7):
        c.drawLine(gx, gy + i * sq, gx + 6 * sq, gy + i * sq, P("#8A7A66", "stroke", 4))
        c.drawLine(gx + i * sq, gy, gx + i * sq, gy + 6 * sq, P("#8A7A66", "stroke", 4))
    # beam + torch from left
    tx, ty = 130, 960
    spread = 40 + 30 * k
    px0 = gx + 2 * sq; px1 = gx + (2 + cols) * sq
    beam(c, tx + 60, ty - 20, px0, gy + 2 * sq, px0, gy + 4 * sq, a=80)
    torch(c, tx, ty, 1.0, rot=-8)
    n = cols * rows
    label(c, "%d squares" % n, X.W / 2, 450, 76, a=255)
    if k > .6:
        text(c, "½ as bright", X.W / 2, 590, 76, "#C0392B", shadow=0, a=int(255 * eout(prog(t, a2[0] + 1.0, a2[0] + 1.6))))
    kid(c, 300, 1730, 1.15, "leo", "big", arm_l=(20, 0), arm_r=(100, 1), look=(.3, -.3))
    # card tilt hint: little angle label
    if k > .1:
        label(c, "tilted", 860, 1560, 52, a=int(255 * eout(k)))
    else:
        label(c, "straight on", 860, 1560, 52)


# ---------------------------------------------------------------- 4 December sun vs Brazil
@shot("seasons", ["twist1", "twist2"])
def seasons(c, t, X):
    space_bg(c, X, "#0C1235", "#262B66")
    b1, b2 = X.b["twist1"], X.b["twist2"]
    sun(c, 150, 900, 110, t)
    globe(c, 700, 960, 300, 23.4 + 0, True)
    # rays
    for k in range(5):
        yy = 760 + k * 100
        c.drawLine(280, 900 + (yy - 900) * .3, 450, yy, P("#FFF1A8", "stroke", 5, a=110))
    # North mark (winter) and Brazil mark (summer): positions on the tilted globe
    u1 = eout(prog(t, b1[0], b1[0] + .5)); u2 = eout(prog(t, b2[0], b2[0] + .5))
    ang = math.radians(23.4)
    def gp(px, py):  # point in globe coords -> screen
        return (700 + px * math.cos(ang) - py * math.sin(ang), 960 + px * math.sin(ang) + py * math.cos(ang))
    nx, ny = gp(0, -190); sx, sy = gp(0, 190)
    with T(c, nx, ny, u1 + .01):
        rpaper(c, -26, -24, 52, 44, 5, "#E8C9A0", depth=4); paper(c, poly_path([(-34, -24), (34, -24), (0, -58)]), "#B5453A", depth=3)
        for q in range(3): cpaper(c, -40 + q * 40, -80 - q * 10, 6, "#FFFFFF", depth=0, shadow=False, edge=False)
    with T(c, sx, sy, u2 + .01):
        cpaper(c, 0, 0, 30, "#FFD84A", depth=3)
        c.drawLine(-50, 40, 50, 40, P("#F2D58A", "stroke", 14))
    label(c, "Dec: low sun", 380, 380, 60, a=int(255 * u1))
    text(c, "½ light", 380, 520, 130, "#FFE08A", shadow=8, a=int(255 * u1))
    label(c, "Brazil: leaning IN = summer", X.W / 2, 1560, 56, a=int(255 * u2))


# ---------------------------------------------------------------- 5 no tilt: twelve identical days
@shot("notilt", ["calc1", "calc2"])
def notilt(c, t, X):
    space_bg(c, X, "#1B2A5C", "#3B5AA0")
    c1, c2 = X.b["calc1"], X.b["calc2"]
    e1 = eout(prog(t, c1[0], c1[0] + .8))
    globe(c, X.W / 2, 540, 190, 0.0)
    text(c, "no tilt", X.W / 2, 250, 90, "#FFE08A", shadow=6)
    names = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    for i, nm in enumerate(names):
        cx = 165 + (i % 4) * 250; cy = 1060 + (i // 4) * 210
        u = eout(prog(t, c1[0] + .2 + i * .09, c1[0] + .6 + i * .09))
        with T(c, cx, cy, .8 * u + .01):
            rpaper(c, -110, -100, 220, 200, 12, "#FFF8EA", depth=8)
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-100, -90, 100, 40))
            c.drawRect(skia.Rect.MakeLTRB(-100, -90, 100, 40), P("#9CCBEE"))
            cpaper(c, 0, 5, 36, "#FFD84A", depth=0, shadow=False, edge=False)     # sun half up
            c.restore()
            rpaper(c, -100, 40, 200, 12, 0, "#7BC46A", depth=0, shadow=False)
            text(c, nm, 0, 90, 40, "#22252E")
    label(c, "12 hours · every day", X.W / 2, 860, 56, a=int(255 * e1))
    if t > c2[0]:
        for k, s_ in enumerate(("no winter", "no summer", "no snow days")):
            u = eback(prog(t, c2[0] + k * .45, c2[0] + k * .45 + .4), 2)
            label(c, s_, X.W / 2, 1620 + k * 100, 60, a=int(255 * min(1, u * 2)), color="#FFE08A" if k == 2 else "#FFF6E0")


# ---------------------------------------------------------------- 6 Uranus on its side
@shot("uranus", ["real"])
def uranus(c, t, X):
    space_bg(c, X, "#0C1235", "#1F2A66")
    sun(c, 140, 900, 100, t)
    with T(c, 720, 960, 1.0, rot=98 * eout(prog(t, 0.0, 0.8)) - 8):
        cpaper(c, 0, 0, 280, "#7FD6D6", depth=14)
        for r_ in (60, 150, 230):
            c.drawLine(-math.sqrt(280 ** 2 - r_ ** 2), r_, math.sqrt(280 ** 2 - r_ ** 2), r_, P("#B8F0F0", "stroke", 6, a=140))
            c.drawLine(-math.sqrt(280 ** 2 - r_ ** 2), -r_, math.sqrt(280 ** 2 - r_ ** 2), -r_, P("#B8F0F0", "stroke", 6, a=140))
        c.drawLine(0, -360, 0, 360, P("#E8503A", "stroke", 8))
    e = eback(prog(t, 0.6, 1.4), 2.0)
    text(c, "42", X.W / 2, 330, int(300 * (.6 + .4 * e)), "#FFE08A", shadow=8)
    text(c, "YEARS OF DAYLIGHT", X.W / 2, 430, 72, "#FFFFFF", shadow=6)
    label(c, "Uranus: tilted 98°", X.W / 2, 1560, 58, a=int(255 * eout(prog(t, 1.2, 1.8))))


# ---------------------------------------------------------------- 7 ending: beach photos + hot chocolate
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 330, 1480, 1.65, "mia", "smile" if t < e1[0] else "big", arm_l=(40, .2), arm_r=(150, 1) if t > e1[0] + 1.0 else (20, 0), bob=wob(t, 1.4, 6), look=(.3, -.3))
    with T(c, 330, 560, eout(prog(t, e1[0] + 1.0, e1[0] + 1.6)) + .01, rot=-4):
        rpaper(c, -130, -90, 260, 180, 8, "#FFFFFF", depth=10)
        rpaper(c, -116, -76, 232, 90, 4, "#7FD0F0", depth=0, shadow=False)
        rpaper(c, -116, 14, 232, 60, 4, "#F2D58A", depth=0, shadow=False)
        cpaper(c, 60, -36, 20, "#FFD84A", depth=0, shadow=False, edge=False)
    lu = eout(prog(t, e2[0], e2[0] + .4))
    kid(c, 800, 1480, 1.5, "leo", "big" if lu > .1 else "smile", arm_l=(100, 1) if lu > .1 else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if lu > .05:
        mug(c, 650, 1230, .9 + .2 * lu, steam_t=t)
    label(c, "Grandma's beach photos", X.W / 2, 150, 56, a=int(255 * eout(prog(t, e1[0] + 1.0, e1[0] + 1.5))))
