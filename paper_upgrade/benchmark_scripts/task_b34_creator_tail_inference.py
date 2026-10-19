#!/usr/bin/env python3
"""Creator-cluster inference and fixed-head ablations for the B33 pilot."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b33_creator_tail_pilot import metrics, percentile_score

OUT = ROOT / "paper_upgrade" / "artifacts" / "creator_tail_pilot"
COMPARISONS = [
    ("fixed_fusion", "budget_d"), ("fixed_fusion", "budget_b"),
    ("within_pairlogit", "budget_d"), ("baseline_plus_pair", "budget_d"),
    ("baseline_plus_tail", "budget_d"),
]
SCORES = ["pooled_spearman", "creator_centered_spearman", "ndcg_top10pct", "precision_top10pct"]


def build_wide() -> pd.DataFrame:
    raw = pd.read_csv(OUT / "row_predictions.csv")
    assert raw.groupby(["seed", "model", "row_id"]).size().eq(1).all()
    keys = ["seed", "row_id", "user_name", "y_true"]
    wide = raw.pivot(index=keys, columns="model", values="y_pred").reset_index()
    assert not wide.isna().any().any()
    chunks = []
    for _, frame in wide.groupby("seed", sort=True):
        f = frame.copy()
        d = percentile_score(f.budget_d.to_numpy())
        p = percentile_score(f.within_pairlogit.to_numpy())
        t = percentile_score(f.global_tail.to_numpy())
        f["baseline_plus_pair"] = .75 * d + .25 * p
        f["baseline_plus_tail"] = .75 * d + .25 * t
        assert np.allclose(f.fixed_fusion, .5 * d + .25 * p + .25 * t)
        chunks.append(f)
    return pd.concat(chunks, ignore_index=True)


def score_difference(frame: pd.DataFrame, proposed: str, baseline: str) -> np.ndarray:
    records = []
    for _, f in frame.groupby("seed", sort=False):
        y = f.y_true.to_numpy(float)
        creators = f.user_name.to_numpy(str)
        new = metrics(y, f[proposed].to_numpy(float), creators)
        old = metrics(y, f[baseline].to_numpy(float), creators)
        records.append([new[k] - old[k] for k in SCORES])
    return np.mean(records, axis=0)


def run(n_boot: int, seed: int) -> None:
    wide = build_wide()
    creators = np.sort(wide.user_name.unique())
    blocks = wide.groupby("user_name").indices
    rng = np.random.default_rng(seed)
    rows = []
    for proposed, baseline in COMPARISONS:
        observed = score_difference(wide, proposed, baseline)
        draws = np.full((n_boot, len(SCORES)), np.nan)
        for b in range(n_boot):
            selected = pd.Series(rng.choice(creators, size=len(creators), replace=True)).value_counts()
            # Replicate full creator blocks, preserving every held-out split appearance.
            indices = np.concatenate([np.tile(blocks[creator], int(multiplicity))
                                      for creator, multiplicity in selected.items()])
            sampled = wide.iloc[indices]
            draws[b] = score_difference(sampled, proposed, baseline)
        for j, metric in enumerate(SCORES):
            rows.append({"proposed": proposed, "baseline": baseline, "metric": metric,
                         "estimate": observed[j], "ci95_low": np.nanquantile(draws[:, j], .025),
                         "ci95_high": np.nanquantile(draws[:, j], .975),
                         "bootstrap_mean": np.nanmean(draws[:, j]),
                         "n_creators": len(creators), "n_boot": n_boot})
        print(f"{proposed} vs {baseline} complete", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "paired_creator_bootstrap.csv", index=False)
    print(pd.DataFrame(rows).round(5).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-boot", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261019)
    args = parser.parse_args()
    run(args.n_boot, args.seed)
