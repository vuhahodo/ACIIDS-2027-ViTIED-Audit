#!/usr/bin/env python3
"""
compute_g11_macro.py — Compute macro within-creator metrics for task G11.
Reads paper_upgrade/artifacts/transcript_extension/row_predictions.csv
Outputs paper_upgrade/artifacts/transcript_extension/macro_within_creator.csv
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "paper_upgrade" / "benchmark_scripts"))

from macro_within_creator import evaluate_macro_within_creator

ROW_PREDS = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension" / "row_predictions.csv"
OUT_CSV = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension" / "macro_within_creator.csv"

def main():
    assert ROW_PREDS.exists(), f"Missing {ROW_PREDS}"
    df = pd.read_csv(ROW_PREDS)
    print(f"Loaded {len(df)} rows from {ROW_PREDS}")

    arms = ["A", "B", "B_E5", "A+M", "B_E5+M", "M"]
    contrasts = [
        ("A+M minus A", "pred_A+M", "pred_A", "primary"),
        ("B_E5+M minus B_E5", "pred_B_E5+M", "pred_B_E5", "primary"),
        ("B_E5 minus B", "pred_B_E5", "pred_B", "secondary"),
        ("B minus A", "pred_B", "pred_A", "secondary"),
    ]

    out_rows = []

    # Individual arms
    for arm in arms:
        pred_col = f"pred_{arm}"
        res = evaluate_macro_within_creator(
            df,
            pred_col_a=pred_col,
            pred_col_b=None,
            n_boot=2000,
            bonferroni_family_size=2,
        )
        out_rows.append({
            "contrast_or_arm": arm,
            "type": "arm_level",
            "point_estimate": res["point_estimate"],
            "boot_mean": res["boot_mean"],
            "boot_se": res["boot_se"],
            "ci_95_low": res["ci_95_low"],
            "ci_95_high": res["ci_95_high"],
            "bonferroni_low": np.nan,
            "bonferroni_high": np.nan,
            "mean_eligible_creators": res["mean_eligible_creators"],
            "mean_eligible_posts": res["mean_eligible_posts"],
            "secondary_tau": res["secondary_tau"],
            "secondary_all_pairs_acc": res["secondary_all_pairs_acc"],
            "note": f"Single arm macro mean within creator (>=5 posts)",
        })

    # Contrasts
    for c_name, col_a, col_b, c_type in contrasts:
        res = evaluate_macro_within_creator(
            df,
            pred_col_a=col_a,
            pred_col_b=col_b,
            n_boot=2000,
            bonferroni_family_size=2 if c_type == "primary" else 1,
        )
        out_rows.append({
            "contrast_or_arm": c_name,
            "type": c_type,
            "point_estimate": res["point_estimate"],
            "boot_mean": res["boot_mean"],
            "boot_se": res["boot_se"],
            "ci_95_low": res["ci_95_low"],
            "ci_95_high": res["ci_95_high"],
            "bonferroni_low": res["bonferroni_low"] if c_type == "primary" else np.nan,
            "bonferroni_high": res["bonferroni_high"] if c_type == "primary" else np.nan,
            "mean_eligible_creators": res["mean_eligible_creators"],
            "mean_eligible_posts": res["mean_eligible_posts"],
            "secondary_tau": res["secondary_tau"],
            "secondary_all_pairs_acc": res["secondary_all_pairs_acc"],
            "note": f"Paired macro within-creator contrast ({c_type} family)",
        })

    df_out = pd.DataFrame(out_rows)
    df_out.to_csv(OUT_CSV, index=False)
    print("\n=== MACRO WITHIN-CREATOR RESULTS (G11) ===")
    print(df_out.to_string())

if __name__ == "__main__":
    main()
