#!/usr/bin/env python3
"""
test_macro_within_creator.py — Unit tests for macro within-creator metrics.
"""

import unittest
import numpy as np
import pandas as pd
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from macro_within_creator import compute_all_pairs_accuracy, evaluate_macro_within_creator


class TestMacroWithinCreator(unittest.TestCase):
    def test_all_pairs_accuracy_toy_cases(self):
        # Perfect concordance
        y = np.array([1, 2, 3, 4, 5])
        p = np.array([10, 20, 30, 40, 50])
        self.assertAlmostEqual(compute_all_pairs_accuracy(y, p), 1.0)

        # Perfect discordance
        p_rev = np.array([50, 40, 30, 20, 10])
        self.assertAlmostEqual(compute_all_pairs_accuracy(y, p_rev), 0.0)

        # Tied prediction: 10 pairs total, all tied predictions -> score 0.5
        p_tied = np.array([5, 5, 5, 5, 5])
        self.assertAlmostEqual(compute_all_pairs_accuracy(y, p_tied), 0.5)

        # 3 points: y = [1, 2, 3], p = [1, 3, 2]
        # pairs: (1,2) -> dy=1, dp=2 (>0, +1)
        # (1,3) -> dy=2, dp=1 (>0, +1)
        # (2,3) -> dy=1, dp=-1 (<0, +0)
        # score = 2 / 3
        self.assertAlmostEqual(compute_all_pairs_accuracy(np.array([1, 2, 3]), np.array([1, 3, 2])), 2.0 / 3.0)

    def test_eligibility_and_paired_drop(self):
        # Creator c1 has 4 posts (ineligible, < 5)
        # Creator c2 has 5 posts, nonconstant y, nonconstant p_a and p_b
        # Creator c3 has 5 posts, but p_b is constant -> dropped from BOTH in paired
        rows = []
        # c1 (4 posts)
        for i in range(4):
            rows.append({"seed": 42, "creator": "c1", "y_true": float(i), "pred_a": float(i), "pred_b": float(i)})
        # c2 (5 posts) - perfect correlation for a (rho=1.0), reverse for b (rho=-1.0)
        for i in range(5):
            rows.append({"seed": 42, "creator": "c2", "y_true": float(i), "pred_a": float(i), "pred_b": float(4 - i)})
        # c3 (5 posts) - constant pred_b
        for i in range(5):
            rows.append({"seed": 42, "creator": "c3", "y_true": float(i), "pred_a": float(i), "pred_b": 1.0})

        df = pd.DataFrame(rows)
        res = evaluate_macro_within_creator(
            df, pred_col_a="pred_a", pred_col_b="pred_b", n_boot=50, seeds=[42]
        )

        # Only c2 should be eligible in paired evaluation
        self.assertEqual(res["df_seed_metrics"].iloc[0]["n_eligible_creators"], 1)
        self.assertEqual(res["df_seed_metrics"].iloc[0]["n_eligible_posts"], 5)
        self.assertAlmostEqual(res["df_seed_metrics"].iloc[0]["macro_rho_a"], 1.0)
        self.assertAlmostEqual(res["df_seed_metrics"].iloc[0]["macro_rho_b"], -1.0)
        self.assertAlmostEqual(res["df_seed_metrics"].iloc[0]["diff_rho"], 2.0)
        self.assertAlmostEqual(res["point_estimate"], 2.0)


if __name__ == "__main__":
    unittest.main()
