"""Reusable paper-craft props and explainer diagrams for L003 (long + shorts). All anchored by obvious points, see each doc."""
import math, random
from art import *

NUT = {  # key: (icon fn, fill colour, name)
    "energy": (icon_flame, "#FF8A3D", "ENERGY"), "protein": (icon_brick, "#D2623E", "PROTEIN"), "fiber": (icon_broom, "#E8C25C", "FIBER"),
    "calcium": (icon_bone, "#EADFC4", "CALCIUM"), "iron": (icon_nail, "#8E9AA8", "IRON"), "vitc": (icon_orange, "#FF9A2E", "VITAMIN C"),
}
ORDER = ["energy", "iron", "protein", "calcium", "fiber", "vitc"]
LEVEL = {"energy": 1.0, "iron": 0.97, "protein": 0.76, "calcium": 0.5, "fiber": 0.46, "vitc": 0.0}


def nbox(c, x, y, kind, level, s=1.0, glow=0.0, dim=0.0, tilt=0.0, name=True, name_a=1.0):
    """Nutrient parts-box, bottom-centre at (x,y), 170 x 240 at s=1."""
    ic, fc, nm = NUT[kind]
    with T(c, x, y, s, rot=tilt):
        if glow > 0:
            c.drawCircle(0, -130, 150, P("#FFE08A", a=int(120 * glow), blur=40))
        rpaper(c, -85, -240, 170, 240, 18, "#C99A62", depth=10)
        rpaper(c, -69, -226, 138, 56, 12, "#F6E3BE", depth=0, shadow=False, edge=False)
        ic(c, 0, -198, 0.52)
        # window
        rpaper(c, -62, -156, 124, 112, 10, "#3A2F2A", depth=0, shadow=False, edge=False)
        rpaper(c, -58, -152, 116, 104, 8, "#FFF9EE", depth=0, shadow=False, edge=False)
        if level > 0.005:
            h = 104 * clamp(level)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-58, -152, 116, 104), 8, 8), doAntiAlias=True)
            fill = skia.Path(); fill.addRect(skia.Rect.MakeXYWH(-58, -48 - h, 116, h + 4))
            c.drawPath(fill, P(fc, shader=vgrad(0, -48 - h, 0, -48, lighten(fc, .2), darken(fc, .08))))
            c.drawRect(skia.Rect.MakeXYWH(-58, -48 - h, 116, 5), P(lighten(fc, .5), a=200))
            # little crumbs
            rnd = random.Random(hash(kind) & 0xffff)
            for _ in range(int(14 * level)):
                c.drawCircle(-50 + rnd.random() * 100, -48 - rnd.random() * h * .9, 2.6, P(darken(fc, .15), a=120))
            c.restore()
        else:
            # empty: cobweb corner + dust
            c.drawLine(-58, -152, -20, -132, P("#CFC6B8", "stroke", 2)); c.drawLine(-58, -152, -34, -110, P("#CFC6B8", "stroke", 2)); c.drawLine(-58, -138, -36, -130, P("#CFC6B8", "stroke", 1.6))
        if name:
            text(c, nm, 0, -12, 30 if len(nm) < 8 else 26, "#3B2616", a=int(255 * clamp(name_a * (1 - dim * 0.8))))
        if dim > 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-85, -240, 170, 240), 18, 18), P("#1B2230", a=int(150 * dim)))


def plank(c, x0, x1, y, color="#9E6B3F"):
    rpaper(c, x0, y, x1 - x0, 34, 6, color, depth=10)


def factory_wall(c, W, H, t=0.0, dark=False):
    base = "#2F6F73" if not dark else "#223B45"
    c.drawRect(skia.Rect.MakeWH(W, H), P(base, shader=vgrad(0, 0, 0, H, lighten(base, .1), darken(base, .1))))
    for i in range(0, W, 120):  # pegboard dots
        for j in range(0, H, 120):
            c.drawCircle(i + 60, j + 60, 3, P("#000000", a=40))
    for (gx, gy, r, sp, cl) in ((160, 140, 90, 1, "#3F8588"), (320, 230, 58, -1.7, "#4A9498"), (W - 200, 150, 100, -1, "#3F8588")):
        gear(c, gx, gy, r, 12, t * sp * .4, cl, depth=6)


