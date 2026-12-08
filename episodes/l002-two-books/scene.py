"""L002 Manim overlays (transparent). One Scene class, one segment per run:

    FF_TIMING=out/timing.json FF_SEG=stopwatch manim render -t scene.py Seg

Each segment lives on top of the matching paper-diorama shot. Times are anchored to the real narration
(beat start/end from timing.json); inside a beat we place things by position-in-the-sentence.
Everything is drawn as paper: boxed captions with a solid colour fill and a soft cut-paper shadow.
"""
from __future__ import annotations

import json
import os

import numpy as np
import yaml
from manim import (DOWN, LEFT, RIGHT, UP, ORIGIN, UL, UR, Create, FadeIn, FadeOut, Line, Rectangle, RoundedRectangle, Scene,
                   Text, VGroup, ValueTracker, always_redraw, config, rate_functions, Circle, Dot, Arc, Polygon, Transform, ReplacementTransform,
                   AnimationGroup, Succession, Write, GrowFromEdge, LaggedStart, Indicate)

HERE = os.path.dirname(os.path.abspath(__file__))
config.background_color = "#000000"
config.background_opacity = 0.0 if config.transparent else 1.0
FONT = "Inter"
INK = "#22252E"; PAPER = "#FFF6E0"; AMBER = "#FFC233"; BLUE = "#4FB6F0"; RED = "#E8433F"; GREEN = "#43B57A"; NAVY = "#1F2A55"; WHITE = "#FFFFFF"
FW, FH = 14.222, 8.0


def T(s, size=40, color=INK, weight="BOLD", **kw):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight, **kw)


def paper_box(content, fill=AMBER, ink=INK, size=40, pad=(0.55, 0.32), shadow=True, radius=0.22):
    if isinstance(content, str):
        return top_caption(content, fill, ink, size, 0)
    t = content if not isinstance(content, str) else T(content, size, ink)
    box = RoundedRectangle(width=t.width + 2 * pad[0], height=t.height + 2 * pad[1], corner_radius=radius, fill_color=fill, fill_opacity=1,
                           stroke_color="#00000022", stroke_width=2)
    g = VGroup(box, t.move_to(box))
    if shadow:
        sh = RoundedRectangle(width=box.width, height=box.height, corner_radius=radius, fill_color="#000000", fill_opacity=0.22, stroke_width=0)
        sh.move_to(box).shift(DOWN * 0.07 + RIGHT * 0.05)
        g = VGroup(sh, box, t)
    return g


SEGS = {}


def seg(name, *beats):
    def deco(fn):
        SEGS[name] = dict(beats=list(beats), fn=fn)
        return fn
    return deco


class Seg(Scene):
    def setup(self):
        super().setup()
        self.timing = json.load(open(os.environ["FF_TIMING"]))["beats"]
        self.spec = {b["id"]: b for b in yaml.safe_load(open(os.path.join(HERE, "episode.yaml"), encoding="utf-8"))["beats"]}
        name = os.environ["FF_SEG"]
        self.name, self.beats = name, SEGS[name]["beats"]
        t, self.span = 0.0, {}
        for b in self.timing:
            self.span[b["id"]] = (t, t + b["dur"]); t += b["dur"]
        self.S = self.span[self.beats[0]][0]; self.E = self.span[self.beats[-1]][1]

    def T(self, beat, p=0.0):
        """segment-time at fraction p of the *spoken* part of a beat"""
        a, b = self.span[beat]
        lead = float(self.spec[beat].get("lead", 0.0)); pad = float(self.spec[beat].get("pad", 0.25))
        a, b = a + lead, b - pad
        return a + (b - a) * p - self.S

    def word(self, beat, needle):
        """fraction of the spoken beat at which `needle` starts (by character position)"""
        txt = self.spec[beat]["say"].lower()
        i = txt.find(needle.lower())
        return max(0.0, i / max(1, len(txt))) if i >= 0 else 0.5

    def wait_until(self, t):
        d = t - self.renderer.time
        if d > 0.02:
            self.wait(d)

    def at(self, beat, p=0.0):
        self.wait_until(self.T(beat, p))

    def at_word(self, beat, needle, lag=0.0):
        self.wait_until(self.T(beat, self.word(beat, needle)) + lag)

    def construct(self):
        SEGS[self.name]["fn"](self)
        self.wait_until(self.E - self.S)


