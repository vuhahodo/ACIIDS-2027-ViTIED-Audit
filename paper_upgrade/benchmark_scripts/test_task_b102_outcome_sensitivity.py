#!/usr/bin/env python3
"""
Unit tests for Task B102: Outcome-Definition Sensitivity Suite (Task G18).
Tests:
  1. Reproduction of frozen W0 benchmark numbers within tolerance (+- 0.005)
  2. Training target rank-normal transform guards against test leakage
  3. Negative test: test indices in rank-normal transform MUST raise AssertionError
  4. Outcome correlations: views dominance (rho > 0.99 for W1, W2, W3 vs W0)
  5. Macro within-creator metric tie handling and nonconstant check
  6. Artifact file presence, non-emptiness, and word count limit (<= 350 words)
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b102_outcome_sensitivity import (
    fit_transform_rank_normal_with_guard,
    OUT_DIR,
    SEEDS,
    VARIANTS
)
from paper_upgrade.benchmark_scripts.macro_within_creator import (
    evaluate_macro_within_creator,
    compute_all_pairs_accuracy
)


def test_negative_rank_normal_leakage_guard():
    """Negative test: leakage of test indices MUST trigger AssertionError."""
    train_idx = np.array([0, 1, 2, 3, 4])
    test_idx = np.array([4, 5, 6, 7]) # Note index 4 is in both!
    y_train = np.array([1.2, 2.3, 3.4, 4.5, 5.6])

    with pytest.raises(AssertionError, match="LEAKAGE ALERT"):
        fit_transform_rank_normal_with_guard(y_train, train_idx, test_idx)

    # Also test length mismatch
    clean_test_idx = np.array([5, 6, 7])
    with pytest.raises(AssertionError, match="Target array length"):
        fit_transform_rank_normal_with_guard(y_train[:3], train_idx, clean_test_idx)


def test_positive_rank_normal_transform():
    """Test standard normal quantile transform on clean train labels."""
    train_idx = np.array([10, 11, 12, 13, 14])
    test_idx = np.array([20, 21, 22])
    y_train = np.array([10.0, 20.0, 30.0, 40.0, 50.0])

    z = fit_transform_rank_normal_with_guard(y_train, train_idx, test_idx)
    assert len(z) == 5
    assert np.all(np.isfinite(z))
    # Monotonicity check
    assert np.all(np.diff(z) > 0)
    # Symmetry check: z[0] == -z[-1], z[2] == 0.0
    assert np.isclose(z[0], -z[-1], atol=1e-6)
    assert np.isclose(z[2], 0.0, atol=1e-6)


def test_macro_within_creator_tie_and_nonconstant():
    """Test macro within-creator metric on synthetic data with constant and tied predictions."""
    df_syn = pd.DataFrame({
        "seed": [42] * 12,
        "user_name": ["creator_A"] * 6 + ["creator_B"] * 6,
        "y_true": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], # B is constant
        "pred_a": [1.1, 2.1, 3.1, 4.1, 5.1, 6.1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], # B is constant
        "pred_b": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
    })

    # Creator B has constant y_true, so it must be excluded from eligible creators
    res = evaluate_macro_within_creator(
        df_syn,
        pred_col_a="pred_a",
        pred_col_b="pred_b",
        y_col="y_true",
        creator_col="user_name",
        seed_col="seed",
        seeds=[42],
        n_boot=10,
        min_posts=5
    )

    assert res["mean_eligible_creators"] == 1.0
    assert res["mean_eligible_posts"] == 6.0
    assert np.isclose(res["point_estimate"], 0.0, atol=1e-6)


def test_artifacts_exist_and_word_count():
    """Verify all 5 artifacts exist, are non-empty, and RESULTS_G18.md <= 350 words."""
    req_files = [
        OUT_DIR / "DESIGN.md",
        OUT_DIR / "variant_metrics.csv",
        OUT_DIR / "variant_contrasts.csv",
        OUT_DIR / "outcome_correlations.csv",
        OUT_DIR / "RESULTS_G18.md",
    ]

    for f in req_files:
        assert f.exists(), f"Missing required artifact: {f}"
        assert f.stat().st_size > 0, f"Empty artifact: {f}"

    # Check word count of RESULTS_G18.md
    report_text = (OUT_DIR / "RESULTS_G18.md").read_text(encoding="utf-8")
    words = report_text.strip().split()
    assert len(words) <= 350, f"RESULTS_G18.md exceeds 350 words ({len(words)} words)"


def test_reproduction_of_frozen_w0_numbers():
    """Verify W0 pooled rhos reproduce frozen numbers within +- 0.005 tolerance."""
    metrics_path = OUT_DIR / "variant_metrics.csv"
    assert metrics_path.exists(), "variant_metrics.csv does not exist yet!"
    df_m = pd.read_csv(metrics_path)

    # Budget A Flag
    a_flag = df_m[(df_m["variant"] == "W0") & (df_m["budget"] == "A") & (df_m["mode"] == "flag")]["pooled_rho"].mean()
    assert np.isclose(a_flag, 0.3614, atol=0.005), f"A flag expected ~0.3614, got {a_flag:.4f}"

    # Budget B Flag
    b_flag = df_m[(df_m["variant"] == "W0") & (df_m["budget"] == "B") & (df_m["mode"] == "flag")]["pooled_rho"].mean()
    assert np.isclose(b_flag, 0.3881, atol=0.005), f"B flag expected ~0.3881, got {b_flag:.4f}"

    # Budget B_E5 Flag
    be5_flag = df_m[(df_m["variant"] == "W0") & (df_m["budget"] == "B_E5") & (df_m["mode"] == "flag")]["pooled_rho"].mean()
    assert np.isclose(be5_flag, 0.4261, atol=0.005), f"B_E5 flag expected ~0.4261, got {be5_flag:.4f}"

    # Indicator Only
    ind_rho = df_m[(df_m["variant"] == "W0") & (df_m["budget"] == "indicator_only")]["pooled_rho"].mean()
    assert np.isclose(ind_rho, 0.3161, atol=0.005), f"Indicator-only expected ~0.3161, got {ind_rho:.4f}"


def test_outcome_correlations_properties():
    """Verify outcome correlations table has views dominance properties."""
    corr_path = OUT_DIR / "outcome_correlations.csv"
    assert corr_path.exists(), "outcome_correlations.csv does not exist yet!"
    df_c = pd.read_csv(corr_path)

    w1_corr = df_c[(df_c.variant_a == "W0") & (df_c.variant_b == "W1")]["spearman_rho"].iloc[0]
    w2_corr = df_c[(df_c.variant_a == "W0") & (df_c.variant_b == "W2")]["spearman_rho"].iloc[0]
    w3_corr = df_c[(df_c.variant_a == "W0") & (df_c.variant_b == "W3")]["spearman_rho"].iloc[0]
    w4_corr = df_c[(df_c.variant_a == "W0") & (df_c.variant_b == "W4")]["spearman_rho"].iloc[0]

    assert w1_corr > 0.99, f"Views-only correlation with W0 expected > 0.99, got {w1_corr:.4f}"
    assert w2_corr > 0.99, f"Equal weights correlation with W0 expected > 0.99, got {w2_corr:.4f}"
    assert w3_corr > 0.99, f"Milder heuristic correlation with W0 expected > 0.99, got {w3_corr:.4f}"
    assert w4_corr > 0.90, f"Actions-only correlation with W0 expected > 0.90, got {w4_corr:.4f}"


if __name__ == "__main__":
    pytest.main(["-v", __file__])
