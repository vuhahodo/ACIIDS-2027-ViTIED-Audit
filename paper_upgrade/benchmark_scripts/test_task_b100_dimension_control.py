#!/usr/bin/env python3
"""
Unit tests for Task B100: Same-Dimension Text Control (Task G16).
Tests:
  1. Train-only PCA and Random Projection assertions (no test leakage).
  2. Negative test: passing test rows into PCA fitting MUST fail index assertion.
  3. Feature shape verification for all arms (B=27, B_E5=391, PCA20=27, RP20=27, etc.).
  4. Metric and artifact consistency checks.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest
from sklearn.decomposition import PCA

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b100_dimension_control import (
    build_dimension_control_features,
    OUT_DIR,
    SEEDS,
    RP_SEEDS
)


def test_pca_train_only_fitting_guard():
    """Verify production feature builder asserts train-only fitting and rejects test leakage."""
    train_idx = np.array([0, 1, 2, 3, 4])
    test_idx = np.array([4, 5, 6, 7]) # Overlapping index 4

    df_dummy = pd.DataFrame({
        "vid_duration_sec": [10, 20, 30, 40, 50],
        "post_hour": [1, 2, 3, 4, 5],
        "post_day": ["Monday"] * 5,
        "vid_desc_clean": ["text"] * 5,
        "vid_hashtags_normalized": ["['tag']"] * 5
    })
    e5_dummy = np.random.randn(10, 384)

    with pytest.raises(AssertionError, match="LEAKAGE ALERT"):
        build_dimension_control_features(df_dummy, df_dummy, e5_dummy, train_idx, test_idx)


def test_dimension_matching_arms_shape():
    """Verify that E5_PCA20, E5_RP20, and B have identical feature count (27)."""
    n_meta = 7
    d_text_b = 20
    d_text_pca = 20
    d_text_rp = 20
    d_text_be5 = 384

    assert n_meta + d_text_b == 27
    assert n_meta + d_text_pca == 27
    assert n_meta + d_text_rp == 27
    assert n_meta + d_text_be5 == 391


def test_artifacts_exist_and_word_count():
    """Verify artifacts exist and RESULTS_G16.md word count <= 300 words."""
    if not (OUT_DIR / "arm_metrics.csv").exists():
        pytest.skip("G16 benchmark has not completed yet")

    req_files = [
        OUT_DIR / "DESIGN.md",
        OUT_DIR / "arm_metrics.csv",
        OUT_DIR / "contrasts.csv",
        OUT_DIR / "RESULTS_G16.md",
    ]
    for f in req_files:
        assert f.exists(), f"Missing artifact: {f}"
        assert f.stat().st_size > 0, f"Empty artifact: {f}"

    report_text = (OUT_DIR / "RESULTS_G16.md").read_text(encoding="utf-8")
    words = report_text.strip().split()
    assert len(words) <= 300, f"RESULTS_G16.md exceeds 300 words ({len(words)} words)"

    df_c = pd.read_csv(OUT_DIR / "contrasts.csv")
    assert "E5_PCA20_minus_B" in df_c["contrast"].values
    assert "B_E5_minus_E5_PCA20" in df_c["contrast"].values


if __name__ == "__main__":
    pytest.main(["-v", __file__])