def top_caption(s, fill=AMBER, ink=INK, size=42, y=3.1):
    """Paper-label caption: cream card, dark ink, a coloured highlighter bar behind the text and a tape strip."""
    big = fill in (RED, NAVY)
    t = T(s, size, WHITE if big else INK)
    pad_x, pad_y = 0.6, 0.34
    w, h = t.width + 2 * pad_x, t.height + 2 * pad_y
    card = RoundedRectangle(width=w, height=h, corner_radius=0.12, fill_color=PAPER, fill_opacity=1, stroke_color="#FFFFFF", stroke_width=4)
    sh = RoundedRectangle(width=w, height=h, corner_radius=0.12, fill_color="#3C2814", fill_opacity=0.35, stroke_width=0).shift(DOWN * 0.1 + RIGHT * 0.04)
    hl = RoundedRectangle(width=t.width + 0.3, height=t.height + 0.22, corner_radius=0.06, fill_color=fill, fill_opacity=1, stroke_width=0).move_to(t).rotate(-0.02)
    tape = Rectangle(width=0.9, height=0.3, fill_color=fill, fill_opacity=0.85, stroke_width=0).rotate(0.35).move_to(card.get_corner(UL) + RIGHT * 0.15 + DOWN * 0.02)
    g = VGroup(sh, card, hl, t, tape).rotate(-0.02)
    if g.width > FW * 0.9:
        g.scale_to_fit_width(FW * 0.9)
    return g.move_to(UP * min(y, 3.2))


def img(name, h=2.6, pos=ORIGIN, tilt=0.0):
    """2D paper-craft prop (PNG made for this episode), with a soft shadow."""
    im = ImageMobject(os.path.join(HERE, "props2d", name + ".png")).set_height(h * 1.9)
    im.rotate(tilt).move_to(pos)
    return im


def pop(s, g, t=0.3):
    s.play(FadeIn(g, scale=0.85), run_time=t, rate_func=rate_functions.ease_out_back)


# ----------------------------------------------------------------------------- segments
def cap(s, beat, needle, text, fill=AMBER, ink=INK, size=44, y=3.1, out_beat=None, out_p=0.0):
    s.at_word(beat, needle)
    g = top_caption(text, fill, ink, size, y)
    pop(s, g)
    return g


def gone(s, g, beat, p=0.0):
    s.at(beat, p); s.play(FadeOut(g), run_time=0.25)


@seg("cap_hook", "hook1")
def _(s):
    s.at_word("hook1", "no glue")
    pop(s, top_caption("NO GLUE", RED, WHITE, 64, 3.0))


@seg("cap_hook2", "hook2")
def _(s):
    s.at_word("hook2", "two army tanks")
    pop(s, top_caption("2 cars: failed.   2 tanks: it came apart.", AMBER, INK, 40, 3.2))
    pop(s, img("toy_tank", 1.7, [5.2, 1.5, 0], 0.05))


@seg("cap_wrong", "mia1", "wrong1")
def _(s):
    s.at_word("wrong1", "a hundred pages")
    g = top_caption("1 page = a tiny bit of grip", BLUE, INK, 42, 3.3)
    pop(s, g)
    pop(s, img("book_cover", 1.8, [-5.4, 1.4, 0], -0.08))
    bars = VGroup(*[Rectangle(width=0.16, height=0.18, fill_color=GREEN, fill_opacity=1, stroke_width=0) for _ in range(20)]).arrange(RIGHT, buff=0.07).move_to(UP * 2.2)
    s.play(LaggedStart(*[FadeIn(b, scale=0.6) for b in bars], lag_ratio=0.12), run_time=2.0)
    s.at_word("wrong1", "still small")
    pop(s, paper_box("100 pages = 100 tiny bits.  Still small.", "#FFFFFF", INK, 34).move_to(UP * 1.3))


