"""s009 shots (1080x1920, vertical), L003 paper/pixel kit. Each shot: fn(c, t, X). Topic: swallowed gum / digestion.
Variant tested here: split-screen WIPE comparison (myth 7 years vs real days) in the 'ride' shot."""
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
PINK, PINK2 = "#F28BB8", "#FFC3DC"


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def gum_bg(c, X, c0="#5A2A5E", c1="#B8629F"):
    K.diagram_bg(c, X, c0, c1)


def gum(c, x, y, s=1.0, wob_t=0.0, col=PINK):
    """Chewed gum blob: lumpy pink paper shape with a shine."""
    w = 1 + 0.04 * math.sin(wob_t * 6)
    with T(c, x, y, s):
        paper(c, poly_path([(-70 * w, 10), (-52, -44), (-8, -62), (44, -48), (74 * w, -4), (58, 44), (4, 58), (-44, 46)]), col, depth=9)
        paper(c, poly_path([(-30, -18), (-6, -34), (24, -22), (4, -6)]), PINK2, depth=0, shadow=False)


def cube(c, x, y, s=1.0, col="#FFFFFF"):
    with T(c, x, y, s):
        rpaper(c, -42, -42, 84, 84, 8, col, depth=8)
        c.drawLine(-26, -22, 8, -22, P("#D8DCE8", "stroke", 4)); c.drawLine(-26, -6, 22, -6, P("#D8DCE8", "stroke", 4))


def glass(c, x, y, level=.7, t=0.0, juice="#F4D64A", w=300, h=380):
    """Clear paper-glass with juice, base centre (x, y)."""
    with T(c, x, y, 1.0):
        rpaper(c, -w / 2, -h, w, h, 30, "#DDF1FA", depth=6, alpha=170)
        jh = (h - 30) * level
        rpaper(c, -w / 2 + 12, -jh - 12, w - 24, jh, 22, juice, depth=0, shadow=False)
        for k in range(4):
            by = -30 - ((t * 60 + k * 70) % max(jh - 20, 40))
            cpaper(c, -w / 2 + 50 + k * 62, by, 7, "#FFF8D0", depth=0, shadow=False, edge=False)


def calendar(c, x, y, s, text_, a=255):
    with T(c, x, y, s):
        rpaper(c, -190, -150, 380, 300, 20, "#FFFFFF", depth=12, alpha=a)
        rpaper(c, -190, -150, 380, 80, 20, "#E8503A", depth=0, shadow=False, alpha=a)
        for k in (-110, 110): cpaper(c, k, -150, 14, "#22252E", depth=0, shadow=False, edge=False)
        text(c, text_, 0, 46, 66, "#22252E", a=a)


# ---------------------------------------------------------------- 1 hook: giant gum + 7 years calendar
@shot("open", ["hook"])
def open_(c, t, X):
    gum_bg(c, X)
    k = eout(prog(t, 0.0, 0.7))
    gum(c, 540, 1000, 4.6 * (.4 + .6 * k), t)
    k2 = eout(prog(t, 0.5, 1.2))
    calendar(c, 540, 400, .55 + .45 * k2, "7 YEARS?", int(255 * k2))
    k3 = eout(prog(t, 2.0, 2.6))
    if k3 > 0:
        with T(c, 540, 1100, .6 + .4 * k3, rot=-6):
            paper(c, rrect_path(-250, -95, 500, 190, 30), "#E8503A", depth=12, alpha=int(255 * k3))
            text(c, "NOPE!", 0, 36, 130, "#FFF6E0", a=int(255 * k3))


# ---------------------------------------------------------------- 2 kids: Grandma's story, Leo gulps
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .2, ma[0] + .8))
    with T(c, 300, 430, 1.0, rot=-3):
        rpaper(c, -220, -140, 440, 280, 14, "#6A3B78", depth=10)
        text(c, "GRANDMA SAYS", 0, -66, 46, "#FFE08A")
        text(c, "gum stays", 0, 8, 60, "#FFFFFF", a=int(255 * k))
        text(c, "7 YEARS", 0, 84, 64, "#FFC233", a=int(255 * k))
    gulp = prog(t, la[0] - .1, la[0] + .6)
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "big" if t > la[0] else "smile", arm_l=(20, 0), arm_r=(130, 1) if t > la[0] + .3 else (20, 0), look=(-.3, -.2), sweat=t > ma[0] + 1.5)
    if t < la[0] + .4:
        gum(c, 790 + 30, 1080, .35)
    elif t < la[0] + 1.2:
        u = prog(t, la[0] + .4, la[0] + 1.2)
        gum(c, 820, 1090 + 170 * u, .35 * (1 - u * .5))
        label(c, "GULP!", 830, 900, 60, a=int(255 * eout(gulp)))
    if t > la[0] + 1.6:
        u = eout(prog(t, la[0] + 1.6, la[0] + 2.2))
        glass(c, 500, 1250, .55 * u + .01, t, w=200, h=250)


