"""Build the two vertical Shorts (A, B) from the clean diorama picture + new narration (runs in Actions).

  python3 episodes/l002-shorts/shorts.py <prep_dir> <base.mp4> <narr_dir> <out_dir>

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
    "a_hook": ("harbor_a", 0.0, -1), "a_1": ("harbor_a", 3.0, -1), "a_2": ("harbor_b", 0.0, -1), "a_3": ("harbor_b", 12.0, -1),
    "a_end": ("harbor_b", 24.0, -1), "a_mia": ("harbor_b", 26.0, -1), "a_leo": ("end", 6.0, -1),
    "b_hook": ("side", 0.0, -1), "b_1": ("bench", 16.0, 0.72), "b_2": ("side", 14.0, -1), "b_3": ("closer", 4.0, -1),
    "b_end": ("end", 0.0, -1), "b_leo": ("weird", 0.0, -1),
}
SHORTS = {"a": ["a_hook", "a_1", "a_2", "a_3", "a_end", "a_mia", "a_leo"], "b": ["b_hook", "b_1", "b_2", "b_3", "b_end", "b_leo"]}
LABELS = {"a": [("a_3", "a_3", "1 wrap ×7  ·  2 wraps ×43  ·  3 wraps ×286", "0x2A3F8F", 0)],
          "b": [("b_3", "b_3", "100 sheets:  ×10  →  ×146  (our estimate)", "0xD9453F", 0)]}
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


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
    pad = f"tpad=stop_mode=clone:stop_duration={max(0.0, d - avail) + 0.1:.2f}"
    if crop is not None and crop < 0:       # fit: whole 16:9 picture in the middle, blurred copy behind
        fc = (f"[0:v]split[a][b];[a]scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]},boxblur=40:8[bg];"
              f"[b]scale={size[0]}:-2:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{pad}[o]")
        extra = ["-filter_complex", fc, "-map", "[o]"]
    else:
        vf = []
        if crop is not None:
            vf.append(f"crop=ih*{size[0]}/{size[1]}:ih:(iw-ih*{size[0]}/{size[1]})*{crop}:0")
        vf += [f"scale={size[0]}:{size[1]}:flags=lanczos", pad]
        extra = ["-vf", ",".join(vf)]
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{st:.3f}", "-t", f"{avail:.3f}", "-i", base, *extra, "-t", f"{d:.3f}",
        "-r", "30", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-an", str(out))


def main(prep, base, narr, out, stage="mix"):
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
        words = []
        for i, b in zip(ids, beats):
            try:
                heard = captions.whisper_words_np(w / f"{i}.wav", CFG["captions"]["whisper_model"], starts[i])
                words += captions.align_script(b["say"], heard, starts[i], starts[i] + b["dur"] - b["pad"])
            except Exception as e:  # noqa: BLE001
                print("whisper failed", i, e)
                pw = captions.proportional_words([{"say": b["say"], "dur": b["dur"], "pad": b["pad"]}])
                words += [dict(x, s=x["s"] + starts[i], e=x["e"] + starts[i]) for x in pw]
        lines = captions.group(words, 3)
        (w / "lines.json").write_text(json.dumps(lines), encoding="utf-8")
        if stage == "lines":
            continue
        ass, srt = w / "c.ass", out / f"l002-short-{key}.srt"
        captions.write_ass(lines, ass, W, H); captions.write_srt(lines, srt)
        hf = w / "captions_hf.webm"
        vf = ["eq=contrast=1.1:saturation=1.25"] + ([] if hf.exists() else [f"ass={ass}:fontsdir=/usr/share/fonts"])
        for a, bb, text, col, row in LABELS.get(key, []):
            t0 = starts[a]; t1 = starts[bb] + next(x["dur"] for x in beats if x["id"] == bb)
            y = 560 if row == 0 else H // 2 + 40
            vf.append(f"drawtext=fontfile={FONT}:text='{text}':fontsize=40:fontcolor=white:box=1:boxcolor={col}@0.92:boxborderw=22:x=(w-text_w)/2:y={y}:enable='between(t,{t0:.2f},{t1:.2f})'")
        if stage == "lines":
            continue
        cuts = [starts[i] for i in ids[1:]]
        bus, cues, credits = sfx.build({"beats": [{"id": i} for i in ids]}, beats, starts, cuts, words, total, w, salt=31 if key == "a" else 47)
        from ff import bgm
        music = bgm.build([(0.0, total, "playful" if key == "a" else "curious")], total, w / "bgm.wav", seed=11 if key == "a" else 23)
        final = out / f"l002-short-{key}.mp4"
        ins = ["-i", w / "pic.mp4", "-i", w / "narr.wav", "-i", bus, "-i", music]
        vchain = f"[0:v]{','.join(vf)}[b0]"
        if hf.exists():
            ins += ["-c:v", "libvpx-vp9", "-i", hf]
            vchain += ";[b0][4:v]overlay=format=auto:eof_action=pass,format=yuv420p[v]"
        else:
            vchain += ";[b0]format=yuv420p[v]"
        run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex",
            vchain + ";[1:a]aresample=48000,asplit=3[nar][key][key2];[2:a]aresample=48000[fx];[3:a]aresample=48000,aecho=0.7:0.5:70:0.2,loudnorm=I=-27:TP=-3[bg0];"
            "[bg0][key2]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=500[bg];"
            "[fx][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=250[fxd];[nar][fxd][bg]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
            "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", final)
        meta = spec["shorts"][key]
        fx = sfx.credit_lines(credits)
        (out / f"l002-short-{key}.txt").write_text(f"{meta['title']}\n\n{meta['description']}\n\n{meta['hashtags']}\n" + (("\nSound effects:\n" + "\n".join(fx) + "\n") if fx else ""), encoding="utf-8")
        print("DONE", final, round(dur(final), 1), "s")


if __name__ == "__main__":
    main(*sys.argv[1:6])