def gear(c, x, y, r, teeth, rot, color, depth=6):
    p = skia.Path(); n = teeth * 2
    for i in range(n * 2):
        a = (i / (n * 2)) * 2 * math.pi
        rr = r if (i // 2) % 2 == 0 else r * .82
        pt = (math.cos(a) * rr, math.sin(a) * rr)
        p.moveTo(*pt) if i == 0 else p.lineTo(*pt)
    p.close()
    with T(c, x, y, 1.0, rot=math.degrees(rot)):
        paper(c, p, color, depth=depth)
        cpaper(c, 0, 0, r * .3, darken(color, .25), depth=0, shadow=False)


def sugar_jar(c, x, y, s=1.0, level=0.0, spill=0.0, t=0.0, tag=True, over_shake=0.0):
    """Glass jar, bottom-centre (x,y). 190 wide x 260 tall. level in multiples of the daily limit (1 = red line, 4 = brim)."""
    with T(c, x, y, s, rot=wob(t, 8, over_shake * 2.5)):
        jx, jw, jh = -95, 190, 260
        lim = 0.25 * (jh - 30)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(jx, -jh, jw, jh), 26, 26), P("#BFE8F7", a=120, shader=vgrad(0, -jh, 0, 0, "#DFF4FB", "#A9D9EE")))
        # cubes
        fillh = min(level, 4.6) * lim
        if level > 0:
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(jx + 6, -jh + 6, jw - 12, jh - 12), 22, 22), doAntiAlias=True)
            rows = int(fillh / 22) + 1
            for r in range(rows):
                for k in range(8):
                    cx_ = jx + 14 + k * 23.2 + (11 if r % 2 else 0)
                    if cx_ > jx + jw - 18: continue
                    cy_ = -8 - r * 22
                    if -cy_ > fillh + 6: continue
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx_ - 10, cy_ - 20, 20, 20), 3, 3), P("#FFFFFF", shader=vgrad(0, cy_ - 20, 0, cy_, "#FFFFFF", "#E7E0D2")))
            c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(jx, -jh, jw, jh), 26, 26), P("#FFFFFF", "stroke", 4, a=200))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(jx + 14, -jh + 20, 12, jh - 70), 6, 6), P("#FFFFFF", a=130))
        # lid
        rpaper(c, jx + 18, -jh - 30, jw - 36, 34, 10, "#E8503A", depth=5)
        # limit line
        ly = -8 - lim
        dash = skia.DashPathEffect.Make([16, 10], 0)
        pl = P("#E8222A", "stroke", 5); pl.setPathEffect(dash)
        c.drawLine(jx - 22, ly, jx + jw + 22, ly, pl)
        if tag:
            rpaper(c, jx + jw + 14, ly - 20, 96, 40, 8, "#E8503A", depth=4)
            text(c, "LIMIT", jx + jw + 62, ly + 10, 26, "#FFFFFF")
        if spill > 0 and level > 3.9:
            rnd = random.Random(5)
            for i in range(int(26 * spill)):
                u = clamp(spill * 1.3 - i * 0.02)
                ang = rnd.uniform(-1.2, 1.2); sx_ = (1 if rnd.random() < .5 else -1)
                px = sx_ * (jw / 2 + 10 + rnd.random() * 250 * eout(u)); py = -jh - 30 + (ein(u) * (jh + 30) if True else 0) - 90 * math.sin(u * math.pi) * (1 - eout(u) * .2)
                py = min(py, -8)
                with T(c, px, py, 1.0, rot=math.degrees(ang) * u * 3):
                    rpaper(c, -10, -10, 20, 20, 3, "#FFFFFF", depth=2)


def butter_tub(c, x, y, s=1.0, level=0.0, t=0.0):
    """Yellow heavy-fat tub (bottom-centre). level multiples of limit, line at 1."""
    with T(c, x, y, s, rot=wob(t, 8, 1.5 if level > 3 else 0)):
        paper(c, poly_path([(-110, -150), (110, -150), (92, 0), (-92, 0)]), "#FFD45C", depth=8)
        paper(c, rrect_path(-118, -176, 236, 34, 12), "#FFF2B8", depth=5)
        lim = 0.25 * 130
        fh = min(level, 4.4) * lim
        if level > 0:
            c.save(); c.clipPath(poly_path([(-104, -140), (104, -140), (88, -6), (-88, -6)]), doAntiAlias=True)
            c.drawRect(skia.Rect.MakeLTRB(-120, -6 - fh, 120, 0), P("#F2A81D"))
            c.drawRect(skia.Rect.MakeLTRB(-120, -6 - fh, 120, -2 - fh + 6), P("#FFD27A"))
            c.restore()
        pl = P("#E8222A", "stroke", 5); pl.setPathEffect(skia.DashPathEffect.Make([14, 9], 0))
        c.drawLine(-126, -6 - lim, 126, -6 - lim, pl)
        text(c, "HEAVY FAT", 0, -156 + 4 - 2 + 38 * 0 - 3 * 0, 22, "#7A5A12") if False else None
        if level > 3.9:
            for k, (dx, ph) in enumerate(((-60, 0), (10, .3), (70, .6))):
                u = clamp((t * 1.2 + ph) % 1.0)
                c.drawOval(skia.Rect.MakeXYWH(dx - 14 + u * 10, -150 + u * 160, 26, 16), P("#F2A81D", a=int(255 * (1 - u))))


