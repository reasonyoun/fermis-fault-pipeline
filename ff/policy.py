"""Pre-render YouTube policy gate. Runs before any rendering; a failure stops the episode.

Targets the risks that matter for a new automated channel:
  - "inauthentic / mass-produced content" (YPP): near-duplicate scripts, same structure,
    same ending line, no original analysis
  - misleading metadata: clickbait wording, sensational caps / emoji spam
  - sensitive claims: politics, medical/health advice, dangerous challenges
  - missing sources or fact list
  - realistic synthetic media without the altered/synthetic disclosure

    python -m ff.policy episodes/s001-paper-fold
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

from . import topics

ROOT = Path(__file__).resolve().parent.parent

CLICKBAIT = re.compile(r"(you won'?t believe|shocking|insane|gone wrong|must see|mind[- ]?blow|100% real|"
                       r"not clickbait|scientists hate|doctors hate|terrifying truth)", re.I)
SENSITIVE = re.compile(r"\b(trump|biden|election|democrat|republican|abortion|vaccine|cure[sd]?|cancer|"
                       r"diet pill|weight loss|covid|try this at home|don'?t try|suicide|weapon|bomb|explosive)\b", re.I)


_NW = (r"(?:\d[\d,.]*|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
       r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
       r"thousand|million|billion|trillion)")
# a spoken number = one or more number words joined by spaces/hyphens/"and" ("a hundred and seven thousand" = 1)
NUMBER = re.compile(rf"\b{_NW}(?:(?:[- ]|\s+and\s+){_NW})*\b", re.I)


def _say(spec: dict) -> str:
    return " ".join(b["say"] for b in spec["beats"])


def check(ep: Path) -> list[str]:
    spec = yaml.safe_load((ep / "episode.yaml").read_text(encoding="utf-8"))
    errs: list[str] = []
    srcs = [s for s in spec.get("sources", []) if s.get("url", "").startswith("http")]
    if len(srcs) < 3:
        errs.append(f"needs ≥3 sources with URLs (has {len(srcs)})")
    if not spec.get("facts"):
        errs.append("no fact-check list (facts:)")
    if not any(f.get("check") == "own arithmetic" for f in spec.get("facts", [])):
        errs.append("no original calculation recorded (facts: check: own arithmetic)")
    title = spec.get("title", "")
    if CLICKBAIT.search(title) or CLICKBAIT.search(spec.get("description", "")):
        errs.append("clickbait wording in title/description")
    letters = [c for c in title if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:
        errs.append("title is mostly CAPS")
    if len(re.findall(r"[!?]{2,}", title)) or len(re.findall(r"[\U0001F300-\U0001FAFF]", title)) > 1:
        errs.append("title punctuation/emoji spam")
    text = f"{title} {spec.get('description', '')} {_say(spec)}"
    if SENSITIVE.search(text):
        errs.append(f"sensitive topic word: {SENSITIVE.search(text).group(0)!r} — needs human review")
    if spec.get("synthetic_realistic") and "altered or synthetic" not in spec.get("description", "").lower():
        errs.append("realistic synthetic visuals: tick YouTube's altered/synthetic disclosure and note it")

    # story-first rules (docs/STYLE.md)
    if not spec.get("scenario"):
        errs.append("no scenario: every episode opens with a situation (character + place + goal)")
    if len(spec.get("everyday_comparisons", [])) < 2:
        errs.append("needs ≥2 everyday_comparisons (bus, giraffe, football field…) instead of raw numbers")
    if spec.get("format") == "short":
        n_nums = len(NUMBER.findall(_say(spec)))
        if n_nums > 8:
            errs.append(f"too many spoken numbers ({n_nums} > 8) — turn numbers into comparisons")

    # sameness vs every other episode
    me_text, me_last = _say(spec), spec["beats"][-1]["say"].strip().lower()
    me_shape = [b["id"] for b in spec["beats"]]
    for other in sorted((ROOT / "episodes").glob("*/episode.yaml")):
        if other.parent.resolve() == ep.resolve():
            continue
        o = yaml.safe_load(other.read_text(encoding="utf-8"))
        sim = topics.similar(me_text, _say(o))
        if sim > 0.35:
            errs.append(f"script too similar to {o['id']} ({sim:.2f})")
        if o["beats"][-1]["say"].strip().lower() == me_last:
            errs.append(f"same ending line as {o['id']}")
        if [b["id"] for b in o["beats"]] == me_shape and o.get("form") == spec.get("form"):
            errs.append(f"same beat structure and form as {o['id']} — vary the shape")
    return errs


def main():
    ep = Path(sys.argv[1])
    errs = check(ep)
    for e in errs:
        print("POLICY ✗", e)
    if errs:
        sys.exit(1)
    print("POLICY ✓", ep.name)


if __name__ == "__main__":
    main()
