"""s013 shots (1080x1920, vertical), L003 paper/pixel kit. Topic (origin series): how a melted candy bar led to the microwave oven.
Variant tested here: series = origin (first 'modern invention' episode), 'urban-legend told as a story' frame."""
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
CHOC, CHOC2 = "#6B3E26", "#8A5636"


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def bar(c, x, y, s=1.0, melt=0.0, rot=0.0, a=255):
    """Candy bar (paper). melt 0..1 droops and puddles."""
    with T(c, x, y, s, rot=rot):
        h = 90 - 30 * melt
        rpaper(c, -150, -h, 300, h, 16, CHOC, depth=8, alpha=a)
        for i in range(3):
            rpaper(c, -140 + i * 94, -h + 10, 84, max(8, h - 20), 10, CHOC2, depth=0, shadow=False, alpha=a)
        if melt > 0:
            rpaper(c, -150 - 40 * melt, -14, 300 + 80 * melt, 14 + 12 * melt, 8, CHOC, depth=0, shadow=False, alpha=a)
            for i in range(4):
                rpaper(c, -110 + i * 70, -8, 16, 20 + 70 * melt * (1 if i % 2 else .6), 8, CHOC, depth=0, shadow=False, alpha=a)


def radar(c, x, y, s=1.0, t=0.0, a=255):
    with T(c, x, y, s):
        rpaper(c, -16, -30, 32, 260, 8, "#6A6F7C", depth=6, alpha=a)
        rpaper(c, -110, 220, 220, 30, 12, "#4A4E58", depth=6, alpha=a)
        with T(c, 0, -30, 1.0, rot=wob(t, .5, 10)):
            paper(c, poly_path([(-190, -120), (190, -120), (120, 40), (-120, 40)]), "#CFD4DE", depth=10, alpha=a)
            rpaper(c, -10, 40, 20, 90, 6, "#8A8F9C", depth=4, alpha=a)


def waves(c, x, y, t, n=4, w=1.0, a=255, color="#FFE08A", ang=0.0, gap=70):
    for i in range(n):
        k = ((t * .8 + i / n) % 1.0)
        r = 40 + k * gap * n
        c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), ang - 35, 70, False, P(color, "stroke", int(10 * w), a=int(a * (1 - k))))


def silhouette(c, x, y, s=1.0, a=255, arm=0.0):
    """Faceless engineer: dark paper silhouette (no face, no likeness)."""
    with T(c, x, y, s):
        rpaper(c, -80, -300, 160, 300, 40, "#22283E", depth=8, alpha=a)
        cpaper(c, 0, -370, 66, "#22283E", depth=8, alpha=a)
        rpaper(c, -78, -170, 70, 60, 12, "#3A4468", depth=0, shadow=False, alpha=a)   # pocket
        rpaper(c, 70, -300 + arm * 40, 34, 170, 16, "#22283E", depth=4, alpha=a)


def night_bg_warm(c, X):
    K.diagram_bg(c, X, "#3A2A5C", "#B0705A")


# ------------------------------------------------------------ 1 hook: candy -> giant oven
@shot("open", ["hook"])
def open_(c, t, X):
    K.diagram_bg(c, X, "#3A2A5C", "#C08060")
    k = eout(prog(t, .05, .6))
    with T(c, 540, 190, .8 + .2 * k, rot=-2):
        rpaper(c, -430, -90, 860, 180, 28, "#1F2A5C", depth=12, alpha=int(255 * k))
        text(c, "ONE CANDY BAR...", 0, 28, 74, "#FFD25A", a=int(255 * k))
    g = eio(prog(t, .5, 2.6))
    bar(c, 300, 760, 1.5 * (1 - .2 * g), melt=min(1, g * 1.4))
    c.drawLine(470, 720, 560, 720, P("#FFFFFF", "stroke", 10, a=int(255 * g)))
    # the big oven grows
    sc = .25 + .75 * eout(prog(t, 1.0, 2.4))
    with T(c, 720, 1250, sc):
        rpaper(c, -250, -560, 500, 560, 24, "#B7BCC8", depth=16)
        rpaper(c, -210, -500, 300, 300, 18, "#1E2230", depth=0, shadow=False)
        rpaper(c, -190, -480, 260, 260, 12, "#3A4468", depth=0, shadow=False)
        for i in range(3):
            cpaper(c, 150, -470 + i * 90, 28, "#E8503A" if i == 0 else "#FFD25A", depth=4, shadow=False)
    e = eout(prog(t, 1.8, 2.5))
    with T(c, 540, 1620, .8 + .2 * e, rot=2):
        rpaper(c, -300, -80, 600, 160, 24, "#E8503A", depth=12, alpha=int(255 * e))
        text(c, "750 LB OVEN", 0, 26, 76, "#FFF6E0", a=int(255 * e))


