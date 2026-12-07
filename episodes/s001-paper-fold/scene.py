from manim import *  # noqa: F403
import numpy as np

from ff.kit import AMBER, CYAN, DIM, GREEN, INK, RED, FFScene, T


class Episode(FFScene):
    # 1. Hook: a sheet folds a few times, then the claim
    def beat_hook(self):
        sheet = Rectangle(width=4.2, height=5.6, stroke_color=INK, fill_color=INK, fill_opacity=0.08).move_to(UP * 4.2)
        self.play(FadeIn(sheet, shift=UP * 0.3), run_time=0.5)
        w, h = 4.2, 5.6
        for i in range(3):
            if i % 2 == 0:
                h /= 2
            else:
                w /= 2
            self.play(sheet.animate.stretch_to_fit_height(h).stretch_to_fit_width(w).set_fill(opacity=0.08 + 0.12 * (i + 1)),
                      run_time=0.35)
        claim = T("42 folds", 120, AMBER).move_to(UP * 0.9)
        arrow = T("→  the Moon?", 64, INK).next_to(claim, DOWN, buff=0.4)
        self.play(FadeIn(claim, scale=1.4), run_time=0.4)
        self.play(FadeIn(arrow, shift=RIGHT * 0.3), run_time=0.4)
        self.wait(self.left(0.6))
        self.play(FadeOut(VGroup(sheet, claim, arrow)), run_time=0.5)

    # 2. Doubling ladder with live counter
    def beat_doubling(self):
        head = T("0.1 mm × 2ⁿ", 64, DIM, weight="NORMAL").move_to(UP * 6)
        self.play(Write(head), run_time=0.6)
        rows = [("10 folds", "10 cm"), ("20 folds", "105 m"), ("30 folds", "107 km"), ("42 folds", "439,805 km")]
        group = VGroup()
        slot = self.left(3.2) / len(rows)
        y = 4.6
        for i, (a, b) in enumerate(rows):
            left = T(a, 52, INK, weight="NORMAL")
            right = T(b, 60, AMBER if i == 3 else CYAN)
            row = self.fit(VGroup(left, right).arrange(RIGHT, buff=0.6), 0.95).move_to(UP * y)
            y -= 1.3
            group.add(row)
            self.play(FadeIn(row, shift=UP * 0.2), run_time=min(0.5, slot * 0.4))
            self.wait(max(0.05, slot * 0.6))
        moon = T("Moon: 384,400 km", 56, GREEN).next_to(group, DOWN, buff=0.9)
        check = T("✓ past it", 48, GREEN, weight="NORMAL").next_to(moon, DOWN, buff=0.3)
        self.play(FadeIn(moon), run_time=0.5)
        self.play(FadeIn(check), run_time=0.4)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(head, group, moon, check)), run_time=0.5)

    # 3. Why it stalls: nested curved edges eat length
    def beat_curve(self):
        layers = VGroup()
        for k in range(1, 7):
            r = 0.25 * k
            arc = Arc(radius=r, start_angle=-PI / 2, angle=PI, color=INK, stroke_width=4)
            top = Line(arc.get_end(), arc.get_end() + LEFT * 3.2, color=INK, stroke_width=4)
            bot = Line(arc.get_start(), arc.get_start() + LEFT * 3.2, color=INK, stroke_width=4)
            layers.add(VGroup(top, arc, bot))
        layers.scale(1.3).move_to(UP * 3.6)
        self.play(LaggedStart(*[Create(l) for l in layers], lag_ratio=0.25), run_time=min(2.5, self.left(2.5)))
        outer = layers[-1][1].copy().set_color(RED).set_stroke(width=10)
        label = T("the curve eats paper", 56, RED).next_to(layers, DOWN, buff=0.9)
        self.play(Create(outer), FadeIn(label), run_time=0.8)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(layers, outer, label)), run_time=0.5)

    # 4. Gallivan's formula and the ×4 rule
    def beat_formula(self):
        name = T("Britney Gallivan, 2001", 50, DIM, weight="NORMAL").move_to(UP * 6)
        f = T("L = πt⁄6 · (2ⁿ + 4)(2ⁿ − 1)", 80, INK)
        self.fit(f).next_to(name, DOWN, buff=0.6)
        self.play(FadeIn(name), Write(f), run_time=1.2)
        x4 = T("each fold ≈ ×4 paper", 56, AMBER).next_to(f, DOWN, buff=0.8)
        self.play(FadeIn(x4, scale=1.2), run_time=0.5)
        r1 = VGroup(T("7 folds", 52, INK, weight="NORMAL"), T("0.88 m", 60, CYAN)).arrange(RIGHT, buff=0.8)
        r2 = VGroup(T("12 folds", 52, INK, weight="NORMAL"), T("879 m", 60, CYAN)).arrange(RIGHT, buff=0.8)
        rows = VGroup(r1, r2).arrange(DOWN, buff=0.6).next_to(x4, DOWN, buff=1.0)
        self.wait(max(0.05, self.left(3.0) * 0.4))
        self.play(FadeIn(r1, shift=UP * 0.2), run_time=0.5)
        self.wait(max(0.05, self.left(1.6) * 0.5))
        self.play(FadeIn(r2, shift=UP * 0.2), run_time=0.5)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(name, f, x4, rows)), run_time=0.5)

    # 5. Our calculation for n = 42
    def beat_calc(self):
        q = T("n = 42,  t = 0.1 mm", 56, DIM, weight="NORMAL").move_to(UP * 5.6)
        self.play(FadeIn(q), run_time=0.5)
        num = self.counter(0, 107052, run_time=self.left(1.6), unit="light-years", size=130, at=UP * 2.8)
        meters = T("≈ 1.0 × 10²¹ m", 50, DIM, weight="NORMAL").next_to(num, DOWN, buff=0.6)
        self.play(FadeIn(meters), run_time=0.5)
        self.wait(self.left(0.5))
        self.play(FadeOut(VGroup(q, num, meters)), run_time=0.5)

    # 6. Twist: strip vs galaxy
    def beat_twist(self):
        rng = np.random.default_rng(42)
        width = 5.6  # galaxy diameter on screen = 100,000 ly
        stars = VGroup(*[Dot(radius=0.025, color=INK).set_opacity(0.4 + 0.6 * rng.random())
                         .move_to([np.clip(rng.normal(0, width / 5), -width / 2, width / 2), rng.normal(0, 0.3), 0]) for _ in range(500)])
        core = Ellipse(width=1.4, height=0.5, color=AMBER, fill_opacity=0.5, stroke_width=0)
        galaxy = VGroup(stars, core).move_to(UP * 4.0)
        self.play(FadeIn(galaxy, scale=0.8), run_time=0.8)
        gl = T("Milky Way ≈ 100,000 ly", 46, INK, weight="NORMAL").next_to(galaxy, UP, buff=0.5)
        self.play(FadeIn(gl), run_time=0.4)
        start = galaxy.get_center() + LEFT * width / 2 + DOWN * 1.8
        strip = Line(start, start + RIGHT * width * 1.0705, color=RED, stroke_width=14)
        sl = T("paper strip ≈ 107,000 ly", 46, RED).next_to(strip, DOWN, buff=0.4)
        self.play(Create(strip), run_time=1.6)
        self.play(FadeIn(sl), run_time=0.4)
        end = VGroup(T("The stack fits.", 72, INK), T("The paper doesn't.", 72, AMBER)).arrange(DOWN, buff=0.3)
        self.fit(end).move_to(UP * 0.0)
        self.play(FadeIn(end, shift=UP * 0.2), run_time=0.6)
        self.wait(self.left())
