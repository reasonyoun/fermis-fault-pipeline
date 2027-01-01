"""s012 shots (1080x1920, vertical), L003 paper/pixel kit. Topic: staying up all night -> slow reactions + microsleeps.
Variant tested here: thumbnail = one big number instead of character face (scenes unchanged in style)."""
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




def droop(c, x, y, s, u):
    """Sleepy eyelids over paper Leo's eyes (u 0 = open, 1 = shut)."""
    if u < .02: return
    with T(c, x, y, s):
        for sx in (-1, 1):
            c.drawRect(skia.Rect.MakeLTRB(sx * 34 - 19, -449, sx * 34 + 19, -449 + 38 * min(1, u)), P(SKIN))
            if u > .6:
                c.drawLine(sx * 34 - 16, -449 + 38 * u, sx * 34 + 16, -449 + 38 * u, P("#6A4A3A", "stroke", 4))


def cup(c, x, y, s=1.0, rot=0.0):
    with T(c, x, y, s, rot=rot):
        paper(c, poly_path([(-40, -70), (40, -70), (30, 0), (-30, 0)]), "#FFFFFF", depth=6)
        rpaper(c, -40, -70, 80, 20, 8, "#8A5A2B", depth=0, shadow=False)
        c.drawArc(skia.Rect.MakeLTRB(28, -58, 64, -18), -90, 180, False, P("#FFFFFF", "stroke", 7))


def moon(c, x, y, r, col="#FFE08A", bg="#14183A", a=255):
    cpaper(c, x, y, r, col, depth=6, alpha=a)
    cpaper(c, x + r * .45, y - r * .2, r * .85, bg, depth=0, shadow=False, edge=False, alpha=a)


def night_bg(c, X, a="#14183A", b="#4A4A9A"):
    K.diagram_bg(c, X, a, b)
    for q in range(16):
        cpaper(c, (q * 211) % 1040 + 20, 240 + (q * 137) % 900, 5 + q % 3 * 2, "#FFF6C8", depth=0, shadow=False, edge=False, alpha=120 + (q * 37) % 120)


def clock(c, x, y, r, hour_f, a=255):
    cpaper(c, x, y, r, "#FFF6E0", depth=10, alpha=a)
    for k in range(12):
        ang = k / 12 * 2 * math.pi - math.pi / 2
        c.drawLine(x + (r - 26) * math.cos(ang), y + (r - 26) * math.sin(ang), x + (r - 8) * math.cos(ang), y + (r - 8) * math.sin(ang), P("#22252E", "stroke", 5, a=a))
    ah = (hour_f % 12) / 12 * 2 * math.pi - math.pi / 2
    am = (hour_f % 1) * 2 * math.pi - math.pi / 2
    c.drawLine(x, y, x + r * .5 * math.cos(ah), y + r * .5 * math.sin(ah), P("#22252E", "stroke", 12, a=a))
    c.drawLine(x, y, x + r * .78 * math.cos(am), y + r * .78 * math.sin(am), P("#E8503A", "stroke", 8, a=a))
    cpaper(c, x, y, 12, "#22252E", depth=0, shadow=False, edge=False, alpha=a)


# ---------------------------------------------------------------- 1 hook: midnight clock + reaction meter drops to half
@shot("open", ["hook"])
def open_(c, t, X):
    night_bg(c, X)
    g = eio(prog(t, .35, 2.7))
    kk = eout(prog(t, 0.1, .6))
    with T(c, 540, 170, .8 + .2 * kk, rot=-2):
        rpaper(c, -420, -84, 840, 168, 28, "#1F2A5C", depth=12, alpha=int(255 * kk))
        text(c, "STAY UP ALL NIGHT?", 0, 28, 78, "#FFD25A", a=int(255 * kk))
    clock(c, 310, 620, 200, 7 + 17 * g)
    with T(c, 310, 900, 1.0):
        text(c, f"HOUR {int(17 * g)}", 0, 0, 70, "#FFF6E0")
    # reaction meter: 100% -> 50%
    mx, my, mh = 760, 420, 640
    rpaper(c, mx, my, 170, mh, 24, "#E8E0D0", depth=8)
    lvl = 1.0 - .5 * g
    rpaper(c, mx + 8, my + mh * (1 - lvl) + 8, 154, mh * lvl - 16, 18, mix("#4FAE4C", "#E8503A", g), depth=6)
    c.drawLine(mx - 20, my + mh * .5, mx + 190, my + mh * .5, P("#FFFFFF", "stroke", 6))
    label(c, "REACTION", mx + 85, my - 50, 44, a=255)
    text(c, f"{int(100 - 50 * g)}%", mx + 85, my + mh + 100, 96, "#FFD25A")
    droop(c, 540, 1480, .0001, 0)
    doll(c, 330, 1470, 1.05, 0.0, t)
    droop(c, 330, 1470, 1.05, .15 + .8 * g)
    if g > .6:
        e = eout(prog(t, 1.9, 2.5))
        text(c, "zzZ", 520, 1040, int(70 * e) + 1, "#FFF6E0", a=int(255 * e))