def cal_card(c, x, y, s, label_, pop=1.0, flip=0.0, color="#E8503A", sub=None):
    """Tear-off calendar card centred (x,y). flip 0 = shown, 0..1 = flipping away (top hinge)."""
    if pop <= 0.01: return
    with T(c, x, y, s * (0.4 + 0.6 * pop) if pop < 1 else s):
        c.save(); c.translate(0, -120 * 0.0)
        sc = abs(math.cos(flip * math.pi / 2)) if flip < 1 else 0.0
        c.translate(0, -130); c.scale(1, max(sc, 0.001)); c.translate(0, 130)
        rpaper(c, -190, -130, 380, 270, 22, "#FFF8EA", depth=14)
        rpaper(c, -190, -130, 380, 86, 22, color, depth=0, shadow=False)
        c.drawRect(skia.Rect.MakeXYWH(-190, -70, 380, 26), P(color))
        for rx in (-110, 110):
            c.drawRoundRect(skia.Rect.MakeXYWH(rx - 9, -156, 18, 56), 8, 8, P("#3A3A44"))
        text(c, label_, 0, 62, 112 if len(label_) < 6 else 78, "#2A2230")
        if sub:
            text(c, sub, 0, 112, 34, "#8A7A66")
        c.restore()


def tooth(c, x, y, s=1.0, chalk=0.0, cavity=0.0, wobble=0.0, glow=None, t=0.0):
    """Big molar, bottom of crown anchor = (x,y) (roots go down)."""
    with T(c, x, y, s, rot=wobble):
        root = skia.Path(); root.moveTo(-70, -20); root.cubicTo(-80, 100, -60, 190, -38, 190); root.cubicTo(-18, 190, -12, 110, 0, 60)
        root.cubicTo(12, 110, 18, 190, 38, 190); root.cubicTo(60, 190, 80, 100, 70, -20); root.close()
        paper(c, root, "#F0D9A8", depth=6)
        crown = skia.Path(); crown.moveTo(-120, -90); crown.cubicTo(-130, -220, -70, -250, -30, -230); crown.cubicTo(-10, -215, 10, -215, 30, -230)
        crown.cubicTo(70, -250, 130, -220, 120, -90); crown.cubicTo(116, -20, 90, 20, 56, 12); crown.cubicTo(30, 6, 18, -30, 0, -30)
        crown.cubicTo(-18, -30, -30, 6, -56, 12); crown.cubicTo(-90, 20, -116, -20, -120, -90); crown.close()
        paper(c, crown, "#FFFDF7", depth=10)
        # enamel highlight
        c.save(); c.clipPath(crown, doAntiAlias=True)
        c.drawPath(crown, P("#FFFFFF", "stroke", 18, a=160)); c.restore()
        c.drawArc(skia.Rect.MakeLTRB(-84, -210, -14, -150), 190, 70, False, P("#FFFFFF", "stroke", 7, a=230))
        if chalk > 0:
            c.save(); c.clipPath(crown, doAntiAlias=True)
            rnd = random.Random(11)
            for _ in range(int(40 * chalk)):
                px = rnd.uniform(-115, 115); py = rnd.uniform(-225, 10)
                c.drawOval(skia.Rect.MakeXYWH(px, py, rnd.uniform(14, 40) * chalk, rnd.uniform(8, 20) * chalk), P("#E3D8B8", a=int(190 * chalk)))
            c.drawPath(crown, P("#D8C9A0", a=int(110 * chalk)))
            c.restore()
        if cavity > 0:
            opaper(c, -40, -120, 34 * cavity, 40 * cavity, "#6B4A2A", depth=0, shadow=False, edge=False)
            opaper(c, -40, -118, 22 * cavity, 26 * cavity, "#3F2A18", depth=0, shadow=False, edge=False)


