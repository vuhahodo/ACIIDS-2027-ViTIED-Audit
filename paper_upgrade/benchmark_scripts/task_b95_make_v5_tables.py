#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
task_b95_make_v5_tables.py

Task G8 / G9-1:
  - Generate tables_v5/tab_robust.tex from tables_v2/tab_robust.tex
    by dropping ONLY the first block ("Primary outcome, latest snapshot" rows
    and following midrule), keeping everything else byte-for-byte identical.
  - Compute true maximum shift over sets A and B (pooled and centered rho)
    across thresholds 2, 5, 10 vs unrestricted baseline CatBoost means,
    and generate numbers_v5.tex with \\vThreshMaxShift and \\vThreshMaxBound.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "aciids_lncs_draft"
SRC_DEFAULT = DRAFT / "tables_v2" / "tab_robust.tex"
OUT_DEFAULT = DRAFT / "tables_v5" / "tab_robust.tex"
NUMBERS_V5_DEFAULT = DRAFT / "numbers_v5.tex"

THRESH_CSV_DEFAULT = ROOT / "artifacts" / "inference_audit" / "threshold_table.csv"
METRICS_CSV_DEFAULT = ROOT / "artifacts" / "standard_ab_v2" / "e2_seed_metrics.csv"


def transform_tab_robust(text: str) -> tuple[str, int, int]:
    """
    Drop the first specification block ('Primary outcome, latest snapshot' rows
    and the following \\midrule) from tab_robust.tex.

    Returns:
        transformed_text: The transformed LaTeX table.
        orig_spec_count: Count of specifications in input.
        new_spec_count: Count of specifications in output.
    """
    lines = text.splitlines(keepends=True)

    spec_markers = [
        "Primary outcome, latest snapshot",
        "Secondary outcome (views per hour)",
        "Primary outcome, first snapshot",
        "Primary outcome, Ridge",
    ]
    orig_specs = [s for s in spec_markers if any(s in line for line in lines)]
    orig_spec_count = len(orig_specs)
    if orig_spec_count != 4:
        raise ValueError(f"Expected 4 specifications in source table, found {orig_spec_count}")

    start_idx = None
    for idx, line in enumerate(lines):
        if "Primary outcome, latest snapshot" in line:
            start_idx = idx
            break

    if start_idx is None:
        raise ValueError("Could not find 'Primary outcome, latest snapshot' in table")

    end_idx = None
    for idx in range(start_idx, len(lines)):
        if r"\midrule" in lines[idx]:
            end_idx = idx + 1
            break

    if end_idx is None:
        raise ValueError("Could not find midrule following the first block")

    dropped_chunk = lines[start_idx:end_idx]
    if len(dropped_chunk) != 4:
        raise ValueError(f"Expected 4 lines in first block to drop (3 data rows + 1 midrule), got {len(dropped_chunk)}")
    if r"\midrule" not in dropped_chunk[-1]:
        raise ValueError("Last line of dropped block must be \\midrule")

    new_lines = lines[:start_idx] + lines[end_idx:]
    transformed_text = "".join(new_lines)

    new_specs = [s for s in spec_markers if any(s in line for line in new_lines)]
    new_spec_count = len(new_specs)
    if new_spec_count != 3:
        raise ValueError(f"Expected exactly 3 specifications after drop, found {new_spec_count}")

    orig_remaining = lines[end_idx:]
    new_remaining = new_lines[start_idx:]
    if orig_remaining != new_remaining:
        raise ValueError("Remaining lines after first block were modified; must be byte-for-byte identical")

    return transformed_text, orig_spec_count, new_spec_count


