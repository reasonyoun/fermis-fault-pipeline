"""s003 — Mia's puffy coat vs Leo's thin one. Blender paper shots carry the picture; this layer adds short labels
(boxed, phrase-level) and the one number that matters per beat. Quiet on purpose: no template layout."""
from manim import *  # noqa: F403

from ff.kit import AMBER, CYAN, DIM, GREEN, INK, RED, FFScene, T, bubble, card


class Episode(FFScene):
    def tag(self, text, size=54, color=AMBER, y=5.6):
        acc = None if color == INK else {AMBER: "#D9820B", CYAN: "#1F7FB8", RED: "#D63A3A"}.get(color)
        return card(text, size * 0.8, accent=acc).move_to([0, y, 0])

    def beat_hook(self):
        q = self.tag("Air = warm?", 78, AMBER, 5.7)
        self.play(FadeIn(q, scale=1.3), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(q), run_time=0.3)

    def beat_stop(self):
        a = bubble("Puffy coat!", 36).move_to([-1.9, 3.6, 0])
        self.play(FadeIn(a, scale=0.6), run_time=0.4)
        self.wait(self.left(2.2) * 0.5)
        b = bubble("Thin = fine!", 36, tail=DOWN + RIGHT).move_to([1.8, 4.0, 0])
        self.play(FadeOut(a), FadeIn(b, scale=0.6), run_time=0.4)
        q = self.tag("Who shivers first?", 64, CYAN, 6.0)
        self.play(FadeIn(q, shift=UP * 0.2), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(VGroup(b, q)), run_time=0.3)

    def beat_pockets(self):
        a = self.tag("tiny pockets of still air", 50, INK, 6.0)
        self.play(FadeIn(a, scale=0.9), run_time=0.4)
        self.wait(max(0.05, self.left(0.3) * 0.55))
        b = self.tag("air passes heat badly", 56, AMBER, 6.0)
        self.play(FadeOut(a), FadeIn(b), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(b), run_time=0.3)

    def beat_squash(self):
        a = self.tag("squash it flat", 64, RED, 6.0)
        self.play(FadeIn(a, scale=1.2), run_time=0.4)
        self.wait(max(0.05, self.left(0.3) * 0.6))
        b = card("10x", 96, accent="#D63A3A").move_to([0, 5.4, 0])
        self.play(FadeOut(a), FadeIn(b, scale=1.8), run_time=0.4)
        c = card("more heat leaks", 36).next_to(b, DOWN, buff=0.15)
        self.play(FadeIn(c), run_time=0.3)
        self.wait(self.left(0.3))
        self.play(FadeOut(VGroup(b, c)), run_time=0.3)

    def beat_math(self):
        a = card("fluffy coat\n= 1 bulb of heat", 44, accent="#D9820B").move_to([0, 5.7, 0])
        self.play(FadeIn(a, scale=0.9), run_time=0.4)
        self.wait(max(0.05, self.left(0.3) * 0.5))
        b = card("flat coat\n= 10 bulbs", 44, accent="#D63A3A").move_to([0, 5.7, 0])
        self.play(FadeOut(a), FadeIn(b, scale=0.9), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(b), run_time=0.3)

    def beat_wet(self):
        a = card("water carries heat\n23x better than air", 40, accent="#1F7FB8").move_to([0, 5.7, 0])
        self.play(FadeIn(a, scale=0.9), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(a), run_time=0.3)

    def beat_twist(self):
        a = self.tag("The coat makes no heat", 52, INK, 6.0)
        self.play(FadeIn(a, scale=0.9), run_time=0.4)
        self.wait(max(0.05, self.left(0.3) * 0.5))
        b = self.tag("Mia is the heater", 64, AMBER, 6.0)
        self.play(FadeOut(a), FadeIn(b, scale=1.2), run_time=0.4)
        self.wait(self.left(0.3))
        self.play(FadeOut(b), run_time=0.3)

    def beat_ending(self):
        a = bubble("Thin coat... lost.", 36, tail=DOWN + RIGHT).move_to([1.8, 4.0, 0])
        self.play(FadeIn(a, scale=0.6), run_time=0.4)
        self.wait(max(0.05, self.left(2.0) * 0.5))
        b = bubble("Share my glove!", 36).move_to([-1.9, 3.6, 0])
        self.play(FadeOut(a), FadeIn(b, scale=0.6), run_time=0.4)
        self.wait(self.left())
