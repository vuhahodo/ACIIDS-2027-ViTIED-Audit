#!/usr/bin/env python3
"""Exploratory TCR ablation with ECDFs fitted only on outer-training outputs.

This corrects the test-batch percentile mapping used by the earlier M0--M8
pilot. It deliberately leaves the frozen primary benchmark untouched.
"""
from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from sklearn.impute import SimpleImputer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12
from paper_upgrade.benchmark_scripts.task_b57_pareto_ablation_grid import (
    ABLATION_CONFIGS, SCORES, compute_metrics, fast_center_by_group,
)

ART = ROOT / "paper_upgrade" / "artifacts"
OUT = ART / "tcr_train_ecdf_audit"


def train_ecdf(train_outputs: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Map held-out values using a fixed empirical distribution from train."""
    reference = np.sort(np.asarray(train_outputs, dtype=float))
    assert len(reference) and np.isfinite(reference).all()
    assert np.isfinite(values).all()
    return np.searchsorted(reference, values, side="right") / len(reference)


def score_frame(frame: pd.DataFrame, model: str, creators: np.ndarray) -> np.ndarray:
    y = frame.y_true.to_numpy(float)
    codes = pd.Categorical(frame.user_name, categories=creators).codes
    centered = fast_center_by_group(y, codes, len(creators))
    return compute_metrics(y, frame[model].to_numpy(float), codes, len(creators), centered)


def main(n_boot: int = 1000) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pool = pd.concat([pd.read_csv(b12.DATA / name) for name in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    frozen = pd.read_csv(ART / "ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv")
    frozen = frozen[frozen.target.eq("recovered_duration_primary")]
    assert len(pool) == len(panel) == len(manifest) == 7046
    assert np.array_equal(pool.vid_id.to_numpy(), panel.vid_id.to_numpy())
    assert np.array_equal(pool.vid_id.to_numpy(), manifest.vid_id.to_numpy())

    rows = []
    for seed in b12.SEEDS:
        split = manifest[f"split_seed_{seed}"].to_numpy()
        train = pool.iloc[np.flatnonzero(split == "train")].copy()
        test = pool.iloc[np.flatnonzero(split == "test")].copy()
        assert train.user_name.nunique() == 286 and test.user_name.nunique() == 72
        assert set(train.user_name).isdisjoint(test.user_name)
        for frame in (train, test):
            recovered = panel.loc[frame.index, "recovered_positive_duration"]
            replace = frame.vid_duration_sec.eq(0) & recovered.notna()
            frame.loc[replace, "vid_duration_sec"] = recovered.loc[replace].to_numpy()
        y_train, y_test, *_ = b12.target_pair(train, test)
        matrices = b12.features(train, test, hooks, seed)
        raw_train, raw_test = {}, {}
        for budget in ("BUDGET_B", "BUDGET_D"):
            x_train, x_test = matrices[budget]
            imputer = SimpleImputer(strategy="median").fit(x_train)
            xa, xb = imputer.transform(x_train), imputer.transform(x_test)
            model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
                                      loss_function="RMSE", random_seed=seed,
                                      verbose=False, allow_writing_files=False, thread_count=4)
            model.fit(xa, y_train)
            raw_train[budget] = model.predict(xa)
            raw_test[budget] = model.predict(xb)
            expected = frozen[(frozen.seed.eq(seed)) & (frozen.budget.eq(budget))].set_index("row_id")
            assert np.array_equal(expected.index.to_numpy(), test.index.to_numpy())
            max_error = np.max(np.abs(raw_test[budget] - expected.y_pred.to_numpy(float)))
            assert max_error < 1e-6, (seed, budget, max_error)

        # Use the identical train-fitted imputer for both partitions.
        imputer = SimpleImputer(strategy="median").fit(matrices["BUDGET_D"][0])
        xa = imputer.transform(matrices["BUDGET_D"][0])
        xb = imputer.transform(matrices["BUDGET_D"][1])
        order = np.argsort(train.user_name.to_numpy(), kind="stable")
        ranker = CatBoostRanker(iterations=500, depth=6, learning_rate=.05,
                                loss_function="PairLogit:max_pairs=100", random_seed=seed,
                                verbose=False, allow_writing_files=False, thread_count=4)
        ranker.fit(xa[order], np.asarray(y_train)[order], group_id=train.user_name.to_numpy()[order])
        raw_train["pair"] = np.asarray(ranker.predict(xa), dtype=float)
        raw_test["pair"] = np.asarray(ranker.predict(xb), dtype=float)
        cutoff = float(np.quantile(y_train, .90))
        tail = CatBoostClassifier(iterations=500, depth=6, learning_rate=.05,
                                  loss_function="Logloss", random_seed=seed,
                                  verbose=False, allow_writing_files=False, thread_count=4)
        tail.fit(xa, (np.asarray(y_train) >= cutoff).astype(int))
        raw_train["tail"] = tail.predict_proba(xa)[:, 1]
        raw_test["tail"] = tail.predict_proba(xb)[:, 1]

        calibrated = {
            "base": train_ecdf(raw_train["BUDGET_D"], raw_test["BUDGET_D"]),
            "pair": train_ecdf(raw_train["pair"], raw_test["pair"]),
            "tail": train_ecdf(raw_train["tail"], raw_test["tail"]),
        }
        scores = {"M0_Baseline_D": raw_test["BUDGET_D"],
                  "M1_Pure_Pairwise": raw_test["pair"],
                  "M2_Pure_Tail": raw_test["tail"]}
        for name, (wg, wp, wt), _ in ABLATION_CONFIGS[3:]:
            scores[name] = wg * calibrated["base"] + wp * calibrated["pair"] + wt * calibrated["tail"]
        for i, row_id in enumerate(test.index):
            row = {"seed": seed, "row_id": int(row_id), "user_name": str(test.loc[row_id, "user_name"]),
                   "y_true": float(np.asarray(y_test)[i]), "Budget_B": float(raw_test["BUDGET_B"][i])}
            row.update({name: float(pred[i]) for name, pred in scores.items()})
            rows.append(row)
        print(f"Seed {seed}: checked baseline reproduction and fitted three train ECDFs", flush=True)

    predictions = pd.DataFrame(rows)
    predictions.to_csv(OUT / "predictions.csv", index=False)
    creators = np.sort(predictions.user_name.unique())
    models = ["Budget_B"] + [name for name, _, _ in ABLATION_CONFIGS]
    seed_rows = []
    for seed in b12.SEEDS:
        frame = predictions[predictions.seed.eq(seed)]
        for model in models:
            result = score_frame(frame, model, creators)
            seed_rows.append({"seed": seed, "model": model, **dict(zip(SCORES, result))})
    seed_metrics = pd.DataFrame(seed_rows)
    seed_metrics.to_csv(OUT / "seed_metrics.csv", index=False)

    observed = seed_metrics.groupby("model")[SCORES].mean()
    blocks = predictions.groupby("user_name").indices
    rng = np.random.default_rng(20261020)
    contrasts = {"M7_minus_M0": ("M7_Tri_Balanced", "M0_Baseline_D"),
                 "M7_minus_B": ("M7_Tri_Balanced", "Budget_B")}
    boot = {name: [] for name in contrasts}
    for _ in range(n_boot):
        selected = pd.Series(rng.choice(creators, size=len(creators), replace=True)).value_counts()
        indices = np.concatenate([np.tile(blocks[c], int(n)) for c, n in selected.items()])
        sample = predictions.iloc[indices]
        per_seed = {name: [] for name in contrasts}
        for seed in b12.SEEDS:
            frame = sample[sample.seed.eq(seed)]
            for name, (proposed, baseline) in contrasts.items():
                per_seed[name].append(score_frame(frame, proposed, creators) -
                                      score_frame(frame, baseline, creators))
        for name in contrasts:
            boot[name].append(np.mean(per_seed[name], axis=0))
    summary = []
    for name, (proposed, baseline) in contrasts.items():
        observed_delta = observed.loc[proposed].to_numpy() - observed.loc[baseline].to_numpy()
        draws = np.asarray(boot[name])
        for i, metric in enumerate(SCORES):
            summary.append({"contrast": name, "metric": metric, "estimate": observed_delta[i],
                            "ci95_low": np.nanquantile(draws[:, i], .025),
                            "ci95_high": np.nanquantile(draws[:, i], .975),
                            "n_creators": len(creators), "n_boot": n_boot})
    result = pd.DataFrame(summary)
    result.to_csv(OUT / "paired_creator_bootstrap.csv", index=False)
    print(result.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
