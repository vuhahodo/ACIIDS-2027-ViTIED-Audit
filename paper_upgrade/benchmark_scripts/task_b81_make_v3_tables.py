#!/usr/bin/env python3
"""
Task B81: Generate LaTeX Tables and Number Macros for Manuscript v3 (Task G5)
Part of RIVF / ACIIDS 2027 benchmark repair & verification suite.

Reads ONLY from saved CSV outputs:
1. inference_audit/contrast_estimands.csv
2. inference_audit/threshold_table.csv
3. boosting_sensitivity/model_contrast_comparison.csv
4. boosting_sensitivity/model_performance_comparison.csv
5. standard_ab_v2/e2_row_predictions.csv

Outputs generated:
- tab_primary_family.tex: Primary-family table with original pooled delta, seed-mean diff, bootstrap mean, 95% CI, 97.5% Bonferroni CI
- tab_threshold.tex: Threshold table (>=2, >=5, >=10 eligible creators, videos, pooled rho, centered rho for CatBoost A, B, B_E5)
- tab_boosting_sensitivity.tex: CatBoost vs LightGBM table (rho A, B, B_E5 flag and drop, contrasts with original pooled delta and 95% CI)
- numbers_v3.tex: Defines LaTeX macros named \\vXXX for all key statistics and sample sizes

Every single number is selected from CSV dataframes by explicit selectors and never typed by hand.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# Default directories
DEFAULT_INFERENCE_AUDIT_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "inference_audit"
DEFAULT_BOOSTING_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "boosting_sensitivity"
DEFAULT_V2_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2"
DEFAULT_OUT_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "media_matched" / "tables_v3"
DEFAULT_DRAFT_DIR = REPO_ROOT / "paper_upgrade" / "aciids_lncs_draft" / "tables_v3"


# ==============================================================================
# 1. Formatters
# ==============================================================================

def f3(x: Union[float, int, None], sign: bool = False) -> str:
    """Format a float to 3 decimal places with LaTeX minus sign."""
    if x is None or pd.isna(x):
        return "--"
    s = f"{float(x):+.3f}" if sign else f"{float(x):.3f}"
    return s.replace("-", "$-$")


def f4(x: Union[float, int, None], sign: bool = False) -> str:
    """Format a float to 4 decimal places with LaTeX minus sign."""
    if x is None or pd.isna(x):
        return "--"
    s = f"{float(x):+.4f}" if sign else f"{float(x):.4f}"
    return s.replace("-", "$-$")


def tex_int(n: Union[int, float, None]) -> str:
    """Format an integer with LaTeX thousand separator {,}."""
    if n is None or pd.isna(n):
        return "--"
    return f"{int(round(float(n))):,}".replace(",", "{,}")


def format_ci(mean: Any, lower: Any, upper: Any, sign: bool = True, nd: int = 3) -> str:
    """Format interval as mean [lower, upper] with LaTeX minus."""
    if pd.isna(mean) or pd.isna(lower) or pd.isna(upper):
        return "--"
    m_str = f"{float(mean):+.{nd}f}" if sign else f"{float(mean):.{nd}f}"
    l_str = f"{float(lower):+.{nd}f}" if sign else f"{float(lower):.{nd}f}"
    u_str = f"{float(upper):+.{nd}f}" if sign else f"{float(upper):.{nd}f}"
    m_str = m_str.replace("-", "$-$")
    l_str = l_str.replace("-", "$-$")
    u_str = u_str.replace("-", "$-$")
    return f"{m_str} [{l_str}, {u_str}]"


def format_interval_only(lower: Any, upper: Any, sign: bool = True, nd: int = 3) -> str:
    """Format interval as [lower, upper] with LaTeX minus."""
    if pd.isna(lower) or pd.isna(upper):
        return "--"
    l_str = f"{float(lower):+.{nd}f}" if sign else f"{float(lower):.{nd}f}"
    u_str = f"{float(upper):+.{nd}f}" if sign else f"{float(upper):.{nd}f}"
    l_str = l_str.replace("-", "$-$")
    u_str = u_str.replace("-", "$-$")
    return f"[{l_str}, {u_str}]"


# ==============================================================================
# 2. Selectors (Pure lookups into CSV DataFrames)
# ==============================================================================

def select_contrast_estimand(
    df: pd.DataFrame,
    contrast: str,
    model: str = "CatBoost",
    target: str = "y1",
    snapshot: str = "latest",
    metric: str = "pooled_rho"
) -> pd.Series:
    """Select a specific contrast row from inference_audit/contrast_estimands.csv."""
    sub = df[
        (df["model"] == model) &
        (df["contrast"] == contrast) &
        (df["target"] == target) &
        (df["snapshot"] == snapshot) &
        (df["metric"] == metric)
    ]
    if sub.empty:
        raise ValueError(f"No row in contrast_estimands for {model}, {contrast}, {target}, {snapshot}, {metric}")
    return sub.iloc[0]


def select_threshold_row(
    df: pd.DataFrame,
    threshold: int,
    budget: str,
    model: str = "CatBoost",
    target: str = "y1",
    snapshot: str = "latest"
) -> pd.Series:
    """Select a specific row from inference_audit/threshold_table.csv."""
    sub = df[
        (df["threshold_min_vids"] == threshold) &
        (df["budget"] == budget) &
        (df["model"] == model) &
        (df["target"] == target) &
        (df["snapshot"] == snapshot)
    ]
    if sub.empty:
        raise ValueError(f"No row in threshold_table for threshold={threshold}, budget={budget}, model={model}")
    return sub.iloc[0]


def select_model_perf_row(
    df: pd.DataFrame,
    duration_mode: str,
    budget: str
) -> pd.Series:
    """Select a row from boosting_sensitivity/model_performance_comparison.csv."""
    sub = df[(df["duration_mode"] == duration_mode) & (df["budget"] == budget)]
    if sub.empty:
        raise ValueError(f"No row in model_performance_comparison for mode={duration_mode}, budget={budget}")
    return sub.iloc[0]


def select_model_contrast_row(
    df: pd.DataFrame,
    contrast: str,
    contrast_type: str = "feature_budget"
) -> pd.Series:
    """Select a row from boosting_sensitivity/model_contrast_comparison.csv."""
    sub = df[(df["contrast_type"] == contrast_type) & (df["contrast"] == contrast)]
    if sub.empty:
        raise ValueError(f"No row in model_contrast_comparison for type={contrast_type}, contrast={contrast}")
    return sub.iloc[0]


def compute_sample_counts_from_predictions(df_preds: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute sample appearance and creator/video counts from e2_row_predictions.csv
    for the primary evaluation cell: CatBoost, latest snapshot, y1 target.
    """
    sub = df_preds[(df_preds["snapshot"] == "latest") & (df_preds["target"] == "y1")].copy()
    total_appearances = len(sub)
    distinct_videos = sub["vid_id"].nunique()
    distinct_creators = sub["user_name"].nunique()

    per_seed = sub.groupby("seed").agg(
        n_creators=("user_name", "nunique"),
        n_vids=("vid_id", "nunique")
    )

    return {
        "n_appearances": total_appearances,
        "distinct_videos": distinct_videos,
        "distinct_creators": distinct_creators,
        "test_cre_min": int(per_seed["n_creators"].min()),
        "test_cre_max": int(per_seed["n_creators"].max()),
        "test_vid_min": int(per_seed["n_vids"].min()),
        "test_vid_max": int(per_seed["n_vids"].max()),
    }


