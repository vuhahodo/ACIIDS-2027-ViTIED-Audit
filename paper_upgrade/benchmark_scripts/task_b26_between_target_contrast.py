#!/usr/bin/env python3
"""Exploratory paired creator bootstrap of the D--B gain across two outcomes.

The models and row predictions are frozen Round 6 artifacts. This script does
not refit models or add the comparison to the primary multiplicity family.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "artifacts" / "ROUND6_ALTERNATE_TARGET_PREDICTIONS.csv"
OUTPUT = ROOT / "artifacts" / "ROUND7_BETWEEN_TARGET_GAIN_BOOTSTRAP.csv"
TARGETS = ("log_views", "engagement_rate")
BUDGETS = ("BUDGET_B", "BUDGET_D")
N_BOOT = 2000
SEED = 261019


def prepare_lookup(frame):
    lookup = {}
    for (target, budget, split_seed, creator), group in frame.groupby(
        ["target", "budget", "seed", "user_name"], sort=False
    ):
        lookup[target, budget, split_seed, creator] = (
            group.y_true.to_numpy(float),
            group.y_pred.to_numpy(float),
        )
    return lookup


def gain_for_target(lookup, target, split_seeds, multiplicities):
    seed_gains = []
    for split_seed in split_seeds:
        scores = []
        for budget in BUDGETS:
            targets, predictions = [], []
            for creator, count in multiplicities.items():
                item = lookup.get((target, budget, split_seed, creator))
                if item is None:
                    continue
                targets.extend([item[0]] * count)
                predictions.extend([item[1]] * count)
            scores.append(float(spearmanr(
                np.concatenate(targets), np.concatenate(predictions)
            ).statistic))
        seed_gains.append(scores[1] - scores[0])
    return float(np.mean(seed_gains))


def main():
    frame = pd.read_csv(SOURCE)
    frame = frame[frame.target.isin(TARGETS) & frame.budget.isin(BUDGETS)].copy()
    frame.user_name = frame.user_name.astype(str)
    split_seeds = sorted(frame.seed.unique())
    creators = np.array(sorted(frame.user_name.unique()))
    lookup = prepare_lookup(frame)
    expected = {(t, b, s, c) for t in TARGETS for b in BUDGETS
                for s in split_seeds for c in frame.loc[frame.seed == s, "user_name"].unique()}
    missing = expected.difference(lookup)
    if missing:
        raise ValueError(f"Missing paired prediction groups: {len(missing)}")

    def statistic(counts):
        return tuple(gain_for_target(lookup, target, split_seeds, counts)
                     for target in TARGETS)

    observed = statistic({creator: 1 for creator in creators})
    rng = np.random.default_rng(SEED)
    draws = np.empty((N_BOOT, 3))
    for index in range(N_BOOT):
        sample = rng.choice(creators, size=len(creators), replace=True)
        unique, counts = np.unique(sample, return_counts=True)
        pair = statistic(dict(zip(unique, counts)))
        draws[index] = (*pair, pair[0] - pair[1])
    rows = []
    for column, contrast in enumerate(("log_views_D_minus_B",
                                       "interaction_per_view_D_minus_B",
                                       "gain_difference_log_views_minus_interaction_per_view")):
        value = observed[0] - observed[1] if column == 2 else observed[column]
        rows.append({"contrast": contrast, "estimate": value,
                     "ci95_low": float(np.quantile(draws[:, column], .025)),
                     "ci95_high": float(np.quantile(draws[:, column], .975)),
                     "bootstrap_se": float(draws[:, column].std(ddof=1)),
                     "n_boot": N_BOOT, "n_creators": len(creators)})
    pd.DataFrame(rows).to_csv(OUTPUT, index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
