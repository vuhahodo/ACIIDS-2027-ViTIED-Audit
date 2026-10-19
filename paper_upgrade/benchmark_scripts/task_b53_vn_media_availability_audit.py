#!/usr/bin/env python3
"""Read-only TikTok media availability audit; no video bytes are downloaded."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from yt_dlp import YoutubeDL


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
SEED = 20261019
N_CREATORS = 30


def main() -> None:
    a = pd.read_csv(ROOT / "data" / "training_data.csv",
                    usecols=["vid_id", "user_name", "vid_url"])
    b = pd.read_csv(ROOT / "data" / "streaming_data.csv",
                    usecols=["vid_id", "user_name", "vid_url"])
    full = pd.concat([a, b], ignore_index=True).drop_duplicates("vid_id")
    assert len(full) == 7046 and full.vid_url.notna().all()
    creators = np.sort(full.user_name.dropna().unique())
    selected = np.random.default_rng(SEED).choice(creators, size=N_CREATORS, replace=False)
    sample = full[full.user_name.isin(selected)].sort_values("vid_id").drop_duplicates("user_name")
    records = []
    opts = {"skip_download": True, "quiet": True, "no_warnings": True,
            "socket_timeout": 15, "retries": 1, "extractor_retries": 1,
            "noplaylist": True}
    with YoutubeDL(opts) as ydl:
        for i, row in enumerate(sample.itertuples(index=False), 1):
            record = {"vid_id": str(row.vid_id), "creator": str(row.user_name),
                      "url": str(row.vid_url)}
            try:
                info = ydl.extract_info(row.vid_url, download=False)
                record.update({"status": "metadata_available",
                               "extracted_id": str(info.get("id")),
                               "duration_seconds": info.get("duration"),
                               "format_count": len(info.get("formats") or [])})
            except Exception as exc:
                record.update({"status": "metadata_unavailable",
                               "error_class": type(exc).__name__})
            records.append(record)
            print(f"checked {i}/{len(sample)}: {record['status']}", flush=True)
    frame = pd.DataFrame(records)
    frame.to_csv(OUT / "vn_media_availability_sample.csv", index=False)
    summary = {"sampled_creators": len(sample),
               "metadata_available": int(frame.status.eq("metadata_available").sum()),
               "metadata_unavailable": int(frame.status.eq("metadata_unavailable").sum()),
               "media_downloaded": False,
               "interpretation": "Metadata access on sampled URLs does not establish rights, complete-media availability, or availability of all 7046 videos."}
    (OUT / "vn_media_availability_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