# ---------------------------------------------------------------- 3 sugar cube vs gum in sour juice
@shot("test", ["try1", "try2"])
def test(c, t, X):
    vkitchen(c, t, X, shelf=False)
    a1, a2 = X.b["try1"], X.b["try2"]
    K.card(c, 60, 470, 960, 900, title="sour juice test")
    glass(c, 300, 1180, .72, t); glass(c, 780, 1180, .72, t)
    label(c, "sugar cube", 300, 690, 48); label(c, "gum", 780, 690, 48)
    p = eio(prog(t, a1[0] + .2, a2[0] + 1.0))
    sc = max(0.0, 1.0 - p * 1.0)
    if sc > .03:
        cube(c, 300, 1040 + 100 * p, 1.5 * sc)
    for q in range(6):                       # sugar sparkles dissolving
        if 0 < p < .95:
            spark(c, 220 + q * 32, 1030 + 100 * p - 30 * math.sin(q + t * 4), .35, rot=q * 40, color="#FFFFFF", a=int(200 * (1 - p)))
    gum(c, 780, 1060 + 50 * eio(prog(t, a1[0], a1[0] + .8)), 1.35, t)
    K.icon_clock(c, 540, 560, 1.1, t * 3)
    if t > a2[0] + .8:
        u = eout(prog(t, a2[0] + .8, a2[0] + 1.4))
        label(c, "gone!", 300, 1000, 54, a=int(255 * u)); label(c, "still here!", 780, 930, 54, a=int(255 * u))


# ---------------------------------------------------------------- 4 ride through the body, then WIPE: myth vs real
def _tube(c, t, X, c1, wipe_t0):  # text is a separate un-clipped layer in pixel mode, so stop labels before the wipe
    K.diagram_bg(c, X, "#7A3B6A", "#C777A8")
    pts = [(140, 380), (900, 380), (900, 700), (180, 700), (180, 1020), (900, 1020), (900, 1340)]
    path = skia.Path().moveTo(*pts[0])
    for q in pts[1:]: path.lineTo(*q)
    c.drawPath(path, P("#22252E", "stroke", 112))
    c.drawPath(path, P("#F3B79A", "stroke", 92))
    c.drawPath(path, P("#E58F78", "stroke", 52, a=170))
    u = eio(prog(t, c1[0] + .2, wipe_t0 + .4))
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    d = u * sum(L); i = 0
    while i < len(L) - 1 and d > L[i]: d -= L[i]; i += 1
    f = min(d / L[i], 1)
    gum(c, pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, .6, t)
    K.fat_arrow(c, 500, 270, 760, 270, "#FFC233", 28, int(230 * eout(prog(t, c1[0], c1[0] + .5))))
    if t < wipe_t0: label(c, "can't digest it", 540, 1440, 52)


# ---------------------------------------------------------------- 4 ride through the body, then SPLIT-DOOR WIPE: myth (left) vs real (right)
@shot("ride", ["calc1", "calc2"])
def ride(c, t, X):
    c1, c2 = X.b["calc1"], X.b["calc2"]
    wipe_t0 = c2[0] + .05
    _tube(c, t, X, c1, wipe_t0)
    w = eio(prog(t, wipe_t0, wipe_t0 + .7))
    if w <= 0: return
    xl, xr = 540 * w, 1080 - 540 * w
    ta = int(255 * prog(w, .85, 1.0))      # panel text ignores clips -> fade in once the doors have closed
    m = eout(prog(t, wipe_t0 + .5, wipe_t0 + 1.5))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, xl, X.H))          # MYTH (left)
    K.diagram_bg(c, X, "#6A1F28", "#B8444D")
    text(c, "MYTH", 270, 330, 90, "#FFFFFF", shadow=8, a=ta)
    K.card(c, 60, 560, 440, 640, title="years", grid=False)
    for r_ in range(7):
        rpaper(c, 100, 640 + r_ * 62, 360 * min(1, max(0, m * 7 - r_ * .6)), 46, 8, "#E8503A", depth=6)
    text(c, "7 YEARS", 280, 1160, 56, "#1F2A5C", a=ta)
    gum(c, 280, 1340, .7)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(xr, 0, X.W, X.H))        # REAL (right)
    K.diagram_bg(c, X, "#235A3A", "#4FA06E")
    text(c, "REAL", 810, 330, 90, "#FFFFFF", shadow=8, a=ta)
    K.card(c, 580, 560, 440, 640, title="days", grid=False)
    rpaper(c, 620, 640, 360 * .14 * m, 46, 8, "#6BB85A", depth=6)
    text(c, "A FEW DAYS", 800, 1160, 50, "#1F2A5C", a=ta)
    gum(c, 800, 1340, .7)
    c.restore()
    if w < 1:
        for x_ in (xl, xr):
            c.drawLine(x_, 0, x_, X.H, P("#FFFFFF", "stroke", 10))


