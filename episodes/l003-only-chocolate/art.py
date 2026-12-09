"""Paper-craft 2D drawing kit (Skia). Every shape is a layered paper cut-out: soft drop shadow, top-lit gradient,
bright cut edge. Coordinates are plain pixels; scenes call these helpers with their own layout.
"""
import math, os, random
import skia

_ASSETS_FONTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts"))
FONT_PATHS = [
    os.path.join(_ASSETS_FONTS, "Outfit-ExtraBold.ttf"),
    "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "/usr/share/fonts/truetype/inter/Inter-Black.ttf",
    "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
]
DISPLAY_FONT_PATHS = [
    os.path.join(_ASSETS_FONTS, "Fredoka-Bold.ttf"),
    os.path.join(_ASSETS_FONTS, "Outfit-ExtraBold.ttf"),
    "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "/usr/share/fonts/truetype/inter/Inter-Black.ttf",
]
_TF = None
_TF_DISPLAY = None


def typeface():
    global _TF
    if _TF is None:
        for p in FONT_PATHS:
            if os.path.exists(p):
                _TF = skia.Typeface.MakeFromFile(p); break
        if _TF is None:
            _TF = skia.Typeface.MakeDefault()
    return _TF


def display_typeface():
    global _TF_DISPLAY
    if _TF_DISPLAY is None:
        for p in DISPLAY_FONT_PATHS:
            if os.path.exists(p):
                _TF_DISPLAY = skia.Typeface.MakeFromFile(p); break
        if _TF_DISPLAY is None:
            _TF_DISPLAY = typeface()
    return _TF_DISPLAY


PIXEL = [os.environ.get("FF_PIXEL", "1") != "0"]   # 2026-12-08: all videos use pixel-art look C (hi-bit): low-res, no AA, hard shadows, dark outlines
# 2026-12-08 user: "too jaggy" -> keep the detail, soften the lines. FF_SOFT=1 (default): anti-aliased edges, lower pixel divisor
# (more detail, finer stair-steps) and a smooth upscale. FF_SOFT=0 restores the old hard 1/4-res look.
SOFT_EDGES = os.environ.get("FF_SOFT", "1") != "0"
DIV = int(os.environ.get("FF_DIV", "3" if SOFT_EDGES else "4"))
OUTLINE = "#5B4037"   # style B (soft 16-bit): warm brown outlines, slightly creamy colours
SOFT = "#F6E7CF"
UI_INK = "#2E2520"


DEFER = [None]   # pixel mode: text & pill labels are queued here and drawn crisp at full resolution after the pixel picture is upscaled


def font_aa(size, display=False):
    f = skia.Font(display_typeface() if display else typeface(), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def draw_str(c, s, x, y, f, paint, size=None, display=False):
    """drawString; in pixel mode the text is deferred so letters stay clean (only the pictures are pixel art)."""
    if PIXEL[0] and DEFER[0] is not None and size is not None:
        DEFER[0].append(("str", s, x, y, size, paint, c.getTotalMatrix(), display))
    else:
        c.drawString(s, x, y, f, paint)


def font(size, display=False):
    f = skia.Font(display_typeface() if display else typeface(), size)
    if PIXEL[0] and DEFER[0] is None:
        f.setEdging(skia.Font.Edging.kAlias); f.setSubpixel(False); f.setHinting(skia.FontHinting.kFull)
    else:
        f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True)
    return f


