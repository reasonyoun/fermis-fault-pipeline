"""Infographic kit (design lab 03, 2026-12-28): higher-detail building blocks for explanation scenes.

User ask 12-28: "인포그래픽 디테일도 좀 올려줘". Rules kept: force colours (red push, blue pull, yellow friction/heat),
paper depth + shadows + gradients, few numbers, plain (non-pixel) fonts.

Everything here draws with direct Skia paints where a smooth gradient is wanted, because art.P() turns shaders off in
pixel mode. Set FF_INFO=0 to make diagram_bg() fall back to a flat fill (old look).
"""
import math, os
import skia
from art import *

INFO = os.environ.get("FF_INFO", "1") != "0"


def _paint(a=255, aa=True):
    p = skia.Paint(AntiAlias=aa); p.setAlphaf(a / 255.0); return p


def lin(c, rect, c0, c1, vertical=True, a=255):
    p = _paint()
    x0, y0, x1, y1 = rect.left(), rect.top(), rect.right(), rect.bottom()
    pts = [(x0, y0), (x0, y1)] if vertical else [(x0, y0), (x1, y0)]
    p.setShader(skia.GradientShader.MakeLinear(pts, [col(c0, a), col(c1, a)]))
    c.drawRect(rect, p)


def soft_shadow(c, path, dx=10, dy=14, blur=14, a=90):
    p = _paint(); p.setColor(col("#0B1430", a)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.save(); c.translate(dx, dy); c.drawPath(path, p); c.restore()


# ------------------------------------------------------------------ backgrounds
def diagram_bg(c, X, c0="#1B2A5C", c1="#4A6FB0", grid=True):
    """Smooth gradient + faint blueprint grid + soft corner vignette (instead of a flat navy fill)."""
    if not INFO:
        c.drawRect(skia.Rect.MakeWH(X.W, X.H), P(c0)); return
    lin(c, skia.Rect.MakeWH(X.W, X.H), c0, c1)
    if grid:
        for x in range(0, X.W + 1, 60):
            c.drawLine(x, 0, x, X.H, P("#FFFFFF", "stroke", 2 if x % 240 else 3, a=14 if x % 240 else 26))
        for y in range(0, X.H + 1, 60):
            c.drawLine(0, y, X.W, y, P("#FFFFFF", "stroke", 2 if y % 240 else 3, a=14 if y % 240 else 26))
    p = _paint()
    p.setShader(skia.GradientShader.MakeRadial((X.W / 2, X.H * .45), X.H * .75, [col("#000000", 0), col("#000000", 0), col("#050A20", 120)], [0, .55, 1]))
    c.drawRect(skia.Rect.MakeWH(X.W, X.H), p)


# ------------------------------------------------------------------ arrows
def fat_arrow(c, x0, y0, x1, y1, color, w=26, a=255, head=2.3, shadow=True, outline="#22252E"):
    """Filled, tapered arrow with a dark outline, a lighter highlight stripe and a drop shadow."""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 4: return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    hl = min(L * .45, w * 1.7); hw = w * head / 2
    path = poly_path([(0, -w * .32), (L - hl, -w / 2), (L - hl, -hw), (L, 0), (L - hl, hw), (L - hl, w / 2), (0, w * .32)])
    c.save(); c.translate(x0, y0); c.rotate(ang)
    if shadow: soft_shadow(c, path, 6, 8, 8, int(80 * a / 255))
    c.drawPath(path, P(color, a=a))
    c.drawPath(path, P(outline, "stroke", 4, a=int(a * .8)))
    c.drawLine(w * .3, -w * .12, L - hl - 4, -w * .2, P(lighten(color, .45), "stroke", max(3, w * .16), a=int(a * .8)))
    c.restore()


def heat_ribbon(c, x, y, h, t, s=1.0, a=230, color="#FF8A2E", speed=1.0, ph=0.0):
    """Wavy rising heat (a ribbon that wiggles upward) - reads as 'heat' better than a straight arrow."""
    pts = []
    for i in range(14):
        u = i / 13
        pts.append((x + math.sin(u * 7 + t * 6 * speed + ph) * 14 * s * (0.4 + u), y - u * h))
    fade = smooth_path(pts)
    c.drawPath(fade, P(darken(color, .35), "stroke", 15 * s, a=int(a * .6)))
    c.drawPath(fade, P(color, "stroke", 10 * s, a=a))
    c.drawPath(fade, P("#FFE3B0", "stroke", 3 * s, a=int(a * .8)))
    hx, hy = pts[-1]
    with T(c, hx, hy, s):
        c.drawPath(poly_path([(0, -16), (12, 4), (-12, 4)]), P(color, a=a))


# ------------------------------------------------------------------ panels & charts
def card(c, x, y, w, h, title=None, tint="#FFF8EA", head="#2A3A78", grid=True, r=22):
    """Paper card with soft shadow, coloured header strip and graph-paper grid."""
    path = rrect_path(x, y, w, h, r)
    soft_shadow(c, path, 10, 16, 16, 110)
    c.drawPath(path, P(tint))
    lin(c, skia.Rect.MakeXYWH(x, y, w, h), "#FFFFFF", "#F1E2C4", a=110)
    if grid:
        c.save(); c.clipPath(path, doAntiAlias=True)
        for gx in range(int(x) + 40, int(x + w), 40):
            c.drawLine(gx, y, gx, y + h, P("#7FA3D6", "stroke", 2, a=40))
        for gy in range(int(y) + 40, int(y + h), 40):
            c.drawLine(x, gy, x + w, gy, P("#7FA3D6", "stroke", 2, a=40))
        c.restore()
    if title:
        c.save(); c.clipPath(path, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, 70), P(head)); c.restore()
        text(c, title, x + w / 2, y + 50, 40, "#FFE08A")
    c.drawPath(path, P("#22252E", "stroke", 4, a=150))


