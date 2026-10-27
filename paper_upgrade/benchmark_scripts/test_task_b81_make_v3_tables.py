#!/usr/bin/env python3
"""
Unit tests for task_b81_make_v3_tables.py (Task G5)
Verifies:
1. File generation of all 4 artifacts in output and draft directories.
2. Exact count macro matches from e2_row_predictions.csv.
3. CRITICAL REQUIREMENT: Modifying any CSV value changes the generated table and macro outputs.
4. Structural validity of LaTeX tabulars and macros.
"""

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper_upgrade.benchmark_scripts.task_b81_make_v3_tables import (
    DEFAULT_INFERENCE_AUDIT_DIR,
    DEFAULT_BOOSTING_DIR,
    DEFAULT_V2_DIR,
    make_v3_tables,
    generate_primary_family_table,
    generate_threshold_table,
    generate_boosting_sensitivity_table,
    generate_numbers_v3,
    compute_sample_counts_from_predictions,
)


def test_make_v3_tables_production_files(tmp_path):
    """Verify that make_v3_tables generates all 4 expected artifacts."""
    out_dir = tmp_path / "tables_v3"
    draft_dir = tmp_path / "draft_tables_v3"

    created = make_v3_tables(
        inference_audit_dir=DEFAULT_INFERENCE_AUDIT_DIR,
        boosting_dir=DEFAULT_BOOSTING_DIR,
        v2_dir=DEFAULT_V2_DIR,
        out_dir=out_dir,
        draft_dir=draft_dir,
    )

    expected_files = [
        "tab_primary_family.tex",
        "tab_threshold.tex",
        "tab_boosting_sensitivity.tex",
        "numbers_v3.tex",
    ]

    for fn in expected_files:
        assert fn in created
        assert (out_dir / fn).exists()
        assert (out_dir / fn).stat().st_size > 0
        assert (draft_dir / fn).exists()
        assert (draft_dir / fn).stat().st_size > 0


def test_row_prediction_counts_exact():
    """Verify exact count macros against e2_row_predictions.csv."""
    p_preds = DEFAULT_V2_DIR / "e2_row_predictions.csv"
    assert p_preds.exists()
    df_preds = pd.read_csv(p_preds)

    counts = compute_sample_counts_from_predictions(df_preds)

    assert counts["n_appearances"] == 9096, "Expected 9096 appearances in pooled test set"
    assert counts["distinct_videos"] == 6218, "Expected 6218 distinct test videos"
    assert counts["distinct_creators"] == 264, "Expected 264 distinct test creators"
    assert counts["test_cre_min"] == 77
    assert counts["test_cre_max"] == 77
    assert counts["test_vid_min"] == 1752
    assert counts["test_vid_max"] == 1859


def test_wrong_csv_value_changes_primary_family_table():
    """
    CRITICAL REQUIREMENT TEST:
    Modifying a CSV value in contrast_estimands.csv MUST alter the generated LaTeX table.
    """
    df_estimands = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "contrast_estimands.csv")
    orig_table = generate_primary_family_table(df_estimands)

    # 1. Tamper with B_minus_A unresampled_pooled_delta
    df_tampered = df_estimands.copy()
    idx = df_tampered[
        (df_tampered["model"] == "CatBoost") &
        (df_tampered["contrast"] == "B_minus_A") &
        (df_tampered["target"] == "y1")
    ].index[0]
    df_tampered.loc[idx, "unresampled_pooled_delta"] = 0.8888

    tampered_table = generate_primary_family_table(df_tampered)
    assert orig_table != tampered_table
    assert "+0.889" in tampered_table
    assert "+0.889" not in orig_table

    # 2. Tamper with B_E5_minus_B bonf_ci_lower
    df_tampered2 = df_estimands.copy()
    idx2 = df_tampered2[
        (df_tampered2["model"] == "CatBoost") &
        (df_tampered2["contrast"] == "B_E5_minus_B") &
        (df_tampered2["target"] == "y1")
    ].index[0]
    df_tampered2.loc[idx2, "bonf_ci_lower"] = -0.5555

    tampered_table2 = generate_primary_family_table(df_tampered2)
    assert orig_table != tampered_table2
    assert "$-$0.555" in tampered_table2


def test_wrong_csv_value_changes_threshold_table():
    """
    CRITICAL REQUIREMENT TEST:
    Modifying a CSV value in threshold_table.csv MUST alter the generated LaTeX table.
    """
    df_threshold = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "threshold_table.csv")
    orig_table = generate_threshold_table(df_threshold)

    df_tampered = df_threshold.copy()
    idx = df_tampered[
        (df_tampered["threshold_min_vids"] == 2) &
        (df_tampered["budget"] == "A") &
        (df_tampered["model"] == "CatBoost") &
        (df_tampered["target"] == "y1")
    ].index[0]
    df_tampered.loc[idx, "pooled_rho_mean"] = 0.9991

    tampered_table = generate_threshold_table(df_tampered)
    assert orig_table != tampered_table
    assert "0.999" in tampered_table
    assert "0.999" not in orig_table


