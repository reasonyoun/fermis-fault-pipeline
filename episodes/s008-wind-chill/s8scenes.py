"""s008 shots (1080x1920, vertical), L003 paper/pixel kit. Each shot: fn(c, t, X). Topic: wind chill / cooling."""
import math, sys
from pathlib import Path
L3 = Path(__file__).resolve().parent.parent / "l003-only-chocolate"
if str(L3) not in sys.path: sys.path.insert(0, str(L3))
import art
from art import *
from comps import *
from scenes import Ctx
from shorts_scenes import vkitchen
import infokit as K

SHOTS = {}


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def cold_bg(c, X, c0="#1B2A5C", c1="#4A6FB0"):
    K.diagram_bg(c, X, c0, c1)


def wind_streaks(c, t, X, n=9, y0=120, y1=900, a=150, col="#DFF3FF"):
    for k in range(n):
        y = y0 + (k * 83) % (y1 - y0)
        x = ((t * 520 + k * 211) % (X.W + 500)) - 300
        L = 170 + (k % 3) * 60
        c.drawLine(x, y, x + L, y, P(col, "stroke", 8, a=a))
        c.drawLine(x + L, y, x + L - 28, y - 18, P(col, "stroke", 8, a=a))


def thermo(c, x, y, level, s=1.0, col="#E8503A"):
    """Paper thermometer, base at (x, y), 420 tall at s=1; level 0..1."""
    with T(c, x, y, s):
        rpaper(c, -26, -420, 52, 400, 26, "#FFF8EA", depth=8)
        cpaper(c, 0, 0, 44, "#FFF8EA", depth=8)
        c.drawRect(skia.Rect.MakeLTRB(-10, -30 - 340 * level, 10, -10), P(col))
        cpaper(c, 0, 0, 30, col, depth=0, shadow=False, edge=False)
        for k in range(6):
            c.drawLine(30, -60 - k * 62, 52, -60 - k * 62, P("#22252E", "stroke", 4))


def mug(c, x, y, s=1.0, steam_t=None, col="#E8503A", liquid="#6B3F22"):
    with T(c, x, y, s):
        rpaper(c, -45, -60, 90, 90, 14, col, depth=7)
        c.drawOval(skia.Rect.MakeLTRB(75 - 30, -42, 115 - 30, 6), P(col, "stroke", 10))
        rpaper(c, -37, -56, 74, 16, 6, liquid, depth=0, shadow=False)
        if steam_t is not None:
            for k in range(3):
                yy = -90 - ((steam_t * 40 + k * 22) % 60)
                c.drawLine(-22 + k * 22, yy, -22 + k * 22 + 6, yy - 24, P("#FFFFFF", "stroke", 6, a=int(190 - ((steam_t * 40 + k * 22) % 60) * 2.6)))


def fan(c, x, y, t, s=1.0):
    with T(c, x, y, s):
        rpaper(c, -14, 0, 28, 120, 6, "#5B6BB5", depth=6)
        rpaper(c, -70, 100, 140, 24, 10, "#3D4A8C", depth=6)
        cpaper(c, 0, 0, 90, "#BFE6F7", depth=6)
        with T(c, 0, 0, 1.0, rot=t * 900):
            for k in range(4):
                with T(c, 0, 0, 1.0, rot=k * 90):
                    paper(c, poly_path([(0, 0), (-18, -78), (18, -78)]), "#5B6BB5", depth=0, shadow=False)
        cpaper(c, 0, 0, 14, "#FFD84A", depth=0, shadow=False)


def arrow(c, x0, y0, x1, y1, col, w=10, a=255):
    if K.INFO:
        K.fat_arrow(c, x0, y0, x1, y1, col, w * 2.4, a); return
    c.drawLine(x0, y0, x1, y1, P(col, "stroke", w, a=a))
    ang = math.atan2(y1 - y0, x1 - x0)
    for d in (2.6, -2.6):
        c.drawLine(x1, y1, x1 + math.cos(ang + d) * 26, y1 + math.sin(ang + d) * 26, P(col, "stroke", w, a=a))


def mitten(c, x, y, s=1.0, col="#E8503A", flip=False):
    with T(c, x, y, s, sx=-1 if flip else 1):
        rpaper(c, -50, -110, 100, 120, 40, col, depth=8)
        paper(c, poly_path([(-50, -40), (-84, -62), (-70, -84), (-40, -70)]), col, depth=6)
        rpaper(c, -50, -10, 100, 28, 6, "#FFF6E0", depth=4)


# ---------------------------------------------------------------- 1 hook: thermometer in the wind
@shot("open", ["hook"])
def open_(c, t, X):
    cold_bg(c, X)
    wind_streaks(c, t, X, 10, 160, 1000)
    thermo(c, 400, 1360, 0.42, 2.3)
    k = eout(prog(t, 0.4, 1.0))
    label(c, "thermometer", 760, 900, 52, a=int(255 * k))
    text(c, "-10°C", 760, 1060, 120, "#FFFFFF", shadow=8, a=int(255 * k))
    k2 = eout(prog(t, 1.2, 1.9))
    with T(c, 760, 1250, k2 * .5 + .5):
        paper(c, rrect_path(-210, -90, 420, 150, 24), "#E8503A", depth=10, alpha=int(255 * k2))
        text(c, "feels -22", 0, 25, 84, "#FFF6E0", a=int(255 * k2))


