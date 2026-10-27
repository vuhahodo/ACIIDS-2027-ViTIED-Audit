#!/usr/bin/env python3
"""
macro_within_creator.py — Reusable macro within-creator metric evaluation.

Specifications from gemini_addendum_macro_metric_and_G18.md:
- Eligible test creator: >= 5 test posts in that seed's test set, nonconstant held-out y1,
  and nonconstant predictions for evaluated model(s).
- Paired comparison eligibility: intersection of eligible creators of candidate and comparator models.
- For each eligible creator: compute Spearman rho (and Kendall tau, all-pairs accuracy).
- Macro mean: unweighted average of creator-level metrics within each outer seed.
- 5-seed estimate: average of the seed-level macro means.
- Inference for primary paired contrast: 2,000-draw creator-cluster percentile bootstrap (seed 42)
  resampling unique creators jointly across seed appearances (creators drawn k times count k times).
- Confidence intervals: 95% and Bonferroni (1 - alpha/m) where m is the primary family size.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau
from collections import Counter
from typing import List, Dict, Any, Tuple


def compute_all_pairs_accuracy(y_true: np.ndarray, pred: np.ndarray) -> float:
    """Compute pairwise ranking accuracy over all discordant label pairs."""
    n = len(y_true)
    if n < 2:
        return np.nan
    scores = []
    for i in range(n):
        for j in range(i + 1, n):
            dy = y_true[i] - y_true[j]
            if dy == 0:
                continue
            dp = pred[i] - pred[j]
            if dy * dp > 0:
                scores.append(1.0)
            elif dp == 0:
                scores.append(0.5)
            else:
                scores.append(0.0)
    if len(scores) == 0:
        return np.nan
    return float(np.mean(scores))


def evaluate_macro_within_creator(
    df_row_preds: pd.DataFrame,
    pred_col_a: str,
    pred_col_b: str | None = None,
    y_col: str = "y_true",
    creator_col: str = "creator",
    seed_col: str = "seed",
    seeds: List[int] | None = None,
    n_boot: int = 2000,
    boot_seed: int = 42,
    bonferroni_family_size: int = 2,
    min_posts: int = 5,
) -> Dict[str, Any]:
    """
    Evaluate macro within-creator metrics on row predictions.
    If pred_col_b is None, evaluates single model pred_col_a.
    If pred_col_b is provided, evaluates paired difference (pred_col_a minus pred_col_b).
    """
    if seeds is None:
        seeds = sorted(df_row_preds[seed_col].unique())

    # Pre-calculate creator metrics per seed
    # Record: seed -> creator -> {n_posts, y_var, pred_a_var, (pred_b_var), rho_a, (rho_b), tau_a, acc_a, ...}
    seed_creator_stats = {s: {} for s in seeds}
    all_creators_set = set(df_row_preds[creator_col].unique())

    for s in seeds:
        df_s = df_row_preds[df_row_preds[seed_col] == s]
        for c, grp in df_s.groupby(creator_col):
            n_p = len(grp)
            if n_p < min_posts:
                continue
            y_vals = grp[y_col].values
            p_a_vals = grp[pred_col_a].values
            
            # Nonconstant checks
            if np.all(y_vals == y_vals[0]):
                continue
            if np.all(p_a_vals == p_a_vals[0]):
                continue

            # Paired check if B is provided
            if pred_col_b is not None:
                p_b_vals = grp[pred_col_b].values
                if np.all(p_b_vals == p_b_vals[0]):
                    continue
                r_b, _ = spearmanr(y_vals, p_b_vals)
                t_b, _ = kendalltau(y_vals, p_b_vals)
                acc_b = compute_all_pairs_accuracy(y_vals, p_b_vals)
            else:
                p_b_vals = None
                r_b, t_b, acc_b = np.nan, np.nan, np.nan

            r_a, _ = spearmanr(y_vals, p_a_vals)
            t_a, _ = kendalltau(y_vals, p_a_vals)
            acc_a = compute_all_pairs_accuracy(y_vals, p_a_vals)

            seed_creator_stats[s][c] = {
                "n_posts": n_p,
                "rho_a": r_a,
                "tau_a": t_a,
                "acc_a": acc_a,
                "rho_b": r_b,
                "tau_b": t_b,
                "acc_b": acc_b,
                "diff_rho": r_a - r_b if pred_col_b is not None else np.nan,
                "diff_tau": t_a - t_b if pred_col_b is not None else np.nan,
                "diff_acc": acc_a - acc_b if pred_col_b is not None else np.nan,
            }

    # Seed-level summaries
    seed_metrics = []
    for s in seeds:
        stats = seed_creator_stats[s]
        n_eligible = len(stats)
        if n_eligible == 0:
            seed_metrics.append({
                "seed": s, "n_eligible_creators": 0, "n_eligible_posts": 0,
                "macro_rho_a": np.nan, "macro_rho_b": np.nan, "diff_rho": np.nan,
                "macro_tau_a": np.nan, "diff_tau": np.nan,
                "macro_acc_a": np.nan, "diff_acc": np.nan,
            })
            continue

        n_posts_total = sum(v["n_posts"] for v in stats.values())
        m_rho_a = float(np.mean([v["rho_a"] for v in stats.values()]))
        m_tau_a = float(np.mean([v["tau_a"] for v in stats.values()]))
        m_acc_a = float(np.mean([v["acc_a"] for v in stats.values()]))

        if pred_col_b is not None:
            m_rho_b = float(np.mean([v["rho_b"] for v in stats.values()]))
            d_rho = float(np.mean([v["diff_rho"] for v in stats.values()]))
            d_tau = float(np.mean([v["diff_tau"] for v in stats.values()]))
            d_acc = float(np.mean([v["diff_acc"] for v in stats.values()]))
        else:
            m_rho_b, d_rho, d_tau, d_acc = np.nan, np.nan, np.nan, np.nan

        seed_metrics.append({
            "seed": s,
            "n_eligible_creators": n_eligible,
            "n_eligible_posts": n_posts_total,
            "macro_rho_a": m_rho_a,
            "macro_rho_b": m_rho_b,
            "diff_rho": d_rho,
            "macro_tau_a": m_tau_a,
            "diff_tau": d_tau,
            "macro_acc_a": m_acc_a,
            "diff_acc": d_acc,
        })

    df_seed_metrics = pd.DataFrame(seed_metrics)
    mean_eligible_creators = float(df_seed_metrics["n_eligible_creators"].mean())
    mean_eligible_posts = float(df_seed_metrics["n_eligible_posts"].mean())

    if pred_col_b is not None:
        point_estimate = float(df_seed_metrics["diff_rho"].mean())
        mean_tau_diff = float(df_seed_metrics["diff_tau"].mean())
        mean_acc_diff = float(df_seed_metrics["diff_acc"].mean())
    else:
        point_estimate = float(df_seed_metrics["macro_rho_a"].mean())
        mean_tau_diff = float(df_seed_metrics["macro_tau_a"].mean())
        mean_acc_diff = float(df_seed_metrics["macro_acc_a"].mean())

    # 2,000-draw creator-cluster bootstrap
    rng = np.random.RandomState(boot_seed)
    unique_creators = np.array(sorted(all_creators_set))
    n_unique = len(unique_creators)

    boot_estimates = []
    for _ in range(n_boot):
        draw_sample = rng.choice(unique_creators, size=n_unique, replace=True)
        draw_counts = Counter(draw_sample)

        draw_seed_diffs = []
        for s in seeds:
            stats = seed_creator_stats[s]
            weighted_num = 0.0
            weighted_den = 0
            for c, k in draw_counts.items():
                if c in stats:
                    val = stats[c]["diff_rho"] if pred_col_b is not None else stats[c]["rho_a"]
                    weighted_num += k * val
                    weighted_den += k
            if weighted_den > 0:
                draw_seed_diffs.append(weighted_num / weighted_den)
            else:
                # Fallback to unweighted seed mean if no eligible drawn in that seed
                draw_seed_diffs.append(df_seed_metrics.loc[df_seed_metrics["seed"] == s, "diff_rho" if pred_col_b is not None else "macro_rho_a"].values[0])

        boot_estimates.append(np.mean(draw_seed_diffs))

    boot_arr = np.array(boot_estimates)
    ci_95_low = float(np.percentile(boot_arr, 2.5))
    ci_95_high = float(np.percentile(boot_arr, 97.5))

    bonf_alpha = 0.05 / max(bonferroni_family_size, 1)
    bonf_low = float(np.percentile(boot_arr, 100 * (bonf_alpha / 2.0)))
    bonf_high = float(np.percentile(boot_arr, 100 * (1.0 - bonf_alpha / 2.0)))

    return {
        "pred_a": pred_col_a,
        "pred_b": pred_col_b,
        "is_paired": pred_col_b is not None,
        "point_estimate": point_estimate,
        "boot_mean": float(np.mean(boot_arr)),
        "boot_se": float(np.std(boot_arr, ddof=1)),
        "ci_95_low": ci_95_low,
        "ci_95_high": ci_95_high,
        "bonferroni_low": bonf_low,
        "bonferroni_high": bonf_high,
        "bonferroni_level": 1.0 - bonf_alpha,
        "mean_eligible_creators": mean_eligible_creators,
        "mean_eligible_posts": mean_eligible_posts,
        "secondary_tau": mean_tau_diff,
        "secondary_all_pairs_acc": mean_acc_diff,
        "df_seed_metrics": df_seed_metrics,
    }