# ==============================================================================
# 3. Table Generators
# ==============================================================================

def generate_primary_family_table(df_estimands: pd.DataFrame) -> str:
    """
    Generate LaTeX Table (a): Primary-family table with columns:
    Contrast | Original pooled delta | Seed-mean diff | Bootstrap mean | 95% CI | 97.5% Bonferroni CI
    """
    contrast_specs = [
        ("B_minus_A", "B$-$A"),
        ("B_E5_minus_B", "B$_{\\mathrm{E5}}-$B"),
        ("B_E5_minus_A", "B$_{\\mathrm{E5}}-$A"),
    ]

    rows = []
    for c_key, c_label in contrast_specs:
        row = select_contrast_estimand(df_estimands, c_key, model="CatBoost", target="y1", snapshot="latest")
        orig_pooled = f3(row["unresampled_pooled_delta"], sign=True)
        seed_mean = f3(row["diff_seed_means"], sign=True)
        boot_mean = f3(row["boot_mean_delta"], sign=True)
        ci_95 = format_interval_only(row["ci_95_lower"], row["ci_95_upper"], sign=True)

        if pd.notna(row.get("bonf_ci_lower")) and pd.notna(row.get("bonf_ci_upper")):
            ci_bonf = format_interval_only(row["bonf_ci_lower"], row["bonf_ci_upper"], sign=True)
        else:
            ci_bonf = "--"

        rows.append(f"{c_label} & {orig_pooled} & {seed_mean} & {boot_mean} & {ci_95} & {ci_bonf}\\\\")

    body = "\n".join(rows)
    table_tex = f"""\\begin{{tabular}}{{lccccc}}
\\toprule
Contrast & Original pooled $\\Delta$ & Seed-mean diff. & Bootstrap mean & 95\\% CI & 97.5\\% Bonferroni CI\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
"""
    return table_tex


