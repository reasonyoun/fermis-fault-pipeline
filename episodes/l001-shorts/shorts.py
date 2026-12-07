"""Build the two vertical Shorts (A, B) from the clean diorama picture + new narration (runs in Actions).

  python3 episodes/l001-shorts/shorts.py <prep_dir> <base.mp4> <narr_dir> <out_dir>

Each Short has its own new narration (hook / body / ending), its own beat order, 9:16 re-framing
(crop of the 16:9 shots, split screen for B) and its own captions + labels. Not a trim of the long-form.
"""
import json, os, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from ff import captions, sfx

W, H = 1080, 1920
# beat -> picture. ("shot", offset_s, crop_x 0..1)  or  ("split", (top shot, off), (bottom shot, off))
PIC = {
    "a_hook": ("back_a", 0.0, 0.5), "a_1": ("back_b", 0.0, 0.5), "a_2": ("back_b", 6.0, 0.5),
    "a_3": ("ring", 12.0, 0.5), "a_end": ("back_a", 0.0, 0.5),
    "b_hook": ("leo_goggles", 0.0, 0.5),
    "b_1": ("split", ("model_b", 0.0), ("gap_b", 0.0)), "b_2": ("split", ("model_b", 8.0), ("gap_b", 6.0)),
    "b_3": ("split", ("model_b", 14.0), ("gap_b", 12.0)),
    "b_end": ("close", 0.0, 0.5),
}
SHORTS = {"a": ["a_hook", "a_1", "a_2", "a_3", "a_end"], "b": ["b_hook", "b_1", "b_2", "b_3", "b_end"]}
LABELS = {"b": [("b_1", "b_3", "1.5 s gap: 145 cars stop", "0xE8433F", 0), ("b_1", "b_3", "3 s gap: 0 cars stop", "0x43B57A", 1)]}
FONT = "/usr/share/fonts/truetype/inter/Inter-Bold.ttf"


def run(*a):
    print("+", " ".join(map(str, a))[:260], flush=True)
    subprocess.run(list(map(str, a)), check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())


def cut(base, man, shot, off, d, out, crop=None, size=None):
    s = next(x for x in man["shots"] if x["name"] == shot)
    L = s["end"] - s["start"]
    st = s["start"] + max(0.0, min(off, L - d))
    avail = min(d, L)
    vf = []
    if crop is not None:
        vf.append(f"crop=ih*{size[0]}/{size[1]}:ih:(iw-ih*{size[0]}/{size[1]})*{crop}:0")
    vf.append(f"scale={size[0]}:{size[1]}:flags=lanczos")
    vf.append(f"tpad=stop_mode=clone:stop_duration={max(0.0, d - avail) + 0.1:.2f}")
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{st:.3f}", "-t", f"{avail:.3f}", "-i", base, "-vf", ",".join(vf), "-t", f"{d:.3f}",
        "-r", "30", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-an", str(out))


def main(prep, base, narr, out):
    prep, base, narr, out = Path(prep), Path(base), Path(narr), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    man = json.loads((prep / "manifest.json").read_text())
    spec = yaml.safe_load((HERE / "episode.yaml").read_text(encoding="utf-8"))
    sb = {b["id"]: b for b in spec["beats"]}
    CFG = yaml.safe_load((ROOT / "config" / "channel.yaml").read_text(encoding="utf-8"))
    for key, ids in SHORTS.items():
        w = out / key; w.mkdir(exist_ok=True)
        parts, beats, starts, t = [], [], {}, 0.0
        for i in ids:
            pad = float(sb[i].get("pad", 0.3))
            full = w / f"{i}.wav"
            run("ffmpeg", "-y", "-loglevel", "error", "-i", narr / f"{i}.wav", "-af", f"apad=pad_dur={pad}", "-ar", "24000", "-ac", "1", full)
            d = dur(full)
            beats.append({"id": i, "say": sb[i]["say"], "dur": d, "pad": pad})
            starts[i] = t; t += d; parts.append(full)
        total = t
        (w / "l.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", w / "l.txt", "-c", "copy", w / "narr.wav")
        vids = []
        for i, b in zip(ids, beats):
            p = PIC[i]; v = w / f"{i}.mp4"
            if p[0] == "split":
                top, bot = w / f"{i}_t.mp4", w / f"{i}_b.mp4"
                cut(base, man, p[1][0], p[1][1], b["dur"], top, crop=0.5, size=(W, H // 2))
                cut(base, man, p[2][0], p[2][1], b["dur"], bot, crop=0.5, size=(W, H // 2))
                run("ffmpeg", "-y", "-loglevel", "error", "-i", top, "-i", bot, "-filter_complex", "vstack", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", v)
            else:
                cut(base, man, p[0], p[1], b["dur"], v, crop=p[2], size=(W, H))
            vids.append(v)
        (w / "v.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in vids))
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", w / "v.txt", "-c", "copy", w / "pic.mp4")
        try:
            words = captions.whisper_words(w / "narr.wav", CFG["captions"]["whisper_model"])
        except Exception as e:  # noqa: BLE001
            print("whisper failed:", e)
            words = captions.proportional_words(beats)
        lines = captions.group(words, 3)
        ass, srt = w / "c.ass", out / f"l001-short-{key}.srt"
        captions.write_ass(lines, ass, W, H); captions.write_srt(lines, srt)
        vf = [f"ass={ass}:fontsdir=/usr/share/fonts"]
        for a, bb, text, col, row in LABELS.get(key, []):
            t0 = starts[a]; t1 = starts[bb] + next(x["dur"] for x in beats if x["id"] == bb)
            y = 40 if row == 0 else H // 2 + 40
            vf.append(f"drawtext=fontfile={FONT}:text='{text}':fontsize=52:fontcolor=white:box=1:boxcolor={col}@0.92:boxborderw=22:x=(w-text_w)/2:y={y}:enable='between(t,{t0:.2f},{t1:.2f})'")
        cuts = [starts[i] for i in ids[1:]]
        bus, cues, credits = sfx.build({"beats": [{"id": i} for i in ids]}, beats, starts, cuts, words, total, w, salt=31 if key == "a" else 47)
        final = out / f"l001-short-{key}.mp4"
        run("ffmpeg", "-y", "-loglevel", "error", "-i", w / "pic.mp4", "-i", w / "narr.wav", "-i", bus, "-filter_complex",
            f"[0:v]{','.join(vf)}[v];[1:a]aresample=48000,asplit=2[nar][key];[2:a]aresample=48000[fx];"
            "[fx][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=250[fxd];[nar][fxd]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
            "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", final)
        meta = spec["shorts"][key]
        fx = sfx.credit_lines(credits)
        (out / f"l001-short-{key}.txt").write_text(f"{meta['title']}\n\n{meta['description']}\n\n{meta['hashtags']}\n" + (("\nSound effects:\n" + "\n".join(fx) + "\n") if fx else ""), encoding="utf-8")
        print("DONE", final, round(dur(final), 1), "s")


if __name__ == "__main__":
    main(*sys.argv[1:5])