# ---------------------------------------------------------------- 2 kids: news says feels like -22
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .3, ma[0] + .9))
    with T(c, 300, 430, 1.0, rot=-3):
        rpaper(c, -210, -140, 420, 280, 14, "#2A3A78", depth=10)
        text(c, "NEWS", 0, -70, 54, "#FFE08A")
        text(c, "feels like -22", 0, 6, 62, "#FFFFFF", a=int(255 * k))
        text(c, "air: -10", 0, 82, 58, "#BFE6F7", a=int(255 * k))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(130, 1) if t > la[0] else (20, 0), look=(-.3, -.2))
    if t > la[0] + .1:
        u = eout(prog(t, la[0] + .1, la[0] + .7))
        mug(c, 560, 1130, 1.0 * u + .01, steam_t=t); mug(c, 700, 1130, 1.0 * u + .01, steam_t=t, col="#3B7DB8")


# ---------------------------------------------------------------- 3 cocoa + fan, cooling curves
@shot("test", ["try1", "try2"])
def test(c, t, X):
    vkitchen(c, t, X, shelf=False)
    a1, a2 = X.b["try1"], X.b["try2"]
    fan(c, 120, 330, t, 1.1)
    for k in range(4):
        x = 250 + ((t * 420 + k * 70) % 380)
        c.drawLine(x, 300 + k * 28, x + 90, 300 + k * 28, P("#DFF3FF", "stroke", 8, a=170))
    mug(c, 500, 520, 1.6, steam_t=t, col="#E8503A"); mug(c, 830, 520, 1.6, steam_t=t, col="#3B7DB8")
    label(c, "fan", 500, 640, 48); label(c, "no fan", 830, 640, 48)
    # graph panel
    gx0, gy0, gw, gh = 140, 760, 800, 560
    K.card(c, gx0 - 40, gy0 - 110, gw + 80, gh + 200, title="cocoa cooling")
    c.drawLine(gx0, gy0, gx0, gy0 + gh, P("#22252E", "stroke", 6)); c.drawLine(gx0, gy0 + gh, gx0 + gw, gy0 + gh, P("#22252E", "stroke", 6))
    K.icon_thermo(c, gx0 + 34, gy0 + 40, 1.1); K.icon_clock(c, gx0 + gw - 30, gy0 + gh + 50, 1.1, t * 2)
    room_y = gy0 + gh * .78
    k_ = gx0
    while k_ < gx0 + gw:
        c.drawLine(k_, room_y, min(k_ + 30, gx0 + gw), room_y, P("#6BB85A", "stroke", 6)); k_ += 46
    label(c, "room temp", gx0 + 140, room_y + 46, 34)
    p = eio(prog(t, a1[0] + .2, a2[0] + a2[1] * .0 + 3.6))
    def curve(k, col):
        n = 48
        pts = [(gx0 + i / n * gw, room_y - (room_y - gy0 - 40) * math.exp(-k * (i / n) * 3.2)) for i in range(int(n * p) + 1)]
        K.curve(c, pts, col, 12, fill_to=room_y)
        return pts
    pr = curve(2.0, "#E8503A"); pb = curve(1.0, "#3B7DB8")
    if len(pr) > 6:   # little mug tags riding on the curves
        mug(c, pr[min(6, len(pr) - 1)][0] + 60, pr[min(6, len(pr) - 1)][1] + 40, .55, col="#E8503A")
        mug(c, pb[min(10, len(pb) - 1)][0] + 70, pb[min(10, len(pb) - 1)][1] - 20, .55, col="#3B7DB8")
    if t > a2[0] + .6:
        label(c, "same end!", 700, room_y - 120, 54, a=int(255 * eout(prog(t, a2[0] + .6, a2[0] + 1.2))))


# ---------------------------------------------------------------- 4 skin heat loss, calm vs windy
@shot("skin", ["calc1", "calc2"])
def skin(c, t, X):
    cold_bg(c, X, "#233A6B", "#5A7FBF")
    c1, c2 = X.b["calc1"], X.b["calc2"]
    for row, (y, n, nm, wind) in enumerate(((470, 3, "calm air", False), (1090, 7, "windy air", True))):
        u = eout(prog(t, c1[0] + row * (c2[0] - c1[0]) * .9, c1[0] + .7 + row * (c2[0] - c1[0]) * .9))
        if u <= 0: continue
        label(c, nm, 300, y - 250, 56, a=int(255 * u))
        if wind:
            wind_streaks(c, t, X, 6, y - 200, y - 20, a=int(170 * u))
            for q in range(3):     # blue "pull" arrows: wind dragging the warm air away
                K.fat_arrow(c, 160 + q * 40 + (t * 160 % 60), y - 150 + q * 50, 560 + q * 40 + (t * 160 % 60), y - 150 + q * 50, "#3B7DB8", 22, int(220 * u))
        K.skin_section(c, 110, y, 760, u, blanket=0.15 if wind else 1.0, t=t)
        for k in range(n):
            x = 170 + k * (640 / max(n - 1, 1))
            L = 120 if not wind else 210
            K.heat_ribbon(c, x + (math.sin(t * 3 + k) * 40 if wind else 0), y - 10, L, t, 1.0, int(230 * u), speed=1.8 if wind else .8, ph=k)
        if not wind and u > .5:
            label(c, "warm air blanket", 640, y - 190, 40, a=int(255 * u))
    if t > c2[0] + .4:
        label(c, "heat leaves faster", 540, 1420, 56, a=int(255 * eout(prog(t, c2[0] + .4, c2[0] + 1.0))))


