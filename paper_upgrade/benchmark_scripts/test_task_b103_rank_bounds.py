#!/usr/bin/env python3
"""
Unit tests for Task B103: Rank-Covariance Decomposition and Bounds.
Tests:
  1. Exact mathematical identity: rho == C_B + C_W within machine precision (< 1e-12).
  2. Cauchy-Schwarz bound satisfaction: |C_B| <= sqrt(ab) and |C_W| <= sqrt((1-a)(1-b)).
  3. Within-creator contrast bound: |delta_C_W| <= h.
  4. Synthetic test with ties and creator imbalance.
  5. Negative test: corrupted variance shares or out-of-bound components trigger AssertionError.
  6. Generated rank_bounds.csv exists and has non-empty valid content.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b103_rank_bounds import (
    compute_rank_covariance_components,
    compute_paired_contrast_bounds,
    OUT_DIR
)


def test_synthetic_exact_rank_identity():
    """Verify exact rank covariance identity on synthetic data with ties and variable creator sizes."""
    rng = np.random.RandomState(42)
    n = 500
    creators = rng.choice(["c1", "c2", "c3", "c4", "c5"], size=n, p=[0.4, 0.25, 0.15, 0.1, 0.1])
    y_true = rng.exponential(scale=2.0, size=n)
    # Add ties
    y_true[y_true < 0.5] = 0.0
    pred = 0.6 * y_true + rng.normal(0, 1.0, size=n)

    res = compute_rank_covariance_components(y_true, pred, creators)

    assert abs(res["rho"] - (res["C_B"] + res["C_W"])) < 1e-12
    assert abs(res["C_B"]) <= res["bound_CB"] + 1e-12
    assert abs(res["C_W"]) <= res["bound_CW"] + 1e-12
    assert 0.0 <= res["a_share"] <= 1.0
    assert 0.0 <= res["b_share"] <= 1.0


def test_synthetic_paired_contrast_bounds():
    """Verify paired within-creator contrast bounds on two candidate models."""
    rng = np.random.RandomState(123)
    n = 300
    creators = rng.choice(["c1", "c2", "c3"], size=n)
    y_true = rng.uniform(0, 10, size=n)
    p0 = y_true + rng.normal(0, 1, size=n)
    p1 = y_true + rng.normal(0, 0.5, size=n)

    d0 = compute_rank_covariance_components(y_true, p0, creators)
    d1 = compute_rank_covariance_components(y_true, p1, creators)

    paired = compute_paired_contrast_bounds(d0, d1)

    assert abs(paired["delta_CW"]) <= paired["h_bound"] + 1e-12
    assert abs(paired["delta_rho"] - (paired["delta_CB"] + paired["delta_CW"])) < 1e-12


def test_negative_bound_assertion():
    """Verify that an invalid within-creator delta exceeding h raises AssertionError."""
    fake_d0 = {"rho": 0.3, "C_B": 0.2, "C_W": 0.1, "a_share": 0.5, "b_share": 0.4}
    # Forged C_W to violate triangle inequality bound (delta_CW = 2.0 - 0.1 = 1.9 > h ~ 0.864)
    fake_d1 = {"rho": 0.9, "C_B": 0.1, "C_W": 2.0, "a_share": 0.5, "b_share": 0.8}

    with pytest.raises(AssertionError, match="Within-creator contrast bound violation"):
        compute_paired_contrast_bounds(fake_d0, fake_d1)


def test_rank_bounds_csv_exists_and_valid():
    """Verify output rank_bounds.csv exists, has rows, and valid columns."""
    csv_path = OUT_DIR / "rank_bounds.csv"
    assert csv_path.exists(), f"Missing {csv_path}"
    assert csv_path.stat().st_size > 0, "rank_bounds.csv is empty"

    df = pd.read_csv(csv_path)
    assert len(df) >= 7, f"Expected at least 7 rows, got {len(df)}"
    req_cols = ["source", "type", "model_or_contrast", "rho", "C_B", "C_W", "a_share_U", "b_share_V", "identity_err"]
    for col in req_cols:
        assert col in df.columns, f"Missing column {col} in rank_bounds.csv"

    # Verify identity error is strictly near zero for all arm rows
    arm_rows = df[df["type"] == "arm"]
    assert np.all(arm_rows["identity_err"] < 1e-10)


if __name__ == "__main__":
    pytest.main(["-v", __file__])
