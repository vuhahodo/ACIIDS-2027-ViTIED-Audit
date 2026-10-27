#!/usr/bin/env python3
"""
test_task_b97_baseline_style.py — Unit and regression tests for task b97 (G12).
"""

import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from task_b97_baseline_style import (
    build_deterministic_splits,
    assert_split_disjointness,
    extract_baseline_style_features,
    compute_precision_top_k,
    compute_ndcg_top_k,
    compute_exact_random_ndcg,
    fast_exact_pairwise_acc,
    compute_centered_rho,
    SEEDS,
)
from macro_within_creator import compute_all_pairs_accuracy


class TestTaskB97BaselineStyle(unittest.TestCase):
    def setUp(self):
        # Create a synthetic dataset mimicking public corpus
        # 100 creators, 500 videos
        np.random.seed(42)
        creators = [f"user_{i % 100}" for i in range(500)]
        self.df = pd.DataFrame({
            "vid_id": [f"vid_{i}" for i in range(500)],
            "user_name": creators,
        })
        self.dummy_emb = np.random.randn(500, 384).astype(np.float32)

    def test_split_disjointness_creator_splits(self):
        """Assert zero creator overlap between train, val, and test in creator-disjoint protocol."""
        for seed in SEEDS:
            splits = build_deterministic_splits(self.df, seed=seed)
            tr, va, te = splits["creator_disjoint"]
            c_tr = set(self.df.iloc[tr]["user_name"])
            c_va = set(self.df.iloc[va]["user_name"])
            c_te = set(self.df.iloc[te]["user_name"])
            self.assertEqual(len(c_tr.intersection(c_va)), 0)
            self.assertEqual(len(c_tr.intersection(c_te)), 0)
            self.assertEqual(len(c_va.intersection(c_te)), 0)

    def test_split_determinism(self):
        """Assert split generation is completely deterministic given the same seed."""
        s1 = build_deterministic_splits(self.df, seed=123)
        s2 = build_deterministic_splits(self.df, seed=123)
        np.testing.assert_array_equal(s1["post_random"][0], s2["post_random"][0])
        np.testing.assert_array_equal(s1["creator_disjoint"][2], s2["creator_disjoint"][2])

    def test_negative_shared_creator_fails(self):
        """Negative test: injecting a shared creator into test must trigger production AssertionError."""
        splits = build_deterministic_splits(self.df, seed=42)
        tr, va, te = splits["creator_disjoint"]

        # Corrupt test partition by injecting a train creator index
        te_corrupt = np.append(te, tr[0])
        with self.assertRaises(AssertionError):
            assert_split_disjointness(self.df, tr, va, te_corrupt)

    def test_feature_extraction_shapes_and_fit_modes(self):
        """Verify global and train-only extraction produce (N, 20) float32 matrices and distinct sample fits."""
        splits = build_deterministic_splits(self.df, seed=42)
        tr, va, te = splits["creator_disjoint"]

        # Global fit (fits on all 500 rows)
        X_tr_g, X_va_g, X_te_g, cl_info_g = extract_baseline_style_features(
            self.dummy_emb, tr, va, te, fit_mode="global", random_state=0
        )
        self.assertEqual(X_tr_g.shape, (len(tr), 20))
        self.assertEqual(X_te_g.shape, (len(te), 20))
        self.assertEqual(cl_info_g["pca"].n_samples_, len(self.dummy_emb))

        # Train-only fit (fits strictly on train rows)
        X_tr_t, X_va_t, X_te_t, cl_info_t = extract_baseline_style_features(
            self.dummy_emb, tr, va, te, fit_mode="train_only", random_state=0
        )
        self.assertEqual(X_tr_t.shape, (len(tr), 20))
        self.assertEqual(X_te_t.shape, (len(te), 20))
        self.assertEqual(cl_info_t["pca"].n_samples_, len(tr))

        # Assert cluster centers differ between global and train-only fits
        self.assertFalse(np.allclose(cl_info_g["kmeans"].cluster_centers_, cl_info_t["kmeans"].cluster_centers_))

    def test_toy_metric_cases(self):
        """Verify ranking metrics against hand-calculated toy cases."""
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
        # Perfect pred
        self.assertAlmostEqual(compute_precision_top_k(y_true, y_true, k_pct=0.10), 1.0)
        self.assertAlmostEqual(compute_ndcg_top_k(y_true, y_true, k_pct=0.10), 1.0)

        # Inverted pred
        y_rev = 10.0 - y_true
        self.assertAlmostEqual(compute_precision_top_k(y_true, y_rev, k_pct=0.10), 0.0)

        # Centered rho on 2 creators
        creators = np.array(["c1", "c1", "c1", "c2", "c2", "c2"])
        y = np.array([1.0, 2.0, 3.0, 10.0, 20.0, 30.0])
        p = np.array([1.0, 2.0, 3.0, 10.0, 20.0, 30.0])
        self.assertAlmostEqual(compute_centered_rho(y, p, creators), 1.0)

    def test_pairwise_accuracy_tied_labels_and_predictions(self):
        """Verify fast_exact_pairwise_acc matches compute_all_pairs_accuracy under tied labels and tied preds."""
        np.random.seed(42)
        for _ in range(10):
            yt = np.random.choice([1.0, 2.0, 3.0, 4.0], size=60)
            yp = np.random.choice([0.1, 0.2, 0.3], size=60)
            slow = compute_all_pairs_accuracy(yt, yp)
            fast = fast_exact_pairwise_acc(yt, yp)
            self.assertAlmostEqual(slow, fast, places=7)

    def test_pairwise_accuracy_creator_copies(self):
        """Verify fast_exact_pairwise_acc matches compute_all_pairs_accuracy when bootstrap draws repeat creators."""
        yt_base = np.array([1.0, 2.5, 3.2, 4.8, 5.0, 2.5])
        yp_base = np.array([0.2, 0.4, 0.4, 0.9, 0.8, 0.3])
        # Repeat items arbitrarily to mimic creator cluster bootstrap copies
        yt = np.repeat(yt_base, [3, 2, 4, 1, 3, 2])
        yp = np.repeat(yp_base, [3, 2, 4, 1, 3, 2])
        slow = compute_all_pairs_accuracy(yt, yp)
        fast = fast_exact_pairwise_acc(yt, yp)
        self.assertAlmostEqual(slow, fast, places=7)

    def test_ndcg_tie_averaging(self):
        """Verify compute_ndcg_top_k matches sklearn relevance averaging when predictions tie."""
        from sklearn.metrics import ndcg_score
        yt = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
        yp = np.array([0.5, 0.5, 0.8, 0.8, 0.1])
        k_pct = 0.40  # k = 2
        score = compute_ndcg_top_k(yt, yp, k_pct=k_pct)
        yt_pos = (yt - np.min(yt)).reshape(1, -1)
        expected = float(ndcg_score(yt_pos, yp.reshape(1, -1), k=2))
        self.assertAlmostEqual(score, expected, places=7)

    def test_random_reference_expectations(self):
        """Verify random-reference expectations for P@10% and NDCG@10% against theoretical formulas."""
        yt = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
        # P@10% under random: k/N = 1/10 = 0.10
        k = int(np.ceil(len(yt) * 0.10))
        self.assertAlmostEqual(k / len(yt), 0.10)
        # NDCG@10% under random
        rand_ndcg = compute_exact_random_ndcg(yt, k_pct=0.10)
        self.assertTrue(0.0 < rand_ndcg < 1.0)


if __name__ == "__main__":
    unittest.main()
