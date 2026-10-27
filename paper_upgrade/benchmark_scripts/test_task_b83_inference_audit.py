#!/usr/bin/env python3
"""
Unit tests for task_b83_inference_audit.py (Task G2)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import numpy as np
import pandas as pd
import pytest

from paper_upgrade.benchmark_scripts.task_b83_inference_audit import (
    compute_precision_top_k,
    compute_ndcg_top_k,
    compute_centered_rho,
    run_paired_creator_bootstrap_raw,
    audit_contrast_estimands,
    audit_threshold_table,
    audit_undefined_statistics,
    audit_independent_check,
)


@pytest.fixture
def synthetic_eval_data():
    """Create synthetic prediction dataframe matching e2_row_predictions schema."""
    np.random.seed(42)
    n_rows_per_seed = 100
    seeds = [42, 123, 456, 789, 1010]
    creators = [f"creator_{i}" for i in range(20)]

    rows = []
    for snap in ["latest", "first"]:
        for tgt in ["y1"]:
            for s in seeds:
                for idx in range(n_rows_per_seed):
                    c = creators[idx % len(creators)]
                    y_true = np.random.randn()
                    # Add signal to pred_B and more to pred_B_E5
                    pred_A = 0.3 * y_true + 0.7 * np.random.randn()
                    pred_B = 0.4 * y_true + 0.6 * np.random.randn()
                    pred_B_E5 = 0.5 * y_true + 0.5 * np.random.randn()
                    pred_ridge_A = pred_A if snap == "latest" else np.nan
                    pred_ridge_B = pred_B if snap == "latest" else np.nan

                    rows.append({
                        "seed": s,
                        "snapshot": snap,
                        "target": tgt,
                        "row_id": idx,
                        "vid_id": f"vid_{s}_{idx}",
                        "user_name": c,
                        "cohort": "initial" if idx % 2 == 0 else "streaming",
                        "y_true": y_true,
                        "pred_CatBoost_A": pred_A,
                        "pred_CatBoost_B": pred_B,
                        "pred_CatBoost_B_E5": pred_B_E5,
                        "pred_Ridge_A": pred_ridge_A,
                        "pred_Ridge_B": pred_ridge_B,
                    })
    return pd.DataFrame(rows)


def test_top_k_metrics():
    y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    y_pred_perfect = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    y_pred_inv = np.array([10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0])

    p10_perf = compute_precision_top_k(y_true, y_pred_perfect, k_pct=0.20)
    assert p10_perf == 1.0

    p10_inv = compute_precision_top_k(y_true, y_pred_inv, k_pct=0.20)
    assert p10_inv == 0.0

    ndcg_perf = compute_ndcg_top_k(y_true, y_pred_perfect, k_pct=0.20)
    assert ndcg_perf > 0.99


def test_centered_rho():
    # If perfect rank correlation within creators
    df = pd.DataFrame({
        "user_name": ["c1", "c1", "c1", "c2", "c2", "c2"],
        "y_true": [1.0, 2.0, 3.0, 10.0, 20.0, 30.0],
        "pred": [1.1, 2.1, 3.1, 10.1, 20.1, 30.1]
    })
    c_rho = compute_centered_rho(df, "pred", "y_true", "user_name")
    assert np.isclose(c_rho, 1.0, atol=1e-3)


def test_contrast_estimands_audit(synthetic_eval_data):
    contrasts_df = pd.DataFrame([
        {"model": "CatBoost", "snapshot": "latest", "target": "y1", "contrast": "B_minus_A", "metric": "pooled_rho"},
        {"model": "CatBoost", "snapshot": "latest", "target": "y1", "contrast": "B_E5_minus_B", "metric": "pooled_rho"},
    ])
    res = audit_contrast_estimands(synthetic_eval_data, contrasts_df, n_boot=50, boot_seed=42)
    assert len(res) == 2
    assert "unresampled_pooled_delta" in res.columns
    assert "diff_seed_means" in res.columns
    assert "boot_mean_delta" in res.columns
    assert "ci_95_lower" in res.columns
    assert "ci_95_upper" in res.columns
    assert "disc_boot_minus_pooled" in res.columns
    assert "bonf_ci_lower" in res.columns
    assert "bonf_ci_upper" in res.columns
    assert not np.isnan(res.iloc[0]["bonf_ci_lower"])


def test_threshold_audit(synthetic_eval_data):
    res = audit_threshold_table(synthetic_eval_data, thresholds=(2, 5))
    assert len(res) > 0
    assert "threshold_min_vids" in res.columns
    assert "n_creators_mean" in res.columns
    assert "n_videos_mean" in res.columns
    assert "pooled_rho_mean" in res.columns
    assert "centered_rho_mean" in res.columns


def test_undefined_statistics(synthetic_eval_data):
    res = audit_undefined_statistics(synthetic_eval_data)
    assert len(res) > 0
    assert "context" in res.columns
    assert "total_evaluations" in res.columns
    assert "undefined_count" in res.columns
    # Ridge on 'first' should have 100% undefined
    ridge_first = res[(res["snapshot"] == "first") & (res["column"].str.contains("Ridge"))]
    for _, r in ridge_first.iterrows():
        assert r["undefined_count"] == r["total_evaluations"]


def test_independent_check(synthetic_eval_data):
    res = audit_independent_check(synthetic_eval_data)
    assert len(res) >= 3
    assert "item_name" in res.columns
    assert "independent_computed_val" in res.columns
    assert "tex_manuscript_val" in res.columns
