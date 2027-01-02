"""s013 assembly (runs in Actions after narrate-long).

  python3 episodes/l003-only-chocolate/build.py <long|a|b> <narration_dir> <out_dir> [--workers 4] [--est]

narration_dir = the narration-* artifacts of the matching narrate-long run (one <beat>.wav per beat).
Steps: pad beats -> narration.wav + timing.json -> Whisper(large-v3)+WhisperX word timing -> frames (Skia) with paper-label
captions -> SFX bus + original BGM -> one mp4 (-14 LUFS) + srt + description. Nothing is uploaded.
"""
import json, os, re, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
L3 = ROOT / "episodes" / "l003-only-chocolate"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(L3)); sys.path.insert(0, str(HERE))
import render, s13scenes


def _episode(key):
    spec = yaml.safe_load((HERE / "episode.yaml").read_text(encoding="utf-8"))
    return spec["beats"], s13scenes.SHOTS, 1080, 1920, True


render.episode = _episode   # render_chunk workers are forked, so they inherit the patch
from ff import captions, sfx, bgm
CFG = yaml.safe_load((ROOT / "config" / "channel.yaml").read_text(encoding="utf-8"))

MOOD = {"hook": "curious", "mia": "playful", "leo": "playful", "try": "curious", "twist": "playful", "calc": "curious", "real": "playful", "end": "warm"}
_OLD = {"hook": "playful", "deal": "playful", "guess": "curious", "fill": "playful", "day1": "playful", "day2": "curious", "day3": "curious",
        "day5": "curious", "vc": "curious", "ship": "warm", "end": "warm",
        "a_hook": "curious", "a_1": "curious", "a_2": "curious", "a_3": "playful", "a_4": "playful", "a_mia": "warm", "a_leo": "warm",
        "b_hook": "curious", "b_1": "curious", "b_2": "curious", "b_3": "curious", "b_4": "playful", "b_end": "warm", "b_mia": "warm"}


