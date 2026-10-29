"""Cat 5 giay dau (hook) cua 7,046 video trong hook_labels.csv de human review.

Doc : videos\\<category>\\<video_id>.mp4 (chi doc)
Ghi : 3_hook_verification/hook_videos/<category>/<video_id>.mp4
      3_hook_verification/hook_videos/manifest.csv

Luu y: vid_id cua split `streaming` trong hook_labels.csv bi sai do float64,
nen ID that duoc khoi phuc tu vid_url trong snapshot/streaming_data.csv.
Co the chay lai: file da co se duoc bo qua (tru khi dung --overwrite).
"""

import argparse
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# Bien global: thu muc chua file mp4, doc tu config.json (co the ghi de bang bien moi truong VIDEOS_DIR)
VIDEOS_DIR = Path(os.environ.get("VIDEOS_DIR") or json.loads((ROOT / "config.json").read_text(encoding="utf-8"))["VIDEOS_DIR"])
OUT_DIR = HERE / "hook_videos"
HOOK_SECONDS = 5.0
MAX_HEIGHT = 720
SKIP_DIRS = {"metadata", "_cache"}


def build_index():
    labels = pd.read_csv(ROOT / "1_hook_seedance" / "results" / "outputs" / "hook_labels.csv", dtype=str)
    stream = pd.read_csv(ROOT / "1_hook_seedance" / "snapshot" / "streaming_data.csv", dtype=str, usecols=["vid_url"])
    stream["id"] = stream["vid_url"].str.rstrip("/").str.split("/").str[-1]
    stream["k"] = stream["id"].map(lambda x: int(float(x)))
    fix = stream.drop_duplicates("k").set_index("k")["id"]

    def true_id(row):
        if row["split"] == "streaming":
            return fix.get(int(float(row["vid_id"])))
        return row["vid_id"]

    labels["video_id"] = labels.apply(true_id, axis=1)
    where = {p.stem: p.parent.name for p in VIDEOS_DIR.glob("*/*.mp4") if p.parent.name not in SKIP_DIRS}
    labels["category"] = labels["video_id"].map(where)
    return labels


def probe_duration(path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    try:
        return round(float(res.stdout.strip()), 2)
    except ValueError:
        return None


def cut(row, overwrite):
    vid, cat = row["video_id"], row["category"]
    rec = {"video_id": vid, "hook_labels_vid_id": row["vid_id"], "split": row["split"],
           "category": cat, "hook_primary": row["hook_primary"], "clip_path": "",
           "clip_seconds": None, "status": "", "note": ""}
    if not isinstance(vid, str) or not isinstance(cat, str):
        rec["status"], rec["note"] = "missing_source", "khong tim thay mp4"
        return rec
    src = VIDEOS_DIR / cat / f"{vid}.mp4"
    dst = OUT_DIR / cat / f"{vid}.mp4"
    rec["clip_path"] = str(dst.relative_to(HERE))
    if dst.is_file() and not overwrite:
        rec["status"] = "exists"
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(".part.mp4")
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
               "-t", f"{HOOK_SECONDS:g}", "-map", "0:v:0", "-map", "0:a:0?",
               "-vf", f"scale=-2:min({MAX_HEIGHT}\\,ih)",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(tmp)]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not tmp.is_file():
            tmp.unlink(missing_ok=True)
            rec["status"], rec["note"] = "ffmpeg_failed", res.stderr.strip()[:200]
            return rec
        tmp.replace(dst)
        rec["status"] = "cut"
    rec["clip_seconds"] = probe_duration(dst)
    if rec["clip_seconds"] is not None and rec["clip_seconds"] < HOOK_SECONDS - 0.2:
        rec["note"] = "video ngan hon 5s"
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    idx = build_index()
    rows = idx.to_dict("records")
    if args.limit:
        rows = rows[: args.limit]
    OUT_DIR.mkdir(exist_ok=True)
    with ThreadPoolExecutor(args.workers) as ex:
        recs = []
        for i, rec in enumerate(ex.map(lambda r: cut(r, args.overwrite), rows), 1):
            recs.append(rec)
            if i % 200 == 0:
                print(f"{i}/{len(rows)}", flush=True)

    manifest = OUT_DIR / ("manifest.csv" if not args.limit else "manifest_limit.csv")
    with manifest.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0]))
        w.writeheader()
        w.writerows(recs)
    print(pd.Series([r["status"] for r in recs]).value_counts().to_string())
    print("manifest:", manifest)


if __name__ == "__main__":
    sys.exit(main())
