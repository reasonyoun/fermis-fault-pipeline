"""Build one episode end to end.

    python -m ff.produce episodes/s001-paper-fold [--tts espeak] [--draft]

Steps
  1. read episode.yaml (beats: id, say, pad)
  2. TTS each beat -> audio/<beat>.wav, measure durations -> timing.json
  3. Manim renders scene.py using timing.json (picture locked to voice)
  4. concat narration, word timing (Whisper, fallback proportional) -> captions .ass/.srt
  5. ffmpeg: video + narration (+ optional BGM ducked) + burned captions -> out/<id>.mp4
  6. writes description.txt (title, sources) for upload review
Nothing is uploaded. Output stays in the episode's out/ folder / CI artifact.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

import yaml

from . import captions, tts

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / "config" / "channel.yaml").read_text(encoding="utf-8"))


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--tts", default=None, help="override provider (e.g. espeak for a quick local test)")
    ap.add_argument("--draft", action="store_true", help="low-res fast render")
    ap.add_argument("--no-whisper", action="store_true")
    args = ap.parse_args()

    ep = Path(args.episode).resolve()
    spec = yaml.safe_load((ep / "episode.yaml").read_text(encoding="utf-8"))
    fmt = CFG["formats"][spec["format"]]
    W, H, FPS = fmt["width"], fmt["height"], fmt["fps"]
    if args.draft:
        W, H, FPS = W // 2, H // 2, 15
    out = ep / "out"
    audio = out / "audio"
    audio.mkdir(parents=True, exist_ok=True)

    # 1-2. narration per beat
    beats = []
    for b in spec["beats"]:
        wav = audio / f"{b['id']}.wav"
        tts.synth(b["say"].strip(), wav, CFG["tts"], args.tts)
        pad = float(b.get("pad", 0.25))
        if pad:
            padded = audio / f"{b['id']}.pad.wav"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", f"apad=pad_dur={pad}", padded])
            padded.replace(wav)
        beats.append({"id": b["id"], "say": b["say"].strip(), "dur": tts.duration(wav), "pad": pad})
    total = sum(b["dur"] for b in beats)
    print(f"narration {total:.1f}s")
    if total > fmt["max_seconds"]:
        raise SystemExit(f"too long for {spec['format']}: {total:.1f}s > {fmt['max_seconds']}s — tighten the script")
    timing = out / "timing.json"
    timing.write_text(json.dumps({"beats": beats}, indent=1), encoding="utf-8")

    lst = out / "concat.txt"
    lst.write_text("".join(f"file '{(audio / (b['id'] + '.wav')).as_posix()}'\n" for b in beats), encoding="utf-8")
    narration = out / "narration.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", narration])

    # 3. Manim
    media = out / "manim"
    env = dict(os.environ, FF_TIMING=str(timing), PYTHONPATH=str(ROOT))
    run(["manim", "render", "--disable_caching", "-r", f"{W},{H}", "--fps", str(FPS), "--media_dir", media,
         "-o", "picture", ep / "scene.py", "Episode"], env=env)
    picture = next(media.rglob("picture.mp4"))

    # 4. captions
    words = None
    if not args.no_whisper:
        try:
            words = captions.whisper_words(narration, CFG["captions"]["whisper_model"])
        except Exception as e:  # noqa: BLE001
            print("whisper unavailable, using proportional timing:", e)
    if not words:
        words = captions.proportional_words(beats)
    lines = captions.group(words, CFG["captions"]["max_words_per_line"])
    ass, srt = out / "captions.ass", out / f"{spec['id']}.srt"
    captions.write_ass(lines, ass, W, H)
    captions.write_srt(lines, srt)

    # 5. mux (+ optional BGM from YouTube Audio Library placed at episode/bgm.mp3)
    final = out / f"{spec['id']}.mp4"
    bgm = ep / "bgm.mp3"
    vf = f"ass={ass.as_posix()}:fontsdir=/usr/share/fonts"
    if bgm.exists():
        af = ("[2:a]volume=0.12,aloop=loop=-1:size=2e9[m];[m][1:a]sidechaincompress=threshold=0.03:ratio=8[d];"
              "[1:a][d]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", picture, "-i", narration, "-i", bgm,
             "-filter_complex", af, "-vf", vf, "-map", "0:v", "-map", "[a]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-shortest", final])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", picture, "-i", narration,
             "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5", "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-shortest", final])

    # 6. description for review
    src = "\n".join(f"- {s['title']}: {s['url']}" for s in spec.get("sources", []))
    (out / "description.txt").write_text(
        f"{spec['title']}\n\n{spec.get('description', '').strip()}\n\nSources:\n{src}\n", encoding="utf-8")
    shutil.copy(ep / "episode.yaml", out / "episode.yaml")
    print("DONE", final, f"{tts.duration(final):.1f}s")


if __name__ == "__main__":
    main()
