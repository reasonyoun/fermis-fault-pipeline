"""L003 shots (long-form, 1920x1080). Each shot: fn(c, t, X) draws one frame; t = seconds since shot start.
X.W, X.H, X.b[beat] = (start, end) in shot seconds."""
import math, random
import art
from art import *
from comps import *

W, H = 1920, 1080
SHOTS = {}


def shot(name, beats):
    def deco(fn):
        SHOTS[name] = (beats, fn); return fn
    return deco


class Ctx:
    def __init__(s, W_, H_, b, dur, vertical=False):
        s.W, s.H, s.b, s.dur, s.vertical = W_, H_, b, dur, vertical

    def at(s, bid, dt=0.0): return s.b[bid][0] + dt
    def fr(s, bid, f): a, b = s.b[bid]; return a + (b - a) * f
    def u(s, bid, t, f0=0.0, f1=1.0): a, b = s.b[bid]; return prog(t, a + (b - a) * f0, a + (b - a) * f1)


# ------------------------------------------------------------------ shared
def kitchen(c, t, X, tint=None):
    W_, H_ = X.W, X.H
    wall(c, W_, H_, "#F9E7C0", "#F0D6A2")
    # window
    rpaper(c, 1330, 130, 380, 330, 14, "#7A4A2A", depth=12)
    rpaper(c, 1348, 148, 344, 294, 8, "#BFE8F7", depth=0, shadow=False)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(1348, 148, 344, 294))
    for i, cl in enumerate(("#8ED081", "#6BB85A")):
        pts = [(x, 380 + i * 34 + 14 * math.sin(x / 90 + i)) for x in range(1300, 1760, 40)]
        pp = smooth_path(pts); pp.lineTo(1760, 460); pp.lineTo(1300, 460); pp.close(); c.drawPath(pp, P(cl))
    cpaper(c, 1620, 220, 34, "#FFE08A", depth=0, shadow=False, edge=False)
    c.restore()
    c.drawLine(1520, 148, 1520, 442, P("#7A4A2A", "stroke", 8)); c.drawLine(1348, 295, 1692, 295, P("#7A4A2A", "stroke", 8))
    # hanging shelf with jars
    rpaper(c, 150, 300, 560, 24, 6, "#9E6B3F", depth=8)
    for i, (cl, h_) in enumerate((("#E8503A", 80), ("#FFC233", 100), ("#6BB85A", 70), ("#4FA3E0", 90))):
        rpaper(c, 190 + i * 130, 300 - h_, 80, h_, 12, cl, depth=6)
    table(c, W_, H_, 820)


def paper_mia(c, x, y, s=1.0, door=0.0, t=0.0, slump=0.0, look=(0, 0), bob=0.0, mouth="smile", cart=True, sad=False, lean=0.0):
    art.CARDBOARD[0] = True
    if cart:
        with T(c, x, y, s):
            rpaper(c, -110, -4, 220, 24, 8, "#B88A55", depth=6)
            for wx in (-70, 70):
                cpaper(c, wx, 26, 20, "#4A3A2E", depth=4); cpaper(c, wx, 26, 8, "#B9B2A8", depth=0, shadow=False, edge=False)
    kid(c, x, y + bob * s, s, "mia", mouth, look=look, bob=0, lean=lean + slump * 6, sad=sad, arm_l=(10 + slump * 8, 0), arm_r=(10 + slump * 8, 0), cheeks=False)
    with T(c, x, y + bob * s, s, rot=lean + slump * 6):
        f = math.cos(clamp(door) * math.pi * 0.85)
        if door > 0.02:
            rpaper(c, -34, -208, 68, 62, 8, "#1D1510", depth=0, shadow=False, edge=False)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-34, -208, 68, 62), 8, 8), P("#FFC233", a=int(90 * door), blur=14))
        with T(c, -34, -177, 1.0, sx=1.0):
            c.save(); c.scale(f, 1)
            rpaper(c, 0, -31, 68, 62, 8, "#CFA56B" if False else "#D9B27C", depth=4)
            cpaper(c, 54, 0, 5, "#8A6236", depth=1)
            c.restore()
    art.CARDBOARD[0] = False


