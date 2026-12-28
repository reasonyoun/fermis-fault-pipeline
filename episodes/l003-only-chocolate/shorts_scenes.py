"""L003 Shorts (1080x1920), redrawn vertically with new hooks, order and endings. Keys 'a' (teeth) and 'b' (sailors)."""
import math, os, random
import art
from art import *
from comps import *
from scenes import Ctx, paper_mia, burst, sparkle_field, label
from scenes_b import dark_wall, card_flip_seq

SHOTS = {"a": {}, "b": {}}
EPISODE_DIR = None


def vshot(key, name, beats):
    def deco(fn):
        SHOTS[key][name] = (beats, fn); return fn
    return deco


# Design lab 02 (2026-12-28): the room is no longer empty. FF_ROOM lists the extra layers (default "props,rays"; "none" = old room).
ROOM_LAYERS = set(x for x in os.environ.get("FF_ROOM", "props,rays,glow").split(",") if x and x != "none")


def _halo(c, x, y, r, color, a):
    """Smooth radial halo (direct Skia gradient, so no rings even in pixel mode)."""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(color, a), col(color, int(a * .45)), col(color, 0)], [0.0, 0.4, 1.0]))
    c.drawCircle(x, y, r, p)


def room_glow_back(c, t, X):
    """Halos on the wall only: drawn before shelf/props so objects keep their colours. Room brightness unchanged."""
    # (a hanging lamp was tried and dropped: it collided with scene props at the top of the frame)
    _halo(c, 790, 350, 330, "#FFB84A", 90)             # daylight spilling round the window
    _halo(c, 860, 290, 120, "#FFD45A", 190)            # sun in the window
    _halo(c, 800, 1230, 260, "#FF7A2E", 70)            # radiator
    p = skia.Paint(AntiAlias=True)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(26)
    p.setColor(col("#FFB84A", 170))
    c.drawRect(skia.Rect.MakeLTRB(612, 192, 968, 508), p)   # warm rim around the window frame


def room_glow_front(c, t, X):
    """The glowing things themselves: radiator bars."""
    if "props" in ROOM_LAYERS:
        flick = 0.85 + 0.15 * math.sin(t * 9)
        for k in range(7):
            c.drawRect(skia.Rect.MakeXYWH(654 + k * 44, 1168, 18, 116), P("#FF6A2A", a=int(230 * flick)))


def room_props(c, t, X, shelf):
    """Background props for the vertical kitchen: wall clock, two frames, radiator, plant, rug, toy blocks (+ jars if no shelf)."""
    if not shelf:
        rpaper(c, 60, 560, 440, 22, 6, "#9E6B3F", depth=8)
        for i, (cl, h_) in enumerate((("#E8503A", 70), ("#FFC233", 96), ("#6BB85A", 60), ("#3B7DB8", 80))):
            rpaper(c, 80 + i * 105, 560 - h_, 72, h_, 12, cl, depth=6)
            rpaper(c, 86 + i * 105, 560 - h_ - 14, 60, 18, 6, darken(cl, .2), depth=3)
    with T(c, 250, 760, 1.0):
        cpaper(c, 0, 0, 80, "#FFF8EA", depth=8)
        for k in range(12):
            a = k * math.pi / 6
            c.drawLine(math.cos(a) * 62, math.sin(a) * 62, math.cos(a) * 72, math.sin(a) * 72, P("#8A7A66", "stroke", 5))
        c.drawLine(0, 0, 0, -50, P("#22252E", "stroke", 8)); c.drawLine(0, 0, 38, 10, P("#22252E", "stroke", 6))
    rpaper(c, 690, 600, 110, 140, 6, "#7A4A2A", depth=6); rpaper(c, 702, 612, 86, 116, 4, "#F4A9B8", depth=0, shadow=False)
    cpaper(c, 745, 660, 26, "#FFE08A", depth=0, shadow=False)
    rpaper(c, 830, 620, 120, 100, 6, "#7A4A2A", depth=6); rpaper(c, 842, 632, 96, 76, 4, "#BFE6F7", depth=0, shadow=False)
    paper(c, poly_path([(852, 700), (890, 650), (928, 700)]), "#6BB85A", depth=0, shadow=False)
    for k in range(7):
        rpaper(c, 650 + k * 44, 1150, 34, 150, 14, "#E9E2D6", depth=6)
    rpaper(c, 70, 1220, 120, 110, 18, "#C86A3A", depth=8)
    for k in range(5):
        a = -1.9 + k * .45 + .05 * math.sin(t * 1.5 + k)
        paper(c, oval_path(130 + math.cos(a) * 80, 1200 + math.sin(a) * 90, 30, 64), "#5FA850", depth=4)
    # floor items stay above the caption band (y 1500-1650) or below it, and low-contrast
    paper(c, oval_path(560, 1420, 470, 70), "#D9534F", depth=4)
    paper(c, oval_path(560, 1420, 380, 50), "#F2C14E", depth=0, shadow=False)
    for (x, y, cl) in ((140, 1820, "#3B7DB8"), (220, 1840, "#6BB85A"), (175, 1760, "#FFC233"), (930, 1810, "#E8503A")):
        rpaper(c, x - 34, y - 34, 68, 68, 8, cl, depth=6)


