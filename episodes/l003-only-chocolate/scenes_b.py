"""L003 long-form shots, part 2 (days 1-7, ship, ending)."""
import math, random
import art
from art import *
from comps import *
from scenes import shot, Ctx, kitchen, paper_mia, speech, burst, corner_mia, corner_leo, wipe_in, sparkle_field, cam, shelf_pos, SHOTS


def dark_wall(c, X, t, base="#243B4A"):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P(base, shader=vgrad(0, 0, 0, X.H, lighten(base, .12), darken(base, .15))))
    for i in range(0, X.W, 120):
        for j in range(0, X.H, 120):
            c.drawCircle(i + 60, j + 60, 3, P("#000000", a=40))


def day_card(c, X, t, a, label_, big_until=1.4, small=(190, 120)):
    """Calendar card: pops big, then shrinks to a corner badge."""
    if t < a: return
    u = t - a
    pop = ebounce(prog(u, 0, .5))
    k = eio(prog(u, big_until, big_until + .6))
    x = lerp(X.W / 2, small[0], k); y = lerp(X.H / 2 - 40, small[1], k); s = lerp(1.3, .5, k)
    cal_card(c, x, y, s * pop if pop < 1 else s, label_, pop=1.0 if pop >= 1 else pop)


def card_flip_seq(c, X, t, a, labels, per=.8):
    n = len(labels)
    for i, lb in enumerate(labels):
        s0 = a + i * per
        if t < s0 - 0.01: continue
        nxt = a + (i + 1) * per
        fl = prog(t, nxt - .18, nxt) if i < n - 1 else 0.0
        if fl >= 1: continue
        pop = ebounce(prog(t, s0, s0 + .35))
        cal_card(c, X.W / 2, X.H / 2 - 20, 1.35, lb, pop=max(pop, 0.01), flip=fl)


# ------------------------------------------------------------------ 4. day 1
@shot("day1", ["day1a", "day1b", "day1c"])
def s_day1(c, t, X):
    a1 = X.b["day1a"]; b1 = X.b["day1b"]; c1 = X.b["day1c"]
    if t < b1[0]:
        dark_wall(c, X, t, "#2F4B5E")
        fill = eio(prog(t, a1[0] + 1.6, a1[0] + 6.0))
        lvl = 4.6 * fill
        sugar_jar(c, 640, 960, 1.6, level=lvl, spill=prog(t, a1[0] + 5.0, a1[0] + 8.0), t=t)
        butter_tub(c, 1350, 960, 1.4, level=3.9 * eio(prog(t, a1[0] + 3.0, a1[0] + 7.0)), t=t)
        # cubes pouring in
        if 0 < fill < 1:
            for k in range(14):
                u = ((t * 1.6 + k * .21) % 1.0)
                with T(c, 640 + math.sin(k * 3.1) * 70, 80 + u * 380, 1.0, rot=u * 200 + k * 20):
                    rpaper(c, -14, -14, 28, 28, 4, "#FFFFFF", depth=2)
        if t > a1[0] + 5.0:
            burst(c, 1600, 330, 150, "#E8503A", "×4!", 90, rot=-8 + wob(t, 2, 3), a=eout(prog(t, a1[0] + 5.0, a1[0] + 5.5)))
        label(c, "sugar jar", 640, 90, 40, a=int(255 * eout(prog(t, 1.0, 1.3))))
        label(c, "heavy fat", 1350, 90, 40, a=int(255 * eout(prog(t, 3.0, 3.3))))
        day_card(c, X, t, 0.2, "DAY 1")
    else:
        kitchen(c, t, X)
        u = t - b1[0]
        n = int(clamp(u / 5.5) * 43)
        paper_mia(c, 1330, 905, 1.55, t=t, mouth="open")
        cube_pile(c, 620, 905, 52, n, t=t, drop_t=None)
        # knee line
        ky = 905 - 120
        pl = P("#E8222A", "stroke", 4); pl.setPathEffect(skia.DashPathEffect.Make([14, 9], 0))
        c.drawLine(180, ky, 1500, ky, pl)
        label(c, "knee height", 1050, ky - 26, 34, a=int(255 * eout(prog(u, 5.2, 5.6))))
        label(c, "one day of sugar, as cubes", 620, 120, 44, a=int(255 * eout(prog(u, .5, .9))))
        if t > c1[0]:
            kid(c, 330, 1010, 1.0, "mia", "open", arm_l=(150, 1), arm_r=(150, 1), bob=-abs(wob(t, 1.6, 12)), look=(.6, -.3))
        day_card(c, X, t, 0.0, "DAY 1", big_until=0, small=(190, 120))


