"""s011 shots (1080x1920, vertical), L003 paper/pixel kit. Topic: never cut hair -> growth timer cap.
Variant tested here: STEP STACK (1/3,2/3,3/3 chips; each step keeps what the previous showed and adds more)."""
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
SKIN, ORANGE = "#F6D0A8", "#FF8A1E"
HAIR = "#8A5A2B"


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def doll(c, x, y, s=1.0, u=0.0, t=0.0):
    """Paper Leo: a cardboard doll. u = how orange the skin is."""
    sk = mix(SKIN, ORANGE, u)
    with T(c, x, y, s, rot=wob(t, .7, 1.2)):
        rpaper(c, -80, -330, 160, 220, 22, "#C9A06A", depth=8)                 # cardboard body
        rpaper(c, -80, -330, 160, 34, 12, "#8FC8F0", depth=0, shadow=False)      # sky-blue jacket stripe
        rpaper(c, -52, -204, 104, 22, 8, "#E8DCC0", depth=0, shadow=False)       # tape
        for sx in (-1, 1):
            rpaper(c, sx * 96 - 18 + (0 if sx < 0 else 0), -310, 36, 150, 16, sk, depth=5)   # arms
            cpaper(c, sx * 96, -150, 28, sk, depth=4)                                        # palms
        cpaper(c, 0, -420, 92, sk, depth=9)                                                  # head
        paper(c, poly_path([(-90, -440), (-60, -520), (-10, -500), (40, -520), (90, -440), (90, -470), (0, -480), (-90, -470)]), "#8A5A2B", depth=4)  # hair
        for sx in (-1, 1):
            cpaper(c, sx * 34, -430, 17, "#FFFFFF", depth=0, shadow=False)
            cpaper(c, sx * 34, -428, 8, "#2A2230", depth=0, shadow=False, edge=False)
        cpaper(c, 0, -390, 12, mix(SKIN, "#FF6A00", min(1, u * 1.3)), depth=2, shadow=False)   # nose tip goes orange first
        c.drawLine(-16, -362, 16, -362, P("#8A4A3A", "stroke", 5))
        for sx in (-1, 1):
            cpaper(c, sx * 54, -400, 15, mix("#FFB0A0", "#FF7A2E", u), depth=0, shadow=False, edge=False, alpha=170)



PXCM = 7.6   # pixels of hair per cm at doll scale 1


def hair_len(c, x, y, s, cm, col=HAIR, a=255):
    """Yarn wig strands hanging from paper Leo's head (drawn after doll, in front)."""
    L = max(0.0, cm * PXCM)
    if L < 2: return
    with T(c, x, y, s):
        for sx in (-1, 1):
            rpaper(c, sx * 84 - 17, -450, 34, 60 + L, 17, col, depth=5, alpha=a)


def chip(c, n, label_, t, t0=0.0):
    """Step chip 'n/3' top-left. Part of the STEP STACK variant."""
    k = eout(prog(t, t0, t0 + .4))
    if k < .02: return
    with T(c, 300, 150, .85 + .15 * k):
        rpaper(c, -270, -52, 540, 104, 26, "#1F2A5C", depth=10, alpha=int(255 * k))
        text(c, f"{n}/3", -196, 26, 62, "#FFD25A", a=int(255 * k))
        text(c, label_, 60, 14, 32, "#FFFFFF", a=int(255 * k), minsz=20)


def stack_dots(c, n, X=None):
    for i in range(3):
        cpaper(c, 760 + i * 70, 150, 20, "#FFD25A" if i < n else "#E8DCC0", depth=3)


def ruler_v(c, x, ytop, ybot, cm_max=100, step=20):
    rpaper(c, x - 34, ytop - 20, 68, ybot - ytop + 40, 10, "#F2E3B8", depth=6)
    for cm in range(0, cm_max + 1, step):
        yy = ytop + (ybot - ytop) * cm / cm_max
        c.drawLine(x - 34, yy, x + 6, yy, P("#5A4630", "stroke", 5))
        text(c, f"{cm}", x + 20, yy + 14, 28, "#5A4630", align="l")


