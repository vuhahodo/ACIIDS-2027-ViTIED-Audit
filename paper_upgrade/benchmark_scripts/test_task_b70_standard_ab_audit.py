#!/usr/bin/env python3
"""
Unit tests for Task B70 Standard-ViTIED A/B(+E5) Audit.
"""
from pathlib import Path
import pytest
import pandas as pd
import numpy as np

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b70_standard_ab_audit import (
    load_raw_data,
    build_targets,
    build_features,
    compute_precision_top_k,
    compute_ndcg_top_k,
    compute_centered_rho,
    run_paired_creator_bootstrap
)

def test_load_raw_data():
    latest, first, full_raw, dropped = load_raw_data()
    assert len(latest) == 7409
    assert len(first) == 7409
    assert latest["user_name"].nunique() == 372
    assert "hook" not in latest.columns
    for c in latest.columns:
        assert not c.startswith("hook_")

def test_metrics_and_bootstrap():
    rng = np.random.RandomState(42)
    n = 100
    y_true = rng.randn(n)
    y_pred1 = y_true + rng.randn(n) * 0.5
    y_pred2 = y_true + rng.randn(n) * 0.2
    users = [f"user_{i % 10}" for i in range(n)]

    df = pd.DataFrame({
        "user_name": users,
        "y_true": y_true,
        "pred1": y_pred1,
        "pred2": y_pred2
    })

    p10 = compute_precision_top_k(y_true, y_pred1)
    assert 0.0 <= p10 <= 1.0

    ndcg = compute_ndcg_top_k(y_true, y_pred1)
    assert 0.0 <= ndcg <= 1.0

    c_rho = compute_centered_rho(df, "pred1")
    assert -1.0 <= c_rho <= 1.0

    d_mean, ci_l, ci_h = run_paired_creator_bootstrap(df, "pred1", "pred2", "pooled_rho", n_boot=100)
    assert ci_l <= d_mean <= ci_h

if __name__ == "__main__":
    test_load_raw_data()
    test_metrics_and_bootstrap()
    print("All unit tests passed successfully!")
