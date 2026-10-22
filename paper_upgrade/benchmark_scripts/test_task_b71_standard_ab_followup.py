#!/usr/bin/env python3
"""
Unit tests for Task B71: Follow-up Audit X1-X4.
"""

import numpy as np
import pandas as pd
import pytest
from paper_upgrade.benchmark_scripts.task_b71_standard_ab_followup import (
    extract_time_features,
    build_x2_features
)


def test_extract_time_features():
    df = pd.DataFrame({
        "post_hour": [0, 12, 23],
        "post_day": ["Monday", "Saturday", "Sunday"]
    })
    meta = extract_time_features(df)
    assert meta.shape == (3, 5)
    assert list(meta.columns) == ["post_hour", "post_hour_sin", "post_hour_cos", "post_day_num", "is_weekend"]
    assert meta["is_weekend"].tolist() == [0.0, 1.0, 1.0]
    assert np.isclose(meta["post_hour_sin"].iloc[0], 0.0)
    assert np.isclose(meta["post_hour_cos"].iloc[0], 1.0)


def test_build_x2_features():
    train = pd.DataFrame({
        "vid_id": ["v1", "v2", "v3", "v4"],
        "user_name": ["u1", "u1", "u2", "u2"],
        "vid_duration_sec": [0, 15, 0, 30],
        "post_hour": [1, 2, 3, 4],
        "post_day": ["Monday", "Tuesday", "Wednesday", "Thursday"],
        "vid_desc_clean": ["cat cat cat", "cat cat cat", "cat cat cat", "cat cat cat"],
        "vid_hashtags_normalized": ["cute,fun", "cute,fun", "cute,fun", "cute,fun"]
    })
    test = pd.DataFrame({
        "vid_id": ["v5"],
        "user_name": ["u3"],
        "vid_duration_sec": [20],
        "post_hour": [5],
        "post_day": ["Friday"],
        "vid_desc_clean": ["cat playing"],
        "vid_hashtags_normalized": ["cute"]
    })
    full_raw = pd.DataFrame({
        "vid_id": ["v1", "v3"],
        "vid_duration_sec": [12, 0]
    })
    e5_dummy = np.random.randn(5, 384).astype(np.float32)

    # Test flag mode
    feats_flag = build_x2_features(train, test, full_raw, "flag", e5_dummy, np.array([0, 1, 2, 3]), np.array([4]))
    assert "A" in feats_flag and "B" in feats_flag and "B_E5" in feats_flag
    X_A_tr, X_A_te = feats_flag["A"]
    # Meta has 7 columns: 5 time + duration + dur_missing
    assert X_A_tr.shape[1] == 7
    # v1 had 0 dur -> NaN
    assert np.isnan(X_A_tr[0, -2])  # vid_duration_sec
    assert X_A_tr[0, -1] == 1.0     # dur_missing is 1
    assert X_A_tr[1, -1] == 0.0     # v2 dur_missing is 0

    # Test repair_keepflag mode
    feats_rep = build_x2_features(train, test, full_raw, "repair_keepflag", e5_dummy, np.array([0, 1, 2, 3]), np.array([4]))
    X_rep_tr, _ = feats_rep["A"]
    # v1 is repaired from full_raw to 12
    assert X_rep_tr[0, -2] == 12.0
    # BUT dur_missing stays 1.0!
    assert X_rep_tr[0, -1] == 1.0

    # Test value_dropped_keepflag mode
    feats_vd = build_x2_features(train, test, full_raw, "value_dropped_keepflag", e5_dummy, np.array([0, 1, 2, 3]), np.array([4]))
    X_vd_tr, _ = feats_vd["A"]
    # Meta has 6 columns: 5 time + dur_missing
    assert X_vd_tr.shape[1] == 6
    assert X_vd_tr[0, -1] == 1.0

    # Test drop mode
    feats_dr = build_x2_features(train, test, full_raw, "drop", e5_dummy, np.array([0, 1, 2, 3]), np.array([4]))
    X_dr_tr, _ = feats_dr["A"]
    # Meta has 5 columns: 5 time only
    assert X_dr_tr.shape[1] == 5