@seg("cap_air", "leo1", "wrong2")
def _(s):
    s.at_word("wrong2", "air does push")
    pop(s, c := top_caption("Air pushes in...", BLUE, INK, 44, 3.3))
    s.at_word("wrong2", "pushing back")
    pop(s, d := paper_box("...and pushes back out.  It cancels.", AMBER, INK, 40).move_to(UP * 2.2))
    s.at_word("wrong2", "posters")
    s.play(FadeOut(c), FadeOut(d), run_time=0.25)
    pop(s, top_caption("Big flat posters peel apart easily", "#FFFFFF", INK, 38, 3.1))


@seg("cap_weird", "wrong3")
def _(s):
    s.at_word("wrong3", "wildly wrong")
    pop(s, top_caption("Mia's guess:  WILDLY wrong", RED, WHITE, 48, 3.2))


@seg("bench_caps", "leo2", "test1", "test2")
def _(s):
    s.at_word("test1", "two pages")
    pop(s, c := top_caption("2 pages   ·   1 coin   ·   slides", "#FFFFFF", INK, 44, 3.3))
    s.at_word("test1", "twenty pages")
    s.play(FadeOut(c), run_time=0.2); pop(s, c := top_caption("20 pages   ·   a few coins   ·   slides", "#FFFFFF", INK, 44, 3.3))
    s.at_word("test1", "a hundred pages")
    s.play(FadeOut(c), run_time=0.2); pop(s, c := top_caption("100 pages", AMBER, INK, 56, 3.3))
    s.at_word("test2", "whole jar")
    s.play(FadeOut(c), run_time=0.2); pop(s, top_caption("The whole jar.  It holds.", GREEN, WHITE, 52, 3.3))


@seg("cap_unshuffle", "leo3", "test3")
def _(s):
    s.at_word("leo3", "every other")
    pop(s, c := top_caption("Same 100 pages, but not fanned in", BLUE, INK, 42, 3.3))
    s.at_word("test3", "one coin")
    s.play(FadeOut(c), run_time=0.2); pop(s, c := top_caption("1 coin  →  they fall apart", RED, WHITE, 46, 3.3))
    s.at_word("test3", "the way the pages sit")
    s.play(FadeOut(c), run_time=0.2); pop(s, top_caption("The secret: the way the pages sit", AMBER, INK, 44, 3.3))


def arrow_in(x, y, up, col=AMBER):
    a = Polygon([0, 0.5 if up else -0.5, 0], [-0.22, 0.05 if up else -0.05, 0], [0.22, 0.05 if up else -0.05, 0], fill_color=col, fill_opacity=1, stroke_color=INK, stroke_width=3)
    return a.move_to([x, y, 0])


@seg("cap_side", "why1", "why2", "why3")
def _(s):
    s.at_word("why1", "bunch up")
    pop(s, c := top_caption("Pages bunch up at the spine,  fan out in the middle", "#FFFFFF", INK, 38, 3.4))
    s.at_word("why2", "when you pull")
    s.play(FadeOut(c), run_time=0.2)
    pop(s, c := top_caption("PULL  →  each page tries to straighten", RED, WHITE, 36, 3.4))
    s.at_word("why2", "straightening pushes")
    ar = VGroup(*[arrow_in(x, 1.2, False) for x in (-1.6, -0.5, 0.5, 1.6)], *[arrow_in(x, -1.2, True) for x in (-1.6, -0.5, 0.5, 1.6)])
    s.play(LaggedStart(*[FadeIn(a, scale=0.4) for a in ar], lag_ratio=0.08), run_time=0.8)
    pop(s, paper_box("squeeze  →  more friction", AMBER, INK, 34).move_to(UP * 1.95))
    s.at_word("why3", "pulling harder")
    loop = VGroup(paper_box("PULL", RED, WHITE, 34), paper_box("SQUEEZE", AMBER, INK, 34), paper_box("GRIP", GREEN, WHITE, 34)).arrange(RIGHT, buff=0.7).move_to(DOWN * 3.15)
    arrs = VGroup(*[Text("→", font=FONT, font_size=44, color=WHITE, weight="BOLD").move_to((loop[i].get_right() + loop[i + 1].get_left()) / 2) for i in range(2)])
    back = Text("↻ again", font=FONT, font_size=34, color=WHITE, weight="BOLD").next_to(loop, RIGHT, buff=0.3)
    s.play(FadeIn(loop, shift=UP * 0.3), FadeIn(arrs), run_time=0.5)
    s.at_word("why3", "your own strength")
    s.play(FadeIn(back), Indicate(loop, color=WHITE), run_time=0.8)