def icon_thermo(c, x, y, s=1.0, level=.6, color="#E8503A"):
    with T(c, x, y, s):
        rpaper(c, -9, -52, 18, 50, 9, "#FFF8EA", depth=2)
        c.drawRect(skia.Rect.MakeLTRB(-4, -48 + 40 * (1 - level), 4, -4), P(color))
        cpaper(c, 0, 4, 14, color, depth=2)


def icon_clock(c, x, y, s=1.0, t=0.0):
    with T(c, x, y, s):
        cpaper(c, 0, 0, 22, "#FFF8EA", depth=2)
        c.drawLine(0, 0, 0, -14, P("#22252E", "stroke", 4)); c.drawLine(0, 0, 10 * math.cos(t), 10 * math.sin(t), P("#22252E", "stroke", 3))


def curve(c, pts, color, w=12, fill_to=None, a=255, head=True):
    """Thick outlined curve; optional soft area fill down to y=fill_to; glowing dot at the leading end."""
    if len(pts) < 2: return
    if fill_to is not None:
        ar = smooth_path(pts); ar.lineTo(pts[-1][0], fill_to); ar.lineTo(pts[0][0], fill_to); ar.close()
        c.drawPath(ar, P(color, a=int(38 * a / 255)))
    p = smooth_path(pts)
    c.drawPath(p, P("#22252E", "stroke", w + 6, a=int(a * .7)))
    c.drawPath(p, P(color, "stroke", w, a=a))
    c.drawPath(p, P(lighten(color, .5), "stroke", max(2, w * .25), a=int(a * .7)))
    if head:
        hx, hy = pts[-1]
        c.drawCircle(hx, hy, w * 1.6, P(color, a=int(70 * a / 255)))
        c.drawCircle(hx, hy, w * .95, P("#FFFFFF", a=a)); c.drawCircle(hx, hy, w * .6, P(color, a=a))


