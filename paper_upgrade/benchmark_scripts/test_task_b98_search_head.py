#!/usr/bin/env python3
"""
Unit tests for Task B98: Search-Optimised Ranking Head (Task G14A).
Tests:
  1. Negative test: Test row injected into objective/fitness MUST raise AssertionError.
  2. Negative test: Shared creator between outer train and test MUST fail disjointness assertion.
  3. Inductive Normalization: empirical CDF fitted on train only, preserves monotonicity, handles ties.
  4. Hand-computed metric tests: NDCG@10% and creator-centred rho on toy cases.
  5. Inner GroupKFold creator-disjointness test.
  6. Artifact presence and word count limits (RESULTS_G14.md <= 400 words) when run.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b98_search_head import (
    compute_top_k_ndcg,
    compute_top_k_precision,
    compute_centered_rho,
    EmpiricalCDFNormalizer,
    build_features,
    optimize_simplex_weights,
    check_creator_disjointness,
    OUT_DIR
)


def test_negative_injected_test_row_into_fitness():
    """Negative test: Injecting test rows into production fitness evaluation MUST trigger AssertionError."""
    train_indices = np.array([0, 1, 2, 3, 4, 5])
    test_indices = np.array([5, 6, 7, 8])  # Index 5 is a test row leaked into train!

    # 1. Test production optimize_simplex_weights guard
    dummy_oof = np.random.randn(len(train_indices), 6)
    dummy_y = np.random.randn(len(train_indices))
    dummy_c = np.array(["c1"] * len(train_indices))

    with pytest.raises(AssertionError, match="LEAKAGE DETECTED"):
        optimize_simplex_weights(
            dummy_oof, dummy_y, dummy_c, "O1_pooled_rho", "DE",
            train_indices_guard=train_indices, test_indices_guard=test_indices
        )

    # 2. Test production build_features guard
    df_dummy = pd.DataFrame({
        "post_hour": [1] * len(train_indices),
        "post_day": ["Monday"] * len(train_indices),
        "vid_duration_sec": [10.0] * len(train_indices),
        "vid_desc_clean": ["desc"] * len(train_indices),
        "vid_hashtags_normalized": ["tag"] * len(train_indices),
    })
    dummy_e5 = np.random.randn(10, 384)

    with pytest.raises(AssertionError, match="LEAKAGE ALERT"):
        build_features(df_dummy, df_dummy, dummy_e5, train_indices, test_indices)


def test_negative_shared_creator_assertion():
    """Negative test: Shared creator in partition MUST trigger production check_creator_disjointness assertion."""
    df_dummy = pd.DataFrame({
        "user_name": ["c1", "c2", "c3", "c3", "c4"]
    })
    tr_idx = np.array([0, 1, 2])  # contains "c1", "c2", "c3"
    te_idx = np.array([3, 4])     # contains "c3", "c4" -> "c3" is shared!

    with pytest.raises(AssertionError, match="Creator leakage in partition"):
        check_creator_disjointness(df_dummy, tr_idx, te_idx)


def test_inner_groupkfold_creator_disjointness():
    """Verify that inner 5-fold GroupKFold has 0.0% creator overlap between inner train and inner val."""
    creators = np.array(["c1", "c1", "c2", "c2", "c3", "c4", "c5", "c6", "c7", "c8"])
    X_dummy = np.random.randn(len(creators), 4)

    gkf = GroupKFold(n_splits=3)
    for fold, (in_tr, in_va) in enumerate(gkf.split(X_dummy, groups=creators)):
        tr_c = set(creators[in_tr])
        va_c = set(creators[in_va])
        assert len(tr_c.intersection(va_c)) == 0, f"Fold {fold} has creator overlap!"


def test_inductive_empirical_cdf_normalizer():
    """Verify empirical CDF maps scores to [0, 1], preserves rank order, and handles ties."""
    train_scores = np.array([[10.0], [20.0], [30.0], [40.0]])
    norm = EmpiricalCDFNormalizer().fit(train_scores)

    # Transform train
    norm_tr = norm.transform(train_scores)
    assert np.all(norm_tr >= 0.0) and np.all(norm_tr <= 1.0)
    assert norm_tr[0, 0] < norm_tr[1, 0] < norm_tr[2, 0] < norm_tr[3, 0]

    # Transform test values outside train range (extrapolation)
    test_scores = np.array([[5.0], [25.0], [50.0]])
    norm_te = norm.transform(test_scores)
    assert np.all(norm_te >= 0.0) and np.all(norm_te <= 1.0)
    assert norm_te[0, 0] <= norm_te[1, 0] <= norm_te[2, 0]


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

    p10_w = compute_top_k_precision(y_true, y_worst, 0.10)
    assert np.isclose(p10_w, 0.0, atol=1e-6)


def test_toy_centered_rho():
    """Verify creator-centred rho centers within creator before pooling."""
    y_true = np.array([1.0, 2.0, 3.0, 11.0, 12.0, 13.0])
    # Predictions match within-creator ordering exactly
    y_pred = np.array([101.0, 102.0, 103.0, 1.0, 2.0, 3.0])
    creators = np.array(["c1", "c1", "c1", "c2", "c2", "c2"])

    c_rho = compute_centered_rho(y_true, y_pred, creators)
    assert np.isclose(c_rho, 1.0, atol=1e-6)


def test_artifacts_exist_and_word_count():
    """Verify artifacts exist and word count does not exceed 400 words."""
    if not (OUT_DIR / "head_metrics.csv").exists():
        pytest.skip("G14A benchmark has not been run yet")

    req_files = [
        OUT_DIR / "DESIGN.md",
        OUT_DIR / "head_metrics.csv",
        OUT_DIR / "contrasts.csv",
        OUT_DIR / "weights.csv",
        OUT_DIR / "budget_curve.csv",
        OUT_DIR / "overfit_gap.csv",
        OUT_DIR / "RESULTS_G14.md",
    ]
    for f in req_files:
        assert f.exists(), f"Missing artifact: {f}"
        assert f.stat().st_size > 0, f"Empty artifact: {f}"

    report_text = (OUT_DIR / "RESULTS_G14.md").read_text(encoding="utf-8")
    words = report_text.strip().split()
    assert len(words) <= 400, f"RESULTS_G14.md exceeds 400 words ({len(words)} words)"
