#!/usr/bin/env python3
"""Exploratory creator-pairwise and global-tail ranking pilot.

The frozen source-recovered-duration B/D predictions are the comparators.
No held-out outcome is used for model fitting, score fusion, or thresholding.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker
from scipy.stats import rankdata, spearmanr
from sklearn.impute import SimpleImputer
from sklearn.metrics import ndcg_score

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

ART = ROOT / "paper_upgrade" / "artifacts"
OUT = ART / "creator_tail_pilot"


def metrics(y: np.ndarray, p: np.ndarray, creators: np.ndarray) -> dict:
    """Match the repo's pooled and top-10%-of-videos metrics."""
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
    """Unsupervised scale alignment across independently fitted score heads."""
    return rankdata(p, method="average") / len(p)


def run(seeds: list[int], iterations: int) -> None:
    pool = pd.concat([pd.read_csv(b12.DATA / name) for name in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    frozen = pd.read_csv(ART / "ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv")
    frozen = frozen[frozen.target.eq("recovered_duration_primary")]
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    assert len(pool) == len(panel) == len(manifest) == 7046
    assert np.array_equal(pool.vid_id.to_numpy(), panel.vid_id.to_numpy())
    assert np.array_equal(pool.vid_id.to_numpy(), manifest.vid_id.to_numpy())
    rows, summaries = [], []

    for seed in seeds:
        split = manifest[f"split_seed_{seed}"].to_numpy()
        train = pool.iloc[np.flatnonzero(split == "train")].copy()
        test = pool.iloc[np.flatnonzero(split == "test")].copy()
        assert not set(train.user_name) & set(test.user_name)
        for frame in (train, test):
            recovered = panel.loc[frame.index, "recovered_positive_duration"]
            replace = frame.vid_duration_sec.eq(0) & recovered.notna()
            frame.loc[replace, "vid_duration_sec"] = recovered.loc[replace].to_numpy()
        y_train, y_test, *_ = b12.target_pair(train, test)
        x_train, x_test = b12.features(train, test, hooks, seed)["BUDGET_D"]
        imputer = SimpleImputer(strategy="median").fit(x_train)
        xa, xb = imputer.transform(x_train), imputer.transform(x_test)

        # PairLogit generates comparisons only inside creator groups.
        order = np.argsort(train.user_name.to_numpy(), kind="stable")
        groups = train.user_name.to_numpy()[order]
        ranker = CatBoostRanker(iterations=iterations, depth=6, learning_rate=0.05,
                                loss_function="PairLogit:max_pairs=100", random_seed=seed,
                                verbose=False, allow_writing_files=False, thread_count=4)
        ranker.fit(xa[order], np.asarray(y_train)[order], group_id=groups)
        pair_pred = np.asarray(ranker.predict(xb), dtype=float)

        # The extreme-outcome head uses only the outer-training target cutoff.
        tail_cutoff = float(np.quantile(y_train, 0.90))
        tail_train = (np.asarray(y_train) >= tail_cutoff).astype(int)
        tail_model = CatBoostClassifier(iterations=iterations, depth=6, learning_rate=0.05,
                                        loss_function="Logloss", random_seed=seed,
                                        verbose=False, allow_writing_files=False, thread_count=4)
        tail_model.fit(xa, tail_train)
        tail_pred = tail_model.predict_proba(xb)[:, 1]

        prior = frozen[frozen.seed.eq(seed)].pivot(index="row_id", columns="budget", values="y_pred")
        assert prior.index.is_unique and prior.index.isin(test.index).all()
        baseline_b = prior.loc[test.index, "BUDGET_B"].to_numpy(float)
        baseline_d = prior.loc[test.index, "BUDGET_D"].to_numpy(float)
        prior_y = frozen[(frozen.seed.eq(seed)) & (frozen.budget.eq("BUDGET_D"))].set_index("row_id")
        assert np.allclose(y_test, prior_y.loc[test.index, "y_true"].to_numpy(float))

        # Fixed weights are specified before looking at held-out results.
        fusion = (0.50 * percentile_score(baseline_d)
                  + 0.25 * percentile_score(pair_pred)
                  + 0.25 * percentile_score(tail_pred))
        candidates = {"budget_b": baseline_b, "budget_d": baseline_d,
                      "within_pairlogit": pair_pred, "global_tail": tail_pred,
                      "fixed_fusion": fusion}
        for name, pred in candidates.items():
            scores = metrics(np.asarray(y_test), pred, test.user_name.to_numpy())
            summaries.append({"seed": seed, "model": name, "n_test": len(test),
                              "n_test_creators": test.user_name.nunique(), **scores})
            rows.extend({"seed": seed, "model": name, "row_id": int(row_id),
                         "user_name": creator, "y_true": float(y), "y_pred": float(p)}
                        for row_id, creator, y, p in zip(test.index, test.user_name, y_test, pred))
        print(f"seed={seed} complete; pairwise comparisons confined to {train.user_name.nunique()} training creators", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "row_predictions.csv", index=False)
    summary = pd.DataFrame(summaries)
    summary.to_csv(OUT / "seed_metrics.csv", index=False)
    print(summary.groupby("model")[["pooled_spearman", "creator_centered_spearman",
                                    "ndcg_top10pct", "precision_top10pct"]].mean().round(5).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", nargs="+", type=int, default=b12.SEEDS)
    parser.add_argument("--iterations", type=int, default=500)
    args = parser.parse_args()
    assert set(args.seeds) <= set(b12.SEEDS)
    run(args.seeds, args.iterations)
