#!/usr/bin/env python3
"""
Unit tests for Task B101: Recording-State Shift Sensitivity Benchmark (Task G17).
Tests:
  1. Negative test: Shared creator between train and test MUST trigger AssertionError.
  2. Negative test: Test row leakage in SVD fitting MUST trigger AssertionError.
  3. Metric toy tests: hand-computed values for NDCG, Precision, Centered Rho.
  4. Artifact presence and word count limits (RESULTS_G17.md <= 350 words).
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b101_recording_shift import (
    partition_shift_cohort,
    build_shift_features,
    compute_top_k_ndcg,
    compute_top_k_precision,
    compute_centered_rho,
    OUT_DIR
)


def test_negative_shared_creator_assertion():
    """Negative test: calling production partition_shift_cohort with shared creator MUST raise AssertionError."""
    train_creators = {"c1", "c2", "c3"}
    test_creators = {"c3", "c4", "c5"} # 'c3' is shared!

    df_dummy = pd.DataFrame({
        "user_name": ["c1", "c2", "c3", "c4", "c5"],
        "cohort": ["initial"] * 5
    })

    with pytest.raises(AssertionError, match="Creator leakage in partition"):
        partition_shift_cohort(df_dummy, train_creators, test_creators, "initial", "streaming", "cohort")


def test_negative_feature_index_leakage():
    """Negative test: passing overlapping train/test index sets to build_shift_features MUST raise AssertionError."""
    tr_idx = np.array([0, 1, 2])
    te_idx = np.array([2, 3, 4]) # 2 is overlapping!

    df_dummy = pd.DataFrame({
        "vid_duration_sec": [10.0] * 3,
        "post_hour": [1] * 3,
        "post_day": ["Monday"] * 3,
        "vid_desc_clean": ["text"] * 3,
        "vid_hashtags_normalized": ["['tag']"] * 3
    })
    dummy_e5 = np.random.randn(5, 384)

    with pytest.raises(AssertionError, match="LEAKAGE ALERT"):
        build_shift_features(df_dummy, df_dummy, dummy_e5, tr_idx, te_idx)


def test_toy_ndcg_and_precision():
    """Verify NDCG and Precision on a simple toy array."""
    y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    y_perfect = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    y_worst = np.array([10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0])

    # Top-10% is 1 item (k=1)
    ndcg_p = compute_top_k_ndcg(y_true, y_perfect, 0.10)
    p10_p = compute_top_k_precision(y_true, y_perfect, 0.10)
    assert np.isclose(ndcg_p, 1.0, atol=1e-6)
    assert np.isclose(p10_p, 1.0, atol=1e-6)

    ndcg_w = compute_top_k_ndcg(y_true, y_worst, 0.10)
    p10_w = compute_top_k_precision(y_true, y_worst, 0.10)
    assert np.isclose(p10_w, 0.0, atol=1e-6)
    assert ndcg_w < 1.0


def test_toy_centered_rho():
    """Verify creator-centered rho removes creator intercepts."""
    df_toy = pd.DataFrame({
        "user_name": ["c1", "c1", "c1", "c2", "c2", "c2"],
        "y_true": [1.0, 2.0, 3.0, 11.0, 12.0, 13.0],
        # Pred matches within-creator order exactly (+1, +2, +3) but creator baseline is inverted
        "pred": [101.0, 102.0, 103.0, 1.0, 2.0, 3.0]
    })
    c_rho = compute_centered_rho(df_toy, "pred", "y_true")
    assert np.isclose(c_rho, 1.0, atol=1e-6)


def test_artifacts_exist_and_word_count():
    """Verify artifacts exist and word count does not exceed 350 words."""
    if not (OUT_DIR / "shift_metrics.csv").exists():
        pytest.skip("G17 benchmark has not been run yet")

    req_files = [
        OUT_DIR / "DESIGN.md",
        OUT_DIR / "shift_metrics.csv",
        OUT_DIR / "shift_contrasts.csv",
        OUT_DIR / "counts.csv",
        OUT_DIR / "RESULTS_G17.md",
    ]
    for f in req_files:
        assert f.exists(), f"Missing artifact: {f}"
        assert f.stat().st_size > 0, f"Empty artifact: {f}"

    report_text = (OUT_DIR / "RESULTS_G17.md").read_text(encoding="utf-8")
    words = report_text.strip().split()
    assert len(words) <= 350, f"RESULTS_G17.md exceeds 350 words ({len(words)} words)"
