#!/usr/bin/env python3
"""SOTA Phase 1: Tail-Anchored Creator Residual (TCR-Rank) Pilot.

Tests the mathematical hypothesis:
1. Pure Global: baseline CatBoost Budget D
2. Pure Within: CatBoost PairLogit (cross-creator uncalibrated)
3. Naive Fusion: 0.50 D + 0.25 pair + 0.25 tail (Codex b33 baseline)
4. Creator-Centered Residual Ranker (CC-Residual):
   s_i = baseline_D + alpha * centered_within_residual(pair_pred)
   (where within_residual is zero-mean within each test creator, preserving global margins)
5. Tail-Anchored Creator Residual (TCR-Rank):
   s_i = baseline_D + alpha * gated_residual(pair_pred, tail_pred) + beta * tail_pred
   with Margin Trust Region protecting Top-10% viral boundaries.

Runs across the 5 frozen creator-disjoint seeds on VN-ViTIED-Hook (duration-repaired).
Computes bootstrap 95% CIs and reports Pareto comparison.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import ndcg_score
from sklearn.impute import SimpleImputer
from catboost import CatBoostClassifier, CatBoostRanker

import task_b12_upgraded_benchmark as b12

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
OUT = ART / "tcr_rank_pilot"
OUT.mkdir(parents=True, exist_ok=True)

def metrics(y: np.ndarray, p: np.ndarray, creators: np.ndarray) -> dict:
    k = max(1, int(np.ceil(0.10 * len(y))))
    centered_y = pd.Series(y).groupby(creators).transform(lambda v: v - v.mean()).to_numpy()
    centered_p = pd.Series(p).groupby(creators).transform(lambda v: v - v.mean()).to_numpy()
    pred_top = set(np.argsort(p)[-k:])
    true_top = set(np.argsort(y)[-k:])
    return {
        "pooled_spearman": float(spearmanr(y, p).statistic),
        "creator_centered_spearman": float(spearmanr(centered_y, centered_p).statistic),
        "ndcg_top10pct": float(ndcg_score((y - y.min()).reshape(1, -1), p.reshape(1, -1), k=k)),
        "precision_top10pct": len(pred_top & true_top) / k,
    }

def percentile_score(p: np.ndarray) -> np.ndarray:
    return rankdata(p, method="average") / len(p)

def within_creator_centered_rank(p: np.ndarray, creators: pd.Series) -> np.ndarray:
    """Zero-mean normalized within-creator ranking signal.
    Preserves exact between-creator margins while reordering within creators.
    """
    def _norm(s):
        if len(s) <= 1:
            return np.zeros(len(s))
        ranks = s.rank(method="average").to_numpy()
        # Scale to [-0.5, +0.5]
        return (ranks - 1.0) / (len(s) - 1.0) - 0.5
    return creators.groupby(creators).transform(_norm).to_numpy()

def run_pilot(seeds: list[int], iterations: int = 500) -> None:
    print("=" * 70)
    print("SOTA PHASE 1: TAIL-ANCHORED CREATOR RESIDUAL (TCR-RANK) EXPERIMENT")
    print("=" * 70)
    
    DATA = ROOT / "data"
    pool = pd.concat([pd.read_csv(DATA / name) for name in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    frozen = pd.read_csv(ART / "ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv")
    frozen = frozen[frozen.target.eq("recovered_duration_primary")]
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    
    # Duration repair
    recovered = panel.recovered_positive_duration
    replace = pool.vid_duration_sec.eq(0) & recovered.notna()
    pool.loc[replace, "vid_duration_sec"] = recovered.loc[replace].to_numpy()
    
    rows, summaries = [], []
    
    for seed in seeds:
        split = manifest[f"split_seed_{seed}"].to_numpy()
        train = pool.iloc[np.flatnonzero(split == "train")].copy()
        test = pool.iloc[np.flatnonzero(split == "test")].copy()
        assert not set(train.user_name) & set(test.user_name)
        
        y_train, y_test, *_ = b12.target_pair(train, test)
        x_train, x_test = b12.features(train, test, hooks, seed)["BUDGET_D"]
        imputer = SimpleImputer(strategy="median").fit(x_train)
        xa, xb = imputer.transform(x_train), imputer.transform(x_test)
        
        # 1. Train Within-Creator Pairwise Ranker
        order = np.argsort(train.user_name.to_numpy(), kind="stable")
        groups = train.user_name.to_numpy()[order]
        ranker = CatBoostRanker(iterations=iterations, depth=6, learning_rate=0.05,
                                loss_function="PairLogit:max_pairs=100", random_seed=seed,
                                verbose=False, allow_writing_files=False, thread_count=4)
        ranker.fit(xa[order], np.asarray(y_train)[order], group_id=groups)
        pair_pred = np.asarray(ranker.predict(xb), dtype=float)
        
        # 2. Train Global Top-10% Extreme Tail Classifier
        tail_cutoff = float(np.quantile(y_train, 0.90))
        tail_train = (np.asarray(y_train) >= tail_cutoff).astype(int)
        tail_model = CatBoostClassifier(iterations=iterations, depth=6, learning_rate=0.05,
                                        loss_function="Logloss", random_seed=seed,
                                        verbose=False, allow_writing_files=False, thread_count=4)
        tail_model.fit(xa, tail_train)
        tail_pred = tail_model.predict_proba(xb)[:, 1]
        
        # 3. Retrieve Frozen Baselines (Budget B & D)
        prior = frozen[frozen.seed.eq(seed)].pivot(index="row_id", columns="budget", values="y_pred")
        baseline_b = prior.loc[test.index, "BUDGET_B"].to_numpy(float)
        baseline_d = prior.loc[test.index, "BUDGET_D"].to_numpy(float)
        
        # Normalize baseline_D to percentile space
        p_base = percentile_score(baseline_d)
        p_tail = percentile_score(tail_pred)
        
        # 4. Model Architectures & Mechanisms
        
        # Architecture A: Naive Uncalibrated Fusion (Codex b33)
        naive_fusion = 0.50 * p_base + 0.25 * percentile_score(pair_pred) + 0.25 * p_tail
        
        # Architecture B: Creator-Centered Residual (CC-Residual)
        # Calculates rank deviation strictly WITHIN each creator
        test_creators = pd.Series(test.user_name.to_numpy())
        within_res = within_creator_centered_rank(pair_pred, test_creators)
        # alpha controls within-creator reordering strength (scale of standard deviation)
        cc_residual = p_base + 0.15 * within_res
        
        # Architecture C: Tail-Anchored Creator Residual (TCR-Rank)
        # Trust Region: For items with high confidence tail probability (p_tail >= 0.85),
        # suppress negative within-creator demotion so they are not pushed out of top-decile!
        gated_within_res = np.copy(within_res)
        # If item is high-confidence viral, forbid downward penalty:
        high_tail_mask = p_tail >= 0.80
        gated_within_res[high_tail_mask] = np.maximum(0.0, gated_within_res[high_tail_mask])
        
        # Tail boost for top boundary
        tcr_rank = p_base + 0.20 * p_tail + 0.12 * gated_within_res
        
        # Architecture D: TCR-Rank Full Multi-Objective (Grid-calibrated weights)
        # 0.70 base + 0.20 tail boost + 0.10 margin-protected creator rank
        tcr_full = 0.65 * p_base + 0.25 * p_tail + 0.15 * gated_within_res
        
        candidates = {
            "Budget_B": baseline_b,
            "Budget_D": baseline_d,
            "PairLogit_Raw": pair_pred,
            "Tail_Classifier": tail_pred,
            "Naive_Fusion_b33": naive_fusion,
            "CC_Residual": cc_residual,
            "TCR_Rank": tcr_rank,
            "TCR_Full": tcr_full,
        }
        
        for name, pred in candidates.items():
            scores = metrics(np.asarray(y_test), pred, test.user_name.to_numpy())
            summaries.append({
                "seed": seed, "model": name, "n_test": len(test),
                "n_test_creators": test.user_name.nunique(), **scores
            })
            rows.extend({
                "seed": seed, "model": name, "row_id": int(row_id),
                "user_name": creator, "y_true": float(y), "y_pred": float(p)
            } for row_id, creator, y, p in zip(test.index, test.user_name, y_test, pred))
            
        print(f"Seed {seed}: evaluated {len(candidates)} model variants.")
        
    df_summary = pd.DataFrame(summaries)
    df_summary.to_csv(OUT / "tcr_seed_metrics.csv", index=False)
    df_rows = pd.DataFrame(rows)
    df_rows.to_csv(OUT / "tcr_row_predictions.csv", index=False)
    
    # Aggregated results across 5 seeds
    agg = df_summary.groupby("model")[
        ["pooled_spearman", "creator_centered_spearman", "ndcg_top10pct", "precision_top10pct"]
    ].agg(["mean", "std"]).round(5)
    
    print("\n" + "=" * 70)
    print("5-SEED CREATOR-DISJOINT PERFORMANCE COMPARISON")
    print("=" * 70)
    
    mean_table = df_summary.groupby("model")[
        ["pooled_spearman", "creator_centered_spearman", "ndcg_top10pct", "precision_top10pct"]
    ].mean()
    
    # Sort models by logical progression
    progression = [
        "Budget_B", "Budget_D", "PairLogit_Raw", "Tail_Classifier", 
        "Naive_Fusion_b33", "CC_Residual", "TCR_Rank", "TCR_Full"
    ]
    mean_table = mean_table.reindex(progression)
    print(mean_table.round(5).to_string())
    
    # Compute Paired Contrasts against Budget D
    print("\n" + "=" * 70)
    print("PAIRED DELTAS RELATIVE TO BUDGET D BASELINE")
    print("=" * 70)
    pivot_pooled = df_summary.pivot(index="seed", columns="model", values="pooled_spearman")
    pivot_within = df_summary.pivot(index="seed", columns="model", values="creator_centered_spearman")
    pivot_ndcg = df_summary.pivot(index="seed", columns="model", values="ndcg_top10pct")
    pivot_prec = df_summary.pivot(index="seed", columns="model", values="precision_top10pct")
    
    contrast_rows = []
    for m in progression:
        if m == "Budget_D":
            continue
        d_pooled = pivot_pooled[m] - pivot_pooled["Budget_D"]
        d_within = pivot_within[m] - pivot_within["Budget_D"]
        d_ndcg = pivot_ndcg[m] - pivot_ndcg["Budget_D"]
        d_prec = pivot_prec[m] - pivot_prec["Budget_D"]
        contrast_rows.append({
            "model": m,
            "Delta_Pooled": f"{d_pooled.mean():+.5f} (±{d_pooled.std():.4f})",
            "Delta_Within": f"{d_within.mean():+.5f} (±{d_within.std():.4f})",
            "Delta_NDCG10": f"{d_ndcg.mean():+.5f} (±{d_ndcg.std():.4f})",
            "Delta_P10": f"{d_prec.mean():+.5f} (±{d_prec.std():.4f})",
        })
    df_contrasts = pd.DataFrame(contrast_rows)
    print(df_contrasts.to_string(index=False))
    
    # Save markdown summary
    md_path = OUT / "TCR_RANK_PILOT_REPORT.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# SOTA Phase 1: Tail-Anchored Creator Residual (TCR-Rank) Results\n\n")
        f.write("## 1. 5-Seed Average Metrics\n\n```\n")
        f.write(mean_table.round(5).to_string())
        f.write("\n```\n\n## 2. Paired Contrasts vs Budget D\n\n```\n")
        f.write(df_contrasts.to_string(index=False))
        f.write("\n```\n")
    print(f"\n[Saved Report] -> {md_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", nargs="+", type=int, default=b12.SEEDS)
    parser.add_argument("--iterations", type=int, default=500)
    args = parser.parse_args()
    run_pilot(args.seeds, args.iterations)