@seg("cap_finger", "leo4", "why4")
def _(s):
    s.at_word("leo4", "finger trap")
    pop(s, c := top_caption("Finger trap:  pull  →  it tightens", AMBER, INK, 42, 3.4))
    s.at_word("why4", "snowballs")
    s.play(FadeOut(c), run_time=0.2)
    pop(s, top_caption("The grip doesn't add up.  It SNOWBALLS.", RED, WHITE, 42, 3.4))
    pop(s, paper_box("Alarcón et al., 2016  (Physical Review Letters)", "#FFFFFF", INK, 28).move_to(UP * 2.5))


def amp_ratio(sheets, d=50.0, mu=0.3, eps=0.1):
    import math
    a = 2 * mu * eps * (sheets / 2) ** 2 / d
    return 1.0 if a < 1e-9 else math.sqrt(math.pi / (4 * a)) * math.exp(a) * math.erf(math.sqrt(a))


@seg("graph", "num1", "num2")
def _(s):
    import math
    from manim import VMobject
    # chalkboard region on screen: x in [-4.4, 4.4], y in [-2.2, 2.55]; log axis: x1 .. x10,000
    X0, X1, Y0, Y1 = -3.3, 3.7, -1.75, 1.75
    ymap = lambda r: Y0 + (Y1 - Y0) * min(1.0, math.log10(max(r, 1.0)) / 4.7)
    xmap = lambda t: X0 + (X1 - X0) * t / 200.0
    ax = VGroup(Line([X0, Y0, 0], [X1 + 0.1, Y0, 0], color=WHITE, stroke_width=4), Line([X0, Y0, 0], [X0, Y1 + 0.3, 0], color=WHITE, stroke_width=4))
    ticks = VGroup()
    for r, lab in ((1, "×1"), (10, "×10"), (100, "×100"), (1000, "×1,000"), (10000, "×10,000")):
        y = ymap(r)
        ticks.add(Line([X0 - 0.08, y, 0], [X0 + 0.08, y, 0], color=WHITE, stroke_width=3), Text(lab, font=FONT, font_size=20, color=WHITE, weight="BOLD").move_to([X0 - 0.62, y, 0]))
    xl = Text("sheets shuffled together  (0 → 200)", font=FONT, font_size=22, color=WHITE, weight="BOLD").move_to([(X0 + X1) / 2, Y0 - 0.32, 0])
    s.at_word("num1", "fair guess")
    s.play(FadeIn(ax), FadeIn(ticks), FadeIn(xl), run_time=0.5)
    fair = Line([X0, ymap(1), 0], [X1, ymap(1), 0], color=BLUE, stroke_width=8)
    s.play(Create(fair), run_time=0.7)
    fb_ = paper_box("fair guess:  every page adds the same  =  ×1", BLUE, INK, 24, pad=(0.28, 0.14)).move_to([0.2, Y0 + 0.5, 0])
    pop(s, fb_)
    s.at_word("num1", "real books")
    s.play(FadeOut(fb_), run_time=0.25)
    pts = [[xmap(t), ymap(amp_ratio(t)), 0] for t in np.linspace(1, 200, 160)]
    real = VMobject(color=AMBER, stroke_width=9)
    real.set_points_smoothly(pts)
    s.play(Create(real), run_time=2.0, rate_func=rate_functions.ease_in_sine)
    s.at_word("num1", "hundred sheets")
    d = Dot([xmap(100), ymap(amp_ratio(100)), 0], color=WHITE, radius=0.12)
    s.play(FadeIn(d, scale=2), run_time=0.3)
    pop(s, paper_box("100 sheets:  ≈ ×10", GREEN, WHITE, 30).move_to([xmap(100) - 1.5, ymap(amp_ratio(100)) + 0.95, 0]))
    s.at_word("num2", "two hundred")
    d2 = Dot([xmap(200), ymap(amp_ratio(200)), 0], color=WHITE, radius=0.12)
    s.play(FadeIn(d2, scale=2), run_time=0.3)
    pop(s, paper_box("200 sheets:  ≈ ×40,000", RED, WHITE, 32).next_to(d2, LEFT, buff=0.3).shift(DOWN * 0.05))
    s.at_word("num2", "rips before")
    pop(s, paper_box("the paper rips before it slips", AMBER, INK, 30).move_to([0.2, -3.0, 0]))
    note = Text("our estimate:  friction 0.3 · sheet 0.1 mm · 5 cm from the spine", font=FONT, font_size=22, color=INK, weight="BOLD").move_to(DOWN * 3.7)
    s.play(FadeIn(note), run_time=0.4)