# ---------------------------------------------------------------- 5 pile vs stomach bars
@shot("pile", ["twist1", "twist2"])
def pile(c, t, X):
    K.diagram_bg(c, X, "#2A2A6E", "#5A62B8")
    t1, t2 = X.b["twist1"], X.b["twist2"]
    n_cnt = int(2555 * eio(prog(t, t1[0] + .3, t1[0] + 2.2)))
    calendar(c, 300, 400, .8, "7 YEARS", int(255 * eout(prog(t, 0, .5))))
    with T(c, 780, 400, 1.0):
        rpaper(c, -190, -110, 380, 220, 20, "#FFFFFF", depth=12)
        text(c, "+1 gum / day", 0, -30, 46, "#22252E")
        text(c, f"{n_cnt:,}", 0, 56, 84, "#E8503A")
    base, unit = 1420, 130
    x_s, x_g = 230, 640
    K.card(c, 100, 560, 880, 900, title="how much room?", grid=True)
    # stomach bar (1 L)
    rpaper(c, x_s, base - unit, 220, unit, 12, "#4FA0C8", depth=8)
    label(c, "stomach 1 L", x_s + 110, base + 46, 40)
    # gum bar grows during twist2
    g = eio(prog(t, t2[0] + .1, t2[0] + 2.0))
    h = unit * 5 * g
    if h > 4:
        rpaper(c, x_g, base - h, 220, h, 12, PINK, depth=8)
        for r_ in range(int(h // 46)):
            for q in range(4):
                cpaper(c, x_g + 28 + q * 55, base - 24 - r_ * 46, 20, PINK2 if (r_ + q) % 2 else "#F7A2C8", depth=0, shadow=False)
    label(c, "gum pile 5 L", x_g + 110, base + 46, 40)
    line_y = base - unit
    c.drawLine(x_s - 40, line_y, x_g + 280, line_y, P("#FFC233", "stroke", 7))
    if g > .8:
        label(c, "WAY too big!", 540, 640, 62, a=int(255 * eout(prog(t, t2[0] + 1.7, t2[0] + 2.3))))


# ---------------------------------------------------------------- 6 trash can
@shot("real", ["real"])
def real(c, t, X):
    vkitchen(c, t, X, shelf=False)
    with T(c, 300, 1350, 1.4):
        rpaper(c, -90, -190, 180, 220, 14, "#8A93A8", depth=10)
        rpaper(c, -110, -230, 220, 40, 10, "#6C7590", depth=8)
        for q in (-50, 0, 50): c.drawLine(q, -160, q, 0, P("#6C7590", "stroke", 5))
    u = eio(prog(t, .3, 1.5))
    gum(c, 760 - 460 * u, 1000 - 260 * math.sin(u * math.pi) + 150 * u, .45, t)
    kid(c, 800, 1480, 1.45, "leo", "big", arm_l=(20, 0), arm_r=(120, 1), look=(-.5, -.2))
    label(c, "spit it out!", 600, 640, 64, a=int(255 * eout(prog(t, 1.2, 1.8))))
    label(c, "days, not years", 600, 770, 52, a=int(255 * eout(prog(t, 2.0, 2.6))))


# ---------------------------------------------------------------- 7 ending: carrot
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 200, 1560, 1.3, "mia", "smile" if t < e2[0] else "big", arm_l=(20, 0), arm_r=(150, 1) if t > e2[0] + .5 else (20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "big", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e2[0] + .2:
        k = eout(prog(t, e2[0] + .2, e2[0] + .8))
        with T(c, 560, 760, k * .95 + .05, rot=-8):
            paper(c, poly_path([(-150, -50), (160, 0), (-150, 50)]), "#F58A2E", depth=10)
            for q in (-3, 0, 3):
                paper(c, poly_path([(-150, 0), (-210, -50 + q * 14), (-196, 6 + q * 14)]), "#5FB85A", depth=0, shadow=False)
        label(c, "night vision?", 540, 980, 56, a=int(255 * k))
