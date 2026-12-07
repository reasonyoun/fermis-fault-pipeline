"""Assemble s002: per-beat paper shots (15 fps, shown on twos) + fiber shot + narration + boxed captions + synth SFX.
python3 build.py <shots_dir> <fiber_frames_dir> <narration.wav> <words.json> <out.mp4>"""
import json, subprocess, sys, os, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SH, FIB, NAR, WORDS, OUT = sys.argv[1:6]
spec = yaml.safe_load(open(os.path.join(HERE, "episode.yaml")))
TMP = tempfile.mkdtemp()
W, H = 1080, 1920


def run(*a):
    subprocess.run(list(map(str, a)), check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


# beat durations = per-beat narration (+pad), as measured when the narration was made
BEAT = {"record": 6.31, "tap": 7.40, "glass": 4.82, "bounce": 9.25, "race": 6.61, "blink": 3.04,
        "datacenter": 5.07, "twist": 6.03, "ending": 6.81}
FIBER_PART = 5.07          # "Why doesn't ... bounces back in." then the pool for "Like looking up..."
order = [("record", "record", BEAT["record"]), ("tap", "tap", BEAT["tap"]), ("glass", "glass", BEAT["glass"]),
         ("fiber", None, FIBER_PART), ("pool", "pool", BEAT["bounce"] - FIBER_PART), ("race", "race", BEAT["race"]),
         ("blink", "blink", BEAT["blink"]), ("datacenter", "datacenter", BEAT["datacenter"]),
         ("twist", "twist", BEAT["twist"]), ("ending", "ending", BEAT["ending"])]
clips, cuts, t = [], [], 0.0
for name, shot, d in order:
    c = f"{TMP}/{name}.mp4"
    if shot:
        src = ["-framerate", "15", "-i", f"{SH}/{shot}/f_%04d.png"]
        vf = f"fps=30,scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=3"
    else:
        n = len([f for f in os.listdir(FIB) if f.endswith(".png")])
        src = ["-framerate", str(n / d), "-i", f"{FIB}/f_%04d.png"]
        vf = f"fps=30,scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=1"
    run("ffmpeg", "-y", "-loglevel", "error", *src, "-vf", vf, "-t", f"{d:.3f}", "-c:v", "libx264", "-crf", "16",
        "-pix_fmt", "yuv420p", "-r", "30", c)
    clips.append(c); cuts.append(t); t += d
lst = f"{TMP}/l.txt"; open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
video = f"{TMP}/video.mp4"
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)

# ---- captions: 3-word boxed lines, current word in yellow
words = json.load(open(WORDS))
def ts(x):
    h, r = divmod(max(0, x), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
lines, cur = [], []
for w_ in words:
    cur.append(w_)
    if len(cur) >= 3 or w_["w"][-1] in ".?!,:":
        lines.append(cur); cur = []
if cur:
    lines.append(cur)
ev = []
for i, l in enumerate(lines):
    end = lines[i + 1][0]["s"] if i + 1 < len(lines) else t
    ws = [x["w"].upper() for x in l]
    for j, w_ in enumerate(l):
        s0 = l[0]["s"] if j == 0 else w_["s"]; e0 = l[j + 1]["s"] if j + 1 < len(l) else end
        txt = " ".join(("{\\c&H0033D6FF&}" + x + "{\\c&H00FFFFFF&}") if k == j else x for k, x in enumerate(ws))
        pop = "{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
        ev.append(f"Dialogue: 0,{ts(s0)},{ts(e0)},Box,,0,0,0,,{pop}{txt}")
ass = f"{TMP}/cap.ass"
open(ass, "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Inter Black,74,&H00FFFFFF,&H00FFFFFF,&H00E0A53A,&H00000000,-1,0,0,0,100,100,1,0,3,18,0,2,70,70,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
srt = OUT.replace(".mp4", ".srt")
with open(srt, "w") as f:
    for i, l in enumerate(lines, 1):
        e = lines[i][0]["s"] if i < len(lines) else t
        fmt = lambda x: f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int((x%1)*1000):03d}"  # noqa: E731
        f.write(f"{i}\n{fmt(l[0]['s'])} --> {fmt(e)}\n{' '.join(x['w'] for x in l)}\n\n")

# ---- SFX: all synthesised here with ffmpeg (no third-party sound files, no licensing)
SFXDIR = os.path.join("/mnt/project-files/pipeline/s002-buy-button-light/sfx")   # earshot-generated (MIT, commercial use OK)
vol = {"whoosh": 0.28, "pop": 0.30, "tap": 0.45, "zap": 0.22, "ding": 0.30}
for k, v in vol.items():
    run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{SFXDIR}/{k}.wav", "-af", f"volume={v},highpass=f=300,lowpass=f=5000", "-ar", "24000", "-ac", "1", f"{TMP}/{k}.wav")
st = {name: c for (name, _, _), c in zip(order, cuts)}
events = [("whoosh", c - 0.2) for c in cuts[1:]]
F = 1 / 15
events += [("pop", st["record"] + 38 * F), ("pop", st["record"] + 76 * F), ("tap", st["tap"] + 52 * F),
           ("pop", st["tap"] + 62 * F), ("pop", st["glass"] + 50 * F), ("pop", st["pool"] + 44 * F),
           ("pop", st["race"] + 42 * F), ("zap", st["race"] + 64 * F), ("pop", st["race"] + 68 * F)]
events += [("zap", st["blink"] + (6 + i * 3) * F) for i in range(0, 10, 3)]
events += [("ding", st["datacenter"] + 42 * F), ("pop", st["twist"] + 20 * F), ("pop", st["twist"] + 44 * F),
           ("pop", st["ending"] + 80 * F)]
inputs, fc = ["-i", NAR], []
for i, (k, at) in enumerate(events, start=1):
    inputs += ["-i", f"{TMP}/{k}.wav"]
    fc.append(f"[{i}:a]adelay={int(max(0, at) * 1000)}:all=1[s{i}]")
fc.append("[0:a]" + "".join(f"[s{i}]" for i in range(1, len(events) + 1)) +
          f"amix=inputs={len(events) + 1}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
audio = f"{TMP}/audio.wav"
run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", audio)
run("ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-vf", f"ass={ass}:fontsdir=/usr/share/fonts",
    "-map", "0:v", "-map", "1:a", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", OUT)
print("DONE", OUT, round(dur(OUT), 2))
