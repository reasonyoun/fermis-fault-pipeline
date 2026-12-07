"""s001 v3 — Mia bets her brother she can fold paper to the Moon.

Story-first: a sibling bet at the kitchen table, numbers shown as everyday
things (notebook, giraffe, Everest + jets), two Blender shots (Earth→Moon,
galaxy), and an ending that sets up the next bet.
"""
import math

import numpy as np
from manim import *  # noqa: F403

from ff.kit import AMBER, CYAN, DIM, GREEN, INK, RED, SKIN, FFScene, Kid, T, bubble

PAPER = "#FBF6EA"
WALL = "#F7E3C8"
WOOD = "#9A6A44"
FW, FH = 8.0, 14.22


def kitchen():
    wall = Rectangle(width=FW + 1, height=FH + 1, fill_color=WALL, fill_opacity=1, stroke_width=0)
    window = VGroup(
        RoundedRectangle(width=3.2, height=2.6, corner_radius=0.15, fill_color="#1B2340", fill_opacity=1,
                         stroke_color="#FFFFFF", stroke_width=10),
        Circle(radius=0.38, fill_color="#F1F1E6", fill_opacity=1, stroke_width=0).shift([0.7, 0.5, 0]),
        Line([0, -1.3, 0], [0, 1.3, 0], color="#FFFFFF", stroke_width=8),
    ).move_to([1.6, 4.6, 0])
    floor = Rectangle(width=FW + 1, height=4.5, fill_color="#E9C9A2", fill_opacity=1, stroke_width=0).move_to([0, -5.4, 0])
    return VGroup(wall, floor, window)


def table():
    top = RoundedRectangle(width=7.6, height=0.35, corner_radius=0.12, fill_color=WOOD, fill_opacity=1, stroke_width=0)
    front = Rectangle(width=7.2, height=1.6, fill_color="#7E5534", fill_opacity=1, stroke_width=0).next_to(top, DOWN, buff=0)
    return VGroup(front, top).move_to([0, -0.9, 0]).set_z_index(2)  # in front of the kids' legs


def sheet(w=1.1, h=1.45):
    return Rectangle(width=w, height=h, fill_color=PAPER, fill_opacity=1, stroke_color="#D9D0BC", stroke_width=2)


def giraffe(height):
    s = height / 5.8
    c, d = "#F2B84B", "#9B5B21"
    legs = VGroup(*[Rectangle(width=0.18 * s, height=1.9 * s, fill_color=c, fill_opacity=1, stroke_width=0)
                    .move_to([x * s, 0.95 * s, 0]) for x in (-0.75, -0.45, 0.45, 0.75)])
    body = Ellipse(width=2.1 * s, height=1.1 * s, fill_color=c, fill_opacity=1, stroke_width=0).move_to([0, 2.25 * s, 0])
    neck = Polygon([0.55 * s, 2.4 * s, 0], [0.95 * s, 2.5 * s, 0], [1.25 * s, 5.2 * s, 0], [0.95 * s, 5.25 * s, 0],
                   fill_color=c, fill_opacity=1, stroke_width=0)
    head = Ellipse(width=0.75 * s, height=0.42 * s, fill_color=c, fill_opacity=1, stroke_width=0).move_to([1.35 * s, 5.45 * s, 0])
    horns = VGroup(*[Line([x * s, 5.6 * s, 0], [x * s, 5.8 * s, 0], color=d, stroke_width=4) for x in (1.2, 1.35)])
    spots = VGroup(*[Circle(radius=r * s, fill_color=d, fill_opacity=0.8, stroke_width=0).move_to([x * s, y * s, 0])
                     for x, y, r in [(-0.5, 2.3, 0.15), (0, 2.1, 0.12), (0.4, 2.4, 0.13), (0.85, 3.2, 0.1), (1.0, 4.1, 0.09)]])
    eye = Dot([1.5 * s, 5.5 * s, 0], radius=0.04 * s, color="#222")
    return VGroup(legs, body, neck, head, horns, spots, eye)


def plane(w=1.2):
    body = RoundedRectangle(width=w, height=w * 0.16, corner_radius=w * 0.08, fill_color=WHITE, fill_opacity=1, stroke_width=0)
    wing = Polygon([-0.1 * w, 0, 0], [0.12 * w, 0, 0], [-0.12 * w, -0.32 * w, 0], fill_color="#C8D2E0", fill_opacity=1, stroke_width=0)
    tail = Polygon([-0.5 * w, 0, 0], [-0.38 * w, 0, 0], [-0.5 * w, 0.22 * w, 0], fill_color="#C8D2E0", fill_opacity=1, stroke_width=0)
    return VGroup(wing, tail, body)


