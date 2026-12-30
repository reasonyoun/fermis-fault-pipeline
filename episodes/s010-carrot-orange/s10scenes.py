"""s010 shots (1080x1920, vertical), L003 paper/pixel kit. Topic: carrots -> orange skin (carotenemia) + night-vision myth.
Variant tested here: RESULT-FIRST open (finished orange palms at 0 s, then a rewind to day 0)."""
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


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


def carrot(c, x, y, s=1.0, rot=0.0, a=255):
    with T(c, x, y, s, rot=rot):
        paper(c, poly_path([(-34, -90), (34, -90), (6, 100), (-6, 100)]), "#FF8A1E", depth=7, alpha=a)
        for q in (-40, -4, 32):
            c.drawLine(-22 + q * .04, q, 18 - q * .04, q + 6, P("#E0690C", "stroke", 5, a=a))
        for ang in (-24, 0, 24):
            with T(c, 0, -92, 1.0, rot=ang):
                paper(c, poly_path([(-10, 0), (10, 0), (6, -54), (0, -66), (-6, -54)]), "#4FAE4C", depth=3, alpha=a)


def hand(c, x, y, s=1.0, u=0.0, rot=0.0, a=255):
    """Paper palm facing us; skin turns orange with u (0..1)."""
    col_ = mix(SKIN, ORANGE, u)
    dk = mix("#E6B78A", "#E06A0C", u)
    with T(c, x, y, s, rot=rot):
        for i, (fx, fh) in enumerate(((-66, 120), (-22, 142), (22, 136), (64, 112))):
            rpaper(c, fx - 18, -150 - fh + 40, 36, fh, 18, col_, depth=4, alpha=a)
        paper(c, poly_path([(-96, 30), (-84, 70), (-40, 112), (40, 112), (88, 70), (100, 30), (96, -118), (-90, -118)]), col_, depth=6, alpha=a)
        with T(c, -102, -10, 1.0, rot=-52):
            rpaper(c, -17, -92, 34, 100, 17, col_, depth=3, alpha=a)
        c.drawLine(-50, -10, 30, 22, P(dk, "stroke", 5, a=a)); c.drawLine(-30, 40, 40, 52, P(dk, "stroke", 5, a=a))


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


def warm_bg(c, X, a="#6A3A12", b="#C9772E"):
    K.diagram_bg(c, X, a, b)


# ---------------------------------------------------------------- 1 hook: RESULT FIRST, then rewind to day 0
@shot("open", ["hook"])
def open_(c, t, X):
    warm_bg(c, X)
    RW0, RW1 = 1.5, 2.6                        # rewind window
    rw = eio(prog(t, RW0, RW1))
    u = 1.0 - rw * 0.95                        # orange -> normal during the rewind
    day = int(round(21 * (1 - rw)))
    k = eout(prog(t, 0.0, .45))
    hand(c, 370, 1260, 1.75 * (.6 + .4 * k), u, rot=-8)
    hand(c, 770, 1290, 1.75 * (.6 + .4 * k), u, rot=9)
    with T(c, 540, 440, .75 + .25 * k):
        rpaper(c, -230, -140, 460, 280, 20, "#FFFFFF", depth=12)
        rpaper(c, -230, -140, 460, 70, 20, "#E8503A", depth=0, shadow=False)
        text(c, "DAY", 0, -86, 46, "#FFF6E0")
        text(c, f"{day}", 0, 70, 130, "#1F2A5C")
    if RW0 < t < RW1 + .1:                    # rewind arrows
        for q in range(3):
            x_ = 540 + (q - 1) * 110 - 90 * ((t * 3) % 1)
            c.drawPath(poly_path([(x_ + 40, 700), (x_ - 40, 750), (x_ + 40, 800)]), P("#FFF6E0", "fill", a=int(230 * (1 - q * .25))))
    kk = eout(prog(t, 0.2, .8)) * (1 - prog(t, RW0, RW0 + .3))
    if kk > 0.02:
        with T(c, 540, 700, .7 + .3 * kk, rot=-5):
            paper(c, rrect_path(-280, -80, 560, 160, 28), "#E8503A", depth=12, alpha=int(255 * kk))
            text(c, "ORANGE?!", 0, 36, 112, "#FFF6E0", a=int(255 * kk))
    k3 = eout(prog(t, RW1, RW1 + .5))
    if k3 > 0.02:
        with T(c, 540, 1540, .8 + .2 * k3):
            rpaper(c, -330, -70, 660, 140, 24, "#1F2A5C", depth=10, alpha=int(255 * k3))
            text(c, "8 carrots a day", 0, 24, 66, "#FFD25A", a=int(255 * k3))