def compute_threshold_shift(
    thresh_csv: Path, metrics_csv: Path
) -> tuple[float, float, list[dict], str]:
    """
    Compute maximum absolute shift over sets A and B, pooled and centered rho,
    thresholds 2, 5, 10, vs unrestricted five-seed CatBoost means.
    """
    df_thresh = pd.read_csv(thresh_csv)
    t_filt = df_thresh[
        (df_thresh["model"] == "CatBoost")
        & (df_thresh["target"] == "y1")
        & (df_thresh["snapshot"] == "latest")
        & (df_thresh["threshold_min_vids"].isin([2, 5, 10]))
        & (df_thresh["budget"].isin(["A", "B"]))
    ]

    df_metrics = pd.read_csv(metrics_csv)
    cb = df_metrics[
        (df_metrics["model"] == "CatBoost")
        & (df_metrics["target"] == "y1")
        & (df_metrics["snapshot"] == "latest")
        & (df_metrics["budget"].isin(["A", "B"]))
    ]
    base = cb.groupby("budget")[["pooled_rho", "centered_rho"]].mean()

    shifts = []
    for _, r in t_filt.iterrows():
        b = r["budget"]
        t = int(r["threshold_min_vids"])
        p_shift = abs(float(r["pooled_rho_mean"]) - float(base.loc[b, "pooled_rho"]))
        c_shift = abs(float(r["centered_rho_mean"]) - float(base.loc[b, "centered_rho"]))
        shifts.append({
            "budget": b,
            "threshold": t,
            "metric": "pooled_rho",
            "thresh_mean": float(r["pooled_rho_mean"]),
            "base_mean": float(base.loc[b, "pooled_rho"]),
            "shift": p_shift,
        })
        shifts.append({
            "budget": b,
            "threshold": t,
            "metric": "centered_rho",
            "thresh_mean": float(r["centered_rho_mean"]),
            "base_mean": float(base.loc[b, "centered_rho"]),
            "shift": c_shift,
        })

    max_shift = max(s["shift"] for s in shifts)
    # Round UP to next 0.001
    bound = math.ceil(max_shift * 1000.0) / 1000.0

    macros_text = (
        "% Generated by task_b95_make_v5_tables.py; do not hand edit.\n"
        f"\\newcommand{{\\vThreshMaxShift}}{{{max_shift:.4f}}}\n"
        f"\\newcommand{{\\vThreshMaxBound}}{{{bound:.3f}}}\n"
    )

    return max_shift, bound, shifts, macros_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate tables_v5/tab_robust.tex and numbers_v5.tex")
    parser.add_argument("--src", type=Path, default=SRC_DEFAULT, help="Source tab_robust.tex path")
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT, help="Output tab_robust.tex path")
    parser.add_argument("--numbers-out", type=Path, default=NUMBERS_V5_DEFAULT, help="Output numbers_v5.tex path")
    parser.add_argument("--thresh-csv", type=Path, default=THRESH_CSV_DEFAULT, help="Path to threshold_table.csv")
    parser.add_argument("--metrics-csv", type=Path, default=METRICS_CSV_DEFAULT, help="Path to e2_seed_metrics.csv")
    parser.add_argument("--check", action="store_true", help="Check without writing (or verify existing matches)")
    args = parser.parse_args()

    if not args.src.exists():
        print(f"ERROR: Source file does not exist: {args.src}", file=sys.stderr)
        return 1

    src_text = args.src.read_text(encoding="utf-8")
    transformed_text, orig_spec_count, new_spec_count = transform_tab_robust(src_text)
    print(f"Source specs: {orig_spec_count}, New specs: {new_spec_count}")

    if not args.thresh_csv.exists() or not args.metrics_csv.exists():
        print(f"ERROR: Missing threshold or metrics CSV files", file=sys.stderr)
        return 1

    max_shift, bound, shifts, macros_text = compute_threshold_shift(args.thresh_csv, args.metrics_csv)
    print(f"Computed threshold max shift: {max_shift:.8f}, bound: {bound:.3f}")

    if args.check:
        if not args.out.exists():
            print(f"ERROR: --check specified but output table does not exist: {args.out}", file=sys.stderr)
            return 1
        current_out = args.out.read_text(encoding="utf-8")
        if current_out != transformed_text:
            print("ERROR: Output table does not match transformed source byte-for-byte", file=sys.stderr)
            return 1
        if not args.numbers_out.exists():
            print(f"ERROR: --check specified but numbers_v5 does not exist: {args.numbers_out}", file=sys.stderr)
            return 1
        current_numbers = args.numbers_out.read_text(encoding="utf-8")
        if current_numbers != macros_text:
            print("ERROR: Output numbers_v5 does not match generated macros", file=sys.stderr)
            return 1
        print("OK: Output table and numbers_v5 match expected byte-for-byte")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(transformed_text, encoding="utf-8")
    print(f"Wrote transformed table to: {args.out}")

    args.numbers_out.parent.mkdir(parents=True, exist_ok=True)
    args.numbers_out.write_text(macros_text, encoding="utf-8")
    print(f"Wrote macros to: {args.numbers_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