def speech(c, x, y, s, w, tail=(0, 40), size=40, a=1.0, color="#FFFFFF"):
    f = font(size); tw = f.measureText(s); w = max(w, tw + 56)
    def fn():
        p = poly_path([(x - 14, y + 30), (x + 14, y + 30), (x + tail[0], y + 30 + tail[1])])
        paper(c, rrect_path(x - w / 2, y - 40, w, 70, 24), color, depth=8)
        paper(c, p, color, depth=0, shadow=False, edge=False)
        c.drawString(s, x - tw / 2, y + 12, f, P("#22252E"))
    with_alpha(c, a, fn)


def burst(c, x, y, r, color, s_text, size, rot=0.0, a=1.0):
    def fn():
        pts = []
        for i in range(24):
            ang = i * math.pi / 12; rr = r if i % 2 == 0 else r * .72
            pts.append((math.cos(ang) * rr, math.sin(ang) * rr))
        with T(c, x, y, 1.0, rot=rot):
            paper(c, poly_path(pts), color, depth=8)
            text(c, s_text, 0, size * .34, size, "#2A2230")
    with_alpha(c, a, fn)


def corner_mia(c, X, t, x=250, s=0.62, **kw):
    kid(c, x, X.H + 20, s, "mia", **kw)


def corner_leo(c, X, t, x=None, s=0.62, **kw):
    kid(c, (x if x is not None else X.W - 250), X.H + 20, s, "leo", **kw)


def wipe_in(c, X, u, color="#FFF1D6"):
    """Paper strip sweeping across the frame (u 0..1)."""
    if u <= 0 or u >= 1: return
    x = lerp(-300, X.W + 300, u)
    c.drawRect(skia.Rect.MakeLTRB(x - 220, 0, x + 220, X.H), P(color))
    c.drawRect(skia.Rect.MakeLTRB(x - 232, 0, x - 220, X.H), P("#000000", a=40))


def sparkle_field(c, t, X, n=14, seed=2, color="#FFE08A"):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(0, X.W); y = rnd.uniform(0, X.H * .7); ph = rnd.random()
        k = (math.sin(t * 2.2 + ph * 6.3) + 1) / 2
        spark(c, x, y, 0.35 + k * .5, rot=t * 40 * (1 if i % 2 else -1), a=int(255 * k), color=color)


def cam(c, X, cx, cy, s, ox=None, oy=None):
    """Zoom about (cx,cy) of the frame, optionally shifting the focus point to (ox,oy) on screen."""
    ox = X.W / 2 if ox is None else ox; oy = X.H / 2 if oy is None else oy
    c.translate(ox, oy); c.scale(s, s); c.translate(-cx, -cy)