# ---------------------------------------------------------------- colours / math
def col(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(h1, h2, t):
    a = [int(h1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(h, t=0.25): return mix(h, "#ffffff", t)
def darken(h, t=0.25): return mix(h, "#000000", t)


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def sstep(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def eio(x): return sstep(x)
def eback(x, s=1.9):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1
def ebounce(x):
    x = clamp(x)
    if x < 1 / 2.75: return 7.5625 * x * x
    if x < 2 / 2.75: x -= 1.5 / 2.75; return 7.5625 * x * x + 0.75
    if x < 2.5 / 2.75: x -= 2.25 / 2.75; return 7.5625 * x * x + 0.9375
    x -= 2.625 / 2.75; return 7.5625 * x * x + 0.984375
def wob(t, f=1.0, a=1.0, ph=0.0): return a * math.sin(t * f * 2 * math.pi + ph)


PAL = dict(cream="#FFF1D6", cream2="#F6DFB4", kraft="#C99A62", kraft2="#A87A45", choc="#6B3E26", choc2="#4A2918", chocl="#8C5535",
           navy="#1F2A5C", yellow="#FFC233", red="#E8503A", blue="#4FA3E0", teal="#2FB5A0", pink="#F4A3B4", green="#6BB85A",
           orange="#FF9A2E", skin="#FFDCC0", skin2="#F5BF9C", white="#FFFFFF", ink="#2A2230", sky="#BFE3F5", grey="#B9B2A8")


# ---------------------------------------------------------------- paints
def P(color, style="fill", w=1.0, a=255, shader=None, blur=0.0):
    p = skia.Paint(AntiAlias=(not PIXEL[0]) or SOFT_EDGES)
    if PIXEL[0]:
        blur = 0.0
        if shader is not None and not isinstance(color, str):
            shader = None
        elif shader is not None:
            shader = None
    if isinstance(color, str):
        if PIXEL[0] and color not in ("#000000", OUTLINE):
            color = mix(color, SOFT, 0.10)
        p.setColor(col(color, a))
    else:
        p.setColor(color)
    if style == "stroke":
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if shader is not None:
        p.setShader(shader)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def vgrad(x0, y0, x1, y1, c0, c1):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(c0), col(c1)])


def rgrad(cx, cy, r, c0, c1):
    return skia.GradientShader.MakeRadial((cx, cy), r, [col(c0), col(c1)])


# ---------------------------------------------------------------- shapes (paths)
def rrect_path(x, y, w, h, r):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p


def circle_path(cx, cy, r):
    p = skia.Path(); p.addCircle(cx, cy, r); return p


def oval_path(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p


def poly_path(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def smooth_path(pts, close=False):
    """Catmull-Rom through points -> cubic path."""
    p = skia.Path(); p.moveTo(*pts[0]); n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        p.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if close:
        p.close()
    return p


# ---------------------------------------------------------------- paper cut-out
CARDBOARD = [False]


def tint(h):
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    L = (0.3 * r + 0.59 * g + 0.11 * b) / 255
    return mix("#6A4524", "#EBD3A5", clamp(L * 1.05))


def paper(c, path, color, depth=7, edge=True, alpha=255, grad=True, shadow=True, outline=None):
    """One layer of craft paper."""
    if CARDBOARD[0] and isinstance(color, str):
        color = tint(color)
    if PIXEL[0]:
        if shadow and depth > 0:
            c.save(); c.translate(max(4, depth * 0.55), max(4, depth * 0.55)); c.drawPath(path, P("#000000", a=int(60 * alpha / 255))); c.restore()
        c.drawPath(path, P(color, a=alpha))
        c.drawPath(path, P(OUTLINE, "stroke", 5, a=alpha))
        return
    if shadow and depth > 0:
        sp = P("#000000", a=int(70 * alpha / 255), blur=depth * 0.8)
        c.save(); c.translate(depth * 0.25, depth * 0.9); c.drawPath(path, sp); c.restore()
    b = path.getBounds()
    if grad:
        fp = P(color, a=alpha, shader=vgrad(0, b.top(), 0, b.bottom(), lighten(color, 0.14), darken(color, 0.10)))
    else:
        fp = P(color, a=alpha)
    c.drawPath(path, fp)
    if edge:
        c.save(); c.clipPath(path, doAntiAlias=True)
        c.translate(0, 1.6); c.drawPath(path, P(lighten(color, 0.55), "stroke", 2.6, a=min(alpha, 170)))
        c.restore()
        c.drawPath(path, P(darken(color, 0.35), "stroke", 1.1, a=min(alpha, 90)))
    if outline:
        c.drawPath(path, P(outline, "stroke", 3))


def rpaper(c, x, y, w, h, r, color, **kw):
    paper(c, rrect_path(x, y, w, h, r), color, **kw)


def cpaper(c, cx, cy, r, color, **kw):
    paper(c, circle_path(cx, cy, r), color, **kw)


def opaper(c, cx, cy, rx, ry, color, **kw):
    paper(c, oval_path(cx, cy, rx, ry), color, **kw)


def line(c, pts, color, w=6, a=255, smooth=True):
    path = smooth_path(pts) if smooth and len(pts) > 2 else poly_path(pts, close=False)
    c.drawPath(path, P(color, "stroke", w, a=a))


def text(c, s, x, y, size, color="#2A2230", align="c", a=255, shadow=0, stroke=None, sw=0, minsz=40, display=True):
    f = font_aa(size, display=display)
    w = f.measureText(s)
    if align == "c": x -= w / 2
    elif align == "r": x -= w
    if shadow:
        sp = skia.Paint(AntiAlias=True, Color=col("#1A1412", int(a * 0.42)))
        sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(2.0, shadow * 0.85)))
        draw_str(c, s, x, y + shadow * 0.9, f, sp, size, display=display)
        # Subtle crisp outline for hero display text so bright yellow/white pops over dark skies
        if stroke is None and size >= 52:
            op = skia.Paint(AntiAlias=True, Color=col(UI_INK, int(a * 0.88)), Style=skia.Paint.kStroke_Style,
                            StrokeWidth=max(4.0, size * 0.065), StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
            draw_str(c, s, x, y, f, op, size, display=display)
    if stroke:
        op = skia.Paint(AntiAlias=True, Color=col(stroke, a), Style=skia.Paint.kStroke_Style,
                        StrokeWidth=sw, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
        draw_str(c, s, x, y, f, op, size, display=display)
    fp = skia.Paint(AntiAlias=True, Color=col(color, a))
    draw_str(c, s, x, y, f, fp, size, display=display)
    return w


def draw_label_fullres(c, s, cx, cy, size=44, color="#FFFDF7", ink="#241E1A", rot=0.0, pad=(34, 16), a=255, border=None):
    """Crisp full-resolution craft-paper pill badge (soft drop shadow + crisp dark border + Fredoka Bold)."""
    if a <= 1:
        return
    f = font_aa(size, display=True)
    w = f.measureText(s)
    m = f.getMetrics()
    # Optical vertical centering using cap height / ascent-descent
    cap_h = abs(m.fCapHeight) if m.fCapHeight else size * 0.72
    bw = w + 2 * pad[0]
    bh = max(size * 1.12, cap_h) + 2 * pad[1]
    r = bh * 0.5
    bcol = border or UI_INK

    c.save()
    c.translate(cx, cy)
    if rot:
        c.rotate(rot)
    rect = skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh)
    rr = skia.RRect.MakeRectXY(rect, r, r)

    # Soft layered craft-paper drop shadow
    sp = skia.Paint(AntiAlias=True, Color=col("#261A12", int(a * 0.24)))
    sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10.0))
    c.save(); c.translate(0, 7); c.drawRRect(rr, sp); c.restore()

    # Pill fill + crisp dark espresso border
    c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col(color, a)))
    bp = skia.Paint(AntiAlias=True, Color=col(bcol, a), Style=skia.Paint.kStroke_Style, StrokeWidth=3.8)
    c.drawRRect(rr, bp)

    # Optically centered text
    ty = cap_h * 0.5 - 1.0
    c.drawString(s, -w / 2, ty, f, skia.Paint(AntiAlias=True, Color=col(ink, a)))
    c.restore()