def test_wrong_csv_value_changes_boosting_table():
    """
    CRITICAL REQUIREMENT TEST:
    Modifying a CSV value in model_performance_comparison.csv or model_contrast_comparison.csv
    MUST alter the generated boosting sensitivity LaTeX table.
    """
    df_perf = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_performance_comparison.csv")
    df_contrasts = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_contrast_comparison.csv")
    orig_table = generate_boosting_sensitivity_table(df_perf, df_contrasts)

    # 1. Tamper performance level
    df_perf_tampered = df_perf.copy()
    df_perf_tampered.loc[0, "lightgbm_mean_rho"] = 0.7777
    table_tampered1 = generate_boosting_sensitivity_table(df_perf_tampered, df_contrasts)
    assert orig_table != table_tampered1
    assert "0.778" in table_tampered1

    # 2. Tamper contrast difference
    df_contrasts_tampered = df_contrasts.copy()
    df_contrasts_tampered.loc[0, "diff_bootstrap_mean_lgbm_minus_cb"] = 0.3333
    table_tampered2 = generate_boosting_sensitivity_table(df_perf, df_contrasts_tampered)
    assert orig_table != table_tampered2
    assert "+0.333" in table_tampered2


def test_wrong_csv_value_changes_macro_dictionary():
    """
    CRITICAL REQUIREMENT TEST:
    Modifying a value in any input CSV MUST alter the generated LaTeX numbers_v3.tex macros.
    """
    df_preds = pd.read_csv(DEFAULT_V2_DIR / "e2_row_predictions.csv")
    df_estimands = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "contrast_estimands.csv")
    df_contrasts = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_contrast_comparison.csv")
    df_perf = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_performance_comparison.csv")
    df_threshold = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "threshold_table.csv")

    orig_macros, orig_tex = generate_numbers_v3(df_preds, df_estimands, df_contrasts, df_perf, df_threshold)

    # 1. Tamper prediction row count
    df_preds_tampered = df_preds.iloc[:1000].copy()
    tampered_macros, tampered_tex = generate_numbers_v3(
        df_preds_tampered, df_estimands, df_contrasts, df_perf, df_threshold
    )
    assert orig_macros["vNAppear"] != tampered_macros["vNAppear"]
    assert tampered_macros["vNAppear"] == "1{,}000"

    # 2. Tamper LightGBM contrast estimate
    df_contrasts_tampered = df_contrasts.copy()
    idx = df_contrasts_tampered[df_contrasts_tampered["contrast"] == "B_E5_minus_B"].index[0]
    df_contrasts_tampered.loc[idx, "lightgbm_bootstrap_mean_delta"] = 0.8421
    tampered_macros2, tampered_tex2 = generate_numbers_v3(
        df_preds, df_estimands, df_contrasts_tampered, df_perf, df_threshold
    )
    assert orig_macros["vBootMeanDeltaLGBMEB"] != tampered_macros2["vBootMeanDeltaLGBMEB"]
    assert tampered_macros2["vBootMeanDeltaLGBMEB"] == "+0.842"


def test_latex_syntax_validity():
    """Verify that all generated LaTeX fragments have valid tabular environments and balanced braces."""
    df_preds = pd.read_csv(DEFAULT_V2_DIR / "e2_row_predictions.csv")
    df_estimands = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "contrast_estimands.csv")
    df_contrasts = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_contrast_comparison.csv")
    df_perf = pd.read_csv(DEFAULT_BOOSTING_DIR / "model_performance_comparison.csv")
    df_threshold = pd.read_csv(DEFAULT_INFERENCE_AUDIT_DIR / "threshold_table.csv")

    tables = [
        generate_primary_family_table(df_estimands),
        generate_threshold_table(df_threshold),
        generate_boosting_sensitivity_table(df_perf, df_contrasts),
    ]

    for tex in tables:
        assert "\\begin{tabular}" in tex
        assert "\\end{tabular}" in tex
        assert tex.count("\\begin{tabular}") == tex.count("\\end{tabular}")
        # Balanced braces
        assert tex.count("{") == tex.count("}")

    _, numbers_tex = generate_numbers_v3(df_preds, df_estimands, df_contrasts, df_perf, df_threshold)
    for line in numbers_tex.strip().split("\n"):
        if line.startswith("%"):
            continue
        assert line.startswith("\\newcommand{\\v"), f"Line does not start with \\newcommand{{\\v: {line}"
        assert line.count("{") == line.count("}"), f"Unbalanced braces in macro line: {line}"