def group_phrases(words, mx=4):
    """Phrase captions: break at punctuation, then split long phrases into balanced chunks of <= mx words (no 1-word orphans)."""
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!,;:]$", w["w"]):
            phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    merged = []
    for p in phrases:                      # a 1-word phrase joins its neighbour
        if len(p) == 1 and merged and len(merged[-1]) + 1 <= mx + 1 and not re.search(r"[.?!]$", merged[-1][-1]["w"]):
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    lines = []
    for p in merged:
        n = -(-len(p) // mx)
        k = -(-len(p) // n)
        for i in range(0, len(p), k):
            lines.append(p[i:i + k])
    return [{"text": " ".join(x["w"] for x in l), "s": l[0]["s"], "e": l[-1]["e"], "words": l} for l in lines]


def run(*a):
    print("+", " ".join(map(str, a))[:260], flush=True)
    subprocess.run(list(map(str, a)), check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())


def main(key, narr, out, workers=4):
    narr, out = Path(narr), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    beats, shot_defs, W, H, vert = render.episode(key)
    spec_all = yaml.safe_load((HERE / "episode.yaml").read_text(encoding="utf-8"))
    # 1. narration: lead/pad, concat
    timing, parts = [], []
    for b in beats:
        lead, pad = float(b.get("lead", 0.0)), float(b.get("pad", 0.25))
        full = out / f"{b['id']}.full.wav"
        run("ffmpeg", "-y", "-loglevel", "error", "-i", narr / f"{b['id']}.wav", "-af", f"areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse,adelay={int(lead * 1000)}:all=1,apad=pad_dur={pad}", "-ar", "24000", "-ac", "1", full)
        timing.append({"id": b["id"], "say": b["say"].strip(), "dur": dur(full), "pad": pad, "lead": lead}); parts.append(full)
    (out / "list.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", out / "list.txt", "-c", "copy", out / "narration.wav")
    (out / "timing.json").write_text(json.dumps({"beats": timing}, indent=1))
    span, total = render.beat_spans(beats, str(out / "timing.json"))
    starts = {k: v[0] for k, v in span.items()}
    print("narration total", round(total, 2), "s", flush=True)
    # 2. word timing (Whisper large-v3 + WhisperX alignment, mapped onto the true script words)
    words = []
    for b in timing:
        t0 = starts[b["id"]]
        try:
            heard = captions.whisper_words_np(out / f"{b['id']}.full.wav", CFG["captions"]["short_whisper_model"], t0)
            ws_ = captions.align_script(b["say"], heard, t0 + b["lead"], t0 + b["dur"] - b["pad"])
            # fix: if the aligner ended far before the voiced audio ends, stretch the words to the voiced end
            import numpy as _np, soundfile as _sf
            _x, _sr = _sf.read(str(out / f"{b['id']}.full.wav")); _x = _x.mean(1) if _x.ndim > 1 else _x
            _h = int(_sr * .04); _r = _np.array([float(_np.sqrt((_x[i:i + _h] ** 2).mean())) for i in range(0, len(_x) - _h, _h)])
            _v = _np.nonzero(_r > .04)[0]; vend = t0 + (_v[-1] + 1) * _h / _sr if len(_v) else None
            if vend and ws_ and vend - ws_[-1]["e"] > .9:
                s0 = ws_[0]["s"]; k_ = (vend - s0) / (ws_[-1]["e"] - s0)
                ws_ = [dict(w, s=s0 + (w["s"] - s0) * k_, e=s0 + (w["e"] - s0) * k_) for w in ws_]
                print("stretched words", b["id"], round(k_, 2), flush=True)
            words += ws_
        except Exception as e:  # noqa: BLE001
            print("whisper failed", b["id"], repr(e)[:200])
            w = captions.proportional_words([{"say": b["say"], "dur": b["dur"] - b["lead"], "pad": b["pad"]}])
            words += [dict(x, s=x["s"] + t0 + b["lead"], e=x["e"] + t0 + b["lead"]) for x in w]
    lines = group_phrases(words, 4)
    (out / "lines.json").write_text(json.dumps(lines), encoding="utf-8")
    captions.write_srt(lines, out / f"{spec_all['id']}.srt")
    # 3. picture
    pic = out / "picture.mp4"
    render.render_video(key, span, total + 0.6, str(pic), lines, workers=workers)
    # 4. audio
    shots = render.plan(beats, span, shot_defs)
    cuts = [s["start"] for s in shots[1:]]
    spec = {"beats": beats}
    bus, cues, credits = sfx.build(spec, timing, starts, cuts, words, total, out, salt=41)
    secs = []
    for b in timing:
        m = MOOD.get(b["id"]) or MOOD.get(re.sub(r"[a-f]?\d*$", "", b["id"])) or MOOD.get(re.sub(r"\d+$", "", b["id"])) or (secs[-1][2] if secs else "playful")
        a = starts[b["id"]]; e = a + b["dur"]
        if secs and secs[-1][2] == m: secs[-1] = (secs[-1][0], e, m)
        else: secs.append((a, e, m))
    music = bgm.build(secs, total, out / "bgm.wav")
    fc = ("[1:a]aresample=48000,asplit=3[nar][key][key2];[2:a]aresample=48000[fx];"
          "[3:a]aresample=48000,aecho=0.7:0.5:70:0.2,loudnorm=I=-27:TP=-3[bg0];"
          "[bg0][key2]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=500[bg];"
          "[fx][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=250[fxd];"
          "[nar][fxd][bg]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a];"
          "[0:v]eq=contrast=1.05:saturation=1.12,format=yuv420p[v]")
    name = spec_all["id"]
    final = out / f"{name}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", out / "narration.wav", "-i", bus, "-i", music, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
        "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", final)
    # 5. text outputs
    src = "\n".join(f"{i + 1}. {x['title']}. {x['url']}" for i, x in enumerate(spec_all.get("sources", [])))
    fx = sfx.credit_lines(credits)
    (out / "description.txt").write_text(f"{spec_all['title']}\n\n{spec_all['description'].strip()}\n\nSources\n{src}\n" + (("\nSound effects:\n" + "\n".join(fx) + "\n") if fx else "") + "\n#shorts #science #inventions\n", encoding="utf-8")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", final, "-vf", "fps=1/%d,scale=%d:-1,tile=5x4" % (max(2, int(total // 20)), 384 if not vert else 216), "-frames:v", "1", out / f"sheet_{key}.jpg")
    print("DONE", final, round(dur(final), 2), "s", round(final.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    if "--workers" in sys.argv:
        a = [x for x in a if x != str(w)]
    main(a[0], a[1], a[2], w)