def generate_threshold_table(df_threshold: pd.DataFrame) -> str:
    """
    Generate LaTeX Table (b): Threshold sensitivity table.
    Evaluates thresholds >=2, >=5, >=10 min videos per creator for CatBoost A, B, B_E5.
    """
    thresholds = [2, 5, 10]
    budgets = [("A", "A"), ("B", "B"), ("B_E5", "B$_{\\mathrm{E5}}$")]

    rows = []
    for t in thresholds:
        first_t = True
        for b_code, b_label in budgets:
            r = select_threshold_row(df_threshold, threshold=t, budget=b_code, model="CatBoost", target="y1", snapshot="latest")
            t_label = f"$\\ge {t}$" if first_t else ""
            cre_val = f"{float(r['n_creators_mean']):.1f}"
            vid_val = tex_int(r['n_videos_mean'])
            pooled_str = f"{f3(r['pooled_rho_mean'])} ({f3(r['pooled_rho_std'])})"
            centered_str = f3(r['centered_rho_mean'])

            rows.append(
                f"{t_label} & {b_label} & {cre_val} & {vid_val} & {pooled_str} & {centered_str}\\\\"
            )
            first_t = False
        if t != thresholds[-1]:
            rows.append("\\midrule")

    body = "\n".join(rows)
    table_tex = f"""\\begin{{tabular}}{{llcccc}}
\\toprule
Min. videos & Set & Creators & Videos & Pooled $\\rho$ (SD) & Centered $\\rho$\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
"""
    return table_tex


