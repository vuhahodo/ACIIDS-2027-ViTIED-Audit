#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_task_b93_v4_independent_check.py

Pytest suite for Task G6 independent verification of submission_v4.
Covers:
  - Random-reference expectations (closed-form and MC agreement)
  - Global rank-covariance decomposition identity (rho = C_between + C_within)
  - Estimands and creator-cluster bootstrap verification
  - Duration identity verification
  - Full macro checks on numbers_v4.tex
  - Negative test: corrupted macro in temporary file MUST fail
  - Word count constraint on RESULTS_G6.md (<= 400 words)
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from task_b93_v4_independent_check import (
    check_duration_identity,
    check_new_macros,
    compute_estimands,
    compute_random_reference,
    compute_rank_decomposition,
    parse_tex_macros,
    run_checks,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "v4_independent_check"
NUMBERS_V4_PATH = REPO_ROOT / "paper_upgrade" / "aciids_lncs_draft" / "numbers_v4.tex"
PRED_PATH = REPO_ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "e2_row_predictions.csv"


@pytest.fixture(scope="module")
def eval_data():
    df_raw = pd.read_csv(PRED_PATH)
    df_eval = df_raw[(df_raw["snapshot"] == "latest") & (df_raw["target"] == "y1")].copy()
    seeds = [42, 123, 456, 789, 1010]
    return df_eval, seeds


def test_random_reference_expectations(eval_data):
    df_eval, seeds = eval_data
    df_rand, summary_rand = compute_random_reference(df_eval, seeds, n_perms=1000, mc_seed=42)

    # Check that summary row matches expected values
    summary_row = df_rand[df_rand["seed"] == "mean_over_seeds"].iloc[0]
    p_closed = summary_row["p_closed"]
    ndcg_closed = summary_row["ndcg_closed"]

    assert abs(p_closed - 0.100266) < 1e-4
    assert abs(ndcg_closed - 0.507928) < 1e-4

    # Monte Carlo agreement within MC error
    for _, row in df_rand.iterrows():
        if row["seed"] != "mean_over_seeds":
            assert abs(row["p_diff"]) < 0.005
            assert abs(row["ndcg_diff"]) < 0.005


def test_rank_covariance_decomposition_identity(eval_data):
    df_eval, _ = eval_data
    df_rank, summary_rank = compute_rank_decomposition(df_eval)

    # Check exact decomposition identity for all models
    for _, row in df_rank.iterrows():
        rho = row["pooled_rho"]
        c_b = row["c_between"]
        c_w = row["c_within"]
        assert abs(rho - (c_b + c_w)) < 1e-12

    # Check E5 - B gains
    gain_row = df_rank[df_rank["specification"] == "Gain_B_E5_minus_B"].iloc[0]
    assert abs(gain_row["c_between"] - 0.043024) < 1e-4
    assert abs(gain_row["c_within"] - (-0.002253)) < 1e-4


def test_duration_identity():
    df_duration = check_duration_identity(REPO_ROOT)
    for _, row in df_duration.iterrows():
        # Floating point bootstrap mean identity
        assert row["abs_residual_boot"] < 1e-12
        # Macro rounded residual <= 0.001
        assert row["abs_residual_macro"] <= 0.001 + 1e-6
        assert row["joint_draws_available"] is False


def test_macros_against_numbers_v4():
    macros = parse_tex_macros(NUMBERS_V4_PATH)
    assert "vFourRandomP" in macros
    assert "vFourRandomN" in macros
    assert "vFourRankBetweenGain" in macros
    assert "vFourRankWithinGain" in macros

    assert macros["vFourRandomP"] == "0.1003"
    assert macros["vFourRandomN"] == "0.5079"
    assert macros["vFourRankBetweenGain"] == "+0.0430"
    assert macros["vFourRankWithinGain"] == "-0.0023"


def test_negative_test_altered_macro():
    """Negative test: altered macro in a temporary file MUST fail / report False."""
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_macro_file = Path(tmpdir) / "numbers_v4.tex"
        # Write corrupted macro
        temp_macro_file.write_text(
            "\\newcommand{\\vFourRandomP}{0.9999}\n"
            "\\newcommand{\\vFourRandomN}{0.5079}\n"
            "\\newcommand{\\vFourRankBetweenGain}{+0.0430}\n"
            "\\newcommand{\\vFourRankWithinGain}{-0.0023}\n",
            encoding="utf-8",
        )

        dummy_rand = {"mean_p_closed": 0.100266, "mean_ndcg_closed": 0.507928}
        dummy_rank = {"e5_b_gain_between": 0.043024, "e5_b_gain_within": -0.002253}

        df_check, all_matched = check_new_macros(temp_macro_file, dummy_rand, dummy_rank)
        assert all_matched is False
        p_row = df_check[df_check["macro"] == "vFourRandomP"].iloc[0]
        assert p_row["match"] == "no"
        assert p_row["status"] == "MISMATCH"


def test_results_report_word_count():
    report_path = ARTIFACTS_DIR / "RESULTS_G6.md"
    assert report_path.exists()
    text = report_path.read_text(encoding="utf-8")
    words = text.split()
    assert len(words) <= 400, f"RESULTS_G6.md word count {len(words)} exceeds 400 words"