def warm_bg(c, X, a="#2A3A66", b="#7A8AC8"):
    K.diagram_bg(c, X, a, b)


# ---------------------------------------------------------------- 1 hook: hair length ruler hits a STOP line
@shot("open", ["hook"])
def open_(c, t, X):
    warm_bg(c, X, "#4A2A66", "#B07AC8")
    g = eio(prog(t, .35, 2.6))
    cm = 84 * g
    top, bot = 330, 1560
    ruler_v(c, 930, top, bot)
    # hair length marker on ruler
    yy = top + (bot - top) * cm / 100
    c.drawLine(900, yy, 1000, yy, P("#E8503A", "stroke", 8))
    doll(c, 460, 1000, 1.0, 0.0, t)
    hair_len(c, 460, 1000, 1.0, cm)
    # STOP line + sign at ~85 cm
    ys = top + (bot - top) * .85
    c.drawLine(80, ys, 1000, ys, P("#E8503A", "stroke", 10))
    k = eout(prog(t, 2.5, 3.0))
    with T(c, 250, ys - 70, .8 + .2 * k, rot=-4):
        paper(c, rrect_path(-170, -62, 340, 124, 22), "#E8503A", depth=12, alpha=int(255 * k))
        text(c, "STOP!", 0, 34, 88, "#FFF6E0", a=int(255 * k))
    kk = eout(prog(t, 0.1, .6))
    with T(c, 540, 520, .8 + .2 * kk, rot=-2):
        rpaper(c, -400, -100, 800, 200, 28, "#1F2A5C", depth=12, alpha=int(255 * kk))
        text(c, "NEVER CUT HAIR?", 0, 28, 84, "#FFD25A", a=int(255 * kk))


# ---------------------------------------------------------------- 2 kids: Grandma's Rapunzel claim, yarn wig
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .2, ma[0] + .8))
    with T(c, 300, 430, 1.0, rot=-3):
        rpaper(c, -230, -140, 460, 280, 14, "#2B3A78", depth=10)
        text(c, "GRANDMA SAYS", 0, -66, 46, "#FFE08A")
        text(c, "never cut =", 0, 8, 60, "#FFFFFF", a=int(255 * k))
        text(c, "RAPUNZEL!", 0, 84, 62, "#FFC233", a=int(255 * k))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile", arm_l=(20, 0), arm_r=(20, 0), look=(-.3, -.2))
    if t > la[0] + .1:
        u = eout(prog(t, la[0] + .1, la[0] + .8))
        doll(c, 600, 1160, .62 * u, 0.0, t)
        hair_len(c, 600, 1160, .62 * u, 3 * u)
        label(c, "paper Leo + yarn wig", 600, 700, 50, a=int(255 * u))


# ---------------------------------------------------------------- 3 STEP 1/3: growth rate ladder (1 month, 1 yr, 3 yr, 7 yr)
@shot("grow", ["try1", "try2"])
def grow(c, t, X):
    a1, a2 = X.b["try1"], X.b["try2"]
    warm_bg(c, X)
    chip(c, 1, "GROWS ~1 cm / month", t)
    stack_dots(c, 1)
    ruler_v(c, 950, 360, 1560)
    # stops: month 1 (1cm), yr1 (12), yr3 (36), yr7 (84)
    marks = [(a1[0] + .15, 1, "1 month"), (a1[0] + .9, 12, "1 year"), (a1[0] + 1.7, 36, "3 years"), (a2[0] + .1, 84, "7 years")]
    cur, label_ = 0.0, ""
    for i, (t0, cm_, lab) in enumerate(marks):
        prev = 0 if i == 0 else marks[i - 1][1]
        if t >= t0:
            cur = prev + (cm_ - prev) * eio(prog(t, t0, t0 + .9)); label_ = lab
    doll(c, 470, 1000, 1.0, 0.0, t)
    hair_len(c, 470, 1000, 1.0, cur)
    # notches stay on the ruler (stack): everything reached so far remains visible
    for (t0, cm_, lab) in marks:
        if t > t0 + .8:
            yy = 360 + 1200 * cm_ / 100
            c.drawLine(900, yy, 990, yy, P("#E8503A", "stroke", 8))
            label(c, lab, 700, yy, 36, a=255)
    with T(c, 250, 420, 1.0):
        rpaper(c, -190, -90, 380, 180, 18, "#FFFFFF", depth=10)
        text(c, "WIG LENGTH", 0, -34, 36, "#E8503A"); text(c, f"{int(cur)} cm", 0, 62, 92, "#1F2A5C")
    if t > a2[0] + 1.2:
        e = eout(prog(t, a2[0] + 1.2, a2[0] + 1.8))
        label(c, "= a baseball bat!", 400, 1640, 54, a=int(255 * e))


