#!/usr/bin/env python3
"""
task_b99_transcript_extension.py — Supplied-transcript extension experiments (G11).

Scope:
- Input: artifacts/matched_transcripts/matched_table.csv (7,046 matched posts, 358 creators).
- Public sources: vitied_public_source (9,114 latest snapshots, frozen target & derivations).
- Features:
  - Budget A (7 feats): 5 time features + duration_sec (flag mode: NaN if nonpositive) + dur_missing.
  - Budget B (27 feats): Budget A + 10 caption TruncatedSVD + 10 hashtag TruncatedSVD (train fold).
  - Budget B_E5 (391 feats): Budget A + 384 caption E5 embeddings.
  - Input M (385 feats): 384 transcript E5 embeddings + 1 nonempty flag.
  - Arms: A, B, B_E5, A+M, B_E5+M, M (diagnostic).
- Evaluation:
  - 5 outer seeds: 42, 123, 456, 789, 1010 via GroupShuffleSplit(test_size=0.2).
  - 0% creator overlap between train and test.
  - CatBoostRegressor: 500 it, lr=0.05, depth=6, RMSE loss, seed=0, thread_count=4.
- Controls:
  - 10 within-creator permutation seeds (0-9) for A+M and B_E5+M.
- Selection sensitivities:
  - Held-out evaluation on CLEAN, NEEDS_REVIEW, LYRICS_NOISE_MASKED strata.
  - Within-stratum refits reporting attrition.
- Selection check:
  - Comparators A, B, B_E5 on 7,046 matched posts vs frozen 9,114 full-corpus numbers.
- Inference:
  - 2,000-draw creator-cluster bootstrap with 95% and Bonferroni 97.5% intervals.
  - Rank-covariance decomposition (v5 Eq. 2) for B_E5+M vs B_E5.
"""

from __future__ import annotations

import os
import sys
import time
import re
import json
import hashlib
import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.model_selection import GroupShuffleSplit
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import ndcg_score
from catboost import CatBoostRegressor
from joblib import Parallel, delayed

# Ensure project root
ROOT = Path(__file__).resolve().parent.parent.parent

# Paths
MATCHED_TABLE_PATH = ROOT / "paper_upgrade" / "artifacts" / "matched_transcripts" / "matched_table.csv"
PUBLIC_SRC_DIR = ROOT / "paper_upgrade" / "artifacts" / "vitied_public_source"
PUBLIC_E5_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "embeddings_e5.npy"
MEDIA_MATCHED_E5_PATH = ROOT / "paper_upgrade" / "artifacts" / "media_matched" / "embeddings_m.npy"
E5_MODEL_DIR = ROOT / "paper_upgrade" / "artifacts" / "mixture_method" / "e5_model"
FROZEN_V2_SEEDS_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "e2_seed_metrics.csv"
OUT_DIR = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension"

SEEDS = [42, 123, 456, 789, 1010]
PERM_SEEDS = list(range(10))
N_BOOTSTRAP = 2000


# =============================================================================
# 1. PARSING & PUBLIC SOURCES
# =============================================================================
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


def parse_compact_number(value) -> float:
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace(",", "")
    if not s or s.lower() in ("nan", "share"):
        return np.nan
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)", s, re.I)
    if not match:
        return np.nan
    multiplier = {"": 1.0, "K": 1e3, "M": 1e6, "B": 1e9}[match.group(2).upper()]
    return float(match.group(1)) * multiplier


def parse_tags(raw) -> tuple[str, int]:
    if pd.isna(raw) or not str(raw).strip():
        return "[]", 0
    s = str(raw).strip()
    tags = [t.strip().lower() for t in s.split(",") if t.strip()]
    return str(tags), len(tags)


def clean_caption_text(caption) -> str:
    if pd.isna(caption):
        return ""
    text = str(caption).strip()
    if not text or text.lower() == "nan":
        return ""
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    try:
        from pyvi import ViTokenizer
        text = ViTokenizer.tokenize(text)
    except Exception:
        pass
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_time_features(df_sub: pd.DataFrame) -> pd.DataFrame:
    hour = pd.to_numeric(df_sub["post_hour"], errors="coerce").fillna(0.0)
    day_map = {
        "Monday": 0,
        "Tuesday": 1,
        "Wednesday": 2,
        "Thursday": 3,
        "Friday": 4,
        "Saturday": 5,
        "Sunday": 6,
    }
    day_num = df_sub["post_day"].map(day_map).fillna(0).astype(float)
    is_weekend = day_num.isin([5.0, 6.0]).astype(float)

    meta = pd.DataFrame(index=df_sub.index)
    meta["post_hour"] = hour.values
    meta["post_hour_sin"] = np.sin(2 * np.pi * hour / 24.0).values
    meta["post_hour_cos"] = np.cos(2 * np.pi * hour / 24.0).values
    meta["post_day_num"] = day_num.values
    meta["is_weekend"] = is_weekend.values
    return meta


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

    t_post = pd.to_datetime(df_full["vid_postTime"])
    df_full["post_hour"] = t_post.dt.hour
    df_full["post_day"] = t_post.dt.day_name()

    norm_tags = []
    tag_counts = []
    for raw in df_full["vid_hashtags"]:
        nt, cnt = parse_tags(raw)
        norm_tags.append(nt)
        tag_counts.append(cnt)
    df_full["vid_hashtags_normalized"] = norm_tags
    df_full["hashtag_count"] = tag_counts

    df_sorted = df_full.sort_values(["vid_id", "t_scrape"])
    latest = df_sorted.groupby("vid_id", as_index=False).last()
    assert len(latest) == 9114
    assert latest["user_name"].nunique() == 384

    latest["vid_desc_clean"] = latest["vid_caption"].apply(clean_caption_text)
    return latest


# =============================================================================
# 2. METRICS & BOOTSTRAP INFERENCE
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


