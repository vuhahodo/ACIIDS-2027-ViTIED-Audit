#!/usr/bin/env python3
"""Paired creator bootstrap for original vs source-recovered duration coding."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ART = Path(__file__).resolve().parents[1] / "artifacts"
SEEDS = (42, 123, 456, 789, 1010)
BUDGETS = ("BUDGET_B", "BUDGET_D")


def main():
    original = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    original = original[(original.model == "CatBoost") & original.budget.isin(BUDGETS)].copy()
    original["target"] = "original_duration"
    repaired = pd.read_csv(ART / "ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv")
    repaired = repaired[repaired.target == "recovered_duration_primary"].copy()
    repaired["target"] = "recovered_duration"
    cols = ["target", "seed", "budget", "row_id", "user_name", "y_true", "y_pred"]
    data = pd.concat([original[cols], repaired[cols]], ignore_index=True)
    assert data.groupby(["target", "seed", "budget"]).size().nunique() > 0
    groups = {(t, s, b, c): (h.y_true.to_numpy(float), h.y_pred.to_numpy(float))
              for (t, s, b, c), h in data.groupby(["target", "seed", "budget", "user_name"])}
    creators = np.array(sorted(data.user_name.astype(str).unique()))

    def statistic(counts):
        gains = []
        for target in ("original_duration", "recovered_duration"):
            split_gains = []
            for seed in SEEDS:
                scores = []
                for budget in BUDGETS:
                    ys, ps = [], []
                    for creator, count in counts.items():
                        pair = groups.get((target, seed, budget, creator))
                        if pair is not None:
                            ys.extend([pair[0]] * count)
                            ps.extend([pair[1]] * count)
                    scores.append(float(spearmanr(np.concatenate(ys), np.concatenate(ps)).statistic))
                split_gains.append(scores[1] - scores[0])
            gains.append(float(np.mean(split_gains)))
        return np.array([gains[0], gains[1], gains[1] - gains[0]])

    observed = statistic({c: 1 for c in creators})
    rng = np.random.default_rng(83231)
    reps = np.empty((2000, 3))
    for i in range(len(reps)):
        sample = rng.choice(creators, len(creators), replace=True)
        unique, counts = np.unique(sample, return_counts=True)
        reps[i] = statistic(dict(zip(unique, counts)))
    names = ("original_gain", "recovered_duration_gain", "recovered_minus_original_gain")
    result = pd.DataFrame({"contrast": names, "estimate": observed,
                           "ci95_low": np.quantile(reps, .025, axis=0),
                           "ci95_high": np.quantile(reps, .975, axis=0),
                           "bootstrap_se": reps.std(axis=0, ddof=1),
                           "n_boot": 2000, "n_creators": len(creators)})
    result.to_csv(ART / "ROUND8_DURATION_REPAIR_COMPARISON.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