def label(c, s, cx, cy, size=44, color="#FFFDF7", ink="#241E1A", rot=0.0, pad=(34, 16), a=255, border=None):
    """Crisp craft-paper pill label; deferred in pixel mode so both badge & text stay razor-sharp."""
    if color == "#FFF6E0":
        color = "#FFFDF7"
    if PIXEL[0] and DEFER[0] is not None:
        DEFER[0].append(("label", s, cx, cy, size, color, ink, 0.0, pad, a, border, c.getTotalMatrix()))
    else:
        draw_label_fullres(c, s, cx, cy, size, color, ink, rot, pad, a, border)


def with_alpha(c, a, fn):
    if a >= 0.999:
        fn(); return
    if a <= 0.001:
        return
    c.saveLayerAlpha(None, int(255 * a)); fn(); c.restore()


class T:
    """Transform scope:  with T(c, x, y, s=1, rot=0, sx=1): ..."""
    def __init__(self, c, x=0, y=0, s=1.0, rot=0.0, sx=1.0, sy=None):
        self.c, self.x, self.y, self.s, self.rot, self.sx, self.sy = c, x, y, s, rot, sx, sy
    def __enter__(self):
        self.c.save(); self.c.translate(self.x, self.y)
        if self.rot: self.c.rotate(self.rot)
        self.c.scale(self.s * self.sx, self.s * (self.sy if self.sy is not None else 1.0)); return self
    def __exit__(self, *a): self.c.restore()


