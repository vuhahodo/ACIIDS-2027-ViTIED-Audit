import unittest
import numpy as np
import pandas as pd
from task_b90_formula_checks import (ART, OUT, load_primary, pooled_contrast, seed_contrast,
                                    creator_draws, percentile_interval, rank_components, duration_components)


class FormulaTests(unittest.TestCase):
    def test_known_rank_partition(self):
        result = rank_components([1, 3, 2, 4], [1, 2, 3, 4], ["a", "a", "b", "b"])
        self.assertAlmostEqual(result["rho"], .8)
        self.assertAlmostEqual(result["between_component"], .4)
        self.assertAlmostEqual(result["within_component"], .4)
        self.assertAlmostEqual(result["eta_y"], .2)
        self.assertAlmostEqual(result["eta_pred"], .8)

    def test_creator_constant_bound_and_ties(self):
        result = rank_components([1, 1, 4, 6], [2, 2, 9, 9], ["a", "a", "b", "b"])
        self.assertAlmostEqual(result["within_component"], 0)
        self.assertLessEqual(abs(result["rho"]), np.sqrt(result["eta_y"])+1e-12)
        with self.assertRaises(ValueError):
            rank_components([1, 2, 3], [0, 0, 0], ["a", "b", "c"])

    def test_interval_known_quantiles(self):
        np.testing.assert_allclose(percentile_interval(np.arange(100)), [2.475, 96.525])
        np.testing.assert_allclose(percentile_interval(np.arange(100), family_size=2), [1.2375, 97.7625])
        with self.assertRaises(ValueError):
            percentile_interval([1, np.nan])

    def test_paired_draws_identical_predictions(self):
        frame = pd.DataFrame({"user_name": ["a"]*3+["b"]*3, "y_true": [1, 2, 4, 3, 5, 6]})
        for b in ["A", "B", "B_E5"]:
            frame["pred_CatBoost_"+b] = [1, 4, 3, 6, 5, 2]
        result = creator_draws(frame, n_boot=20)
        np.testing.assert_allclose(result, 0)

    def test_saved_estimands_and_bootstrap_intervals(self):
        rows = load_primary()
        reference = pd.read_csv(ART/"inference_audit/contrast_estimands.csv")
        actual = pd.read_csv(OUT/"estimands.csv")
        for cand, base in [("B", "A"), ("B_E5", "B")]:
            key = cand+"_minus_"+base
            r = reference[(reference.model == "CatBoost") & (reference.snapshot == "latest") &
                          (reference.target == "y1") & (reference.contrast == key)].iloc[0]
            a = actual[actual.contrast == key].iloc[0]
            self.assertAlmostEqual(pooled_contrast(rows, "pred_CatBoost_"+cand, "pred_CatBoost_"+base), r.unresampled_pooled_delta, places=12)
            self.assertAlmostEqual(seed_contrast(rows, "pred_CatBoost_"+cand, "pred_CatBoost_"+base), r.diff_seed_means, places=12)
            for x, y in [("original", "unresampled_pooled_delta"), ("bootstrap_mean", "boot_mean_delta"),
                         ("ci_lower", "ci_95_lower"), ("ci_upper", "ci_95_upper"),
                         ("adjusted_lower", "bonf_ci_lower"), ("adjusted_upper", "bonf_ci_upper")]:
                self.assertAlmostEqual(a[x], r[y], places=12)

    def test_saved_rank_decomposition(self):
        ranks = pd.read_csv(OUT/"rank_components.csv")
        np.testing.assert_allclose(ranks.rho, ranks.between_component+ranks.within_component, atol=1e-12, rtol=0)
        self.assertTrue((ranks.between_component.abs() <= ranks.between_bound+1e-12).all())
        rows = load_primary()
        for budget in ["A", "B", "B_E5"]:
            actual = rank_components(rows.y_true, rows["pred_CatBoost_"+budget], rows.user_name)
            ref = ranks[(ranks.evaluation == "pooled") & (ranks.budget == budget)].iloc[0]
            for key, value in actual.items():
                self.assertAlmostEqual(value, ref[key], places=12)

    def test_duration_saved_identity_and_marginal_intervals(self):
        x2 = pd.read_csv(ART/"standard_ab_v2/x2_contrasts.csv")
        e3 = pd.read_csv(ART/"standard_ab_v2/e3_duration.csv")
        table = duration_components(x2, e3)
        pd.testing.assert_frame_equal(table, pd.read_csv(OUT/"duration_components.csv"), check_exact=False, atol=1e-14)
        for _, g in table.groupby("budget"):
            g = g.set_index("part")
            self.assertAlmostEqual(g.loc["indicator", "bootstrap_mean"]+g.loc["value", "bootstrap_mean"], g.loc["total", "bootstrap_mean"], places=12)
            self.assertTrue((g.ci_lower <= g.ci_upper).all())
        # The identity is algebraic for any common score functional, not a causal partition.
        drop, indicator, full = .1, .4, .35
        self.assertAlmostEqual(full-drop, (indicator-drop)+(full-indicator))
        self.assertGreater((indicator-drop)/(full-drop), 1)


if __name__ == "__main__":
    unittest.main()