def compute_rank_decomposition_for_pair(
    y: np.ndarray,
    creators: np.ndarray,
    pred_base: np.ndarray,
    pred_ext: np.ndarray,
) -> dict[str, float]:
    """Compute rank-covariance split (v5 Eq. 2) for base, extension, and delta."""
    unique_creators, creator_idx = np.unique(creators, return_inverse=True)
    n_c = len(unique_creators)
    N = len(y)

    U = rankdata(y)
    mean_U = float(np.mean(U))
    std_U = float(np.std(U))

    counts = np.bincount(creator_idx, minlength=n_c)
    sum_U = np.bincount(creator_idx, weights=U, minlength=n_c)
    mean_U_c = sum_U / counts

    res = {}
    for name, pred in [("base", pred_base), ("ext", pred_ext)]:
        V = rankdata(pred)
        mean_V = float(np.mean(V))
        std_V = float(np.std(V))

        sum_V = np.bincount(creator_idx, weights=V, minlength=n_c)
        mean_V_c = sum_V / counts

        cov_between = float(np.sum(counts * (mean_U_c - mean_U) * (mean_V_c - mean_V)) / N)
        U_resid = U - mean_U_c[creator_idx]
        V_resid = V - mean_V_c[creator_idx]
        cov_within = float(np.mean(U_resid * V_resid))
        cov_total = float(np.mean((U - mean_U) * (V - mean_V)))

        c_between = cov_between / (std_U * std_V)
        c_within = cov_within / (std_U * std_V)
        rho_pooled = cov_total / (std_U * std_V)

        res[f"{name}_rho"] = rho_pooled
        res[f"{name}_c_between"] = c_between
        res[f"{name}_c_within"] = c_within

    res["delta_rho"] = res["ext_rho"] - res["base_rho"]
    res["delta_c_between"] = res["ext_c_between"] - res["base_c_between"]
    res["delta_c_within"] = res["ext_c_within"] - res["base_c_within"]
    return res


def run_creator_cluster_bootstrap(
    y_true: np.ndarray,
    p_base: np.ndarray,
    p_ext: np.ndarray,
    creators: np.ndarray,
    metric_name: str = "pooled_rho",
    n_boot: int = N_BOOTSTRAP,
    seed: int = 42,
) -> dict[str, float]:
    """
    2,000-draw creator-cluster bootstrap resampling unique creators jointly.
    Returns mean delta, 95% CI, and Bonferroni 97.5% CI.
    """
    rng = np.random.RandomState(seed)
    unique_c = np.unique(creators)
    n_c = len(unique_c)
    creator_indices = {c: np.flatnonzero(creators == c) for c in unique_c}

    deltas = []
    for _ in range(n_boot):
        sample_c = rng.choice(unique_c, size=n_c, replace=True)
        sub_idx = np.concatenate([creator_indices[c] for c in sample_c])

        y_s = y_true[sub_idx]
        p_b = p_base[sub_idx]
        p_e = p_ext[sub_idx]

        if metric_name == "pooled_rho":
            r_b, _ = spearmanr(y_s, p_b)
            r_e, _ = spearmanr(y_s, p_e)
            deltas.append(r_e - r_b)
        elif metric_name == "centered_rho":
            # Re-center inside bootstrap sample; creator copies stay distinct
            c_s = creators[sub_idx]
            r_b = compute_centered_rho(y_s, p_b, c_s)
            r_e = compute_centered_rho(y_s, p_e, c_s)
            deltas.append(r_e - r_b)
        elif metric_name == "ndcg10":
            n_b = compute_ndcg_top_k(y_s, p_b)
            n_e = compute_ndcg_top_k(y_s, p_e)
            deltas.append(n_e - n_b)
        elif metric_name == "p10":
            p_b_val = compute_precision_top_k(y_s, p_b)
            p_e_val = compute_precision_top_k(y_s, p_e)
            deltas.append(p_e_val - p_b_val)
        else:
            raise ValueError(f"Unknown metric: {metric_name}")

    deltas_arr = np.asarray(deltas, dtype=float)
    return {
        "mean_delta": float(np.mean(deltas_arr)),
        "ci_95_low": float(np.percentile(deltas_arr, 2.5)),
        "ci_95_high": float(np.percentile(deltas_arr, 97.5)),
        "bonferroni_975_low": float(np.percentile(deltas_arr, 1.25)),
        "bonferroni_975_high": float(np.percentile(deltas_arr, 98.75)),
    }