# ---------------------------------------------------------------- 4 STEP 2/3: each hair has its own timer, then falls
@shot("timer", ["calc1", "calc2"])
def timer(c, t, X):
    c1, c2 = X.b["calc1"], X.b["calc2"]
    warm_bg(c, X, "#1F3A4A", "#5AA0B0")
    chip(c, 2, "EACH HAIR HAS A TIMER", t)
    stack_dots(c, 2)
    K.card(c, 60, 330, 960, 1250, title="one single hair", grid=True)
    # growth bar 2..7 years
    k = eout(prog(t, c1[0] + .1, c1[0] + .7))
    rpaper(c, 140, 560, 800, 70, 18, "#E8E0D0", depth=4)
    fill = eio(prog(t, c1[0] + .3, c1[0] + 2.0))
    if fill > .02: rpaper(c, 140, 560, 800 * fill, 70, 18, "#4FAE4C", depth=6)
    for yr, xx in ((2, 140 + 800 * 2 / 7), (7, 940)):
        c.drawLine(xx, 540, xx, 650, P("#22252E", "stroke", 5))
        text(c, f"{yr} yrs", xx, 700, 40, "#22252E")
    label(c, "GROWING 2-7 years", 540, 480, 48, a=int(255 * k))
    # falling hairs
    if t > c2[0]:
        e = eout(prog(t, c2[0], c2[0] + .5))
        rpaper(c, 140, 820, 800, 70, 18, "#C9A06A", depth=6, alpha=int(255 * e))
        label(c, "RESTING, then falls out", 540, 790, 44, a=int(255 * e))
        for q in range(14):
            ph = ((t - c2[0]) * .55 + q * .13) % 1.0
            x_ = 160 + (q * 61) % 760
            y_ = 960 + ph * 520
            with T(c, x_, y_, 1.0, rot=70 + q * 9):
                rpaper(c, -3, -42, 6, 84, 3, HAIR, depth=0, shadow=False, alpha=int(230 * e * (1 - ph * .7)))
        with T(c, 540, 1500, .9 + .1 * e):
            rpaper(c, -300, -66, 600, 132, 24, "#E8503A", depth=12, alpha=int(255 * e))
            text(c, "up to 100 / day", 0, 24, 70, "#FFF6E0", a=int(255 * e))


