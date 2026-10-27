import itertools
import unittest
import numpy as np
import pandas as pd
from sklearn.metrics import ndcg_score
from task_b90_formula_checks import load_primary, OUT
from task_b91_random_baselines import random_expectations, random_simulation


class RandomReferenceTests(unittest.TestCase):
    def test_exhaustive_tied_labels_expectation_and_variance(self):
        y = np.array([0., 1., 1., 2., 2.])
        exact = random_expectations(y, q=.4)
        k = exact["k"]
        true_top = set(np.argsort(y)[-k:])
        samples = []
        for order in itertools.permutations(range(len(y))):
            prediction = np.zeros(len(y))
            prediction[list(order)] = np.arange(len(y), 0, -1)
            p = len(set(np.argsort(prediction)[-k:]) & true_top)/k
            n = ndcg_score((y-y.min())[None, :], prediction[None, :], k=k)
            samples.append([p, n])
        samples = np.asarray(samples)
        np.testing.assert_allclose(samples.mean(axis=0), [exact["precision"], exact["ndcg"]], atol=1e-12)
        np.testing.assert_allclose(samples.var(axis=0), [exact["precision_variance"], exact["ndcg_variance"]], atol=1e-12)

    def test_constant_target_and_prediction_conventions(self):
        result = random_expectations([4, 4, 4], q=.1)
        self.assertEqual(result["k"], 1)
        self.assertEqual(result["ndcg"], 0)
        self.assertEqual(result["ndcg_variance"], 0)
        y = np.array([0., 1., 2., 4.])
        expected = random_expectations(y, q=.5)
        actual = ndcg_score(y[None, :], np.zeros((1, 4)), k=2)
        self.assertAlmostEqual(actual, expected["ndcg"])
        with self.assertRaises(ValueError):
            random_expectations([1, 2], q=1.1)

    def test_ceiling_and_monotone_positive_affine_gain_invariance(self):
        y = np.arange(11.)
        a, b = random_expectations(y), random_expectations(3*y+7)
        self.assertEqual(a["k"], 2)
        self.assertEqual(a["precision"], 2/11)
        self.assertAlmostEqual(a["ndcg"], b["ndcg"])

    def test_seeded_simulation_repeats(self):
        a = random_simulation([0, 1, 2, 4], draws=200, seed=4)
        b = random_simulation([0, 1, 2, 4], draws=200, seed=4)
        np.testing.assert_array_equal(a, b)

    def test_saved_data_formula_and_simulation(self):
        saved = pd.read_csv(OUT/"random_by_seed.csv").set_index("seed")
        for seed, frame in load_primary().groupby("seed"):
            exact = random_expectations(frame.y_true)
            row = saved.loc[seed]
            for key, value in exact.items():
                self.assertAlmostEqual(value, row[key], places=12)
            for metric in ["precision", "ndcg"]:
                self.assertLess(abs(row["mc_z_"+metric]), 5)
        summary = pd.read_csv(OUT/"random_summary.csv").set_index("metric")
        for metric in ["precision", "ndcg"]:
            self.assertAlmostEqual(summary.loc[metric, "expectation"], saved[metric].mean(), places=12)


if __name__ == "__main__":
    unittest.main()