def germ(c, x, y, s=1.0, t=0.0, ph=0.0, color="#78C257", mood="eat"):
    b = wob(t, 1.6, 6, ph)
    with T(c, x, y + b, s, rot=wob(t, 1.1, 5, ph)):
        paper(c, smooth_path([(-40, -8), (-34, -40), (0, -52), (34, -40), (42, -6), (30, 26), (0, 32), (-30, 24), (-40, -8)], close=True), color, depth=5)
        for k in range(8):
            a = k * math.pi / 4 + .2
            c.drawLine(math.cos(a) * 40, math.sin(a) * 30 - 8, math.cos(a) * 54, math.sin(a) * 42 - 8, P(darken(color, .25), "stroke", 4))
        for ex in (-14, 14):
            cpaper(c, ex, -16, 9, "#FFFFFF", depth=0, shadow=False, edge=False); cpaper(c, ex + 1, -15, 4.5, "#2A2230", depth=0, shadow=False, edge=False)
        c.drawArc(skia.Rect.MakeLTRB(-12, -8, 12, 12), 20, 140, False, P("#2A2230", "stroke", 3.5))
        # fork
        with T(c, 58, 14, 1.0, rot=-25 + wob(t, 2.4, 14, ph)):
            c.drawLine(0, 0, 0, -46, P("#B9C2CC", "stroke", 5))
            for fx in (-9, 0, 9):
                c.drawLine(fx, -46, fx, -66, P("#B9C2CC", "stroke", 4))
            c.drawLine(-9, -46, 9, -46, P("#B9C2CC", "stroke", 5))


def drop(c, x, y, s=1.0, color="#E8503A", a=255):
    with T(c, x, y, s):
        paper(c, skia.Path().moveTo(0, -26).cubicTo(18, -4, 22, 8, 12, 18).cubicTo(2, 28, -2, 28, -12, 18).cubicTo(-22, 8, -18, -4, 0, -26), color, depth=2, alpha=a)


def snack_level(u, snacks, dip=0.7, rise=0.025, tau=0.16):
    """Mouth acid level 1 = safe, 0 = deep acid, for a timeline u in 0..1."""
    lv = 1.0
    for ts in snacks:
        d = u - ts
        if d < 0: continue
        g = min(1.0, d / rise) * math.exp(-max(0.0, d - rise) / tau)
        lv -= dip * g * (0.35 + 0.65 * lv)  # deeper dips stack
    return clamp(lv, 0.06, 1.0)


def wave_panel(c, x, y, w, h, snacks, now, title=None, show_labels=True, curve_col="#E8503A"):
    """Acid-wave graph panel, top-left (x,y). now 0..1 draws the curve up to that fraction."""
    rpaper(c, x, y, w, h, 20, "#FFF8EA", depth=12)
    ix, iy, iw, ih = x + 30, y + 54, w - 60, h - 94
    sea_y = iy + ih * 0.30
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ix, iy, iw, ih), 12, 12), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(ix, iy, iw, ih * 0.30), P("#CFEBFA"))
    c.drawRect(skia.Rect.MakeXYWH(ix, sea_y, iw, ih * 0.70), P("#F7C3B8"))
    c.drawRect(skia.Rect.MakeXYWH(ix, sea_y - 3, iw, 6), P("#3C9BDA"))
    N = 140
    pts = []
    for i in range(int(N * clamp(now)) + 1):
        u = i / N
        lv = snack_level(u, snacks)
        pts.append((ix + u * iw, sea_y + (1 - lv) * ih * 0.70 * 0.92 + 4))
    if len(pts) > 2:
        fillp = skia.Path(); fillp.moveTo(pts[0][0], sea_y)
        for p_ in pts: fillp.lineTo(p_[0], max(p_[1], sea_y))
        fillp.lineTo(pts[-1][0], sea_y); fillp.close()
        c.drawPath(fillp, P("#E8503A", a=110))
        c.drawPath(poly_path(pts, close=False), P(curve_col, "stroke", 7))
        c.drawCircle(pts[-1][0], pts[-1][1], 11, P("#FFFFFF")); c.drawCircle(pts[-1][0], pts[-1][1], 7, P(curve_col))
    c.restore()
    for ts in snacks:
        if now >= ts:
            choc_piece(c, ix + ts * iw, iy + ih + 22, 0.42, rot=-6)
    if show_labels:
        text(c, "SAFE", ix + 14, iy + 34, 24, "#2878B5", align="l")
        text(c, "ACID", ix + 14, iy + ih - 12, 24, "#C0392B", align="l")
    if title:
        text(c, title, x + w / 2, y + 38, 30, "#3B2616")