def generate_boosting_sensitivity_table(
    df_perf: pd.DataFrame,
    df_contrasts: pd.DataFrame
) -> str:
    """
    Generate LaTeX Table (c): CatBoost vs LightGBM comparison table.
    Section 1: Model level performance (rho for A, B, B_E5 in flag and drop modes).
    Section 2: Contrast metrics (original pooled delta, bootstrap mean with 95% CI).
    """
    budgets = [("A", "A"), ("B", "B"), ("B_E5", "B$_{\\mathrm{E5}}$")]
    modes = [("flag", "Flag mode (primary)"), ("drop", "Drop mode (value + flag)")]

    lines = []
    # Header: Performance levels
    lines.append("\\multicolumn{6}{l}{\\textbf{Model performance levels (mean $\\rho$ over 5 splits)}}\\\\")
    lines.append("\\midrule")
    lines.append("Duration & Set & CatBoost (SD) & LightGBM (SD) & Diff (LGBM$-$CB) & Evaluation protocol\\\\")
    lines.append("\\midrule")

    for m_code, m_label in modes:
        first_m = True
        for b_code, b_label in budgets:
            r = select_model_perf_row(df_perf, duration_mode=m_code, budget=b_code)
            cb_str = f"{f3(r['catboost_mean_rho'])} ({f3(r['catboost_sd_rho'])})"
            lgbm_str = f"{f3(r['lightgbm_mean_rho'])} ({f3(r['lightgbm_sd_rho'])})"
            diff_str = f3(r['diff_mean_rho_lgbm_minus_cb'], sign=True)
            mode_display = m_label if first_m else ""
            lines.append(f"{mode_display} & {b_label} & {cb_str} & {lgbm_str} & {diff_str} & 5-fold creator-disjoint\\\\")
            first_m = False
        lines.append("\\midrule")

    # Header: Contrast comparison
    lines.append("\\multicolumn{6}{l}{\\textbf{Contrast estimates and creator-cluster intervals (flag mode)}}\\\\")
    lines.append("\\midrule")
    lines.append("Contrast & Metric & CatBoost [95\\% CI] & LightGBM [95\\% CI] & Diff bootstrap & Original pooled $\\Delta$ (CB / LGBM)\\\\")
    lines.append("\\midrule")

    feature_contrasts = [
        ("B_minus_A", "B$-$A"),
        ("B_E5_minus_B", "B$_{\\mathrm{E5}}-$B"),
        ("B_E5_minus_A", "B$_{\\mathrm{E5}}-$A"),
    ]

    for c_code, c_label in feature_contrasts:
        r = select_model_contrast_row(df_contrasts, contrast=c_code, contrast_type="feature_budget")
        cb_ci = format_ci(r["catboost_bootstrap_mean_delta"], r["catboost_ci_95_lower"], r["catboost_ci_95_upper"])
        lgbm_ci = format_ci(r["lightgbm_bootstrap_mean_delta"], r["lightgbm_ci_95_lower"], r["lightgbm_ci_95_upper"])
        diff_boot = f3(r["diff_bootstrap_mean_lgbm_minus_cb"], sign=True)
        pool_cb = f3(r["catboost_unresampled_pooled_delta"], sign=True)
        pool_lgbm = f3(r["lightgbm_unresampled_pooled_delta"], sign=True)
        pool_str = f"{pool_cb} / {pool_lgbm}"

        lines.append(f"{c_label} & Pooled $\\rho$ & {cb_ci} & {lgbm_ci} & {diff_boot} & {pool_str}\\\\")

    lines.append("\\midrule")
    lines.append("\\multicolumn{6}{l}{\\textbf{Duration contrasts (flag minus drop per budget)}}\\\\")
    lines.append("\\midrule")

    duration_contrasts = [
        ("flag_minus_drop_A", "A (flag$-$drop)"),
        ("flag_minus_drop_B", "B (flag$-$drop)"),
        ("flag_minus_drop_B_E5", "B$_{\\mathrm{E5}}$ (flag$-$drop)"),
    ]

    for c_code, c_label in duration_contrasts:
        r = select_model_contrast_row(df_contrasts, contrast=c_code, contrast_type="duration_flag_minus_drop")
        cb_ci = format_ci(r["catboost_bootstrap_mean_delta"], r["catboost_ci_95_lower"], r["catboost_ci_95_upper"])
        lgbm_ci = format_ci(r["lightgbm_bootstrap_mean_delta"], r["lightgbm_ci_95_lower"], r["lightgbm_ci_95_upper"])
        diff_boot = f3(r["diff_bootstrap_mean_lgbm_minus_cb"], sign=True)
        pool_cb = f3(r["catboost_unresampled_pooled_delta"], sign=True)
        pool_lgbm = f3(r["lightgbm_unresampled_pooled_delta"], sign=True)
        pool_str = f"{pool_cb} / {pool_lgbm}"

        lines.append(f"{c_label} & Pooled $\\rho$ & {cb_ci} & {lgbm_ci} & {diff_boot} & {pool_str}\\\\")

    body = "\n".join(lines)
    table_tex = f"""\\begin{{tabular}}{{llcccc}}
\\toprule
{body}
\\bottomrule
\\end{{tabular}}
"""
    return table_tex


# ==============================================================================
# 4. Macro Generator (numbers_v3.tex)
# ==============================================================================

