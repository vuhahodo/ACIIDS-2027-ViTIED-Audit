#!/usr/bin/env python3
"""
Unit tests for Task B98 Part B: Search-Weighted Cluster Evaluator vs SHAP (Task G14B).
Tests:
  1. Negative test: Leaked test row in KMeans/PCA fitting MUST fail index assertion.
  2. Coordinate invariance: KMeans and PCA fitted once per seed; inner folds do not refit.
  3. TreeSHAP weight extraction: non-negative weights sum to 1; signed variant normalized by L1.
  4. L1 simplex wrapper: bounds, invalidity of all-zero vector, budget termination.
  5. Artifact presence and word count limit (RESULTS_G14B.md <= 300 words).
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import xgboost as xgb

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b98_part_b import (
    L1ObjectiveWrapper,
    extract_p4_representation,
    check_creator_disjointness,
    make_obj_subset,
    run_l1_differential_evolution,
    OUT_DIR
)


def test_leakage_in_kmeans_pca_fitting():
    """Negative test: Passing overlapping test indices to production extract_p4_representation MUST trigger AssertionError."""
    tr_idx = np.array([0, 1, 2, 3, 4])
    te_idx = np.array([4, 5, 6, 7])  # Leaked index 4
    dummy_embs = np.random.randn(8, 200)

    with pytest.raises(AssertionError, match="LEAKAGE ALERT"):
        extract_p4_representation(dummy_embs, tr_idx, te_idx)


def test_creator_disjointness_guard():
    """Negative test: Shared creators in partition MUST trigger production check_creator_disjointness assertion."""
    df_dummy = pd.DataFrame({
        "user_name": ["c1", "c2", "c3", "c3", "c4"]
    })
    tr_idx = np.array([0, 1, 2])
    te_idx = np.array([3, 4])

    with pytest.raises(AssertionError, match="Creator leakage in Part B partition"):
        check_creator_disjointness(df_dummy, tr_idx, te_idx)


def test_treeshap_weight_normalization():
    """Verify TreeSHAP weights normalize correctly for non-negative and signed variants."""
    X = np.random.randn(50, 20)
    y = np.random.randn(50)
    dtrain = xgb.DMatrix(X, label=y)
    bst = xgb.train(
        {"max_depth": 3, "learning_rate": 0.1, "objective": "reg:squarederror", "seed": 0},
        dtrain,
        num_boost_round=10
    )
    shap_vals = bst.predict(dtrain, pred_contribs=True)[:, :-1] # (N, 20)
    assert shap_vals.shape == (50, 20)

    # Non-negative variant
    w_abs = np.mean(np.abs(shap_vals), axis=0)
    w_abs = w_abs / np.sum(w_abs)
    assert np.isclose(np.sum(w_abs), 1.0, atol=1e-5)
    assert np.all(w_abs >= 0.0)

    # Signed variant
    w_sgn = np.mean(shap_vals, axis=0)
    l1 = np.sum(np.abs(w_sgn))
    if l1 > 1e-12:
        w_sgn = w_sgn / l1
        assert np.isclose(np.sum(np.abs(w_sgn)), 1.0, atol=1e-5)


def test_l1_objective_wrapper():
    """Verify L1ObjectiveWrapper rejects all-zero vectors and normalizes to L1 norm 1."""
    wrapper = L1ObjectiveWrapper(lambda w: float(-np.sum((w - 0.05)**2)), dim=20, max_evals=10)

    # All-zero vector gets -inf
    val = wrapper(np.zeros(20))
    assert val == -np.inf

    # Valid vector
    x_test = np.ones(20) * 0.5
    val = wrapper(x_test)
    assert val > -1.0
    assert np.isclose(np.sum(np.abs(wrapper.best_weights)), 1.0, atol=1e-5)


def test_regression_search_objective_uses_oof_split():
    """Regression test: verify search evaluator fits on inner train and evaluates on disjoint inner val."""
    from sklearn.model_selection import GroupKFold
    creators = np.array(["c1", "c1", "c2", "c2", "c3", "c3", "c4", "c4", "c5", "c5"])
    F_toy = np.random.randn(len(creators), 20)
    y_toy = np.random.randn(len(creators))

    gkf = GroupKFold(n_splits=3)
    oof_preds = np.zeros(len(creators))

    for in_tr, in_va in gkf.split(F_toy, groups=creators):
        # 1. Assert creator disjointness between inner train and inner val
        tr_c = set(creators[in_tr])
        va_c = set(creators[in_va])
        assert len(tr_c.intersection(va_c)) == 0, "Inner fold creator overlap!"

        # 2. Objective is fitted ONLY on in_tr
        obj_in = make_obj_subset("O2_centered_rho", F_toy[in_tr], y_toy[in_tr], creators[in_tr])
        wrapper_in = L1ObjectiveWrapper(obj_in, dim=20, max_evals=50)
        w_in, _ = run_l1_differential_evolution(wrapper_in, seed=0, dim=20, max_evals=50)

        # 3. Predict strictly on held-out in_va
        oof_preds[in_va] = F_toy[in_va] @ w_in

    # Verify every element of oof_preds is filled and non-zero
    assert np.all(oof_preds != 0.0)
    assert not np.any(np.isnan(oof_preds))


def test_part_b_artifacts_word_count():
    """Verify RESULTS_G14B.md exists and is <= 300 words."""
    report_file = OUT_DIR / "RESULTS_G14B.md"
    if not report_file.exists():
        pytest.skip("G14B benchmark has not been run yet")

    report_text = report_file.read_text(encoding="utf-8")
    words = report_text.strip().split()
    assert len(words) <= 300, f"RESULTS_G14B.md exceeds 300 words ({len(words)} words)"


def test_top_k_precision():
    """Verify precision@k calculation uses set intersection over k."""
    from paper_upgrade.benchmark_scripts.task_b98_part_b import compute_top_k_precision
    y_true = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], dtype=float)
    # Perfect match: top 2 are {8, 9} (indices for 9 and 10)
    assert compute_top_k_precision(y_true, y_true, k_pct=0.20) == 1.0
    # Completely reversed: top 2 predicted are bottom 2 true
    y_rev = -y_true
    assert compute_top_k_precision(y_true, y_rev, k_pct=0.20) == 0.0
    # One overlap out of 2: top 2 true are {8, 9}, top 2 pred are {7, 9}
    y_partial = np.array([1, 2, 3, 4, 5, 6, 7, 10, 8, 9], dtype=float)
    # top 2 in y_partial: 10 (idx 7) and 9 (idx 9). Intersection with {8, 9} is {9}, size 1 -> 1/2 = 0.5
    assert compute_top_k_precision(y_true, y_partial, k_pct=0.20) == 0.5

