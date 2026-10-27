#!/usr/bin/env python3
"""
Task B83: Inference and Threshold Audit (Task G2)
Part of RIVF / ACIIDS 2027 benchmark repair & verification suite.

Outputs saved to paper_upgrade/artifacts/inference_audit/:
1. contrast_estimands.csv
   Side-by-side comparison of:
   (i)   unresampled pooled difference rho(cand) - rho(base)
   (ii)  difference of seed means
   (iii) mean of 2,000 paired creator-cluster bootstrap draws
   (iv)  95% creator-cluster percentile CI [ci_95_lower, ci_95_upper]
   Discrepancy: (iii) - (i) and (iii) - (ii).
   Bonferroni-adjusted (97.5% coverage, alpha=0.025) percentile interval
   for declared primary family {B-A, B_E5-B}.
2. threshold_table.csv
   Evaluates pooled rho, creator-centred rho, NDCG@10%, P@10% on test creators
   with >=2, >=5, >=10 test videos (models unchanged), reporting eligible
   videos and creators per seed.
3. undefined_counts.csv
   Full accounting of every undefined / NaN correlation or metric.
4. independent_check.csv
   Independent re-derivation of headline numbers directly from raw rows using scipy.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import ndcg_score

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
V2_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2"
OUT_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "inference_audit"

SEEDS = [42, 123, 456, 789, 1010]


# =============================================================================
# Helper Metrics & Bootstrap
# =============================================================================
def compute_precision_top_k(y_true: np.ndarray, y_pred: np.ndarray, k_pct: float = 0.10) -> float:
    """Compute Precision@Top-10%."""
    k = max(1, int(np.ceil(len(y_true) * k_pct)))
    top_k_pred_idx = set(np.argsort(y_pred)[-k:])
    top_k_true_idx = set(np.argsort(y_true)[-k:])
    return len(top_k_pred_idx.intersection(top_k_true_idx)) / k


def compute_ndcg_top_k(y_true: np.ndarray, y_pred: np.ndarray, k_pct: float = 0.10) -> float:
    """Compute NDCG@Top-10%."""
    k = max(1, int(np.ceil(len(y_true) * k_pct)))
    y_t = np.asarray(y_true, dtype=float).reshape(1, -1)
    y_p = np.asarray(y_pred, dtype=float).reshape(1, -1)
    y_t_pos = y_t - np.min(y_t)
    return float(ndcg_score(y_t_pos, y_p, k=k))


def compute_centered_rho(df_eval: pd.DataFrame, pred_col: str, true_col: str = "y_true", creator_col: str = "user_name") -> float:
    """Center true label and prediction within each creator with >= 2 items, then compute Spearman rho."""
    yc_list, pc_list = [], []
    for _, group in df_eval.groupby(creator_col):
        if len(group) >= 2:
            y = group[true_col].to_numpy(dtype=float)
            p = group[pred_col].to_numpy(dtype=float)
            if np.ptp(y) > 0 and np.ptp(p) > 0:
                yc_list.extend(y - np.mean(y))
                pc_list.extend(p - np.mean(p))
    if len(yc_list) < 3:
        return np.nan
    val, _ = spearmanr(yc_list, pc_list)
    return float(val)


def run_paired_creator_bootstrap_raw(
    df_eval: pd.DataFrame,
    col_base: str,
    col_cand: str,
    n_boot: int = 2000,
    seed: int = 42
) -> np.ndarray:
    """
    Generate n_boot paired creator-cluster bootstrap draws for (col_cand - col_base).
    Returns array of delta values.
    """
    rng = np.random.RandomState(seed)
    creators = df_eval["user_name"].unique()
    n_creators = len(creators)
    creator_idx = {c: np.flatnonzero(df_eval["user_name"].to_numpy() == c) for c in creators}

    y_arr = df_eval["y_true"].to_numpy(dtype=float)
    p_base = df_eval[col_base].to_numpy(dtype=float)
    p_cand = df_eval[col_cand].to_numpy(dtype=float)

    deltas = []
    for _ in range(n_boot):
        sample_c = rng.choice(creators, size=n_creators, replace=True)
        sub_idx = np.concatenate([creator_idx[c] for c in sample_c])
        r_base, _ = spearmanr(y_arr[sub_idx], p_base[sub_idx])
        r_cand, _ = spearmanr(y_arr[sub_idx], p_cand[sub_idx])
        deltas.append(r_cand - r_base)

    return np.array(deltas, dtype=float)


# =============================================================================
# Part 1: Contrast Estimands Audit
# =============================================================================
def audit_contrast_estimands(
    eval_df: pd.DataFrame,
    contrasts_df: pd.DataFrame,
    n_boot: int = 2000,
    boot_seed: int = 42
) -> pd.DataFrame:
    """
    For every contrast in e2_contrasts.csv, compute all four estimands side by side:
    (i)   unresampled pooled delta
    (ii)  difference of seed means
    (iii) mean of bootstrap draws
    (iv)  95% creator-cluster percentile CI
    Plus:
      - discrepancy (iii) - (i)
      - discrepancy (iii) - (ii)
      - Bonferroni 97.5% percentile CI for primary family {B-A, B_E5-B}
    """
    records = []
    for _, row in contrasts_df.iterrows():
        model = row["model"]
        snap = row["snapshot"]
        tgt = row["target"]
        contrast_str = row["contrast"]
        metric = row.get("metric", "pooled_rho")

        sub = eval_df[(eval_df["snapshot"] == snap) & (eval_df["target"] == tgt)].copy().reset_index(drop=True)
        cand, base = contrast_str.split("_minus_")
        col_c = f"pred_{model}_{cand}"
        col_b = f"pred_{model}_{base}"

        if col_c not in sub.columns or col_b not in sub.columns:
            continue

        valid_mask = sub[col_c].notna() & sub[col_b].notna() & sub["y_true"].notna()
        sub_valid = sub[valid_mask].copy().reset_index(drop=True)

        if len(sub_valid) == 0:
            continue

        # (i) Unresampled pooled difference
        rc_pool, _ = spearmanr(sub_valid["y_true"], sub_valid[col_c])
        rb_pool, _ = spearmanr(sub_valid["y_true"], sub_valid[col_b])
        unresampled_pooled_delta = float(rc_pool - rb_pool)

        # (ii) Difference of seed means
        seed_diffs = []
        for s in SEEDS:
            s_df = sub_valid[sub_valid["seed"] == s]
            if len(s_df) > 5:
                rc_s, _ = spearmanr(s_df["y_true"], s_df[col_c])
                rb_s, _ = spearmanr(s_df["y_true"], s_df[col_b])
                seed_diffs.append(rc_s - rb_s)
        diff_seed_means = float(np.mean(seed_diffs)) if seed_diffs else np.nan
        diff_seed_std = float(np.std(seed_diffs, ddof=1)) if len(seed_diffs) > 1 else np.nan

        # (iii) & (iv) Bootstrap
        deltas = run_paired_creator_bootstrap_raw(sub_valid, col_b, col_c, n_boot=n_boot, seed=boot_seed)
        boot_mean_delta = float(np.mean(deltas))
        ci_95_lower = float(np.percentile(deltas, 2.5))
        ci_95_upper = float(np.percentile(deltas, 97.5))

        # Discrepancies
        disc_boot_minus_pooled = float(boot_mean_delta - unresampled_pooled_delta)
        disc_boot_minus_seedmeans = float(boot_mean_delta - diff_seed_means)

        # Primary family check: CatBoost, latest, y1, {B_minus_A, B_E5_minus_B}
        is_primary_family = (
            model == "CatBoost" and snap == "latest" and tgt == "y1" and
            contrast_str in ("B_minus_A", "B_E5_minus_B")
        )
        if is_primary_family:
            # 2 contrasts in primary family -> Bonferroni alpha = 0.05 / 2 = 0.025
            # Two-sided 97.5% coverage: percentiles at 1.25% and 98.75%
            bonf_ci_lower = float(np.percentile(deltas, 1.25))
            bonf_ci_upper = float(np.percentile(deltas, 98.75))
        else:
            bonf_ci_lower = np.nan
            bonf_ci_upper = np.nan

        records.append({
            "model": model,
            "snapshot": snap,
            "target": tgt,
            "contrast": contrast_str,
            "metric": metric,
            "unresampled_pooled_delta": unresampled_pooled_delta,
            "diff_seed_means": diff_seed_means,
            "diff_seed_std": diff_seed_std,
            "boot_mean_delta": boot_mean_delta,
            "ci_95_lower": ci_95_lower,
            "ci_95_upper": ci_95_upper,
            "disc_boot_minus_pooled": disc_boot_minus_pooled,
            "disc_boot_minus_seedmeans": disc_boot_minus_seedmeans,
            "is_primary_family": is_primary_family,
            "bonf_ci_lower": bonf_ci_lower,
            "bonf_ci_upper": bonf_ci_upper,
            "bootstrap_seed": boot_seed,
            "n_boot": n_boot,
            "v2_diff_seed_means": float(row.get("diff_seed_means", np.nan)),
            "v2_mean_delta": float(row.get("mean_delta", np.nan)),
            "v2_ci_95_lower": float(row.get("ci_95_lower", np.nan)),
            "v2_ci_95_upper": float(row.get("ci_95_upper", np.nan)),
        })

    return pd.DataFrame(records)


# =============================================================================
# Part 2: Threshold Audit Table
# =============================================================================
def audit_threshold_table(
    eval_df: pd.DataFrame,
    thresholds: Tuple[int, ...] = (2, 5, 10)
) -> pd.DataFrame:
    """
    Evaluates pooled rho, creator-centred rho, NDCG@10%, P@10% evaluated
    only on test creators with >=2, >=5, >=10 test videos (models unchanged),
    reporting eligible videos and creators per seed.
    Do NOT choose a best threshold.
    """
    records = []

    # Evaluate across all available snapshot and target combinations
    conditions = [
        ("latest", "y1"),
        ("latest", "y2"),
        ("first", "y1"),
    ]

    for snap, tgt in conditions:
        sub = eval_df[(eval_df["snapshot"] == snap) & (eval_df["target"] == tgt)].copy()
        if len(sub) == 0:
            continue

        models_budgets = []
        for col in sub.columns:
            if col.startswith("pred_") and not sub[col].isna().all():
                # Format: pred_{model}_{budget}
                parts = col.split("_", 2)
                if len(parts) == 3:
                    m = parts[1]
                    b = parts[2]
                    models_budgets.append((m, b, col))

        for min_vids in thresholds:
            for model, budget, pred_col in models_budgets:
                seed_res = []
                pooled_eligible_dfs = []

                for s in SEEDS:
                    s_df = sub[sub["seed"] == s]
                    # Count videos per creator in this test seed
                    vc = s_df["user_name"].value_counts()
                    eligible_creators = set(vc[vc >= min_vids].index)
                    eligible_sub = s_df[s_df["user_name"].isin(eligible_creators)].copy()

                    n_cr = len(eligible_creators)
                    n_vd = len(eligible_sub)

                    if n_vd >= 5 and n_cr >= 2:
                        p_rho, _ = spearmanr(eligible_sub["y_true"], eligible_sub[pred_col])
                        c_rho = compute_centered_rho(eligible_sub, pred_col)
                        ndcg = compute_ndcg_top_k(eligible_sub["y_true"].values, eligible_sub[pred_col].values)
                        p10 = compute_precision_top_k(eligible_sub["y_true"].values, eligible_sub[pred_col].values)
                    else:
                        p_rho, c_rho, ndcg, p10 = np.nan, np.nan, np.nan, np.nan

                    seed_res.append({
                        "seed": s, "n_creators": n_cr, "n_videos": n_vd,
                        "pooled_rho": p_rho, "centered_rho": c_rho,
                        "ndcg10": ndcg, "p10": p10
                    })
                    pooled_eligible_dfs.append(eligible_sub)

                all_eligible = pd.concat(pooled_eligible_dfs, ignore_index=True) if pooled_eligible_dfs else pd.DataFrame()
                if len(all_eligible) > 0:
                    unres_pool_rho, _ = spearmanr(all_eligible["y_true"], all_eligible[pred_col])
                    unres_cent_rho = compute_centered_rho(all_eligible, pred_col)
                    unres_ndcg = compute_ndcg_top_k(all_eligible["y_true"].values, all_eligible[pred_col].values)
                    unres_p10 = compute_precision_top_k(all_eligible["y_true"].values, all_eligible[pred_col].values)
                else:
                    unres_pool_rho, unres_cent_rho, unres_ndcg, unres_p10 = np.nan, np.nan, np.nan, np.nan

                rec = {
                    "threshold_min_vids": min_vids,
                    "snapshot": snap,
                    "target": tgt,
                    "model": model,
                    "budget": budget,
                    "n_creators_mean": float(np.mean([x["n_creators"] for x in seed_res])),
                    "n_videos_mean": float(np.mean([x["n_videos"] for x in seed_res])),
                    "pooled_rho_mean": float(np.nanmean([x["pooled_rho"] for x in seed_res])),
                    "pooled_rho_std": float(np.nanstd([x["pooled_rho"] for x in seed_res], ddof=1)),
                    "centered_rho_mean": float(np.nanmean([x["centered_rho"] for x in seed_res])),
                    "centered_rho_std": float(np.nanstd([x["centered_rho"] for x in seed_res], ddof=1)),
                    "ndcg10_mean": float(np.nanmean([x["ndcg10"] for x in seed_res])),
                    "ndcg10_std": float(np.nanstd([x["ndcg10"] for x in seed_res], ddof=1)),
                    "p10_mean": float(np.nanmean([x["p10"] for x in seed_res])),
                    "p10_std": float(np.nanstd([x["p10"] for x in seed_res], ddof=1)),
                    "unresampled_pooled_rho": float(unres_pool_rho),
                    "unresampled_centered_rho": float(unres_cent_rho),
                    "unresampled_ndcg10": float(unres_ndcg),
                    "unresampled_p10": float(unres_p10),
                }
                for x in seed_res:
                    s = x["seed"]
                    rec[f"seed_{s}_n_creators"] = x["n_creators"]
                    rec[f"seed_{s}_n_videos"] = x["n_videos"]
                    rec[f"seed_{s}_pooled_rho"] = x["pooled_rho"]
                    rec[f"seed_{s}_centered_rho"] = x["centered_rho"]
                records.append(rec)

    return pd.DataFrame(records)


# =============================================================================
# Part 3: Undefined Statistics Audit
# =============================================================================
def audit_undefined_statistics(eval_df: pd.DataFrame) -> pd.DataFrame:
    """
    Count and save every undefined / NaN statistic:
    - per-creator correlation evaluations (< 2 items or ptp == 0)
    - threshold filtering (< T videos excluded)
    - missing models/predictions (Ridge on first/y2)
    - bootstrap draws
    Undefined statistics stay missing, never imputed as zero.
    """
    records = []

    # 1. Inspect per-creator Spearman correlations across all available prediction columns
    for (snap, tgt), sub in eval_df.groupby(["snapshot", "target"]):
        pred_cols = [c for c in sub.columns if c.startswith("pred_")]
        for col in pred_cols:
            n_evals = 0
            n_nan = 0
            n_less_than_2 = 0
            n_zero_var_true = 0
            n_zero_var_pred = 0
            n_all_nan_pred = 0

            for (s, creator), c_df in sub.groupby(["seed", "user_name"]):
                n_evals += 1
                if c_df[col].isna().all():
                    n_nan += 1
                    n_all_nan_pred += 1
                    continue
                nv = len(c_df)
                if nv < 2:
                    n_nan += 1
                    n_less_than_2 += 1
                    continue
                ptp_y = np.ptp(c_df["y_true"])
                ptp_p = np.ptp(c_df[col])
                if ptp_y == 0:
                    n_zero_var_true += 1
                    n_nan += 1
                    continue
                if ptp_p == 0:
                    n_zero_var_pred += 1
                    n_nan += 1
                    continue
                r, _ = spearmanr(c_df["y_true"], c_df[col])
                if np.isnan(r):
                    n_nan += 1

            records.append({
                "context": "per_creator_correlation",
                "snapshot": snap,
                "target": tgt,
                "column": col,
                "total_evaluations": n_evals,
                "defined_evaluations": n_evals - n_nan,
                "undefined_count": n_nan,
                "pct_undefined": float(100.0 * n_nan / n_evals) if n_evals > 0 else 0.0,
                "reason_details": (
                    f"less_than_2_vids={n_less_than_2}, zero_var_true={n_zero_var_true}, "
                    f"zero_var_pred={n_zero_var_pred}, all_nan_pred={n_all_nan_pred}"
                )
            })

    # 2. Check threshold eligibility across thresholds (2, 5, 10)
    sub_latest_y1 = eval_df[(eval_df["snapshot"] == "latest") & (eval_df["target"] == "y1")]
    for min_vids in (2, 5, 10):
        tot_creators = 0
        excluded_creators = 0
        tot_vids = 0
        excluded_vids = 0
        for s in SEEDS:
            s_df = sub_latest_y1[sub_latest_y1["seed"] == s]
            vc = s_df["user_name"].value_counts()
            tot_creators += len(vc)
            tot_vids += len(s_df)
            ex_c = vc[vc < min_vids]
            excluded_creators += len(ex_c)
            excluded_vids += ex_c.sum()

        records.append({
            "context": f"threshold_filtering_min_{min_vids}",
            "snapshot": "latest",
            "target": "y1",
            "column": "user_name_eligibility",
            "total_evaluations": tot_creators,
            "defined_evaluations": tot_creators - excluded_creators,
            "undefined_count": excluded_creators,
            "pct_undefined": float(100.0 * excluded_creators / tot_creators),
            "reason_details": f"creators with < {min_vids} test videos ({excluded_vids} excluded videos out of {tot_vids})"
        })

    # 3. Creator bootstrap resampling undefined check (for primary contrast)
    deltas = run_paired_creator_bootstrap_raw(
        sub_latest_y1, "pred_CatBoost_A", "pred_CatBoost_B", n_boot=2000, seed=42
    )
    nan_boot_draws = int(np.isnan(deltas).sum())
    records.append({
        "context": "bootstrap_resampling_primary_contrast",
        "snapshot": "latest",
        "target": "y1",
        "column": "CatBoost_B_minus_A_bootstrap_draws",
        "total_evaluations": 2000,
        "defined_evaluations": 2000 - nan_boot_draws,
        "undefined_count": nan_boot_draws,
        "pct_undefined": float(100.0 * nan_boot_draws / 2000),
        "reason_details": "paired creator-cluster bootstrap draws producing NaN correlation"
    })

    return pd.DataFrame(records)


# =============================================================================
# Part 4: Independent Headline Verification
# =============================================================================
def audit_independent_check(eval_df: pd.DataFrame) -> pd.DataFrame:
    """
    Independently verify 3 headline numbers (plus key contrasts) from raw rows
    independently of task_b72 code paths using standard scipy.stats.spearmanr.
    """
    sub_primary = eval_df[(eval_df["snapshot"] == "latest") & (eval_df["target"] == "y1")].copy()

    records = []

    # Headline 1: CatBoost Budget A pooled rho (seed mean)
    # Headline 2: CatBoost Budget B pooled rho (seed mean)
    # Headline 3: CatBoost Budget B_E5 pooled rho (seed mean)
    for b in ("A", "B", "B_E5"):
        col = f"pred_CatBoost_{b}"
        seed_rhos = []
        for s in SEEDS:
            s_df = sub_primary[sub_primary["seed"] == s]
            r, _ = spearmanr(s_df["y_true"], s_df[col])
            seed_rhos.append(float(r))
        mean_rho = float(np.mean(seed_rhos))
        sd_rho = float(np.std(seed_rhos, ddof=1))
        pool_full, _ = spearmanr(sub_primary["y_true"], sub_primary[col])

        tex_val = {"A": "0.361", "B": "0.388", "B_E5": "0.426"}[b]
        records.append({
            "item_name": f"Headline_Performance_CatBoost_{b}",
            "metric": "seed_mean_pooled_rho",
            "independent_computed_val": mean_rho,
            "independent_formatted": f"{mean_rho:.3f}",
            "tex_manuscript_val": tex_val,
            "match": f"{mean_rho:.3f}" == tex_val,
            "seed_rhos": str([round(x, 4) for x in seed_rhos]),
            "seed_std": sd_rho,
            "unresampled_pooled_rho": float(pool_full),
            "note": f"Independently verified with scipy.stats.spearmanr on raw rows (N={len(sub_primary)})"
        })

    # Headline Contrasts
    pairs = [
        ("B_minus_A", "pred_CatBoost_B", "pred_CatBoost_A", "+0.027"),
        ("B_E5_minus_B", "pred_CatBoost_B_E5", "pred_CatBoost_B", "+0.038"),
        ("B_E5_minus_A", "pred_CatBoost_B_E5", "pred_CatBoost_A", "+0.065")
    ]
    for c_name, col_c, col_b, tex_val in pairs:
        seed_diffs = []
        for s in SEEDS:
            s_df = sub_primary[sub_primary["seed"] == s]
            rc, _ = spearmanr(s_df["y_true"], s_df[col_c])
            rb, _ = spearmanr(s_df["y_true"], s_df[col_b])
            seed_diffs.append(float(rc - rb))
        mean_diff = float(np.mean(seed_diffs))
        sd_diff = float(np.std(seed_diffs, ddof=1))

        # Unresampled pooled
        rc_p, _ = spearmanr(sub_primary["y_true"], sub_primary[col_c])
        rb_p, _ = spearmanr(sub_primary["y_true"], sub_primary[col_b])
        unres_diff = float(rc_p - rb_p)

        records.append({
            "item_name": f"Headline_Contrast_{c_name}",
            "metric": "diff_of_seed_means",
            "independent_computed_val": mean_diff,
            "independent_formatted": f"{mean_diff:+.3f}",
            "tex_manuscript_val": tex_val,
            "match": f"{mean_diff:+.3f}" == tex_val,
            "seed_rhos": str([round(x, 4) for x in seed_diffs]),
            "seed_std": sd_diff,
            "unresampled_pooled_rho": unres_diff,
            "note": "Independently verified paired difference of seed means on raw rows"
        })

    return pd.DataFrame(records)


# =============================================================================
# Main Entry Point
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description="Task B83: Inference and Threshold Audit (G2)")
    parser.add_argument("--v2-dir", type=Path, default=V2_DIR, help="Path to standard_ab_v2 directory")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR, help="Path to output directory")
    parser.add_argument("--n-boot", type=int, default=2000, help="Number of bootstrap draws (default 2000)")
    parser.add_argument("--boot-seed", type=int, default=42, help="Seed for creator bootstrap (default 42)")
    args = parser.parse_args()

    v2_dir = args.v2_dir
    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Running Task B83: Inference & Threshold Audit ===", flush=True)
    print(f"Input V2 Directory: {v2_dir}", flush=True)
    print(f"Output Directory:   {out_dir}", flush=True)

    # 1. Load inputs
    eval_csv = v2_dir / "e2_row_predictions.csv"
    contrasts_csv = v2_dir / "e2_contrasts.csv"

    if not eval_csv.exists() or not contrasts_csv.exists():
        raise FileNotFoundError(f"Missing required V2 files: {eval_csv} or {contrasts_csv}")

    print(f"Loading {eval_csv.name} and {contrasts_csv.name}...", flush=True)
    eval_df = pd.read_csv(eval_csv)
    contrasts_df = pd.read_csv(contrasts_csv)

    # Part 1: Contrast Estimands
    print("\n--- Part 1: Recomputing Contrast Estimands ---", flush=True)
    df_estimands = audit_contrast_estimands(eval_df, contrasts_df, n_boot=args.n_boot, boot_seed=args.boot_seed)
    estimands_path = out_dir / "contrast_estimands.csv"
    df_estimands.to_csv(estimands_path, index=False)
    print(f"Saved {len(df_estimands)} rows to {estimands_path}", flush=True)

    # Part 2: Threshold Table
    print("\n--- Part 2: Threshold Table (>=2, >=5, >=10) ---", flush=True)
    df_thresh = audit_threshold_table(eval_df, thresholds=(2, 5, 10))
    thresh_path = out_dir / "threshold_table.csv"
    df_thresh.to_csv(thresh_path, index=False)
    print(f"Saved {len(df_thresh)} rows to {thresh_path}", flush=True)

    # Part 3: Undefined Statistics Audit
    print("\n--- Part 3: Undefined Statistics Audit ---", flush=True)
    df_undef = audit_undefined_statistics(eval_df)
    undef_path = out_dir / "undefined_counts.csv"
    df_undef.to_csv(undef_path, index=False)
    print(f"Saved {len(df_undef)} rows to {undef_path}", flush=True)

    # Part 4: Independent Headline Check
    print("\n--- Part 4: Independent Headline Verification ---", flush=True)
    df_check = audit_independent_check(eval_df)
    check_path = out_dir / "independent_check.csv"
    df_check.to_csv(check_path, index=False)
    print(f"Saved {len(df_check)} rows to {check_path}", flush=True)

    print("\n=== Task B83 Completed Successfully ===", flush=True)


if __name__ == "__main__":
    main()
