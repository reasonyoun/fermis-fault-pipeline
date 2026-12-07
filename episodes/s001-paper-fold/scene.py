"""s001 — 42 folds reach the Moon; the paper doesn't fit in the galaxy.

Beat 'hook' plays over the Blender shot (earth_moon_tower.py), so it only
draws a HUD. Every other beat has its own moving visual; the camera never
sits still for more than a moment.
"""
import math

import numpy as np
from manim import *  # noqa: F403

from ff.kit import AMBER, CYAN, DIM, GREEN, INK, RED, FFScene, T

PAPER = "#F4EBD9"


def fmt_len(m: float) -> str:
    if m < 0.01:
        return f"{m * 1000:.1f} mm"
    if m < 1:
        return f"{m * 100:.0f} cm"
    if m < 1000:
        return f"{m:,.0f} m"
    return f"{m / 1000:,.0f} km"


class Episode(FFScene):
    # 1. Guess-first hook over the 3D shot (the stack has started rising)
    def beat_hook(self):
        q = T("? folds", 150, AMBER).move_to(UP * 4.6)
        sub = T("to reach the Moon", 54, INK).next_to(q, DOWN, buff=0.25)
        self.play(FadeIn(q, scale=1.6), run_time=0.35)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.35)
        self.play(Wiggle(q, scale_value=1.08, rotation_angle=0.03 * TAU), run_time=min(1.2, self.left(0.4)))
        self.wait(self.left(0.3))
        self.play(FadeOut(VGroup(q, sub)), run_time=0.3)

    # 1b. Answer: fold counter + height, synced to the rising stack
    def beat_reveal(self):
        n = ValueTracker(0)
        hud = always_redraw(lambda: VGroup(
            T(f"FOLD {int(n.get_value()):d}", 72, AMBER),
            T(fmt_len(1e-4 * 2 ** n.get_value()), 56, INK),
        ).arrange(DOWN, buff=0.2).move_to(UP * 5.2))
        self.add(hud)
        self.play(n.animate.set_value(42), run_time=self.left() * 0.7, rate_func=rate_functions.ease_in_out_sine)
        hud.clear_updaters()
        tag = T("reaches the Moon ✓", 50, GREEN).next_to(hud, DOWN, buff=0.35)
        self.play(FadeIn(tag, shift=UP * 0.2), run_time=0.3)
        self.wait(self.left(0.35))
        self.play(FadeOut(VGroup(hud, tag)), run_time=0.3)

    # 2. Climb a log-scale ladder with the camera: sheet → hand → tower → space → Moon
    def beat_doubling(self):
        dec = 1.15  # screen units per factor of 10
        y0 = -2.0   # 0.1 mm sits here

        def y(m):
            return y0 + dec * math.log10(m / 1e-4)

        axis = Line([-2.6, y(1e-4), 0], [-2.6, y(5e8), 0], color=DIM, stroke_width=3)
        bar = Rectangle(width=0.7, height=0.01, fill_color=PAPER, fill_opacity=1, stroke_width=0)
        bar.move_to([-1.6, y0, 0], aligned_edge=DOWN)
        marks = [(1e-4, "1 sheet", "0.1 mm", None), (0.1024, "10 folds", "10 cm", "a hand"),
                 (104.9, "20 folds", "105 m", "a skyscraper"), (107374, "30 folds", "107 km", "edge of space"),
                 (4.398e8, "42 folds", "439,805 km", "past the Moon")]
        landmarks = VGroup()
        for m, a, b, c in marks:
            yy = y(m)
            tick = Line([-2.8, yy, 0], [-2.4, yy, 0], color=DIM)
            lab = VGroup(T(a, 36, INK, weight="NORMAL"), T(b, 46, CYAN if m < 1e8 else AMBER))
            lab.arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([0.4, yy, 0], aligned_edge=LEFT)
            grp = VGroup(tick, lab)
            if c:
                grp.add(T(c, 30, DIM, weight="NORMAL").next_to(lab, DOWN, aligned_edge=LEFT, buff=0.08))
            landmarks.add(grp)
        moon = Circle(radius=0.55, color=INK, fill_color="#B9BCC4", fill_opacity=1).move_to([-1.25, y(3.844e8), 0])
        moon_lab = T("Moon 384,400 km", 34, GREEN).next_to(moon, RIGHT, buff=0.2).shift(UP * 0.45)
        moon_line = DashedLine([-2.8, y(3.844e8), 0], [0.6, y(3.844e8), 0], color=GREEN)
        frame = self.camera.frame
        frame.move_to([0, y0 + 2.5, 0])
        self.add(frame)
        self.add(axis, bar, landmarks[0])
        run = self.left(1.4)
        top = ValueTracker(1e-4)
        bar.add_updater(lambda r: r.stretch_to_fit_height(max(0.01, y(top.get_value()) - y0)).move_to([-1.6, y0, 0], aligned_edge=DOWN))
        frame.add_updater(lambda f: f.move_to([0, max(y0 + 2.5, y(top.get_value()) - 2.0), 0]))
        shown = [False] * len(marks)

        def reveal(_):
            for i, (m, *_r) in enumerate(marks):
                if not shown[i] and top.get_value() >= m * 0.6:
                    shown[i] = True
                    self.add(landmarks[i])
        bar.add_updater(reveal)
        self.add(moon, moon_line, moon_lab)
        # exponential tracker so the bar climbs one decade at a steady pace
        lt = ValueTracker(math.log10(1e-4))
        top.add_updater(lambda v: v.set_value(10 ** lt.get_value()))
        self.add(top)
        self.play(lt.animate.set_value(math.log10(4.398e8)), run_time=run, rate_func=linear)
        top.clear_updaters()
        bar.clear_updaters()
        frame.clear_updaters()
        self.add(*landmarks)
        self.play(frame.animate.scale(1.15).shift(DOWN * 0.6), run_time=0.8)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(axis, bar, landmarks, moon, moon_lab, moon_line)), run_time=0.5)
        frame.scale(1 / 1.15).move_to(ORIGIN)

    # 3. Why it stalls: each new fold wraps around all the others
    def beat_curve(self):
        layers = VGroup()
        for k in range(1, 8):
            r = 0.22 * k
            arc = Arc(radius=r, start_angle=-PI / 2, angle=PI, color=PAPER, stroke_width=5)
            top = Line(arc.get_end(), arc.get_end() + LEFT * 3.4, color=PAPER, stroke_width=5)
            bot = Line(arc.get_start(), arc.get_start() + LEFT * 3.4, color=PAPER, stroke_width=5)
            layers.add(VGroup(top, arc, bot))
        layers.move_to(UP * 3.0)
        self.camera.frame.move_to(UP * 3.0).scale(0.75)
        self.play(LaggedStart(*[Create(l) for l in layers], lag_ratio=0.35), run_time=min(2.6, self.left(2.4)))
        outer = layers[-1][1].copy().set_color(RED).set_stroke(width=12)
        label = T("the curve eats paper", 50, RED).next_to(layers, DOWN, buff=0.7)
        self.play(Create(outer), FadeIn(label, shift=UP * 0.2),
                  self.camera.frame.animate.scale(1 / 0.75).move_to(UP * 2.2), run_time=1.0)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(layers, outer, label)), run_time=0.5)
        self.camera.frame.move_to(ORIGIN)

    # 4. Gallivan: each fold costs ~4x more paper — bars explode upward
    def beat_formula(self):
        name = T("Britney Gallivan · 2001", 44, DIM, weight="NORMAL").move_to(UP * 6.1)
        f = self.fit(T("L = πt⁄6 · (2ⁿ+4)(2ⁿ−1)", 64, INK)).move_to(UP * 5.2)
        self.play(FadeIn(name), Write(f), run_time=1.0)
        need = [math.pi * 1e-4 / 6 * (2 ** n + 4) * (2 ** n - 1) for n in range(1, 13)]
        base_y, maxh = -1.0, 3.6
        bars = VGroup()
        for i, L in enumerate(need):
            h = min(maxh * L / need[6], maxh + 0.4)  # 7 folds = full height; 8+ are off the chart
            bar = Rectangle(width=0.42, height=max(0.02, h), fill_color=CYAN if i < 7 else AMBER, fill_opacity=0.9,
                            stroke_width=0)
            bar.move_to([-2.9 + i * 0.53, base_y, 0], aligned_edge=DOWN)
            bars.add(bar)
        nums = VGroup(*[T(str(i + 1), 26, DIM, weight="NORMAL").next_to(b, DOWN, buff=0.1) for i, b in enumerate(bars)])
        x4 = T("×4 every fold", 52, AMBER).move_to(UP * 4.3)
        offc = VGroup(*[Triangle(color=AMBER, fill_opacity=1).scale(0.12).next_to(b, UP, buff=0.08) for b in bars[7:]])
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:7]], lag_ratio=0.25), FadeIn(nums[:7]),
                  run_time=min(2.2, self.left(4)))
        self.play(FadeIn(x4, scale=1.3), run_time=0.4)
        l7 = T("7 folds: 0.88 m", 36, CYAN).move_to([-2.0, 3.55, 0])
        self.play(FadeIn(l7), Indicate(bars[6], color=WHITE), run_time=0.6)
        self.wait(max(0.05, self.left(2.2) * 0.5))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[7:]], lag_ratio=0.2), FadeIn(nums[7:]), FadeIn(offc),
                  run_time=1.0)
        l12 = T("12 folds: 879 m", 36, AMBER).move_to([2.05, 3.55, 0])
        self.play(FadeIn(l12, shift=DOWN * 0.2), run_time=0.4)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(name, f, bars, nums, x4, l7, l12, offc)), run_time=0.5)

    # 5. Our number for n = 42
    def beat_calc(self):
        q = T("n = 42   t = 0.1 mm", 52, DIM, weight="NORMAL").move_to(UP * 5.4)
        self.play(FadeIn(q), run_time=0.4)
        num = self.counter(0, 107052, run_time=self.left(1.4), unit="LIGHT-YEARS of paper", size=140, at=UP * 2.6)
        meters = T("≈ 1.0 × 10²¹ m", 46, DIM, weight="NORMAL").next_to(num, DOWN, buff=0.5)
        self.play(FadeIn(meters), self.camera.frame.animate.scale(0.92), run_time=0.5)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(q, num, meters)), self.camera.frame.animate.scale(1 / 0.92), run_time=0.5)

    # 6. Twist over the 3D galaxy shot: labels only, the strip is in Blender
    def beat_twist(self):
        gl = T("Milky Way", 60, INK).move_to(UP * 5.7)
        gl2 = T("≈ 100,000 light-years", 46, DIM, weight="NORMAL").next_to(gl, DOWN, buff=0.15)
        self.play(FadeIn(gl, shift=DOWN * 0.2), FadeIn(gl2), run_time=0.6)
        self.wait(max(0.05, self.left() * 0.22))
        yp = VGroup(T("your paper", 60, AMBER), T("107,000 light-years", 46, AMBER, weight="NORMAL")).arrange(DOWN, buff=0.15)
        yp.move_to(UP * 5.4)
        self.play(FadeOut(VGroup(gl, gl2), shift=UP * 0.3), FadeIn(yp, shift=UP * 0.3), run_time=0.6)
        self.wait(max(0.05, self.left() * 0.35))
        end = VGroup(T("The stack fits.", 66, INK), T("The paper doesn't.", 66, AMBER)).arrange(DOWN, buff=0.2)
        self.fit(end).move_to(UP * 5.3)
        self.play(FadeOut(yp, shift=UP * 0.3), FadeIn(end, shift=UP * 0.3), run_time=0.6)
        self.wait(max(0.05, self.left(1.2)))
        loop = T("your guess?", 80, AMBER).move_to(UP * 5.3)
        self.play(FadeOut(end), FadeIn(loop, scale=1.4), run_time=0.4)
        self.wait(self.left())
