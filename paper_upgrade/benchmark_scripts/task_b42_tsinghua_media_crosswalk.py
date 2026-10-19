#!/usr/bin/env python3
"""Derive and audit a ShortVideo sampled-pid to full-pid media crosswalk.

Both publisher files contain interaction records, but their pid namespaces
differ. A mapping is accepted only when identical non-pid interaction keys
support a unique one-to-one video mapping with consistent author identity.
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "sampled_dataset.zip"
SAMPLED = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "interaction_sampled.csv"
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
FIELDS = ["user_id", "pid", "author_id", "exposed_time", "watch_time",
          "duration", "cvm_like", "click"]
KEY = ["user_id", "author_id", "exposed_time", "watch_time", "duration", "cvm_like", "click"]


def main() -> None:
    sample = pd.read_csv(SAMPLED, usecols=FIELDS).drop_duplicates()
    chunks = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        with archive.open("interaction.csv") as stream:
            for chunk in pd.read_csv(stream, usecols=FIELDS, chunksize=150_000):
                chunks.append(chunk.drop_duplicates())
    full = pd.concat(chunks, ignore_index=True).drop_duplicates()
    # Retain only interaction keys uniquely identifying a pid in each source.
    sample_key_sizes = sample.groupby(KEY, dropna=False).pid.nunique()
    full_key_sizes = full.groupby(KEY, dropna=False).pid.nunique()
    sample_unique = sample_key_sizes[sample_key_sizes.eq(1)].index
    full_unique = full_key_sizes[full_key_sizes.eq(1)].index
    sample = sample.set_index(KEY).loc[sample_unique].reset_index()
    full = full.set_index(KEY).loc[full_unique].reset_index()
    joined = sample.merge(full, on=KEY, suffixes=("_media", "_full"),
                          validate="many_to_many")
    pairs = joined[["pid_media", "pid_full", "author_id"]].drop_duplicates()
    left = pairs.groupby("pid_media").pid_full.nunique()
    right = pairs.groupby("pid_full").pid_media.nunique()
    safe = pairs[pairs.pid_media.isin(left[left.eq(1)].index)
                 & pairs.pid_full.isin(right[right.eq(1)].index)].copy()
    safe = safe.drop_duplicates("pid_media")
    assert safe.pid_media.is_unique and safe.pid_full.is_unique
    support = pd.read_csv(OUT / "video_cohort.csv", usecols=["pid", "author_id", "n_exposures"])
    safe = safe.merge(support, left_on="pid_full", right_on="pid", validate="one_to_one",
                      suffixes=("_mapping", "_cohort"))
    assert safe.author_id_mapping.eq(safe.author_id_cohort).all()
    safe = safe[["pid_media", "pid_full", "author_id_mapping", "n_exposures"]]
    safe.columns = ["pid_media", "pid_full", "author_id", "n_exposures"]
    safe.to_csv(OUT / "validated_media_crosswalk.csv", index=False)
    stats = {"sample_unique_interactions": len(sample),
             "full_unique_interactions": len(full),
             "matching_interaction_rows": len(joined),
             "sample_video_ids": int(pd.read_csv(SAMPLED, usecols=["pid"]).pid.nunique()),
             "crosswalk_videos_one_to_one": len(safe),
             "crosswalk_videos_at_least_20_exposures": int(safe.n_exposures.ge(20).sum()),
             "crosswalk_videos_at_least_50_exposures": int(safe.n_exposures.ge(50).sum()),
             "crosswalk_authors_at_least_20_exposures_two_videos": int(
                 safe[safe.n_exposures.ge(20)].groupby("author_id").size().ge(2).sum()),
             "crosswalk_ambiguous_media_ids": int(left.gt(1).sum()),
             "crosswalk_ambiguous_full_ids": int(right.gt(1).sum())}
    (OUT / "crosswalk_support.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2), flush=True)


if __name__ == "__main__":
    main()