# ---------------------------------------------------------------- 2 kids: Mia wants the first sunrise, paper Leo volunteers
@shot("kids", ["mia1", "leo1"])
def kids(c, t, X):
    vkitchen(c, t, X, shelf=False)
    ma, la = X.b["mia1"], X.b["leo1"]
    k = eout(prog(t, ma[0] + .2, ma[0] + .8))
    with T(c, 300, 430, 1.0, rot=-3):
        rpaper(c, -240, -150, 480, 300, 14, "#2B3A78", depth=10)
        text(c, "NEW YEAR!", 0, -76, 50, "#FFE08A")
        text(c, "stay up for the", 0, -8, 46, "#FFFFFF", a=int(255 * k))
        text(c, "FIRST SUNRISE", 0, 72, 56, "#FFC233", a=int(255 * k))
    # little sun over a hill
    cpaper(c, 760, 400, 70, "#FF9A1E", depth=8, alpha=int(255 * k))
    rpaper(c, 620, 400, 280, 120, 40, "#4FAE4C", depth=8, alpha=int(255 * k))
    kid(c, 330, 1480, 1.65, "mia", "big", arm_l=(150, 1) if t > ma[0] + 1 else (20, 0), arm_r=(20, 0), bob=-(abs(wob(t, 1.2, 12)) if t > ma[0] else 0), look=(.3, -.4))
    kid(c, 790, 1480, 1.5, "leo", "smile", arm_l=(20, 0), arm_r=(20, 0), look=(-.3, -.2))
    if t > la[0] + .1:
        u = eout(prog(t, la[0] + .1, la[0] + .8))
        doll(c, 600, 1160, .62 * u, 0.0, t)
        label(c, "paper Leo stays up", 600, 700, 50, a=int(255 * u))
        label(c, "Leo: bed at 9", 850, 850, 40, a=int(255 * u))


# ---------------------------------------------------------------- 3 paper Leo's night: energy battery drains, yawns, drops the cup
@shot("night", ["try1", "try2"])
def night(c, t, X):
    a1, a2 = X.b["try1"], X.b["try2"]
    night_bg(c, X, "#1A2050", "#5A5AB0")
    tt = t - a1[0]
    H = 17 * eio(prog(t, a1[0] + .1, a2[0] + 1.6))
    clock(c, 840, 330, 150, 7 + H)
    text(c, f"HOUR {int(H)}", 840, 560, 54, "#FFF6E0")
    # energy battery
    bx, by, bw, bh = 150, 330, 190, 520
    rpaper(c, bx, by, bw, bh, 26, "#E8E0D0", depth=8)
    rpaper(c, bx + 50, by - 30, 90, 36, 10, "#E8E0D0", depth=4)
    lvl = max(.12, 1 - H / 19)
    rpaper(c, bx + 10, by + bh * (1 - lvl) + 10, bw - 20, bh * lvl - 20, 18, mix("#4FAE4C", "#E8503A", 1 - lvl), depth=6)
    label(c, "BRAIN ENERGY", bx + bw / 2, by + bh + 70, 40, a=255)
    sl = min(1, H / 15)
    bounce = abs(wob(t, 2.2, 40)) * (1 - sl)
    doll(c, 540, 1440 - bounce, 1.2, 0.0, t)
    droop(c, 540, 1440 - bounce, 1.2, .05 + .85 * sl)
    if t > a1[0] + 1.6 and t < a2[0] + .2:
        e = eout(prog(t, a1[0] + 1.6, a1[0] + 2.1))
        label(c, "*yaaawn*", 780, 900, 56, a=int(255 * e))
    if t > a2[0] + .1:
        f = prog(t, a2[0] + .2, a2[0] + .9)
        cup(c, 780, 1000 + 400 * f * f, 1.3, rot=60 * f)
        if f >= 1:
            e = eout(prog(t, a2[0] + .9, a2[0] + 1.3))
            with T(c, 780, 1420, 1.0 * e + .01):
                rpaper(c, -110, -10, 220, 22, 11, "#8A5A2B", depth=0, shadow=False)
            label(c, "SPLASH! slow hands", 620, 700, 50, a=int(255 * e))


