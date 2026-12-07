"""Word-level timing -> burned-in captions (ASS) + SRT for YouTube's caption track.

Primary: faster-whisper word timestamps on the final narration.
Fallback (no model download possible): spread each beat's known words across
that beat's measured audio duration, weighted by word length.
"""
from __future__ import annotations

import re
from pathlib import Path


def whisper_words(wav: Path, model_name: str) -> list[dict]:
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(wav), word_timestamps=True, language="en", vad_filter=False)
    return [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]


def proportional_words(beats: list[dict]) -> list[dict]:
    out, t = [], 0.0
    for b in beats:
        ws = b["say"].split()
        weights = [len(w) + 2 for w in ws]
        total = sum(weights)
        speech = b["dur"] - b.get("pad", 0)
        cur = t
        for w, wt in zip(ws, weights):
            d = speech * wt / total
            out.append({"w": w, "s": cur, "e": cur + d})
            cur += d
        t += b["dur"]
    return out


def group(words: list[dict], max_words: int) -> list[dict]:
    lines, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[.?!,;:]$", w["w"]):
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    return [{"text": " ".join(x["w"] for x in l), "s": l[0]["s"], "e": l[-1]["e"]} for l in lines]


def _ts_ass(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ts_srt(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def write_ass(lines: list[dict], path: Path, w: int, h: int) -> None:
    vertical = h > w
    size = 96 if vertical else 58
    margin_v = int(h * (0.22 if vertical else 0.06))  # Shorts: above the UI overlay zone
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,{size},&H00FFFFFF,&H0000E6FF,&H00101010,&H64000000,-1,0,0,0,100,100,0,0,1,6,0,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for i, l in enumerate(lines):
        end = lines[i + 1]["s"] if i + 1 < len(lines) and lines[i + 1]["s"] - l["e"] < 0.35 else l["e"] + 0.15
        txt = l["text"].replace("{", "(").replace("}", ")")
        ev.append(f"Dialogue: 0,{_ts_ass(l['s'])},{_ts_ass(end)},Cap,,0,0,0,,{{\\fad(40,40)}}{txt}")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def write_srt(lines: list[dict], path: Path) -> None:
    out = []
    for i, l in enumerate(lines, 1):
        out += [str(i), f"{_ts_srt(l['s'])} --> {_ts_srt(l['e'])}", l["text"], ""]
    path.write_text("\n".join(out), encoding="utf-8")