def room_rays(c, t, X):
    """Soft sun beams from the window (vkitchen window at 636..944 x 216..484) with drifting dust."""
    for k, (a, w0) in enumerate(((85, 90), (60, 140), (45, 200))):
        x0 = 660 + k * 110
        c.drawPath(poly_path([(x0, 484), (x0 + 120, 484), (x0 - 360 + w0, 1480), (x0 - 360 - w0 * .3, 1480)]), P("#FFF3C4", a=a))
    for k in range(16):
        u = (t * .08 + k * .137) % 1
        x = 700 - u * 380 + 60 * math.sin(k * 3.1 + t * .7); y = 520 + u * 900 + (k * 37) % 90
        c.drawCircle(x, y, 4 + k % 3, P("#FFFBE6", a=170))


def vkitchen(c, t, X, shelf=True, props=True):
    wall(c, X.W, X.H, "#F9E7C0", "#F0D6A2", 110)
    rpaper(c, 620, 200, 340, 300, 14, "#7A4A2A", depth=12)
    rpaper(c, 636, 216, 308, 268, 8, "#BFE8F7", depth=0, shadow=False)
    cpaper(c, 860, 290, 30, "#FFE08A", depth=0, shadow=False, edge=False)
    c.drawLine(790, 216, 790, 484, P("#7A4A2A", "stroke", 7)); c.drawLine(636, 350, 944, 350, P("#7A4A2A", "stroke", 7))
    if "glow" in ROOM_LAYERS: room_glow_back(c, t, X)
    if shelf:
        rpaper(c, 60, 540, 440, 22, 6, "#9E6B3F", depth=8)
        for i, (cl, h_) in enumerate((("#E8503A", 70), ("#FFC233", 90), ("#6BB85A", 60))):
            rpaper(c, 90 + i * 130, 540 - h_, 80, h_, 12, cl, depth=6)
    table(c, X.W, X.H, 1320)
    if props and "props" in ROOM_LAYERS: room_props(c, t, X, shelf)   # props=False for a scene whose wall is busy
    if "glow" in ROOM_LAYERS: room_glow_front(c, t, X)
    if "rays" in ROOM_LAYERS: room_rays(c, t, X)