def sailing_ship(c, x, y, s=1.0, t=0.0, tilt=3.0):
    """Old paper ship, waterline centre (x,y). ~520 wide."""
    with T(c, x, y + wob(t, .4, 8), s, rot=wob(t, .35, tilt)):
        for mx, mh in ((-110, 300), (90, 340)):
            rpaper(c, mx - 7, -mh - 40, 14, mh, 3, "#6B4A2A", depth=4)
        for mx, mh, sw in ((-110, 290, 130), (90, 330, 150)):
            sail = skia.Path(); sail.moveTo(mx - sw, -mh); sail.cubicTo(mx - sw * .5 + wob(t, .5, 6), -mh - 14, mx + sw * .5, -mh - 14, mx + sw, -mh)
            sail.cubicTo(mx + sw + 14 + wob(t, .7, 8), -mh * .5 - 40, mx + sw - 6, -90, mx + sw - 10, -86); sail.lineTo(mx - sw + 10, -86)
            sail.cubicTo(mx - sw - 12, -mh * .5 - 40, mx - sw, -mh * .6, mx - sw, -mh); sail.close()
            paper(c, sail, "#FFF3D8", depth=8)
            c.drawLine(mx - sw + 14, -mh * .62, mx + sw - 14, -mh * .62, P("#E2CFA6", "stroke", 3))
        paper(c, poly_path([(90, -382), (150, -366), (90, -350)]), "#E8503A", depth=3)
        hull = skia.Path(); hull.moveTo(-260, -80); hull.lineTo(270, -80); hull.cubicTo(240, 10, 180, 40, 140, 40); hull.lineTo(-140, 40); hull.cubicTo(-190, 40, -240, 10, -260, -80); hull.close()
        paper(c, hull, "#8C5A30", depth=10)
        for k in range(3):
            c.drawLine(-240 + k * 12, -50 + k * 30, 250 - k * 12, -50 + k * 30, P("#6B4122", "stroke", 3))
        for px in (-150, -60, 30, 120, 200):
            cpaper(c, px, -38, 11, "#F2D26B", depth=0, shadow=False); cpaper(c, px, -38, 6, "#3B2A18", depth=0, shadow=False, edge=False)


def sailor(c, x, y, s=1.0, mood="ouch", t=0.0, flip=False, gums=False):
    """Small paper sailor, feet at (x,y), ~220 tall."""
    with T(c, x, y, s, sx=-1 if flip else 1, rot=wob(t, .5, 2)):
        rpaper(c, -22, -60, 18, 60, 7, "#2E3C73", depth=2); rpaper(c, 4, -60, 18, 60, 7, "#2E3C73", depth=2)
        paper(c, rrect_path(-36, -138, 72, 84, 16), "#FFFFFF", depth=4)
        for k in range(4):
            c.drawRect(skia.Rect.MakeXYWH(-36, -128 + k * 20, 72, 8), P("#2E5EAA"))
        rpaper(c, -52, -132, 18, 64, 9, "#FFFFFF", depth=2)
        if mood == "ouch":
            rpaper(c, 30, -122, 18, 50, 9, "#FFFFFF", depth=2); cpaper(c, 18, -172, 13, "#FFDCC0", depth=2)
        else:
            rpaper(c, 34, -130, 18, 64, 9, "#FFFFFF", depth=2)
        cpaper(c, -43, -64, 11, "#FFDCC0", depth=2)
        opaper(c, 0, -176, 44, 46, "#FFDCC0", depth=4)
        paper(c, poly_path([(-48, -190), (48, -190), (40, -222), (0, -236), (-40, -222)]), "#F2F2F2", depth=3)
        rpaper(c, -50, -196, 100, 14, 6, "#2E5EAA", depth=0, shadow=False)
        for ex in (-16, 16):
            cpaper(c, ex, -178, 6, "#2A2230", depth=0, shadow=False, edge=False)
        opaper(c, 0, -166, 8, 6, "#F4B896", depth=0, shadow=False, edge=False)
        if mood == "ouch":
            c.drawLine(-26, -190, -8, -184, P("#2A2230", "stroke", 4)); c.drawLine(26, -190, 8, -184, P("#2A2230", "stroke", 4))
            line(c, [(-14, -150), (-6, -156), (2, -150), (10, -156), (16, -150)], "#7A2D2D", 4)
            paper(c, poly_path([(34, -205), (44, -185), (34, -178), (26, -190)]), "#8FD3FF", depth=1)
        elif mood == "happy":
            c.drawArc(skia.Rect.MakeLTRB(-18, -166, 18, -140), 20, 140, False, P("#7A2D2D", "stroke", 4))
            opaper(c, -30, -162, 8, 5, "#F59AA0", depth=0, shadow=False, edge=False); opaper(c, 30, -162, 8, 5, "#F59AA0", depth=0, shadow=False, edge=False)
        elif mood == "tired":
            c.drawLine(-24, -180, -8, -180, P("#2A2230", "stroke", 4)); c.drawLine(24, -180, 8, -180, P("#2A2230", "stroke", 4))
            c.drawLine(-12, -150, 12, -150, P("#7A2D2D", "stroke", 4))