# ------------------------------------------------------------------ 1. hook
@shot("hook", ["hook1"])
def s_hook(c, t, X):
    L = X.dur; cut = L * 0.56
    if t < cut + 0.1:
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFD9C2", shader=rgrad(X.W / 2, X.H / 2, 1100, "#FFEBD6", "#F6A98A")))
        sparkle_field(c, t, X, 22)
        # Mia hugging a tower of bars
        n = 9
        for i in range(n):
            ti = 0.3 + i * 0.28
            u = ebounce((t - ti) / 0.55)
            if t < ti: continue
            yy = 880 - i * 72 - (1 - u) * 600
            choc_bar(c, 1080 + math.sin(i * 1.7) * 16, yy, 2.0, rot=math.sin(i * 2.3) * 4 + wob(t, .8, 1.2, i))
        kid(c, 640, 1010, 1.55, "mia", "big", arm_l=(120 + wob(t, 1.5, 10), 1), arm_r=(120 + wob(t, 1.5, 10, 1), 1), bob=wob(t, 1.4, 10), look=(0.5, 0))
        # 7 DAYS card slam
        tc = cut - 1.5
        pop = ebounce(prog(t, tc, tc + 0.5))
        shake = 0.0 if t < tc + .35 or t > tc + .7 else wob(t, 30, 10)
        if t >= tc:
            with T(c, shake, shake * .6):
                cal_card(c, 1500, 330, 1.05 + (1 - pop) * 1.2, "7 DAYS", pop=1.0, color="#E8503A")
    if t > cut - 0.2:
        u = prog(t, cut - 0.2, cut + 0.35)
        if u < 1:
            sea_bg = lambda: None
        # ship scene
        c.save()
        if u < 1: c.clipRect(skia.Rect.MakeLTRB(lerp(-X.W, 0, 1) + (1 - eio(u)) * X.W, 0, X.W, X.H)) if False else None
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FBD9A6", shader=vgrad(0, 0, 0, X.H, "#FFE9C6", "#F7B98A")))
        cpaper(c, 1500, 250, 90, "#FFF3C4", depth=0, shadow=False, edge=False)
        sea(c, X.W, X.H, 640, t)
        zoom = 1.0 + 0.05 * prog(t, cut, L)
        with T(c, 0, 0):
            sailing_ship(c, 760, 700, 1.25 * zoom, t)
        sailor(c, 1300, 905, 1.35, "ouch", t, flip=True)
        qa = prog(t, cut + 1.2, cut + 1.6)
        if qa > 0:
            text(c, "?", 1230, 560 - 20 * ebounce(qa), 150 * eback(qa), "#E8503A", shadow=6)
        c.restore()
        if u < 1:
            wipe_in(c, X, u)


# ------------------------------------------------------------------ 2. deal
@shot("deal", ["deal1", "deal2", "deal3"])
def s_deal(c, t, X):
    a2, b2 = X.b["deal2"]; a3, b3 = X.b["deal3"]
    zin = eio(prog(t, a3 + 1.2, a3 + 6.0))
    inside = t > a3 + 6.4
    if not inside:
        c.save()
        if zin > 0:
            cam(c, X, lerp(X.W / 2, 1560, zin), lerp(X.H / 2, 640, zin), lerp(1.0, 3.4, zin))
        kitchen(c, t, X)
        # Mia + contract
        kid(c, 430, 905, 1.25, "mia", "big" if t < a2 else "open", arm_l=(40, .3), arm_r=(150 if t < a2 else 30, .6), bob=wob(t, 1.3, 5), look=(.4, 0))
        cu = ebounce(prog(t, 0.3, 0.9))
        if t > 0.3:
            with T(c, 900, 850 - (1 - cu) * 500, 1.0, rot=-4):
                rpaper(c, -190, -120, 380, 240, 10, "#FFFDF4", depth=10)
                text(c, "ONLY CHOCOLATE", 0, -30, 44, "#2A2230")
                text(c, "1 WEEK", 0, 22, 70, "#E8503A")
                line(c, [(-150, 90), (-100, 60), (-70, 96), (-30, 64), (10, 92)], "#1F2A5C", 5)
                choc_bar(c, 150, 70, .45, rot=10)
        # Leo shakes head, wheels cardboard Mia in
        lx = 1180
        sh = wob(t, 3.0, 7) if a2 < t < a2 + 2.2 else 0
        kid(c, lx, 905, 1.25, "leo", "flat" if a2 < t < a2 + 2.5 else "smile", arm_l=(20, 0), arm_r=(60 if t > a2 + 2 else 20, .3), lean=sh * .4, look=(-.5, 0), sweat=a2 < t < a2 + 2.5)
        pm_x = lerp(2250, 1560, eout(prog(t, a2 + 1.6, a2 + 3.4)))
        door = eio(prog(t, a3 + 3.2, a3 + 5.4))
        paper_mia(c, pm_x, 905, 1.15, door=door, t=t, bob=0, mouth="flat")
        if t > a2 + 1.0:
            label(c, "Pretend experiment · Please don't try this at home", 960, 90, 40, a=int(255 * eout(prog(t, a2 + 1.0, a2 + 1.4))))
        c.restore()
    else:
        u = t - (a3 + 6.4)
        factory_wall(c, X.W, X.H, t)
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE9A0", a=int(255 * (1 - eout(prog(u, 0, .5))))))
        # conveyor with chocolate going into furnace; builders on the right
        rpaper(c, 100, 640, 760, 40, 14, "#4A4A55", depth=10)
        for i in range(12):
            bx = 120 + ((i * 70 + t * 90) % 740)
            c.drawRect(skia.Rect.MakeXYWH(bx, 646, 10, 28), P("#33333B"))
        for k in range(4):
            px = 160 + ((k * 190 + t * 90) % 720)
            choc_piece(c, px, 612, .7, rot=(k * 17) % 9 - 4)
        rpaper(c, 780, 360, 300, 320, 22, "#7A4A3A", depth=14)
        rpaper(c, 830, 470, 200, 150, 14, "#2A1A14", depth=0, shadow=False)
        icon_flame(c, 930, 520 - 6 * math.sin(t * 8), 1.1 + .08 * math.sin(t * 9))
        for k in range(3):
            spark(c, 900 + k * 40, 450 - ((t * 60 + k * 40) % 120), .4, color="#FFB347", a=200)
        label(c, "BURN FUEL → GO!", 600, 300, 52, a=int(255 * eout(prog(u, 1.2, 1.6))))
        # right: building crew with a wall
        thread_wall(c, 1280, 520, 520, 300, sag=0, t=t, cols=5, rows=3)
        for k, (wx, ph) in enumerate(((1200, 0), (1400, .4), (1700, .8))):
            worker(c, wx, 905, .85, t + ph, 1.0, badge=k == 1)
        for k, ic in enumerate((icon_brick, icon_nail, icon_bone)):
            ic(c, 1300 + k * 200, 450 + 12 * math.sin(t * 3 + k), .6)
        label(c, "USE PARTS → FIX & BUILD!", 1480, 400, 46, a=int(255 * eout(prog(u, 3.0, 3.4))))


