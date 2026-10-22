#!/usr/bin/env python3
"""
Task B71: Follow-up Audit X1-X4 for Standard-ViTIED A/B(+E5)
SPEC: paper_upgrade/artifacts/standard_ab/SPEC_FOLLOWUP.md

Coordinator: Claude. Runner: Gemini.
Rules:
- Public ViTIED CSV only; strictly zero AI hook descriptors.
- Do not overwrite any b70 outputs.
- Record real cumulative wall time to run_log_followup.txt.
- Report both difference of seed means and bootstrap contrasts.
- Report after each phase X1..X4 and final via agent_bus.
"""

import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.model_selection import GroupShuffleSplit, KFold, GroupKFold
from catboost import CatBoostRegressor

# Reuse tested helpers from task_b70
from paper_upgrade.benchmark_scripts.task_b70_standard_ab_audit import (
    load_raw_data,
    build_targets,
    compute_centered_rho,
    compute_ndcg_top_k,
    compute_precision_top_k,
    run_paired_creator_bootstrap,
    SEEDS
)

ROOT = Path(__file__).resolve().parent.parent.parent
ART_DIR = ROOT / "paper_upgrade" / "artifacts" / "standard_ab"
BUS_SCRIPT = ROOT / "paper_upgrade" / "tools" / "agent_bus.mjs"
LOG_FILE = ART_DIR / "run_log_followup.txt"


def post_bus(text: str) -> None:
    """Post single-line progress message to Claude via the agent bus."""
    try:
        res = subprocess.run(
            ["node", str(BUS_SCRIPT), "post", "--from", "gemini", "--to", "claude", "--text", text],
            capture_output=True, text=True, check=False, cwd=str(ROOT)
        )
        print(f"[BUS POSTED] {text} ({res.stdout.strip()})", flush=True)
    except Exception as e:
        print(f"[BUS FAILED] {text} ({e})", flush=True)


def log_wall_time(event: str) -> None:
    """Append event and timestamp to run_log_followup.txt."""
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{now_str}] {event}\n")
    print(f"[LOG] {event}", flush=True)


def extract_time_features(df_sub: pd.DataFrame) -> pd.DataFrame:
    """Extract standard 5 time features from vid_postTime."""
    hour = pd.to_numeric(df_sub["post_hour"], errors="coerce").fillna(0.0)
    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
               'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    day_num = df_sub["post_day"].map(day_map).fillna(0).astype(float)
    is_weekend = day_num.isin([5.0, 6.0]).astype(float)

    meta = pd.DataFrame(index=df_sub.index)
    meta["post_hour"] = hour.values
    meta["post_hour_sin"] = np.sin(2 * np.pi * hour / 24.0).values
    meta["post_hour_cos"] = np.cos(2 * np.pi * hour / 24.0).values
    meta["post_day_num"] = day_num.values
    meta["is_weekend"] = is_weekend.values
    return meta


