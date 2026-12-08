"""Word-level timing -> burned-in captions (ASS) + SRT for YouTube's caption track.

Primary: faster-whisper word timestamps on the final narration.
Fallback (no model download possible): spread each beat's known words across
that beat's measured audio duration, weighted by word length.
"""
from __future__ import annotations

import re
from pathlib import Path

import os


def whisper_words(wav: Path, model_name: str, refine: bool = False) -> list[dict]:
    """Word timing. refine=True: transcribe with `model_name` (e.g. large-v3), then re-time every word with CTC
    forced alignment (wav2vec2, the same idea as WhisperX's align step); falls back to Whisper's own times."""
    from faster_whisper import WhisperModel
    try:
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
    except Exception as e:  # noqa: BLE001  (model download blocked etc.)
        print(f"whisper {model_name} unavailable ({e}); using base.en")
        model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(wav), word_timestamps=True, language="en", vad_filter=False)
    words = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]
    if refine:
        try:
            words = forced_align(wav, words)
        except Exception as e:  # noqa: BLE001
            print("forced alignment failed, keeping Whisper word times:", e)
    return words


def forced_align(wav: Path, words: list[dict]) -> list[dict]:
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio
    bundle = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
    model = bundle.get_model().eval()
    dic = {c: i for i, c in enumerate(bundle.get_labels())}
    audio, sr = sf.read(str(wav), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(1)
    wave = torch.from_numpy(np.ascontiguousarray(audio))[None]
    if sr != bundle.sample_rate:
        wave = torchaudio.functional.resample(wave, sr, bundle.sample_rate)
    with torch.inference_mode():
        emission = torch.log_softmax(model(wave)[0], dim=-1)
    clean = [re.sub(r"[^A-Z']", "", w["w"].upper()) for w in words]
    idx = [i for i, c in enumerate(clean) if c]
    tokens = []
    for n, i in enumerate(idx):
        tokens += ([dic["|"]] if n else []) + [dic[ch] for ch in clean[i]]
    aligned, scores = torchaudio.functional.forced_align(emission, torch.tensor([tokens], dtype=torch.int32), blank=0)
    spans = [sp for sp in torchaudio.functional.merge_tokens(aligned[0], scores[0].exp()) if sp.token != dic["|"]]
    ratio = wave.size(1) / emission.size(1) / bundle.sample_rate
    out, k = [dict(w) for w in words], 0
    for i in idx:
        n = len(clean[i])
        sp = spans[k:k + n]
        k += n
        if len(sp) == n:
            out[i]["s"], out[i]["e"] = sp[0].start * ratio, sp[-1].end * ratio
    return out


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
    return [{"text": " ".join(x["w"] for x in l), "s": l[0]["s"], "e": l[-1]["e"], "words": l} for l in lines]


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
    size = 76 if vertical else 58
    margin_v = int(h * (0.22 if vertical else 0.06))  # Shorts: above the UI overlay zone
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,{size},&H00FFFFFF,&H0000E6FF,&H2A2A1A10,&H00000000,-1,0,0,0,100,100,1,0,3,{int(size*0.28)},0,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    hi = "{\\c&H0020B0FF&}"   # amber, slightly larger = the word being spoken
    lo = "{\\c&H00FFFFFF&}"
    for i, l in enumerate(lines):
        end = lines[i + 1]["s"] if i + 1 < len(lines) and lines[i + 1]["s"] - l["e"] < 0.35 else l["e"] + 0.15
        ws = [w["w"].replace("{", "(").replace("}", ")").upper() for w in l["words"]]
        for j, w in enumerate(l["words"]):
            s0 = l["s"] if j == 0 else w["s"]
            e0 = l["words"][j + 1]["s"] if j + 1 < len(l["words"]) else end
            txt = " ".join((hi + x + lo) if k == j else x for k, x in enumerate(ws))
            pop = "{\\fscx90\\fscy90\\t(0,80,\\fscx100\\fscy100)}" if j == 0 else ""
            ev.append(f"Dialogue: 0,{_ts_ass(s0)},{_ts_ass(e0)},Cap,,0,0,0,,{pop}{txt}")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def write_srt(lines: list[dict], path: Path) -> None:
    out = []
    for i, l in enumerate(lines, 1):
        out += [str(i), f"{_ts_srt(l['s'])} --> {_ts_srt(l['e'])}", l["text"], ""]
    path.write_text("\n".join(out), encoding="utf-8")


def whisper_words_np(wav, model_name: str, offset: float = 0.0) -> list[dict]:
    """Whisper word timing on a decoded array (no av.open, so it works with any PyAV version)."""
    import subprocess
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    audio = np.frombuffer(raw, dtype=np.float32)
    model_name = os.environ.get("FF_WHISPER") or model_name
    model = _model(model_name)
    segs, _ = model.transcribe(audio, word_timestamps=True, language="en", vad_filter=False, beam_size=5)
    segs = list(segs)
    words = [{"w": w.word.strip(), "s": w.start + offset, "e": w.end + offset} for s in segs for w in s.words]
    if os.environ.get("FF_WHISPERX"):
        try:
            return _wx_align(audio, segs, offset) or words
        except Exception as e:  # keep the Whisper timing if forced alignment is unavailable
            print("whisperx align failed:", repr(e)[:200])
    return words


_WX = {}


def _wx_align(audio, segs, offset):
    """WhisperX wav2vec2 forced alignment of the transcribed text onto the audio (tighter word edges than Whisper's own)."""
    import whisperx
    if "m" not in _WX:
        _WX["m"] = whisperx.load_align_model(language_code="en", device="cpu")
    model, meta = _WX["m"]
    seg = [{"text": s.text, "start": s.start, "end": s.end} for s in segs]
    res = whisperx.align(seg, model, meta, audio, "cpu", return_char_alignments=False)
    out = []
    for w in res["word_segments"]:
        if "start" in w and "end" in w:
            out.append({"w": w["word"].strip(), "s": w["start"] + offset, "e": w["end"] + offset})
    return out


_M = {}


def _model(name):
    from faster_whisper import WhisperModel
    if name not in _M:
        _M[name] = WhisperModel(name, device="cpu", compute_type="int8")
    return _M[name]


def align_script(script: str, heard: list[dict], t0: float, t1: float) -> list[dict]:
    """Give every word of the true script a time from the Whisper words (matched by text), interpolating gaps."""
    import difflib
    import re
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    sw = script.split()
    a = [norm(w) for w in sw]
    b = [norm(h["w"]) for h in heard]
    st = [None] * len(sw); en = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            st[blk.a + k] = heard[blk.b + k]["s"]; en[blk.a + k] = heard[blk.b + k]["e"]
    # interpolate unmatched runs between known neighbours
    i = 0
    while i < len(sw):
        if st[i] is None:
            j = i
            while j < len(sw) and st[j] is None:
                j += 1
            left = en[i - 1] if i > 0 else t0
            right = st[j] if j < len(sw) else t1
            n = j - i
            for k in range(n):
                st[i + k] = left + (right - left) * k / n
                en[i + k] = left + (right - left) * (k + 1) / n
            i = j
        else:
            i += 1
    return [{"w": w, "s": float(s), "e": float(max(e, s + 0.05))} for w, s, e in zip(sw, st, en)]
