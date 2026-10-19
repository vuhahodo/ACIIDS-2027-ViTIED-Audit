#!/usr/bin/env python3
"""Paired creator-cluster inference for the Tsinghua text pilot."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import ndcg_score


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
MODELS = ("catboost_metadata", "catboost_text", "within_pairlogit",
          "tail_classifier", "pareto_gate")
METRICS = ("pooled_spearman", "creator_centered_spearman",
           "ndcg_top10pct", "precision_top10pct")


def load_folds() -> tuple[list[dict], int]:
    raw = pd.read_csv(OUT / "text_pilot_predictions.csv")
    wide = raw.pivot(index=["seed", "pid", "author_id", "y_true"],
                     columns="model", values="y_pred").reset_index()
    assert not wide.isna().any().any()
    authors = np.sort(wide.author_id.unique())
    author_map = {a: i for i, a in enumerate(authors)}
    folds = []
    for seed, frame in wide.groupby("seed", sort=True):
        frame = frame.reset_index(drop=True)
        group = frame.author_id.to_numpy()
        size = frame.groupby("author_id").pid.transform("size").to_numpy()
        y = frame.y_true.to_numpy(float)
        centered_y = (frame.y_true - frame.groupby("author_id").y_true.transform("mean")).to_numpy(float)
        pred = {name: frame[name].to_numpy(float) for name in MODELS}
        centered_pred = {name: (frame[name] - frame.groupby("author_id")[name].transform("mean")).to_numpy(float)
                         for name in MODELS}
        folds.append({"seed": seed, "author_code": np.array([author_map[a] for a in group]),
                      "y": y, "centered_y": centered_y, "multi": size >= 2,
                      "pred": pred, "centered_pred": centered_pred})
    return folds, len(authors)


def fold_metrics(fold: dict, name: str, index: np.ndarray) -> np.ndarray:
    y = fold["y"][index]
    p = fold["pred"][name][index]
    multi = fold["multi"][index]
    cy = fold["centered_y"][index][multi]
    cp = fold["centered_pred"][name][index][multi]
    k = max(1, int(np.ceil(.10 * len(y))))
    return np.array([
        spearmanr(y, p).statistic,
        spearmanr(cy, cp).statistic,
        ndcg_score(y.reshape(1, -1), p.reshape(1, -1), k=k),
        len(set(np.argsort(y)[-k:]) & set(np.argsort(p)[-k:])) / k,
    ], dtype=float)


def main(n_boot: int, seed: int) -> None:
    folds, n_authors = load_folds()
    rng = np.random.default_rng(seed)
    observed = {name: np.mean([fold_metrics(f, name, np.arange(len(f["y"])))
                               for f in folds], axis=0) for name in MODELS}
    draws = {name: np.empty((n_boot, len(METRICS))) for name in MODELS}
    for b in range(n_boot):
        counts = np.bincount(rng.integers(0, n_authors, size=n_authors), minlength=n_authors)
        for name in MODELS:
            draws[name][b] = np.mean([
                fold_metrics(f, name, np.repeat(np.arange(len(f["y"])), counts[f["author_code"]]))
                for f in folds], axis=0)
        if (b + 1) % 100 == 0:
            print(f"bootstrap {b + 1}/{n_boot}", flush=True)
    rows = []
    baseline = "catboost_text"
    for proposed in MODELS:
        if proposed == baseline:
            continue
        estimate = observed[proposed] - observed[baseline]
        delta = draws[proposed] - draws[baseline]
        for j, metric in enumerate(METRICS):
            rows.append({"proposed": proposed, "baseline": baseline,
                         "metric": metric, "estimate": estimate[j],
                         "ci95_low": np.quantile(delta[:, j], .025),
                         "ci95_high": np.quantile(delta[:, j], .975),
                         "n_authors": n_authors, "n_boot": n_boot})
    pd.DataFrame(rows).to_csv(OUT / "text_pilot_author_bootstrap.csv", index=False)
    print(pd.DataFrame(rows).round(5).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-boot", type=int, default=500)
    parser.add_argument("--seed", type=int, default=20261019)
    args = parser.parse_args()
    main(args.n_boot, args.seed)