# ---------------------------------------------------------------- backgrounds
_GRAIN = {}


def grain_shader(W, H):
    k = (W, H)
    if k not in _GRAIN:
        _GRAIN[k] = skia.PerlinNoiseShader.MakeFractalNoise(0.9, 0.9, 2, 7.0)
    return _GRAIN[k]


def finish(c, W, H, vig=0.30):
    """Paper grain + soft vignette over the whole frame."""
    if PIXEL[0]:
        return
    c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", a=14, shader=grain_shader(W, H)))
    c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", shader=skia.GradientShader.MakeRadial((W / 2, H / 2), max(W, H) * 0.75, [col("#000000", 0), col("#1b0f08", int(255 * vig))])))


def wall(c, W, H, base="#F7E3B8", stripe="#EFD3A0", step=96, ph=0.0):
    c.drawRect(skia.Rect.MakeWH(W, H), P(base, shader=vgrad(0, 0, 0, H, lighten(base, .12), base)))
    x = -step + (ph % step)
    while x < W:
        c.drawRect(skia.Rect.MakeXYWH(x, 0, step / 2, H), P(stripe, a=120)); x += step


def layered_hills(c, W, H, y0, colors, t=0.0, amp=36):
    for i, cl in enumerate(colors):
        pts = [(x, y0 + i * 60 + amp * math.sin(x / (230 + 40 * i) + i * 1.7 + t * .15)) for x in range(-40, W + 100, 80)]
        path = smooth_path(pts); path.lineTo(W + 100, H + 40); path.lineTo(-40, H + 40); path.close()
        paper(c, path, cl, depth=10 + i * 2)


def sea(c, W, H, y0, t, colors=("#5CB6E0", "#3B97CF", "#2B7DB8", "#1F6399")):
    for i, cl in enumerate(colors):
        yy = y0 + i * 70
        pts = [(x, yy + 20 * math.sin(x / 140 + t * (1.0 + i * .25) + i * 2)) for x in range(-60, W + 120, 60)]
        path = smooth_path(pts); path.lineTo(W + 120, H + 40); path.lineTo(-60, H + 40); path.close()
        paper(c, path, cl, depth=8)


def table(c, W, H, y, color="#B98354"):
    rpaper(c, -40, y, W + 80, H - y + 40, 0, color, depth=12)
    for i in range(8):
        c.drawRect(skia.Rect.MakeXYWH(0, y + 40 + i * 46, W, 2), P(darken(color, .25), a=50))