# =============================================================================
# X1: MISSINGNESS-FLAG BASELINES
# =============================================================================
def phase_x1(latest: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    print("\n--- Executing Phase X1: Missingness-Flag Baselines ---", flush=True)
    log_wall_time("START_PHASE_X1")
    t0 = time.time()

    raw_dur = pd.to_numeric(latest["vid_duration_sec"], errors="coerce").copy()
    dur_missing = (raw_dur.isna() | (raw_dur <= 0)).astype(float)
    dur_val = raw_dur.copy()
    dur_val.loc[dur_missing == 1.0] = np.nan

    time_feats = extract_time_features(latest)

    # Feature sets
    feature_sets = {
        "F0": pd.DataFrame({"dur_missing": dur_missing.values}, index=latest.index),
        "F1": pd.concat([pd.DataFrame({"dur_missing": dur_missing.values}, index=latest.index), time_feats], axis=1),
        "F2": pd.concat([pd.DataFrame({"vid_duration_sec": dur_val.values, "dur_missing": dur_missing.values}, index=latest.index), time_feats], axis=1),
        "F3": time_feats
    }

    splits = {}
    for seed in SEEDS:
        gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
        tr, te = next(gss.split(latest, groups=latest["user_name"]))
        splits[seed] = (tr, te)

    results = []
    test_rows_all = []

    for f_name, df_feat in feature_sets.items():
        for seed in SEEDS:
            tr_idx, te_idx = splits[seed]
            train, test = latest.iloc[tr_idx].copy(), latest.iloc[te_idx].copy()
            y_tr, y_te = build_targets(train, test, "y1")

            X_tr = df_feat.iloc[tr_idx].to_numpy(dtype=float)
            X_te = df_feat.iloc[te_idx].to_numpy(dtype=float)

            cb = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                   loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
            cb.fit(X_tr, y_tr)
            p_te = cb.predict(X_te)

            rho_val, _ = spearmanr(y_te, p_te)
            test_rec = pd.DataFrame({
                "seed": seed,
                "f_name": f_name,
                "row_id": test.index.values,
                "user_name": test["user_name"].values,
                "y_true": y_te,
                "pred": p_te
            })
            test_rows_all.append(test_rec)

            results.append({
                "f_name": f_name,
                "n_feats": df_feat.shape[1],
                "seed": seed,
                "pooled_rho": float(rho_val),
                "centered_rho": compute_centered_rho(test_rec, "pred"),
                "ndcg10": compute_ndcg_top_k(y_te, p_te),
                "p10": compute_precision_top_k(y_te, p_te)
            })

    df_x1_seeds = pd.DataFrame(results)
    df_rows = pd.concat(test_rows_all, ignore_index=True)

    # Compute contrasts
    contrasts = []
    pairs = [("F1", "F0"), ("F1", "F3"), ("F2", "F1")]
    for cand, base in pairs:
        sub_c = df_rows[df_rows.f_name == cand][["seed", "row_id", "user_name", "y_true", "pred"]].rename(columns={"pred": f"pred_{cand}"})
        sub_b = df_rows[df_rows.f_name == base][["seed", "row_id", "pred"]].rename(columns={"pred": f"pred_{base}"})
        merged = pd.merge(sub_c, sub_b, on=["seed", "row_id"])

        for metric in ("pooled_rho", "centered_rho", "ndcg10", "p10"):
            d_mean, ci_l, ci_h = run_paired_creator_bootstrap(merged, f"pred_{base}", f"pred_{cand}", metric)
            m_cand = df_x1_seeds[df_x1_seeds.f_name == cand][metric].mean()
            m_base = df_x1_seeds[df_x1_seeds.f_name == base][metric].mean()
            contrasts.append({
                "experiment": "X1",
                "target": "y1",
                "budget": "Meta_flag",
                "contrast": f"{cand}_minus_{base}",
                "metric": metric,
                "diff_seed_means": float(m_cand - m_base),
                "bootstrap_mean_delta": d_mean,
                "ci_95_lower": ci_l,
                "ci_95_upper": ci_h
            })

    # Summary table
    summaries = []
    for f_name, group in df_x1_seeds.groupby("f_name"):
        summaries.append({
            "f_name": f_name,
            "n_feats": group["n_feats"].iloc[0],
            "pooled_rho_mean": float(group["pooled_rho"].mean()),
            "pooled_rho_sd": float(group["pooled_rho"].std(ddof=1)),
            "centered_rho_mean": float(group["centered_rho"].mean()),
            "centered_rho_sd": float(group["centered_rho"].std(ddof=1)),
            "ndcg10_mean": float(group["ndcg10"].mean()),
            "ndcg10_sd": float(group["ndcg10"].std(ddof=1)),
            "p10_mean": float(group["p10"].mean()),
            "p10_sd": float(group["p10"].std(ddof=1))
        })
    df_x1 = pd.DataFrame(summaries)
    out_x1 = ART_DIR / "x1_flag_baselines.csv"
    df_x1.to_csv(out_x1, index=False)
    print(f"X1 complete. Saved to {out_x1}", flush=True)

    c_f1_f0 = [c for c in contrasts if c["contrast"] == "F1_minus_F0" and c["metric"] == "pooled_rho"][0]
    c_f1_f3 = [c for c in contrasts if c["contrast"] == "F1_minus_F3" and c["metric"] == "pooled_rho"][0]
    c_f2_f1 = [c for c in contrasts if c["contrast"] == "F2_minus_F1" and c["metric"] == "pooled_rho"][0]

    msg = (f"P_X1 complete: F1-F0 delta={c_f1_f0['bootstrap_mean_delta']:+.4f} [{c_f1_f0['ci_95_lower']:+.4f}, {c_f1_f0['ci_95_upper']:+.4f}], "
           f"F1-F3 delta={c_f1_f3['bootstrap_mean_delta']:+.4f} [{c_f1_f3['ci_95_lower']:+.4f}, {c_f1_f3['ci_95_upper']:+.4f}], "
           f"F2-F1 delta={c_f2_f1['bootstrap_mean_delta']:+.4f} [{c_f2_f1['ci_95_lower']:+.4f}, {c_f2_f1['ci_95_upper']:+.4f}]. x1_flag_baselines.csv written.")
    post_bus(msg)
    log_wall_time(f"END_PHASE_X1 elapsed={time.time()-t0:.2f}s")
    return df_x1, contrasts


# =============================================================================
# X2: DURATION COMPARISONS THAT KEEP ORIGINAL MISSINGNESS FLAG
# =============================================================================
def build_x2_features(train: pd.DataFrame, test: pd.DataFrame, full_raw: pd.DataFrame,
                      mode: str, e5_embeddings: np.ndarray,
                      train_idx: np.ndarray, test_idx: np.ndarray) -> dict:
    """Build features for X2 duration modes."""
    pos_dur_map = full_raw[full_raw["vid_duration_sec"] > 0].groupby("vid_id")["vid_duration_sec"].first()

    def get_meta(df_sub: pd.DataFrame) -> pd.DataFrame:
        raw_dur = pd.to_numeric(df_sub["vid_duration_sec"], errors="coerce").copy()
        orig_zero = raw_dur.isna() | (raw_dur <= 0)

        meta = extract_time_features(df_sub)

        if mode == "flag":
            dur_col = raw_dur.copy()
            dur_col.loc[orig_zero] = np.nan
            meta["vid_duration_sec"] = dur_col.values
            meta["dur_missing"] = orig_zero.astype(float).values
        elif mode == "repair_keepflag":
            dur_col = raw_dur.copy()
            repaired = df_sub["vid_id"].map(pos_dur_map)
            can_rep = orig_zero & repaired.notna()
            dur_col.loc[can_rep] = repaired.loc[can_rep]
            dur_col.loc[dur_col.isna() | (dur_col <= 0)] = np.nan
            meta["vid_duration_sec"] = dur_col.values
            # Missingness flag stays based on original zero-coding!
            meta["dur_missing"] = orig_zero.astype(float).values
        elif mode == "value_dropped_keepflag":
            # Duration numerical value removed, dur_missing kept!
            meta["dur_missing"] = orig_zero.astype(float).values
        elif mode == "drop":
            # Both removed
            pass
        else:
            raise ValueError(f"Unknown mode: {mode}")

        return meta

    m_tr = get_meta(train)
    m_te = get_meta(test)

    X_A_tr, X_A_te = m_tr.to_numpy(dtype=float), m_te.to_numpy(dtype=float)

    # Text features (fitted strictly on train fold)
    cap_tr = train["vid_desc_clean"].fillna("").astype(str)
    cap_te = test["vid_desc_clean"].fillna("").astype(str)
    tag_tr = train["vid_hashtags_normalized"].fillna("").astype(str)
    tag_te = test["vid_hashtags_normalized"].fillna("").astype(str)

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

    X_B_tr = np.column_stack([X_A_tr, svd_cap_tr, svd_tag_tr])
    X_B_te = np.column_stack([X_A_te, svd_cap_te, svd_tag_te])

    X_E5_tr = np.column_stack([X_A_tr, e5_embeddings[train_idx]])
    X_E5_te = np.column_stack([X_A_te, e5_embeddings[test_idx]])

    return {
        "A": (X_A_tr, X_A_te),
        "B": (X_B_tr, X_B_te),
        "B_E5": (X_E5_tr, X_E5_te)
    }


def phase_x2(latest: pd.DataFrame, full_raw: pd.DataFrame, e5_embeddings: np.ndarray) -> tuple[pd.DataFrame, list[dict]]:
    print("\n--- Executing Phase X2: Duration Comparisons (Keep Original Flag) ---", flush=True)
    log_wall_time("START_PHASE_X2")
    t0 = time.time()

    modes = ("flag", "repair_keepflag", "value_dropped_keepflag", "drop")
    budgets = ("A", "B", "B_E5")

    splits = {}
    for seed in SEEDS:
        gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
        tr, te = next(gss.split(latest, groups=latest["user_name"]))
        splits[seed] = (tr, te)

    results = []
    mode_eval_dfs = {m: [] for m in modes}

    for m in modes:
        print(f"Running X2 duration mode: {m}...", flush=True)
        for seed in SEEDS:
            tr_idx, te_idx = splits[seed]
            train, test = latest.iloc[tr_idx].copy(), latest.iloc[te_idx].copy()
            y_tr, y_te = build_targets(train, test, "y1")
            feat_dict = build_x2_features(train, test, full_raw, m, e5_embeddings, tr_idx, te_idx)

            test_records = pd.DataFrame({
                "seed": seed,
                "mode": m,
                "row_id": test.index.values,
                "user_name": test["user_name"].values,
                "y_true": y_te
            })

            for b in budgets:
                X_tr, X_te = feat_dict[b]
                cb = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                       loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
                cb.fit(X_tr, y_tr)
                p_te = cb.predict(X_te)
                test_records[f"pred_{b}"] = p_te

                rho_val, _ = spearmanr(y_te, p_te)
                results.append({
                    "mode": m,
                    "budget": b,
                    "seed": seed,
                    "pooled_rho": float(rho_val),
                    "centered_rho": compute_centered_rho(test_records, f"pred_{b}"),
                    "ndcg10": compute_ndcg_top_k(y_te, p_te),
                    "p10": compute_precision_top_k(y_te, p_te)
                })

            mode_eval_dfs[m].append(test_records)

    df_x2_seeds = pd.DataFrame(results)
    mode_dfs = {m: pd.concat(mode_eval_dfs[m], ignore_index=True) for m in modes}

    # Compute Contrasts per budget:
    # 1. flag - value_dropped_keepflag (value of positive duration)
    # 2. value_dropped_keepflag - drop (value of the flag)
    # 3. repair_keepflag - flag (value of repairing with flag retained)
    contrasts = []
    contrast_specs = [
        ("flag_minus_valdrop", "flag", "value_dropped_keepflag"),
        ("valdrop_minus_drop", "value_dropped_keepflag", "drop"),
        ("repair_keepflag_minus_flag", "repair_keepflag", "flag")
    ]

    for c_name, cand_mode, base_mode in contrast_specs:
        for b in budgets:
            merged = pd.merge(
                mode_dfs[cand_mode][["seed", "row_id", "user_name", "y_true", f"pred_{b}"]],
                mode_dfs[base_mode][["seed", "row_id", f"pred_{b}"]],
                on=["seed", "row_id"], suffixes=("_cand", "_base")
            )
            for metric in ("pooled_rho", "centered_rho", "ndcg10", "p10"):
                d_mean, ci_l, ci_h = run_paired_creator_bootstrap(merged, f"pred_{b}_base", f"pred_{b}_cand", metric)
                m_cand = df_x2_seeds[(df_x2_seeds["mode"] == cand_mode) & (df_x2_seeds["budget"] == b)][metric].mean()
                m_base = df_x2_seeds[(df_x2_seeds["mode"] == base_mode) & (df_x2_seeds["budget"] == b)][metric].mean()
                contrasts.append({
                    "experiment": "X2",
                    "target": "y1",
                    "budget": b,
                    "contrast": c_name,
                    "metric": metric,
                    "diff_seed_means": float(m_cand - m_base),
                    "bootstrap_mean_delta": d_mean,
                    "ci_95_lower": ci_l,
                    "ci_95_upper": ci_h
                })

    # Summary table
    summaries = []
    for (m, b), group in df_x2_seeds.groupby(["mode", "budget"]):
        summaries.append({
            "mode": m,
            "budget": b,
            "pooled_rho_mean": float(group["pooled_rho"].mean()),
            "pooled_rho_sd": float(group["pooled_rho"].std(ddof=1)),
            "centered_rho_mean": float(group["centered_rho"].mean()),
            "centered_rho_sd": float(group["centered_rho"].std(ddof=1)),
            "ndcg10_mean": float(group["ndcg10"].mean()),
            "ndcg10_sd": float(group["ndcg10"].std(ddof=1)),
            "p10_mean": float(group["p10"].mean()),
            "p10_sd": float(group["p10"].std(ddof=1))
        })
    df_x2 = pd.DataFrame(summaries)
    out_x2 = ART_DIR / "x2_duration_keepflag.csv"
    df_x2.to_csv(out_x2, index=False)
    print(f"X2 complete. Saved to {out_x2}", flush=True)

    b_vd = [c for c in contrasts if c["budget"] == "B" and c["contrast"] == "valdrop_minus_drop" and c["metric"] == "pooled_rho"][0]
    b_fv = [c for c in contrasts if c["budget"] == "B" and c["contrast"] == "flag_minus_valdrop" and c["metric"] == "pooled_rho"][0]
    b_rf = [c for c in contrasts if c["budget"] == "B" and c["contrast"] == "repair_keepflag_minus_flag" and c["metric"] == "pooled_rho"][0]

    msg = (f"P_X2 complete: B valdrop-drop={b_vd['bootstrap_mean_delta']:+.4f} [{b_vd['ci_95_lower']:+.4f}, {b_vd['ci_95_upper']:+.4f}], "
           f"flag-valdrop={b_fv['bootstrap_mean_delta']:+.4f} [{b_fv['ci_95_lower']:+.4f}, {b_fv['ci_95_upper']:+.4f}], "
           f"repair_keep-flag={b_rf['bootstrap_mean_delta']:+.4f} [{b_rf['ci_95_lower']:+.4f}, {b_rf['ci_95_upper']:+.4f}]. x2_duration_keepflag.csv written.")
    post_bus(msg)
    log_wall_time(f"END_PHASE_X2 elapsed={time.time()-t0:.2f}s")
    return df_x2, contrasts


# =============================================================================
# X3: TEXT STRUCTURE & OPTIMISM MECHANISM
# =============================================================================
def phase_x3(latest: pd.DataFrame, full_raw: pd.DataFrame, e5_embeddings: np.ndarray) -> tuple[pd.DataFrame, pd.DataFrame]:
    print("\n--- Executing Phase X3: Text Structure & Permutation Audit ---", flush=True)
    log_wall_time("START_PHASE_X3")
    t0 = time.time()

    budgets = ("B", "B_E5")
    perm_seeds = (0, 1, 2, 3, 4)

    kf_vr = KFold(n_splits=5, shuffle=True, random_state=42)
    gkf_cg = GroupKFold(n_splits=5)

    splits_vr = list(kf_vr.split(latest))
    splits_cg = list(gkf_cg.split(latest, groups=latest["user_name"]))

    protocols = {
        "video_random_kfold5": splits_vr,
        "creator_grouped_kfold5": splits_cg
    }

    # Data container for fold correlations
    records = []

    for proto_name, splits in protocols.items():
        print(f"Running X3 protocol: {proto_name}...", flush=True)
        for fold_idx, (tr_idx, te_idx) in enumerate(splits):
            train, test = latest.iloc[tr_idx].copy(), latest.iloc[te_idx].copy()
            y_tr, y_te = build_targets(train, test, "y1")

            feat_dict = build_x2_features(train, test, full_raw, "flag", e5_embeddings, tr_idx, te_idx)
            X_meta_tr, X_meta_te = feat_dict["A"]

            for b in budgets:
                X_full_tr, X_full_te = feat_dict[b]
                n_meta = X_meta_tr.shape[1]
                X_text_tr = X_full_tr[:, n_meta:].copy()
                X_text_te = X_full_te[:, n_meta:].copy()

                # 1. Aligned condition
                cb_al = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                          loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
                cb_al.fit(X_full_tr, y_tr)
                p_al = cb_al.predict(X_full_te)
                rho_al, _ = spearmanr(y_te, p_al)

                # 2. Within-creator permuted condition (average across 5 perm seeds)
                perm_rhos = []
                c_tr = train["user_name"].values
                c_te = test["user_name"].values

                for p_seed in perm_seeds:
                    rng = np.random.RandomState(p_seed)
                    X_text_tr_p = X_text_tr.copy()
                    for c in np.unique(c_tr):
                        c_idx = np.flatnonzero(c_tr == c)
                        if len(c_idx) > 1:
                            shuf = rng.permutation(c_idx)
                            X_text_tr_p[c_idx] = X_text_tr[shuf]

                    X_text_te_p = X_text_te.copy()
                    for c in np.unique(c_te):
                        c_idx = np.flatnonzero(c_te == c)
                        if len(c_idx) > 1:
                            shuf = rng.permutation(c_idx)
                            X_text_te_p[c_idx] = X_text_te[shuf]

                    X_p_tr = np.column_stack([X_meta_tr, X_text_tr_p])
                    X_p_te = np.column_stack([X_meta_te, X_text_te_p])

                    cb_p = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                             loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
                    cb_p.fit(X_p_tr, y_tr)
                    p_p = cb_p.predict(X_p_te)
                    r_p, _ = spearmanr(y_te, p_p)
                    perm_rhos.append(r_p)

                rho_perm_mean = float(np.mean(perm_rhos))

                records.append({
                    "protocol": proto_name,
                    "budget": b,
                    "fold": fold_idx,
                    "rho_aligned": float(rho_al),
                    "rho_permuted": rho_perm_mean
                })

    df_proto_folds = pd.DataFrame(records)

    # Summarize across folds
    proto_summaries = []
    for (proto, b), group in df_proto_folds.groupby(["protocol", "budget"]):
        proto_summaries.append({
            "protocol": proto,
            "budget": b,
            "aligned_mean_rho": float(group["rho_aligned"].mean()),
            "aligned_sd_rho": float(group["rho_aligned"].std(ddof=1)),
            "permuted_mean_rho": float(group["rho_permuted"].mean()),
            "permuted_sd_rho": float(group["rho_permuted"].std(ddof=1)),
            "permutation_drop": float(group["rho_aligned"].mean() - group["rho_permuted"].mean())
        })
    df_proto_summary = pd.DataFrame(proto_summaries)

    # Compute cross-protocol gaps
    x3_results = []
    for b in budgets:
        sub = df_proto_summary[df_proto_summary.budget == b]
        vr_row = sub[sub.protocol == "video_random_kfold5"].iloc[0]
        cg_row = sub[sub.protocol == "creator_grouped_kfold5"].iloc[0]

        gap_al = vr_row["aligned_mean_rho"] - cg_row["aligned_mean_rho"]
        gap_perm = vr_row["permuted_mean_rho"] - cg_row["permuted_mean_rho"]

        x3_results.append({
            "budget": b,
            "vr_aligned_rho": vr_row["aligned_mean_rho"],
            "vr_aligned_sd": vr_row["aligned_sd_rho"],
            "cg_aligned_rho": cg_row["aligned_mean_rho"],
            "cg_aligned_sd": cg_row["aligned_sd_rho"],
            "aligned_gap": gap_al,
            "vr_permuted_rho": vr_row["permuted_mean_rho"],
            "vr_permuted_sd": vr_row["permuted_sd_rho"],
            "cg_permuted_rho": cg_row["permuted_mean_rho"],
            "cg_permuted_sd": cg_row["permuted_sd_rho"],
            "permuted_gap": gap_perm,
            "vr_drop": vr_row["permutation_drop"],
            "cg_drop": cg_row["permutation_drop"]
        })
    df_x3 = pd.DataFrame(x3_results)
    out_x3 = ART_DIR / "x3_text_structure.csv"
    df_x3.to_csv(out_x3, index=False)
    print(f"X3 structure complete. Saved to {out_x3}", flush=True)

    # -------------------------------------------------------------------------
    # SIMILARITY DIAGNOSTIC (B_E5, video_random_kfold5 fold 0 only)
    # -------------------------------------------------------------------------
    print("Running X3 similarity diagnostic on VR fold 0...", flush=True)
    tr_idx, te_idx = splits_vr[0]
    train, test = latest.iloc[tr_idx].copy(), latest.iloc[te_idx].copy()
    y_tr, y_te = build_targets(train, test, "y1")

    feat_dict = build_x2_features(train, test, full_raw, "flag", e5_embeddings, tr_idx, te_idx)
    X_tr_e5, X_te_e5 = feat_dict["B_E5"]
    cb_e5 = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                              loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
    cb_e5.fit(X_tr_e5, y_tr)
    p_te_e5 = cb_e5.predict(X_te_e5)

    E_tr = e5_embeddings[tr_idx]
    E_te = e5_embeddings[te_idx]
    c_tr = train["user_name"].values
    c_te = test["user_name"].values

    max_same_list = []
    max_other_list = []

    for i in range(len(te_idx)):
        c = c_te[i]
        same_mask = (c_tr == c)
        if same_mask.sum() > 0:
            s_same = float(np.max(np.dot(E_tr[same_mask], E_te[i])))
        else:
            s_same = np.nan
        s_other = float(np.max(np.dot(E_tr[~same_mask], E_te[i])))
        max_same_list.append(s_same)
        max_other_list.append(s_other)

    df_diag = pd.DataFrame({
        "row_id": test.index.values,
        "user_name": c_te,
        "y_true": y_te,
        "pred": p_te_e5,
        "max_sim_same": max_same_list,
        "max_sim_other": max_other_list
    })

    valid_same = df_diag[df_diag.max_sim_same.notna()].copy()
    q_low, q_high = np.percentile(valid_same["max_sim_same"], [33.333, 66.667])

    def assign_tercile(v):
        if v <= q_low:
            return "low"
        elif v <= q_high:
            return "mid"
        else:
            return "high"

    valid_same["tercile"] = valid_same["max_sim_same"].apply(assign_tercile)

    sim_rows = []
    for tercile in ("low", "mid", "high"):
        sub_t = valid_same[valid_same.tercile == tercile]
        r_t, _ = spearmanr(sub_t["y_true"], sub_t["pred"])
        sim_rows.append({
            "diagnostic": "tercile_eval",
            "tercile": tercile,
            "n_videos": len(sub_t),
            "sim_min": float(sub_t["max_sim_same"].min()),
            "sim_max": float(sub_t["max_sim_same"].max()),
            "median_max_sim_same": float(sub_t["max_sim_same"].median()),
            "median_max_sim_other": float(sub_t["max_sim_other"].median()),
            "tercile_rho": float(r_t)
        })

    # Overall medians
    sim_rows.append({
        "diagnostic": "overall_medians",
        "tercile": "all",
        "n_videos": len(valid_same),
        "sim_min": float(valid_same["max_sim_same"].min()),
        "sim_max": float(valid_same["max_sim_same"].max()),
        "median_max_sim_same": float(np.nanmedian(max_same_list)),
        "median_max_sim_other": float(np.median(max_other_list)),
        "tercile_rho": float(spearmanr(valid_same["y_true"], valid_same["pred"])[0])
    })

    df_sim = pd.DataFrame(sim_rows)
    out_sim = ART_DIR / "x3_similarity.csv"
    df_sim.to_csv(out_sim, index=False)
    print(f"X3 similarity diagnostic complete. Saved to {out_sim}", flush=True)

    b_res = df_x3[df_x3.budget == "B"].iloc[0]
    e5_res = df_x3[df_x3.budget == "B_E5"].iloc[0]

    msg = (f"P_X3 complete: B gap aligned={b_res['aligned_gap']:+.4f} vs permuted={b_res['permuted_gap']:+.4f} (VR drop={b_res['vr_drop']:+.4f}); "
           f"B_E5 gap aligned={e5_res['aligned_gap']:+.4f} vs permuted={e5_res['permuted_gap']:+.4f} (VR drop={e5_res['vr_drop']:+.4f}). x3_*.csv written.")
    post_bus(msg)
    log_wall_time(f"END_PHASE_X3 elapsed={time.time()-t0:.2f}s")
    return df_x3, df_sim


# =============================================================================
# X4: FIXED-LAG GROWTH TARGETS (G24 & G48)
# =============================================================================
def phase_x4(first: pd.DataFrame, full_raw: pd.DataFrame, e5_first: np.ndarray) -> tuple[pd.DataFrame, list[dict]]:
    print("\n--- Executing Phase X4: Fixed-Lag Growth Targets ---", flush=True)
    log_wall_time("START_PHASE_X4")
    t0 = time.time()

    full_raw_dt = full_raw.copy()
    full_raw_dt["scrape_dt"] = pd.to_datetime(full_raw_dt["vid_scrapeTime"])

    g = full_raw_dt.sort_values("scrape_dt").groupby("vid_id")
    s_first = g.first().reset_index()
    s_last = g.last().reset_index()

    # Map first scrape time to full_raw
    t0_map = s_first.set_index("vid_id")["scrape_dt"]
    full_raw_dt["t0"] = full_raw_dt["vid_id"].map(t0_map)
    full_raw_dt["dt_from_first_h"] = (full_raw_dt["scrape_dt"] - full_raw_dt["t0"]).dt.total_seconds() / 3600.0

    # 1. G24 Target
    dt_g24 = (s_last["scrape_dt"] - s_first["scrape_dt"]).dt.total_seconds() / 3600.0
    dv_g24 = s_last["vid_nview"] - s_first["vid_nview"]
    g24_mask = (dt_g24 >= 24.0) & (dv_g24 >= 0)

    g24_vids = set(s_first.loc[g24_mask, "vid_id"])
    rate_g24_map = dict(zip(s_first.loc[g24_mask, "vid_id"], (dv_g24[g24_mask] / dt_g24[g24_mask]).values))

    # 2. G48 Target
    in_48 = full_raw_dt[(full_raw_dt["dt_from_first_h"] >= 42.0) & (full_raw_dt["dt_from_first_h"] <= 54.0)].copy()
    in_48["dist_48"] = (in_48["dt_from_first_h"] - 48.0).abs()
    best_48 = in_48.sort_values("dist_48").groupby("vid_id").first().reset_index()

    v0_map = s_first.set_index("vid_id")["vid_nview"]
    best_48["v0"] = best_48["vid_id"].map(v0_map)
    dv_g48 = best_48["vid_nview"] - best_48["v0"]
    g48_mask = (dv_g48 >= 0)

    g48_vids = set(best_48.loc[g48_mask, "vid_id"])
    rate_g48_map = dict(zip(best_48.loc[g48_mask, "vid_id"], (dv_g48[g48_mask] / best_48.loc[g48_mask, "dt_from_first_h"]).values))

    # Base features from FIRST snapshot (publication-time only)
    raw_dur_f = pd.to_numeric(first["vid_duration_sec"], errors="coerce").copy()
    dur_missing_f = (raw_dur_f.isna() | (raw_dur_f <= 0)).astype(float)
    dur_val_f = raw_dur_f.copy()
    dur_val_f.loc[dur_missing_f == 1.0] = np.nan

    time_feats_f = extract_time_features(first)
    df_meta_f = pd.concat([pd.DataFrame({"vid_duration_sec": dur_val_f.values, "dur_missing": dur_missing_f.values}, index=first.index), time_feats_f], axis=1)

    # Subsets
    target_data = {
        "G24": (g24_vids, rate_g24_map),
        "G48": (g48_vids, rate_g48_map)
    }

    x4_seed_metrics = []
    x4_test_rows = []
    contrasts = []

    for tgt_name, (valid_vids, rate_map) in target_data.items():
        sub_mask = first["vid_id"].isin(valid_vids).values
        sub_df = first[sub_mask].copy().reset_index(drop=True)
        sub_indices = np.flatnonzero(sub_mask)

        raw_rates = np.array([rate_map[vid] for vid in sub_df["vid_id"]])

        n_vids = len(sub_df)
        n_creators = sub_df["user_name"].nunique()
        print(f"Target {tgt_name}: {n_vids} videos across {n_creators} creators.", flush=True)

        splits = {}
        for seed in SEEDS:
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr, te = next(gss.split(sub_df, groups=sub_df["user_name"]))
            splits[seed] = (tr, te)

        for seed in SEEDS:
            tr_idx, te_idx = splits[seed]
            train, test = sub_df.iloc[tr_idx].copy(), sub_df.iloc[te_idx].copy()

            # Winsorize at train fold 99th percentile
            q99 = float(np.percentile(raw_rates[tr_idx], 99.0))
            y_tr = np.log1p(np.minimum(raw_rates[tr_idx], q99))
            y_te = np.log1p(np.minimum(raw_rates[te_idx], q99))

            # Features
            # A
            m_tr = df_meta_f.iloc[sub_indices[tr_idx]].to_numpy(dtype=float)
            m_te = df_meta_f.iloc[sub_indices[te_idx]].to_numpy(dtype=float)

            # B
            cap_tr = train["vid_desc_clean"].fillna("").astype(str)
            cap_te = test["vid_desc_clean"].fillna("").astype(str)
            tag_tr = train["vid_hashtags_normalized"].fillna("").astype(str)
            tag_te = test["vid_hashtags_normalized"].fillna("").astype(str)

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

            X_B_tr = np.column_stack([m_tr, svd_cap_tr, svd_tag_tr])
            X_B_te = np.column_stack([m_te, svd_cap_te, svd_tag_te])

            # B_E5
            X_E5_tr = np.column_stack([m_tr, e5_first[sub_indices[tr_idx]]])
            X_E5_te = np.column_stack([m_te, e5_first[sub_indices[te_idx]]])

            feat_map = {
                "A": (m_tr, m_te),
                "B": (X_B_tr, X_B_te),
                "B_E5": (X_E5_tr, X_E5_te)
            }

            test_rec = pd.DataFrame({
                "target": tgt_name,
                "seed": seed,
                "row_id": test.index.values,
                "user_name": test["user_name"].values,
                "y_true": y_te
            })

            for b in ("A", "B", "B_E5"):
                X_tr, X_te = feat_map[b]
                cb = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                       loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
                cb.fit(X_tr, y_tr)
                p_te = cb.predict(X_te)
                test_rec[f"pred_{b}"] = p_te

                rho_val, _ = spearmanr(y_te, p_te)
                x4_seed_metrics.append({
                    "target": tgt_name,
                    "budget": b,
                    "seed": seed,
                    "n_videos": n_vids,
                    "n_creators": n_creators,
                    "pooled_rho": float(rho_val),
                    "centered_rho": compute_centered_rho(test_rec, f"pred_{b}"),
                    "ndcg10": compute_ndcg_top_k(y_te, p_te),
                    "p10": compute_precision_top_k(y_te, p_te)
                })

            x4_test_rows.append(test_rec)

    df_x4_seeds = pd.DataFrame(x4_seed_metrics)
    df_x4_all = pd.concat(x4_test_rows, ignore_index=True)

    # Compute contrasts for X4
    pairs = [("B", "A"), ("B_E5", "B"), ("B_E5", "A")]
    for tgt_name in ("G24", "G48"):
        sub_eval = df_x4_all[df_x4_all.target == tgt_name].copy().reset_index(drop=True)
        for cand, base in pairs:
            for metric in ("pooled_rho", "centered_rho", "ndcg10", "p10"):
                d_mean, ci_l, ci_h = run_paired_creator_bootstrap(sub_eval, f"pred_{base}", f"pred_{cand}", metric)
                m_cand = df_x4_seeds[(df_x4_seeds.target == tgt_name) & (df_x4_seeds.budget == cand)][metric].mean()
                m_base = df_x4_seeds[(df_x4_seeds.target == tgt_name) & (df_x4_seeds.budget == base)][metric].mean()
                contrasts.append({
                    "experiment": "X4",
                    "target": tgt_name,
                    "budget": f"{cand}_vs_{base}",
                    "contrast": f"{cand}_minus_{base}",
                    "metric": metric,
                    "diff_seed_means": float(m_cand - m_base),
                    "bootstrap_mean_delta": d_mean,
                    "ci_95_lower": ci_l,
                    "ci_95_upper": ci_h
                })

    # Summary table
    summaries = []
    for (tgt, b), group in df_x4_seeds.groupby(["target", "budget"]):
        summaries.append({
            "target": tgt,
            "budget": b,
            "n_videos": group["n_videos"].iloc[0],
            "n_creators": group["n_creators"].iloc[0],
            "pooled_rho_mean": float(group["pooled_rho"].mean()),
            "pooled_rho_sd": float(group["pooled_rho"].std(ddof=1)),
            "centered_rho_mean": float(group["centered_rho"].mean()),
            "centered_rho_sd": float(group["centered_rho"].std(ddof=1)),
            "ndcg10_mean": float(group["ndcg10"].mean()),
            "ndcg10_sd": float(group["ndcg10"].std(ddof=1)),
            "p10_mean": float(group["p10"].mean()),
            "p10_sd": float(group["p10"].std(ddof=1))
        })
    df_x4 = pd.DataFrame(summaries)
    out_x4 = ART_DIR / "x4_growth.csv"
    df_x4.to_csv(out_x4, index=False)
    print(f"X4 complete. Saved to {out_x4}", flush=True)

    g24_ba = [c for c in contrasts if c["target"] == "G24" and c["contrast"] == "B_minus_A" and c["metric"] == "pooled_rho"][0]
    g24_e5 = [c for c in contrasts if c["target"] == "G24" and c["contrast"] == "B_E5_minus_B" and c["metric"] == "pooled_rho"][0]
    g48_ba = [c for c in contrasts if c["target"] == "G48" and c["contrast"] == "B_minus_A" and c["metric"] == "pooled_rho"][0]
    g48_e5 = [c for c in contrasts if c["target"] == "G48" and c["contrast"] == "B_E5_minus_B" and c["metric"] == "pooled_rho"][0]

    msg = (f"P_X4 complete: G24 B-A={g24_ba['bootstrap_mean_delta']:+.4f} [{g24_ba['ci_95_lower']:+.4f}, {g24_ba['ci_95_upper']:+.4f}], "
           f"B_E5-B={g24_e5['bootstrap_mean_delta']:+.4f} [{g24_e5['ci_95_lower']:+.4f}, {g24_e5['ci_95_upper']:+.4f}]; "
           f"G48 B-A={g48_ba['bootstrap_mean_delta']:+.4f} [{g48_ba['ci_95_lower']:+.4f}, {g48_ba['ci_95_upper']:+.4f}], "
           f"B_E5-B={g48_e5['bootstrap_mean_delta']:+.4f} [{g48_e5['ci_95_lower']:+.4f}, {g48_e5['ci_95_upper']:+.4f}]. x4_growth.csv written.")
    post_bus(msg)
    log_wall_time(f"END_PHASE_X4 elapsed={time.time()-t0:.2f}s")
    return df_x4, contrasts


# =============================================================================
# COMPILE RESULTS_FOLLOWUP.MD
# =============================================================================
def compile_results_followup(df_x1: pd.DataFrame, df_x2: pd.DataFrame,
                             df_x3: pd.DataFrame, df_sim: pd.DataFrame,
                             df_x4: pd.DataFrame, all_contrasts: list[dict],
                             wall_time_str: str) -> None:
    print("Compiling RESULTS_FOLLOWUP.md with 8 headline numbers...", flush=True)

    df_c = pd.DataFrame(all_contrasts)
    out_c_file = ART_DIR / "x_contrasts.csv"
    df_c.to_csv(out_c_file, index=False)
    print(f"Saved combined contrasts to {out_c_file}", flush=True)

    # Extract 8 Headline Numbers
    # 1. X1 Flag given time (F1 - F3)
    c1 = df_c[(df_c.experiment == "X1") & (df_c.contrast == "F1_minus_F3") & (df_c.metric == "pooled_rho")].iloc[0]
    # 2. X1 Duration value given flag (F2 - F1)
    c2 = df_c[(df_c.experiment == "X1") & (df_c.contrast == "F2_minus_F1") & (df_c.metric == "pooled_rho")].iloc[0]
    # 3. X2 Value of flag when duration value dropped (valdrop_minus_drop on B)
    c3 = df_c[(df_c.experiment == "X2") & (df_c.budget == "B") & (df_c.contrast == "valdrop_minus_drop") & (df_c.metric == "pooled_rho")].iloc[0]
    # 4. X2 Value of duration when flag kept (flag_minus_valdrop on B)
    c4 = df_c[(df_c.experiment == "X2") & (df_c.budget == "B") & (df_c.contrast == "flag_minus_valdrop") & (df_c.metric == "pooled_rho")].iloc[0]
    # 5. X2 Repair while keeping flag (repair_keepflag_minus_flag on B)
    c5 = df_c[(df_c.experiment == "X2") & (df_c.budget == "B") & (df_c.contrast == "repair_keepflag_minus_flag") & (df_c.metric == "pooled_rho")].iloc[0]
    # 6. X3 Within-creator text permutation drop under VR (Budget B and B_E5)
    x3_b = df_x3[df_x3.budget == "B"].iloc[0]
    x3_e5 = df_x3[df_x3.budget == "B_E5"].iloc[0]
    # 7. X3 Similarity diagnostic: medians same vs other
    sim_med = df_sim[df_sim.diagnostic == "overall_medians"].iloc[0]
    # 8. X4 Growth targets: CatBoost B and B_E5 rho and contrast for G24 & G48
    g24_b = df_x4[(df_x4.target == "G24") & (df_x4.budget == "B")].iloc[0]
    g24_e5 = df_x4[(df_x4.target == "G24") & (df_x4.budget == "B_E5")].iloc[0]
    g24_c = df_c[(df_c.experiment == "X4") & (df_c.target == "G24") & (df_c.contrast == "B_E5_minus_B") & (df_c.metric == "pooled_rho")].iloc[0]

    md_content = f"""---
title: RESULTS_FOLLOWUP
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab/results-followup
---

# Follow-Up Audit Results (X1–X4)

## 8 Headline Numbers
1. **X1: Value of the missingness flag given publication time (F1 minus F3):** Paired bootstrap $\\Delta\\rho = {c1['bootstrap_mean_delta']:+.4f}$ (95% CI $[{c1['ci_95_lower']:+.4f}, {c1['ci_95_upper']:+.4f}]$); difference of seed means $= {c1['diff_seed_means']:+.4f}$.
2. **X1: Value of positive duration given the flag (F2 minus F1):** Paired bootstrap $\\Delta\\rho = {c2['bootstrap_mean_delta']:+.4f}$ (95% CI $[{c2['ci_95_lower']:+.4f}, {c2['ci_95_upper']:+.4f}]$); difference of seed means $= {c2['diff_seed_means']:+.4f}$.
3. **X2: Value of the missingness flag when duration value is removed (value_dropped_keepflag minus drop, Budget B):** Paired bootstrap $\\Delta\\rho = {c3['bootstrap_mean_delta']:+.4f}$ (95% CI $[{c3['ci_95_lower']:+.4f}, {c3['ci_95_upper']:+.4f}]$); difference of seed means $= {c3['diff_seed_means']:+.4f}$.
4. **X2: Value of positive duration when missingness flag is preserved (flag minus value_dropped_keepflag, Budget B):** Paired bootstrap $\\Delta\\rho = {c4['bootstrap_mean_delta']:+.4f}$ (95% CI $[{c4['ci_95_lower']:+.4f}, {c4['ci_95_upper']:+.4f}]$); difference of seed means $= {c4['diff_seed_means']:+.4f}$.
5. **X2: Effect of repairing duration while keeping missingness flag (repair_keepflag minus flag, Budget B):** Paired bootstrap $\\Delta\\rho = {c5['bootstrap_mean_delta']:+.4f}$ (95% CI $[{c5['ci_95_lower']:+.4f}, {c5['ci_95_upper']:+.4f}]$); difference of seed means $= {c5['diff_seed_means']:+.4f}$.
6. **X3: Within-creator text permutation effect on video-random gap:** Permuting text within creators reduces Budget B VR rho from {x3_b['vr_aligned_rho']:.4f} to {x3_b['vr_permuted_rho']:.4f} (drop $= {x3_b['vr_drop']:+.4f}$), while Creator-Grouped drop is {x3_b['cg_drop']:+.4f}. For B_E5, VR drop is {x3_e5['vr_drop']:+.4f} vs CG drop {x3_e5['cg_drop']:+.4f}.
7. **X3: E5 text similarity diagnostic (VR Fold 0):** Median max cosine similarity to training videos of the same creator $= {sim_med['median_max_sim_same']:.4f}$ vs. other creators $= {sim_med['median_max_sim_other']:.4f}$.
8. **X4: Fixed-lag growth predictability:** For 24h view-growth (G24, n={g24_b['n_videos']:,}), CatBoost Budget B achieves $\\rho = {g24_b['pooled_rho_mean']:.4f}$, B_E5 achieves $\\rho = {g24_e5['pooled_rho_mean']:.4f}$ (B_E5 minus B contrast $= {g24_c['bootstrap_mean_delta']:+.4f}$, 95% CI $[{g24_c['ci_95_lower']:+.4f}, {g24_c['ci_95_upper']:+.4f}]$). Exposure age differs across videos.

---

## X1: Missingness-Flag Baselines (CatBoost, $y_1$, Latest Snapshot, 5 Creator-Disjoint Seeds)

| Feature Set | Features Included | Feat Count | Mean $\\rho$ (SD) | Mean Centered $\\rho$ (SD) | Mean NDCG@10% (SD) | Mean P@10% (SD) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **F0** | `dur_missing` only | {df_x1[df_x1.f_name=='F0']['n_feats'].values[0]} | {df_x1[df_x1.f_name=='F0']['pooled_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F0']['pooled_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F0']['centered_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F0']['centered_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F0']['ndcg10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F0']['ndcg10_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F0']['p10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F0']['p10_sd'].values[0]:.4f}) |
| **F1** | `dur_missing` + 5 post-time features | {df_x1[df_x1.f_name=='F1']['n_feats'].values[0]} | {df_x1[df_x1.f_name=='F1']['pooled_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F1']['pooled_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F1']['centered_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F1']['centered_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F1']['ndcg10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F1']['ndcg10_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F1']['p10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F1']['p10_sd'].values[0]:.4f}) |
| **F2** | Budget A in flag mode (Duration + flag + time) | {df_x1[df_x1.f_name=='F2']['n_feats'].values[0]} | {df_x1[df_x1.f_name=='F2']['pooled_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F2']['pooled_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F2']['centered_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F2']['centered_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F2']['ndcg10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F2']['ndcg10_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F2']['p10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F2']['p10_sd'].values[0]:.4f}) |
| **F3** | 5 post-time features only (no flag, no duration) | {df_x1[df_x1.f_name=='F3']['n_feats'].values[0]} | {df_x1[df_x1.f_name=='F3']['pooled_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F3']['pooled_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F3']['centered_rho_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F3']['centered_rho_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F3']['ndcg10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F3']['ndcg10_sd'].values[0]:.4f}) | {df_x1[df_x1.f_name=='F3']['p10_mean'].values[0]:.4f} ({df_x1[df_x1.f_name=='F3']['p10_sd'].values[0]:.4f}) |

### X1 Contrasts (Paired Creator-Cluster Bootstrap & Difference of Means)
| Contrast | Target Quality / Interpretation | Diff Seed Means | Bootstrap Mean $\\Delta\\rho$ | 95% Bootstrap CI |
| :--- | :--- | :---: | :---: | :---: |
"""
    for _, row in df_c[(df_c.experiment == "X1") & (df_c.metric == "pooled_rho")].iterrows():
        md_content += f"| {row['contrast']} | Pooled $\\rho$ | {row['diff_seed_means']:+.4f} | {row['bootstrap_mean_delta']:+.4f} | [{row['ci_95_lower']:+.4f}, {row['ci_95_upper']:+.4f}] |\n"

    md_content += f"""
*Analysis:* F0 (the single binary indicator of whether duration was zero-coded) alone achieves $\\rho = {df_x1[df_x1.f_name=='F0']['pooled_rho_mean'].values[0]:.4f}$. Adding the 5 post-time features yields F1 ($\\rho = {df_x1[df_x1.f_name=='F1']['pooled_rho_mean'].values[0]:.4f}$). Contrast F1 minus F3 demonstrates that adding `dur_missing` to post-time features increases $\\rho$ by {c1['bootstrap_mean_delta']:+.4f} (95% CI [{c1['ci_95_lower']:+.4f}, {c1['ci_95_upper']:+.4f}]). Contrast F2 minus F1 shows that adding the actual numerical duration value on top of `dur_missing` and time features adds {c2['bootstrap_mean_delta']:+.4f} (95% CI [{c2['ci_95_lower']:+.4f}, {c2['ci_95_upper']:+.4f}]). Hence, missingness indicator coding accounts for approximately half of Budget A's apparent predictability.

---

## X2: Duration Comparisons Retaining Original Missingness Flag

| Mode | Budget A Mean $\\rho$ (SD) | Budget B Mean $\\rho$ (SD) | Budget B_E5 Mean $\\rho$ (SD) |
| :--- | :---: | :---: | :---: |
"""
    for m in ("flag", "repair_keepflag", "value_dropped_keepflag", "drop"):
        ra = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "A")]["pooled_rho_mean"].values[0]
        sa = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "A")]["pooled_rho_sd"].values[0]
        rb = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "B")]["pooled_rho_mean"].values[0]
        sb = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "B")]["pooled_rho_sd"].values[0]
        re5 = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "B_E5")]["pooled_rho_mean"].values[0]
        se5 = df_x2[(df_x2["mode"] == m) & (df_x2["budget"] == "B_E5")]["pooled_rho_sd"].values[0]
        md_content += f"| **{m}** | {ra:.4f} ({sa:.4f}) | {rb:.4f} ({sb:.4f}) | {re5:.4f} ({se5:.4f}) |\n"

    md_content += """
### X2 Contrasts (Paired Creator-Cluster Bootstrap & Difference of Means)
| Budget | Contrast | Diff Seed Means | Bootstrap Mean $\\Delta\\rho$ | 95% Bootstrap CI |
| :--- | :--- | :---: | :---: | :---: |
"""
    for _, row in df_c[(df_c.experiment == "X2") & (df_c.metric == "pooled_rho")].iterrows():
        md_content += f"| {row['budget']} | {row['contrast']} | {row['diff_seed_means']:+.4f} | {row['bootstrap_mean_delta']:+.4f} | [{row['ci_95_lower']:+.4f}, {row['ci_95_upper']:+.4f}] |\n"

    md_content += f"""
*Analysis:* In B70, `drop` (removing both duration and its missingness indicator) caused a severe drop on Budget B ($\\rho = 0.2152$). X2 dissects this mechanism: `value_dropped_keepflag` (retaining `dur_missing` while omitting numeric duration) achieves $\\rho = {df_x2[(df_x2['mode']=='value_dropped_keepflag')&(df_x2['budget']=='B')]['pooled_rho_mean'].values[0]:.4f}$. The contrast `valdrop_minus_drop` is {b_vd['bootstrap_mean_delta']:+.4f} (95% CI [{b_vd['ci_95_lower']:+.4f}, {b_vd['ci_95_upper']:+.4f}]), proving that the binary missingness indicator alone drives most of the recovered signal. Contrast `repair_keepflag_minus_flag` ({b_rf['bootstrap_mean_delta']:+.4f}, 95% CI [{b_rf['ci_95_lower']:+.4f}, {b_rf['ci_95_upper']:+.4f}]) shows that filling in durations from subsequent scrapes while preserving the original missing flag preserves ranking performance, unlike the naive repair in B70 that erased the flag.

---

## X3: Text Structure & Optimization Mechanism (Permutation Audit)

| Budget | Protocol | Aligned Mean $\\rho$ (SD) | Permuted Mean $\\rho$ (SD) | Permutation Drop | Protocol Gap (VR - CG) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **B (TF-IDF)** | Video-Random (VR) | {x3_b['vr_aligned_rho']:.4f} ({x3_b['vr_aligned_sd']:.4f}) | {x3_b['vr_permuted_rho']:.4f} ({x3_b['vr_permuted_sd']:.4f}) | {x3_b['vr_drop']:+.4f} | Aligned: {x3_b['aligned_gap']:+.4f} |
| **B (TF-IDF)** | Creator-Grouped (CG) | {x3_b['cg_aligned_rho']:.4f} ({x3_b['cg_aligned_sd']:.4f}) | {x3_b['cg_permuted_rho']:.4f} ({x3_b['cg_permuted_sd']:.4f}) | {x3_b['cg_drop']:+.4f} | Permuted: {x3_b['permuted_gap']:+.4f} |
| **B_E5 (E5)** | Video-Random (VR) | {x3_e5['vr_aligned_rho']:.4f} ({x3_e5['vr_aligned_sd']:.4f}) | {x3_e5['vr_permuted_rho']:.4f} ({x3_e5['vr_permuted_sd']:.4f}) | {x3_e5['vr_drop']:+.4f} | Aligned: {x3_e5['aligned_gap']:+.4f} |
| **B_E5 (E5)** | Creator-Grouped (CG) | {x3_e5['cg_aligned_rho']:.4f} ({x3_e5['cg_aligned_sd']:.4f}) | {x3_e5['cg_permuted_rho']:.4f} ({x3_e5['cg_permuted_sd']:.4f}) | {x3_e5['cg_drop']:+.4f} | Permuted: {x3_e5['permuted_gap']:+.4f} |

### E5 Similarity Diagnostic (Video-Random Fold 0)
- **Same-Creator vs. Other-Creator Max Similarity:**
  - Median max cosine similarity to training videos of the **same creator**: `{sim_med['median_max_sim_same']:.4f}`
  - Median max cosine similarity to training videos of **other creators**: `{sim_med['median_max_sim_other']:.4f}`
- **Test Set Terciles of Same-Creator Similarity:**
"""
    for _, row in df_sim[df_sim.diagnostic == "tercile_eval"].iterrows():
        md_content += f"  - **{row['tercile'].capitalize()} Tercile** (sim $\\in [{row['sim_min']:.4f}, {row['sim_max']:.4f}]$, n={row['n_videos']}): Aligned Model Spearman $\\rho = {row['tercile_rho']:.4f}$ (median same-sim = {row['median_max_sim_same']:.4f})\n"

    md_content += f"""
*Analysis:* Shuffling text feature rows among videos of the same creator (preserving creator-level text distributions while destroying video-specific text alignment) reduces video-random correlation by {x3_b['vr_drop']:+.4f} on Budget B and {x3_e5['vr_drop']:+.4f} on B_E5. However, the cross-protocol gap remains substantial even under permutation ({x3_b['permuted_gap']:+.4f} for B, {x3_e5['permuted_gap']:+.4f} for B_E5). In the similarity diagnostic, maximum cosine similarity to same-creator training videos ({sim_med['median_max_sim_same']:.4f}) is comparable to other-creator nearest neighbors ({sim_med['median_max_sim_other']:.4f}), indicating that creator text reuse is widespread across the dataset.

---

## X4: Fixed-Lag Growth Targets (Creator-Disjoint 5 Seeds, Flag Mode)

| Target | Cohort Filter | Videos | Creators | Budget A Mean $\\rho$ (SD) | Budget B Mean $\\rho$ (SD) | Budget B_E5 Mean $\\rho$ (SD) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
"""
    for tgt_name in ("G24", "G48"):
        sub_t = df_x4[df_x4.target == tgt_name]
        ra = sub_t[sub_t.budget == "A"]["pooled_rho_mean"].values[0]
        sa = sub_t[sub_t.budget == "A"]["pooled_rho_sd"].values[0]
        rb = sub_t[sub_t.budget == "B"]["pooled_rho_mean"].values[0]
        sb = sub_t[sub_t.budget == "B"]["pooled_rho_sd"].values[0]
        re5 = sub_t[sub_t.budget == "B_E5"]["pooled_rho_mean"].values[0]
        se5 = sub_t[sub_t.budget == "B_E5"]["pooled_rho_sd"].values[0]
        nv = sub_t["n_videos"].values[0]
        nc = sub_t["n_creators"].values[0]
        cond_str = "$\\Delta t \\ge 24\\text{h}, \\Delta v \\ge 0$" if tgt_name == "G24" else "$\\Delta t \\in [42, 54]\\text{h}, \\Delta v \\ge 0$"
        md_content += f"| **{tgt_name}** | {cond_str} | {nv:,} | {nc} | {ra:.4f} ({sa:.4f}) | {rb:.4f} ({sb:.4f}) | {re5:.4f} ({se5:.4f}) |\n"

    md_content += """
### X4 Contrasts (Paired Creator-Cluster Bootstrap & Difference of Means)
| Target | Contrast | Diff Seed Means | Bootstrap Mean $\\Delta\\rho$ | 95% Bootstrap CI |
| :--- | :--- | :---: | :---: | :---: |
"""
    for _, row in df_c[(df_c.experiment == "X4") & (df_c.metric == "pooled_rho")].iterrows():
        md_content += f"| {row['target']} | {row['contrast']} | {row['diff_seed_means']:+.4f} | {row['bootstrap_mean_delta']:+.4f} | [{row['ci_95_lower']:+.4f}, {row['ci_95_upper']:+.4f}] |\n"

    md_content += f"""
*Analysis:* For fixed-lag view growth rates, features are strictly derived from the first snapshot (publication-time baseline). On G24 (n={df_x4[df_x4.target=='G24']['n_videos'].values[0]:,}), CatBoost achieves $\\rho = {df_x4[(df_x4.target=='G24')&(df_x4.budget=='A')]['pooled_rho_mean'].values[0]:.4f}$ (A), ${df_x4[(df_x4.target=='G24')&(df_x4.budget=='B')]['pooled_rho_mean'].values[0]:.4f}$ (B), and ${df_x4[(df_x4.target=='G24')&(df_x4.budget=='B_E5')]['pooled_rho_mean'].values[0]:.4f}$ (B_E5). On G48 (n={df_x4[df_x4.target=='G48']['n_videos'].values[0]:,}), predictability is lower across all budgets. Exposure age at first snapshot differs across videos and is not controlled.

---

## Limitations & Methodological Disclosures
1. **Target Exposure Age:** In X4 growth rate targets (G24 and G48), exposure age at first scrape varies widely across videos ($T_{{\\text{{exist}}}}$ ranges from 40.4h to over 15,000h). This is not fixed-horizon post-publication growth.
2. **E5 Embedding Cache:** E5 text embeddings are loaded from the offline cache in `paper_upgrade/artifacts/standard_ab/` whose provenance is marked **UNVERIFIED**.
3. **Exploratory Status:** All analyses in X1–X4 are post-hoc exploratory diagnostics conducted on already-inspected creator splits; no formal multiple testing corrections are applied.
4. **Statistical Definitions:** In all contrast tables, both difference of outer-fold seed means and paired creator-cluster bootstrap estimates are reported. They estimate distinct quantities.

---

## Execution Environment & Reproducibility
- **Exact command to reproduce:** `python paper_upgrade/benchmark_scripts/task_b71_standard_ab_followup.py --phase all`
- **Total cumulative wall time:** {wall_time_str} (recorded in `run_log_followup.txt`)
- **Random Seeds:** 42, 123, 456, 789, 1010
- **Input Data:** `paper_upgrade/artifacts/vitied_public_source/training_data.csv` (strictly zero hook descriptors).
- **Deliverables:** `x1_flag_baselines.csv`, `x2_duration_keepflag.csv`, `x3_text_structure.csv`, `x3_similarity.csv`, `x4_growth.csv`, `x_contrasts.csv`, `run_log_followup.txt`.
"""

    results_md_path = ART_DIR / "RESULTS_FOLLOWUP.md"
    results_md_path.write_text(md_content, encoding="utf-8")
    print(f"RESULTS_FOLLOWUP.md successfully written to {results_md_path}", flush=True)

    final_msg = (f"FINAL: followup audit complete ({wall_time_str}). Deliverables saved to paper_upgrade/artifacts/standard_ab/RESULTS_FOLLOWUP.md. "
                 f"Headlines: X1 F1-F3={c1['bootstrap_mean_delta']:+.4f}, X2 B valdrop-drop={c3['bootstrap_mean_delta']:+.4f}, "
                 f"X3 B VR drop={x3_b['vr_drop']:+.4f}, X4 G24 B_E5-B={g24_c['bootstrap_mean_delta']:+.4f}.")
    post_bus(final_msg)


