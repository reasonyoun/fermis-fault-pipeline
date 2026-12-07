"""Final assembly for L001 (runs in Actions).

  python3 -m episodes.l001-phantom-traffic.assemble is awkward, so run:  python3 episodes/l001-phantom-traffic/assemble.py <prep> <clips> <ovl> <out>

video (stitched diorama) + Manim overlays (alpha .mov at their beat start) + boxed word captions
audio = cloned-voice narration + SFX bus ducked under it, loudnorm -14 LUFS.  Nothing is uploaded.
"""
import glob, json, os, re, shutil, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
import ci
from ff import captions, sfx
CFG = yaml.safe_load((ROOT / "config" / "channel.yaml").read_text(encoding="utf-8"))
W, H = 1920, 1080


def run(*a):
    print("+", " ".join(map(str, a))[:300], flush=True)
    subprocess.run(list(map(str, a)), check=True)


def main(prep, clips, ovl, out):
    prep, clips, ovl, out = map(Path, (prep, clips, ovl, out))
    out.mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load((HERE / "episode.yaml").read_text(encoding="utf-8"))
    timing = json.loads((prep / "timing.json").read_text())["beats"]
    man = json.loads((prep / "manifest.json").read_text())
    total = sum(b["dur"] for b in timing)
    starts, t = {}, 0.0
    for b in timing:
        starts[b["id"]] = t; t += b["dur"]
    # 1. picture: stitch chunks -> 1080p30
    base = out / "base.mp4"
    ci.concat(str(clips), str(prep / "manifest.json"), str(base))
    # 2. overlays
    segs = {m.group(1): [x.strip(" \"'") for x in m.group(2).split(",")] for m in re.finditer(r'@seg\("([a-z_0-9]+)",\s*([^)]*)\)', (HERE / "scene.py").read_text())}
    inputs = ["-i", base]; fc = []; last = "0:v"; k = 0
    for name, beats_ in segs.items():
        mov = next(iter(glob.glob(str(ovl / f"**/{name}.mov"), recursive=True)), None)
        if not mov:
            print("no overlay for", name); continue
        k += 1
        inputs += ["-itsoffset", f"{starts[beats_[0]]:.3f}", "-i", mov]
        fc.append(f"[{last}][{k}:v]overlay=eof_action=pass:format=auto[o{k}]"); last = f"o{k}"
    # 3. captions (Whisper on the final narration)
    narr = prep / "narration.wav"
    try:
        words = captions.whisper_words(narr, CFG["captions"]["whisper_model"])
    except Exception as e:   # noqa: BLE001
        print("whisper failed, proportional timing:", e)
        words = captions.proportional_words([{"say": b["say"], "dur": b["dur"], "pad": b.get("pad", 0) + b.get("lead", 0)} for b in timing])
    lines = captions.group(words, 4)
    ass, srt = out / "captions.ass", out / "l001-phantom-traffic.srt"
    captions.write_ass(lines, ass, W, H); captions.write_srt(lines, srt)
    fc.append(f"[{last}]ass={ass.as_posix()}:fontsdir=/usr/share/fonts,format=yuv420p[v]")
    # 4. audio: narration + sfx (whoosh at cuts, pop on numbers), ducked
    cuts = [s["start"] for s in man["shots"][1:]]
    bus, cues, credits = sfx.build(spec, timing, starts, cuts, words, total, out, salt=17)
    inputs += ["-i", narr, "-i", bus]
    ni, si = k + 1, k + 2
    fc.append(f"[{ni}:a]aresample=48000,asplit=2[nar][key];[{si}:a]aresample=48000[fx];"
              f"[fx][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=250[fxd];[nar][fxd]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    final = out / "l001-phantom-traffic.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-b:v", "1500k", "-maxrate", "2400k", "-bufsize", "4800k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(final))
    src = "\n".join(f"- {s['title']}: {s['url']}" for s in spec.get("sources", []))
    fx = sfx.credit_lines(credits)
    (out / "description.txt").write_text(f"{spec['title']}\n\n{spec['description'].strip()}\n\nSources:\n{src}" + (("\n\nSound effects:\n" + "\n".join(fx)) if fx else "") + "\n", encoding="utf-8")
    print("DONE", final, round(ci.dur(str(final)), 2), "s", round(final.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main(*sys.argv[1:5])