# ---------------------------------------------------------------- 5 STEP 3/3: the cap + each empty spot has a new hair
@shot("cap", ["twist1", "twist2"])
def cap(c, t, X):
    b1, b2 = X.b["twist1"], X.b["twist2"]
    warm_bg(c, X, "#2A3A66", "#7A8AC8")
    chip(c, 3, "SO IT HAS A CAP", t)
    stack_dots(c, 3)
    ruler_v(c, 950, 360, 1560)
    cm = 84 * eio(prog(t, b1[0] + .2, b1[0] + 1.6))
    doll(c, 470, 1000, 1.0, 0.0, t)
    hair_len(c, 470, 1000, 1.0, min(cm, 84))
    ys = 360 + 1200 * .84
    c.drawLine(80, ys, 1000, ys, P("#E8503A", "stroke", 10))
    with T(c, 250, ys - 62, 1.0, rot=-3):
        paper(c, rrect_path(-210, -54, 420, 108, 20), "#E8503A", depth=10)
        text(c, "MOST: ~36-60 cm", 0, 18, 38, "#FFF6E0")
        text(c, "MAX: ~84 cm", 0, -14, 34, "#FFE08A")
    if t > b2[0]:
        k = eout(prog(t, b2[0], b2[0] + .6))
        # magnified scalp circle: empty follicle with a new sprout
        with T(c, 250, 420, .8 + .2 * k):
            cpaper(c, 0, 0, 170, "#F6D0A8", depth=12, alpha=int(255 * k))
            for j, xx in enumerate((-80, 0, 80)):
                cpaper(c, xx, 40, 14, "#C9A06A", depth=0, shadow=False, alpha=int(255 * k))
                sp = eout(prog(t, b2[0] + .4 + j * .2, b2[0] + 1.4 + j * .2))
                c.drawLine(xx, 40, xx, 40 - 70 * sp, P("#4A2E14", "stroke", 9, a=int(255 * k)))
            label(c, "new hair!", 0, 130, 44, a=int(255 * k))


# ---------------------------------------------------------------- 6 conclusion: grow-rest-fall-renew wheel
@shot("real", ["real"])
def real(c, t, X):
    vkitchen(c, t, X, shelf=False)
    cx, cy, R = 540, 820, 270
    labs = ["GROW", "REST", "FALL", "NEW"]
    cols = ["#4FAE4C", "#E89A3C", "#C9A06A", "#6AA8E8"]
    for i, (lab, col) in enumerate(zip(labs, cols)):
        a = i / 4 * 2 * math.pi - math.pi / 2
        k = eout(prog(t, .2 + i * .6, .7 + i * .6))
        x_, y_ = cx + R * math.cos(a), cy + R * math.sin(a)
        with T(c, x_, y_, .5 + .5 * k):
            rpaper(c, -110, -52, 220, 104, 22, col, depth=10, alpha=int(255 * k))
            text(c, lab, 0, 26, 60, "#FFFFFF", a=int(255 * k))
        a2 = a + math.pi / 4
        K.fat_arrow(c, cx + R * .62 * math.cos(a2 - .22), cy + R * .62 * math.sin(a2 - .22), cx + R * .62 * math.cos(a2 + .22), cy + R * .62 * math.sin(a2 + .22), "#FFC233", 18, int(220 * k))
    text(c, "repeat", cx, cy + 20, 56, "#1F2A5C")
    kid(c, 540, 1640, 1.1, "mia", "big", arm_l=(20, 0), arm_r=(130, 1), look=(0, -.2))


# ---------------------------------------------------------------- 7 ending: short hair + Grandma's box (oranges, orange ribbon)
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 200, 1560, 1.3, "mia", "big" if t > e2[0] else "smile", arm_l=(20, 0), arm_r=(20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "smile", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e1[0]:
        k = eout(prog(t, e1[0], e1[0] + .5))
        label(c, "short hair, cheap shampoo", 800, 1020, 38, a=int(255 * k))
    if t > e2[0] + .2:
        k = eout(prog(t, e2[0] + .2, e2[0] + .8))
        with T(c, 330, 800, .9 * k + .05, rot=-6):
            rpaper(c, -150, -100, 300, 200, 14, "#E89A3C", depth=12)
            c.drawLine(-150, 0, 150, 0, P("#F7E3B8", "stroke", 18)); c.drawLine(0, -100, 0, 100, P("#F7E3B8", "stroke", 18))
        for q in range(3):
            cpaper(c, 240 + q * 90, 660 - (q % 2) * 20, 38 * k, "#FF9A1E", depth=6)
        with T(c, 560, 880, k + .001, rot=8):
            paper(c, poly_path([(-90, 0), (-20, -30), (0, 0), (20, -30), (90, 0), (20, 30), (0, 0), (-20, 30)]), "#FF8A1E", depth=6)
        label(c, "oranges + orange ribbon", 290, 950, 38, a=int(255 * k))
