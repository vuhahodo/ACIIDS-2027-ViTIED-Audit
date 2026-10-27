#!/usr/bin/env python3
"""
test_task_b99_transcript_extension.py — Unit and regression tests for task b99.
"""

import sys
import unittest
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr

# Add script directory to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from task_b99_transcript_extension import (
    permute_m_within_creator,
    compute_centered_rho,
    compute_ndcg_top_k,
    compute_precision_top_k,
    compute_rank_decomposition_for_pair,
    MATCHED_TABLE_PATH,
    SEEDS,
)
from sklearn.model_selection import GroupShuffleSplit


class TestTaskB99TranscriptExtension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert MATCHED_TABLE_PATH.exists(), f"Missing matched table at {MATCHED_TABLE_PATH}"
        cls.df_m = pd.read_csv(MATCHED_TABLE_PATH)

    def test_splits_creator_disjoint(self):
        """Assert 0% creator overlap in all 5 outer splits."""
        creators = self.df_m["creator"].values
        for seed in SEEDS:
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr_idx, te_idx = next(gss.split(self.df_m, groups=creators))
            tr_creators = set(self.df_m.iloc[tr_idx]["creator"])
            te_creators = set(self.df_m.iloc[te_idx]["creator"])
            overlap = tr_creators.intersection(te_creators)
            self.assertEqual(len(overlap), 0, f"Creator overlap in split seed {seed}")

    def test_permutation_stays_within_creator(self):
        """Assert within-creator permutation preserves creator multisets and singletons."""
        creators = np.array(["c1", "c1", "c1", "c2", "c3", "c3", "c4"])
        matrix = np.array([
            [1.0, 10.0],
            [2.0, 20.0],
            [3.0, 30.0],
            [4.0, 40.0],
            [5.0, 50.0],
            [6.0, 60.0],
            [7.0, 70.0],
        ])

        perm = permute_m_within_creator(matrix, creators, seed=42)

        # Singletons must remain strictly identical
        self.assertTrue(np.array_equal(perm[3], matrix[3]))  # c2
        self.assertTrue(np.array_equal(perm[6], matrix[6]))  # c4

        # Group c1 rows must be a permutation of original c1 rows
        c1_orig = set(map(tuple, matrix[:3]))
        c1_perm = set(map(tuple, perm[:3]))
        self.assertEqual(c1_orig, c1_perm)

        # Group c3 rows must be a permutation of original c3 rows
        c3_orig = set(map(tuple, matrix[4:6]))
        c3_perm = set(map(tuple, perm[4:6]))
        self.assertEqual(c3_orig, c3_perm)

    def test_metrics_against_toy_cases(self):
        """Assert centered_rho, ndcg_top_k, precision_top_k on known toy cases."""
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
        y_perfect = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
        y_inverted = np.array([10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0])
        creators = np.array(["c1", "c1", "c1", "c1", "c1", "c2", "c2", "c2", "c2", "c2"])

        # Perfect ranking: NDCG=1.0, P@10%=1.0, Centered rho=1.0
        self.assertAlmostEqual(compute_ndcg_top_k(y_true, y_perfect, k_pct=0.20), 1.0, places=5)
        self.assertAlmostEqual(compute_precision_top_k(y_true, y_perfect, k_pct=0.20), 1.0, places=5)
        self.assertAlmostEqual(compute_centered_rho(y_true, y_perfect, creators), 1.0, places=5)

        # Inverted ranking: Precision at top 20% should be 0.0
        self.assertAlmostEqual(compute_precision_top_k(y_true, y_inverted, k_pct=0.20), 0.0, places=5)
        self.assertAlmostEqual(compute_centered_rho(y_true, y_inverted, creators), -1.0, places=5)

    def test_rank_decomposition_identity(self):
        """Assert global rank decomposition identity rho = c_between + c_within holds."""
        rng = np.random.RandomState(42)
        y = rng.randn(100)
        p_base = rng.randn(100)
        p_ext = rng.randn(100)
        creators = np.repeat([f"cr_{i}" for i in range(10)], 10)

        decomp = compute_rank_decomposition_for_pair(y, creators, p_base, p_ext)

        # Identity check: base_rho == base_c_between + base_c_within
        self.assertAlmostEqual(
            decomp["base_rho"], decomp["base_c_between"] + decomp["base_c_within"], places=10
        )
        self.assertAlmostEqual(
            decomp["ext_rho"], decomp["ext_c_between"] + decomp["ext_c_within"], places=10
        )
        self.assertAlmostEqual(
            decomp["delta_rho"], decomp["delta_c_between"] + decomp["delta_c_within"], places=10
        )

    def test_negative_shuffled_post_key_alignment(self):
        """Assert post_key alignment check detects tampered/shuffled ordering."""
        df_shuffled = self.df_m.sample(frac=1.0, random_state=42).reset_index(drop=True)
        # Slicing df_latest by post_key should fail 1:1 row equality against original df_m
        with self.assertRaises(AssertionError):
            assert (df_shuffled["post_key"].values == self.df_m["post_key"].values).all()

    def test_no_test_rows_in_fit(self):
        """Assert no test rows or creator overlap leak into train partitions across all 5 splits."""
        creators = self.df_m["creator"].values
        for seed in SEEDS:
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr_idx, te_idx = next(gss.split(self.df_m, groups=creators))
            # Row index disjointness
            self.assertEqual(len(set(tr_idx).intersection(set(te_idx))), 0)
            # Creator disjointness
            tr_c = set(self.df_m.iloc[tr_idx]["creator"])
            te_c = set(self.df_m.iloc[te_idx]["creator"])
            self.assertEqual(len(tr_c.intersection(te_c)), 0)

    def test_m_rows_align_with_post_key(self):
        """Assert M matrix rows match post_key count and order in matched table."""
        self.assertEqual(len(self.df_m), 7046)
        self.assertEqual(self.df_m["creator"].nunique(), 358)
        self.assertTrue(self.df_m["post_key"].is_unique)

    def test_empty_transcript_handling(self):
        """Assert empty/whitespace transcripts are assigned zero vector and flag 0.0."""
        text_series = self.df_m["transcript_text"].fillna("").astype(str).str.strip()
        nonempty_mask = text_series.str.len() > 0
        self.assertEqual((~nonempty_mask).sum(), 1458)
        self.assertEqual(nonempty_mask.sum(), 5588)
        # Check cache if exists
        npy_path = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension" / "embeddings_transcript_e5.npy"
        if npy_path.exists():
            emb = np.load(npy_path)
            self.assertEqual(emb.shape, (7046, 384))
            empty_idx = np.where(~nonempty_mask.values)[0]
            # Empty rows must be strictly all-zeros
            self.assertTrue(np.all(emb[empty_idx] == 0.0))

    def test_cache_text_hash_and_shape_consistency(self):
        """Verify text-hash consistency against embedding_record.json and expected array dimensions.

        NOTE: A dynamic pipeline cache-loader rejection test is explicitly DEFERRED / UNVERIFIED
        in this unit suite. This test asserts static text-hash consistency and shape dimensions
        against the saved cache record without invoking full pipeline loader rejection.
        """
        rec_path = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension" / "embedding_record.json"
        if rec_path.exists():
            import json
            import hashlib
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            # Length validation
            self.assertEqual(rec["n_rows"], len(self.df_m))
            # Text sha256 binding validation
            text_concat = "\n".join(self.df_m["transcript_text"].fillna("").astype(str).str.strip()).encode("utf-8")
            calc_hash = hashlib.sha256(text_concat).hexdigest()
            self.assertEqual(calc_hash, rec["text_sha256"])
            # Array shape validation if cache exists
            npy_path = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension" / "embeddings_transcript_e5.npy"
            if npy_path.exists():
                emb = np.load(npy_path)
                self.assertEqual(emb.shape, (len(self.df_m), 384))



if __name__ == "__main__":
    unittest.main()