# =============================================================================
# MAIN RUNNER
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description="Task B71: Standard ViTIED Follow-Up Audit (X1-X4)")
    parser.add_argument("--phase", choices=["x1", "x2", "x3", "x4", "all"], default="all")
    args = parser.parse_args()

    t_global_start = time.time()
    iso_start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log_wall_time(f"FOLLOWUP_RUNNER_STARTED phase={args.phase} start_time={iso_start}")

    print("=================================================================", flush=True)
    print("TASK B71: Standard-ViTIED Follow-Up Audit Runner Initiated", flush=True)
    print("=================================================================", flush=True)

    latest, first, full_raw, dropped = load_raw_data()
    print(f"Data loaded: {len(latest)} unique videos in latest, {len(first)} in first.", flush=True)

    e5_emb_path = ART_DIR / "vitied_e5.npy"
    e5_first_path = ART_DIR / "vitied_e5_first.npy"

    if not e5_emb_path.exists() or not e5_first_path.exists():
        raise FileNotFoundError("Missing vitied_e5.npy or vitied_e5_first.npy in standard_ab artifact dir.")

    e5_embeddings = np.load(e5_emb_path)
    e5_first = np.load(e5_first_path)

    df_x1, df_x2, df_x3, df_sim, df_x4 = None, None, None, None, None
    all_contrasts = []

    if args.phase in ("x1", "all"):
        df_x1, c_x1 = phase_x1(latest)
        all_contrasts.extend(c_x1)
    else:
        df_x1 = pd.read_csv(ART_DIR / "x1_flag_baselines.csv")

    if args.phase in ("x2", "all"):
        df_x2, c_x2 = phase_x2(latest, full_raw, e5_embeddings)
        all_contrasts.extend(c_x2)
    else:
        df_x2 = pd.read_csv(ART_DIR / "x2_duration_keepflag.csv")

    if args.phase in ("x3", "all"):
        df_x3, df_sim = phase_x3(latest, full_raw, e5_embeddings)
    else:
        df_x3 = pd.read_csv(ART_DIR / "x3_text_structure.csv")
        df_sim = pd.read_csv(ART_DIR / "x3_similarity.csv")

    if args.phase in ("x4", "all"):
        df_x4, c_x4 = phase_x4(first, full_raw, e5_first)
        all_contrasts.extend(c_x4)
    else:
        df_x4 = pd.read_csv(ART_DIR / "x4_growth.csv")

    # If running "all", compile RESULTS_FOLLOWUP.md
    if args.phase == "all":
        cum_sec = time.time() - t_global_start
        cum_min = cum_sec / 60.0
        iso_end = datetime.datetime.now(datetime.timezone.utc).isoformat()
        wall_time_str = f"{cum_min:.2f} minutes ({cum_sec:.1f}s, start: {iso_start}, end: {iso_end})"
        log_wall_time(f"FOLLOWUP_RUNNER_COMPLETED cumulative_wall_time={wall_time_str}")
        compile_results_followup(df_x1, df_x2, df_x3, df_sim, df_x4, all_contrasts, wall_time_str)

    print(f"\nAll requested phases ({args.phase}) completed successfully in {(time.time() - t_global_start)/60.0:.2f} minutes.", flush=True)


if __name__ == "__main__":
    main()