@seg("cap_closer", "num3")
def _(s):
    s.at_word("num3", "push the books closer")
    pop(s, c := top_caption("Push the books closer  →  steeper fan", BLUE, INK, 42, 3.4))
    s.at_word("num3", "hundred sheets jump")
    pop(s, paper_box("100 sheets:   ×10   →   ×146", RED, WHITE, 46).move_to(UP * 2.4))
    pop(s, paper_box("our estimate", "#FFFFFF", INK, 26).move_to(UP * 1.55))


@seg("cap_harbor", "sail1")
def _(s):
    s.at_word("sail1", "muscle")
    pop(s, top_caption("Sailors don't hold a boat with muscle", "#FFFFFF", INK, 40, 3.3))
    s.at_word("sail1", "wrap the rope")
    pop(s, paper_box("They wrap the rope around a post", AMBER, INK, 40).move_to(UP * 2.1))
    pop(s, img("post_rope", 2.0, [5.4, -0.2, 0], 0.04))


@seg("cap_wraps", "sail2", "sail3")
def _(s):
    s.at_word("sail2", "boat pulls")
    pop(s, c := top_caption("pull  →  squeeze  →  friction", AMBER, INK, 44, 3.4))
    s.at_word("sail3", "one wrap")
    pop(s, a := paper_box("1 wrap   ×7", BLUE, INK, 44).move_to(UP * 2.15 + RIGHT * 3.7))
    s.at_word("sail3", "two wraps")
    pop(s, b := paper_box("2 wraps   ×43", "#FFB38A", INK, 44).move_to(UP * 1.4 + RIGHT * 3.7))
    s.at_word("sail3", "three wraps")
    pop(s, paper_box("3 wraps   ×286", RED, WHITE, 44).move_to(UP * 0.4 + RIGHT * 3.7))
    s.at_word("sail3", "our estimate") if False else None
    s.at_word("sail3", "one sailor")
    pop(s, paper_box("our estimate:  hold × the pull", "#FFFFFF", INK, 26).move_to(DOWN * 0.7 + RIGHT * 3.7))


@seg("cap_montage", "sail4")
def _(s):
    s.at("sail4", 0.0)
    pop(s, c := top_caption("Shoelace knot", "#FFFFFF", INK, 46, 3.3))
    s.at("sail4", 0.34); s.play(FadeOut(c), run_time=0.2); pop(s, c := top_caption("Rope swing", "#FFFFFF", INK, 46, 3.3))
    s.at("sail4", 0.67); s.play(FadeOut(c), run_time=0.2); pop(s, top_caption("Crane cable", "#FFFFFF", INK, 46, 3.3))


@seg("cap_end", "end1", "end2", "mia2")
def _(s):
    s.at_word("end1", "squeeze")
    pop(s, c := top_caption("every pull  →  a squeeze", AMBER, INK, 48, 3.3))
    s.at_word("end2", "try it")
    s.play(FadeOut(c), run_time=0.2)
    pop(s, c := top_caption("Try it:  2 notebooks, a few pages at a time", GREEN, WHITE, 40, 3.3))
    pop(s, paper_box("Ask an adult.  Never hang anything heavy.", "#FFFFFF", INK, 34).move_to(UP * 2.3))
