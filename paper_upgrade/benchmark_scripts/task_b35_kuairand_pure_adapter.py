#!/usr/bin/env python3
"""Build a creator-disjoint, exposure-normalized KuaiRand-Pure audit cohort.

Only randomized impression logs define outcomes. Daily platform aggregate
statistics are deliberately excluded from predictors and labels.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "paper_upgrade" / "external_data" / "KuaiRand-Pure" / "KuaiRand-Pure.tar.gz"
DATA = ROOT / "paper_upgrade" / "external_data" / "KuaiRand-Pure" / "KuaiRand-Pure" / "data"
OUT = ROOT / "paper_upgrade" / "artifacts" / "creator_tail_pilot"
EXPECTED_MD5 = "0820331067a3784d9691136f772b35a7"
SEEDS = (42, 123, 456, 789, 1010)


def main() -> None:
    md5 = hashlib.md5()
    with ARCHIVE.open("rb") as file:
        for block in iter(lambda: file.read(4 * 1024 * 1024), b""):
            md5.update(block)
    assert md5.hexdigest() == EXPECTED_MD5

    video = pd.read_csv(DATA / "video_features_basic_pure.csv")
    logs = pd.read_csv(DATA / "log_random_4_22_to_5_08_pure.csv",
                       usecols=["video_id", "is_rand", "is_click", "is_like", "long_view"])
    assert video.video_id.is_unique and logs.is_rand.eq(1).all()
    grouped = logs.groupby("video_id", sort=False).agg(
        random_exposures=("video_id", "size"), clicks=("is_click", "sum"),
        likes=("is_like", "sum"), long_views=("long_view", "sum"))
    cohort = video.merge(grouped, left_on="video_id", right_index=True, validate="one_to_one")
    assert len(cohort) == len(video) == 7583
    for signal, count in (("like", "likes"), ("long_view", "long_views"), ("click", "clicks")):
        cohort[f"{signal}_rate"] = cohort[count] / cohort.random_exposures
        cohort[f"{signal}_rate_beta11"] = (cohort[count] + 1) / (cohort.random_exposures + 2)
    cohort["eligible_50"] = cohort.random_exposures.ge(50)
    assert cohort.author_id.notna().all()

    manifest = cohort[["video_id", "author_id", "eligible_50"]].copy()
    for seed in SEEDS:
        splitter = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
        train, test = next(splitter.split(cohort, groups=cohort.author_id))
        labels = np.full(len(cohort), "train", dtype=object)
        labels[test] = "test"
        assert not set(cohort.iloc[train].author_id) & set(cohort.iloc[test].author_id)
        manifest[f"split_seed_{seed}"] = labels

    eligible = cohort[cohort.eligible_50]
    group_sizes = eligible.groupby("author_id").size()
    support = {
        "archive_md5": md5.hexdigest(),
        "random_impressions": int(len(logs)),
        "videos": int(len(cohort)),
        "authors": int(cohort.author_id.nunique()),
        "videos_at_least_50_exposures": int(len(eligible)),
        "authors_at_least_50_exposures": int(len(group_sizes)),
        "authors_with_at_least_2_eligible_videos": int(group_sizes.ge(2).sum()),
        "eligible_videos_in_multi_video_authors": int(group_sizes[group_sizes.ge(2)].sum()),
        "authors_with_at_least_5_eligible_videos": int(group_sizes.ge(5).sum()),
        "median_random_exposures_per_video": float(cohort.random_exposures.median()),
        "input_rule": "Only video_features_basic; no video_features_statistic or interaction aggregate inputs.",
        "outcome_rule": "Randomized impression counts only; rates are conditional on observed exposure.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    cohort.to_csv(OUT / "kuairand_pure_video_cohort.csv", index=False)
    manifest.to_csv(OUT / "kuairand_pure_author_split_manifest.csv", index=False)
    (OUT / "kuairand_pure_support.json").write_text(json.dumps(support, indent=2), encoding="utf-8")
    print(json.dumps(support, indent=2))


if __name__ == "__main__":
    main()