# ------------------------------------------------------------------ 3. shelf (guess, fill, limit)
def shelf_pos(i): return 230 + i * 250


@shot("shelf", ["guess1", "guess2", "fill1", "fill2", "fill3"])
def s_shelf(c, t, X):
    g1 = X.b["guess1"]; g2 = X.b["guess2"]; f1 = X.b["fill1"]; f2 = X.b["fill2"]; f3 = X.b["fill3"]
    pan = eio(prog(t, f3[0] + 0.2, f3[0] + 2.2))
    factory_wall(c, X.W, X.H, t)
    c.save(); c.translate(-pan * 820, 0)
    plank(c, 40, 3000, 760)
    # fills over guess2 (pieces) and fill1 (highlight each box)
    fill_start = g2[0] + 3.0
    fillu = {}
    order = ["energy", "iron", "protein", "calcium", "fiber", "vitc"]
    for i, k in enumerate(order):
        fillu[k] = eio(prog(t, fill_start + i * 0.55, fill_start + 2.6 + i * 0.55))
    # fill1: spotlight cycling through boxes
    fl = f1[0] + 0.3; span = (f1[1] - f1[0] - 0.6)
    focus = None
    if f1[0] <= t < f1[1] + 1.0:
        seg = [(0.0, 0.2, "energy"), (0.2, 0.4, "iron"), (0.4, 0.62, "protein"), (0.62, 1.0, "calcium")]
        for (a_, b_, k) in seg:
            if prog(t, fl + span * a_, fl + span * b_) > 0 and t < fl + span * b_:
                focus = k
        if t >= fl + span * 0.8: focus = "fiberbone"
    for i, k in enumerate(order):
        x = shelf_pos(i)
        enter = ebounce(prog(t, 0.3 + i * 0.45, 0.9 + i * 0.45))
        if t < 0.3 + i * 0.45: continue
        lvl = LEVEL[k] * fillu[k]
        dim = 0.0
        if focus is not None:
            on = (focus == k) or (focus == "fiberbone" and k in ("calcium", "fiber"))
            dim = 0.0 if on else 0.65
        glow = 1.0 if (focus is not None and dim == 0) else 0.0
        nbox(c, x, 760 - (1 - enter) * 760, k, lvl, s=1.2, glow=glow, dim=dim)
    # jars
    jt = max(0.0, t - f3[0])
    jv = eout(prog(t, f3[0] + 2.0, f3[0] + 6.0))
    sj = sugar_jar(c, 1930, 760, 1.05, level=3.9 * jv, t=t, spill=0.0) if t > f3[0] - 1.5 else None
    butter_tub(c, 2400, 760, 1.05, level=3.0 * jv, t=t) if t > f3[0] - 1.5 else None
    # funnel + falling pieces during guess2
    if g2[0] < t < f1[0] + 4:
        fx = 900
        paper(c, poly_path([(fx - 150, 70), (fx + 150, 70), (fx + 40, 190), (fx - 40, 190)]), "#B9C2CC", depth=10)
        rpaper(c, fx - 30, 186, 60, 36, 6, "#9AA3AD", depth=6)
        for j in range(18):
            ts = g2[0] + 1.2 + j * 0.2
            if t < ts: continue
            u = (t - ts) / 0.9
            if u > 1: continue
            tgt = shelf_pos(j % 6)
            px = lerp(fx, tgt, eio(u)); py = lerp(220, 620, ein(u)) - 120 * math.sin(u * math.pi)
            choc_piece(c, px, py, .55, rot=u * 240)
        cvx = fx + 220
    # header sign + what-is-in-focus note
    rpaper(c, 560, 28, 800, 74, 20, "#C99A62", depth=10)
    text(c, "PAPER MIA'S PARTS SHELF", 960, 80, 46, "#3B2616")
    if focus is not None:
        note = {"energy": "ENERGY: all the way full", "iron": "IRON: almost full", "protein": "PROTEIN: most of the way", "calcium": "", "fiberbone": "CALCIUM + FIBER: about half"}.get(focus, "")
        if note:
            label(c, note, 960, 330, 52)
    # thought bubble: Mia's guess, boxes flicker empty
    if g1[0] + 1.0 < t < g2[0] + 0.5:
        with_alpha(c, eout(prog(t, g1[0] + 1.0, g1[0] + 1.4)), lambda: [
            label(c, "only the flame box fills...?", 960, 190, 52)])
    c.restore()
    # characters
    mia_in = eout(prog(t, g1[0], g1[0] + .6))
    if t < g2[0]:
        with_alpha(c, mia_in, lambda: kid(c, 200, X.H + 30, .6, "mia", "smile", arm_l=(150, 1), arm_r=(30, 0), look=(.3, -.4)))
    if g2[0] - 0.3 < t < f2[0]:
        corner_leo(c, X, t, x=1700, s=.6, mouth="big", arm_l=(160 + wob(t, 1.5, 12), 1), arm_r=(20, 0), look=(-.5, -.3))
    if f2[0] - 0.2 < t < f3[0] + 1.2:
        bounce = abs(wob(t, 1.8, 18))
        kid(c, 200, X.H + 30, .6, "mia", "big", arm_l=(150, 1), arm_r=(150, 1), bob=-bounce)
    if t > f3[0] + .3:
        corner_leo(c, X, t, x=1700, s=.6, mouth="flat", arm_r=(170, 1), arm_l=(20, 0), look=(-.4, -.3))
    # caption-ish tags
    if f3[0] + 4.0 < t:
        rpaper(c, 760, 70, 400, 74, 18, "#E8503A", depth=8, alpha=int(255 * eout(prog(t, f3[0] + 4.0, f3[0] + 4.5))))
        text(c, "TOO MUCH!", 960, 124, 50, "#FFFFFF", a=int(255 * eout(prog(t, f3[0] + 4.0, f3[0] + 4.5))))
    # soft vignette to feel like spotlighting
    if focus is not None:
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#0B1220", a=40))