class Episode(FFScene):
    def make_cast(self):
        mia = Kid(shirt="#FFB020", hair="#3A2418", hair_style="bob", height=3.0).move_to([-1.9, 0.2, 0])
        leo = Kid(shirt="#4CC9F0", hair="#1A1410", skin=SKIN[1], hair_style="short", height=3.6).move_to([1.9, 0.45, 0])
        return mia, leo

    def clear_all(self, rt=0.3):
        self.play(FadeOut(Group(*self.mobjects)), run_time=rt)
        self.camera.frame.set(width=FW).move_to(ORIGIN)

    # 1. The bet
    def beat_bet(self):
        room, tb = kitchen(), table()
        mia, leo = self.make_cast()
        paper = sheet().move_to([-0.6, -0.15, 0]).rotate(-0.15).set_z_index(3)
        self.add(room)
        self.play(FadeIn(mia, shift=UP * 0.3), FadeIn(leo, shift=UP * 0.3), FadeIn(tb), FadeIn(paper), run_time=0.5)
        b1 = bubble("I can fold this to the Moon!", 36).next_to(mia, UP, buff=0.25).shift(RIGHT * 0.9)
        self.play(FadeIn(b1, scale=0.6), mia.bounce(), run_time=0.6)
        self.play(paper.animate.shift(UP * 0.5).rotate(0.3), run_time=0.4)
        self.wait(max(0.05, self.left(3.0) * 0.45))
        b2 = bubble("Ha! No way.", 40, tail=DOWN + RIGHT).next_to(leo, UP, buff=0.25).shift(LEFT * 0.3)
        self.play(FadeOut(b1), FadeIn(b2, scale=0.6), leo.bounce(0.2), run_time=0.5)
        self.play(leo.blink(), run_time=0.2)
        q = T("Who's right?", 72, AMBER).move_to([0, 5.9, 0])
        self.play(FadeIn(q, scale=1.4), FadeOut(b2), self.camera.frame.animate.scale(0.94), run_time=0.5)
        self.wait(self.left(0.3))
        self.clear_all()

    # 2. Doubling as things a kid knows: notebook → giraffe → Everest + jets
    def beat_grow(self):
        third = (self.left() - 0.3) / 3
        # (a) notebook on the table, close-up
        tb = table()
        nb = VGroup(RoundedRectangle(width=1.6, height=0.55, corner_radius=0.05, fill_color="#3D7BD9", fill_opacity=1, stroke_width=0),
                    *[Line([-0.7, -0.2 + 0.1 * i, 0], [0.7, -0.2 + 0.1 * i, 0], color="#FFFFFF", stroke_width=1).set_opacity(0.4)
                      for i in range(4)]).move_to([-1.2, -0.45, 0]).set_z_index(3)
        stack = Rectangle(width=1.1, height=0.02, fill_color=PAPER, fill_opacity=1, stroke_color="#D9D0BC", stroke_width=2)
        stack.move_to([1.2, -0.72, 0], aligned_edge=DOWN).set_z_index(3)
        lab = T("7 folds", 28, AMBER).move_to([0, 0.95, 0])
        self.add(kitchen(), tb, nb)
        self.camera.frame.set(width=FW * 0.5).move_to([0, 0.2, 0])
        self.play(stack.animate.stretch_to_fit_height(0.55, about_edge=DOWN), FadeIn(lab), run_time=min(1.2, third * 0.5))
        eq = T("= a notebook", 20, INK).next_to(lab, DOWN, buff=0.08)
        self.play(FadeIn(eq), run_time=0.3)
        self.wait(max(0.05, third - 1.5))
        self.remove(*self.mobjects)
        self.camera.frame.set(width=FW).move_to(ORIGIN)
        # (b) giraffe outside, same scale for stack, giraffe and Mia
        sky = Rectangle(width=FW + 1, height=FH + 1, fill_color="#8FD3FF", fill_opacity=1, stroke_width=0)
        grass = Rectangle(width=FW + 1, height=4, fill_color="#7CC46B", fill_opacity=1, stroke_width=0).move_to([0, -5.2, 0])
        ground_y = -3.2
        unit = 1.25  # screen units per metre
        g = giraffe(5.8 * unit).move_to([-1.3, ground_y, 0], aligned_edge=DOWN)
        tower = Rectangle(width=0.9, height=0.02, fill_color=PAPER, fill_opacity=1, stroke_color="#D9D0BC", stroke_width=2)
        tower.move_to([1.8, ground_y, 0], aligned_edge=DOWN)
        mia = Kid(shirt="#FFB020", hair="#3A2418", height=1.25 * unit).move_to([2.9, ground_y, 0], aligned_edge=DOWN)
        self.add(sky, grass, g, mia, tower)
        lab2 = T("16 folds", 64, AMBER).move_to([0, 6.2, 0])
        self.play(tower.animate.stretch_to_fit_height(6.55 * unit, about_edge=DOWN), FadeIn(lab2),
                  run_time=min(1.4, third * 0.55), rate_func=rate_functions.ease_out_cubic)
        eq2 = T("taller than a giraffe", 40, INK).next_to(lab2, DOWN, buff=0.15)
        self.play(FadeIn(eq2), run_time=0.3)
        self.wait(max(0.05, third - 1.7))
        self.remove(*self.mobjects)
        # (c) Everest + jets, stack beside the mountain (same km scale)
        sky2 = Rectangle(width=FW + 1, height=FH + 1, fill_color="#2E5A9C", fill_opacity=1, stroke_width=0)
        k = 0.78  # screen units per km
        base = -6.0
        mtn = Polygon([-4.5, base, 0], [-0.9, base + 8.85 * k, 0], [2.6, base, 0], fill_color="#6E7C91", fill_opacity=1, stroke_width=0)
        snow = Polygon([-0.9, base + 8.85 * k, 0], [-1.65, base + 7.2 * k, 0], [-1.05, base + 7.5 * k, 0],
                       [-0.6, base + 7.1 * k, 0], [-0.15, base + 7.3 * k, 0], fill_color=WHITE, fill_opacity=1, stroke_width=0)
        jet = plane(1.1).move_to([1.2, base + 11.6 * k, 0])
        jet_lab = T("jets", 30, INK).next_to(jet, DOWN, buff=0.1)
        tw = Rectangle(width=0.5, height=0.02, fill_color=PAPER, fill_opacity=1, stroke_width=0).move_to([3.0, base, 0], aligned_edge=DOWN)
        self.add(sky2, mtn, snow, jet, jet_lab, tw)
        lab3 = T("27 folds", 64, AMBER).move_to([-1.2, 6.3, 0])
        self.play(tw.animate.stretch_to_fit_height(13.4 * k, about_edge=DOWN), jet.animate.shift(RIGHT * 0.8), FadeIn(lab3),
                  run_time=min(1.5, third * 0.6), rate_func=rate_functions.ease_out_cubic)
        eq3 = T("higher than Everest", 40, INK).next_to(lab3, DOWN, buff=0.15)
        self.play(FadeIn(eq3), jet.animate.shift(RIGHT * 0.3), run_time=0.3)
        self.wait(self.left(0.3))
        self.clear_all()

    # 3. Over the Blender Earth→Moon shot
    def beat_moon(self):
        n = ValueTracker(27)
        hud = always_redraw(lambda: T(f"{int(n.get_value())} folds", 80, AMBER).move_to(UP * 5.6))
        self.add(hud)
        self.play(n.animate.set_value(42), run_time=self.left() * 0.65, rate_func=rate_functions.ease_in_out_sine)
        hud.clear_updaters()
        mw = T("Mia wins?", 60, INK).next_to(hud, DOWN, buff=0.3)
        self.play(FadeIn(mw, shift=UP * 0.2), run_time=0.3)
        self.wait(self.left(0.3))
        self.play(FadeOut(VGroup(hud, mw)), run_time=0.3)

    # 4. She tries: the sheet halves, gets thick, stalls at seven
    def beat_stuck(self):
        room, tb = kitchen(), table()
        mia = Kid(shirt="#FFB020", hair="#3A2418", height=3.0).move_to([-2.2, 0.2, 0])
        self.add(room, tb, mia)
        w, h, th = 2.6, 3.4, 0.004
        p = Rectangle(width=w, height=h, fill_color=PAPER, fill_opacity=1, stroke_color="#CFC5AE", stroke_width=3)
        p.move_to([1.3, -0.72, 0], aligned_edge=DOWN).set_z_index(5)
        ctr = T("fold 0", 56, AMBER).move_to([1.3, 5.6, 0])
        self.play(FadeIn(p), FadeIn(ctr), run_time=0.3)
        steps = 7
        slot = self.left(2.4) / steps
        for i in range(1, steps + 1):
            if i % 2:
                h /= 2
            else:
                w /= 2
            th *= 2
            target = Rectangle(width=w, height=max(h, th), fill_color=PAPER, fill_opacity=1, stroke_color="#CFC5AE",
                               stroke_width=3).move_to([1.3, -0.72, 0], aligned_edge=DOWN).set_z_index(5)
            new_ctr = T(f"fold {i}", 56, AMBER if i < 7 else RED).move_to(ctr)
            rt = min(0.6, slot * (0.4 + 0.08 * i))
            self.play(Transform(p, target), Transform(ctr, new_ctr), run_time=rt)
            if i >= 5:
                self.play(Wiggle(mia, scale_value=1.03, rotation_angle=0.02 * TAU), run_time=min(0.3, slot * 0.35))
        stuck = T("STUCK!", 100, RED).rotate(0.12).move_to([0.6, 3.2, 0])
        self.play(FadeIn(stuck, scale=2.0), run_time=0.3)
        arcs = VGroup(*[Arc(radius=0.12 * k, start_angle=-PI / 2, angle=PI, color="#B8A98A", stroke_width=4)
                        for k in range(1, 8)]).move_to([2.6, 1.3, 0])
        ring = Circle(radius=1.1, color=WHITE, stroke_width=5).move_to(arcs)
        self.play(FadeIn(VGroup(ring, arcs), scale=0.5), run_time=0.4)
        self.wait(self.left(0.3))
        self.clear_all()

    # 5. The record: one giant strip down a long hallway, folded twelve times
    def beat_record(self):
        floor = Rectangle(width=60, height=FH + 1, fill_color="#D8D2C4", fill_opacity=1, stroke_width=0).move_to([20, 0, 0])
        doors = VGroup(*[RoundedRectangle(width=1.2, height=2.6, corner_radius=0.1, fill_color="#A7896B", fill_opacity=1,
                                          stroke_width=0).move_to([x, 3.4, 0]) for x in range(-2, 30, 4)])
        strip = Rectangle(width=0.01, height=0.5, fill_color=PAPER, fill_opacity=1, stroke_color="#CFC5AE", stroke_width=2)
        strip.move_to([-3.6, 0.6, 0], aligned_edge=LEFT)
        cap = T("one giant strip", 56, INK).move_to([0, 6.0, 0])
        self.add(floor, doors, strip, cap)
        frame = self.camera.frame
        run = self.left(2.0) * 0.55
        self.play(strip.animate.stretch_to_fit_width(30, about_edge=LEFT), frame.animate.shift(RIGHT * 22),
                  cap.animate.shift(RIGHT * 22), run_time=run, rate_func=rate_functions.ease_in_out_sine)
        self.play(frame.animate.shift(LEFT * 22), cap.animate.shift(LEFT * 22),
                  strip.animate.stretch_to_fit_width(1.2, about_edge=LEFT).stretch_to_fit_height(1.6),
                  run_time=min(1.0, self.left(1.0) * 0.5))
        badge = VGroup(Circle(radius=1.35, fill_color=AMBER, fill_opacity=1, stroke_color=WHITE, stroke_width=8),
                       T("12", 110, "#14161C", shadow=False).shift(UP * 0.15),
                       T("folds", 34, "#14161C", shadow=False).shift(DOWN * 0.7)).move_to([1.6, 1.0, 0])
        wr = T("WORLD RECORD", 60, AMBER).move_to([0, 3.6, 0])
        self.play(FadeIn(badge, scale=0.4), FadeIn(wr, shift=UP * 0.2), FadeOut(cap), run_time=0.5)
        self.wait(self.left(0.3))
        self.clear_all()

    # 6. Over the Blender galaxy shot
    def beat_galaxy(self):
        a = VGroup(T("Mia's strip", 62, AMBER), T("light needs 100,000+ years", 42, INK, weight="NORMAL")).arrange(DOWN, buff=0.15)
        a.move_to(UP * 5.5)
        self.play(FadeIn(a, shift=DOWN * 0.2), run_time=0.5)
        self.wait(max(0.05, self.left() * 0.5))
        b = VGroup(T("wider than", 50, INK), T("the Milky Way", 66, AMBER)).arrange(DOWN, buff=0.1).move_to(UP * 5.5)
        self.play(FadeOut(a, shift=UP * 0.3), FadeIn(b, shift=UP * 0.3), run_time=0.5)
        self.wait(self.left(0.3))
        self.play(FadeOut(b), run_time=0.3)

    # 7. Brother wins — and the next bet is already coming
    def beat_ending(self):
        room, tb = kitchen(), table()
        mia, leo = self.make_cast()
        self.add(room, tb, mia, leo)
        b1 = bubble("Told you!", 44, tail=DOWN + RIGHT).next_to(leo, UP, buff=0.25)
        self.play(FadeIn(b1, scale=0.6), leo.bounce(0.35), run_time=0.6)
        self.wait(max(0.05, self.left(2.0) * 0.35))
        b2 = bubble("Okay... next bet!", 40).next_to(mia, UP, buff=0.25).shift(RIGHT * 0.8)
        self.play(FadeOut(b1), FadeIn(b2, scale=0.6), mia.bounce(), run_time=0.6)
        q = T("Guess it?", 84, AMBER).move_to([0, 6.0, 0])
        self.play(FadeIn(q, scale=1.4), self.camera.frame.animate.scale(0.95), run_time=0.5)
        self.play(mia.blink(), run_time=0.2)
        self.wait(self.left())