# ================================================================== SHORT A : TEETH
@vshot("a", "a_open", ["a_hook"])
def a_open(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#F4A9B8", shader=rgrad(X.W / 2, 800, 1300, "#FFD0DA", "#E58BA0")))
    # clock ring with 5 chocolate snacks
    with T(c, X.W / 2, 560, 1.0):
        cpaper(c, 0, 0, 300, "#FFF8EA", depth=16)
        for k in range(12):
            a = k * math.pi / 6
            c.drawLine(math.cos(a) * 250, math.sin(a) * 250, math.cos(a) * 280, math.sin(a) * 280, P("#8A7A66", "stroke", 6))
        for i in range(5):
            ti = 0.5 + i * 0.55
            e = ebounce(prog(t, ti, ti + .45))
            if t < ti: continue
            ang = -math.pi / 2 + i * 2 * math.pi / 5
            choc_piece(c, math.cos(ang) * 190, math.sin(ang) * 190 - (1 - e) * 300, .9 * e + .01, rot=i * 20)
        hand = clamp(t / 4.0) * 2 * math.pi
        c.drawLine(0, 0, 150 * math.sin(hand), -150 * math.cos(hand), P("#E8503A", "stroke", 12))
        cpaper(c, 0, 0, 16, "#2A2230", depth=0, shadow=False)
    text(c, "ONE DAY", X.W / 2, 160, 80, "#FFFFFF", shadow=6)
    # tooth under attack
    tooth(c, X.W / 2, 1480, 1.5, chalk=eio(prog(t, 2.6, X.dur)) * .8, t=t)
    for k in range(5):
        u = prog(t, 1.5 + k * .35, 2.2 + k * .35)
        ang = k * 1.3 + 0.4
        gx = X.W / 2 + math.cos(ang) * 330 * (1 + (1 - eout(u)) * 2); gy = 1180 + math.sin(ang) * 120 - 60
        if u > 0: germ(c, gx, gy, 1.2 * eout(u), t, ph=k)


@vshot("a", "a_why", ["a_1"])
def a_why(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE0E4", shader=vgrad(0, 0, 0, X.H, "#FFF0F0", "#F3B7C4")))
    tooth(c, X.W / 2, 1420, 1.75, chalk=eio(prog(t, 3.0, X.dur)) * .9, t=t)
    for k, dx in enumerate((-120, 0, 120)):
        e = ebounce(prog(t, .3 + k * .25, .85 + k * .25))
        if t > .3 + k * .25:
            with T(c, X.W / 2 + dx * 1.6, 840 - (1 - e) * 600, 1.0, rot=dx * .15):
                rpaper(c, -40, -40, 80, 80, 8, "#FFFFFF", depth=6)
    for k in range(6):
        u = prog(t, 1.2 + k * .3, 1.8 + k * .3)
        if u > 0:
            side = -1 if k % 2 == 0 else 1
            germ(c, X.W / 2 + side * (230 + (k // 2) * 40), 900 + (k // 2) * 160 - 30 * abs(math.sin(t * 3 + k)), 1.7 * eout(u), t, ph=k)
    for k in range(12):
        ti = 2.2 + k * .35
        if t < ti: continue
        v = prog(t, ti, ti + 1.3); ang = k * 2.4
        drop(c, X.W / 2 + math.cos(ang) * 330 * (.4 + v * .6), 1050 + math.sin(ang) * 260 * (.5 + v * .5), 1.3, "#E8503A", a=int(255 * (1 - v * .5)))
    label(c, "germs eat sugar → ACID", X.W / 2, 190, 56, a=int(255 * eout(prog(t, .6, 1.0))))
    label(c, "acid softens the tooth", X.W / 2, 330, 52, color="#FFE1DD", a=int(255 * eout(prog(t, 3.0, 3.4))))


@vshot("a", "a_wave", ["a_2"])
def a_wave(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE9E4", shader=vgrad(0, 0, 0, X.H, "#FFF3EE", "#FAD2D0")))
    now = prog(t, 0.8, X.dur - 0.5)
    e = ebounce(prog(t, .1, .7))
    choc_bar(c, X.W / 2, 240 - (1 - e) * 400, 1.6)
    wave_panel(c, 50, 480, 980, 760, [0.08], now, "SOUR MOUTH")
    if now > .15:
        bx0, bx1 = 50 + 30 + 0.08 * (980 - 60), 50 + 30 + 0.55 * (980 - 60); by = 480 + 54 + (760 - 94) + 20
        c.drawLine(bx0, by, bx1, by, P("#3B2616", "stroke", 5)); c.drawLine(bx0, by - 12, bx0, by + 12, P("#3B2616", "stroke", 5)); c.drawLine(bx1, by - 12, bx1, by + 12, P("#3B2616", "stroke", 5))
        label(c, "a long while", (bx0 + bx1) / 2, by + 90, 44, a=int(255 * eout(prog(now, .15, .22))))
    if now > .55:
        for k in range(9):
            q = ((t * .9 + k * .1) % 1.0)
            drop(c, 120 + k * 110, 560 + q * 600, .7, "#6EC1F0", a=int(190 * (1 - q)))
        label(c, "spit washes it back", X.W / 2, 1370, 52, a=int(255 * eout(prog(now, .55, .62))))


@vshot("a", "a_pile", ["a_3"])
def a_pile(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#E8F1F5", shader=vgrad(0, 0, 0, X.H, "#F5FAFB", "#D3E3EA")))
    now = prog(t, 0.6, X.dur - 0.8)
    show1 = ebounce(prog(t, .1, .7)); show2 = ebounce(prog(t, 3.2, 3.9))
    wave_panel(c, 50, 130 - (1 - show1) * 800, 980, 520, [.12], min(now * 2.2, 1.0), "SNACK ONCE", show_labels=False)
    if t > 3.0:
        wave_panel(c, 50, 700 - (1 - show2) * 1200, 980, 520, [.1, .24, .38, .52, .66, .8], clamp((t - 3.5) / max(1.0, X.dur - 4.6)), "SNACK ALL DAY", show_labels=False)
    tooth(c, 240, 1420, .5, chalk=0.0)
    tooth(c, 800, 1420, .5, chalk=eio(prog(t, 5.0, X.dur)), cavity=eio(prog(t, X.dur - 2.0, X.dur)) * .9, wobble=wob(t, 6, 1.5) * (t > 6))
    label(c, "calm", 240, 1290, 44, a=int(255 * eout(prog(t, 2, 2.4))))
    label(c, "no calm", 800, 1290, 44, color="#FFE1DD", a=int(255 * eout(prog(t, 6.0, 6.4))))


@vshot("a", "a_often", ["a_4"])
def a_often(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFF1D6", shader=rgrad(X.W / 2, X.H / 2, 1300, "#FFFBEF", "#F2DDB0")))
    with T(c, X.W / 2, 760, 1.0):
        rpaper(c, -440, -330, 880, 660, 40, "#FFFFFF", depth=22)
        text(c, "NOT JUST", 0, -150, 80, "#8A7A66")
        text(c, "HOW MUCH", 0, -50, 100, "#8A7A66")
        c.drawLine(-360, -80, 360, -80, P("#E8503A", "stroke", 12, a=int(255 * prog(t, .3, .7))))
        k = eback(prog(t, .8, 1.4))
        text(c, "HOW OFTEN", 0, 160, 130 * k, "#E8503A")
    for i in range(6):
        e = eout(prog(t, 1.2 + i * .12, 1.6 + i * .12))
        choc_piece(c, 170 + i * 150, 1380 - (1 - e) * 100 + 20 * math.sin(t * 4 + i), .9 * e)
    clock_y = 1560
    with T(c, X.W / 2, clock_y, 1.0):
        cpaper(c, 0, 0, 90, "#FFFFFF", depth=8)
        c.drawLine(0, 0, 60 * math.sin(t * 5), -60 * math.cos(t * 5), P("#E8503A", "stroke", 8))


@vshot("a", "a_end", ["a_mia", "a_leo"])
def a_end(c, t, X):
    ma, la = X.b["a_mia"], X.b["a_leo"]
    vkitchen(c, t, X)
    # Mia holds the chocolate like a trophy, at the table
    plate(c, 330, 1330, 230, 50)
    kid(c, 330, 1480, 1.7, "mia", "big", arm_l=(40, .3), arm_r=(165, 1), bob=wob(t, 1.4, 6), look=(.3, -.3))
    with T(c, 500, 760 + wob(t, 1.4, 6), 1.0, rot=10):
        choc_bar(c, 0, 0, 1.3)
        for k in range(5):
            spark(c, math.cos(t * 2 + k * 1.3) * 130, math.sin(t * 2 + k * 1.3) * 80, .4, rot=t * 80, a=200)
    # Leo hides the snack jar on the high shelf
    u = prog(t, la[0], la[0] + 2.4)
    jx = lerp(780, 270, eio(u)); jy = lerp(1160, 480, eio(u))
    kid(c, 800, 1480, 1.5, "leo", "smile" if u < .1 else "big", arm_l=(150, 1) if u > .05 else (20, 0), arm_r=(20, 0), look=(-.5, -.2), flip=False)
    with T(c, jx, jy, .6):
        rpaper(c, -80, -140, 160, 170, 20, "#BFE8F7", depth=8)
        rpaper(c, -66, -176, 132, 40, 10, "#E8503A", depth=4)
        for q in range(3): choc_piece(c, -30 + q * 30, -50, .8, rot=q * 20)
        text(c, "SNACKS", 0, -4, 28, "#3B2616") if False else None
    if t > ma[0] + .2:
        label(c, "dessert, at the table", X.W / 2, 220, 56, a=int(255 * eout(prog(t, ma[0] + .2, ma[0] + .6))))


# ================================================================== SHORT B : SAILORS
@vshot("b", "b_open", ["b_hook"])
def b_open(c, t, X):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FBD9A6", shader=vgrad(0, 0, 0, X.H, "#FFEBC8", "#F7B98A")))
    cpaper(c, 820, 330, 90, "#FFF3C4", depth=0, shadow=False, edge=False)
    sea(c, X.W, X.H, 900, t)
    sailing_ship(c, 540, 1180, 1.05, t)
    # food chips + teeth chip
    e1 = ebounce(prog(t, 1.2, 1.7)); e2 = ebounce(prog(t, 2.6, 3.1))
    with T(c, 280, 330, e1 + .01):
        rpaper(c, -230, -60, 460, 120, 30, "#4DA844", depth=10); text(c, "FOOD ✓", 0, 24, 66, "#FFFFFF") if False else text(c, "FOOD: ENOUGH", 0, 24, 54, "#FFFFFF")
    with T(c, 700, 480, e2 + .01):
        rpaper(c, -250, -60, 500, 120, 30, "#E8503A", depth=10); text(c, "TEETH: FALLING", 0, 24, 54, "#FFFFFF")
    sailor(c, 700, 1090, 1.15, "ouch", t, flip=True)
    # falling tooth
    u = (t * .7) % 1.0
    if t > 3.0:
        with T(c, 600 + 40 * math.sin(t * 3), 560 + u * 800, .5, rot=u * 400):
            paper(c, rrect_path(-40, -50, 80, 100, 26), "#FFFDF4", depth=4)
    label(c, "3 months at sea", X.W / 2, 160, 60, a=int(255 * eout(prog(t, .2, .6))))


@vshot("b", "b_food", ["b_1"])
def b_food(c, t, X):
    wall(c, X.W, X.H, "#D8B98A", "#CBAA78", 110)
    rpaper(c, 0, 1100, X.W, 900, 0, "#7A5230", depth=14)
    for i in range(3):
        e = ebounce(prog(t, .3 + i * .3, .8 + i * .3))
        with T(c, 250 + i * 290, 1020 - (1 - e) * 700, 1.4, rot=i * 8 - 8):
            rpaper(c, -52, -52, 104, 104, 10, "#D9B26A", depth=6)
            for (a_, b_) in ((-20, -20), (20, -20), (-20, 20), (20, 20)): c.drawCircle(a_, b_, 4, P("#A9803E"))
    for i in range(2):
        e = ebounce(prog(t, 1.4 + i * .3, 1.9 + i * .3))
        with T(c, 360 + i * 380, 1280 - (1 - e) * 700, 1.4, rot=i * 6):
            paper(c, smooth_path([(-70, -18), (-30, -46), (40, -40), (74, -6), (40, 36), (-40, 40), (-70, -18)], close=True), "#C0584A", depth=6)
            for k in range(4): c.drawLine(-50 + k * 28, -30, -40 + k * 28, 30, P("#E6A39A", "stroke", 4))
    label(c, "hard biscuits + salted meat", X.W / 2, 230, 50, a=int(255 * eout(prog(t, 1.0, 1.4))))
    if t > 2.8:
        e = eback(prog(t, 2.8, 3.3))
        food_orange(c, 330, 560, 1.8 * e); food_strawberry(c, 650, 590, 1.5 * e); food_broccoli(c, 880, 580, 1.0 * e)
        if t > 3.5:
            k = prog(t, 3.5, 4.0)
            c.drawLine(120, 380, 120 + 840 * k, 380 + 360 * k, P("#E8222A", "stroke", 22))
        label(c, "no fresh fruit", X.W / 2, 860, 56, a=int(255 * eout(prog(t, 3.6, 4.0))))
    sailor(c, 540, 1760, 1.5, "tired", t) if False else None


@vshot("b", "b_vc", ["b_2"])
def b_vc(c, t, X):
    dark_wall(c, X, t, "#5A3A3A")
    lab = ebounce(prog(t, .2, .8))
    with T(c, X.W / 2, 230, lab + .01):
        rpaper(c, -400, -80, 800, 160, 36, "#FF9A2E", depth=12)
        icon_orange(c, -300, 0, .9); text(c, "VITAMIN C", 60, 24, 78, "#FFFFFF")
    label(c, "your body can't make it", X.W / 2, 440, 50, a=int(255 * eout(prog(t, 1.2, 1.6))))
    wall_in = eout(prog(t, 1.8, 2.8))
    stop = eio(prog(t, 6.0, 7.5))
    c.save(); c.translate(0, (1 - wall_in) * 1100)
    thread_wall(c, 100, 660, 880, 520, broken=stop * .5, sag=stop * .3, t=t, cols=6, rows=5)
    worker(c, 760, 1500, 1.7, t, spin=1.0 - stop, badge=stop < .5, slump=stop * .8)
    label(c, "spins the threads that hold gums together", X.W / 2, 1300, 40, a=int(255 * eout(prog(t, 3.8, 4.2))))
    c.restore()


@vshot("b", "b_scurvy", ["b_3"])
def b_scurvy(c, t, X):
    dark_wall(c, X, t, "#2A3A5E")
    wk = eio(prog(t, .4, 6.0))
    cal_card(c, 300, 260, .9, "WEEK %d" % (1 + int(wk * 9)), color="#4FA3E0")
    sailor(c, 760, 940, 1.5, "tired", t)
    tank_glass(c, 760, 760, 90, 110, 1.0 - .98 * wk, t) if False else None
    mu = eio(prog(t, 1.4, 7.0))
    mouth_cutaway(c, X.W / 2, 1230, 1.28, swell=mu, bleed=mu, loose=eio(prog(t, 4.0, 7.5)), t=t)
    if t > 6.0:
        label(c, "SCURVY", 760, 290, 100, color="#FFE1DD", ink="#B21E2A", a=int(255 * eout(prog(t, 6.0, 6.4))))


@vshot("b", "b_shelf", ["b_4"])
def b_shelf(c, t, X):
    sp0 = eio(prog(t, .6, 2.6))
    factory_wall(c, X.W, X.H, t, dark=True)
    plank(c, 30, 1050, 820)
    for i, k in enumerate(("energy", "protein", "iron")):
        nbox(c, 180 + i * 360, 820, k, LEVEL[k], s=1.2, name_a=1 - 0.85 * sp0)
    nbox(c, 360, 1380, "calcium", LEVEL["calcium"], s=1.2, name_a=1 - 0.85 * sp0); nbox(c, 720, 1380, "fiber", LEVEL["fiber"], s=1.2, name_a=1 - 0.85 * sp0)
    plank(c, 30, 1050, 1380)
    sp = eio(prog(t, .6, 2.6))
    cx_, cy_ = 900, 1100
    nbox(c, 900, 1380, "vitc", 0.0, s=1.0, tilt=wob(t, 8, 2.5) if t > 2.4 else 0)
    rad = lerp(1900, 330, sp)
    lay = skia.Path(); lay.addRect(skia.Rect.MakeWH(X.W, X.H)); lay.addCircle(900, 1230, rad); lay.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(lay, P("#06090F", a=int(225 * sp)))
    if t > 2.6:
        text(c, "SAME EMPTY BOX", X.W / 2, 400, 90 * eback(prog(t, 2.6, 3.2)), "#FFC233", shadow=6)
    label(c, "chocolate-only shelf", X.W / 2, 190, 52, a=int(255 * eout(prog(t, .1, .5))))


@vshot("b", "b_orange", ["b_end", "b_mia"])
def b_orange(c, t, X):
    ea, ma = X.b["b_end"], X.b["b_mia"]
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FBD9A6", shader=vgrad(0, 0, 0, X.H, "#FFEBC8", "#F7B98A")))
    sea(c, X.W, X.H, 1250, t)
    o = prog(t, .8, 2.2)
    pink = eio(prog(t, 2.2, 5.0))
    c.save(); c.translate(0, (1 - eout(prog(t, 1.4, 2.2))) * -700)
    mouth_cutaway(c, 540, 560, 1.05, swell=.8 * (1 - pink), bleed=.8 * (1 - pink), loose=0.0, pink=.5 + pink * .5, t=t)
    c.restore()
    if pink > .5:
        for k in range(8):
            spark(c, 540 + math.cos(t * 2 + k) * 440, 560 + math.sin(t * 2 + k * 1.3) * 230, .4 + .2 * math.sin(t * 5 + k), rot=t * 60, a=200)
    sailor(c, 300, 1480, 1.8, "ouch" if o < .8 else "happy", t)
    if o < 1:
        food_orange(c, lerp(900, 420, eout(o)), lerp(900, 1330, ein(o)), 1.3)
    elif t < ma[0]:
        food_orange(c, 420, 1330, 1.3)
    if t > ma[0]:
        kid(c, 800, 1560, 1.3, "mia", "big", arm_l=(20, 0), arm_r=(80, 1), look=(-.5, 0))
        food_orange(c, 520 + 30 * math.sin(t * 3), 1340, 1.0)