# ---------------------------------------------------------------- 2 kids: Grandma's night-vision claim, Leo hates carrots
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .2, ma[0] + .8))
    with T(c, 300, 430, 1.0, rot=-3):
        rpaper(c, -220, -140, 440, 280, 14, "#2B3A78", depth=10)
        text(c, "GRANDMA SAYS", 0, -66, 46, "#FFE08A")
        text(c, "carrots =", 0, 8, 60, "#FFFFFF", a=int(255 * k))
        text(c, "NIGHT VISION", 0, 84, 56, "#FFC233", a=int(255 * k))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile" if t < la[0] else "big", arm_l=(20, 0), arm_r=(20, 0), look=(-.3, -.2), sweat=t > la[0] + .4)
    # carrot sticks on a plate that Leo avoids; paper Leo pops up
    plate(c, 700, 1200, 190, 40)
    for q in range(3): carrot(c, 640 + q * 60, 1160, .28, rot=70 + q * 6)
    if t > la[0] + .4:
        u = eout(prog(t, la[0] + .4, la[0] + 1.1))
        doll(c, 560, 1180, .62 * u, 0.0, t)
        label(c, "paper Leo", 560, 770, 52, a=int(255 * u))


# ---------------------------------------------------------------- 3 paper Leo, 21-day orange ladder
@shot("ladder", ["try1", "try2"])
def ladder(c, t, X):
    a1, a2 = X.b["try1"], X.b["try2"]
    warm_bg(c, X, "#3A2A5E", "#8A5AA8")
    K.card(c, 40, 330, 1000, 1250, title="paper Leo eats carrots", grid=True)
    pr = eio(prog(t, a1[0] + .2, a2[0] + 1.3))
    day = max(1, int(round(1 + 20 * pr)))
    u = clamp((pr - .25) / .75) ** 1.3
    doll(c, 330, 1500, 1.5, u, t)
    # day tags
    with T(c, 810, 520, 1.0):
        rpaper(c, -170, -90, 340, 180, 18, "#FFFFFF", depth=10)
        text(c, "DAY", 0, -34, 40, "#E8503A"); text(c, f"{day}", 0, 62, 100, "#1F2A5C")
    # palm swatches ladder
    for i, (d, lab) in enumerate(((1, "day 1"), (10, "day 10"), (21, "day 21"))):
        uu = clamp((d - 1) / 20 - .25) / .75
        uu = uu ** 1.3 if d > 1 else 0.0
        y_ = 800 + i * 200
        hand(c, 690, y_ + 50, .42, uu)
        rpaper(c, 770, y_ - 30, 210, 70, 14, mix(SKIN, ORANGE, uu), depth=6)
        text(c, lab, 875, y_ + 20, 36, "#1F2A5C")
    if t > a2[0] + 1.0:
        e = eout(prog(t, a2[0] + 1.0, a2[0] + 1.6))
        label(c, "eyes stay white!", 640, 1560, 56, a=int(255 * e))
        K.fat_arrow(c, 560, 1500, 380, 1120, "#FFC233", 22, int(220 * e))


