"""Upload one finished video file (any build output) to YouTube. Run by .github/workflows/upload-approved.yml
only after the owner approved it in the project thread.

    python -m ff.upload_file --mp4 X.mp4 --title T --desc-file d.txt [--thumb t.png] [--short] [--privacy private] [--key l004-long]

Writes uploads/<key>.json (video id); if it exists the upload is skipped (no duplicates).
Auth: env YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN (Actions secrets, never committed).
Note: a Google API project that has not passed the YouTube API audit gets every upload locked to private -> publish in Studio.
"""
import argparse, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from ff.upload import access_token, upload_video, set_thumbnail

ap = argparse.ArgumentParser()
ap.add_argument("--mp4", required=True); ap.add_argument("--title", required=True)
ap.add_argument("--desc-file", required=True); ap.add_argument("--thumb", default="")
ap.add_argument("--short", action="store_true"); ap.add_argument("--key", required=True)
ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
ap.add_argument("--tags", default=""); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
rec = Path("uploads") / f"{a.key}.json"
if rec.exists():
    print("already uploaded:", rec.read_text()); sys.exit(0)
desc = Path(a.desc_file).read_text(encoding="utf-8").strip()
if a.short and "#shorts" not in desc.lower():
    desc += "\n\n#Shorts"
meta = {"snippet": {"title": a.title[:100], "description": desc[:4900],
                    "tags": [t.strip() for t in a.tags.split(",") if t.strip()][:15], "categoryId": "27",
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True, "embeddable": True, "publicStatsViewable": True}}
mp4 = Path(a.mp4)
if a.dry_run:
    print(json.dumps(meta, indent=2, ensure_ascii=False)); print("video:", mp4, mp4.exists()); sys.exit(0)
tok = access_token()
vid = upload_video(tok, mp4, meta)
tmsg = set_thumbnail(tok, vid, Path(a.thumb)) if a.thumb and Path(a.thumb).exists() else "none"
info = {"video_id": vid, "url": (f"https://youtube.com/shorts/{vid}" if a.short else f"https://youtu.be/{vid}"),
        "privacy": a.privacy, "thumbnail": tmsg, "uploaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
rec.parent.mkdir(exist_ok=True); rec.write_text(json.dumps(info, indent=2), encoding="utf-8")
print(json.dumps(info))