# ------------------------------------------------------------ 2 kitchen: cold pizza, wait for the stove
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .2, ma[0] + .7))
    with T(c, 300, 820, .85, rot=-3):
        pizza_a = int(255 * k)
        cpaper(c, 0, 0, 150, "#F2C46A", depth=10, alpha=pizza_a)
        for (px, py) in ((-50, -30), (40, -50), (20, 50), (-60, 50)):
            cpaper(c, px, py, 24, "#C0392B", depth=0, shadow=False, alpha=pizza_a)
        c.drawLine(-140, 130, 140, 130, P("#8FC8F0", "stroke", 10, a=pizza_a))
        text(c, "COLD", 0, 200, 60, "#8FC8F0", a=pizza_a)
    kid(c, 330, 1480, 1.6, "mia", "big", arm_l=(150, 1), arm_r=(20, 0), look=(.2, -.4))
    kid(c, 800, 1480, 1.5, "leo", "smile", arm_l=(20, 0), arm_r=(120, 1) if t > la[0] else (20, 0), look=(-.4, -.2))
    if t > la[0] + .1:
        u = eout(prog(t, la[0] + .1, la[0] + .7))
        with T(c, 780, 640, .8 + .2 * u):
            rpaper(c, -170, -20, 340, 60, 14, "#4A4E58", depth=8, alpha=int(255 * u))
            for i in range(3):
                cpaper(c, -100 + i * 100, -40, 34, "#22252E", depth=4, alpha=int(255 * u))
            for i in range(3):
                K.heat_ribbon(c, -100 + i * 100, -60, 150, t, s=.7, a=int(200 * u), ph=i)
        label(c, "wait for the stove...", 780, 800, 44, a=int(255 * u))


# ------------------------------------------------------------ 3a story: radar, engineer silhouette, candy bar melts
@shot("story", ["story1"])
def story(c, t, X):
    s1 = X.b["story1"]
    night_bg_warm(c, X)
    k = eout(prog(t, .05, .6))
    label(c, "AS THE STORY GOES...", 540, 200, 60, a=int(255 * k))
    radar(c, 780, 620, 1.05, t)
    waves(c, 640, 560, t, ang=180, gap=60)
    silhouette(c, 330, 1500, 1.25, arm=0)
    g = eio(prog(t, s1[0] + 1.6, s1[0] + 4.2)) if True else 0
    bar(c, 300, 1250, .38, melt=g, rot=-8)
    e = eout(prog(t, .6, 1.1))
    label(c, "engineer Percy Spencer", 330, 1640, 40, a=int(255 * e))
    if g > .5:
        u = eout(prog(t, s1[0] + 2.6, s1[0] + 3.2))
        label(c, "MELTED!", 330, 1090, 60, a=int(255 * u))


# ------------------------------------------------------------ 3b popcorn pops, egg cracks
@shot("pop", ["story2"])
def pop(c, t, X):
    s2 = X.b["story2"]
    K.diagram_bg(c, X, "#2A3A66", "#8A7AC8")
    rpaper(c, 140, 460, 800, 700, 26, "#B7BCC8", depth=14)
    rpaper(c, 190, 510, 700, 600, 16, "#1E2230", depth=0, shadow=False)
    # popcorn kernels pop
    for i in range(14):
        ph = (i * .13) % 1
        f = prog(t, .2 + ph * 1.3, .5 + ph * 1.3)
        px = 260 + (i * 97) % 560; py = 900 - 230 * eout(f) - (i % 3) * 60
        if f <= 0:
            cpaper(c, px, 1040, 12, "#E8B13A", depth=0, shadow=False)
        else:
            cpaper(c, px, py, 24 + 16 * f, "#FFF6E0", depth=6)
            cpaper(c, px + 10, py - 8, 12 + 8 * f, "#F5DC8A", depth=0, shadow=False, edge=False)
    label(c, "POP! POP! POP!", 540, 330, 66, a=int(255 * eout(prog(t, .3, .8))))
    # egg next
    t2 = s2[0] + 2.4 - s2[0] * 0 if False else 2.4
    if t > 2.3:
        u = eout(prog(t, 2.3, 2.8))
        shake = wob(t, 20, 6) * (1 - prog(t, 3.3, 3.5))
        with T(c, 540, 1560 + (1 - u) * 80, 1.7, rot=shake):
            paper(c, poly_path([(-70, 0), (-90, -90), (-50, -170), (0, -190), (50, -170), (90, -90), (70, 0)]), "#FFF6E8", depth=10, alpha=int(255 * u))
        if t > 3.4:
            f = eout(prog(t, 3.4, 3.9))
            for k_ in range(10):
                a_ = k_ / 10 * 2 * math.pi
                spark(c, 540 + 330 * f * math.cos(a_), 1400 + 330 * f * math.sin(a_), 1.0 - .4 * f, rot=a_ * 20, color="#FFD25A", a=int(255 * (1 - f * .6)))
            label(c, "BOOM!", 540, 1300, 80, a=int(255 * f))


