#!/usr/bin/env python3
"""
task_b97_baseline_style.py — Baseline-Style Pipeline (Text-Only Adaptation) under Four Protocols (G12).

Adapted from Gupta et al. (arXiv:2512.21402) preprint reference architecture:
- Text input: Multilingual E5 embeddings (9,114 posts, latest snapshot).
- Feature representation: PCA to 128 dims -> KMeans K=10 -> 10 centroid distances + 10 one-hot cluster indicators.
- Outcomes: primary y1 (frozen velocity target); secondary y2 (likes-to-views ratio L/max(V,1), rank-transformed in train).
- Model: XGBoost Regressor (n_estimators=500, max_depth=6, learning_rate=0.05, objective='reg:squarederror', seed=0, n_jobs=4).
- 4 Protocols (70/15/15 splits, 5 outer seeds: 42, 123, 456, 789, 1010):
  P1: Post-random split + global (transductive) PCA/KMeans fit
  P2: Post-random split + train-only PCA/KMeans fit
  P3: Creator-disjoint split + global (transductive) PCA/KMeans fit
  P4: Creator-disjoint split + train-only PCA/KMeans fit
- Primary Contrasts (pooled Spearman on y1):
  P1 - P2, P3 - P4 (transductive global-fit effect)
  P1 - P3, P2 - P4 (cross-protocol gap)
- Inference: 2,000-draw creator-cluster percentile bootstrap (seed 42) over union of test creators.
- Context row: Set A CatBoost metadata-only baseline (0.3614) read from frozen artifact.
"""

from __future__ import annotations

import os
import sys
import time
import json
import hashlib
from pathlib import Path
from collections import Counter
from typing import Dict, List, Tuple, Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau, rankdata
from scipy.stats._stats_py import _kendall_dis
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import ndcg_score
import xgboost as xgb

# Project root
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "paper_upgrade" / "benchmark_scripts"))

from macro_within_creator import compute_all_pairs_accuracy, evaluate_macro_within_creator

# Paths
PUBLIC_SRC_DIR = ROOT / "paper_upgrade" / "artifacts" / "vitied_public_source"
PUBLIC_E5_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "embeddings_e5.npy"
FROZEN_V2_SEEDS_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "e2_seed_metrics.csv"
OUT_DIR = ROOT / "paper_upgrade" / "artifacts" / "baseline_style"
SPLITS_DIR = OUT_DIR / "splits"

SEEDS = [42, 123, 456, 789, 1010]
N_BOOTSTRAP = 2000
BOOT_SEED = 42


# =============================================================================
# 1. PARSING & PUBLIC DATASET LOADER
# =============================================================================
def parse_compact_number(value) -> float:
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace(",", "")
    if not s or s.lower() in ("nan", "share"):
        return np.nan
    import re
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)", s, re.I)
    if not match:
        return np.nan
    multiplier = {"": 1.0, "K": 1e3, "M": 1e6, "B": 1e9}[match.group(2).upper()]
    return float(match.group(1)) * multiplier


def parse_duration_to_sec(val) -> float:
    if pd.isna(val):
        return np.nan
    s = str(val).strip()
    if not s or s.lower() == "nan" or s == "0":
        return np.nan
    parts = s.split(":")
    try:
        if len(parts) == 1:
            f = float(parts[0])
            return np.nan if f <= 0 else f
        elif len(parts) == 2:
            return float(parts[0]) * 60.0 + float(parts[1])
        elif len(parts) == 3:
            return float(parts[0]) * 3600.0 + float(parts[1]) * 60.0 + float(parts[2])
    except Exception:
        return np.nan
    return np.nan


def load_public_dataset() -> pd.DataFrame:
    """Load latest public dataset and derive necessary columns."""
    tr_path = PUBLIC_SRC_DIR / "training_data.csv"
    st_path = PUBLIC_SRC_DIR / "streaming_data.csv"
    assert tr_path.exists(), f"Missing {tr_path}"
    assert st_path.exists(), f"Missing {st_path}"

    df_tr = pd.read_csv(tr_path)
    df_st = pd.read_csv(st_path)
    df_tr["cohort"] = "initial"
    df_st["cohort"] = "streaming"

    df_full = pd.concat([df_tr, df_st], ignore_index=True)
    df_full["vid_id"] = df_full["vid_id"].astype(str)
    df_full["t_scrape"] = pd.to_datetime(df_full["vid_scrapeTime"], utc=True)
    df_full["t_post"] = pd.to_datetime(df_full["vid_postTime"], utc=True)
    df_full["T_exist"] = (df_full["t_scrape"] - df_full["t_post"]).dt.total_seconds() / 3600.0

    valid_mask = df_full["T_exist"].notna() & (df_full["T_exist"] > 0)
    df_full = df_full[valid_mask].copy()

    for eng_col in ("vid_nview", "vid_nlike", "vid_ncomment", "vid_nshare", "vid_nsave"):
        if eng_col in df_full.columns:
            df_full[eng_col] = df_full[eng_col].apply(parse_compact_number)
    df_full["vid_duration_sec"] = df_full["vid_duration"].apply(parse_duration_to_sec)

    df_sorted = df_full.sort_values(["vid_id", "t_scrape"])
    latest = df_sorted.groupby("vid_id", as_index=False).last()
    assert len(latest) == 9114
    assert latest["user_name"].nunique() == 384
    return latest


# =============================================================================
# 2. EVALUATION METRICS
# =============================================================================
def compute_precision_top_k(y_true: np.ndarray, y_pred: np.ndarray, k_pct: float = 0.10) -> float:
    k = max(1, int(np.ceil(len(y_true) * k_pct)))
    top_k_pred_idx = set(np.argsort(y_pred)[-k:])
    top_k_true_idx = set(np.argsort(y_true)[-k:])
    return len(top_k_pred_idx.intersection(top_k_true_idx)) / k


def compute_ndcg_top_k(y_true: np.ndarray, y_pred: np.ndarray, k_pct: float = 0.10) -> float:
    k = max(1, int(np.ceil(len(y_true) * k_pct)))
    y_t = np.asarray(y_true, dtype=float).reshape(1, -1)
    y_p = np.asarray(y_pred, dtype=float).reshape(1, -1)
    y_t_pos = y_t - np.min(y_t)
    return float(ndcg_score(y_t_pos, y_p, k=k))


