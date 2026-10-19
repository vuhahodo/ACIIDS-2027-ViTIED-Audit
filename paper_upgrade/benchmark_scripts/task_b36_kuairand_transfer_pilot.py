#!/usr/bin/env python3
"""Independent creator-held-out ranking pilot on KuaiRand-Pure random exposure.

This is a different outcome and platform from VN-ViTIED-Hook. It tests whether
the ranking-objective tradeoff transfers, not whether TikTok virality is solved.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import ndcg_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "creator_tail_pilot"
SEEDS = (42, 123, 456, 789, 1010)
NUMERIC = ["video_duration", "server_width", "server_height"]
CATEGORICAL = ["video_type", "upload_type", "music_type"]


def metrics(y: np.ndarray, pred: np.ndarray, authors: np.ndarray) -> dict:
    k = max(1, int(np.ceil(.10 * len(y))))
    counts = pd.Series(authors).value_counts()
    multi = np.array([counts[a] >= 2 for a in authors])
    centered_y = pd.Series(y[multi]).groupby(authors[multi]).transform(lambda x: x - x.mean())
    centered_p = pd.Series(pred[multi]).groupby(authors[multi]).transform(lambda x: x - x.mean())
    return {
        "pooled_spearman": float(spearmanr(y, pred).statistic),
        "creator_centered_spearman": float(spearmanr(centered_y, centered_p).statistic),
        "ndcg_top10pct": float(ndcg_score(y.reshape(1, -1), pred.reshape(1, -1), k=k)),
        "precision_top10pct": len(set(np.argsort(y)[-k:]) & set(np.argsort(pred)[-k:])) / k,
        "multi_author_videos": int(multi.sum()),
        "multi_authors": int(counts.ge(2).sum()),
    }


def percentile(pred: np.ndarray) -> np.ndarray:
    return pd.Series(pred).rank(method="average", pct=True).to_numpy()


def main() -> None:
    cohort = pd.read_csv(OUT / "kuairand_pure_video_cohort.csv")
    manifest = pd.read_csv(OUT / "kuairand_pure_author_split_manifest.csv")
    assert cohort.video_id.is_unique and np.array_equal(cohort.video_id, manifest.video_id)
    cohort = cohort[cohort.eligible_50].copy()
    # These are intrinsic, publication-time-like fields. Exclude author ID,
    # visibility status, upload date, tags of uncertain provenance, and all
    # post-hoc video aggregate statistics.
    cat = cohort[CATEGORICAL].fillna("missing").astype(str)
    features = pd.concat([cohort[NUMERIC], cat], axis=1)
    rows, scores = [], []
    for seed in SEEDS:
        split = manifest.set_index("video_id").loc[cohort.video_id, f"split_seed_{seed}"].to_numpy()
        train = split == "train"
        test = split == "test"
        assert not set(cohort.loc[train, "author_id"]) & set(cohort.loc[test, "author_id"])
        transformer = ColumnTransformer([
            ("numeric", SimpleImputer(strategy="median"), NUMERIC),
            ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
        ])
        xa = transformer.fit_transform(features.loc[train])
        xb = transformer.transform(features.loc[test])
        rate_train = cohort.loc[train, "long_view_rate_beta11"].to_numpy(float)
        rate_test = cohort.loc[test, "long_view_rate_beta11"].to_numpy(float)
        y_train = np.log(rate_train / (1 - rate_train))
        author_train = cohort.loc[train, "author_id"].to_numpy()
        author_test = cohort.loc[test, "author_id"].to_numpy()

        reg = CatBoostRegressor(iterations=400, depth=5, learning_rate=.05,
                                loss_function="RMSE", random_seed=seed, verbose=False,
                                allow_writing_files=False, thread_count=4)
        reg.fit(xa, y_train)
        reg_pred = reg.predict(xb)

        counts = pd.Series(author_train).value_counts()
        multi_train = np.array([counts[a] >= 2 for a in author_train])
        multi_idx = np.flatnonzero(multi_train)
        order = np.argsort(author_train[multi_train], kind="stable")
        ranker = CatBoostRanker(iterations=400, depth=5, learning_rate=.05,
                                loss_function="PairLogit:max_pairs=100", random_seed=seed,
                                verbose=False, allow_writing_files=False, thread_count=4)
        ranker.fit(xa[multi_idx[order]], y_train[multi_idx[order]],
                   group_id=author_train[multi_idx[order]].astype(str))
        rank_pred = ranker.predict(xb)

        cutoff = np.quantile(rate_train, .9)
        tail = CatBoostClassifier(iterations=400, depth=5, learning_rate=.05,
                                  loss_function="Logloss", random_seed=seed,
                                  verbose=False, allow_writing_files=False, thread_count=4)
        tail.fit(xa, (rate_train >= cutoff).astype(int))
        tail_pred = tail.predict_proba(xb)[:, 1]
        fusion = .50 * percentile(reg_pred) + .25 * percentile(rank_pred) + .25 * percentile(tail_pred)
        candidates = {"regression": reg_pred, "within_pairlogit": rank_pred,
                      "tail_classifier": tail_pred, "fixed_fusion": fusion}
        for name, pred in candidates.items():
            scores.append({"seed": seed, "model": name, "n_test": int(test.sum()),
                           **metrics(rate_test, np.asarray(pred), author_test)})
            rows.extend({"seed": seed, "model": name, "video_id": int(vid),
                         "author_id": int(author), "y_true": float(y), "y_pred": float(p)}
                        for vid, author, y, p in zip(cohort.loc[test, "video_id"], author_test,
                                                     rate_test, pred))
        print(f"seed={seed} done; test multi-author videos={scores[-1]['multi_author_videos']}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "kuairand_transfer_predictions.csv", index=False)
    summary = pd.DataFrame(scores)
    summary.to_csv(OUT / "kuairand_transfer_seed_metrics.csv", index=False)
    print(summary.groupby("model")[["pooled_spearman", "creator_centered_spearman",
                                    "ndcg_top10pct", "precision_top10pct"]].mean().round(5).to_string())


if __name__ == "__main__":
    main()
