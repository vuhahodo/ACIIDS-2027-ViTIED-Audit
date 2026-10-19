#!/usr/bin/env python3
"""Visual-embedding + ASR pilot on videos with a verified label/media crosswalk."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler

from task_b40_tsinghua_text_pilot import (SEEDS, choose_weights, percentile,
                                          scores, transform_features)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
MEDIA = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "linked_media"
MODELS = ("catboost_text", "multimodal_catboost", "multimodal_pairlogit",
          "multimodal_tail", "pareto_gate")


def load_cohort() -> pd.DataFrame:
    cohort = pd.read_csv(OUT / "video_cohort.csv")
    text = pd.read_csv(OUT / "video_text.csv")
    crosswalk = pd.read_csv(OUT / "validated_media_crosswalk.csv",
                            usecols=["pid_media", "pid_full"])
    cohort = cohort.merge(text, on="pid", validate="one_to_one")
    cohort = cohort.merge(crosswalk, left_on="pid", right_on="pid_full",
                          validate="one_to_one")
    cohort = cohort[cohort.eligible_20].reset_index(drop=True)
    assert len(cohort) == 1427 and cohort.pid_media.is_unique
    features = []
    asr = []
    for media_id in cohort.pid_media.astype(int):
        visual_file = MEDIA / "video_feature_total" / f"{media_id}.npy"
        asr_file = MEDIA / "asr_en" / f"{media_id}.txt"
        if not visual_file.exists() or not asr_file.exists():
            raise FileNotFoundError(f"Missing checked media inputs for {media_id}")
        array = np.load(visual_file, allow_pickle=False)
        if array.shape != (8, 256) or not np.isfinite(array).all():
            raise ValueError(f"Unexpected visual feature shape/value: {visual_file}")
        features.append(np.concatenate([array[0], array.mean(0), array.std(0)]))
        asr.append(asr_file.read_text(encoding="utf-8", errors="replace"))
    cohort["asr_en"] = asr
    cohort.attrs["visual"] = np.asarray(features, dtype=np.float32)
    return cohort


def make_features(train: pd.DataFrame, test: pd.DataFrame,
                  train_visual: np.ndarray, test_visual: np.ndarray,
                  seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    _, _, xa_text, xb_text = transform_features(train, test, seed)
    scaler = StandardScaler()
    va = scaler.fit_transform(train_visual)
    vb = scaler.transform(test_visual)
    pca = PCA(n_components=min(32, len(train) - 1, va.shape[1]),
              svd_solver="randomized", random_state=seed)
    va = pca.fit_transform(va)
    vb = pca.transform(vb)
    vectorizer = TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                 max_features=3000, min_df=2, sublinear_tf=True)
    a_sparse = vectorizer.fit_transform(train.asr_en.fillna(""))
    b_sparse = vectorizer.transform(test.asr_en.fillna(""))
    if a_sparse.shape[1] >= 3:
        svd = TruncatedSVD(n_components=min(16, a_sparse.shape[1] - 1), random_state=seed)
        aa = svd.fit_transform(a_sparse)
        ab = svd.transform(b_sparse)
    else:
        aa, ab = np.zeros((len(train), 1)), np.zeros((len(test), 1))
    return xa_text, xb_text, np.hstack([xa_text, va, aa]), np.hstack([xb_text, vb, ab])


def fit_predict(train: pd.DataFrame, test: pd.DataFrame,
                train_visual: np.ndarray, test_visual: np.ndarray,
                seed: int) -> dict[str, np.ndarray]:
    xa_text, xb_text, xa, xb = make_features(train, test, train_visual, test_visual, seed)
    rate = train.effective_view_rate_beta11.to_numpy(float)
    target = np.log(rate / (1 - rate))
    author = train.author_id.to_numpy()
    pred = {}
    for name, x, xt in (("catboost_text", xa_text, xb_text),
                        ("multimodal_catboost", xa, xb)):
        model = CatBoostRegressor(iterations=350, depth=5, learning_rate=.05,
                                  loss_function="RMSE", random_seed=seed,
                                  verbose=False, allow_writing_files=False, thread_count=4)
        model.fit(x, target)
        pred[name] = model.predict(xt)
    sizes = pd.Series(author).value_counts()
    multi_idx = np.flatnonzero(np.array([sizes[a] >= 2 for a in author]))
    order = np.argsort(author[multi_idx], kind="stable")
    ranker = CatBoostRanker(iterations=350, depth=5, learning_rate=.05,
                            loss_function="PairLogit:max_pairs=100", random_seed=seed,
                            verbose=False, allow_writing_files=False, thread_count=4)
    ranker.fit(xa[multi_idx[order]], target[multi_idx[order]],
               group_id=author[multi_idx[order]].astype(str))
    pred["multimodal_pairlogit"] = ranker.predict(xb)
    cutoff = np.quantile(rate, .90)
    tail = CatBoostClassifier(iterations=350, depth=5, learning_rate=.05,
                              loss_function="Logloss", random_seed=seed,
                              verbose=False, allow_writing_files=False, thread_count=4)
    tail.fit(xa, (rate >= cutoff).astype(int))
    pred["multimodal_tail"] = tail.predict_proba(xb)[:, 1]
    return pred


def main() -> None:
    cohort = load_cohort()
    visual = cohort.attrs["visual"]
    metrics, rows, selections = [], [], []
    for seed in SEEDS:
        outer = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
        train_idx, test_idx = next(outer.split(cohort, groups=cohort.author_id))
        train, test = cohort.iloc[train_idx].copy(), cohort.iloc[test_idx].copy()
        assert not set(train.author_id) & set(test.author_id)
        inner = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed + 10000)
        a_idx, v_idx = next(inner.split(train, groups=train.author_id))
        a, v = train.iloc[a_idx], train.iloc[v_idx]
        inner_pred = fit_predict(a, v, visual[train_idx[a_idx]], visual[train_idx[v_idx]], seed)
        wr, wt, _ = choose_weights(v.effective_view_rate_beta11.to_numpy(float),
                                   v.author_id.to_numpy(),
                                   {"catboost_text": inner_pred["multimodal_catboost"],
                                    "within_pairlogit": inner_pred["multimodal_pairlogit"],
                                    "tail_classifier": inner_pred["multimodal_tail"]})
        pred = fit_predict(train, test, visual[train_idx], visual[test_idx], seed)
        if wr == 0 and wt == 0:
            pred["pareto_gate"] = pred["multimodal_catboost"].copy()
        else:
            pred["pareto_gate"] = ((1 - wr - wt) * percentile(pred["multimodal_catboost"])
                                    + wr * percentile(pred["multimodal_pairlogit"])
                                    + wt * percentile(pred["multimodal_tail"]))
        selections.append({"seed": seed, "pair_weight": wr, "tail_weight": wt,
                           "n_train": len(train), "n_test": len(test)})
        y = test.effective_view_rate_beta11.to_numpy(float)
        authors = test.author_id.to_numpy()
        for name in MODELS:
            sc = scores(y, np.asarray(pred[name]), authors)
            metrics.append({"seed": seed, "model": name, "n_test": len(test),
                            "pooled_spearman": sc[0], "creator_centered_spearman": sc[1],
                            "ndcg_top10pct": sc[2], "precision_top10pct": sc[3]})
            rows.extend({"seed": seed, "model": name, "pid_full": int(pid),
                         "pid_media": int(mid), "author_id": int(author),
                         "y_true": float(yi), "y_pred": float(pi)}
                        for pid, mid, author, yi, pi in zip(test.pid, test.pid_media,
                                                             authors, y, pred[name]))
        print(f"seed={seed} test={len(test)} selected pair={wr} tail={wt}", flush=True)
    pd.DataFrame(metrics).to_csv(OUT / "multimodal_seed_metrics.csv", index=False)
    pd.DataFrame(rows).to_csv(OUT / "multimodal_predictions.csv", index=False)
    pd.DataFrame(selections).to_csv(OUT / "multimodal_inner_selection.csv", index=False)
    print(pd.DataFrame(metrics).groupby("model")[["pooled_spearman", "creator_centered_spearman",
                                                "ndcg_top10pct", "precision_top10pct"]].mean().round(5).to_string())


if __name__ == "__main__":
    main()