def generate_numbers_v3(
    df_preds: pd.DataFrame,
    df_estimands: pd.DataFrame,
    df_model_contrasts: pd.DataFrame,
    df_model_perf: pd.DataFrame,
    df_threshold: pd.DataFrame
) -> Tuple[Dict[str, str], str]:
    """
    Generate LaTeX macro dictionary and numbers_v3.tex content.
    Every single number is read from the input dataframes by selectors.
    """
    m: Dict[str, str] = {}

    # 1. Sample appearance counts from e2_row_predictions.csv
    counts = compute_sample_counts_from_predictions(df_preds)
    m["vNAppear"] = tex_int(counts["n_appearances"])
    m["vNDistinctVid"] = tex_int(counts["distinct_videos"])
    m["vNDistinctCre"] = str(counts["distinct_creators"])
    m["vTestCreMin"] = str(counts["test_cre_min"])
    m["vTestCreMax"] = str(counts["test_cre_max"])
    m["vTestVidMin"] = tex_int(counts["test_vid_min"])
    m["vTestVidMax"] = tex_int(counts["test_vid_max"])

    # 2. CatBoost Primary-Family numbers from contrast_estimands.csv
    cb_contrasts = [
        ("B_minus_A", "CBBA"),
        ("B_E5_minus_B", "CBEB"),
        ("B_E5_minus_A", "CBEA"),
    ]
    for c_code, c_tag in cb_contrasts:
        r = select_contrast_estimand(df_estimands, contrast=c_code, model="CatBoost", target="y1", snapshot="latest")
        m[f"vOrigPoolDelta{c_tag}"] = f3(r["unresampled_pooled_delta"], sign=True)
        m[f"vSeedMeanDiff{c_tag}"] = f3(r["diff_seed_means"], sign=True)
        m[f"vBootMeanDelta{c_tag}"] = f3(r["boot_mean_delta"], sign=True)
        m[f"vCiLower{c_tag}"] = f3(r["ci_95_lower"], sign=True)
        m[f"vCiUpper{c_tag}"] = f3(r["ci_95_upper"], sign=True)
        m[f"vCi{c_tag}"] = format_ci(r["boot_mean_delta"], r["ci_95_lower"], r["ci_95_upper"], sign=True)

        if pd.notna(r.get("bonf_ci_lower")) and pd.notna(r.get("bonf_ci_upper")):
            m[f"vBonfLower{c_tag}"] = f3(r["bonf_ci_lower"], sign=True)
            m[f"vBonfUpper{c_tag}"] = f3(r["bonf_ci_upper"], sign=True)
            m[f"vBonfCi{c_tag}"] = format_interval_only(r["bonf_ci_lower"], r["bonf_ci_upper"], sign=True)
        else:
            m[f"vBonfLower{c_tag}"] = "--"
            m[f"vBonfUpper{c_tag}"] = "--"
            m[f"vBonfCi{c_tag}"] = "--"

    # 3. LightGBM Primary-Family numbers from model_contrast_comparison.csv
    lgbm_contrasts = [
        ("B_minus_A", "LGBMBA"),
        ("B_E5_minus_B", "LGBMEB"),
        ("B_E5_minus_A", "LGBMEA"),
    ]
    for c_code, c_tag in lgbm_contrasts:
        r = select_model_contrast_row(df_model_contrasts, contrast=c_code, contrast_type="feature_budget")
        m[f"vOrigPoolDelta{c_tag}"] = f3(r["lightgbm_unresampled_pooled_delta"], sign=True)
        m[f"vSeedMeanDiff{c_tag}"] = f3(r["lightgbm_diff_seed_means"], sign=True)
        m[f"vBootMeanDelta{c_tag}"] = f3(r["lightgbm_bootstrap_mean_delta"], sign=True)
        m[f"vCiLower{c_tag}"] = f3(r["lightgbm_ci_95_lower"], sign=True)
        m[f"vCiUpper{c_tag}"] = f3(r["lightgbm_ci_95_upper"], sign=True)
        m[f"vCi{c_tag}"] = format_ci(r["lightgbm_bootstrap_mean_delta"], r["lightgbm_ci_95_lower"], r["lightgbm_ci_95_upper"], sign=True)

        if pd.notna(r.get("lightgbm_bonf_ci_lower")) and pd.notna(r.get("lightgbm_bonf_ci_upper")):
            m[f"vBonfLower{c_tag}"] = f3(r["lightgbm_bonf_ci_lower"], sign=True)
            m[f"vBonfUpper{c_tag}"] = f3(r["lightgbm_bonf_ci_upper"], sign=True)
            m[f"vBonfCi{c_tag}"] = format_interval_only(r["lightgbm_bonf_ci_lower"], r["lightgbm_bonf_ci_upper"], sign=True)
        else:
            m[f"vBonfLower{c_tag}"] = "--"
            m[f"vBonfUpper{c_tag}"] = "--"
            m[f"vBonfCi{c_tag}"] = "--"

    # 4. Performance Level Metrics (CatBoost & LightGBM)
    modes_perf = [("flag", "Flag"), ("drop", "Drop")]
    budgets_perf = [("A", "A"), ("B", "B"), ("B_E5", "E")]
    for m_code, m_tag in modes_perf:
        for b_code, b_tag in budgets_perf:
            r = select_model_perf_row(df_model_perf, duration_mode=m_code, budget=b_code)
            m[f"vRhoCB{b_tag}{m_tag}"] = f3(r["catboost_mean_rho"])
            m[f"vSdCB{b_tag}{m_tag}"] = f3(r["catboost_sd_rho"])
            m[f"vRhoLGBM{b_tag}{m_tag}"] = f3(r["lightgbm_mean_rho"])
            m[f"vSdLGBM{b_tag}{m_tag}"] = f3(r["lightgbm_sd_rho"])
            m[f"vDiffRhoLGBMCB{b_tag}{m_tag}"] = f3(r["diff_mean_rho_lgbm_minus_cb"], sign=True)

    # 5. Threshold Sensitivity Metrics
    thresh_map = [(2, "Two"), (5, "Five"), (10, "Ten")]
    for t_val, t_tag in thresh_map:
        for b_code, b_tag in budgets_perf:
            r = select_threshold_row(df_threshold, threshold=t_val, budget=b_code, model="CatBoost", target="y1", snapshot="latest")
            if b_code == "A":
                m[f"vThresh{t_tag}Cre"] = f"{float(r['n_creators_mean']):.1f}"
                m[f"vThresh{t_tag}Vid"] = tex_int(r['n_videos_mean'])
            m[f"vThresh{t_tag}Rho{b_tag}"] = f3(r["pooled_rho_mean"])
            m[f"vThresh{t_tag}Sd{b_tag}"] = f3(r["pooled_rho_std"])
            m[f"vThresh{t_tag}Cen{b_tag}"] = f3(r["centered_rho_mean"])

    # 6. Duration Drop Contrasts
    dur_contrasts = [
        ("flag_minus_drop_A", "A"),
        ("flag_minus_drop_B", "B"),
        ("flag_minus_drop_B_E5", "E"),
    ]
    for c_code, c_tag in dur_contrasts:
        r = select_model_contrast_row(df_model_contrasts, contrast=c_code, contrast_type="duration_flag_minus_drop")
        m[f"vDurDropCB{c_tag}"] = format_ci(r["catboost_bootstrap_mean_delta"], r["catboost_ci_95_lower"], r["catboost_ci_95_upper"], sign=True)
        m[f"vDurDropLGBM{c_tag}"] = format_ci(r["lightgbm_bootstrap_mean_delta"], r["lightgbm_ci_95_lower"], r["lightgbm_ci_95_upper"], sign=True)
        m[f"vDiffDurDrop{c_tag}"] = f3(r["diff_bootstrap_mean_lgbm_minus_cb"], sign=True)

    # Build LaTeX string
    tex_lines = [
        "% numbers_v3.tex: Auto-generated numbers for Manuscript v3 (Task G5 / Task B81)",
        "% Generated strictly from saved audit CSVs. Do not edit by hand.",
    ]
    for k in sorted(m.keys()):
        tex_lines.append(f"\\newcommand{{\\{k}}}{{{m[k]}}}")

    tex_content = "\n".join(tex_lines) + "\n"
    return m, tex_content


