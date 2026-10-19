#!/usr/bin/env python3
"""Audit the publisher's sampled ShortVideo ZIP before any model fitting.

The Dropbox sample includes an interaction CSV and a tiny media subset. This
script never assumes that media filenames map to CSV pid values. Exact repeated
interaction records are counted and removed for cohort support estimates.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "sampled_dataset.zip"
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
FIELDS = ["user_id", "pid", "author_id", "exposed_time", "watch_time",
          "duration", "cvm_like", "click", "category_id", "root_id"]
IDENTITY = ["user_id", "pid", "author_id", "exposed_time", "watch_time",
            "duration", "cvm_like", "click"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE) as archive:
        members = archive.namelist()
        csv_names = [name for name in members if name.lower().endswith(".csv")
                     and ("interaction" in name.lower() or "interaciton" in name.lower())]
        if len(csv_names) != 1:
            raise ValueError(f"Expected one interaction CSV, found {csv_names}")
        media = {Path(name).stem for name in members if name.lower().endswith(".mp4")}
        asr = {Path(name).stem for name in members if name.startswith("asr_en/")
               and name.lower().endswith(".txt")}
        visual = {Path(name).stem for name in members if name.lower().endswith(".npy")}
        raw_rows = 0
        blocks = []
        with archive.open(csv_names[0]) as stream:
            for chunk in pd.read_csv(stream, usecols=FIELDS, chunksize=150_000):
                raw_rows += len(chunk)
                blocks.append(chunk.drop_duplicates(subset=IDENTITY))
                if raw_rows % 1_500_000 < 150_000:
                    print(f"read {raw_rows:,} raw CSV rows", flush=True)
    interactions = pd.concat(blocks, ignore_index=True).drop_duplicates(subset=IDENTITY)
    if interactions["pid"].isna().any() or interactions["author_id"].isna().any():
        raise ValueError("Missing video or author identifiers")
    author_count = interactions.groupby("pid")["author_id"].nunique()
    if author_count.gt(1).any():
        raise ValueError(f"{author_count.gt(1).sum()} videos have conflicting authors")

    interactions["effective_view_3s"] = interactions.watch_time.gt(3).astype(int)
    interactions["watch_fraction_capped"] = np.minimum(
        interactions.watch_time / interactions.duration.clip(lower=1), 1.0)
    grouped = interactions.groupby("pid", sort=False).agg(
        author_id=("author_id", "first"), n_exposures=("pid", "size"),
        n_unique_users=("user_id", "nunique"),
        first_exposed_time=("exposed_time", "min"),
        last_exposed_time=("exposed_time", "max"),
        duration=("duration", "first"), category_id=("category_id", "first"),
        root_id=("root_id", "first"),
        effective_views=("effective_view_3s", "sum"),
        watch_fraction_sum=("watch_fraction_capped", "sum"),
        likes=("cvm_like", "sum"), clicks=("click", "sum"),
    ).reset_index()
    grouped["effective_view_rate_beta11"] = (grouped.effective_views + 1) / (grouped.n_exposures + 2)
    grouped["mean_capped_watch_fraction"] = grouped.watch_fraction_sum / grouped.n_exposures
    grouped["has_media"] = grouped.pid.astype(str).isin(media)
    grouped["has_asr_en"] = grouped.pid.astype(str).isin(asr)
    grouped["has_visual_feature"] = grouped.pid.astype(str).isin(visual)
    grouped["eligible_20"] = grouped.n_exposures.ge(20)
    grouped["eligible_50"] = grouped.n_exposures.ge(50)
    grouped.to_csv(OUT / "video_cohort.csv", index=False)

    summary = {
        "source": "https://github.com/tsinghua-fib-lab/ShortVideo_dataset (official tiny Dropbox sample)",
        "archive_bytes": ARCHIVE.stat().st_size,
        "archive_sha256_local_fingerprint": sha256(ARCHIVE),
        "raw_csv_rows": raw_rows,
        "unique_interactions_by_selected_identity": len(interactions),
        "repeated_rows_removed": raw_rows - len(interactions),
        "unique_videos": len(grouped),
        "unique_authors": int(grouped.author_id.nunique()),
        "videos_at_least_20_exposures": int(grouped.eligible_20.sum()),
        "videos_at_least_50_exposures": int(grouped.eligible_50.sum()),
        "median_exposures_per_video": float(grouped.n_exposures.median()),
        "media_files_in_archive": len(media),
        "asr_en_files_in_archive": len(asr),
        "visual_feature_files_in_archive": len(visual),
        "videos_with_matching_media_pid": int(grouped.has_media.sum()),
        "videos_with_matching_asr_pid": int(grouped.has_asr_en.sum()),
        "videos_with_matching_visual_pid": int(grouped.has_visual_feature.sum()),
        "media_stems_first_20": sorted(media)[:20],
        "csv_video_ids_first_20": [str(x) for x in grouped.pid.head(20)],
    }
    for threshold in (1, 20, 50):
        frame = grouped[grouped.n_exposures.ge(threshold)]
        sizes = frame.groupby("author_id").size()
        summary[f"authors_with_2_videos_at_{threshold}_exposures"] = int(sizes.ge(2).sum())
        summary[f"videos_in_multi_author_groups_at_{threshold}_exposures"] = int(sizes[sizes.ge(2)].sum())
        summary[f"authors_with_5_videos_at_{threshold}_exposures"] = int(sizes.ge(5).sum())
    (OUT / "support.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