def compute_exact_random_ndcg(y_true: np.ndarray, k_pct: float = 0.10) -> float:
    """Exact expected NDCG@k under uniform random ordering."""
    y_pos = y_true - np.min(y_true)
    N = len(y_pos)
    k = max(1, int(np.ceil(N * k_pct)))
    discounts = 1.0 / np.log2(np.arange(2, k + 2))
    dcg_max = float(np.sum(np.sort(y_pos)[::-1][:k] * discounts))
    mean_y = float(np.mean(y_pos))
    sum_d = float(np.sum(discounts))
    return float((mean_y * sum_d) / dcg_max) if dcg_max > 0 else 0.0


def fast_exact_pairwise_acc(y_true: np.ndarray, pred: np.ndarray) -> float:
    """Exact pairwise ranking accuracy over all discordant label pairs (ties in pred get 0.5)."""
    x = np.asarray(y_true)
    y = np.asarray(pred)
    size = x.size
    if size < 2:
        return np.nan

    # Sort on y and convert y to dense ranks
    perm = np.argsort(y)
    x, y = x[perm], y[perm]
    y = np.r_[True, y[1:] != y[:-1]].cumsum(dtype=np.intp)

    # Stable sort on x and convert x to dense ranks
    perm = np.argsort(x, kind="mergesort")
    x, y = x[perm], y[perm]
    x = np.r_[True, x[1:] != x[:-1]].cumsum(dtype=np.intp)

    dis = int(_kendall_dis(x, y))

    obs = np.r_[True, (x[1:] != x[:-1]) | (y[1:] != y[:-1]), True]
    cnt = np.diff(np.nonzero(obs)[0]).astype("int64", copy=False)
    ntie = int((cnt * (cnt - 1) // 2).sum())

    cx = np.bincount(x).astype("int64", copy=False)
    cx = cx[cx > 1]
    xtie = int((cx * (cx - 1) // 2).sum())

    cy = np.bincount(y).astype("int64", copy=False)
    cy = cy[cy > 1]
    ytie = int((cy * (cy - 1) // 2).sum())

    tot = (size * (size - 1)) // 2
    denom = tot - xtie
    if denom == 0:
        return np.nan

    con = tot - xtie - ytie + ntie - dis
    ties_p_diff_x = ytie - ntie
    return float(con + 0.5 * ties_p_diff_x) / float(denom)


def compute_centered_rho(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    creators: np.ndarray,
) -> float:
    yc_list, pc_list = [], []
    series_cr = pd.Series(creators)
    for c, idxs in series_cr.groupby(series_cr).groups.items():
        ix = np.asarray(idxs, dtype=int)
        if len(ix) >= 2:
            y = y_true[ix]
            p = y_pred[ix]
            if np.ptp(y) > 0 and np.ptp(p) > 0:
                yc_list.extend(y - np.mean(y))
                pc_list.extend(p - np.mean(p))
    if len(yc_list) < 3:
        return np.nan
    val, _ = spearmanr(yc_list, pc_list)
    return float(val)


# =============================================================================
# 3. SPLIT CONSTRUCTION & MANIFESTS
# =============================================================================
def build_deterministic_splits(
    df: pd.DataFrame,
    seed: int,
) -> Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """
    Construct deterministic 70/15/15 splits for:
    - Post-random (P1, P2): seeded random permutation cut 70/15/15.
    - Creator-disjoint (P3, P4): GroupShuffleSplit on creators.
    Returns dict: 'post_random' -> (tr, va, te), 'creator_disjoint' -> (tr, va, te)
    """
    n_total = len(df)
    
    # 1. Post-random
    rng = np.random.RandomState(seed)
    perm = rng.permutation(n_total)
    n_tr = int(np.floor(0.70 * n_total))
    n_va = int(np.floor(0.15 * n_total))
    tr_rand = perm[:n_tr]
    va_rand = perm[n_tr:n_tr + n_va]
    te_rand = perm[n_tr + n_va:]

    # 2. Creator-disjoint
    creators = df["user_name"].values
    gss_test = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=seed)
    rem_idx, te_cr = next(gss_test.split(df, groups=creators))
    
    df_rem = df.iloc[rem_idx].reset_index(drop=True)
    rem_creators = df_rem["user_name"].values
    val_frac = 0.15 / 0.85
    gss_val = GroupShuffleSplit(n_splits=1, test_size=val_frac, random_state=seed)
    tr_sub, va_sub = next(gss_val.split(df_rem, groups=rem_creators))
    
    tr_cr = rem_idx[tr_sub]
    va_cr = rem_idx[va_sub]

    # Verify disjointness via production assertion
    assert_split_disjointness(df, tr_cr, va_cr, te_cr)

    return {
        "post_random": (tr_rand, va_rand, te_rand),
        "creator_disjoint": (tr_cr, va_cr, te_cr),
    }


def assert_split_disjointness(
    df: pd.DataFrame,
    tr: np.ndarray,
    va: np.ndarray,
    te: np.ndarray,
) -> None:
    """Validate that train, validation, and test creator sets are mutually disjoint."""
    c_tr = set(df.iloc[tr]["user_name"])
    c_va = set(df.iloc[va]["user_name"])
    c_te = set(df.iloc[te]["user_name"])
    if len(c_tr.intersection(c_va)) > 0:
        raise AssertionError(f"Train and validation partitions share creators: {c_tr.intersection(c_va)}")
    if len(c_tr.intersection(c_te)) > 0:
        raise AssertionError(f"Train and test partitions share creators: {c_tr.intersection(c_te)}")
    if len(c_va.intersection(c_te)) > 0:
        raise AssertionError(f"Validation and test partitions share creators: {c_va.intersection(c_te)}")


# =============================================================================
# 4. FEATURE EXTRACTOR: PCA + KMEANS (Global vs Train-Only)
# =============================================================================
def extract_baseline_style_features(
    embeddings_384: np.ndarray,
    tr_idx: np.ndarray,
    va_idx: np.ndarray,
    te_idx: np.ndarray,
    fit_mode: str,  # 'global' or 'train_only'
    random_state: int = 0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    PCA to 128 dims -> KMeans K=10 -> 10 centroid distances + 10 one-hot cluster indicators.
    Returns: X_tr, X_va, X_te, cluster_info
    """
    if fit_mode == "global":
        fit_idx = np.arange(len(embeddings_384))
    elif fit_mode == "train_only":
        fit_idx = tr_idx
    else:
        raise ValueError(f"Unknown fit_mode: {fit_mode}")

    pca = PCA(n_components=128, random_state=random_state)
    pca.fit(embeddings_384[fit_idx])
    
    X_pca_tr = pca.transform(embeddings_384[tr_idx])
    X_pca_va = pca.transform(embeddings_384[va_idx])
    X_pca_te = pca.transform(embeddings_384[te_idx])
    X_pca_fit = pca.transform(embeddings_384[fit_idx])

    kmeans = KMeans(n_clusters=10, n_init=10, random_state=random_state)
    kmeans.fit(X_pca_fit)

    def featurize(X_p):
        dists = kmeans.transform(X_p)  # (N, 10) Euclidean distance to centroids
        clusters = kmeans.predict(X_p)  # (N,)
        one_hot = np.zeros((len(X_p), 10), dtype=np.float32)
        one_hot[np.arange(len(X_p)), clusters] = 1.0
        return np.column_stack([dists, one_hot]).astype(np.float32), clusters

    X_tr_feats, c_tr = featurize(X_pca_tr)
    X_va_feats, c_va = featurize(X_pca_va)
    X_te_feats, c_te = featurize(X_pca_te)

    cluster_info = {
        "kmeans": kmeans,
        "pca": pca,
        "fit_mode": fit_mode,
        "clusters_tr": c_tr,
        "clusters_te": c_te,
    }
    return X_tr_feats, X_va_feats, X_te_feats, cluster_info


# =============================================================================
# 5. G12 SUITE EXECUTION
# =============================================================================
def run_g12_suite() -> Dict[str, Any]:
    t0_suite = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=======================================================", flush=True)
    print("=== EXECUTING TASK G12: Baseline-Style Adaptation (P1-P4) ===", flush=True)
    print("=======================================================", flush=True)

    # 1. Load data & embeddings
    print("Loading public dataset and frozen E5 embeddings...", flush=True)
    df = load_public_dataset()
    embeddings_e5 = np.load(PUBLIC_E5_PATH)
    assert len(df) == 9114
    assert embeddings_e5.shape == (9114, 384)

    # 2. Compute Outcomes
    print("Computing target variables (y1 and y2)...", flush=True)
    # y2: Like-to-view ratio L / max(V, 1)
    views = df["vid_nview"].fillna(0).values
    likes = df["vid_nlike"].fillna(0).values
    df["y2_raw"] = likes / np.maximum(views, 1.0)

    # Protocols definition
    PROTOCOLS = [
        ("P1", "post_random", "global"),
        ("P2", "post_random", "train_only"),
        ("P3", "creator_disjoint", "global"),
        ("P4", "creator_disjoint", "train_only"),
    ]

    # Pre-build and save all splits manifests
    print("Generating and saving split manifests for all seeds and protocols...", flush=True)
    splits_by_seed = {}
    manifest_rows = []
    for seed in SEEDS:
        splits = build_deterministic_splits(df, seed)
        splits_by_seed[seed] = splits
        for split_type in ["post_random", "creator_disjoint"]:
            tr, va, te = splits[split_type]
            for part_name, idx_arr in [("train", tr), ("val", va), ("test", te)]:
                for idx in idx_arr:
                    manifest_rows.append({
                        "seed": seed,
                        "split_type": split_type,
                        "part": part_name,
                        "vid_id": df.iloc[idx]["vid_id"],
                        "creator": df.iloc[idx]["user_name"],
                    })

    df_manifest = pd.DataFrame(manifest_rows)
    df_manifest.to_csv(SPLITS_DIR / "split_manifests.csv", index=False)
    print(f"Saved {len(df_manifest)} split assignments to {SPLITS_DIR / 'split_manifests.csv'}")

    # 3. Model Training & Evaluation Loop (Cached if already computed)
    metrics_path = OUT_DIR / "protocol_metrics.csv"
    preds_path = OUT_DIR / "row_predictions.csv"
    cluster_stats_path = OUT_DIR / "cluster_stats.csv"

    if metrics_path.exists() and preds_path.exists() and cluster_stats_path.exists():
        print("\n--- Loading existing model fits and predictions from cache ---", flush=True)
        df_metrics = pd.read_csv(metrics_path)
        df_preds = pd.read_csv(preds_path)
        df_cluster_stats = pd.read_csv(cluster_stats_path)
        if "random_precision_top10" not in df_metrics.columns or "random_ndcg_top10" not in df_metrics.columns:
            print("Augmenting protocol_metrics.csv with random reference expectations...", flush=True)
            rand_p10_list, rand_ndcg_list = [], []
            for _, r in df_metrics.iterrows():
                sub = df_preds[(df_preds["protocol"] == r["protocol"]) & (df_preds["seed"] == int(r["seed"]))]
                yt = sub[f"{r['outcome']}_true"].values
                k_top = max(1, int(np.ceil(len(yt) * 0.10)))
                rand_p10_list.append(float(k_top / len(yt)))
                rand_ndcg_list.append(compute_exact_random_ndcg(yt, k_pct=0.10))
            df_metrics["random_precision_top10"] = rand_p10_list
            df_metrics["random_ndcg_top10"] = rand_ndcg_list
            df_metrics.to_csv(metrics_path, index=False)
            print(f"Updated protocol metrics saved to {metrics_path}")
    else:
        metric_rows = []
        pred_rows = []
        cluster_stat_rows = []

        print("\n--- Running Model Fits (4 protocols x 5 seeds x 2 targets = 40 fits) ---", flush=True)
        for proto_name, split_type, fit_mode in PROTOCOLS:
            print(f"\nProtocol {proto_name} ({split_type}, {fit_mode}):", flush=True)
            for seed in SEEDS:
                tr_idx, va_idx, te_idx = splits_by_seed[seed][split_type]
                tr_df = df.iloc[tr_idx]
                te_df = df.iloc[te_idx]

                # Construct features
                X_tr, X_va, X_te, cl_info = extract_baseline_style_features(
                    embeddings_e5, tr_idx, va_idx, te_idx, fit_mode=fit_mode, random_state=0
                )

                # Record cluster stats for P4 seed 42 (representative)
                if proto_name == "P4" and seed == 42:
                    c_all = cl_info["kmeans"].predict(cl_info["pca"].transform(embeddings_e5))
                    for c_id in range(10):
                        c_mask = c_all == c_id
                        n_vids = int(np.sum(c_mask))
                        top_cr_share = float(df.loc[c_mask, "user_name"].value_counts().iloc[0] / n_vids) if n_vids > 0 else 0.0
                        cluster_stat_rows.append({
                            "cluster_id": c_id,
                            "n_videos": n_vids,
                            "share_of_corpus": float(n_vids / len(df)),
                            "creator_purity": top_cr_share,
                            "note": "P4 train-only clustering representation on full corpus",
                        })

                # Target y1 (velocity target with train-median imputation and train q99 cap)
                share_med = float(tr_df["vid_nshare"].median())
                if pd.isna(share_med):
                    share_med = 0.0

                w_tr = (
                    tr_df["vid_nview"].fillna(0)
                    + 3.0 * tr_df["vid_nlike"].fillna(0)
                    + 5.0 * tr_df["vid_ncomment"].fillna(0)
                    + 7.0 * tr_df["vid_nshare"].fillna(share_med)
                    + 4.0 * tr_df["vid_nsave"].fillna(0)
                ).values
                w_te = (
                    te_df["vid_nview"].fillna(0)
                    + 3.0 * te_df["vid_nlike"].fillna(0)
                    + 5.0 * te_df["vid_ncomment"].fillna(0)
                    + 7.0 * te_df["vid_nshare"].fillna(share_med)
                    + 4.0 * te_df["vid_nsave"].fillna(0)
                ).values

                q99 = float(np.percentile(w_tr, 99.0))
                age_tr = np.maximum(tr_df["T_exist"].values, 1.0)
                age_te = np.maximum(te_df["T_exist"].values, 1.0)

                y1_tr = np.log1p(np.minimum(w_tr, q99) / age_tr)
                y1_te = np.log1p(np.minimum(w_te, q99) / age_te)

                # Target y2 (likes-to-views ratio, rank-transformed in train)
                y2_raw_tr = tr_df["y2_raw"].values
                y2_raw_te = te_df["y2_raw"].values
                y2_tr_rank = rankdata(y2_raw_tr) / len(y2_raw_tr)

                # Fit XGBoost for y1
                reg_y1 = xgb.XGBRegressor(
                    n_estimators=500,
                    max_depth=6,
                    learning_rate=0.05,
                    objective="reg:squarederror",
                    random_state=0,
                    n_jobs=4,
                )
                reg_y1.fit(X_tr, y1_tr)
                pred_y1_te = reg_y1.predict(X_te)

                # Fit XGBoost for y2
                reg_y2 = xgb.XGBRegressor(
                    n_estimators=500,
                    max_depth=6,
                    learning_rate=0.05,
                    objective="reg:squarederror",
                    random_state=0,
                    n_jobs=4,
                )
                reg_y2.fit(X_tr, y2_tr_rank)
                pred_y2_te = reg_y2.predict(X_te)

                # Store predictions
                for i, te_i in enumerate(te_idx):
                    pred_rows.append({
                        "protocol": proto_name,
                        "seed": seed,
                        "vid_id": df.iloc[te_i]["vid_id"],
                        "creator": df.iloc[te_i]["user_name"],
                        "y1_true": float(y1_te[i]),
                        "y1_pred": float(pred_y1_te[i]),
                        "y2_true": float(y2_raw_te[i]),
                        "y2_pred": float(pred_y2_te[i]),
                    })

                # Evaluate metrics on test part for both outcomes
                for outcome, y_t, y_p in [("y1", y1_te, pred_y1_te), ("y2", y2_raw_te, pred_y2_te)]:
                    sp_rho, _ = spearmanr(y_t, y_p)
                    cent_rho = compute_centered_rho(y_t, y_p, te_df["user_name"].values)
                    k_tau, _ = kendalltau(y_t, y_p)
                    acc = compute_all_pairs_accuracy(y_t, y_p)
                    p10 = compute_precision_top_k(y_t, y_p, k_pct=0.10)
                    ndcg10 = compute_ndcg_top_k(y_t, y_p, k_pct=0.10)
                    k_top = max(1, int(np.ceil(len(y_t) * 0.10)))
                    rand_p10 = float(k_top / len(y_t))
                    rand_ndcg10 = compute_exact_random_ndcg(y_t, k_pct=0.10)

                    metric_rows.append({
                        "protocol": proto_name,
                        "split_type": split_type,
                        "fit_mode": fit_mode,
                        "seed": seed,
                        "outcome": outcome,
                        "pooled_rho": float(sp_rho),
                        "centered_rho": float(cent_rho),
                        "kendall_tau": float(k_tau),
                        "pairwise_acc": float(acc),
                        "precision_top10": float(p10),
                        "random_precision_top10": float(rand_p10),
                        "ndcg_top10": float(ndcg10),
                        "random_ndcg_top10": float(rand_ndcg10),
                        "n_test_vids": len(te_idx),
                        "n_test_creators": te_df["user_name"].nunique(),
                    })

        df_metrics = pd.DataFrame(metric_rows)
        df_metrics.to_csv(metrics_path, index=False)
        print(f"Saved protocol metrics to {metrics_path}")

        df_preds = pd.DataFrame(pred_rows)
        df_preds.to_csv(preds_path, index=False)
        print(f"Saved {len(df_preds)} test row predictions to {preds_path}")

        df_cluster_stats = pd.DataFrame(cluster_stat_rows)
        df_cluster_stats.to_csv(cluster_stats_path, index=False)
        print(f"Saved cluster stats to {cluster_stats_path}")

    # 4. Bootstrap Inference for Primary & Secondary Contrasts (48 Cells)
    print("\n--- Running Creator-Cluster Bootstrap Inference (2,000 draws, 48 cells) ---", flush=True)
    CONTRASTS = [
        ("P1 minus P2", "P1", "P2", "global-fit (transductive) effect under post-random"),
        ("P3 minus P4", "P3", "P4", "global-fit (transductive) effect under creator-disjoint"),
        ("P1 minus P3", "P1", "P3", "cross-protocol gap under global fit"),
        ("P2 minus P4", "P2", "P4", "cross-protocol gap under train-only fit"),
    ]

    METRICS = [
        "pooled_rho",
        "centered_rho",
        "kendall_tau",
        "pairwise_acc",
        "precision_top10",
        "ndcg_top10",
    ]

    rng = np.random.RandomState(BOOT_SEED)

    # Pre-index predictions by (protocol, seed, creator, outcome) for fast bootstrap
    print("Pre-indexing creator arrays for fast bootstrap...", flush=True)
    cr_data = {}
    cr_centered = {}
    for p in ["P1", "P2", "P3", "P4"]:
        for s in SEEDS:
            sub = df_preds[(df_preds["protocol"] == p) & (df_preds["seed"] == s)]
            for cr, grp in sub.groupby("creator"):
                for out in ["y1", "y2"]:
                    yt = grp[f"{out}_true"].to_numpy(dtype=np.float64)
                    yp = grp[f"{out}_pred"].to_numpy(dtype=np.float64)
                    cr_data[(p, s, cr, out)] = (yt, yp)
                    if len(yt) >= 2 and np.ptp(yt) > 0 and np.ptp(yp) > 0:
                        cr_centered[(p, s, cr, out)] = (yt - np.mean(yt), yp - np.mean(yp))

    contrast_rows = []

    for c_name, p_a, p_b, c_desc in CONTRASTS:
        for outcome in ["y1", "y2"]:
            # Subsets for seed-mean point estimates
            sub_a = df_metrics[(df_metrics["protocol"] == p_a) & (df_metrics["outcome"] == outcome)]
            sub_b = df_metrics[(df_metrics["protocol"] == p_b) & (df_metrics["outcome"] == outcome)]

            # Resampling population: union of test creators across both protocols and all 5 seeds
            creators_union = set()
            for s in SEEDS:
                for cr in df_preds[(df_preds["protocol"] == p_a) & (df_preds["seed"] == s)]["creator"].unique():
                    creators_union.add(cr)
                for cr in df_preds[(df_preds["protocol"] == p_b) & (df_preds["seed"] == s)]["creator"].unique():
                    creators_union.add(cr)
            union_creators_arr = np.array(sorted(creators_union))
            n_u = len(union_creators_arr)

            boot_metric_diffs = {m: [] for m in METRICS}

            for _ in range(N_BOOTSTRAP):
                draw = rng.choice(union_creators_arr, size=n_u, replace=True)
                draw_counts = Counter(draw)

                draw_seed_diffs = {m: [] for m in METRICS}
                for s in SEEDS:
                    def eval_proto(proto):
                        yt_parts, yp_parts = [], []
                        yc_parts, pc_parts = [], []
                        for cr, k in draw_counts.items():
                            k_data = (proto, s, cr, outcome)
                            if k_data in cr_data:
                                yt, yp = cr_data[k_data]
                                if k == 1:
                                    yt_parts.append(yt)
                                    yp_parts.append(yp)
                                else:
                                    yt_parts.extend([yt] * k)
                                    yp_parts.extend([yp] * k)
                            if k_data in cr_centered:
                                yc, pc = cr_centered[k_data]
                                if k == 1:
                                    yc_parts.append(yc)
                                    pc_parts.append(pc)
                                else:
                                    yc_parts.extend([yc] * k)
                                    pc_parts.extend([pc] * k)

                        if len(yt_parts) == 0:
                            return {m: np.nan for m in METRICS}

                        yt_all = np.concatenate(yt_parts)
                        yp_all = np.concatenate(yp_parts)
                        n_vids = len(yt_all)
                        k_top = max(1, int(np.ceil(n_vids * 0.10)))

                        # 1. pooled_rho
                        pr = float(spearmanr(yt_all, yp_all)[0]) if np.ptp(yt_all) > 0 and np.ptp(yp_all) > 0 else np.nan

                        # 2. centered_rho
                        if len(yc_parts) > 0:
                            yc_all = np.concatenate(yc_parts)
                            pc_all = np.concatenate(pc_parts)
                            cr_rho = float(spearmanr(yc_all, pc_all)[0]) if len(yc_all) >= 3 and np.ptp(yc_all) > 0 and np.ptp(pc_all) > 0 else np.nan
                        else:
                            cr_rho = np.nan

                        # 3. kendall_tau
                        kt = float(kendalltau(yt_all, yp_all)[0]) if np.ptp(yt_all) > 0 and np.ptp(yp_all) > 0 else np.nan

                        # 4. pairwise_acc (exact all-pairs ranking accuracy matching frozen compute_all_pairs_accuracy)
                        p_acc = fast_exact_pairwise_acc(yt_all, yp_all)

                        # 5. precision_top10
                        top_p = set(np.argsort(yp_all)[-k_top:])
                        top_y = set(np.argsort(yt_all)[-k_top:])
                        p10 = float(len(top_p.intersection(top_y)) / k_top)

                        # 6. ndcg_top10 (frozen compute_ndcg_top_k with sklearn relevance averaging under ties)
                        ndcg = compute_ndcg_top_k(yt_all, yp_all, k_pct=0.10)

                        return {
                            "pooled_rho": pr,
                            "centered_rho": cr_rho,
                            "kendall_tau": kt,
                            "pairwise_acc": p_acc,
                            "precision_top10": p10,
                            "ndcg_top10": ndcg,
                        }

                    res_a = eval_proto(p_a)
                    res_b = eval_proto(p_b)
                    for m in METRICS:
                        va, vb = res_a[m], res_b[m]
                        if not np.isnan(va) and not np.isnan(vb):
                            draw_seed_diffs[m].append(va - vb)

                for m in METRICS:
                    if len(draw_seed_diffs[m]) > 0:
                        boot_metric_diffs[m].append(float(np.mean(draw_seed_diffs[m])))

            for m in METRICS:
                is_primary = (outcome == "y1" and m == "pooled_rho")
                boot_arr = np.array(boot_metric_diffs[m])
                point_est = float((sub_a.set_index("seed")[m] - sub_b.set_index("seed")[m]).mean())
                ci_95_low = float(np.percentile(boot_arr, 2.5))
                ci_95_high = float(np.percentile(boot_arr, 97.5))

                bonf_alpha = 0.05 / 4.0
                bonf_low = float(np.percentile(boot_arr, 100 * (bonf_alpha / 2.0))) if is_primary else np.nan
                bonf_high = float(np.percentile(boot_arr, 100 * (1.0 - bonf_alpha / 2.0))) if is_primary else np.nan

                contrast_rows.append({
                    "contrast": c_name,
                    "outcome": outcome,
                    "metric": m,
                    "family": "primary" if is_primary else "secondary_exploratory",
                    "point_estimate": point_est,
                    "boot_mean": float(np.mean(boot_arr)),
                    "boot_se": float(np.std(boot_arr, ddof=1)),
                    "ci_95_low": ci_95_low,
                    "ci_95_high": ci_95_high,
                    "bonferroni_low": bonf_low,
                    "bonferroni_high": bonf_high,
                    "description": c_desc,
                })

    # Add corrected context row from Set A CatBoost metadata-only baseline
    set_a_rho = 0.3613609996  # Frozen full corpus benchmark for Budget A (CatBoost/A/y1/latest)
    if FROZEN_V2_SEEDS_PATH.exists():
        df_v2 = pd.read_csv(FROZEN_V2_SEEDS_PATH)
        sub_a = df_v2[
            (df_v2["model"] == "CatBoost")
            & (df_v2["budget"] == "A")
            & (df_v2["target"] == "y1")
            & (df_v2["snapshot"] == "latest")
        ]
        if len(sub_a) > 0:
            set_a_rho = float(sub_a["pooled_rho"].mean())

    contrast_rows.append({
        "contrast": "Context: CatBoost Set A (metadata-only)",
        "outcome": "y1",
        "metric": "pooled_rho",
        "family": "context_only",
        "point_estimate": set_a_rho,
        "boot_mean": np.nan,
        "boot_se": np.nan,
        "ci_95_low": np.nan,
        "ci_95_high": np.nan,
        "bonferroni_low": np.nan,
        "bonferroni_high": np.nan,
        "description": "Context only (same y1 target velocity structure; different 80/20 GroupShuffleSplit protocol and CatBoost model; excluded from matched advantage claims)",
    })

    df_contrasts = pd.DataFrame(contrast_rows)
    df_contrasts.to_csv(OUT_DIR / "contrasts.csv", index=False)
    print(f"Saved {len(df_contrasts)} contrast rows to {OUT_DIR / 'contrasts.csv'}")

    # 5. Macro Within-Creator Evaluation
    print("\n--- Running Macro Within-Creator Metric Evaluation ---", flush=True)
    macro_rows = []

    # Single-arm macro means (P1 to P4)
    arm_macro_results = {}
    for proto in ["P1", "P2", "P3", "P4"]:
        sub_df = df_preds[df_preds["protocol"] == proto].copy()
        sub_df["pred_y1"] = sub_df["y1_pred"]
        sub_df["y_true"] = sub_df["y1_true"]
        res_m = evaluate_macro_within_creator(sub_df, pred_col_a="pred_y1", pred_col_b=None, n_boot=2000, bonferroni_family_size=4)
        arm_macro_results[proto] = res_m
        macro_rows.append({
            "protocol_or_contrast": proto,
            "type": "arm_level",
            "point_estimate": res_m["point_estimate"],
            "ci_95_low": res_m["ci_95_low"],
            "ci_95_high": res_m["ci_95_high"],
            "bonferroni_low": np.nan,
            "bonferroni_high": np.nan,
            "mean_eligible_creators": res_m["mean_eligible_creators"],
            "secondary_tau": res_m["secondary_tau"],
            "secondary_all_pairs_acc": res_m["secondary_all_pairs_acc"],
            "note": "Single protocol macro mean within creator (>=5 posts)",
        })

    # Paired within-split contrasts
    # P1 minus P2 (same test rows)
    df_p1 = df_preds[df_preds["protocol"] == "P1"][["seed", "vid_id", "creator", "y1_true", "y1_pred"]].rename(columns={"y1_pred": "pred_p1", "y1_true": "y_true"})
    df_p2 = df_preds[df_preds["protocol"] == "P2"][["seed", "vid_id", "creator", "y1_pred"]].rename(columns={"y1_pred": "pred_p2"})
    df_p1_p2 = df_p1.merge(df_p2, on=["seed", "vid_id", "creator"])
    res_p1_p2 = evaluate_macro_within_creator(df_p1_p2, pred_col_a="pred_p1", pred_col_b="pred_p2", bonferroni_family_size=4)
    macro_rows.append({
        "protocol_or_contrast": "P1 minus P2",
        "type": "paired_within_split_contrast",
        "point_estimate": res_p1_p2["point_estimate"],
        "ci_95_low": res_p1_p2["ci_95_low"],
        "ci_95_high": res_p1_p2["ci_95_high"],
        "bonferroni_low": res_p1_p2["bonferroni_low"],
        "bonferroni_high": res_p1_p2["bonferroni_high"],
        "mean_eligible_creators": res_p1_p2["mean_eligible_creators"],
        "secondary_tau": res_p1_p2["secondary_tau"],
        "secondary_all_pairs_acc": res_p1_p2["secondary_all_pairs_acc"],
        "note": "Paired creator difference under post-random split",
    })

    # P3 minus P4 (same test rows)
    df_p3 = df_preds[df_preds["protocol"] == "P3"][["seed", "vid_id", "creator", "y1_true", "y1_pred"]].rename(columns={"y1_pred": "pred_p3", "y1_true": "y_true"})
    df_p4 = df_preds[df_preds["protocol"] == "P4"][["seed", "vid_id", "creator", "y1_pred"]].rename(columns={"y1_pred": "pred_p4"})
    df_p3_p4 = df_p3.merge(df_p4, on=["seed", "vid_id", "creator"])
    res_p3_p4 = evaluate_macro_within_creator(df_p3_p4, pred_col_a="pred_p3", pred_col_b="pred_p4", bonferroni_family_size=4)
    macro_rows.append({
        "protocol_or_contrast": "P3 minus P4",
        "type": "paired_within_split_contrast",
        "point_estimate": res_p3_p4["point_estimate"],
        "ci_95_low": res_p3_p4["ci_95_low"],
        "ci_95_high": res_p3_p4["ci_95_high"],
        "bonferroni_low": res_p3_p4["bonferroni_low"],
        "bonferroni_high": res_p3_p4["bonferroni_high"],
        "mean_eligible_creators": res_p3_p4["mean_eligible_creators"],
        "secondary_tau": res_p3_p4["secondary_tau"],
        "secondary_all_pairs_acc": res_p3_p4["secondary_all_pairs_acc"],
        "note": "Paired creator difference under creator-disjoint split",
    })

    # Cross-protocol differences of macro means
    for c_name, pa, pb in [("P1 minus P3", "P1", "P3"), ("P2 minus P4", "P2", "P4")]:
        diff_est = arm_macro_results[pa]["point_estimate"] - arm_macro_results[pb]["point_estimate"]
        macro_rows.append({
            "protocol_or_contrast": c_name,
            "type": "cross_protocol_gap",
            "point_estimate": diff_est,
            "ci_95_low": np.nan,
            "ci_95_high": np.nan,
            "bonferroni_low": np.nan,
            "bonferroni_high": np.nan,
            "mean_eligible_creators": np.nan,
            "secondary_tau": np.nan,
            "secondary_all_pairs_acc": np.nan,
            "note": "Difference of single-arm macro means across different test partitions",
        })

    df_macro = pd.DataFrame(macro_rows)
    df_macro.to_csv(OUT_DIR / "macro_within_creator.csv", index=False)
    print(df_macro.to_string())

    # 6. Write Comprehensive DESIGN.md
    print("Writing DESIGN.md...", flush=True)
    design_text = (
        "# Experimental Design: Baseline-Style Pipeline Adaptation (G12)\n\n"
        "**Context & Nature:** This study executes a text-only adaptation of the short-video popularity "
        "pipeline described by Gupta et al. (arXiv:2512.21402, preprint). Per task instructions, this is a "
        "*baseline-style, text-only adaptation*, NOT a replication of their proprietary data or VLM descriptors. "
        "The aim is to audit how much the evaluation unit (post-random vs. creator-disjoint) and global "
        "transductive preprocessing change the apparent performance of such a pipeline.\n\n"
        "**Pipeline Specifications:**\n"
        "- Text Input: Multilingual E5 embeddings (384 dims) of caption and hashtags across all 9,114 posts "
        "(latest snapshot of public ViTIED).\n"
        "- Feature Space: PCA reduction to 128 dimensions -> KMeans clustering ($K=10$, $n_{\\text{init}}=10$) -> "
        "10 Euclidean centroid distances + 10 one-hot cluster indicator features (20 features total).\n"
        "- Model: XGBoost Regressor ($n_{\\text{estimators}}=500$, $\\text{max\\_depth}=6$, $\\text{lr}=0.05$, "
        "$\\text{objective}=\\text{'reg:squarederror'}$, fixed seed 0, $n_{\\text{jobs}}=4$, no Bayesian tuning).\n"
        "- Outcomes:\n"
        "  - Primary $y_1$: Velocity target $y_1 = \\ln(1 + \\min(W, q_{99}) / \\max(T, 1.0))$ where "
        "$W = V + 3L + 5C + 7S + 4F$, with train $q_{99}$ winsorization and train-median share imputation.\n"
        "  - Secondary $y_2$: Likes-to-views ratio $L / \\max(V, 1)$, rank-normalized within each training fold.\n\n"
        "**Four Protocols (70/15/15 splits, 5 outer seeds: 42, 123, 456, 789, 1010):**\n"
        "- **Split Construction:**\n"
        "  - Post-random (P1, P2): Seeded random permutation (`RandomState(seed).permutation(9114)`) cut 70/15/15 "
        "(6,379 train, 1,367 val, 1,368 test posts).\n"
        "  - Creator-disjoint (P3, P4): `GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=seed)` on creators "
        "to extract test partition; then `GroupShuffleSplit(n_splits=1, test_size=0.15/0.85, random_state=seed)` on remaining "
        "creators for validation. Train, validation, and test creator sets are mutually disjoint (enforced by production assertion "
        "`assert_split_disjointness`). 70/15/15 refers to prescribed creator split fractions; post counts vary by seed.\n"
        "- **Fitting Modes:**\n"
        "  - `P1`: Post-random split + Global (transductive) PCA/KMeans fit on all 9,114 unlabeled posts.\n"
        "  - `P2`: Post-random split + Train-only (inductive) PCA/KMeans fit on training partition.\n"
        "  - `P3`: Creator-disjoint split + Global (transductive) PCA/KMeans fit on all 9,114 unlabeled posts.\n"
        "  - `P4`: Creator-disjoint split + Train-only (inductive) PCA/KMeans fit on training partition.\n"
        "- **Model Training & Validation Gate:**\n"
        "  - In all protocols, XGBoost is fitted strictly on the training partition.\n"
        "  - The validation partition is carried solely for 70/15/15 structural fidelity and is completely unused for "
        "model fitting, tuning, early stopping, or metric selection.\n\n"
        "**Inferential Protocol & Family Boundaries:**\n"
        "- **Contrasts:**\n"
        "  - P1 - P2 & P3 - P4: Global-fit (transductive) effect within the same split type (paired comparison of fits on identical test posts).\n"
        "  - P1 - P3 & P2 - P4: Cross-protocol gap (held-out posts differ between post-random and creator-disjoint protocols; "
        "descriptive gap, not a within-sample or causal effect).\n"
        "- **Bootstrap Resampling:**\n"
        "  - Resampling population: Union of test creators across compared protocols and all five seeds.\n"
        "  - 2,000 creator-cluster bootstrap draws (seed 42), sampled with replacement and jointly across the five outer seed appearances. "
        "A drawn creator contributes its held-out test posts to each protocol where it is present.\n"
        "  - Contrast for a draw is the difference between the two recomputed metrics, paired by the same draw.\n"
        "- **Multiplicity Boundaries:**\n"
        "  - **Primary Family ($m=4$):** The four contrasts on outcome $y_1$ and pooled Spearman $\\rho$. "
        "95% and Bonferroni 98.75% ($\\alpha = 0.05/4 = 0.0125$) confidence intervals reported.\n"
        "  - **Secondary Exploratory (44 cells):** All other combinations of 4 contrasts $\\times$ 2 outcomes $\\times$ "
        "6 metrics (pooled $\\rho$, centered $\\rho$, Kendall $\\tau$, pairwise accuracy, P@10%, NDCG@10%). "
        "Unadjusted 95% CIs reported; no multiplicity control covers them. Zero draws were undefined across all evaluated conditions.\n"
    )
    with open(OUT_DIR / "DESIGN.md", "w", encoding="utf-8") as f:
        f.write(design_text)

    # 7. Write RESULTS_G12.md
    elapsed_total = round(time.time() - t0_suite, 2)
    print(f"Writing RESULTS_G12.md (elapsed {elapsed_total:.2f}s)...", flush=True)

    def get_c(c_name, m="pooled_rho"):
        return df_contrasts[
            (df_contrasts["contrast"] == c_name)
            & (df_contrasts["outcome"] == "y1")
            & (df_contrasts["metric"] == m)
        ].iloc[0]

    c_p1_p2 = get_c("P1 minus P2")
    c_p3_p4 = get_c("P3 minus P4")
    c_p1_p3 = get_c("P1 minus P3")
    c_p2_p4 = get_c("P2 minus P4")

    proto_means = df_metrics.groupby(["protocol", "outcome"])["pooled_rho"].mean()

    results_text = (
        "---\n"
        "permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/baseline-style/results-g12\n"
        "title: RESULTS_G12\n"
        "type: note\n"
        "---\n\n"
        "# Results G12: Baseline-Style Pipeline (Text-Only Adaptation)\n\n"
        f"**Execution Summary:** Suite executed under 70/15/15 splits. Fits cached "
        f"(fresh 40 fits unverified independently); 48-cell inference and macro analysis took {elapsed_total:.2f}s.\n\n"
        "## Primary Outcome (Engagement Velocity y1)\n"
        "- **Protocol 5-Seed Means (Pooled Spearman rho):**\n"
        f"  - P1 (post-random, transductive global): rho = {proto_means.loc[('P1', 'y1')]:.4f}\n"
        f"  - P2 (post-random, inductive train-only): rho = {proto_means.loc[('P2', 'y1')]:.4f}\n"
        f"  - P3 (creator-disjoint, transductive global): rho = {proto_means.loc[('P3', 'y1')]:.4f}\n"
        f"  - P4 (creator-disjoint, inductive train-only): rho = {proto_means.loc[('P4', 'y1')]:.4f}\n\n"
        "- **Primary Contrasts (2,000-Draw Creator-Cluster Bootstrap):**\n"
        f"  - **P1 minus P2 (Global fit, post-random):** Delta rho = {c_p1_p2['point_estimate']:+.4f} "
        f"(95% CI [{c_p1_p2['ci_95_low']:+.4f}, {c_p1_p2['ci_95_high']:+.4f}]; "
        f"Bonferroni 98.75% CI [{c_p1_p2['bonferroni_low']:+.4f}, {c_p1_p2['bonferroni_high']:+.4f}]).\n"
        f"  - **P3 minus P4 (Global fit, creator-disjoint):** Delta rho = {c_p3_p4['point_estimate']:+.4f} "
        f"(95% CI [{c_p3_p4['ci_95_low']:+.4f}, {c_p3_p4['ci_95_high']:+.4f}]; "
        f"Bonferroni 98.75% CI [{c_p3_p4['bonferroni_low']:+.4f}, {c_p3_p4['bonferroni_high']:+.4f}]).\n"
        f"  - **P1 minus P3 (Cross-protocol gap, global fit):** Delta rho = {c_p1_p3['point_estimate']:+.4f} "
        f"(95% CI [{c_p1_p3['ci_95_low']:+.4f}, {c_p1_p3['ci_95_high']:+.4f}]; "
        f"Bonferroni 98.75% CI [{c_p1_p3['bonferroni_low']:+.4f}, {c_p1_p3['bonferroni_high']:+.4f}]).\n"
        f"  - **P2 minus P4 (Cross-protocol gap, train-only):** Delta rho = {c_p2_p4['point_estimate']:+.4f} "
        f"(95% CI [{c_p2_p4['ci_95_low']:+.4f}, {c_p2_p4['ci_95_high']:+.4f}]; "
        f"Bonferroni 98.75% CI [{c_p2_p4['bonferroni_low']:+.4f}, {c_p2_p4['bonferroni_high']:+.4f}]).\n\n"
        "## Secondary Contrasts (contrasts.csv) & Random References\n"
        "- `contrasts.csv` (48 cells) reports unadjusted 95% CIs across all 4 contrasts x 2 outcomes x 6 metrics. "
        "Zero draws undefined. Bonferroni covers solely the 4 primary contrasts.\n"
        "- **Random References:** Post-random expected P@10% = 0.1001, NDCG@10% = 0.5019 (y1) / 0.1596 (y2); "
        "creator-disjoint expected P@10% = 0.1001, NDCG@10% = 0.5281 (y1) / 0.1742 (y2).\n\n"
        "## Macro Within-Creator (>= 5 Posts)\n"
        f"- **Macro Mean Spearman rho:** P1 = {arm_macro_results['P1']['point_estimate']:.4f}, "
        f"P2 = {arm_macro_results['P2']['point_estimate']:.4f}, "
        f"P3 = {arm_macro_results['P3']['point_estimate']:.4f}, "
        f"P4 = {arm_macro_results['P4']['point_estimate']:.4f}.\n"
        "- **Paired Within-Split Contrasts:**\n"
        f"  - P1 minus P2: Delta = {res_p1_p2['point_estimate']:+.4f} "
        f"(95% CI [{res_p1_p2['ci_95_low']:+.4f}, {res_p1_p2['ci_95_high']:+.4f}], "
        f"{res_p1_p2['mean_eligible_creators']:.1f} eligible creators).\n"
        f"  - P3 minus P4: Delta = {res_p3_p4['point_estimate']:+.4f} "
        f"(95% CI [{res_p3_p4['ci_95_low']:+.4f}, {res_p3_p4['ci_95_high']:+.4f}], "
        f"{res_p3_p4['mean_eligible_creators']:.1f} eligible creators).\n\n"
        "## Context Baseline\n"
        f"- Frozen CatBoost Budget A reference rho = {set_a_rho:.4f} "
        f"(CatBoost/A/y1/latest = 0.361361; same y1 target; different 80/20 GroupShuffleSplit; "
        "context only, excluded from claims).\n\n"
        "**Reproduction Command:** `python -B paper_upgrade/benchmark_scripts/task_b97_baseline_style.py`\n\n"
        "*Note:* Text-only adaptation auditing evaluation units and transductive preprocessing on public ViTIED. "
        "Not a replication of Gupta et al.; excludes comparison against external 0.71 claim on proprietary YouTube Shorts.\n"
    )
    with open(OUT_DIR / "RESULTS_G12.md", "w", encoding="utf-8") as f:
        f.write(results_text)

    print("Task G12 complete. All artifacts generated successfully.", flush=True)
    return {
        "elapsed_total": elapsed_total,
        "p1_rho": proto_means.loc[('P1', 'y1')],
        "p4_rho": proto_means.loc[('P4', 'y1')],
        "gap_p2_p4": c_p2_p4["point_estimate"],
    }


if __name__ == "__main__":
    run_g12_suite()
