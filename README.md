# Fermi's Fault — production pipeline

Runs on GitHub Actions. Nothing here uploads to YouTube; every video waits for human approval.

| Stage | Code | Runs |
|---|---|---|
| Topic discovery (YouTube autocomplete, Reddit, Google Trends → demand − competition score, dedup) | `ff/discover.py` | daily 06:00 KST (`discover.yml`) |
| 7-day Shorts draft (1/day for now; consecutive days differ in field + format) | `ff/schedule.py` → `topics/schedule.md` | after discovery |
| Script + fact-check | `episodes/<id>/episode.yaml` (beats, sources ≥3, facts list) | written in the Claude thread; API mode later if approved |
| Narration (swappable voice) | `ff/tts.py` — `config/channel.yaml → tts.provider` | on render |
| Animated diagrams | `episodes/<id>/scene.py` (Manim, one-off per episode) + `ff/kit.py` | on render |
| Captions | `ff/captions.py` (Whisper word timing → burned ASS + SRT track) | on render |
| Mux / loudness / optional BGM | `ff/produce.py` (ffmpeg, −14 LUFS) | on render → Actions artifact |

**Cost policy (HQ decision 2026-12-07):** Claude API key and Google TTS billing are on hold. The pipeline runs on free tools only: scripts written in the Claude thread, Kokoro/Piper narration, Manim/Blender/Whisper/ffmpeg on free Actions minutes.

Script & screen rules: [docs/STYLE.md](docs/STYLE.md). Policy gate: `python -m ff.policy episodes/<id>` (runs automatically before every render).

Local test: `python -m ff.produce episodes/s001-paper-fold --tts espeak --draft`

Secrets (all optional, add only after approval): `YOUTUBE_API_KEY`, `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, `ANTHROPIC_API_KEY`.
To switch to the cloned voice: set `tts.provider: elevenlabs` and `tts.elevenlabs.voice_id`.
