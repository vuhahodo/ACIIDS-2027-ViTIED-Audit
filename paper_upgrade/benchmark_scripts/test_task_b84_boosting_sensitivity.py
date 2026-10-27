#!/usr/bin/env python3
"""
Unit tests for task_b84_boosting_sensitivity.py (Task G3)
"""

import json
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper_upgrade.benchmark_scripts.task_b84_boosting_sensitivity import (
    FROZEN_LGBM_PARAMS,
    run_lgbm_sensitivity,
)


def test_frozen_lgbm_params():
    expected = {
        "n_estimators": 500,
        "learning_rate": 0.05,
        "num_leaves": 31,
        "max_depth": 6,
        "min_child_samples": 20,
        "subsample": 1.0,
        "colsample_bytree": 1.0,
        "reg_lambda": 0.0,
        "random_state": 0,
        "n_jobs": 4,
        "verbosity": -1,
    }
    assert FROZEN_LGBM_PARAMS == expected


def test_lgbm_native_nan():
    # LightGBM must handle NaNs natively without throwing errors
    X = np.array([[1.0, np.nan], [2.0, 3.0], [np.nan, 4.0], [4.0, 5.0], [5.0, np.nan]])
    y = np.array([1.0, 2.0, 3.0, 4.0, 5.0])

    params = FROZEN_LGBM_PARAMS.copy()
    params["n_estimators"] = 5
    params["min_child_samples"] = 1

    model = lgb.LGBMRegressor(**params)
    model.fit(X, y)
    preds = model.predict(X)
    assert len(preds) == 5
    assert not np.isnan(preds).any()


def test_synthetic_lgbm_sensitivity_pipeline(tmp_path):
    """Run sensitivity logic on minimal synthetic data."""
    np.random.seed(42)
    n = 60
    creators = [f"creator_{i}" for i in range(6)]
    vids = [f"vid_{i}" for i in range(n)]

    latest = pd.DataFrame({
        "vid_id": vids,
        "user_name": [creators[i % len(creators)] for i in range(n)],
        "cohort": ["initial" if i % 2 == 0 else "streaming" for i in range(n)],
        "vid_duration_sec": [15.0 if i % 3 != 0 else np.nan for i in range(n)],
        "vid_postTime": ["2023-01-01 12:00:00"] * n,
        "vid_scrapeTime": ["2023-01-05 12:00:00"] * n,
        "T_exist": [96.0] * n,
        "vid_nview": [1000.0 + i * 10 for i in range(n)],
        "vid_nlike": [100.0] * n,
        "vid_ncomment": [10.0] * n,
        "vid_nshare": [5.0] * n,
        "vid_nsave": [2.0] * n,
        "vid_desc_clean": ["dance video test"] * n,
        "vid_hashtags_normalized": ["#dance #fun"] * n,
        "post_hour": [12] * n,
        "post_day": ["Sunday"] * n,
    })

    full_raw = latest.copy()
    e5_emb = np.random.randn(n, 384).astype(np.float32)

    # Patch SEEDS for fast test
    from paper_upgrade.benchmark_scripts import task_b84_boosting_sensitivity as mod
    orig_seeds = mod.SEEDS
    orig_params = mod.FROZEN_LGBM_PARAMS.copy()
    try:
        mod.SEEDS = [42, 123]
        mod.FROZEN_LGBM_PARAMS = FROZEN_LGBM_PARAMS.copy()
        mod.FROZEN_LGBM_PARAMS["n_estimators"] = 5
        mod.FROZEN_LGBM_PARAMS["min_child_samples"] = 2

        df_metrics, df_preds, df_contrasts, df_comp, conf = run_lgbm_sensitivity(
            latest=latest,
            full_raw=full_raw,
            e5_embeddings=e5_emb,
            out_dir=tmp_path,
            n_boot=20,
            boot_seed=42
        )

        assert (tmp_path / "lgbm_seed_metrics.csv").exists()
        assert (tmp_path / "lgbm_row_predictions.csv").exists()
        assert (tmp_path / "lgbm_contrasts.csv").exists()
        assert (tmp_path / "model_comparison.csv").exists()
        assert (tmp_path / "config.json").exists()

        assert len(df_metrics) == len(mod.MODES) * len(mod.SEEDS) * len(mod.BUDGETS)
        assert len(df_contrasts) == 6  # 3 feature contrasts + 3 duration contrasts
        assert "diff_lightgbm_minus_catboost" in df_comp.columns
    finally:
        mod.SEEDS = orig_seeds
        mod.FROZEN_LGBM_PARAMS = orig_params