def mouth_cutaway(c, x, y, s=1.0, swell=0.0, bleed=0.0, loose=0.0, pink=0.0, t=0.0):
    """Open mouth close-up: a row of teeth in gums. swell/bleed/loose/pink 0..1. Centre (x,y). 760 x 360."""
    with T(c, x, y, s):
        rpaper(c, -380, -180, 760, 360, 60, "#8E2B34", depth=12)
        # tongue
        opaper(c, 0, 160, 230, 70, "#E8707E", depth=4)
        # gums top
        gcol = mix("#F26D7E", "#C7283A", swell * .7) if pink < .5 else mix("#C7283A", "#FF9AA8", (pink - .5) * 2)
        gum = skia.Path(); gum.moveTo(-370, -170); gum.lineTo(370, -170); gum.lineTo(370, -60 + swell * 30)
        for i in range(10, -11, -1):
            gum.quadTo(i * 34 + 17, -34 - swell * 40 + (abs(i) % 2) * 0, i * 34 - 0, -62 + swell * 30)
        gum.close()
        paper(c, gum, gcol, depth=6)
        for i in range(-5, 5):
            ox = i * 66 + 33
            dr = 0.0
            if loose > 0 and i in (-1, 2, -4):
                dr = loose * 16 * math.sin(t * 9 + i)
            with T(c, ox + dr, -40 + loose * (8 if i in (-1, 2, -4) else 0), 1.0, rot=dr * .7):
                paper(c, rrect_path(-27, -16, 54, 100, 20), "#FFFDF4", depth=4)
        if bleed > 0:
            for k in range(int(7 * bleed)):
                bx = -220 + k * 74 + (k % 2) * 20
                drop(c, bx, -36 + 20 * (k % 3) + 30 * clamp(bleed * 1.2 - k * .1), 0.55, "#C7141E")


def cube_pile(c, x, y, cs, n, t=0.0, drop_t=None):
    """Pyramid of sugar cubes, bottom-centre (x,y), n cubes shown (cubes fall in from above)."""
    rows = []
    k, r = 0, 0
    while k < n + 20:
        cnt = max(1, 9 - r)
        rows.append(cnt); k += cnt; r += 1
        if cnt == 1: break
    idx = 0
    for r, cnt in enumerate(rows):
        for q in range(cnt):
            if idx >= n: return
            px = x + (q - (cnt - 1) / 2) * cs * 1.02; py = y - cs * 0.5 - r * cs
            if drop_t is not None:
                fall = clamp((drop_t - idx * 0.05) / 0.35)
                if fall <= 0: idx += 1; continue
                py = py - (1 - ebounce(fall)) * 420
            with T(c, px, py, 1.0, rot=(idx * 37 % 9 - 4) * .8):
                rpaper(c, -cs / 2, -cs / 2, cs, cs, cs * .12, "#FFFFFF", depth=3)
            idx += 1


