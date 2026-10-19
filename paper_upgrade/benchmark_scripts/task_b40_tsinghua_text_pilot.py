#!/usr/bin/env python3
"""Creator-disjoint ShortVideo response pilot with train-only Pareto selection.

This is a text/metadata experiment. The tiny public media sample has no
verified mapping to interaction pid and is never joined to outcome rows.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.impute import SimpleImputer
from sklearn.metrics import ndcg_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction.text import TfidfVectorizer


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
SEEDS = (42, 123, 456, 789, 1010)
MODELS = ("catboost_metadata", "catboost_text", "within_pairlogit",
          "tail_classifier", "pareto_gate")


def scores(y: np.ndarray, pred: np.ndarray, authors: np.ndarray) -> np.ndarray:
    sizes = pd.Series(authors).value_counts()
    multi = np.array([sizes[a] >= 2 for a in authors])
    cy = (pd.Series(y[multi]) - pd.Series(y[multi]).groupby(authors[multi]).transform("mean")).to_numpy()
    cp = (pd.Series(pred[multi]) - pd.Series(pred[multi]).groupby(authors[multi]).transform("mean")).to_numpy()
    k = max(1, int(np.ceil(len(y) * .10)))
    return np.array([spearmanr(y, pred).statistic, spearmanr(cy, cp).statistic,
                     ndcg_score(y.reshape(1, -1), pred.reshape(1, -1), k=k),
                     len(set(np.argsort(y)[-k:]) & set(np.argsort(pred)[-k:])) / k])


def transform_features(train: pd.DataFrame, test: pd.DataFrame, seed: int) -> tuple:
    numeric = ["duration"]
    categorical = ["category_id", "root_id"]
    prep = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
    ])
    xa = prep.fit_transform(train[numeric + categorical])
    xb = prep.transform(test[numeric + categorical])
    a_text = (train.title.fillna("") + " " + train.tag_name.fillna("")).astype(str)
    b_text = (test.title.fillna("") + " " + test.tag_name.fillna("")).astype(str)
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4),
                                 min_df=3, max_features=4000, sublinear_tf=True)
    a_tfidf = vectorizer.fit_transform(a_text)
    b_tfidf = vectorizer.transform(b_text)
    n = min(24, a_tfidf.shape[1] - 1, a_tfidf.shape[0] - 1)
    svd = TruncatedSVD(n_components=n, random_state=seed)
    return (xa, xb, np.hstack([xa, svd.fit_transform(a_tfidf)]),
            np.hstack([xb, svd.transform(b_tfidf)]))


def percentile(pred: np.ndarray) -> np.ndarray:
    return pd.Series(pred).rank(method="average", pct=True).to_numpy()


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, seed: int) -> dict[str, np.ndarray]:
    xa_meta, xb_meta, xa, xb = transform_features(train, test, seed)
    rate = train.effective_view_rate_beta11.to_numpy(float)
    target = np.log(rate / (1 - rate))
    author = train.author_id.to_numpy()

    def regressor(x: np.ndarray, xt: np.ndarray) -> np.ndarray:
        model = CatBoostRegressor(iterations=350, depth=5, learning_rate=.05,
                                  loss_function="RMSE", random_seed=seed,
                                  verbose=False, allow_writing_files=False,
                                  thread_count=4)
        model.fit(x, target)
        return model.predict(xt)

    meta_pred = regressor(xa_meta, xb_meta)
    text_pred = regressor(xa, xb)
    sizes = pd.Series(author).value_counts()
    multi = np.array([sizes[a] >= 2 for a in author])
    idx = np.flatnonzero(multi)
    order = np.argsort(author[idx], kind="stable")
    ranker = CatBoostRanker(iterations=350, depth=5, learning_rate=.05,
                            loss_function="PairLogit:max_pairs=100", random_seed=seed,
                            verbose=False, allow_writing_files=False, thread_count=4)
    ranker.fit(xa[idx[order]], target[idx[order]], group_id=author[idx[order]].astype(str))
    pair_pred = ranker.predict(xb)
    cutoff = np.quantile(rate, .90)
    tail = CatBoostClassifier(iterations=350, depth=5, learning_rate=.05,
                              loss_function="Logloss", random_seed=seed,
                              verbose=False, allow_writing_files=False, thread_count=4)
    tail.fit(xa, (rate >= cutoff).astype(int))
    return {"catboost_metadata": meta_pred, "catboost_text": text_pred,
            "within_pairlogit": pair_pred, "tail_classifier": tail.predict_proba(xb)[:, 1]}


def choose_weights(y: np.ndarray, authors: np.ndarray, pred: dict) -> tuple[float, float, np.ndarray]:
    base = percentile(pred["catboost_text"])
    pair = percentile(pred["within_pairlogit"])
    tail = percentile(pred["tail_classifier"])
    baseline = scores(y, base, authors)
    best = (0.0, 0.0)
    best_min = 0.0
    for wr in (0., .05, .10, .20, .30):
        for wt in (0., .05, .10, .20, .30):
            if wr + wt > .4:
                continue
            candidate = (1 - wr - wt) * base + wr * pair + wt * tail
            delta = scores(y, candidate, authors) - baseline
            # Constraints are enforced only on inner training-validation rows.
            # Keep the global comparator if no candidate improves every metric.
            if np.all(delta > 0) and min(delta) > best_min:
                best, best_min = (wr, wt), float(min(delta))
    return best[0], best[1], baseline


def main() -> None:
    cohort = pd.read_csv(OUT / "video_cohort.csv")
    titles = pd.read_csv(OUT / "video_text.csv")
    cohort = cohort.merge(titles, on="pid", validate="one_to_one")
    cohort = cohort[cohort.eligible_20].reset_index(drop=True)
    assert cohort.pid.is_unique and len(cohort) == 9116
    metrics, rows, selections, splits = [], [], [], []
    for seed in SEEDS:
        outer = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
        train_idx, test_idx = next(outer.split(cohort, groups=cohort.author_id))
        train, test = cohort.iloc[train_idx].copy(), cohort.iloc[test_idx].copy()
        assert not set(train.author_id) & set(test.author_id)
        inner = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed + 10000)
        a_idx, v_idx = next(inner.split(train, groups=train.author_id))
        inner_pred = fit_predict(train.iloc[a_idx], train.iloc[v_idx], seed)
        val = train.iloc[v_idx]
        wr, wt, val_base = choose_weights(val.effective_view_rate_beta11.to_numpy(float),
                                          val.author_id.to_numpy(), inner_pred)
        selections.append({"seed": seed, "pair_weight": wr, "tail_weight": wt,
                           "inner_baseline_pooled": val_base[0],
                           "inner_baseline_centered": val_base[1],
                           "inner_baseline_ndcg": val_base[2],
                           "inner_baseline_precision": val_base[3]})
        pred = fit_predict(train, test, seed)
        if wr == 0 and wt == 0:
            pred["pareto_gate"] = pred["catboost_text"].copy()
        else:
            pred["pareto_gate"] = ((1 - wr - wt) * percentile(pred["catboost_text"])
                                    + wr * percentile(pred["within_pairlogit"])
                                    + wt * percentile(pred["tail_classifier"]))
        y = test.effective_view_rate_beta11.to_numpy(float)
        authors = test.author_id.to_numpy()
        for model in MODELS:
            sc = scores(y, np.asarray(pred[model]), authors)
            metrics.append({"seed": seed, "model": model, "n_test": len(test),
                            "pooled_spearman": sc[0], "creator_centered_spearman": sc[1],
                            "ndcg_top10pct": sc[2], "precision_top10pct": sc[3]})
            rows.extend({"seed": seed, "model": model, "pid": int(pid),
                         "author_id": int(author), "y_true": float(yi), "y_pred": float(pi)}
                        for pid, author, yi, pi in zip(test.pid, authors, y, pred[model]))
        splits.extend({"seed": seed, "pid": int(pid), "author_id": int(author), "split": "test"}
                      for pid, author in zip(test.pid, authors))
        print(f"seed={seed} test={len(test)} selected pair={wr} tail={wt}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "text_pilot_predictions.csv", index=False)
    pd.DataFrame(metrics).to_csv(OUT / "text_pilot_seed_metrics.csv", index=False)
    pd.DataFrame(selections).to_csv(OUT / "text_pilot_inner_selection.csv", index=False)
    pd.DataFrame(splits).to_csv(OUT / "text_pilot_test_manifest.csv", index=False)
    print(pd.DataFrame(metrics).groupby("model")[["pooled_spearman", "creator_centered_spearman",
                                                "ndcg_top10pct", "precision_top10pct"]].mean().round(5).to_string())


if __name__ == "__main__":
    main()