# ---------------------------------------------------------------- 5 ruler: freezing 0, air -10, feels -22
@shot("ruler", ["twist1", "twist2"])
def ruler(c, t, X):
    cold_bg(c, X, "#1B2A5C", "#3B5AA0")
    t1, t2 = X.b["twist1"], X.b["twist2"]
    top, per = 380, 36
    yy = K.temp_scale(c, 240, top, per)
    u = eout(prog(t, t1[0], t1[0] + .8))
    K.level_line(c, 280, 900, yy(-10), "#BFE6F7", "real air -10", 650, True, u)
    v = eout(prog(t, t1[0] + 1.4, t1[0] + 2.2))
    K.level_line(c, 280, 900, yy(-22), "#E8503A", "face feels -22", 650, False, v)
    if v > 0:
        K.fat_arrow(c, 820, yy(-10) + 24, 820, yy(-10) + 24 + (yy(-22) - yy(-10) - 48) * v, "#E8503A", 30, int(255 * v))
        for q in range(3):
            wy = yy(-16) + q * 40
            K.fat_arrow(c, 430 + (t * 200 + q * 60) % 120, wy, 600 + (t * 200 + q * 60) % 120, wy, "#7FB6E8", 16, int(160 * v), shadow=False)
    w = eout(prog(t, t2[0], t2[0] + .7))
    if w > 0:
        K.level_line(c, 280, 900, yy(0), "#FFFFFF", "", 650, True, w)
        with T(c, 650, yy(0) - 150, w * .9 + .1):
            K.card(c, -200, -80, 400, 160, grid=False)
            text(c, "water", 0, -8, 48, "#1F2A5C")
            text(c, "freezes at 0", 0, 44, 40, "#1F2A5C")
    fall = eio(prog(t, t2[0] + .3, t2[0] + 1.6))
    if w > 0:
        for k in range(5):
            spark(c, 360 + k * 100, yy(0) + 50 + 70 * fall, .7, rot=k * 30 + t * 40, color="#FFFFFF", a=int(220 * fall))


# ---------------------------------------------------------------- 6 pipe vs cheeks
@shot("real", ["real"])
def real(c, t, X):
    cold_bg(c, X, "#233A6B", "#5A7FBF")
    wind_streaks(c, t, X, 10, 140, 900)
    with T(c, 300, 900, 1.0):
        rpaper(c, -190, -50, 380, 100, 50, "#9AA3B5", depth=10)
        text(c, "pipe", 0, 16, 56, "#22252E")
    text(c, "stays -10", 300, 1010, 64, "#FFE08A", shadow=6)
    kid(c, 790, 1420, 1.25, "leo", "big", arm_l=(30, .2), arm_r=(150, 1), look=(-.3, -.1))
    k = eout(prog(t, 0.6, 1.4))
    label(c, "cheeks feel -22", 780, 560, 52, a=int(255 * k))
    for q in range(4):
        arrow(c, 780 + (q - 1.5) * 70, 760 - 20 * math.sin(t * 5 + q), 780 + (q - 1.5) * 70, 700, "#E8503A", 8, a=int(220 * k))
    label(c, "cover up!", 540, 1730, 70, a=int(255 * eout(prog(t, 1.8, 2.4))))


# ---------------------------------------------------------------- 7 ending: mittens on a string
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    mug(c, 780, 1130, 1.5, steam_t=t, col="#6B3F22", liquid="#3B2314")
    kid(c, 200, 1560, 1.3, "mia", "smile" if t < e2[0] else "big", arm_l=(20, 0), arm_r=(150, 1) if t > e2[0] + .5 else (20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "big", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e2[0] + .3:
        k = eout(prog(t, e2[0] + .3, e2[0] + .9))
        with T(c, 540, 820, k * .95 + .05, rot=-2):
            mitten(c, -170, 0, 1.5, "#E8503A"); mitten(c, 170, 0, 1.5, "#E8503A", flip=True)
            c.drawPath(skia.Path().moveTo(-120, -150).quadTo(0, -330, 120, -150), P("#FFF6E0", "stroke", 9))
            label(c, "from Grandma", 0, 190, 52)
