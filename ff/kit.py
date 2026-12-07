"""Manim helpers shared by every episode scene.

An episode's scene.py subclasses FFScene and defines one method per beat:

    class Episode(FFScene):
        def beat_hook(self): ...
        def beat_wrong(self): ...

FFScene reads the narration timing (FF_TIMING json) and, after each beat
method, waits out whatever is left of that beat's audio, so picture and voice
stay locked no matter which TTS voice produced the audio. Inside a beat use
self.left() to size animations to the time remaining.

The kit deliberately offers only primitives (palette, number counters, labels,
a safe-area frame). Each episode builds its own visuals — no shared template
layout — so episodes don't look alike.
"""
from __future__ import annotations

import json
import os

from manim import (MovingCameraScene, always_redraw, ORIGIN, DOWN, LEFT, RIGHT, UP, UL, UR, Create, DecimalNumber, FadeIn, FadeOut, Line,
                   Rectangle, Scene, Text, VGroup, ValueTracker, Write, config, rate_functions)

BG = "#0E1116"
INK = "#F2F4F8"
DIM = "#8A93A6"
AMBER = "#FFB020"
CYAN = "#4CC9F0"
RED = "#FF5D5D"
GREEN = "#5BE49B"
FONT = "Inter"

config.background_color = BG
config.background_opacity = 0.0 if config.transparent else 1.0
if config.pixel_height > config.pixel_width:
    # Shorts: 8 units wide x 14.22 tall. Keep visuals in y ∈ [-2.5, 6.4];
    # the lower band is for captions and the Shorts UI overlay.
    config.frame_width = 8.0
    config.frame_height = 8.0 * config.pixel_height / config.pixel_width


def T(s: str, size: float = 48, color: str = INK, weight: str = "BOLD", shadow: bool = True, **kw):
    """Text with a soft dark outline so it reads over any background (3D shots included)."""
    t = Text(s, font=FONT, font_size=size, color=color, weight=weight, **kw)
    if shadow:
        t.set_stroke(color="#05070C", width=max(2, size / 9), background=True)
    return t


class FFScene(MovingCameraScene):
    def setup(self):
        super().setup()
        with open(os.environ["FF_TIMING"], encoding="utf-8") as f:
            self.timing = json.load(f)
        self.vertical = config.pixel_height > config.pixel_width
        self._beat_end = 0.0

    # time helpers ---------------------------------------------------------
    def now(self) -> float:
        return self.renderer.time

    def left(self, reserve: float = 0.0) -> float:
        return max(0.05, self._beat_end - self.now() - reserve)

    def construct(self):
        t = 0.0
        for b in self.timing["beats"]:
            t += b["dur"]
            self._beat_end = t
            getattr(self, f"beat_{b['id']}")()
            rest = self._beat_end - self.now()
            if rest > 0.01:
                self.wait(rest)

    # layout helpers -------------------------------------------------------
    def safe_width(self) -> float:
        return config.frame_width * (0.86 if self.vertical else 0.9)

    def fit(self, mob, frac: float = 1.0):
        if mob.width > self.safe_width() * frac:
            mob.scale_to_fit_width(self.safe_width() * frac)
        return mob

    def counter(self, start: float, end: float, run_time: float, decimals=0, unit: str = "", size=96,
                color=AMBER, rate=rate_functions.ease_in_expo, at=None):
        """Animated number that runs from start to end (Text-based: no LaTeX needed)."""
        at = ORIGIN if at is None else at
        tr = ValueTracker(start)

        def build():
            num = T(f"{tr.get_value():,.{decimals}f}", size, color)
            if unit:
                u = T(unit, size * 0.4, DIM, weight="NORMAL")
                g = VGroup(num, u).arrange(DOWN, buff=0.25)
            else:
                g = VGroup(num)
            return self.fit(g.move_to(at))

        grp = always_redraw(build)
        self.add(grp)
        self.play(tr.animate.set_value(end), run_time=run_time, rate_func=rate)
        grp.clear_updaters()
        return grp
