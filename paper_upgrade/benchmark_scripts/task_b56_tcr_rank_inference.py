#!/usr/bin/env python3
"""Fast & exact creator-cluster bootstrap inference for SOTA Phase 1 TCR-Rank models."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import ndcg_score

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

ART = ROOT / "paper_upgrade" / "artifacts"
IN_DIR = ART / "tcr_rank_pilot"

SCORES = ["pooled_spearman", "creator_centered_spearman", "ndcg_top10pct", "precision_top10pct"]

MODELS = [
    "Budget_B", "Budget_D", "PairLogit_Raw", "Tail_Classifier",
    "Naive_Fusion_b33", "CC_Residual", "TCR_Rank", "TCR_Full"
]

COMPARISONS = [
    ("Naive_Fusion_b33", "Budget_D"),
    ("Naive_Fusion_b33", "Budget_B"),
    ("TCR_Full", "Budget_D"),
    ("TCR_Full", "Budget_B"),
    ("TCR_Rank", "Budget_D"),
    ("TCR_Rank", "Budget_B"),
    ("PairLogit_Raw", "Budget_D"),
    ("Tail_Classifier", "Budget_D"),
    ("Budget_D", "Budget_B"),
]


def fast_center_by_group(vals: np.ndarray, group_codes: np.ndarray, n_groups: int) -> np.ndarray:
    sums = np.bincount(group_codes, weights=vals, minlength=n_groups)
    counts = np.bincount(group_codes, minlength=n_groups)
    means = np.zeros(n_groups, dtype=float)
    valid = counts > 0
    means[valid] = sums[valid] / counts[valid]
    return vals - means[group_codes]


def compute_metrics_fast(y: np.ndarray, p: np.ndarray, group_codes: np.ndarray, n_groups: int, centered_y: np.ndarray) -> np.ndarray:
    k = max(1, int(np.ceil(0.10 * len(y))))
    centered_p = fast_center_by_group(p, group_codes, n_groups)
    pred_top = set(np.argsort(p)[-k:])
    true_top = set(np.argsort(y)[-k:])
    
    # rank correlation
    r_pooled = float(spearmanr(y, p).statistic)
    r_within = float(spearmanr(centered_y, centered_p).statistic)
    ndcg = float(ndcg_score((y - y.min()).reshape(1, -1), p.reshape(1, -1), k=k))
    prec = len(pred_top & true_top) / k
    return np.array([r_pooled, r_within, ndcg, prec], dtype=float)


def build_wide() -> pd.DataFrame:
    raw = pd.read_csv(IN_DIR / "tcr_row_predictions.csv")
    assert raw.groupby(["seed", "model", "row_id"]).size().eq(1).all()
    keys = ["seed", "row_id", "user_name", "y_true"]
    wide = raw.pivot(index=keys, columns="model", values="y_pred").reset_index()
    assert not wide.isna().any().any()
    return wide


def run_inference(n_boot: int = 1000, seed: int = 20261019) -> None:
    t0 = time.time()
    print(f"Loading predictions from {IN_DIR / 'tcr_row_predictions.csv'}...", flush=True)
    wide = build_wide()
    creators = np.sort(wide.user_name.unique())
    n_creators = len(creators)
    blocks = wide.groupby("user_name").indices
    seeds = sorted(wide.seed.unique())

    # Observed point estimates
    observed_scores = {m: [] for m in MODELS}
    for s in seeds:
        f = wide[wide.seed == s]
        y = f.y_true.to_numpy(float)
        creator_series = pd.Categorical(f.user_name, categories=creators)
        group_codes = creator_series.codes
        centered_y = fast_center_by_group(y, group_codes, n_creators)
        for m in MODELS:
            p = f[m].to_numpy(float)
            observed_scores[m].append(compute_metrics_fast(y, p, group_codes, n_creators, centered_y))
    
    observed_mean = {m: np.mean(observed_scores[m], axis=0) for m in MODELS}

    print(f"Running vectorized creator-cluster bootstrap ({n_boot} draws, {n_creators} creators across {len(seeds)} seeds)...", flush=True)
    rng = np.random.default_rng(seed)

    # bootstrap tensor: shape (n_boot, len(MODELS), len(SCORES))
    boot_model_scores = np.zeros((n_boot, len(MODELS), len(SCORES)), dtype=float)

    for b in range(n_boot):
        if (b + 1) % 100 == 0 or b == 0:
            print(f"  Bootstrap progress: {b + 1}/{n_boot} (elapsed: {time.time() - t0:.1f}s)", flush=True)
        
        selected = pd.Series(rng.choice(creators, size=n_creators, replace=True)).value_counts()
        indices = np.concatenate([np.tile(blocks[c], int(mult)) for c, mult in selected.items()])
        sampled = wide.iloc[indices]

        # For each seed in sampled
        seed_scores = {m: [] for m in MODELS}
        for s in seeds:
            f = sampled[sampled.seed == s]
            y = f.y_true.to_numpy(float)
            creator_series = pd.Categorical(f.user_name, categories=creators)
            group_codes = creator_series.codes
            centered_y = fast_center_by_group(y, group_codes, n_creators)
            for m in MODELS:
                p = f[m].to_numpy(float)
                seed_scores[m].append(compute_metrics_fast(y, p, group_codes, n_creators, centered_y))
        
        for idx_m, m in enumerate(MODELS):
            boot_model_scores[b, idx_m, :] = np.mean(seed_scores[m], axis=0)

    # Compute comparisons
    model_idx_map = {m: i for i, m in enumerate(MODELS)}
    rows = []
    for proposed, baseline in COMPARISONS:
        i_prop = model_idx_map[proposed]
        i_base = model_idx_map[baseline]
        obs_diff = observed_mean[proposed] - observed_mean[baseline]
        boot_diffs = boot_model_scores[:, i_prop, :] - boot_model_scores[:, i_base, :]

        for j, metric in enumerate(SCORES):
            ci_low = np.nanquantile(boot_diffs[:, j], 0.025)
            ci_high = np.nanquantile(boot_diffs[:, j], 0.975)
            p_val = 2 * min(np.mean(boot_diffs[:, j] <= 0), np.mean(boot_diffs[:, j] >= 0))
            rows.append({
                "proposed": proposed,
                "baseline": baseline,
                "metric": metric,
                "estimate": obs_diff[j],
                "bootstrap_sd": np.nanstd(boot_diffs[:, j]),
                "ci95_low": ci_low,
                "ci95_high": ci_high,
                "bootstrap_mean": np.nanmean(boot_diffs[:, j]),
                "p_value_approx": min(1.0, p_val),
                "n_creators": n_creators,
                "n_boot": n_boot
            })

    df_res = pd.DataFrame(rows)
    out_file = IN_DIR / "tcr_paired_creator_bootstrap.csv"
    df_res.to_csv(out_file, index=False)
    print("\n" + "=" * 90, flush=True)
    print(f"BOOTSTRAP INFERENCE SUMMARY (95% CREATOR-CLUSTER CI, {n_boot} DRAWS, TOTAL TIME: {time.time() - t0:.1f}s)", flush=True)
    print("=" * 90, flush=True)
    cols = ["proposed", "baseline", "metric", "estimate", "ci95_low", "ci95_high", "p_value_approx"]
    print(df_res[cols].round(5).to_string(index=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-boot", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261019)
    args = parser.parse_args()
    run_inference(args.n_boot, args.seed)
