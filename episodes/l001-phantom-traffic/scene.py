"""L001 Manim overlays (transparent). One Scene class, one segment per run:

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
    g = paper_box(s, fill, ink, size)
    if g.width > FW * 0.9:
        g.scale_to_fit_width(FW * 0.9)
    return g.move_to(UP * y)


def pop(s, g, t=0.3):
    s.play(FadeIn(g, scale=0.85), run_time=t, rate_func=rate_functions.ease_out_back)


# ----------------------------------------------------------------------------- segments
@seg("cap_hook", "hook")
def _(s):
    s.at("hook", 0.55)
    pop(s, c := top_caption("One tap.  100 stops.", AMBER))
    s.at("hook", 1.0); s.play(FadeOut(c), run_time=0.3)


@seg("cap_turn", "turn1", "turn2")
def _(s):
    s.at("turn2", 0.55)
    pop(s, c := top_caption("Suspect:  ???", NAVY, WHITE, 52))


@seg("cap_phantom", "wrong5")
def _(s):
    s.at_word("wrong5", "phantom traffic jam")
    pop(s, c := top_caption("Phantom traffic jam  =  a jam with no visible cause", AMBER, INK, 40))


@seg("cap_ingredients", "lunch3")
def _(s):
    s.at_word("lunch3", "everyone noticed late")
    a = paper_box("1   Noticing late", BLUE, INK, 40).move_to(UP * 3.3 + LEFT * 3.6)
    pop(s, a)
    s.at_word("lunch3", "standing too close")
    b = paper_box("2   Standing close", "#FFB38A", INK, 40).move_to(UP * 3.3 + RIGHT * 3.6)
    pop(s, b)


@seg("stopwatch", "foot1")
def _(s):
    face = Circle(radius=1.35, fill_color=PAPER, fill_opacity=1, stroke_color=INK, stroke_width=8)
    ticks = VGroup(*[Line(face.point_at_angle(a) * 0.86, face.point_at_angle(a) * 0.98, color=INK, stroke_width=4) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
    knob = Rectangle(width=0.34, height=0.26, fill_color=INK, fill_opacity=1, stroke_width=0).next_to(face, UP, buff=0)
    hand = Line(ORIGIN, UP * 1.0, color=RED, stroke_width=8)
    tr = ValueTracker(0.0)
    hand.add_updater(lambda m: m.become(Line(face.get_center(), face.get_center() + 1.0 * np.array([np.sin(-tr.get_value() * 2 * np.pi), np.cos(-tr.get_value() * 2 * np.pi), 0]), color=RED, stroke_width=8)))
    num = always_redraw(lambda: T(f"{tr.get_value():.1f} s", 44, INK).next_to(face, DOWN, buff=0.35))
    sw = VGroup(face, ticks, knob).shift(RIGHT * 4.9 + UP * 1.6)
    hand.set_z_index(2)
    s.at("foot1", 0.18)
    s.play(FadeIn(sw, scale=0.8), FadeIn(hand), run_time=0.4)
    s.add(num)
    s.at_word("foot1", "eyes see")
    s.play(tr.animate.set_value(1.0), run_time=max(1.0, s.T("foot1", 0.9) - s.renderer.time), rate_func=rate_functions.linear)
    s.play(Indicate(num, color=RED), run_time=0.5)


@seg("bars", "foot2")
def _(s):
    rows = [("Expected", 0.7, GREEN, "seven-tenths"), ("Surprise", 1.25, RED, "one and a quarter"), ("Our model", 1.0, AMBER, "we'll use one")]
    g = VGroup()
    for i, (lab, v, col, key) in enumerate(rows):
        y = 2.9 - i * 1.0
        bar = Rectangle(width=v * 5.0, height=0.62, fill_color=col, fill_opacity=1, stroke_width=0).move_to(LEFT * 4.6 + UP * y, aligned_edge=LEFT)
        l1 = T(lab, 30, WHITE).next_to(bar, LEFT, buff=0.0).shift(RIGHT * 0.0)
        l1 = T(lab, 28, INK).move_to(LEFT * 6.1 + UP * y)
        val = T(f"{v:g} s", 34, INK).next_to(bar, RIGHT, buff=0.25)
        g.add(VGroup(bar, l1, val))
        s.at_word("foot2", key, lag=-0.25)
        s.play(FadeIn(l1), GrowFromEdge(bar, LEFT), run_time=0.5)
        s.play(FadeIn(val), run_time=0.2)
    tag = paper_box("Green (2000)", "#FFFFFF", INK, 22, pad=(0.3, 0.14)).move_to(RIGHT * 5.4 + UP * 0.2)
    s.play(FadeIn(tag), run_time=0.3)


@seg("calc", "foot3")
def _(s):
    lines = [("40 mph  ≈  18 m per second", "forty miles"), ("1 second  ≈  18 m  ≈  59 ft", "in that one second"), ("≈  4 car lengths", "four car lengths")]
    card = RoundedRectangle(width=7.4, height=3.3, corner_radius=0.18, fill_color=PAPER, fill_opacity=0.97, stroke_color="#00000030", stroke_width=2).move_to(UP * 2.1 + LEFT * 3.4)
    rule = VGroup(*[Line(card.get_left() + RIGHT * 0.3 + UP * (0.9 - k * 0.55) , card.get_right() + LEFT * 0.3 + UP * (0.9 - k * 0.55), color="#9DB7E8", stroke_width=2) for k in range(5)]).shift(DOWN * 0.0)
    s.at_word("foot3", "forty miles", lag=-0.3)
    s.play(FadeIn(card, scale=0.92), FadeIn(rule), run_time=0.4)
    for i, (txt, key) in enumerate(lines):
        t = T(txt, 40, "#2B3A8A", weight="BOLD").move_to(card.get_center() + UP * (0.85 - i * 0.85)); t.align_to(card, LEFT).shift(RIGHT * 0.45)
        s.at_word("foot3", key)
        s.play(Write(t), run_time=0.9)


@seg("model_info", "model1")
def _(s):
    items = [("150 cars  ·  1 lane", "a hundred and fifty"), ("40 mph", "forty miles"), ("gap ≈ 1.5 s", "a second and a half"),
             ("every driver reacts 1 s late", "reacts one second late"), ("Mia: −11 mph for 2 s", "mia slows down")]
    for i, (txt, key) in enumerate(items):
        g = paper_box(txt, [BLUE, "#FFB38A", "#A8E0A5", "#F4A6B7", AMBER][i], INK, 32, pad=(0.4, 0.2)).move_to(UL * 1 + np.array([-5.7 + 0, 3.2 - i * 0.8, 0]), aligned_edge=LEFT)
        g.move_to(np.array([-FW / 2 + 0.4 + g.width / 2, 3.2 - i * 0.78, 0]))
        s.at_word("model1", key)
        pop(s, g, 0.25)


@seg("model_list", "model2")
def _(s):
    vals = [("Mia", "29", "mia dips to"), ("car 1", "27", "twenty-seven"), ("car 2", "23", "twenty-three"), ("car 3", "15", "fifteen"), ("car 4", "6", "then six"), ("car 5", "0", "complete stop")]
    row = VGroup()
    ttl = T("Lowest speed (mph)", 30, WHITE).set_stroke(INK, 5, background=True)
    cells = []
    for i, (lab, v, key) in enumerate(vals):
        col = [GREEN, "#A8D86E", AMBER, "#FF9A3C", "#F0603A", RED][i]
        c = paper_box(VGroup(T(lab, 22, INK), T(v, 44, INK)).arrange(DOWN, buff=0.08), col, INK, 20, pad=(0.28, 0.16))
        cells.append((c, key))
    grp = VGroup(*[c for c, _ in cells]).arrange(RIGHT, buff=0.18).move_to(UP * 3.1)
    ttl.next_to(grp, UP, buff=0.12)
    s.at("model2", 0.08)
    s.play(FadeIn(ttl), run_time=0.3)
    for (c, key), pos in zip(cells, grp):
        c.move_to(pos)
    for c, key in cells:
        s.at_word("model2", key, lag=-0.2)
        pop(s, c, 0.25)
    s.at_word("model2", "eleven seconds")
    pop(s, paper_box("11 s after the tap", NAVY, WHITE, 32).move_to(UP * 1.5 + RIGHT * 4.3), 0.3)


@seg("cap_late_close", "model3")
def _(s):
    s.at_word("model3", "a tiny wobble")
    pop(s, top_caption("Late  +  close   →   each car brakes harder   →   STOP", AMBER, INK, 36))


@seg("counter", "back3", "back4")
def _(s):
    # sim time of the shot: 128 s -> 166 s (Mia taps at 5 s); the counter shows time since her tap
    tr = ValueTracker(0.0)
    box = RoundedRectangle(width=5.4, height=1.55, corner_radius=0.2, fill_color=NAVY, fill_opacity=1, stroke_width=0).move_to(UL * 0 + np.array([-FW / 2 + 3.2, 3.0, 0]))
    ttl = T("Time since Mia's tap", 26, "#BFD2FF").move_to(box.get_center() + UP * 0.45)
    clock = always_redraw(lambda: T(f"{int(tr.get_value() // 60)}:{int(tr.get_value() % 60):02d}", 60, WHITE).move_to(box.get_center() + DOWN * 0.3))
    s.at("back3", 0.0)
    s.play(FadeIn(VGroup(box, ttl)), run_time=0.4); s.add(clock)
    f0, f1 = 128.0, 166.0
    t0 = s.T("back3", 0.0); t1 = s.T("back4", 1.0)
    # (sim seconds since tap) at start = 123, at stop of car 100 = 154
    run = s.T("back4", 0.62) - s.renderer.time
    s.play(tr.animate.set_value(154.0), run_time=run, rate_func=rate_functions.linear)
    s.play(Indicate(clock, color=AMBER), run_time=0.5)
    s.at_word("back4", "car one hundred stops")
    pop(s, top_caption("Car #100 stops 2.5 min later, 2.2 miles behind Mia", AMBER, INK, 36, y=3.2).shift(RIGHT * 2.6).scale(0.9), 0.3)


@seg("ring_caps", "ring1", "ring2", "ring3", "ring4", "ring5")
def _(s):
    s.at_word("ring2", "in 2008")
    c = top_caption("Japan, 2008  ·  22 cars  ·  230 m circle", NAVY, WHITE, 36)
    pop(s, c)
    s.at("ring3", 0.0); s.play(FadeOut(c), run_time=0.3)
    s.at_word("ring3", "nothing on the track")
    pop(s, c := top_caption("Nothing on the track.  A jam appears.", AMBER, INK, 38))
    s.at("ring4", 0.0); s.play(FadeOut(c), run_time=0.3)
    s.at_word("ring4", "about twenty kilometers")
    pop(s, c := top_caption("Jam moves backward  ≈  20 km/h", RED, WHITE, 40))
    s.at("ring5", 0.0); s.play(FadeOut(c), run_time=0.3)
    s.at_word("ring5", "the same answer")
    a = paper_box("Real ring test:  ≈ 20 km/h backward", "#FFFFFF", INK, 32).move_to(UP * 3.5)
    b = paper_box("Our model:  ≈ 20 km/h backward  ✓", GREEN, WHITE, 32).move_to(UP * 2.55)
    pop(s, a); pop(s, b)


@seg("score_react", "react2", "react3")
def _(s):
    def row(txt, res, col, y):
        left = paper_box(txt, "#FFFFFF", INK, 30, pad=(0.35, 0.2)); right = paper_box(res, col, WHITE, 38, pad=(0.35, 0.2))
        g = VGroup(left, right).arrange(RIGHT, buff=0.12).move_to(UP * y)
        return g
    r1 = row("React 1 s  ·  gap 1.5 s", "145 cars stop", RED, 3.25)
    r2 = row("React 0.7 s  ·  gap 1.5 s", "0 cars stop", GREEN, 2.3)
    r3 = row("React 1.25 s  ·  gap 1.5 s", "147 cars stop", RED, 1.35)
    s.at("react2", 0.7); pop(s, r1)
    s.at_word("react3", "it works", lag=0.2); pop(s, r2)
    s.at_word("react3", "it's even worse", lag=0.0)
    s.at_word("react3", "one and a quarter", lag=-0.2); pop(s, r3)


@seg("score_gap", "gap2")
def _(s):
    def row(txt, res, col, y):
        left = paper_box(txt, "#FFFFFF", INK, 30, pad=(0.35, 0.2)); right = paper_box(res, col, WHITE, 38, pad=(0.35, 0.2))
        return VGroup(left, right).arrange(RIGHT, buff=0.12).move_to(UP * y)
    r1 = row("React 1 s  ·  gap 1.5 s", "145 cars stop", RED, 3.2)
    r2 = row("React 1 s  ·  gap 3 s", "0 cars stop", GREEN, 2.25)
    s.at("gap2", 0.15); pop(s, r1)
    s.at_word("gap2", "three seconds", lag=-0.4); pop(s, r2)


@seg("cap_cushion", "gap3")
def _(s):
    s.at_word("gap3", "car one hundred")
    pop(s, a := top_caption("Car #100 slows by less than 1 mph", GREEN, WHITE, 36, y=3.3))
    s.at_word("gap3", "works like a cushion")
    s.play(FadeOut(a), run_time=0.25)
    pop(s, top_caption("Bigger gap  =  a cushion.  The wave dies instead of growing.", AMBER, INK, 34, y=3.3))


@seg("grid", "gap4")
def _(s):
    def cell(h, sub, res, col):
        top = T(h, 30, INK); mid = T(sub, 24, "#555B6B", weight="NORMAL"); bot = T(res, 46, WHITE)
        inner = VGroup(top, mid).arrange(DOWN, buff=0.1)
        left = paper_box(inner, "#FFFFFF", INK, 20, pad=(0.4, 0.3)); right = paper_box(bot, col, WHITE, 46, pad=(0.45, 0.3))
        return VGroup(left, right).arrange(RIGHT, buff=0.1)
    a = cell("fast feet + small gap", "react 0.7 s · gap 1.0 s", "144 stop", RED).move_to(UP * 3.05)
    b = cell("slow feet + big gap", "react 1.25 s · gap 3 s", "0 stop", GREEN).move_to(UP * 1.85)
    s.at_word("gap4", "quick feet"); pop(s, a)
    s.at_word("gap4", "slow feet", lag=-0.1); pop(s, b)


@seg("cap_arizona", "absorb2")
def _(s):
    s.at_word("absorb2", "the stop-and-go waves")
    pop(s, a := top_caption("Arizona ring test:  1 smooth car  →  waves damped", AMBER, INK, 36, y=3.4))
    s.at_word("absorb2", "fuel use dropped")
    pop(s, paper_box("fuel  ↓  up to 40%", GREEN, WHITE, 40).move_to(UP * 2.35))


@seg("cap_end", "end1")
def _(s):
    s.at_word("end1", "or don't")
    pop(s, top_caption("Leave a gap.  Stop the wave.", AMBER, INK, 56, y=3.2))


@seg("close", "close1")
def _(s):
    t0 = s.T("close1", 0.55)
    s.wait_until(t0)
    for i, (n, col) in enumerate((("1", BLUE), ("2", AMBER), ("3", GREEN))):
        d = Text(n, font=FONT, font_size=110, color=WHITE, weight="BOLD").set_stroke(col, 12, background=False)
        d.move_to(UP * 2.4 + RIGHT * (-2.4 + 2.4 * i))
        s.play(FadeIn(d, scale=0.5), run_time=0.25, rate_func=rate_functions.ease_out_back)
        s.wait_until(t0 + (i + 1) * (s.T("close1", 0.95) - t0) / 3)
    s.wait_until(s.T("close1", 1.0) + 0.1)
    card = paper_box("Fermi's Fault", NAVY, WHITE, 72, pad=(0.9, 0.45)).move_to(ORIGIN)
    s.play(FadeIn(card, scale=0.9), run_time=0.6)
