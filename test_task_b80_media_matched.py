#!/usr/bin/env python3
"""
Unit tests for Task B80: Matched-Cohort Supplied-Transcript Extension (Stage S0)
SPEC: paper_upgrade/artifacts/media_matched/SPEC_V3.md
"""

import hashlib
import json
import numpy as np
import pandas as pd
import pytest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b80_media_matched import (
    load_quarantined_package,
    load_public_latest,
    build_matched_cohort,
    compute_outer_splits,
    build_arm_features,
    build_primary_target,
    ART_DIR,
    PKG_PATH,
    BIJECTION_PATH,
    SEEDS
)


def test_package_quarantine():
    """Verify that only the 3 allowed columns are loaded and hook columns are rejected."""
    df_pkg = load_quarantined_package()
    assert list(df_pkg.columns) == ["vid_id", "transcript_full", "data_quality_flag"]
    assert len(df_pkg) == 7046
    assert df_pkg["vid_id"].nunique() == 7046

    # Test rejection if someone attempts to read any forbidden column
    with pytest.raises(AssertionError):
        load_quarantined_package(columns=["vid_id", "transcript_full", "data_quality_flag", "hook"])


def test_matched_cohort_bijection():
    """Verify 1-to-1 match with public latest snapshot and exactly 358 creators."""
    df_matched, df_latest = build_matched_cohort()
    assert len(df_matched) == 7046
    assert df_matched["vid_id_pkg"].nunique() == 7046
    assert df_matched["vid_id_pub"].nunique() == 7046
    assert df_matched["url_id"].nunique() == 7046
    assert df_matched["user_name"].nunique() == 358

    # Verify public bijection consistency
    bijection = pd.read_csv(BIJECTION_PATH, dtype=str)
    assert len(bijection) == 9114
    assert df_matched["vid_id_pkg"].isin(bijection["id"]).all()


def test_splits_zero_creator_overlap():
    """Verify strictly 0.0% creator overlap between train and test across all 5 seeds."""
    df_matched, _ = build_matched_cohort()
    splits = compute_outer_splits(df_matched)
    assert len(splits) == 5

    for seed in SEEDS:
        tr_idx, te_idx = splits[seed]
        tr_creators = set(df_matched.iloc[tr_idx]["user_name"])
        te_creators = set(df_matched.iloc[te_idx]["user_name"])

        overlap = tr_creators.intersection(te_creators)
        assert len(overlap) == 0, f"Creator overlap found in seed {seed}: {overlap}"
        assert len(tr_creators) == 286, f"Seed {seed} expected 286 train creators, got {len(tr_creators)}"
        assert len(te_creators) == 72, f"Seed {seed} expected 72 test creators, got {len(te_creators)}"


def test_arm_feature_shapes_and_quarantine():
    """Verify that all 8 arms have the exact expected feature count and forbidden terms check."""
    # Synthetic mini-split
    n_sample = 20
    df_mock = pd.DataFrame({
        "vid_duration_sec": [30.0, np.nan, 0.0, 45.0] * 5,
        "vid_caption": ["Hello world #fun", "", "Testing caption", np.nan] * 5,
        "vid_hashtags_normalized": ["['fun', 'viral']", "[]", "['dance']", "[]"] * 5,
        "post_hour": [12, 8, 19, 23] * 5,
        "post_day": ["Monday", "Friday", "Sunday", "Wednesday"] * 5,
        "transcript_full": ["Full speech transcription", "", "   ", "Another valid text"] * 5,
        "user_name": [f"user_{i%4}" for i in range(n_sample)]
    })
    df_mock["vid_desc_clean"] = df_mock["vid_caption"].fillna("")

    caption_e5 = np.random.randn(n_sample, 384).astype(np.float32)
    transcript_e5 = np.random.randn(n_sample, 384).astype(np.float32)

    tr_idx = np.arange(16)
    te_idx = np.arange(16, 20)

    arms = build_arm_features(df_mock.iloc[tr_idx], df_mock.iloc[te_idx], caption_e5, transcript_e5, tr_idx, te_idx)

    expected_counts = {
        "A": 7,
        "B": 27,
        "B_E5": 391,
        "A+M": 392,
        "B_E5+M": 776,
        "A+F": 8,
        "B_E5+F": 392,
        "M": 385
    }

    forbidden_terms = ["follower", "like_total", "music", "category", "topic", "creator", "t_exist", "scrape", "hook", "quality"]

    for arm_name, expected_n in expected_counts.items():
        assert arm_name in arms
        X_tr, X_te, cols = arms[arm_name]
        assert X_tr.shape == (16, expected_n), f"{arm_name} train shape mismatch: got {X_tr.shape}, expected (16, {expected_n})"
        assert X_te.shape == (4, expected_n), f"{arm_name} test shape mismatch: got {X_te.shape}, expected (4, {expected_n})"
        assert len(cols) == expected_n

        for col in cols:
            for bad in forbidden_terms:
                assert bad not in col.lower(), f"Forbidden term '{bad}' in {arm_name} column '{col}'"


def test_empty_transcript_handling():
    """Verify that empty and whitespace-only transcripts map to m_nonempty=0."""
    raw_texts = ["Hello world", "", "   ", np.nan, "Valid text"]
    s = pd.Series(raw_texts)
    flag = s.fillna("").astype(str).str.strip().ne("").astype(float).tolist()
    assert flag == [1.0, 0.0, 0.0, 0.0, 1.0]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
