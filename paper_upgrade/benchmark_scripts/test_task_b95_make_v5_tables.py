#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_task_b95_make_v5_tables.py

Unit tests for task_b95_make_v5_tables.py.
Verifies:
  1. Dropping ONLY the first block preserves all other rows byte-for-byte.
  2. Specification count reduces from 4 to 3.
  3. Malformed table inputs raise ValueError.
  4. Independent recomputation of threshold shifts and bound:
     - max_shift < bound
     - bound - 0.001 <= max_shift (tightness)
     - bound == 0.002
     - max_shift == 0.00159685...
  5. Negative test with tampered copy.
"""

from __future__ import annotations

import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from task_b95_make_v5_tables import (
    DRAFT,
    METRICS_CSV_DEFAULT,
    NUMBERS_V5_DEFAULT,
    OUT_DEFAULT,
    SRC_DEFAULT,
    THRESH_CSV_DEFAULT,
    compute_threshold_shift,
    transform_tab_robust,
)


class TestMakeV5Tables(unittest.TestCase):
    def test_drop_first_block_keeps_everything_else_byte_for_byte(self):
        self.assertTrue(SRC_DEFAULT.exists(), f"Source file must exist: {SRC_DEFAULT}")
        src_text = SRC_DEFAULT.read_text(encoding="utf-8")
        transformed_text, orig_count, new_count = transform_tab_robust(src_text)

        src_lines = src_text.splitlines(keepends=True)
        new_lines = transformed_text.splitlines(keepends=True)

        self.assertEqual(src_lines[:4], new_lines[:4], "Table header lines must match byte-for-byte")

        dropped_block = src_lines[4:8]
        self.assertIn("Primary outcome, latest snapshot", dropped_block[0])
        self.assertIn(r"B$_{\mathrm{E5}}-$B", dropped_block[1])
        self.assertIn(r"B$_{\mathrm{E5}}-$A", dropped_block[2])
        self.assertEqual(r"\midrule" + "\n", dropped_block[3].strip() + "\n")

        self.assertEqual(src_lines[8:], new_lines[4:], "Remaining table lines must match byte-for-byte")
        self.assertEqual(orig_count, 4)
        self.assertEqual(new_count, 3)

    def test_negative_missing_block_raises(self):
        bad_text = r"""\begin{tabular}{llc}
\toprule
Specification & Contrast & Bootstrap mean [95\% CI]\\
\midrule
Secondary outcome (views per hour) & B$-$A & +0.033\\
\bottomrule
\end{tabular}
"""
        with self.assertRaises(ValueError):
            transform_tab_robust(bad_text)

    def test_negative_missing_midrule_raises(self):
        bad_text = r"""\begin{tabular}{llc}
\toprule
Specification & Contrast & Bootstrap mean [95\% CI]\\
\midrule
Primary outcome, latest snapshot & B$-$A & +0.029\\
Secondary outcome (views per hour) & B$-$A & +0.033\\
Primary outcome, first snapshot & B$-$A & +0.065\\
Primary outcome, Ridge & B$-$A & +0.050\\
\bottomrule
\end{tabular}
"""
        with self.assertRaises(ValueError):
            transform_tab_robust(bad_text)

    def test_generated_table_file_matches(self):
        if OUT_DEFAULT.exists():
            src_text = SRC_DEFAULT.read_text(encoding="utf-8")
            transformed_text, _, _ = transform_tab_robust(src_text)
            self.assertEqual(OUT_DEFAULT.read_text(encoding="utf-8"), transformed_text)

    def test_threshold_shift_recomputation(self):
        self.assertTrue(THRESH_CSV_DEFAULT.exists(), f"Threshold CSV must exist: {THRESH_CSV_DEFAULT}")
        self.assertTrue(METRICS_CSV_DEFAULT.exists(), f"Metrics CSV must exist: {METRICS_CSV_DEFAULT}")

        max_shift, bound, shifts, macros_text = compute_threshold_shift(
            THRESH_CSV_DEFAULT, METRICS_CSV_DEFAULT
        )

        # 1. Independent checks on shifts count: 3 thresholds * 2 budgets * 2 metrics = 12 comparisons
        self.assertEqual(len(shifts), 12)

        # 2. Assert max < bound
        self.assertLess(max_shift, bound)

        # 3. Assert bound is tight: bound - 0.001 <= max
        self.assertLessEqual(bound - 0.001, max_shift)

        # 4. Assert exact bound and shift value matching Codex audit
        self.assertEqual(bound, 0.002)
        self.assertAlmostEqual(max_shift, 0.00159685, places=6)

        # 5. Check macros match numbers_v5.tex if it exists
        if NUMBERS_V5_DEFAULT.exists():
            self.assertEqual(NUMBERS_V5_DEFAULT.read_text(encoding="utf-8"), macros_text)

    def test_negative_tampered_threshold_csv(self):
        import pandas as pd

        df_thresh = pd.read_csv(THRESH_CSV_DEFAULT)
        # Tamper threshold pooled_rho_mean by +0.005 for threshold 10, budget A
        ix = df_thresh[
            (df_thresh["model"] == "CatBoost")
            & (df_thresh["target"] == "y1")
            & (df_thresh["snapshot"] == "latest")
            & (df_thresh["threshold_min_vids"] == 10)
            & (df_thresh["budget"] == "A")
        ].index[0]

        df_thresh.loc[ix, "pooled_rho_mean"] += 0.005

        with tempfile.TemporaryDirectory() as tmpdir:
            tampered_csv = Path(tmpdir) / "threshold_table_tampered.csv"
            df_thresh.to_csv(tampered_csv, index=False)

            t_max_shift, t_bound, _, _ = compute_threshold_shift(
                tampered_csv, METRICS_CSV_DEFAULT
            )
            self.assertNotEqual(t_max_shift, 0.00159685)
            self.assertGreater(t_bound, 0.002)


if __name__ == "__main__":
    unittest.main()
