# Fermi's Fault — script & screen rules

Audience: a curious 10-year-old and their parent. If a kid can't retell it at dinner, rewrite it.

## Topic
- Something a kid has seen, touched, eaten or wondered about (paper, pets, candy, rain, the Moon, their own body).
- No jargon in the question. Plain words only.

## Story, not numbers (user rule 2026-12-07)
- Every episode opens with a **situation**: a character, a place, a goal ("Mia bets her brother she can fold paper to the Moon").
- Numbers are translated into **everyday things**: school buses, giraffes, football fields, pizzas, a classroom, Mount Everest, a plane's cruising height.
- At most ~6 spoken numbers in a Short; never read a list of numbers. One "big reveal" number per episode.
- On screen: objects and characters doing things. A number appears only when it is the punchline.

## Shape (vary it — never the same beat order twice in a row)
Guess-first hook → situation → "try it" moment → the surprise/why → our own calculation, told through a comparison → twist → a last line that loops to the first.

## Policy (always first)
- ≥3 sources, our own calculation recorded in `facts`, no clickbait, no sensitive topics.
- No realistic AI people. Characters are our own simple cartoon style.

## Retention rules v2 (user feedback on s002, 2026-12-08; enforced by ff/policy.py for s003+)
1. **Hook in 0–3 s**: the very first sentence (≤14 words) carries the most surprising number or a question. Never open with a news fact. The news hook goes one line *after* the hook.
2. **One core message** per Short (`core_message:` in episode.yaml, ≤20 words). Everything else is a short side comparison.
3. **Captions by phrase** (max 4 words per line, break on punctuation), not word-by-word flicker.
4. **Move the picture**: every beat ≤18 spoken words (~6 s), and each beat gets a new camera angle or move (dolly, orbit, push-in, slow-mo) — no static holds.
5. **Description**: 1–2 short story lines on top (≤450 chars); sources go at the very bottom (added automatically).
Mia & Leo situation comedy stays the signature — retention tricks must not replace it.

## Smooth pixel edges (user 2026-12-08 22:48 KST: "too jaggy")
Dot style B keeps its detail but edges are anti-aliased: `FF_SOFT=1` (default) renders at 1/3 res (`FF_DIV`) with AA and a Mitchell upscale. `FF_SOFT=0` restores the old hard 1/4-res look. Videos already uploaded are left as they are.

## Full-res craft-paper captions & pill labels (2026-12-09)
- Visual assets keep the Soft 16-bit style (`FF_SOFT=1`), while all on-screen typography (`text()`, `label()`, and bottom `draw_caption()`) renders crisply at full 1080×1920 resolution after upscaling.
- Bundled fonts in `assets/fonts/`: `Outfit-ExtraBold.ttf` (captions) and `Fredoka-Bold.ttf` (pill callout labels and hero display numbers). No extra OS font setup required.
- `label()` draws a full pill (`#FFFDF7` default, crisp `#2E2520` border, soft drop shadow, optional semantic `color`/`ink`/`border` tints).
- `draw_caption()` uses a straight craft-paper card with golden rounded word highlight (`#FCD34D`) and automatically displays a floating `MIA` (`#E8503A`) or `LEO` (`#2563EB`) speaker pill whenever `episode.yaml` sets `voice: mia` / `voice: leo`.

