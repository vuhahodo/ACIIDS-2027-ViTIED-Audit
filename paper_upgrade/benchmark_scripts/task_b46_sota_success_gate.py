#!/usr/bin/env python3
"""Apply the user's simultaneous-gain gate to paired bootstrap tables."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
REQUIRED = ("pooled_spearman", "creator_centered_spearman",
            "ndcg_top10pct", "precision_top10pct")
CI_REQUIRED = ("creator_centered_spearman", "ndcg_top10pct",
               "precision_top10pct")


def audit_table(path: Path) -> list[dict]:
    table = pd.read_csv(path)
    rows = []
    for (proposed, baseline), frame in table.groupby(["proposed", "baseline"]):
        frame = frame.set_index("metric")
        missing = set(REQUIRED) - set(frame.index)
        if missing:
            raise ValueError(f"Missing metrics in {path}: {sorted(missing)}")
        point_positive = bool(frame.loc[list(REQUIRED), "estimate"].gt(0).all())
        ci_nonnegative = bool(frame.loc[list(CI_REQUIRED), "ci95_low"].ge(0).all())
        rows.append({"table": path.name, "proposed": proposed, "baseline": baseline,
                     "all_point_deltas_positive": point_positive,
                     "required_95ci_lower_bounds_nonnegative": ci_nonnegative,
                     "simultaneous_gate_pass": point_positive and ci_nonnegative,
                     "lower_bounds": {metric: float(frame.loc[metric, "ci95_low"])
                                      for metric in REQUIRED}})
    return rows


def main() -> None:
    paths = [OUT / "text_pilot_author_bootstrap.csv",
             OUT / "multimodal_author_bootstrap.csv",
             OUT / "full_multimodal_author_bootstrap.csv"]
    results = [row for path in paths if path.exists() for row in audit_table(path)]
    report = {"definition": "All four point deltas >0; within-creator rho, NDCG@Top-10%, and P@Top-10% paired creator-bootstrap 95% CI lower bounds >=0.",
              "exploratory_only": True,
              "cross_dataset_media_transfer_verified": False,
              "contrasts": results,
              "any_simultaneous_pass": any(x["simultaneous_gate_pass"] for x in results)}
    (OUT / "simultaneous_success_gate.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"contrasts": len(results), "any_simultaneous_pass": report["any_simultaneous_pass"]}, indent=2))


if __name__ == "__main__":
    main()