# =============================================================================
# 3. FEATURE & EMBEDDING PREPARATION
# =============================================================================
def load_or_compute_transcript_e5(df_matched: pd.DataFrame, out_dir: Path) -> tuple[np.ndarray, dict]:
    """Load validated transcript E5 embeddings or compute offline if missing."""
    cache_npy = out_dir / "embeddings_transcript_e5.npy"
    cache_json = out_dir / "embedding_record.json"

    raw_texts = df_matched["transcript_text"].fillna("").astype(str).tolist()
    text_bytes = "\n".join(raw_texts).encode("utf-8")
    computed_text_sha256 = hashlib.sha256(text_bytes).hexdigest()

    # Check if precomputed in media_matched or local cache
    for npy_cand, json_cand in [(cache_npy, cache_json), (MEDIA_MATCHED_E5_PATH, MEDIA_MATCHED_E5_PATH.with_suffix(".json"))]:
        if npy_cand.exists() and json_cand.exists():
            try:
                meta = json.loads(json_cand.read_text(encoding="utf-8"))
                file_sha = hashlib.sha256(npy_cand.read_bytes()).hexdigest()
                if meta.get("text_sha256") == computed_text_sha256 and meta.get("file_sha256") == file_sha:
                    print(f"Loaded validated transcript E5 embeddings from {npy_cand}", flush=True)
                    emb = np.load(npy_cand)
                    # Copy to local out_dir if needed
                    if npy_cand != cache_npy:
                        np.save(cache_npy, emb)
                        with open(cache_json, "w", encoding="utf-8") as f:
                            json.dump(meta, f, indent=2)
                    return emb, meta
            except Exception as e:
                print(f"Cand validation failed ({e}), checking next...", flush=True)

    # Compute offline using frozen multilingual-e5-small model
    print(f"Computing transcript E5 embeddings offline from {E5_MODEL_DIR}...", flush=True)
    import torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(4)

    tok = AutoTokenizer.from_pretrained(str(E5_MODEL_DIR), local_files_only=True)
    model = AutoModel.from_pretrained(str(E5_MODEL_DIR), local_files_only=True).eval()

    nonempty_idx = [i for i, t in enumerate(raw_texts) if t.strip()]
    nonempty_texts = ["query: " + raw_texts[i].strip() for i in nonempty_idx]
    print(f"Non-empty transcripts to embed: {len(nonempty_texts)} / {len(raw_texts)}", flush=True)

    emb_arr = np.zeros((len(raw_texts), 384), dtype=np.float32)
    batch_size = 64
    for start in range(0, len(nonempty_texts), batch_size):
        batch = tok(nonempty_texts[start : start + batch_size], padding=True, truncation=True, max_length=512, return_tensors="pt")
        with torch.inference_mode():
            hidden = model(**batch).last_hidden_state
            mask = batch["attention_mask"].unsqueeze(-1)
            pooled = (hidden * mask).sum(1) / mask.sum(1)
            normed = torch.nn.functional.normalize(pooled, dim=1).cpu().numpy()
        cur_indices = nonempty_idx[start : start + batch_size]
        emb_arr[cur_indices] = normed

    np.save(cache_npy, emb_arr)
    file_sha256 = hashlib.sha256(cache_npy.read_bytes()).hexdigest()

    meta = {
        "model": "intfloat/multilingual-e5-small",
        "n_rows": len(raw_texts),
        "n_nonempty": len(nonempty_idx),
        "n_empty": len(raw_texts) - len(nonempty_idx),
        "embedding_dim": 384,
        "pooling": "masked mean, L2 normalized",
        "prefix": "query: ",
        "max_length": 512,
        "text_sha256": computed_text_sha256,
        "file_sha256": file_sha256,
    }
    with open(cache_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return emb_arr, meta


def permute_m_within_creator(
    m_matrix: np.ndarray,
    creators: np.ndarray,
    seed: int,
) -> np.ndarray:
    """Permute complete M rows among videos of the same creator."""
    m_perm = m_matrix.copy()
    rng = np.random.RandomState(seed)
    series_c = pd.Series(creators)
    for c, idxs in series_c.groupby(series_c).groups.items():
        idx_arr = np.asarray(idxs, dtype=int)
        if len(idx_arr) > 1:
            shuffled = idx_arr[rng.permutation(len(idx_arr))]
            m_perm[idx_arr] = m_matrix[shuffled]
    return m_perm


# =============================================================================
# 4. EXPERIMENT PIPELINE RUNNER
# =============================================================================
def run_g11_suite() -> dict:
    t0_suite = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("\n=======================================================", flush=True)
    print("=== EXECUTING TASK G11: Supplied-Transcript Experiments ===", flush=True)
    print("=======================================================", flush=True)

    # 1. Load matched table and public source
    print("Loading matched table and public sources...", flush=True)
    df_matched_table = pd.read_csv(MATCHED_TABLE_PATH, dtype=str)
    assert len(df_matched_table) == 7046
    assert df_matched_table["creator"].nunique() == 358

    df_latest = load_public_dataset()
    df_matched = df_latest.set_index("vid_id").loc[df_matched_table["post_key"].values].reset_index()
    assert len(df_matched) == 7046
    assert (df_matched["vid_id"].astype(str) == df_matched_table["post_key"].values).all()
    assert (df_matched["user_name"].astype(str) == df_matched_table["creator"].values).all()

    # 2. Prepare Embeddings
    print("Preparing E5 embeddings...", flush=True)
    # Transcript E5 embeddings
    transcript_emb_384, emb_meta = load_or_compute_transcript_e5(df_matched_table, OUT_DIR)
    assert transcript_emb_384.shape == (7046, 384)

    # Construct complete M matrix: 384 dims + 1 nonempty flag
    m_flag = (df_matched_table["nonempty_transcript"].astype(str).str.lower() == "true").astype(float).values.reshape(-1, 1)
    M_matrix = np.column_stack([transcript_emb_384, m_flag]).astype(np.float32)
    assert M_matrix.shape == (7046, 385)

    # Caption E5 embeddings for matched subset
    assert PUBLIC_E5_PATH.exists(), f"Missing public E5 embeddings at {PUBLIC_E5_PATH}"
    public_e5_all = np.load(PUBLIC_E5_PATH)
    assert len(public_e5_all) == 9114
    # Slice to matched posts
    vid_to_e5_idx = {vid: i for i, vid in enumerate(df_latest["vid_id"])}
    matched_e5_indices = [vid_to_e5_idx[vid] for vid in df_matched["vid_id"]]
    caption_e5_384 = public_e5_all[matched_e5_indices].astype(np.float32)
    assert caption_e5_384.shape == (7046, 384)

    # 3. Outer Splits (assert 0% creator overlap)
    print("Generating 5 creator-disjoint outer splits...", flush=True)
    splits = {}
    creators_arr = df_matched["user_name"].values
    for seed in SEEDS:
        gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
        tr, te = next(gss.split(df_matched, groups=creators_arr))
        tr_c = set(df_matched.iloc[tr]["user_name"])
        te_c = set(df_matched.iloc[te]["user_name"])
        overlap = tr_c.intersection(te_c)
        assert len(overlap) == 0, f"Creator overlap detected in seed {seed}!"
        splits[seed] = (tr, te)
        print(f"Seed {seed}: train={len(tr)} ({len(tr_c)} cr), test={len(te)} ({len(te_c)} cr)", flush=True)

    # 4. Feature Builders for a given split
    def build_features_for_split(train_df, test_df, tr_idx, te_idx):
        # Target y1
        share_median = train_df["vid_nshare"].median()
        if pd.isna(share_median):
            share_median = 0.0
        w_tr = (
            train_df["vid_nview"].fillna(0)
            + 3.0 * train_df["vid_nlike"].fillna(0)
            + 5.0 * train_df["vid_ncomment"].fillna(0)
            + 7.0 * train_df["vid_nshare"].fillna(share_median)
            + 4.0 * train_df["vid_nsave"].fillna(0)
        ).to_numpy(dtype=float)
        w_te = (
            test_df["vid_nview"].fillna(0)
            + 3.0 * test_df["vid_nlike"].fillna(0)
            + 5.0 * test_df["vid_ncomment"].fillna(0)
            + 7.0 * test_df["vid_nshare"].fillna(share_median)
            + 4.0 * test_df["vid_nsave"].fillna(0)
        ).to_numpy(dtype=float)

        q99 = float(np.percentile(w_tr, 99.0))
        age_tr = np.maximum(train_df["T_exist"].to_numpy(dtype=float), 1.0)
        age_te = np.maximum(test_df["T_exist"].to_numpy(dtype=float), 1.0)
        y1_tr = np.log1p(np.minimum(w_tr, q99) / age_tr)
        y1_te = np.log1p(np.minimum(w_te, q99) / age_te)

        # Budget A (7 features)
        def get_meta(df_sub):
            meta = extract_time_features(df_sub)
            raw_dur = pd.to_numeric(df_sub["vid_duration_sec"], errors="coerce").copy()
            orig_zero = raw_dur.isna() | (raw_dur <= 0)
            dur_col = raw_dur.copy()
            dur_col.loc[orig_zero] = np.nan
            meta["vid_duration_sec"] = dur_col.values
            meta["dur_missing"] = orig_zero.astype(float).values
            return meta.to_numpy(dtype=np.float32)

        X_A_tr = get_meta(train_df)
        X_A_te = get_meta(test_df)

        # Budget B (27 features: A + 10 caption SVD + 10 tag SVD)
        cap_tr = train_df["vid_desc_clean"].fillna("").astype(str)
        cap_te = test_df["vid_desc_clean"].fillna("").astype(str)
        tag_tr = train_df["vid_hashtags_normalized"].fillna("").astype(str)
        tag_te = test_df["vid_hashtags_normalized"].fillna("").astype(str)

        vec_cap = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        sp_cap_tr = vec_cap.fit_transform(cap_tr)
        sp_cap_te = vec_cap.transform(cap_te)
        if sp_cap_tr.shape[1] > 1:
            svd_cap = TruncatedSVD(n_components=min(10, sp_cap_tr.shape[1] - 1), random_state=0)
            svd_cap_tr = svd_cap.fit_transform(sp_cap_tr)
            svd_cap_te = svd_cap.transform(sp_cap_te)
        else:
            svd_cap_tr = sp_cap_tr.toarray()
            svd_cap_te = sp_cap_te.toarray()
        if svd_cap_tr.shape[1] < 10:
            svd_cap_tr = np.pad(svd_cap_tr, ((0, 0), (0, 10 - svd_cap_tr.shape[1])))
            svd_cap_te = np.pad(svd_cap_te, ((0, 0), (0, 10 - svd_cap_te.shape[1])))

        vec_tag = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        sp_tag_tr = vec_tag.fit_transform(tag_tr)
        sp_tag_te = vec_tag.transform(tag_te)
        if sp_tag_tr.shape[1] > 1:
            svd_tag = TruncatedSVD(n_components=min(10, sp_tag_tr.shape[1] - 1), random_state=0)
            svd_tag_tr = svd_tag.fit_transform(sp_tag_tr)
            svd_tag_te = svd_tag.transform(sp_tag_te)
        else:
            svd_tag_tr = sp_tag_tr.toarray()
            svd_tag_te = sp_tag_te.toarray()
        if svd_tag_tr.shape[1] < 10:
            svd_tag_tr = np.pad(svd_tag_tr, ((0, 0), (0, 10 - svd_tag_tr.shape[1])))
            svd_tag_te = np.pad(svd_tag_te, ((0, 0), (0, 10 - svd_tag_te.shape[1])))

        X_B_tr = np.column_stack([X_A_tr, svd_cap_tr, svd_tag_tr]).astype(np.float32)
        X_B_te = np.column_stack([X_A_te, svd_cap_te, svd_tag_te]).astype(np.float32)

        # Budget B_E5 (391 features: A + caption E5)
        X_BE5_tr = np.column_stack([X_A_tr, caption_e5_384[tr_idx]]).astype(np.float32)
        X_BE5_te = np.column_stack([X_A_te, caption_e5_384[te_idx]]).astype(np.float32)

        # M alone (385 features)
        X_M_tr = M_matrix[tr_idx]
        X_M_te = M_matrix[te_idx]

        # Budget A+M (392 features)
        X_AM_tr = np.column_stack([X_A_tr, X_M_tr]).astype(np.float32)
        X_AM_te = np.column_stack([X_A_te, X_M_te]).astype(np.float32)

        # Budget B_E5+M (776 features)
        X_BE5M_tr = np.column_stack([X_BE5_tr, X_M_tr]).astype(np.float32)
        X_BE5M_te = np.column_stack([X_BE5_te, X_M_te]).astype(np.float32)

        features = {
            "A": (X_A_tr, X_A_te),
            "B": (X_B_tr, X_B_te),
            "B_E5": (X_BE5_tr, X_BE5_te),
            "A+M": (X_AM_tr, X_AM_te),
            "B_E5+M": (X_BE5M_tr, X_BE5M_te),
            "M": (X_M_tr, X_M_te),
        }
        return features, y1_tr, y1_te

    # 4. Feature Builders for splits (pre-cache for all 5 outer splits)
    print("Pre-building split features...", flush=True)
    split_features_cache = {}
    for seed in SEEDS:
        tr_idx, te_idx = splits[seed]
        tr_df = df_matched.iloc[tr_idx]
        te_df = df_matched.iloc[te_idx]
        feats, y_tr, y_te = build_features_for_split(tr_df, te_df, tr_idx, te_idx)
        split_features_cache[seed] = (feats, y_tr, y_te, tr_idx, te_idx)

    # 5. Fit Primary Arms across 5 seeds
    ARMS = ["A", "B", "B_E5", "A+M", "B_E5+M", "M"]
    row_preds_file = OUT_DIR / "row_predictions.csv"
    arm_metrics_file = OUT_DIR / "arm_metrics.csv"
    contrasts_file = OUT_DIR / "contrasts.csv"

    if row_preds_file.exists() and arm_metrics_file.exists() and contrasts_file.exists():
        print(f"Loading existing primary evaluation results from {OUT_DIR}...", flush=True)
        df_row_preds = pd.read_csv(row_preds_file)
        df_arm_metrics = pd.read_csv(arm_metrics_file)
        df_contrasts = pd.read_csv(contrasts_file)
        eval_dfs_by_seed = {s: df_row_preds[df_row_preds["seed"] == s].copy() for s in SEEDS}
    else:
        print("\n--- Fitting Primary 6 Arms Across 5 Seeds ---", flush=True)
        fit_tasks = []
        for seed in SEEDS:
            feats, y_tr, y_te, tr_idx, te_idx = split_features_cache[seed]
            for arm in ARMS:
                X_tr, X_te = feats[arm]
                fit_tasks.append((seed, arm, X_tr, y_tr, X_te, y_te, te_idx))

        def fit_and_predict_cb(task):
            seed, arm, X_tr, y_tr, X_te, y_te, te_idx = task
            cb = CatBoostRegressor(
                iterations=500,
                learning_rate=0.05,
                depth=6,
                loss_function="RMSE",
                random_seed=0,
                thread_count=4,
                verbose=0,
            )
            cb.fit(X_tr, y_tr)
            pred = cb.predict(X_te)
            return seed, arm, pred, te_idx

        t0_fit = time.time()
        results = Parallel(n_jobs=3)(delayed(fit_and_predict_cb)(t) for t in fit_tasks)
        print(f"Primary 30 fits completed in {time.time() - t0_fit:.2f}s", flush=True)

        # Organize predictions
        eval_dfs_by_seed = {seed: df_matched.iloc[splits[seed][1]][["vid_id", "user_name"]].copy() for seed in SEEDS}
        for seed in SEEDS:
            eval_dfs_by_seed[seed]["seed"] = seed
            eval_dfs_by_seed[seed]["row_id"] = splits[seed][1]
            eval_dfs_by_seed[seed]["post_key"] = df_matched_table.iloc[splits[seed][1]]["post_key"].values
            eval_dfs_by_seed[seed]["url_id"] = df_matched_table.iloc[splits[seed][1]]["url_id"].values
            eval_dfs_by_seed[seed]["creator"] = df_matched_table.iloc[splits[seed][1]]["creator"].values
            eval_dfs_by_seed[seed]["quality_flag"] = df_matched_table.iloc[splits[seed][1]]["quality_flag"].values
            _, _, y_te, _, _ = split_features_cache[seed]
            eval_dfs_by_seed[seed]["y_true"] = y_te

        for seed, arm, pred, te_idx in results:
            eval_dfs_by_seed[seed][f"pred_{arm}"] = pred

        df_row_preds = pd.concat([eval_dfs_by_seed[s] for s in SEEDS], ignore_index=True)
        df_row_preds.to_csv(row_preds_file, index=False)
        print(f"Saved row_predictions.csv ({len(df_row_preds)} pooled rows)", flush=True)

        # 6. Compute Arm Metrics
        print("\n--- Computing Arm Metrics ---", flush=True)
        arm_metrics_rows = []
        n_feats_map = {"A": 7, "B": 27, "B_E5": 391, "A+M": 392, "B_E5+M": 776, "M": 385}

        for arm in ARMS:
            p_col = f"pred_{arm}"
            pooled_r, _ = spearmanr(df_row_preds["y_true"], df_row_preds[p_col])
            cent_r = compute_centered_rho(df_row_preds["y_true"].values, df_row_preds[p_col].values, df_row_preds["creator"].values)
            ndcg10 = compute_ndcg_top_k(df_row_preds["y_true"].values, df_row_preds[p_col].values)
            p10 = compute_precision_top_k(df_row_preds["y_true"].values, df_row_preds[p_col].values)

            seed_rhos = []
            for s in SEEDS:
                sub_s = eval_dfs_by_seed[s]
                r_s, _ = spearmanr(sub_s["y_true"], sub_s[p_col])
                seed_rhos.append(r_s)

            y_all_pos = df_row_preds["y_true"].values - np.min(df_row_preds["y_true"].values)
            k_10 = int(np.ceil(0.10 * len(df_row_preds)))
            rand_p10 = k_10 / len(df_row_preds)
            discounts = 1.0 / np.log2(np.arange(2, k_10 + 2))
            dcg_max = np.sum(np.sort(y_all_pos)[::-1][:k_10] * discounts)
            rand_ndcg10 = float((np.mean(y_all_pos) * np.sum(discounts)) / dcg_max)

            arm_metrics_rows.append({
                "arm": arm,
                "n_features": n_feats_map[arm],
                "pooled_rho": float(pooled_r),
                "centered_rho": float(cent_r),
                "ndcg10": float(ndcg10),
                "p10": float(p10),
                "seed_mean_rho": float(np.mean(seed_rhos)),
                "seed_sd_rho": float(np.std(seed_rhos, ddof=1)),
                "random_ndcg10": rand_ndcg10,
                "random_p10": float(rand_p10),
                "note": "Evaluated across 5 outer folds (test_size=0.2)",
            })
        df_arm_metrics = pd.DataFrame(arm_metrics_rows)
        df_arm_metrics.to_csv(arm_metrics_file, index=False)
        print(df_arm_metrics[["arm", "pooled_rho", "centered_rho", "ndcg10", "p10", "seed_mean_rho"]].to_string())

        # 7. Contrasts & Bootstrap Inference
        print("\n--- Running Bootstrap Inference (2,000 draws) ---", flush=True)
        contrasts_spec = [
            ("A+M minus A", "pred_A", "pred_A+M", "primary"),
            ("B_E5+M minus B_E5", "pred_B_E5", "pred_B_E5+M", "primary"),
            ("B_E5 minus B", "pred_B", "pred_B_E5", "secondary"),
            ("B minus A", "pred_A", "pred_B", "secondary"),
        ]

        contrast_rows = []
        y_true_all = df_row_preds["y_true"].values
        creators_all = df_row_preds["creator"].values

        for label, base_col, ext_col, family in contrasts_spec:
            p_b = df_row_preds[base_col].values
            p_e = df_row_preds[ext_col].values

            boot_res = run_creator_cluster_bootstrap(
                y_true_all, p_b, p_e, creators_all, metric_name="pooled_rho", n_boot=N_BOOTSTRAP, seed=42
            )
            r_b, _ = spearmanr(y_true_all, p_b)
            r_e, _ = spearmanr(y_true_all, p_e)
            aligned_diff = float(r_e - r_b)

            contrast_rows.append({
                "contrast": label,
                "metric": "pooled_rho",
                "aligned_diff": aligned_diff,
                "ci_95_low": boot_res["ci_95_low"],
                "ci_95_high": boot_res["ci_95_high"],
                "bonferroni_975_low": boot_res["bonferroni_975_low"] if family == "primary" else np.nan,
                "bonferroni_975_high": boot_res["bonferroni_975_high"] if family == "primary" else np.nan,
                "family": family,
                "note": "2000 creator-cluster bootstrap draws (seed 42)",
            })

            if family == "primary":
                for met in ["centered_rho", "ndcg10", "p10"]:
                    b_m = run_creator_cluster_bootstrap(
                        y_true_all, p_b, p_e, creators_all, metric_name=met, n_boot=N_BOOTSTRAP, seed=42
                    )
                    if met == "centered_rho":
                        v_b = compute_centered_rho(y_true_all, p_b, creators_all)
                        v_e = compute_centered_rho(y_true_all, p_e, creators_all)
                    elif met == "ndcg10":
                        v_b = compute_ndcg_top_k(y_true_all, p_b)
                        v_e = compute_ndcg_top_k(y_true_all, p_e)
                    else:
                        v_b = compute_precision_top_k(y_true_all, p_b)
                        v_e = compute_precision_top_k(y_true_all, p_e)

                    contrast_rows.append({
                        "contrast": label,
                        "metric": met,
                        "aligned_diff": float(v_e - v_b),
                        "ci_95_low": b_m["ci_95_low"],
                        "ci_95_high": b_m["ci_95_high"],
                        "bonferroni_975_low": np.nan,
                        "bonferroni_975_high": np.nan,
                        "family": "secondary",
                        "note": f"Secondary metric {met}",
                    })

        df_contrasts = pd.DataFrame(contrast_rows)
        df_contrasts.to_csv(contrasts_file, index=False)
        print(df_contrasts[["contrast", "metric", "aligned_diff", "ci_95_low", "ci_95_high", "bonferroni_975_low", "bonferroni_975_high"]].to_string())

    # 8. Within-Creator Permutation Controls (10 seeds)
    perm_contrasts_file = OUT_DIR / "permutation_contrasts.csv"
    checkpoint_perm_file = OUT_DIR / "checkpoint_perm_preds.csv"

    if perm_contrasts_file.exists():
        print(f"Loading existing permutation contrasts from {perm_contrasts_file}...", flush=True)
        df_perm_contrasts = pd.read_csv(perm_contrasts_file)
    else:
        print("\n--- Running Within-Creator Permutation Controls (10 seeds) ---", flush=True)
        completed_seeds = set()
        if checkpoint_perm_file.exists():
            try:
                df_chk = pd.read_csv(checkpoint_perm_file)
                completed_seeds = set(df_chk["perm_seed"].unique())
                print(f"Resuming permutation fits: already completed seeds {sorted(completed_seeds)}", flush=True)
            except Exception as e:
                print(f"Failed to read checkpoint ({e}), restarting permutations...", flush=True)

        def fit_perm_one(task):
            p_seed, o_seed, arm, X_tr, y_tr, X_te, y_te, te_idx = task
            cb = CatBoostRegressor(
                iterations=500,
                learning_rate=0.05,
                depth=6,
                loss_function="RMSE",
                random_seed=0,
                thread_count=4,
                verbose=0,
            )
            cb.fit(X_tr, y_tr)
            pred = cb.predict(X_te)
            return p_seed, o_seed, arm, pred, te_idx

        for p_seed in PERM_SEEDS:
            if p_seed in completed_seeds:
                continue
            t0_p_seed = time.time()
            p_tasks = []
            for o_seed in SEEDS:
                feats, y_tr, y_te, tr_idx, te_idx = split_features_cache[o_seed]
                tr_df = df_matched.iloc[tr_idx]
                te_df = df_matched.iloc[te_idx]

                M_tr_perm = permute_m_within_creator(M_matrix[tr_idx], tr_df["user_name"].values, seed=p_seed)
                M_te_perm = permute_m_within_creator(M_matrix[te_idx], te_df["user_name"].values, seed=p_seed)

                X_A_tr, X_A_te = feats["A"]
                X_AM_tr_perm = np.column_stack([X_A_tr, M_tr_perm]).astype(np.float32)
                X_AM_te_perm = np.column_stack([X_A_te, M_te_perm]).astype(np.float32)

                X_BE5_tr, X_BE5_te = feats["B_E5"]
                X_BE5M_tr_perm = np.column_stack([X_BE5_tr, M_tr_perm]).astype(np.float32)
                X_BE5M_te_perm = np.column_stack([X_BE5_te, M_te_perm]).astype(np.float32)

                p_tasks.append((p_seed, o_seed, "A+M", X_AM_tr_perm, y_tr, X_AM_te_perm, y_te, te_idx))
                p_tasks.append((p_seed, o_seed, "B_E5+M", X_BE5M_tr_perm, y_tr, X_BE5M_te_perm, y_te, te_idx))

            p_results = Parallel(n_jobs=3)(delayed(fit_perm_one)(t) for t in p_tasks)

            new_chk_dfs = []
            for p_s, o_s, arm, pred, te_idx in p_results:
                sub_df = pd.DataFrame({
                    "perm_seed": p_s,
                    "outer_seed": o_s,
                    "arm": arm,
                    "vid_id": df_matched.iloc[te_idx]["vid_id"].values,
                    "y_true": split_features_cache[o_s][2],
                    "pred": pred,
                })
                new_chk_dfs.append(sub_df)
            df_new_chk = pd.concat(new_chk_dfs, ignore_index=True)

            if checkpoint_perm_file.exists():
                df_new_chk.to_csv(checkpoint_perm_file, mode="a", header=False, index=False)
            else:
                df_new_chk.to_csv(checkpoint_perm_file, mode="w", header=True, index=False)
            print(f"Permutation seed {p_seed}/9 complete in {time.time() - t0_p_seed:.1f}s (saved to checkpoint)", flush=True)

        # Compute permutation contrasts from checkpoint
        df_chk_all = pd.read_csv(checkpoint_perm_file)
        perm_contrast_rows = []
        aligned_rho_map = {
            "A+M": df_arm_metrics.set_index("arm").loc["A+M", "pooled_rho"],
            "B_E5+M": df_arm_metrics.set_index("arm").loc["B_E5+M", "pooled_rho"],
        }

        for arm in ["A+M", "B_E5+M"]:
            perm_rhos = []
            for p_s in PERM_SEEDS:
                sub = df_chk_all[(df_chk_all["perm_seed"] == p_s) & (df_chk_all["arm"] == arm)]
                r, _ = spearmanr(sub["y_true"], sub["pred"])
                perm_rhos.append(r)

            aligned_r = aligned_rho_map[arm]
            mean_p_r = float(np.mean(perm_rhos))
            sd_p_r = float(np.std(perm_rhos, ddof=1))
            drop = aligned_r - mean_p_r

            perm_contrast_rows.append({
                "arm": arm,
                "aligned_rho": float(aligned_r),
                "permuted_rho_mean": mean_p_r,
                "permuted_rho_sd": sd_p_r,
                "aligned_minus_permuted": float(drop),
                "range_low": float(np.min(perm_rhos)),
                "range_high": float(np.max(perm_rhos)),
                "n_perms": len(perm_rhos),
                "note": "10 within-creator permutation seeds (0-9) retrained across all 5 splits",
            })

        df_perm_contrasts = pd.DataFrame(perm_contrast_rows)
        df_perm_contrasts.to_csv(perm_contrasts_file, index=False)
        print(df_perm_contrasts.to_string())

    # 9. Selection Sensitivities (Quality Strata)
    strata_file = OUT_DIR / "strata_metrics.csv"
    if strata_file.exists():
        print(f"Loading existing strata metrics from {strata_file}...", flush=True)
        df_strata = pd.read_csv(strata_file)
    else:
        print("\n--- Running Selection Sensitivities (Quality Strata) ---", flush=True)
        strata_rows = []
        STRATA = ["CLEAN", "NEEDS_REVIEW", "LYRICS_NOISE_MASKED"]

        # Part A: Held-out evaluation of primary fits on strata
        for st in STRATA:
            sub_st = df_row_preds[df_row_preds["quality_flag"] == st].copy()
            n_vids_st = len(sub_st)
            n_cr_st = sub_st["creator"].nunique()

            for arm in ["B_E5", "B_E5+M"]:
                r_pool, _ = spearmanr(sub_st["y_true"], sub_st[f"pred_{arm}"])
                r_cent = compute_centered_rho(sub_st["y_true"].values, sub_st[f"pred_{arm}"].values, sub_st["creator"].values)
                delta = np.nan
                if arm == "B_E5+M":
                    r_base, _ = spearmanr(sub_st["y_true"], sub_st["pred_B_E5"])
                    delta = float(r_pool - r_base)

                strata_rows.append({
                    "mode": "held_out_eval",
                    "stratum": st,
                    "arm": arm,
                    "n_videos": n_vids_st,
                    "n_creators": n_cr_st,
                    "pooled_rho": float(r_pool),
                    "centered_rho": float(r_cent),
                    "delta_vs_comparator": delta,
                    "note": f"Evaluated primary model predictions on held-out {st} rows",
                })

        # Part B: Within-stratum refits
        print("Fitting stratum-specific refits...", flush=True)
        refit_tasks = []
        for st in STRATA:
            st_mask = df_matched_table["quality_flag"] == st
            df_st = df_matched[st_mask].copy()
            st_global_indices = np.where(st_mask.values)[0]
            global_to_st_idx = {g: i for i, g in enumerate(st_global_indices)}

            for o_seed in SEEDS:
                tr_orig, te_orig = splits[o_seed]
                tr_st_global = [g for g in tr_orig if g in global_to_st_idx]
                te_st_global = [g for g in te_orig if g in global_to_st_idx]

                tr_st_local = [global_to_st_idx[g] for g in tr_st_global]
                te_st_local = [global_to_st_idx[g] for g in te_st_global]

                if len(te_st_local) == 0:
                    continue

                tr_st_df = df_st.iloc[tr_st_local]
                te_st_df = df_st.iloc[te_st_local]

                feats_st, y_tr_st, y_te_st = build_features_for_split(tr_st_df, te_st_df, tr_st_global, te_st_global)

                for arm in ["B_E5", "B_E5+M"]:
                    X_tr, X_te = feats_st[arm]
                    refit_tasks.append((st, o_seed, arm, X_tr, y_tr_st, X_te, y_te_st, te_st_global))

        def fit_refit_one(task):
            st, o_seed, arm, X_tr, y_tr, X_te, y_te, te_global_idx = task
            cb = CatBoostRegressor(
                iterations=500,
                learning_rate=0.05,
                depth=6,
                loss_function="RMSE",
                random_seed=0,
                thread_count=4,
                verbose=0,
            )
            cb.fit(X_tr, y_tr)
            pred = cb.predict(X_te)
            return st, o_seed, arm, pred, y_te, te_global_idx

        refit_results = Parallel(n_jobs=3)(delayed(fit_refit_one)(t) for t in refit_tasks)
        print(f"Strata refits ({len(refit_tasks)} fits) completed.", flush=True)

        st_preds_dict = {(st, arm): [] for st in STRATA for arm in ["B_E5", "B_E5+M"]}
        for st, o_seed, arm, pred, y_te, te_global_idx in refit_results:
            sub_te = pd.DataFrame({
                "global_idx": te_global_idx,
                "creator": df_matched.iloc[te_global_idx]["user_name"].values,
                "y_true": y_te,
                "pred": pred,
            })
            st_preds_dict[(st, arm)].append(sub_te)

        for st in STRATA:
            if len(st_preds_dict[(st, "B_E5")]) == 0:
                continue
            p_b_df = pd.concat(st_preds_dict[(st, "B_E5")], ignore_index=True)
            p_e_df = pd.concat(st_preds_dict[(st, "B_E5+M")], ignore_index=True)

            r_pool_b, _ = spearmanr(p_b_df["y_true"], p_b_df["pred"])
            r_pool_e, _ = spearmanr(p_e_df["y_true"], p_e_df["pred"])
            r_cent_b = compute_centered_rho(p_b_df["y_true"].values, p_b_df["pred"].values, p_b_df["creator"].values)
            r_cent_e = compute_centered_rho(p_e_df["y_true"].values, p_e_df["pred"].values, p_e_df["creator"].values)

            strata_rows.append({
                "mode": "stratum_refit",
                "stratum": st,
                "arm": "B_E5",
                "n_videos": len(p_b_df),
                "n_creators": p_b_df["creator"].nunique(),
                "pooled_rho": float(r_pool_b),
                "centered_rho": float(r_cent_b),
                "delta_vs_comparator": np.nan,
                "note": f"Refit on {st} training videos only",
            })
            strata_rows.append({
                "mode": "stratum_refit",
                "stratum": st,
                "arm": "B_E5+M",
                "n_videos": len(p_e_df),
                "n_creators": p_e_df["creator"].nunique(),
                "pooled_rho": float(r_pool_e),
                "centered_rho": float(r_cent_e),
                "delta_vs_comparator": float(r_pool_e - r_pool_b),
                "note": f"Refit on {st} training videos only",
            })

        df_strata = pd.DataFrame(strata_rows)
        df_strata.to_csv(strata_file, index=False)
        print(df_strata.to_string())


    # 10. Selection Check (7,046 Matched vs 9,114 Full-Corpus)
    print("\n--- Running Selection Check (7,046 vs 9,114) ---", flush=True)
    df_v2_seeds = pd.read_csv(FROZEN_V2_SEEDS_PATH)
    sel_check_rows = []
    for arm in ["A", "B", "B_E5"]:
        matched_seed_mean = float(df_arm_metrics.set_index("arm").loc[arm, "seed_mean_rho"])
        sub_full = df_v2_seeds[
            (df_v2_seeds["model"] == "CatBoost")
            & (df_v2_seeds["budget"] == arm)
            & (df_v2_seeds["target"] == "y1")
            & (df_v2_seeds["snapshot"] == "latest")
        ]
        full_seed_mean = float(sub_full["pooled_rho"].mean())
        delta_sel = matched_seed_mean - full_seed_mean
        sel_check_rows.append({
            "arm": arm,
            "full_9114_seed_mean_rho": full_seed_mean,
            "matched_7046_seed_mean_rho": matched_seed_mean,
            "cohort_diff": float(delta_sel),
            "note": "Descriptive cross-cohort comparison between 5-seed means, not an isolated causal selection effect",
        })
    df_sel_check = pd.DataFrame(sel_check_rows)
    df_sel_check.to_csv(OUT_DIR / "selection_effect.csv", index=False)
    print(df_sel_check.to_string())

    # 11. Rank-Covariance Decomposition
    print("\n--- Computing Rank-Covariance Decomposition ---", flush=True)
    decomp = compute_rank_decomposition_for_pair(
        df_row_preds["y_true"].values,
        df_row_preds["creator"].values,
        df_row_preds["pred_B_E5"].values,
        df_row_preds["pred_B_E5+M"].values,
    )
    decomp_rows = [
        {
            "arm": "B_E5",
            "rho_pooled": decomp["base_rho"],
            "c_between": decomp["base_c_between"],
            "c_within": decomp["base_c_within"],
            "c_between_share": decomp["base_c_between"] / decomp["base_rho"],
            "c_within_share": decomp["base_c_within"] / decomp["base_rho"],
            "note": "Between + Within creator rank covariance",
        },
        {
            "arm": "B_E5+M",
            "rho_pooled": decomp["ext_rho"],
            "c_between": decomp["ext_c_between"],
            "c_within": decomp["ext_c_within"],
            "c_between_share": decomp["ext_c_between"] / decomp["ext_rho"],
            "c_within_share": decomp["ext_c_within"] / decomp["ext_rho"],
            "note": "Between + Within creator rank covariance",
        },
        {
            "arm": "B_E5+M minus B_E5",
            "rho_pooled": decomp["delta_rho"],
            "c_between": decomp["delta_c_between"],
            "c_within": decomp["delta_c_within"],
            "c_between_share": np.nan,
            "c_within_share": np.nan,
            "note": "Rank covariance difference split",
        },
    ]
    df_decomp = pd.DataFrame(decomp_rows)
    df_decomp.to_csv(OUT_DIR / "rank_decomposition.csv", index=False)
    print(df_decomp.to_string())

    # 12. Write Compliant DESIGN.md, RESULTS_G11.md, and Verified Metadata
    print("Writing DESIGN.md and RESULTS_G11.md via repair_g11_reports...", flush=True)
    from repair_g11_reports import run_repairs
    run_repairs()

    elapsed_total = round(time.time() - t0_suite, 2)
    prim_am = df_contrasts[(df_contrasts["contrast"] == "A+M minus A") & (df_contrasts["metric"] == "pooled_rho")].iloc[0]
    prim_be5m = df_contrasts[(df_contrasts["contrast"] == "B_E5+M minus B_E5") & (df_contrasts["metric"] == "pooled_rho")].iloc[0]
    perm_be5m = df_perm_contrasts[df_perm_contrasts["arm"] == "B_E5+M"].iloc[0]

    print("Task G11 complete. All artifacts generated successfully.", flush=True)
    return {

        "elapsed_total": elapsed_total,
        "prim_am_delta": prim_am["aligned_diff"],
        "prim_be5m_delta": prim_be5m["aligned_diff"],
        "perm_be5m_drop": perm_be5m["aligned_minus_permuted"],
    }


if __name__ == "__main__":
    run_g11_suite()