# ---------------------------------------------------------------- icons
def icon_flame(c, cx, cy, s=1.0, color="#FF7A2E"):
    p = skia.Path(); p.moveTo(0, -62); p.cubicTo(30, -34, 52, -6, 40, 28); p.cubicTo(32, 52, 8, 62, 0, 62)
    p.cubicTo(-8, 62, -34, 52, -40, 28); p.cubicTo(-48, -2, -18, -20, 0, -62); p.close()
    with T(c, cx, cy, s):
        paper(c, p, color, depth=5)
        inner = skia.Path(); inner.moveTo(0, -8); inner.cubicTo(18, 12, 24, 30, 10, 44); inner.cubicTo(4, 50, -4, 50, -10, 44)
        inner.cubicTo(-24, 30, -14, 8, 0, -8); inner.close()
        paper(c, inner, "#FFD052", depth=2)


def icon_brick(c, cx, cy, s=1.0):
    with T(c, cx, cy, s):
        rpaper(c, -52, -30, 104, 60, 8, "#D2623E", depth=5)
        for dx in (-26, 26):
            c.drawLine(dx, -30, dx, 0, P("#9C3F25", "stroke", 3))
        c.drawLine(-52, 0, 52, 0, P("#9C3F25", "stroke", 3)); c.drawLine(0, 0, 0, 30, P("#9C3F25", "stroke", 3))


def icon_broom(c, cx, cy, s=1.0):
    with T(c, cx, cy, s, rot=-20):
        rpaper(c, -5, -70, 10, 78, 5, "#C79A5B", depth=3)
        paper(c, poly_path([(-26, 6), (26, 6), (36, 62), (-36, 62)]), "#E8C25C", depth=5)
        for k in range(-3, 4):
            c.drawLine(k * 9, 14, k * 11, 60, P("#B8902F", "stroke", 2.4))


def icon_bone(c, cx, cy, s=1.0):
    with T(c, cx, cy, s, rot=-25):
        rpaper(c, -40, -11, 80, 22, 10, "#F4EBD8", depth=4)
        for sx in (-1, 1):
            cpaper(c, sx * 44, -13, 15, "#F4EBD8", depth=3, shadow=False); cpaper(c, sx * 44, 13, 15, "#F4EBD8", depth=3, shadow=False)


def icon_nail(c, cx, cy, s=1.0):
    with T(c, cx, cy, s, rot=35):
        rpaper(c, -5, -34, 10, 90, 3, "#9AA3AD", depth=4)
        paper(c, poly_path([(-5, 54), (5, 54), (0, 72)]), "#9AA3AD", depth=2)
        rpaper(c, -22, -48, 44, 16, 6, "#B9C2CC", depth=4)


def icon_orange(c, cx, cy, s=1.0, empty=False):
    with T(c, cx, cy, s):
        cpaper(c, 0, 0, 54, "#FF9A2E", depth=5)
        cpaper(c, 0, 0, 44, "#FFE3A8", depth=0, shadow=False, edge=False)
        for k in range(8):
            a = k * math.pi / 4
            seg = poly_path([(0, 0), (math.cos(a - .34) * 40, math.sin(a - .34) * 40), (math.cos(a + .34) * 40, math.sin(a + .34) * 40)])
            c.drawPath(seg, P("#FFB347"))


def icon_cube(c, cx, cy, s=1.0):
    with T(c, cx, cy, s):
        rpaper(c, -22, -22, 44, 44, 5, "#FFFFFF", depth=4)
        for (x, y) in ((-9, -9), (7, -6), (-4, 8)):
            c.drawCircle(x, y, 1.8, P("#E3DAC8"))


# ---------------------------------------------------------------- chocolate
def choc_bar(c, cx, cy, s=1.0, rot=0.0, wrapper=True, bite=0):
    with T(c, cx, cy, s, rot=rot):
        rpaper(c, -64, -34, 128, 68, 8, "#6B3E26", depth=6)
        for i in range(4):
            for j in range(2):
                x = -60 + i * 30.5; y = -30 + j * 33.5
                rpaper(c, x, y, 28, 31, 4, "#7C4A2F", depth=1.5, shadow=False)
        if wrapper:
            rpaper(c, -66, 8, 132, 34, 6, "#E8503A", depth=4)
            rpaper(c, -54, 16, 108, 16, 4, "#FFC233", depth=0, shadow=False, edge=False)