def thread_wall(c, x, y, w, h, broken=0.0, sag=0.0, t=0.0, cols=6, rows=5):
    """Brick wall held by stretchy yellow stitches across every joint. Top-left (x,y). broken/sag 0..1."""
    bw, bh = w / cols, h / rows
    gap = 16
    c.drawRect(skia.Rect.MakeXYWH(x - 10, y - 6, w + 20, h + 12), P("#7A4A32", a=0))
    bricks = []
    for r in range(rows):
        for q in range(-1, cols + 1):
            off = (bw / 2) if r % 2 else 0
            bx = x + q * bw + off
            if bx < x - 4 or bx + bw > x + w + bw / 2 + 4:
                continue
            seed = (r * 7 + q * 3) % 5 - 2
            dy = sag * (6 + r * 9) + sag * seed * 4; dr = sag * seed * 2.6
            bricks.append((r, q, bx, y + r * bh, dy, dr))
    for (r, q, bx, by, dy, dr) in bricks:
        with T(c, bx + bw / 2, by + bh / 2 + dy, 1.0, rot=dr):
            rpaper(c, -(bw - gap) / 2, -(bh - gap) / 2, bw - gap, bh - gap, 6, mix("#D2623E", "#B24A2E", ((r + q) % 3) / 4), depth=3)
    rnd = random.Random(3)
    for r in range(rows - 1):
        ty = y + (r + 1) * bh
        k = 0
        xx = x + (bw / 2 if r % 2 == 0 else 0) + bw * 0.0
        for q in range(0, cols * 2):
            sx_ = x + q * bw / 2 + bw / 4
            if sx_ > x + w: break
            gone = rnd.random() < broken
            ds = sag * (10 + r * 9)
            if gone:
                for dirn in (-1, 1):
                    line(c, [(sx_ + dirn * 3, ty - dirn * -2 + ds), (sx_ + dirn * 11, ty + dirn * 8 + ds), (sx_ + dirn * 8, ty + dirn * 18 + ds)], "#B98A14", 5)
            else:
                zig = [(sx_ - 5, ty - 18 + ds * .6), (sx_ + 6 + wob(t, 1.4, 2, q), ty - 6 + ds * .8), (sx_ - 6, ty + 6 + ds), (sx_ + 5, ty + 18 + ds * 1.1)]
                line(c, zig, "#FFC233", 7)


def worker(c, x, y, s=1.0, t=0.0, spin=1.0, badge=True, slump=0.0):
    """Tiny paper worker with hard hat and orange badge, feet at (x,y)."""
    with T(c, x, y, s, rot=slump * 14):
        rpaper(c, -16, -46, 14, 46, 6, "#3B3552", depth=2); rpaper(c, 2, -46, 14, 46, 6, "#3B3552", depth=2)
        rpaper(c, -26, -108, 52, 66, 14, "#FF9A2E" if False else "#F1C40F", depth=4)
        if badge:
            icon_orange(c, 0, -76, 0.2)
        cpaper(c, 0, -134, 28, "#FFDCC0", depth=3)
        paper(c, poly_path([(-32, -138), (32, -138), (26, -168), (0, -178), (-26, -168)]), "#FF9A2E", depth=3)
        for ex in (-9, 9):
            cpaper(c, ex, -132, 4, "#2A2230", depth=0, shadow=False, edge=False)
        c.drawArc(skia.Rect.MakeLTRB(-8, -128, 8, -116), 20, 140, False, P("#7A2D2D", "stroke", 3))
        with T(c, 30, -86, 1.0, rot=wob(t, 2.0 * spin, 18 * spin)):
            rpaper(c, -6, 0, 12, 40, 6, "#F1C40F", depth=2)
        # spool
        with T(c, 54, -52, 1.0, rot=t * 380 * spin):
            cpaper(c, 0, 0, 16, "#FFC233", depth=3)
            c.drawLine(-14, 0, 14, 0, P("#D9A21B", "stroke", 3)); c.drawLine(0, -14, 0, 14, P("#D9A21B", "stroke", 3))


def tank_glass(c, x, y, w, h, level, t=0.0, label_=None, color="#FF9A2E", ticks=0):
    """Water glass (backup tank). Bottom-centre (x,y)."""
    with T(c, x, y):
        gl = skia.Path(); gl.moveTo(-w / 2, -h); gl.lineTo(w / 2, -h); gl.lineTo(w / 2 - 18, 0); gl.lineTo(-w / 2 + 18, 0); gl.close()
        c.drawPath(gl, P("#BFE8F7", a=110))
        if level > 0:
            top = -h * clamp(level) + 6
            c.save(); c.clipPath(gl, doAntiAlias=True)
            wv = skia.Path(); wv.moveTo(-w, 6)
            for k in range(0, int(w * 2) + 1, 12):
                wv.lineTo(-w + k, top + wob(t, 1.2, 4, k / 30))
            wv.lineTo(w, 6); wv.close()
            c.drawPath(wv, P(color, a=230, shader=vgrad(0, top, 0, 0, lighten(color, .1), darken(color, .15))))
            c.restore()
        c.drawPath(gl, P("#FFFFFF", "stroke", 5, a=210))
        for k in range(1, ticks + 1):
            ty = -h * k / (ticks + 1)
            c.drawLine(w / 2 - 6 - 28, ty, w / 2 - 6, ty, P("#FFFFFF", "stroke", 3, a=200))
        if label_:
            text(c, label_, 0, 44, 28, "#3B2616")