# ------------------------------------------------------------ 4 why: waves shake water -> heat
@shot("why", ["why1", "why2"])
def why(c, t, X):
    w1, w2 = X.b["why1"], X.b["why2"]
    K.diagram_bg(c, X, "#1F3A4A", "#5AA0B0")
    K.card(c, 60, 260, 960, 1200, title="inside the oven", grid=True)
    # magnetron box left
    rpaper(c, 100, 560, 190, 330, 18, "#6A6F7C", depth=12)
    text(c, "magnetron", 195, 950, 36, "#22252E")
    # waves travel right
    kw = eout(prog(t, .2, .8))
    for i in range(5):
        k = (t * .7 + i / 5) % 1.0
        xx = 310 + k * 380
        c.drawArc(skia.Rect.MakeLTRB(xx - 60, 725 - 150, xx + 60, 725 + 150), -40, 80, False, P("#E8503A", "stroke", 12, a=int(255 * kw * (1 - k))))
    # food block with water molecules that wiggle faster after why2
    rpaper(c, 690, 520, 300, 420, 22, "#F2C46A", depth=12)
    agit = .3 + 3.2 * eio(prog(t, w2[0], w2[0] + 1.2))
    for i in range(12):
        gx, gy = 720 + (i % 3) * 100, 560 + (i // 3) * 95
        jx = agit * math.sin(t * 17 + i * 1.7) * 6; jy = agit * math.cos(t * 19 + i * 2.3) * 6
        cpaper(c, gx + jx, gy + jy, 22, mix("#6AB0E8", "#E8503A", min(1, agit / 3.5)), depth=2, shadow=False)
        cpaper(c, gx + jx + 20, gy + jy - 14, 10, mix("#9AD0F5", "#FF9A6A", min(1, agit / 3.5)), depth=0, shadow=False, edge=False)
    label(c, "water molecules", 840, 1000, 38, a=int(255 * kw))
    if t > w2[0]:
        e = eout(prog(t, w2[0], w2[0] + .6))
        for i in range(3):
            K.heat_ribbon(c, 740 + i * 100, 500, 200, t, s=1.0, a=int(230 * e), ph=i)
        with T(c, 540, 1240, .8 + .2 * e, rot=-2):
            rpaper(c, -330, -70, 660, 140, 24, "#E8503A", depth=12, alpha=int(255 * e))
            text(c, "SHAKING = HEAT", 0, 24, 72, "#FFF6E0", a=int(255 * e))
    else:
        label(c, "invisible waves", 500, 440, 44, a=int(255 * kw))


# ------------------------------------------------------------ 5 calc: melt dots six cm apart -> speed of light
@shot("calc", ["calc1", "calc2"])
def calc(c, t, X):
    c1, c2 = X.b["calc1"], X.b["calc2"]
    K.diagram_bg(c, X, "#3A2A5C", "#7A5AA8")
    K.card(c, 50, 260, 980, 540, title="Leo's paper candy bar", grid=False)
    bar(c, 540, 600, 2.2, melt=0)
    dots = [250, 540, 830]
    for i, dx in enumerate(dots):
        u = eout(prog(t, c1[0] + .2 + i * .35, c1[0] + .7 + i * .35))
        cpaper(c, dx, 520, 40 * u, "#FFB02E", depth=0, shadow=False, edge=False, alpha=int(230 * u))
        cpaper(c, dx, 520, 20 * u, "#FFE08A", depth=0, shadow=False, edge=False, alpha=int(255 * u))
    k = eout(prog(t, c1[0] + 1.4, c1[0] + 2.0))
    c.drawLine(250, 710, 540, 710, P("#FFFFFF", "stroke", 8, a=int(255 * k)))
    label(c, "6.1 cm", 395, 770, 48, a=int(255 * k))
    # equation chips
    chips = [("gap x 2 = 12.2 cm", "#2A3A78"), ("x 2.45 billion / s", "#2A3A78"), ("= LIGHT SPEED!", "#E8503A")]
    for i, (s_, col) in enumerate(chips):
        e = eout(prog(t, c2[0] + .3 + i * 1.3, c2[0] + .9 + i * 1.3))
        with T(c, 540, 1000 + i * 190, .85 + .15 * e, rot=(-2 if i % 2 else 2)):
            rpaper(c, -400, -70, 800, 140, 26, col, depth=12, alpha=int(255 * e))
            text(c, s_, 0, 24, 66, "#FFF6E0" if i < 2 else "#FFE08A", a=int(255 * e))
    e = eout(prog(t, c2[0] + 4.0, c2[0] + 4.6))
    label(c, "300,000 km per second", 540, 1600, 46, a=int(255 * e))


# ------------------------------------------------------------ 6 size + price: 1947 giant vs 1967 countertop
@shot("size", ["twist1", "twist2"])
def size(c, t, X):
    b1, b2 = X.b["twist1"], X.b["twist2"]
    K.diagram_bg(c, X, "#2A3A66", "#7A8AC8")
    k = eout(prog(t, .1, .6))
    label(c, "1947", 300, 300, 64, a=int(255 * k))
    # giant oven, door-tall, with a door-height bracket
    g = eout(prog(t, .2, 1.0))
    with T(c, 300, 1500, 1.0):
        rpaper(c, -170, -900 * g, 340, 900 * g, 20, "#B7BCC8", depth=16)
        if g > .8:
            rpaper(c, -140, -840, 220, 260, 14, "#1E2230", depth=0, shadow=False)
            cpaper(c, 100, -780, 24, "#E8503A", depth=4, shadow=False)
    c.drawLine(90, 600, 90, 1500, P("#FFD25A", "stroke", 8, a=int(255 * g)))
    label(c, "about 1.8 m", 150, 560, 40, a=int(255 * g))
    label(c, "340 kg", 300, 1600, 44, a=int(255 * g))
    if t > b2[0]:
        e = eout(prog(t, b2[0], b2[0] + .6))
        label(c, "1967", 790, 300, 64, a=int(255 * e))
        with T(c, 790, 1500, 1.0):
            rpaper(c, -140, -340 * e, 280, 340 * e, 20, "#D9DDE6", depth=14, alpha=int(255 * e))
            rpaper(c, -110, -300 * e, 170, 200 * e, 12, "#1E2230", depth=0, shadow=False, alpha=int(255 * e))
            cpaper(c, 90, -270 * e, 20, "#E8503A", depth=4, shadow=False, alpha=int(255 * e))
        rpaper(c, 560, 1500, 460, 30, 8, "#9E6B3F", depth=6, alpha=int(255 * e))
        with T(c, 790, 1020, .8 + .2 * e, rot=3):
            rpaper(c, -240, -80, 480, 160, 26, "#4FAE4C", depth=12, alpha=int(255 * e))
            text(c, "$495", 0, 30, 96, "#FFF6E0", a=int(255 * e))
        label(c, "on a counter", 790, 1640, 40, a=int(255 * e))
    else:
        with T(c, 300, 1000, 1.0, rot=-2):
            pass
        e = eout(prog(t, b1[0] + .3, b1[0] + .9))
        label(c, "about $5,000", 780, 700, 56, a=int(255 * e))


# ------------------------------------------------------------ 7 ending
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 200, 1560, 1.3, "mia", "big" if t > e2[0] else "smile", arm_l=(20, 0), arm_r=(20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "smile", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e1[0]:
        k = eout(prog(t, e1[0], e1[0] + .5))
        bar(c, 820, 1000, .5 * k + .01, a=int(255 * k))
        label(c, "snacks change history", 800, 1090, 40, a=int(255 * k))
    if t > e2[0] + .1:
        k = eout(prog(t, e2[0] + .1, e2[0] + .7))
        with T(c, 420, 880, .9 * k + .05):
            rpaper(c, -170, -20, 340, 60, 14, "#4A4E58", depth=8)
            cpaper(c, -60, -70, 70, "#B7BCC8", depth=8)
            rpaper(c, 20, -90, 110, 70, 10, "#B7BCC8", depth=6)
            for i in range(2):
                K.heat_ribbon(c, -60 + i * 90, -140, 120, t, s=.6, a=int(200 * k), ph=i)
        label(c, "Grandma: stove rice", 380, 1020, 40, a=int(255 * k))