# ---------------------------------------------------------------- 4 the study: reaction bars, then a microsleep eye
@shot("study", ["calc1", "calc2"])
def study(c, t, X):
    c1, c2 = X.b["calc1"], X.b["calc2"]
    K.diagram_bg(c, X, "#1F3A4A", "#5AA0B0")
    K.card(c, 60, 330, 960, 1150, title="how fast can you react?", grid=True)
    k = eout(prog(t, c1[0] + .1, c1[0] + .7))
    label(c, "slower = longer bar", 540, 470, 40, a=int(255 * k))
    w1 = 360 * eio(prog(t, c1[0] + .3, c1[0] + 1.0))
    w2 = 540 * eio(prog(t, c1[0] + 1.2, c1[0] + 2.2))
    rpaper(c, 140, 560, max(w1, 1), 90, 22, "#4FAE4C", depth=6)
    text(c, "well rested", 140, 720, 44, "#22252E", align="l")
    if w2 > 2:
        rpaper(c, 140, 780, w2, 90, 22, "#E8503A", depth=6)
    text(c, "awake 17-19 hours", 140, 940, 44, "#22252E", align="l")
    if t > c1[0] + 2.2:
        e = eout(prog(t, c1[0] + 2.2, c1[0] + 2.7))
        with T(c, 800, 690, .8 + .2 * e, rot=-4):
            paper(c, rrect_path(-210, -58, 420, 116, 22), "#E8503A", depth=12, alpha=int(255 * e))
            text(c, "UP TO 50%", 0, -2, 54, "#FFF6E0", a=int(255 * e))
            text(c, "SLOWER", 0, 46, 44, "#FFE08A", a=int(255 * e))
    if t > c2[0]:
        e = eout(prog(t, c2[0], c2[0] + .5))
        # an open eye whose lid slams shut: a microsleep
        ex, ey = 540, 1160
        blink = .5 + .5 * math.sin((t - c2[0]) * 3.0)
        shut = min(1, max(0, (blink - .35) * 3)) if t > c2[0] + .6 else 0
        with T(c, ex, ey, .9 + .1 * e):
            cpaper(c, 0, 0, 190, "#FFFFFF", depth=10, alpha=int(255 * e))
            cpaper(c, 0, 0, 90, "#4A6A9A", depth=0, shadow=False, alpha=int(255 * e))
            cpaper(c, 0, 0, 42, "#14183A", depth=0, shadow=False, edge=False, alpha=int(255 * e))
            if shut > 0:
                c.drawRect(skia.Rect.MakeLTRB(-192, -192, 192, -192 + 384 * shut * .55), P(SKIN))
                c.drawRect(skia.Rect.MakeLTRB(-192, 192 - 384 * shut * .45, 192, 192), P(SKIN))
        label(c, "MICROSLEEP!", 540, 1390, 60, a=int(255 * e))
        if shut > .5:
            text(c, "zzZ", 800, 1080, 70, "#FFF6E0")