# ------------------------------------------------------------------ cross-sections
def skin_section(c, x, y, w, u=1.0, blanket=1.0, t=0.0):
    """Skin cut-away: warm-air blanket above, skin with pores, fat, muscle. blanket 0..1 = how much still air stays on top."""
    a = int(255 * u)
    if blanket > 0.01:
        bh = 30 + 110 * blanket
        bp = rrect_path(x + 10, y - bh, w - 20, bh + 20, 30)
        c.drawPath(bp, P("#FFA24A", a=int(185 * u * blanket)))
        c.drawPath(bp, P("#FFD9A8", "stroke", 4, a=int(150 * u * blanket)))
        for k in range(int(5 + 6 * blanket)):
            bx = x + 40 + ((k * 97 + t * 20) % (w - 80)); by = y - 18 - (k * 31) % max(10, int(bh - 30))
            c.drawCircle(bx, by, 7, P("#FFD9A8", a=int(140 * u * blanket)))
    layers = [(0, 46, "#F2C9A0", "skin"), (46, 50, "#F7E07A", "fat"), (96, 54, "#D9605A", "muscle")]
    path = rrect_path(x, y, w, 150, 26)
    soft_shadow(c, path, 8, 12, 12, int(100 * u))
    c.save(); c.clipPath(path, doAntiAlias=True)
    for (oy, hh, colr, nm) in layers:
        c.drawRect(skia.Rect.MakeXYWH(x, y + oy, w, hh), P(colr, a=a))
        c.drawRect(skia.Rect.MakeXYWH(x, y + oy, w, 6), P(lighten(colr, .35), a=a))
    for k in range(9):
        px = x + 50 + k * (w - 100) / 8
        c.drawCircle(px, y + 18, 5, P("#B77A55", a=int(a * .8)))
    for k in range(5):
        px = x + 90 + k * (w - 180) / 4
        c.drawPath(smooth_path([(px - 30, y + 120), (px, y + 108), (px + 30, y + 122)]), P("#A8423E", "stroke", 5, a=int(a * .8)))
    c.restore()
    c.drawPath(path, P("#22252E", "stroke", 4, a=int(a * .7)))
    for (oy, hh, colr, nm) in layers:
        text(c, nm, x + w + 16, y + oy + hh * .5 + 13, 34, "#FFFFFF", align="l", a=a)


# ------------------------------------------------------------------ scales
def temp_scale(c, x, top, per, lo=-25, hi=0, step=5, u=1.0):
    """Thermometer-style vertical scale: rounded tube, colour bands from pale (warm) to deep blue (cold), ticks."""
    a = int(255 * u)
    yy = lambda d: top - d * per
    tube = rrect_path(x - 40, yy(hi) - 40, 80, (hi - lo) * per + 80, 40)
    soft_shadow(c, tube, 8, 12, 12, int(100 * u))
    c.drawPath(tube, P("#FFF8EA", a=a))
    p = _paint(a)
    p.setShader(skia.GradientShader.MakeLinear([(0, yy(hi)), (0, yy(lo))], [col("#CFEFFF"), col("#5DA9E9"), col("#1F3C8A")], [0, .5, 1]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 22, yy(hi) - 20, x + 22, yy(lo) + 20), 22, 22), p)
    c.drawPath(tube, P("#22252E", "stroke", 4, a=int(a * .8)))
    for d in range(hi, lo - 1, -step):
        c.drawLine(x + 40, yy(d), x + 72, yy(d), P("#FFFFFF", "stroke", 5, a=a))
        text(c, str(d), x - 60, yy(d) + 14, 40, "#FFFFFF", align="r", a=a)
    for d in range(hi, lo - 1, -1):
        if d % step: c.drawLine(x + 40, yy(d), x + 56, yy(d), P("#FFFFFF", "stroke", 3, a=int(a * .6)))
    return yy


def level_line(c, x0, x1, y, color, tag, tag_x, above=True, u=1.0, icon=None):
    """Dashed level line with a pin dot at the scale and a labelled tag."""
    a = int(255 * u)
    k = x0
    while k < x1:
        c.drawLine(k, y, min(k + 34, x1), y, P(color, "stroke", 8, a=a)); k += 52
    c.drawCircle(x0, y, 14, P(color, a=a)); c.drawCircle(x0, y, 7, P("#FFFFFF", a=a))
    if tag: label(c, tag, tag_x, y - 52 if above else y + 72, 48, a=a)
