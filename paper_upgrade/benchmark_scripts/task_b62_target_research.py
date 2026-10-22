#!/usr/bin/env python3
"""Exploratory target-construct audit; never overwrites the frozen ACIIDS run.

All feature transforms, missing-share values and target caps use outer-train
rows only. New target/model comparisons are post-hoc sensitivity analyses.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer

from task_b12_upgraded_benchmark import features


ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
OUT = ART / "target_research_round11"
SEEDS = (42, 123, 456, 789, 1010)
TARGETS = ("weighted_original", "view_rate", "capped_view_rate", "interaction_per_view")
WEIGHTS = {"vid_nview": 1., "vid_nlike": 3., "vid_ncomment": 5.,
           "vid_nshare": 7., "vid_nsave": 4.}


def make_targets(train: pd.DataFrame, test: pd.DataFrame) -> tuple[dict, dict]:
    """Return train/test labels and train-only cap audit for one outer split."""
    share_median = float(pd.to_numeric(train.vid_nshare, errors="coerce").median())

    def raw(frame: pd.DataFrame) -> dict[str, np.ndarray]:
        def count(col: str) -> np.ndarray:
            series = pd.to_numeric(frame[col], errors="coerce")
            return series.fillna(share_median if col == "vid_nshare" else 0).to_numpy(float)
        age = pd.to_numeric(frame.vid_existtime_hrs, errors="coerce").to_numpy(float)
        if not np.isfinite(age).all() or (age <= 0).any():
            raise ValueError("Invalid post-to-scrape age")
        counts = {name: count(name) for name in WEIGHTS}
        if any((values < 0).any() for values in counts.values()):
            raise ValueError("Negative observed engagement count")
        return {**counts, "age": np.maximum(age, 1.)}

    a, b = raw(train), raw(test)
    def quantities(x: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        weighted = sum(x[name] * weight for name, weight in WEIGHTS.items())
        views = x["vid_nview"]
        interactions = sum(x[name] for name in WEIGHTS if name != "vid_nview")
        return weighted, views, interactions / np.maximum(views, 1.)
    wa, va, ra = quantities(a)
    wb, vb, rb = quantities(b)
    caps = {"weighted_original": float(np.quantile(wa, .99)),
            "capped_view_rate": float(np.quantile(va, .99)),
            "interaction_per_view": float(np.quantile(ra, .99))}
    if not all(np.isfinite(list(caps.values()))):
        raise ValueError("Nonfinite training cap")

    def labels(w: np.ndarray, v: np.ndarray, r: np.ndarray,
               age: np.ndarray) -> dict[str, np.ndarray]:
        return {
            "weighted_original": np.log1p(np.minimum(w, caps["weighted_original"]) / age),
            "view_rate": np.log1p(v / age),
            "capped_view_rate": np.log1p(np.minimum(v, caps["capped_view_rate"]) / age),
            "interaction_per_view": np.log1p(np.minimum(r, caps["interaction_per_view"])),
        }
    return ({"train": labels(wa, va, ra, a["age"]),
             "test": labels(wb, vb, rb, b["age"])},
            {"caps": caps, "train_share_median": share_median,
             "train_weighted_capped": int((wa > caps["weighted_original"]).sum()),
             "test_weighted_capped": int((wb > caps["weighted_original"]).sum())})


def top_overlap(a: np.ndarray, b: np.ndarray, fraction: float = .1) -> float:
    k = max(1, int(np.ceil(len(a) * fraction)))
    return len(set(np.argsort(a, kind="stable")[-k:]) &
               set(np.argsort(b, kind="stable")[-k:])) / k


def macro_pair_accuracy(y: np.ndarray, score: np.ndarray, groups: np.ndarray) -> float:
    values = []
    for group in np.unique(groups):
        ix = np.flatnonzero(groups == group)
        if len(ix) < 2:
            continue
        i, j = np.triu_indices(len(ix), 1)
        truth = np.sign(y[ix[i]] - y[ix[j]])
        pred = np.sign(score[ix[i]] - score[ix[j]])
        valid = truth != 0
        if valid.any():
            values.append(np.mean(np.where(pred[valid] == truth[valid], 1.,
                                           np.where(pred[valid] == 0, .5, 0.))))
    return float(np.mean(values)) if values else float("nan")


def cluster_bootstrap(predictions: pd.DataFrame, draws: int) -> pd.DataFrame:
    """Creator-cluster bootstrap shared across repeated outer splits."""
    wide = predictions.pivot(index=["seed", "row_id", "user_name"],
                             columns=["target", "budget"], values="y_pred")
    truth = predictions[predictions.budget == "BUDGET_B"].pivot(
        index=["seed", "row_id", "user_name"], columns="target", values="y_true")
    authors = np.sort(predictions.user_name.unique())
    per_seed = {}
    for seed in SEEDS:
        sub = wide.loc[seed]
        y = truth.loc[seed]
        idx = {name: np.flatnonzero(sub.index.get_level_values("user_name") == name)
               for name in sub.index.get_level_values("user_name").unique()}
        per_seed[seed] = (sub, y, idx)
    point = []
    for target in TARGETS:
        deltas = []
        for seed in SEEDS:
            sub, y, _ = per_seed[seed]
            yy = y[target].to_numpy(float)
            deltas.append(float(spearmanr(yy, sub[(target, "BUDGET_D")]).statistic -
                                spearmanr(yy, sub[(target, "BUDGET_B")]).statistic))
        point.append({"target": target, "delta_rho_D_minus_B": float(np.mean(deltas))})
    rng = np.random.default_rng(20261020)
    bootstrap = {target: [] for target in TARGETS}
    for _ in range(draws):
        sampled = rng.choice(authors, len(authors), replace=True)
        fold_delta = {target: [] for target in TARGETS}
        for seed in SEEDS:
            sub, y, idx = per_seed[seed]
            selected = np.concatenate([idx[name] for name in sampled if name in idx])
            for target in TARGETS:
                yy = y[target].to_numpy(float)[selected]
                pb = sub[(target, "BUDGET_B")].to_numpy(float)[selected]
                pd_ = sub[(target, "BUDGET_D")].to_numpy(float)[selected]
                fold_delta[target].append(float(spearmanr(yy, pd_).statistic -
                                                spearmanr(yy, pb).statistic))
        for target in TARGETS:
            bootstrap[target].append(float(np.mean(fold_delta[target])))
    for item in point:
        draws_here = bootstrap[item["target"]]
        item["ci_low"] = float(np.quantile(draws_here, .025))
        item["ci_high"] = float(np.quantile(draws_here, .975))
        item["bootstrap_draws"] = draws
    # Difference in *gain* between target definitions uses the same sampled
    # creators, not independent confidence intervals from unrelated draws.
    comparison = np.array(bootstrap["view_rate"]) - np.array(bootstrap["weighted_original"])
    point.append({"target": "view_rate_gain_minus_weighted_gain",
                  "delta_rho_D_minus_B": point[1]["delta_rho_D_minus_B"] - point[0]["delta_rho_D_minus_B"],
                  "ci_low": float(np.quantile(comparison, .025)),
                  "ci_high": float(np.quantile(comparison, .975)),
                  "bootstrap_draws": draws})
    return pd.DataFrame(point)


def main(draws: int) -> None:
    pool = pd.concat([pd.read_csv(ROOT / "data" / "training_data.csv"),
                      pd.read_csv(ROOT / "data" / "streaming_data.csv")], ignore_index=True)
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    if len(pool) != 7046 or pool.user_name.nunique() != 358 or len(hooks.columns) != 14:
        raise ValueError("Unexpected cohort or descriptor count")
    if not np.array_equal(pool.vid_id.astype(str), manifest.vid_id.astype(str)):
        raise ValueError("Split manifest does not align with source row order")
    if not np.array_equal(hooks.index.to_numpy(), np.arange(len(pool))):
        raise ValueError("Descriptor rows do not align with source row order")
    pool.index = pd.RangeIndex(len(pool))
    metrics, targets, predictions = [], [], []
    for seed in SEEDS:
        train_ix = manifest.index[manifest[f"split_seed_{seed}"] == "train"]
        test_ix = manifest.index[manifest[f"split_seed_{seed}"] == "test"]
        train, test = pool.loc[train_ix], pool.loc[test_ix]
        if set(train.user_name) & set(test.user_name):
            raise ValueError("Creator leakage in split")
        labels, audit = make_targets(train, test)
        old = labels["test"]["weighted_original"]
        panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv",
                            usecols=["row_id", "elapsed_first_last_h", "delta_views_first_last", "rate_views_per_h"])
        panel = panel.set_index("row_id").loc[test_ix]
        valid_panel = (panel.elapsed_first_last_h >= 24) & (panel.delta_views_first_last >= 0)
        growth = np.log1p(panel.loc[valid_panel, "rate_views_per_h"].to_numpy(float))
        old_panel = old[valid_panel.to_numpy()]
        for target in TARGETS:
            new = labels["test"][target]
            targets.append({"seed": seed, "target": target, "n_test": len(test),
                            "rho_vs_weighted": float(spearmanr(old, new).statistic),
                            "top10_overlap_vs_weighted": top_overlap(old, new),
                            "rho_with_age": float(spearmanr(new, test.vid_existtime_hrs).statistic),
                            "train_cap": audit["caps"].get(target, float("nan")),
                            "test_weighted_capped": audit["test_weighted_capped"],
                            "n_panel_valid": int(valid_panel.sum()),
                            "rho_with_later_growth_on_panel": float(spearmanr(
                                new[valid_panel.to_numpy()], growth).statistic)})
        mats = features(train, test, hooks, seed)
        prepared = {}
        for budget in ("BUDGET_B", "BUDGET_D"):
            xtr, xte = mats[budget]
            imputer = SimpleImputer(strategy="median")
            prepared[budget] = (imputer.fit_transform(xtr), imputer.transform(xte))
        for target in TARGETS:
            ytrain, ytest = labels["train"][target], labels["test"][target]
            for budget in ("BUDGET_B", "BUDGET_D"):
                xtr, xte = prepared[budget]
                model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
                                          loss_function="RMSE", random_seed=seed,
                                          verbose=False, allow_writing_files=False,
                                          thread_count=4)
                model.fit(xtr, ytrain)
                pred = model.predict(xte)
                metrics.append({"seed": seed, "target": target, "budget": budget,
                                "pooled_spearman": float(spearmanr(ytest, pred).statistic),
                                "macro_pair_accuracy": macro_pair_accuracy(
                                    ytest, pred, test.user_name.to_numpy())})
                predictions.extend({"seed": seed, "target": target, "budget": budget,
                                    "row_id": int(ix), "user_name": user,
                                    "y_true": float(yt), "y_pred": float(yp)}
                                   for ix, user, yt, yp in zip(test_ix, test.user_name, ytest, pred))
        print(f"seed={seed} train={len(train)} test={len(test)} done", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(targets).to_csv(OUT / "target_construct.csv", index=False)
    pd.DataFrame(metrics).to_csv(OUT / "seed_metrics.csv", index=False)
    pred_df = pd.DataFrame(predictions)
    pred_df.to_csv(OUT / "predictions.csv", index=False)
    inference = cluster_bootstrap(pred_df, draws)
    inference.to_csv(OUT / "paired_creator_bootstrap.csv", index=False)
    (OUT / "protocol.json").write_text(json.dumps({
        "status": "post_hoc_exploratory", "seeds": SEEDS, "n_videos": len(pool),
        "n_creators": int(pool.user_name.nunique()), "models": "CatBoost 500/depth6/lr.05",
        "budgets": ["BUDGET_B", "BUDGET_D"], "bootstrap_draws": draws,
        "note": "Source ACIIDS target and manuscript remain frozen; no SOTA or fixed-horizon claim."
    }, indent=2), encoding="utf-8")
    print(pd.DataFrame(metrics).groupby(["target", "budget"])[
        ["pooled_spearman", "macro_pair_accuracy"]].mean().round(5).to_string())
    print(inference.round(5).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", type=int, default=1000)
    args = parser.parse_args()
    main(args.bootstrap)