# ---------------------------------------------------------------- 5 road: 4 seconds blind = a football field
@shot("road", ["twist1", "twist2"])
def road(c, t, X):
    b1, b2 = X.b["twist1"], X.b["twist2"]
    K.diagram_bg(c, X, "#2A3A66", "#7A8AC8")
    k = eout(prog(t, .1, .6))
    with T(c, 540, 190, .85 + .15 * k, rot=-2):
        rpaper(c, -400, -84, 800, 168, 26, "#1F2A5C", depth=12, alpha=int(255 * k))
        text(c, "4 SECONDS ASLEEP", 0, 28, 72, "#FFD25A", a=int(255 * k))
    # road strip
    rpaper(c, 60, 450, 960, 190, 16, "#4A4E58", depth=8)
    for q in range(9):
        rpaper(c, 100 + q * 110, 538, 60, 14, 5, "#F5E6A0", depth=0, shadow=False)
    g = eio(prog(t, b1[0] + .2, b1[0] + 2.4))
    cx_ = 90 + 780 * g
    rpaper(c, 90, 780 - 6, 780 * g + 2, 12, 6, "#E8503A", depth=0, shadow=False)
    with T(c, cx_ + 70, 545, 1.0):
        rpaper(c, -70, -44, 140, 88, 22, "#4F7BE8", depth=8)
        rpaper(c, -20, -34, 60, 44, 10, "#CFE6FF", depth=0, shadow=False)
        text(c, "-", 0, 0, 1, "#FFFFFF", a=0)
    if 0 < g < 1:
        text(c, "eyes closed", cx_ + 70, 710, 36, "#FFF6E0")
    # football field underneath, same length scale (~111 m)
    rpaper(c, 60, 900, 960, 330, 18, "#4FAE4C", depth=8)
    for q in range(1, 10):
        c.drawLine(60 + q * 96, 900, 60 + q * 96, 1230, P("#FFFFFF", "stroke", 4, a=150))
    rpaper(c, 60, 900, 60, 330, 0, "#3C8A3A", depth=0, shadow=False); rpaper(c, 960, 900, 60, 330, 0, "#3C8A3A", depth=0, shadow=False)
    c.drawLine(60, 1300, 60 + 960 * min(1, g), 1300, P("#FFD25A", "stroke", 10))
    if g > .95:
        e = eout(prog(t, b1[0] + 2.2, b1[0] + 2.7))
        label(c, "= one whole football field", 540, 1345, 50, a=int(255 * e))
    if t > b2[0]:
        e = eout(prog(t, b2[0], b2[0] + .5))
        with T(c, 540, 1000, .6 + .4 * e):
            cpaper(c, 0, 0, 230, "#FFF6E0", depth=12, alpha=int(255 * e))
            c.drawCircle(0, 0, 215, P("#E8503A", "stroke", 26, a=int(255 * e)))
            text(c, "zzZ", 0, 30, 110, "#1F2A5C", a=int(255 * e))
            c.drawLine(-150, -150, 150, 150, P("#E8503A", "stroke", 26, a=int(255 * e)))
        label(c, "sleepy = no driving", 540, 1430, 52, a=int(255 * e))


# ---------------------------------------------------------------- 6 conclusion: sleep = reset button
@shot("real", ["real"])
def real(c, t, X):
    vkitchen(c, t, X, shelf=False)
    cx, cy = 540, 780
    pulse = 1 + .05 * math.sin(t * 5)
    k = eout(prog(t, .1, .7))
    with T(c, cx, cy, pulse * (.6 + .4 * k)):
        cpaper(c, 0, 0, 280, "#3A56B8", depth=16, alpha=int(255 * k))
        cpaper(c, 0, 0, 225, "#4F7BE8", depth=4, shadow=False, alpha=int(255 * k))
        moon(c, -20, -10, 100, "#FFE08A", "#4F7BE8", a=int(255 * k))
        text(c, "RESET", 0, 200, 70, "#FFFFFF", a=int(255 * k))
    e = eout(prog(t, 1.2, 1.8))
    label(c, "skip it = everything runs slow", 540, 1130, 46, a=int(255 * e))
    kid(c, 540, 1640, 1.1, "mia", "big", arm_l=(20, 0), arm_r=(130, 1), look=(0, -.2))


# ---------------------------------------------------------------- 7 ending: Leo was right, Mia takes a nap first (Grandma's rule)
@shot("end", ["end1", "end2"])
def end(c, t, X):
    vkitchen(c, t, X, shelf=False)
    e1, e2 = X.b["end1"], X.b["end2"]
    kid(c, 200, 1560, 1.3, "mia", "big" if t > e2[0] else "smile", arm_l=(20, 0), arm_r=(20, 0), look=(.3, -.3))
    kid(c, 880, 1560, 1.3, "leo", "smile", arm_l=(100, 1) if t > e1[0] else (20, 0), arm_r=(20, 0), look=(-.4, -.2))
    if t > e1[0]:
        k = eout(prog(t, e1[0], e1[0] + .5))
        label(c, "bed at 9. best plan.", 800, 1180, 42, a=int(255 * k))
    if t > e2[0] + .2:
        k = eout(prog(t, e2[0] + .2, e2[0] + .8))
        with T(c, 420, 860, .9 * k + .05, rot=-4):
            rpaper(c, -190, -70, 380, 140, 40, "#E8E0F8", depth=12)
            rpaper(c, -190, -70, 120, 140, 40, "#8FA8F0", depth=0, shadow=False)
        moon(c, 610, 760, 70, "#FFE08A", "#1F2A5C", a=int(255 * k))
        text(c, "zzZ", 690, 700, int(80 * k) + 1, "#1F2A5C", a=int(255 * k))
        label(c, "nap first, Grandma's rule", 340, 1060, 40, a=int(255 * k))