def choc_piece(c, cx, cy, s=1.0, rot=0.0):
    with T(c, cx, cy, s, rot=rot):
        rpaper(c, -22, -22, 44, 44, 6, "#7C4A2F", depth=4)
        rpaper(c, -14, -14, 28, 28, 4, "#8E5A3B", depth=0, shadow=False, edge=False)


# ---------------------------------------------------------------- faces / kids
EYE = {"mia": "#C0392B", "leo": "#2F7FD0"}


def kid(c, x, y, s=1.0, who="mia", mouth="smile", look=(0, 0), blink=False, arm_l=(14, 0), arm_r=(14, 0), bob=0.0, lean=0.0,
        flip=False, hold_l=None, hold_r=None, sad=False, goggles=True, sweat=False, walk=0.0, cheeks=True, jaw=False):
    """Chibi paper kid centred at feet (x, y). 460 px tall at s=1. arm_* = (angle deg outward from hanging down; 180 = straight up, extension 0..1)."""
    mia = who == "mia"
    skin, skin2 = PAL["skin"], PAL["skin2"]
    hair = "#2F2A45" if mia else "#8A5A2B"
    hair2 = "#453D66" if mia else "#A97433"
    with T(c, x, y + bob, s, rot=lean, sx=-1 if flip else 1):
        # legs
        sw = math.sin(walk * 6.28) * 14
        for sx_, off in ((-22, sw), (22, -sw)):
            rpaper(c, sx_ - 13, -78, 26, 70 + 0, 12, "#FBEFE0" if mia else "#E5C79A", depth=3)
            opaper(c, sx_ + off * .2, -4, 22, 12, "#3B3552" if mia else "#7B4A2A", depth=3)
        # body
        if mia:
            paper(c, poly_path([(-48, -78), (48, -78), (62, -150), (-62, -150)]), "#C93D3D", depth=5)  # skirt
            paper(c, rrect_path(-50, -230, 100, 96, 22), "#FFFFFF", depth=5)                        # blouse
            paper(c, poly_path([(-50, -226), (50, -226), (28, -170), (0, -150), (-28, -170)]), "#1F2A5C", depth=3)  # sailor collar
            paper(c, poly_path([(-10, -170), (10, -170), (0, -140)]), "#E8503A", depth=2)
        else:
            paper(c, rrect_path(-52, -232, 104, 118, 24), "#6FC3F0", depth=5)                        # jacket
            c.drawLine(0, -232, 0, -116, P("#3C8FC0", "stroke", 4))
            paper(c, rrect_path(-52, -140, 104, 28, 6), "#5AAEE0", depth=0, shadow=False, edge=False)
            rpaper(c, -52, -118, 104, 46, 10, "#4A5B7A", depth=4)                                    # shorts
        # arms
        for side, (ang, ext), hold in ((-1, arm_l, hold_l), (1, arm_r, hold_r)):
            with T(c, side * 54, -216, 1.0, rot=-side * ang):
                ln = 70 + 28 * ext
                rpaper(c, -12, -4, 24, ln, 12, "#FFFFFF" if mia else "#6FC3F0", depth=3)
                cpaper(c, 0, ln + 2, 14, skin, depth=2)
        # head
        # back hair
        opaper(c, 0, -330, 112, 108, hair, depth=6) if mia else None
        if mia:
            for sx_ in (-1, 1):  # twin tails
                paper(c, poly_path([(sx_ * 92, -360), (sx_ * 150, -270), (sx_ * 130, -180), (sx_ * 100, -250)]), hair, depth=4)
        opaper(c, 0, -322, 106, 100, skin, depth=6)
        # hair front / bangs
        if mia:
            paper(c, poly_path([(-108, -330), (-96, -400), (-40, -430), (40, -430), (96, -400), (108, -330), (84, -362), (66, -318), (44, -366), (20, -312), (0, -372),
                                (-22, -312), (-46, -366), (-68, -318), (-86, -362)]), hair2, depth=4)
        else:
            paper(c, poly_path([(-108, -318), (-100, -396), (-50, -436), (10, -440), (70, -424), (106, -380), (108, -318), (86, -354), (70, -304), (46, -358), (24, -306), (2, -366),
                                (-20, -308), (-44, -362), (-72, -312), (-90, -352)]), hair2, depth=4)
            if goggles:
                rpaper(c, -92, -404, 184, 16, 8, "#2B3548", depth=2)
                for gx in (-40, 40):
                    cpaper(c, gx, -396, 26, "#F2C94C", depth=3); cpaper(c, gx, -396, 18, "#BFE8F7", depth=0, shadow=False, edge=False)
        # eyes
        lx, ly = look
        for ex in (-40, 40):
            if blink:
                c.drawLine(ex - 20, -316, ex + 20, -316, P("#2A2230", "stroke", 5))
            else:
                opaper(c, ex, -318, 25, 33, "#FFFFFF", depth=0, shadow=False, edge=False)
                opaper(c, ex + lx * 8, -314 + ly * 8, 19, 26, EYE[who], depth=0, shadow=False, edge=False)
                opaper(c, ex + lx * 9, -312 + ly * 9, 10, 15, "#1B1226", depth=0, shadow=False, edge=False)
                cpaper(c, ex + lx * 8 - 7, -326 + ly * 8, 6.5, "#FFFFFF", depth=0, shadow=False, edge=False)
                cpaper(c, ex + lx * 8 + 6, -304 + ly * 8, 3.2, "#FFFFFF", depth=0, shadow=False, edge=False)
                c.drawArc(skia.Rect.MakeLTRB(ex - 28, -358, ex + 28, -296), 200, 140, False, P("#2A2230", "stroke", 5))
        if sad:
            c.drawLine(-62, -352, -22, -344, P("#2A2230", "stroke", 5)); c.drawLine(62, -352, 22, -344, P("#2A2230", "stroke", 5))
        if cheeks:
            for ex in (-62, 62):
                opaper(c, ex, -276, 17, 10, "#F59AA0", depth=0, shadow=False, edge=False)
        # mouth
        mp = P("#7A2D2D", "stroke", 5)
        if mouth == "smile":
            c.drawArc(skia.Rect.MakeLTRB(-20, -290, 20, -258), 20, 140, False, mp)
        elif mouth == "open":
            opaper(c, 0, -268, 16, 20, "#8E2B34", depth=0, shadow=False, edge=False); opaper(c, 0, -258, 9, 8, "#F57C86", depth=0, shadow=False, edge=False)
        elif mouth == "big":
            paper(c, poly_path([(-26, -282), (26, -282), (20, -250), (0, -240), (-20, -250)]), "#8E2B34", depth=0, shadow=False, edge=False)
            c.drawRect(skia.Rect.MakeLTRB(-22, -282, 22, -272), P("#FFFFFF"))
        elif mouth == "flat":
            c.drawLine(-14, -268, 14, -268, mp)
        elif mouth == "wavy":
            line(c, [(-20, -268), (-10, -274), (0, -266), (10, -274), (20, -268)], "#7A2D2D", 5)
        elif mouth == "o":
            opaper(c, 0, -266, 9, 12, "#8E2B34", depth=0, shadow=False, edge=False)
        if sweat:
            paper(c, poly_path([(88, -380), (98, -356), (88, -346), (78, -356)]), "#8FD3FF", depth=1)
        if jaw:
            for sx_ in (-1, 1):
                pass
        # randoseru strap for Mia
        if mia:
            c.drawLine(-36, -226, -30, -160, P("#C93D3D", "stroke", 9)); c.drawLine(36, -226, 30, -160, P("#C93D3D", "stroke", 9))