# ==============================================================================
# 5. Main Execution
# ==============================================================================

def make_v3_tables(
    inference_audit_dir: Path = DEFAULT_INFERENCE_AUDIT_DIR,
    boosting_dir: Path = DEFAULT_BOOSTING_DIR,
    v2_dir: Path = DEFAULT_V2_DIR,
    out_dir: Path = DEFAULT_OUT_DIR,
    draft_dir: Optional[Path] = DEFAULT_DRAFT_DIR,
) -> Dict[str, Path]:
    """Execute table generation and export files."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if draft_dir is not None:
        draft_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load inputs strictly from saved CSVs
    p_estimands = inference_audit_dir / "contrast_estimands.csv"
    p_threshold = inference_audit_dir / "threshold_table.csv"
    p_model_contrasts = boosting_dir / "model_contrast_comparison.csv"
    p_model_perf = boosting_dir / "model_performance_comparison.csv"
    p_preds = v2_dir / "e2_row_predictions.csv"

    for path, desc in [
        (p_estimands, "contrast estimands"),
        (p_threshold, "threshold table"),
        (p_model_contrasts, "model contrast comparison"),
        (p_model_perf, "model performance comparison"),
        (p_preds, "e2 row predictions"),
    ]:
        if not path.exists():
            raise FileNotFoundError(f"Required input CSV missing for {desc}: {path}")

    df_estimands = pd.read_csv(p_estimands)
    df_threshold = pd.read_csv(p_threshold)
    df_model_contrasts = pd.read_csv(p_model_contrasts)
    df_model_perf = pd.read_csv(p_model_perf)
    df_preds = pd.read_csv(p_preds)

    # 2. Generate LaTeX tables
    primary_tex = generate_primary_family_table(df_estimands)
    threshold_tex = generate_threshold_table(df_threshold)
    boosting_tex = generate_boosting_sensitivity_table(df_model_perf, df_model_contrasts)
    macros_dict, numbers_tex = generate_numbers_v3(
        df_preds, df_estimands, df_model_contrasts, df_model_perf, df_threshold
    )

    # 3. Write outputs to out_dir
    created_files: Dict[str, Path] = {}

    def write_file(filename: str, content: str) -> None:
        target = out_dir / filename
        target.write_text(content, encoding="utf-8")
        created_files[filename] = target
        if draft_dir is not None:
            (draft_dir / filename).write_text(content, encoding="utf-8")

    write_file("tab_primary_family.tex", primary_tex)
    write_file("tab_threshold.tex", threshold_tex)
    write_file("tab_boosting_sensitivity.tex", boosting_tex)
    write_file("numbers_v3.tex", numbers_tex)

    print(f"Successfully generated {len(created_files)} files in {out_dir}:")
    for name, p in created_files.items():
        print(f"  - {name} ({p.stat().st_size} bytes)")
    if draft_dir is not None:
        print(f"Synchronized all {len(created_files)} files to manuscript draft path {draft_dir}")

    return created_files


def main():
    parser = argparse.ArgumentParser(description="Task B81: Generate Manuscript v3 Tables and Macros")
    parser.add_argument("--inference-audit-dir", type=Path, default=DEFAULT_INFERENCE_AUDIT_DIR)
    parser.add_argument("--boosting-dir", type=Path, default=DEFAULT_BOOSTING_DIR)
    parser.add_argument("--v2-dir", type=Path, default=DEFAULT_V2_DIR)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--draft-dir", type=Path, default=DEFAULT_DRAFT_DIR)

    args = parser.parse_args()

    make_v3_tables(
        inference_audit_dir=args.inference_audit_dir,
        boosting_dir=args.boosting_dir,
        v2_dir=args.v2_dir,
        out_dir=args.out,
        draft_dir=args.draft_dir,
    )


if __name__ == "__main__":
    main()
