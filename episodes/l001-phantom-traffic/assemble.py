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


def main(prep, clips, ovl, out, stage="mix"):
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
    if not base.exists():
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
    narr = prep / "narration.wav"
    # 3. captions: Whisper word timing per beat (decoded array), mapped onto the true script words
    words = []
    for b in timing:
        full = prep / f"{b['id']}.full.wav"
        t0 = starts[b["id"]]
        try:
            heard = captions.whisper_words_np(full, CFG["captions"]["whisper_model"], t0)
            words += captions.align_script(b["say"], heard, t0 + b.get("lead", 0), t0 + b["dur"] - b.get("pad", 0))
        except Exception as e:   # noqa: BLE001
            print("whisper failed for", b["id"], e)
            words += captions.proportional_words([{"say": b["say"], "dur": b["dur"] - b.get("lead", 0), "pad": b.get("pad", 0)}])[:0] or \
                [dict(w, s=w["s"] + t0 + b.get("lead", 0), e=w["e"] + t0 + b.get("lead", 0)) for w in captions.proportional_words([{"say": b["say"], "dur": b["dur"] - b.get("lead", 0), "pad": b.get("pad", 0)}])]
    lines = captions.group(words, 4)
    (out / "lines.json").write_text(json.dumps(lines), encoding="utf-8")
    srt = out / "l001-phantom-traffic.srt"
    captions.write_srt(lines, srt)
    if stage == "lines":
        return
    hf = out / "captions_hf.webm"
    use_hf = hf.exists()
    if use_hf:
        inputs += ["-c:v", "libvpx-vp9", "-i", hf]; k += 1
        fc.append(f"[{last}]eq=contrast=1.1:saturation=1.25[g];[g][{k}:v]overlay=format=auto:eof_action=pass,format=yuv420p[v]")
        k_hf = k
    else:
        ass = out / "captions.ass"; captions.write_ass(lines, ass, W, H)
        fc.append(f"[{last}]eq=contrast=1.1:saturation=1.25,ass={ass.as_posix()}:fontsdir=/usr/share/fonts,format=yuv420p[v]")
    # 4. audio: narration + sfx (whoosh at cuts, pop on numbers), ducked
    cuts = [s["start"] for s in man["shots"][1:]]
    bus, cues, credits = sfx.build(spec, timing, starts, cuts, words, total, out, salt=17)
    # original BGM (ff/bgm.py): mood per part of the story, ducked hard under the voice
    from ff import bgm
    MOOD = {"hook": "playful", "turn": "playful", "wrong": "curious", "lunch": "playful", "foot": "curious", "model": "curious",
            "back": "curious", "ring": "curious", "react": "playful", "gap": "playful", "absorb": "curious", "end": "warm", "close": "warm"}
    secs = []
    for b in timing:
        m = MOOD.get(re.sub(r"\d+$", "", b["id"]), "curious")
        a = starts[b["id"]]; e = a + b["dur"]
        if secs and secs[-1][2] == m:
            secs[-1] = (secs[-1][0], e, m)
        else:
            secs.append((a, e, m))
    music = bgm.build(secs, total, out / "bgm.wav")
    inputs += ["-i", narr, "-i", bus, "-i", music]
    ni, si, mi = k + 1, k + 2, k + 3
    fc.append(f"[{ni}:a]aresample=48000,asplit=3[nar][key][key2];[{si}:a]aresample=48000[fx];"
              f"[{mi}:a]aresample=48000,aecho=0.7:0.5:70:0.2,loudnorm=I=-27:TP=-3[bg0];"
              f"[bg0][key2]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=500[bg];"
              f"[fx][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=250[fxd];[nar][fxd][bg]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    final = out / "l001-phantom-traffic.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-b:v", "1500k", "-maxrate", "2400k", "-bufsize", "4800k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(final))
    src = "\n".join(f"- {s['title']}: {s['url']}" for s in spec.get("sources", []))
    fx = sfx.credit_lines(credits)
    (out / "description.txt").write_text(f"{spec['title']}\n\n{spec['description'].strip()}\n\nSources:\n{src}" + (("\n\nMusic: original, composed for this channel.\n\nSound effects:\n" + "\n".join(fx)) if fx else "") + "\n", encoding="utf-8")
    print("DONE", final, round(ci.dur(str(final)), 2), "s", round(final.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main(*sys.argv[1:6])
