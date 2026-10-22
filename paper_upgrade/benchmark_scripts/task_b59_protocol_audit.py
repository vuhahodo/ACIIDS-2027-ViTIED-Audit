#!/usr/bin/env python3
"""Recheck the frozen creator split and implemented feature budgets."""
from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

ART = ROOT / "paper_upgrade" / "artifacts"
FORBIDDEN = {
    "user_name", "user_nfollower", "user_total_likes", "music_nused",
    "music_originality", "vid_existtime_hrs", "vid_nview", "vid_nlike",
    "vid_ncomment", "vid_nshare", "vid_nsave",
}


def main() -> None:
    pool = pd.concat([pd.read_csv(b12.DATA / name) for name in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    budget_manifest = pd.read_csv(ART / "FEATURE_BUDGET_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    assert len(pool) == len(manifest) == 7046
    assert pool.vid_id.is_unique and manifest.vid_id.is_unique
    assert pool.user_name.nunique() == 358
    assert np.array_equal(pool.row_id.to_numpy(), manifest.row_id.to_numpy())
    assert np.array_equal(pool.vid_id.to_numpy(), manifest.vid_id.to_numpy())
    assert np.array_equal(pool.user_name.to_numpy(), manifest.user_name.to_numpy())
    assert hooks.shape == (7046, 14) and hooks.index.is_unique

    lines = ["# Protocol audit: frozen A--D benchmark", "",
             "One unique row per video; 7,046 videos from 358 creators. Input, manifest, and descriptor row IDs align.", "",
             "| Seed | Train videos | Test videos | Train creators | Test creators | Creator overlap |",
             "|---:|---:|---:|---:|---:|---:|"]
    test_creators = set()
    for seed in b12.SEEDS:
        assignment = manifest[f"split_seed_{seed}"]
        assert set(assignment) == {"train", "test"}
        tr = pool.loc[assignment.eq("train")]
        te = pool.loc[assignment.eq("test")]
        overlap = set(tr.user_name) & set(te.user_name)
        assert len(tr) + len(te) == 7046
        assert tr.user_name.nunique() == 286 and te.user_name.nunique() == 72
        assert not overlap and set(tr.vid_id).isdisjoint(te.vid_id)
        test_creators.update(te.user_name)
        lines.append(f"| {seed} | {len(tr)} | {len(te)} | 286 | 72 | 0 |")
        matrices = b12.features(tr, te, hooks, seed)
        for budget, (xtr, xte) in matrices.items():
            expected = set(budget_manifest.loc[budget_manifest.budget_id.eq(budget), "feature_name"])
            assert set(xtr.columns) == set(xte.columns) == expected, (seed, budget)
            assert not (set(xtr.columns) & FORBIDDEN)
            assert xtr.index.equals(tr.index) and xte.index.equals(te.index)
    assert len(test_creators) == 241
    lines.extend(["", "The five test sets contain 241 distinct creators in total; test appearances across seeds are correlated.",
                  "", "## Feature budget audit", "",
                  "| Budget | Implemented columns | Manifest columns | Forbidden columns |",
                  "|---|---:|---:|---:|"])
    for budget in b12.BUDGETS:
        count = int(budget_manifest.budget_id.eq(budget).sum())
        assert count == {"BUDGET_A": 6, "BUDGET_B": 26, "BUDGET_C": 20, "BUDGET_D": 40}[budget]
        lines.append(f"| {budget} | {count} | {count} | 0 |")
    lines.extend(["", "TF-IDF/SVD fitting is implemented inside `features(train, test, ...)`; the test text is transformed with the train-fitted objects. Ridge inner folds call `features(inner_train, inner_validation, ...)` and refit imputation/scaling on inner train. The target cap and missing-share median are fitted on the outer train in `target_pair`. This audit verifies the implemented call path and row/column invariants; it does not validate media-derived descriptor accuracy or candidate exclusion provenance.", ""])
    (ART / "ROUND9_PROTOCOL_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")
    print("Protocol audit passed: 5 disjoint splits; 241 unique test creators; A/B/C/D feature sets match manifest.")


if __name__ == "__main__":
    main()