# ---------------------------------------------------------------- foods
def food_orange(c, x, y, s=1.0, cut=False):
    with T(c, x, y, s):
        cpaper(c, 0, 0, 62, "#FF9A2E", depth=8)
        if cut:
            cpaper(c, 0, 0, 52, "#FFE3A8", depth=0, shadow=False, edge=False)
            for k in range(9):
                a = k * 2 * math.pi / 9
                c.drawPath(poly_path([(0, 0), (math.cos(a - .3) * 48, math.sin(a - .3) * 48), (math.cos(a + .3) * 48, math.sin(a + .3) * 48)]), P("#FFB347"))
        else:
            c.drawArc(skia.Rect.MakeLTRB(-40, -44, 8, -6), 200, 60, False, P("#FFC87A", "stroke", 8, a=190))
            paper(c, poly_path([(2, -60), (30, -76), (36, -58), (14, -52)]), "#5FAE4C", depth=2)


def food_broccoli(c, x, y, s=1.0):
    with T(c, x, y, s):
        rpaper(c, -16, -30, 32, 64, 12, "#9BD06C", depth=4)
        for (cx_, cy_, r) in ((-30, -50, 30), (0, -70, 34), (30, -50, 30), (-8, -42, 28), (14, -40, 26)):
            cpaper(c, cx_, cy_, r, "#3E9B4A", depth=4)


def food_strawberry(c, x, y, s=1.0):
    with T(c, x, y, s):
        paper(c, smooth_path([(-40, -36), (0, -50), (40, -36), (28, 20), (0, 50), (-28, 20), (-40, -36)], close=True), "#E5384A", depth=6)
        for (a_, b_) in ((-18, -10), (12, -16), (0, 12), (-10, 28), (20, 8)):
            opaper(c, a_, b_, 3, 5, "#FFE08A", depth=0, shadow=False, edge=False)
        paper(c, poly_path([(-26, -44), (0, -26), (26, -44), (10, -58), (0, -50), (-10, -58)]), "#4DA844", depth=2)


def food_pepper(c, x, y, s=1.0):
    with T(c, x, y, s):
        paper(c, smooth_path([(-40, -30), (-14, -48), (14, -48), (40, -30), (38, 20), (16, 48), (-16, 48), (-38, 20), (-40, -30)], close=True), "#F2B91A", depth=6)
        rpaper(c, -6, -66, 12, 22, 5, "#4DA844", depth=2)


def food_egg(c, x, y, s=1.0):
    with T(c, x, y, s):
        opaper(c, 0, 0, 50, 36, "#FFFFFF", depth=5); opaper(c, 0, 0, 20, 18, "#FFC233", depth=0, shadow=False, edge=False)


def food_rice(c, x, y, s=1.0):
    with T(c, x, y, s):
        paper(c, poly_path([(-60, -10), (60, -10), (44, 44), (-44, 44)]), "#E8503A", depth=5)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-70, -50, 70, -9))
        opaper(c, 0, -10, 56, 40, "#FFFFFF", depth=0, shadow=False, edge=False); c.restore()
        opaper(c, 0, -12, 56, 14, "#FFFFFF", depth=0, shadow=False, edge=False)


def plate(c, x, y, rx=270, ry=60):
    opaper(c, x, y, rx, ry, "#FFFFFF", depth=10); opaper(c, x, y - 2, rx * .8, ry * .72, "#F1EBDD", depth=0, shadow=False, edge=False)


def spark(c, x, y, s=1.0, rot=0.0, color="#FFE08A", a=255):
    with T(c, x, y, s, rot=rot):
        c.drawPath(poly_path([(0, -22), (5, -5), (22, 0), (5, 5), (0, 22), (-5, 5), (-22, 0), (-5, -5)]), P(color, a=a))


def zzz(c, x, y, t, s=1.0):
    for k in range(3):
        u = (t * .6 + k / 3) % 1.0
        text(c, "Z", x + u * 60 + k * 14, y - u * 90, 38 * s * (0.6 + .6 * u), "#6A74B8", a=int(255 * (1 - u)))
