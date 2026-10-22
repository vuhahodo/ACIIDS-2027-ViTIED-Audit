#!/usr/bin/env python3
"""Descriptive, post-hoc CatBoost pair audit on archived creator-disjoint tests.

No model is trained, no target or split is changed, and these diagnostics are
not confirmatory estimates of a new algorithm's performance.
"""
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
OUT = ART / "catboost_pair_failure_audit.csv"


def main() -> None:
    pool = pd.concat(
        [pd.read_csv(ROOT / "data" / name) for name in ("training_data.csv", "streaming_data.csv")],
        ignore_index=True,
    )
    pool["row_id"] = np.arange(len(pool))
    pool["zero_duration"] = pool.vid_duration_sec.eq(0)
    raw = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    raw = raw[(raw.model == "CatBoost") & raw.budget.isin(["BUDGET_B", "BUDGET_D"])]
    p = raw.pivot(index=["seed", "row_id", "user_name", "y_true"], columns="budget", values="y_pred").reset_index()
    p = p.merge(pool[["row_id", "zero_duration"]], on="row_id", validate="many_to_one")
    assert p[["BUDGET_B", "BUDGET_D", "zero_duration"]].notna().all().all()
    records = []
    for (seed, creator), group in p.groupby(["seed", "user_name"], sort=False):
        if len(group) < 2:
            continue
        a, b = np.triu_indices(len(group), 1)
        labels = group.y_true.to_numpy()
        truth = np.sign(labels[a] - labels[b])
        status = group.zero_duration.to_numpy()
        category = np.where(status[a] & status[b], "both_zero",
                            np.where(~status[a] & ~status[b], "both_positive", "mixed"))
        for budget in ("BUDGET_B", "BUDGET_D"):
            scores = group[budget].to_numpy()
            predicted = np.sign(scores[a] - scores[b])
            accuracy = np.where(truth == 0, 0.5,
                                np.where(predicted == 0, 0.5, (predicted == truth).astype(float)))
            for kind in ("all", "both_zero", "both_positive", "mixed"):
                mask = np.ones(len(a), dtype=bool) if kind == "all" else category == kind
                if mask.any():
                    records.append({
                        "seed": int(seed), "creator": str(creator), "budget": budget,
                        "pair_kind": kind, "n_pairs": int(mask.sum()),
                        "pair_accuracy": float(accuracy[mask].mean()),
                        "median_target_gap": float(np.median(np.abs(labels[a[mask]] - labels[b[mask]]))),
                    })
    frame = pd.DataFrame(records)
    frame.to_csv(OUT, index=False)
    summary = frame.groupby(["budget", "pair_kind"]).agg(
        creator_seed_units=("creator", "size"),
        pairs=("n_pairs", "sum"),
        macro_pair_accuracy=("pair_accuracy", "mean"),
        median_target_gap=("median_target_gap", "median"),
    ).reset_index()
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print(f"Saved {len(frame)} creator-seed/category rows to {OUT}")


if __name__ == "__main__":
    main()