# ------------------------------------------------------------------ 5. day 2
@shot("day2", ["day2a", "day2b", "day2c"])
def s_day2(c, t, X):
    a, b, cc = X.b["day2a"], X.b["day2b"], X.b["day2c"]
    if t < b[0]:
        kitchen(c, t, X)
        u = t - a[0]
        bounce = abs(math.sin(u * 4.0)) * 260 * (1 if u < 5 else 0.3)
        # spring under paper Mia
        x0 = 1250
        base_y = 905
        zz = []
        for i in range(8):
            zz.append((x0 + (-24 if i % 2 else 24), base_y - 20 - i * (10 + bounce * .04)))
        line(c, [(x0, base_y)] + zz, "#7C8794", 8, smooth=False)
        paper_mia(c, x0, base_y - bounce - 80, 1.2, t=t, mouth="big", cart=False)
        # energy bar
        rpaper(c, 1620, 220, 90, 600, 26, "#FFF8EA", depth=10)
        lev = clamp(eout(prog(u, .5, 4.0)))
        rpaper(c, 1632, 232 + 576 * (1 - lev), 66, 576 * lev, 18, "#FF8A3D", depth=0, shadow=False)
        icon_flame(c, 1665, 170, .6)
        for k in range(5):
            spark(c, 1660, 830 - ((u * 220 + k * 120) % 600), .3, color="#FFE08A", a=200)
        kid(c, 480, 1010, 1.15, "mia", "big", arm_l=(150, 1), arm_r=(150, 1), bob=-abs(wob(t, 1.6, 14)), look=(.6, 0))
        burst(c, 760, 300, 120, "#FFC233", "SUGAR RUSH!", 36, rot=-6 + wob(t, 2, 3), a=eout(prog(u, .4, .9)))
        day_card(c, X, t, 0.0, "DAY 2", big_until=0, small=(190, 120)) if False else None
        cal_card(c, 190, 120, .5, "DAY 2")
    elif t < cc[0]:
        # scientists combine studies -> verdict
        dark_wall(c, X, t, "#31405E")
        u = t - b[0]
        # pile of papers sliding in then merging into one big report
        rnd = random.Random(8)
        merge = eio(prog(u, 3.0, 5.0))
        for k in range(30):
            ti = 0.2 + k * .09
            if u < ti: continue
            e = ebounce(prog(u, ti, ti + .4))
            px = lerp(260 + (k % 6) * 66 + rnd.uniform(-18, 18), 400, merge); py = lerp(220 + (k // 6) * 70 + rnd.uniform(-10, 10), 560, merge) - (1 - e) * 200
            with T(c, px, py, 1.0, rot=rnd.uniform(-10, 10) * (1 - merge)):
                rpaper(c, -30, -38, 60, 76, 4, "#FFFDF4", depth=3)
                for q in range(3): c.drawRect(skia.Rect.MakeXYWH(-20, -26 + q * 14, 40, 4), P("#B9B2A8"))
        if u > 4.8:
            big = ebounce(prog(u, 4.8, 5.4))
            with T(c, 400, 560, 1.0 + 0.0, rot=-3):
                paper(c, rrect_path(-150 * big, -190 * big, 300 * big, 380 * big, 14), "#FFFDF4", depth=14)
                if big > .9:
                    text(c, "ADULTS", 0, -150, 34, "#2A2230"); text(c, "MANY STUDIES", 0, -112, 30, "#2A2230")
                    for q in range(5): c.drawRect(skia.Rect.MakeXYWH(-110, -100 + q * 34, 220, 8), P("#B9B2A8"))
                    c.drawCircle(70, 130, 42, P("#4DA844")); text(c, "✓", 70, 152, 60, "#FFFFFF") if False else None
        label(c, "dozens of studies, put together", 520, 90, 40, a=int(255 * eout(prog(u, .3, .7))))
        # right: alertness chart
        px, py, pw, ph = 940, 200, 860, 640
        rpaper(c, px, py, pw, ph, 24, "#FFF8EA", depth=14)
        text(c, "HOW AWAKE YOU FEEL", px + pw / 2, py + 70, 40, "#3B2616")
        ix, iy, iw, ih = px + 70, py + 110, pw - 140, ph - 220
        c.drawRect(skia.Rect.MakeXYWH(ix, iy, iw, ih), P("#EAF4FA"))
        c.drawLine(ix, iy + ih * .35, ix + iw, iy + ih * .35, P("#7C8794", "stroke", 3))
        text(c, "before", ix + 70, iy + ih * .35 - 12, 26, "#7C8794")
        cu = prog(u, 5.4, b[1] - b[0] - 1.0)
        pts = []
        for i in range(int(60 * cu) + 1):
            q = i / 60.0
            pts.append((ix + 60 + q * (iw - 90), iy + ih * (.35 + .42 * eio(prog(q, .1, 1.0)))))
        if len(pts) > 2: c.drawPath(poly_path(pts, close=False), P("#E8503A", "stroke", 9))
        if cu > 0:
            c.drawCircle(pts[-1][0], pts[-1][1], 12, P("#E8503A"))
        icon_cube(c, ix + 60, iy + ih + 54, 1.0)
        text(c, "sugar", ix + 60, iy + ih + 110, 26, "#7C8794")
        # clock
        with T(c, ix + iw - 50, iy + ih + 70, 1.0):
            cpaper(c, 0, 0, 44, "#FFFFFF", depth=5); c.drawLine(0, 0, 0, -30, P("#2A2230", "stroke", 5))
            c.drawLine(0, 0, 26 * math.sin(cu * 6.28), -26 * math.cos(cu * 6.28), P("#E8503A", "stroke", 5))
        text(c, "about an hour", ix + iw - 140, iy + ih + 140, 28, "#7C8794", align="r")
        if cu > .9:
            with T(c, ix + iw - 120, iy + ih * .72, 1.0):
                kid_face_sleepy(c)
    else:
        kitchen(c, t, X)
        u = t - cc[0]
        # chair + paper Mia slumps
        slump = eio(prog(u, .8, 3.0))
        paper_mia(c, 1100, 905, 1.35, t=t, mouth="wavy", slump=slump, sad=True, cart=False, lean=-slump * 3)
        zzz(c, 1250, 520, t, 1.4) if slump > .5 else None
        # energy bar: up then lower than start
        rpaper(c, 1620, 220, 90, 600, 26, "#FFF8EA", depth=10)
        lev = .55 + .45 * math.sin(clamp(u / 4.0) * math.pi * .5 * 2) * (1 - eio(prog(u, 1.0, 4.0))) - .35 * eio(prog(u, 1.0, 4.0)) + .0
        lev = clamp(lev, .05, 1)
        rpaper(c, 1632, 232 + 576 * (1 - lev), 66, 576 * lev, 18, "#FF8A3D", depth=0, shadow=False)
        pl = P("#2A2230", "stroke", 4); pl.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
        c.drawLine(1600, 232 + 576 * (1 - .55), 1730, 232 + 576 * (1 - .55), pl)
        text(c, "start", 1560, 232 + 576 * (1 - .55) + 8, 28, "#2A2230", align="r")
        corner_leo(c, X, t, x=330, s=.9, mouth="smile", arm_l=(20, 0), arm_r=(150, 1), look=(.4, -.2))
        label(c, "sugar rush = sugar nap", 960, 100, 54, a=int(255 * eout(prog(u, 2.2, 2.7))))
        cal_card(c, 190, 120, .5, "DAY 2")


def kid_face_sleepy(c):
    cpaper(c, 0, 0, 52, "#FFDCC0", depth=5)
    c.drawLine(-30, -6, -10, -6, P("#2A2230", "stroke", 5)); c.drawLine(10, -6, 30, -6, P("#2A2230", "stroke", 5))
    c.drawLine(-12, 24, 12, 24, P("#7A2D2D", "stroke", 5))


# ------------------------------------------------------------------ 6. day 3 - teeth
@shot("teeth", ["day3a", "day3b"])
def s_teeth(c, t, X):
    a, b = X.b["day3a"], X.b["day3b"]
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#F4A9B8", shader=rgrad(X.W / 2, X.H / 2, 1100, "#FFC9D3", "#E58BA0")))
    u = t - a[0]
    if t < b[0]:
        # big tooth with sugar on top and germs
        chalk = eio(prog(u, 6.0, 12.0)) * 0.9
        tooth(c, 960, 700, 2.2, chalk=chalk, t=t)
        # sugar cubes
        for k, dx in enumerate((-90, 0, 90)):
            e = ebounce(prog(u, 0.8 + k * .3, 1.4 + k * .3))
            if u > 0.8 + k * .3:
                with T(c, 960 + dx * 2.2, 700 - 500 - (1 - e) * 500, 1.0, rot=dx * .2):
                    rpaper(c, -36, -36, 72, 72, 8, "#FFFFFF", depth=6)
        gp = [(520, 420), (700, 300), (1250, 300), (1420, 440), (560, 640), (1380, 650)]
        for k, (gx, gy) in enumerate(gp):
            if u > 2.4 + k * .35:
                e = eback(prog(u, 2.4 + k * .35, 2.9 + k * .35))
                germ(c, gx + (1 - e) * (-600 if gx < 960 else 600), gy - 40 * abs(math.sin(t * 3 + k)), 1.5 * e + .01, t, ph=k)
        # acid drops
        for k in range(14):
            ti = 4.4 + k * .45
            if u < ti: continue
            v = prog(u, ti, ti + 1.3)
            ang = k * 2.4
            px = 960 + math.cos(ang) * 330 * (.4 + v * .6); py = 560 + math.sin(ang) * 220 * (.5 + v * .5) + v * 40
            drop(c, px, py, 1.0 + .2 * math.sin(k), "#E8503A", a=int(255 * (1 - v * .6)))
        label(c, "germs eat the sugar...", 960, 90, 52, a=int(255 * eout(prog(u, 2.4, 2.8))))
        if u > 5.2:
            label(c, "...and make acid", 960, 190, 52, color="#FFE1DD", a=int(255 * eout(prog(u, 5.2, 5.6))))
        if u > 9.0:
            burst(c, 1500, 800, 120, "#E8503A", "SOFTER!", 36, rot=-8, a=eout(prog(u, 9.0, 9.4)))
    else:
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE9E4", shader=vgrad(0, 0, 0, X.H, "#FFF3EE", "#FAD2D0")))
        v = t - b[0]
        tooth(c, 360, 820, 1.2, chalk=0.0 + eio(prog(v, 1, 6)) * .25, t=t)
        now = prog(v, 1.2, X.b["day3b"][1] - X.b["day3b"][0] - 0.6)
        wave_panel(c, 640, 150, 1150, 640, [0.08], now, "ACID IN YOUR MOUTH")
        # snack falls into the mouth
        e = ebounce(prog(v, .2, .9))
        choc_piece(c, 700 + 40, 80 + e * 0 - (1 - e) * 200 + 40, .8)
        # brace for half an hour
        if now > .3:
            bx0, bx1 = 640 + 30 + 0.08 * (1150 - 60), 640 + 30 + 0.55 * (1150 - 60)
            by = 150 + 54 + (640 - 94) + 30
            c.drawLine(bx0, by, bx1, by, P("#3B2616", "stroke", 5)); c.drawLine(bx0, by - 12, bx0, by + 12, P("#3B2616", "stroke", 5)); c.drawLine(bx1, by - 12, bx1, by + 12, P("#3B2616", "stroke", 5))
            label(c, "half an hour or more", (bx0 + bx1) / 2, by + 70, 36, a=int(255 * eout(prog(v, 3.2, 3.6))))
        # spit washing it back
        if now > .55:
            for k in range(12):
                q = ((v * .9 + k * .08) % 1.0)
                drop(c, 700 + k * 90 + 20 * math.sin(k), 200 + q * 520, .5, "#6EC1F0", a=int(180 * (1 - q)))
            label(c, "spit washes it back to safe", 1210, 820 + 0, 38, a=int(255 * eout(prog(now, .55, .62)))) if False else None
        cal_card(c, 190, 120, .5, "DAY 3")


# ------------------------------------------------------------------ 7. two teeth test
@shot("twoteeth", ["day3c", "day3d", "day3e", "day3f"])
def s_two(c, t, X):
    a, b, e_, f_ = X.b["day3c"], X.b["day3d"], X.b["day3e"], X.b["day3f"]
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#E8F1F5", shader=vgrad(0, 0, 0, X.H, "#F5FAFB", "#D3E3EA")))
    for yy in range(0, X.H, 90):
        c.drawLine(0, yy, X.W, yy, P("#C5D6DE", "stroke", 2))
    rpaper(c, 0, 900, X.W, 200, 0, "#8AA6B3", depth=12)
    now = prog(t, b[0] + 0.6, b[1] - 0.8)
    show = ebounce(prog(t, a[0] + .3, a[0] + 1.0))
    # panel A
    pa = (110, 90, 800, 560); pb = (1010, 90, 800, 560)
    for (px, py, pw, ph), snacks, name in ((pa, [0.12], "TOOTH A · ONE BIG MEAL"), (pb, [.12, .26, .4, .54, .68, .82], "TOOTH B · NIBBLES ALL DAY")):
        wave_panel(c, px, py - (1 - show) * 700, pw, ph, snacks, now, None if t > f_[0] + .4 else name, show_labels=False)
    # teeth below
    chalkB = eio(prog(now, .45, 1.0)) * 1.0; cav = eio(prog(now, .85, 1.0)) * .9
    tooth(c, 510, 900 - (1 - show) * 700, .85, chalk=0.0, t=t)
    tooth(c, 1410, 900 - (1 - show) * 700, .85, chalk=chalkB, cavity=cav, t=t, wobble=wob(t, 6, 1.5) * (now > .6))
    # chocolate = same
    if t > e_[0]:
        k = eio(prog(t, e_[0], e_[0] + .5))
        choc_bar(c, 960, 860, 1.5 * k)
        text(c, "=", 960, 800 if False else 780, 110 * k, "#2A2230")
        label(c, "same chocolate", 960, 980, 44, a=int(255 * k))
        burst(c, 1410, 520, 130, "#E8503A", "≠", 110, rot=-6, a=k)
    if t > f_[0] + .4:
        k = eo = eout(prog(t, f_[0] + .4, f_[0] + 1.0))
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#1B2230", a=int(150 * k)))
        with T(c, X.W / 2, X.H / 2 - 40, 1.0 + .0):
            rpaper(c, -520, -220, 1040, 440, 30, "#FFF6E0", depth=20)
            text(c, "NOT JUST HOW MUCH", 0, -90, 62, "#8A7A66")
            c.drawLine(-380, -105, 380, -105, P("#E8503A", "stroke", 8, a=int(255 * prog(t, f_[0] + 1.0, f_[0] + 1.4))))
            rect = prog(t, f_[0] + 1.6, f_[0] + 2.2)
            text(c, "HOW OFTEN", 0, 80, 120 * eback(rect), "#E8503A")
        x0, x1 = -300, 300
    # Leo with clipboard
    if t < e_[0]:
        corner_leo(c, X, t, x=960, s=.55, mouth="smile", arm_l=(150, 1), arm_r=(20, 0), look=(0, -.3))
    # clock sweeps between panels (time passing)
    if b[0] < t < e_[0]:
        with T(c, 960, 360, 1.0):
            cpaper(c, 0, 0, 62, "#FFFFFF", depth=8)
            c.drawLine(0, 0, 40 * math.sin(now * 6.28 * 3), -40 * math.cos(now * 6.28 * 3), P("#E8503A", "stroke", 6))
            c.drawLine(0, 0, 0, -26, P("#2A2230", "stroke", 5))


# ------------------------------------------------------------------ 8. day 5-7, empty box
@shot("empty", ["day5a", "day5b", "vc0"])
def s_empty(c, t, X):
    a, b, v = X.b["day5a"], X.b["day5b"], X.b["vc0"]
    flip_end = a[0] + 4.0
    if t < flip_end:
        dark_wall(c, X, t, "#3A4A66")
        card_flip_seq(c, X, t, 0.2, ["DAY 5", "DAY 6", "DAY 7"], per=1.3)
        # little crumbs of time: moon/sun
        cpaper(c, 300, 260, 70, "#FFF3C4", depth=0, shadow=False, edge=False)
    else:
        u = t - flip_end
        factory_wall(c, X.W, X.H, t, dark=True)
        plank(c, 40, 1880, 860)
        # six boxes fit in 1920 at s=.84, jars omitted
        for i, k in enumerate(ORDER):
            x = 190 + i * 308
            nbox(c, x, 860, k, LEVEL[k], name_a=(1.0 if k == "vitc" else 1 - 0.85 * eio(prog(u, 1.0, 4.2))), s=1.3 if k == "vitc" else 1.25, tilt=(wob(t, 8, 2.5) if (k == "vitc" and u > 3.0) else 0))
        # spotlight closing in on the orange box
        sp = eio(prog(u, 1.0, 4.2))
        cx_, cy_ = 190 + 5 * 308, 700
        rad = lerp(1500, 330, sp)
        lay = skia.Path(); lay.addRect(skia.Rect.MakeWH(X.W, X.H)); lay.addCircle(cx_, cy_, rad); lay.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(lay, P("#06090F", a=int(225 * sp)))
        # tumbleweed
        tw = prog(u, 4.8, 8.5)
        if 0 < tw < 1:
            with T(c, lerp(X.W + 100, cx_ - 900, tw), 800, 1.0, rot=tw * 900):
                c.drawCircle(0, 0, 40, P("#B89B6A", "stroke", 5))
                c.drawCircle(0, 0, 24, P("#B89B6A", "stroke", 4)); c.drawLine(-38, 0, 38, 0, P("#B89B6A", "stroke", 4))
        label(c, "EMPTY", cx_, 190, 78, color="#FF9A2E", ink="#FFFFFF", a=int(255 * eout(prog(u, 3.6, 4.0)))) if False else None
        if u > 3.8:
            text(c, "EMPTY", cx_ - 120, 330, 96 * eback(prog(u, 3.8, 4.4)), "#FFC233", shadow=6)
        if t > v[0]:
            kid(c, 300, 1100, .75, "mia", "o", look=(.6, -.5), arm_l=(160, 1), arm_r=(20, 0))
            burst(c, 520, 640, 100, "#FFFFFF", "?", 110, rot=-6, a=eout(prog(t, v[0], v[0] + .4))) if False else None
        c.restore() if False else None
        cal_card(c, 190, 120, .5, "DAY 7") if False else None


# ------------------------------------------------------------------ 9. vitamin C foods
@shot("foods", ["vc1"])
def s_foods(c, t, X):
    L = X.dur
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE7B8", shader=rgrad(X.W / 2, X.H / 2, 1200, "#FFF4D8", "#F5C98A")))
    rpaper(c, 0, 760, X.W, 400, 0, "#B98354", depth=14)
    foods = [food_orange, food_strawberry, food_pepper, food_broccoli]
    names = ["ORANGE", "STRAWBERRY", "PEPPER", "BROCCOLI"]
    # first: chocolate is zero
    k0 = ebounce(prog(t, .2, .9))
    choc_bar(c, 380, 700 - (1 - k0) * 600, 2.3)
    if t > 1.2:
        with T(c, 380, 520, 1.0):
            cpaper(c, 0, 0, 90 * eback(prog(t, 1.2, 1.7)), "#FFFFFF", depth=8)
            text(c, "0", 0, 36, 110 * eback(prog(t, 1.2, 1.7)), "#E8503A")
        label(c, "vitamin C in chocolate: ZERO", 380, 180, 40, a=int(255 * eout(prog(t, 1.2, 1.6))))
    for i, fn in enumerate(foods):
        ti = 3.2 + i * .7
        if t < ti: continue
        e = ebounce(prog(t, ti, ti + .5))
        x = 840 + i * 270
        fn(c, x, 650 - (1 - e) * 500, 1.5)
        label(c, names[i], x, 780 + 60, 30, a=int(255 * e))
        for q in range(3):
            spark(c, x - 70 + q * 70, 520 - 20 * math.sin(t * 4 + q + i), .35 + .1 * math.sin(t * 5 + q), rot=t * 60, a=int(220 * e))
    if t > 3.0:
        label(c, "Vitamin C comes from FOOD", 1220, 150, 52, a=int(255 * eout(prog(t, 3.0, 3.4))))
    if t > 1.8:
        # "body can't make it" machine with a closed sign
        pass


# ------------------------------------------------------------------ 10. thread wall
@shot("threads", ["vc2", "vc3", "vc4"])
def s_threads(c, t, X):
    a2, a3, a4 = X.b["vc2"], X.b["vc3"], X.b["vc4"]
    dark_wall(c, X, t, "#5A3A3A")
    u = t - a2[0]
    # intro: gums, skin, blood tube icons
    if u < 7.5:
        for i, (nm, cl) in enumerate((("GUMS", "#F26D7E"), ("SKIN", "#FFDCC0"), ("TINY BLOOD TUBES", "#C7283A"))):
            e = ebounce(prog(u, .4 + i * .9, 1.0 + i * .9))
            x = 440 + i * 520
            if u < .4 + i * .9: continue
            with T(c, x, 220 - (1 - e) * 300, 1.0):
                rpaper(c, -190, -80, 380, 160, 26, cl, depth=10)
                text(c, nm, 0, 20, 44 if len(nm) < 8 else 34, "#3B2616" if i != 2 else "#FFFFFF")
        text(c, "like a brick wall", 960, 440, 60, "#FFE9C2", a=int(255 * eout(prog(u, 3.5, 4.0))), shadow=6) if u > 3.5 else None
    wall_in = eout(prog(u, 3.4, 4.6))
    broken = eio(prog(t, a3[0] + 1.0, a4[0] + 3.0)) * .9
    sag = eio(prog(t, a4[0] + 1.0, a4[1] - .3))
    c.save(); c.translate(0, (1 - wall_in) * 900)
    thread_wall(c, 500, 480, 900, 480, broken=broken, sag=sag, t=t, cols=6, rows=5)
    # worker spinning thread (right of the wall); stops and slumps when vitamin C is gone
    stop = eio(prog(t, a3[0] + .6, a3[0] + 2.0))
    worker(c, 1560, 960, 1.35, t, spin=1.0 - stop, badge=stop < 0.5, slump=stop * .8)
    if stop > .5:
        # badge drops
        bt = prog(t, a3[0] + 1.2, a3[0] + 2.4)
        icon_orange(c, 1560 + 30 * bt, 840 + eio(bt) * 130, .5)
    if u > 5.5 and stop < .5:
        label(c, "spins new threads", 1560, 700, 38, a=int(255 * eout(prog(u, 5.5, 5.9))))
        label(c, "needs vitamin C", 1560, 770, 38, color="#FFE1B0", a=int(255 * eout(prog(u, 6.3, 6.7))))
    c.restore()
    if t > a3[0] + 1.6:
        burst(c, 330, 800, 150, "#E8503A", "NO NEW THREADS", 30, rot=-6, a=eout(prog(t, a3[0] + 1.6, a3[0] + 2.0)))
    corner_mia(c, X, t, x=250, s=.55, mouth="smile" if t < a4[0] else "o", look=(.6, -.4)) if t > a3[0] - .3 else None


# ------------------------------------------------------------------ 11. sailors
@shot("sailors", ["ship1"])
def s_sailors(c, t, X):
    L = X.dur
    seg1 = L * .27; seg2 = L * .52
    if t < seg1:
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FBD9A6", shader=vgrad(0, 0, 0, X.H, "#FFEBC8", "#F7B98A")))
        cpaper(c, 1500, 240, 80, "#FFF3C4", depth=0, shadow=False, edge=False)
        sea(c, X.W, X.H, 600, t)
        sx = lerp(-300, 1000, eio(t / seg1)) + 0
        sailing_ship(c, sx, 700, 1.1, t)
        label(c, "hundreds of years ago", 960, 100, 54, a=int(255 * eout(prog(t, .3, .7))))
    elif t < seg2:
        u = t - seg1
        wall(c, X.W, X.H, "#D8B98A", "#CBAA78", 120)
        rpaper(c, 0, 820, X.W, 300, 0, "#7A5230", depth=14)
        # food: hard biscuits + salted meat, no fruit
        for i in range(3):
            e = ebounce(prog(u, .3 + i * .3, .8 + i * .3))
            with T(c, 560 + i * 130, 760 - (1 - e) * 500, 1.0, rot=i * 8 - 8):
                rpaper(c, -52, -52, 104, 104, 10, "#D9B26A", depth=6)
                for (a_, b_) in ((-20, -20), (20, -20), (-20, 20), (20, 20)): c.drawCircle(a_, b_, 4, P("#A9803E"))
        for i in range(2):
            e = ebounce(prog(u, 1.4 + i * .3, 1.9 + i * .3))
            with T(c, 1000 + i * 190, 760 - (1 - e) * 500, 1.0, rot=i * 6):
                paper(c, smooth_path([(-70, -18), (-30, -46), (40, -40), (74, -6), (40, 36), (-40, 40), (-70, -18)], close=True), "#C0584A", depth=6)
                for k in range(4): c.drawLine(-50 + k * 28, -30, -40 + k * 28, 30, P("#E6A39A", "stroke", 4))
        label(c, "hard biscuits + salted meat", 960, 120, 48, a=int(255 * eout(prog(u, 1.0, 1.4))))
        # crossed-out fruit
        if u > 2.8:
            e = eback(prog(u, 2.8, 3.3))
            food_orange(c, 1560, 700, 1.3 * e); food_strawberry(c, 1700, 720, 1.1 * e)
            if u > 3.4:
                k = prog(u, 3.4, 3.8)
                c.drawLine(1440, 560, 1440 + 380 * k, 560 + 280 * k, P("#E8222A", "stroke", 18))
        sailor(c, 330, 905, 1.45, "tired", t)
    else:
        k3 = max(0.5, (L - seg2) / 9.8)
        u = (t - seg2) / k3
        dark_wall(c, X, t, "#2A3A5E")
        # sailor chest tank draining while weeks pass
        wk = eio(prog(u, .5, 7.0))
        lv = 1.0 - .98 * wk
        sailor(c, 560, 960, 2.1, "tired" if wk > .35 else "happy", t)
        rpaper(c, 470, 640, 180, 190, 18, "#FFFFFF", depth=0, shadow=False, alpha=0)
        tank_glass(c, 560, 820, 130, 160, lv, t, color="#FF9A2E")
        cal_card(c, 1480, 330, .9, "WEEK %d" % (1 + int(wk * 11)), pop=1.0, color="#4FA3E0") if False else None
        wkn = 1 + int(wk * 9)
        cal_card(c, 1380, 300, .8, "WEEK %d" % wkn, color="#4FA3E0")
        # symptoms on a mouth close-up later in segment
        mu = eio(prog(u, 4.8, 8.0))
        if u > 4.8:
            c.save(); c.translate(0, (1 - eout(prog(u, 4.8, 5.4))) * 800)
            mouth_cutaway(c, 1380, 740, .72, swell=mu, bleed=mu, loose=eio(prog(u, 7.0, 9.0)), t=t)
            c.restore()
        if u > 8.6:
            label(c, "SCURVY", 960, 90, 92, color="#FFE1DD", ink="#B21E2A", a=int(255 * eout(prog(u, 8.6, 9.0))))
        label(c, "weak and tired", 560, 140, 40, a=int(255 * eout(prog(u, 3.0, 3.4)))) if u > 3.0 else None


# ------------------------------------------------------------------ 12. backup tank
@shot("backup", ["ship2", "ship3"])
def s_backup(c, t, X):
    a, b = X.b["ship2"], X.b["ship3"]
    kitchen(c, t, X)
    u3 = t - b[0]
    # table with glass 'backup tank' and the empty orange box feeding nothing
    days = clamp((t - b[0] - .6) / 6.5)
    lv = 1.0 - .38 * eio(days)
    refill = eio(prog(t, b[1] - 6.0, b[1] - 3.0))
    lv = lerp(lv, .95, refill)
    tank_glass(c, 1100, 880, 260, 400, lv, t, label_="BACKUP TANK", ticks=6)
    # empty orange box with a pipe to the tank
    nbox(c, 1620, 880, "vitc", 0.0 if refill < .2 else .9 * refill, s=.8, name=False)
    pl = P("#8A7A66", "stroke", 14)
    c.drawLine(1540, 780, 1330, 780, pl)
    c.drawLine(1330, 780, 1260, 740, pl)
    if refill > 0.05:
        for k in range(6):
            q = (t * 1.4 + k / 6) % 1.0
            drop(c, lerp(1540, 1290, q), 770 + 0 * q, .45, "#FF9A2E")
    # paper Mia droops
    slump = eio(prog(days, 0, 1.0)) * (1 - refill)
    paper_mia(c, 560, 905, 1.3, t=t, mouth="flat" if refill < .5 else "smile", slump=slump * .7, look=(.3, 0))
    # question + answer
    if a[0] <= t < b[0]:
        text(c, "scurvy?", 950, 160, 100 * eback(prog(t, a[0], a[0] + .5)), "#E8503A", shadow=6) if False else None
        corner_leo(c, X, t, x=1700, s=.6, mouth="o", arm_l=(150, 1), arm_r=(20, 0), look=(-.5, -.3))
        burst(c, 1480, 260, 100, "#FFFFFF", "?", 110, rot=-8, a=eout(prog(t, a[0] + .2, a[0] + .6))) if False else None
        label(c, "After 7 days: scurvy?", 960, 100, 54, a=int(255 * eout(prog(t, a[0], a[0] + .4))))
    else:
        if u3 < 3.2:
            label(c, "NOT YET", 960, 100, 90, color="#E3F6D8", ink="#2E7D32", a=int(255 * eout(prog(u3, .0, .4))))
        label(c, "a small backup supply", 1100, 330, 40, a=int(255 * eout(prog(u3, 3.2, 3.6)))) if u3 > 3.2 and refill < .1 else None
        if u3 > 3.2 and refill < .1:
            label(c, "quietly running down", 1100, 400, 40, color="#FFE1DD", a=int(255 * eout(prog(u3, 5.0, 5.4)))) if u3 > 5.0 else None
        # day ticks
        d = int(days * 7)
        if refill < .1 and u3 > .6:
            cal_card(c, 190, 120, .5, "DAY %d" % max(1, min(7, d + 1)))
        # Leo drops an orange in
        if b[1] - 7.0 < t:
            e = prog(t, b[1] - 7.0, b[1] - 5.2)
            food_orange(c, 1620, lerp(200, 800, ein(e)) if e < 1 else 800, 1.0) if e < 1 else None
            corner_leo(c, X, t, x=1700, s=.6, mouth="big", arm_l=(160, 1), arm_r=(20, 0))


# ------------------------------------------------------------------ 13. ending
def crew_scene(c, X, t, u):
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#BFE3F5", shader=vgrad(0, 0, 0, X.H, "#DDF1FA", "#BFE3F5")))
    layered_hills(c, X.W, X.H, 760, ["#9CCB8A", "#7DB86B"], t)
    # left: a lone fuel tank with full gauge
    with T(c, 330, 800, 1.0):
        rpaper(c, -150, -330, 300, 330, 40, "#E8503A", depth=14)
        rpaper(c, -90, -270, 180, 120, 20, "#FFF1D6", depth=0, shadow=False)
        icon_flame(c, 0, -210, .8)
        rpaper(c, -110, -110, 220, 36, 14, "#FFF1D6", depth=0, shadow=False)
        rpaper(c, -104, -104, 208, 24, 10, "#FF8A3D", depth=0, shadow=False)
        text(c, "FUEL TANK", 0, -30, 40, "#FFFFFF")
    label(c, "fuel: full", 330, 400, 40, a=int(255 * eout(prog(u, 1.0, 1.4))))
    # right: crew building a wall, each carrying a different part
    thread_wall(c, 880, 480, 860, 320, sag=0, t=t, cols=6, rows=3)
    parts = [icon_brick, icon_nail, icon_bone, icon_broom, icon_orange, icon_flame]
    for i, ic in enumerate(parts):
        e = eout(prog(u, 2.2 + i * .5, 3.0 + i * .5))
        x = lerp(2200, 900 + i * 150, e)
        worker(c, x, 960, .85, t + i * .3, spin=0.0, badge=False)
        if e > .9:
            ic(c, x, 780 + 10 * math.sin(t * 3 + i), .55)
    label(c, "a crew needs every kind of part", 1300, 180, 54, a=int(255 * eout(prog(u, 5.0, 5.4))))


@shot("end", ["end1", "end2", "end3", "end4"])
def s_end(c, t, X):
    a1, a2, a3, a4 = X.b["end1"], X.b["end2"], X.b["end3"], X.b["end4"]
    L = X.dur
    if t < a2[0]:
        crew_scene(c, X, t, t - a1[0])
    elif t < a3[0]:
        kitchen(c, t, X)
        u = t - a2[0]
        cal_card(c, 1500, 320, .8, "DAY 8", pop=ebounce(prog(u, 0, .5)), color="#4DA844")
        plate(c, 960, 860)
        for i, fn in enumerate((food_orange, food_broccoli, food_rice, food_egg)):
            e = ebounce(prog(u, .5 + i * .35, 1.0 + i * .35))
            fn(c, 760 + i * 130, 820 - (1 - e) * 400, 0.9)
        e = ebounce(prog(u, 2.2, 2.8))
        choc_piece(c, 1160, 840 - (1 - e) * 300, .7)
        # contract torn
        tear = eio(prog(u, .2, 1.2))
        for sgn in (-1, 1):
            with T(c, 900 + sgn * (110 + 500 * tear), 360 + 400 * tear * tear, 1.0, rot=sgn * tear * 60):
                paper(c, poly_path([(-120 if sgn < 0 else -20, -100), (120 if sgn < 0 else 20, -100), (60 * sgn + (0 if sgn < 0 else 0) + (-20 if sgn < 0 else 20), 100), (-120 if sgn < 0 else -20, 100)]), "#FFFDF4", depth=8)
        kid(c, 330, 1010, 1.4, "mia", "smile" if u > 1.4 else "big", arm_l=(40, .3), arm_r=(130 if u < 3 else 30, .6), look=(.5, .1), bob=wob(t, 1.1, 5))
    elif t < a4[0]:
        u = t - a3[0]
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFF1D6", shader=rgrad(X.W / 2, X.H / 2, 1100, "#FFFBEF", "#F2DDB0")))
        with T(c, X.W / 2, X.H / 2 - 20, 1.0 + .02 * math.sin(t)):
            e = eback(prog(u, 0, .5))
            c.scale(e, e)
            rpaper(c, -640, -250, 1280, 500, 34, "#FFFFFF", depth=22)
            rpaper(c, -640, -250, 1280, 100, 34, "#E8503A", depth=0, shadow=False)
            c.drawRect(skia.Rect.MakeXYWH(-640, -190, 1280, 40), P("#E8503A"))
            text(c, "PRETEND EXPERIMENT", 0, -160, 62, "#FFFFFF")
            text(c, "Real bodies need lots of different foods.", 0, -30, 54, "#2A2230")
            text(c, "Ask a grown-up or a doctor about your meals.", 0, 50, 46, "#6B5A48")
            # doctor cross
            rpaper(c, -40, 100, 80, 100, 14, "#FFFFFF", depth=0, shadow=False, alpha=0)
            c.drawRect(skia.Rect.MakeXYWH(-14, 100, 28, 90), P("#E8503A")); c.drawRect(skia.Rect.MakeXYWH(-45, 131, 90, 28), P("#E8503A"))
    else:
        u = t - a4[0]
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#FFE8B8", shader=rgrad(X.W / 2, X.H / 2, 1200, "#FFF6DC", "#F0C77E")))
        k = eback(prog(u, 0, .6))
        kid(c, 560, 1100, 1.5, "leo", "big", arm_l=(20, 0), arm_r=(150, 1), look=(.4, -.2))
        nbox(c, 1180, 980, "vitc", 0.0, s=2.0 * k, tilt=wob(t, 1.2, 3), name=t < L - 1.7)
        if t < L - 1.7:
            label(c, "which other food has ZERO vitamin C?", 1180, 130, 56, a=int(255 * eout(prog(u, 0.3, .8))))
        # cut to black + end card in the final second
        if t > L - 1.6:
            f = prog(t, L - 1.6, L - 1.2)
            c.drawRect(skia.Rect.MakeWH(X.W, X.H), P("#0E0B14", a=int(255 * f)))
            with_alpha(c, prog(t, L - 1.1, L - .6), lambda: [text(c, "Fermi's Fault", X.W / 2, X.H / 2 + 24, 110, "#FFC233"), text(c, "curious science, with paper", X.W / 2, X.H / 2 + 90, 36, "#FFF1D6")])