# ---------------------------------------------------------------- 4 calculation: carrot = ~4 mg, line = 30 mg
@shot("calc", ["calc1", "calc2"])
def calc(c, t, X):
    c1, c2 = X.b["calc1"], X.b["calc2"]
    K.diagram_bg(c, X, "#1F3A2A", "#4E8A5A")
    k = eout(prog(t, c1[0] + .1, c1[0] + .7))
    carrot(c, 300, 560, 1.7 * k)
    with T(c, 720, 560, 1.0):
        rpaper(c, -220, -110, 440, 220, 20, "#FFFFFF", depth=12)
        text(c, "1 carrot", 0, -26, 50, "#22252E"); text(c, "≈ 4 mg", 0, 58, 84, "#E8503A")
    K.card(c, 60, 860, 960, 720, title="beta-carotene per day", grid=True)
    n = int(8 * eio(prog(t, c2[0] + .1, c2[0] + 2.2)) + .0001)
    for i in range(8):
        if i < n:
            carrot(c, 190 + (i % 4) * 215, 1060 + (i // 4) * 170, .72 * eout(prog(t, c2[0] + .1 + i * .22, c2[0] + .5 + i * .22)) + .001)
    mg = 4 * n
    bw = 800 * mg / 32.0
    rpaper(c, 140, 1440, 800, 56, 14, "#E8E0D0", depth=4)
    if bw > 4: rpaper(c, 140, 1440, bw, 56, 14, ORANGE, depth=6)
    lx = 140 + 800 * 30 / 32.0
    c.drawLine(lx, 1410, lx, 1520, P("#E8503A", "stroke", 8))
    label(c, "30 mg line", lx - 20, 1395, 40)
    text(c, f"{mg} mg", 260, 1400, 60, "#1F2A5C")
    if n >= 8:
        label(c, "= 8 carrots!", 540, 830, 64, a=int(255 * eout(prog(t, c2[0] + 2.0, c2[0] + 2.5))))


# ---------------------------------------------------------------- 5 night vision myth: radar secret
@shot("myth", ["twist1", "twist2"])
def myth(c, t, X):
    b1, b2 = X.b["twist1"], X.b["twist2"]
    K.diagram_bg(c, X, "#0E1230", "#2A3A78")
    for q in range(26):
        cpaper(c, (q * 211) % 1080, 90 + (q * 97) % 700, 4 + q % 3, "#FFF6E0", depth=0, shadow=False, edge=False, alpha=190)
    doll(c, 300, 1250, .9, 1.0, t)
    carrot(c, 190, 1110, .45, rot=-40)
    e = eout(prog(t, b1[0] + .6, b1[0] + 1.2))
    label(c, "can he see in the dark?", 540, 330, 54, a=int(255 * e))
    # dark patch: hand held up in the dark, no glow
    if t > b2[0]:
        k = eout(prog(t, b2[0], b2[0] + .6))
        with T(c, 760, 1130, 1.0):
            rpaper(c, -40, 0, 80, 200, 12, "#6C7590", depth=8, alpha=int(255 * k))
            c.drawPath(poly_path([(-190, -30), (190, -30), (150, -90), (-150, -90)]), P("#8A93A8", "fill", a=int(255 * k)))
            ang = (t - b2[0]) * 240 % 360
            with T(c, 0, -90, 1.0, rot=ang):
                c.drawPath(poly_path([(0, 0), (560, -110), (560, 110)]), P("#7BE0A8", "fill", a=int(90 * k)))
        with T(c, 660, 560, 1.0, rot=-3):
            rpaper(c, -290, -80, 580, 160, 22, "#E8503A", depth=12, alpha=int(255 * k))
            text(c, "WWII RADAR SECRET", 0, 20, 58, "#FFF6E0", a=int(255 * k))
            text(c, "'pilots eat carrots'", 0, 66, 34, "#FFE08A", a=int(255 * k))


# ---------------------------------------------------------------- 6 conclusion: 2 carrots vs 8 carrots
@shot("real", ["real"])
def real(c, t, X):
    vkitchen(c, t, X, shelf=False)
    k1 = eout(prog(t, .2, .9)); k2 = eout(prog(t, 1.6, 2.3))
    plate(c, 300, 1050, 210, 44)
    for q in range(2): carrot(c, 250 + q * 90, 990, .42 * k1 + .001, rot=70)
    label(c, "2 = great snack", 300, 880, 48, a=int(255 * k1))
    plate(c, 780, 1050, 230, 48)
    for q in range(8): carrot(c, 650 + (q % 4) * 70, 1000 - (q // 4) * 50, .34 * k2 + .001, rot=70)
    label(c, "8 = orange hands", 780, 880, 48, a=int(255 * k2))
    hand(c, 780, 520, .75 * k2 + .001, k2, rot=6)
    kid(c, 540, 1640, 1.1, "leo", "big", arm_l=(20, 0), arm_r=(130, 1), look=(0, -.2))


# ---------------------------------------------------------------- 7 ending: carrot cake + mystery box from Grandma
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 200, 1560, 1.3, "mia", "big" if t > e2[0] else "smile", arm_l=(20, 0), arm_r=(20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "smile", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e1[0]:                                        # carrot cake slice
        k = eout(prog(t, e1[0], e1[0] + .5))
        with T(c, 780, 900, 1.0 * k + .001, rot=-4):
            paper(c, poly_path([(-90, 40), (90, 40), (90, -20), (-90, -60)]), "#C98A4E", depth=9)
            paper(c, poly_path([(-90, -60), (90, -20), (90, -40), (-90, -80)]), "#FFF6E0", depth=2)
            carrot(c, 0, -80, .18, rot=60)
        label(c, "carrot cake!", 760, 770, 52, a=int(255 * k))
    if t > e2[0] + .2:
        k = eout(prog(t, e2[0] + .2, e2[0] + .8))
        with T(c, 330, 800, .9 * k + .05, rot=-6):
            rpaper(c, -140, -100, 280, 200, 14, "#E89A3C", depth=12)
            c.drawLine(-140, 0, 140, 0, P("#F7E3B8", "stroke", 18)); c.drawLine(0, -100, 0, 100, P("#F7E3B8", "stroke", 18))
            text(c, "?", 0, 40, 100, "#FFF6E0")
        label(c, "from Grandma", 330, 950, 46, a=int(255 * k))
