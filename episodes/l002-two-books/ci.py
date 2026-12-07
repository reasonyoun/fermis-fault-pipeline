"""CI helpers for the L001 long-form pipeline.

  python3 ci.py prep <audio_dir|estimate> <out_dir>   timing.json, narration.wav, manifest.json, chunks.json
  python3 ci.py concat <clips_dir> <manifest.json> <out.mp4>   stitch rendered chunks into one 1080p/30 fps video
"""
import json, os, subprocess, sys, glob, re
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as PLAN

CHUNK = int(os.environ.get("FF_CHUNK", "240"))


def run(*a):
    subprocess.run(list(map(str, a)), check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout)


def prep(src, out):
    os.makedirs(out, exist_ok=True)
    spec = yaml.safe_load(open(os.path.join(HERE, "episode.yaml"), encoding="utf-8"))
    beats = []
    if src == "estimate":
        timing = os.path.join(out, "timing_estimate.json")
        man = PLAN.build("estimate")
        json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    else:
        parts = []
        for b in spec["beats"]:
            wav = os.path.join(src, f"{b['id']}.wav")
            lead, pad = float(b.get("lead", 0.0)), float(b.get("pad", 0.25))
            padded = os.path.join(out, f"{b['id']}.full.wav")
            run("ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af",
                f"adelay={int(lead * 1000)}:all=1,apad=pad_dur={pad}", "-ar", "24000", "-ac", "1", padded)
            beats.append({"id": b["id"], "say": b["say"].strip(), "dur": dur(padded), "pad": pad, "lead": lead})
            parts.append(padded)
        lst = os.path.join(out, "concat.txt")
        open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(out, "narration.wav"))
        json.dump({"beats": beats}, open(os.path.join(out, "timing.json"), "w"), indent=1)
        man = PLAN.build(os.path.join(out, "timing.json"))
        json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    chunks = []
    only = [s for s in os.environ.get("FF_ONLY", "").split(",") if s]
    for s in man["shots"]:
        if only and s["name"] not in only:
            continue
        n = s["frames"]; a = 1
        k = max(1, round(n / CHUNK)); size = -(-n // k)
        while a <= n:
            b = min(n, a + size - 1)
            chunks.append(dict(shot=s["name"], a=a, b=b, n=n))
            a = b + 1
    json.dump(chunks, open(os.path.join(out, "chunks.json"), "w"))
    print("shots", len(man["shots"]), "chunks", len(chunks), "total", man["total"], "s")


def concat(clips, manifest, out):
    man = json.load(open(manifest))
    W, H = 1920, 1080
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "_tmp"); os.makedirs(tmp, exist_ok=True)
    segs = []
    for s in man["shots"]:
        files = sorted(glob.glob(os.path.join(clips, f"{s['name']}__*.mp4")), key=lambda p: int(re.search(r"__(\d+)-", p).group(1)))
        if not files:
            print("MISSING", s["name"]); continue
        lst = os.path.join(tmp, s["name"] + ".txt")
        open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
        seg = os.path.join(tmp, s["name"] + ".mp4")
        d = s["end"] - s["start"]
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
            f"fps=30,scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2", "-t", f"{d:.3f}",
            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "30", seg)
        segs.append(seg)
    lst = os.path.join(tmp, "all.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in segs))
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    print("video", out, round(dur(out), 2), "s")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2], sys.argv[3])
    elif cmd == "concat":
        concat(sys.argv[2], sys.argv[3], sys.argv[4])
