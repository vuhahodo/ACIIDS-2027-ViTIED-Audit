"""Focused protocol tests for the exploratory unseen-author ranker."""
import unittest

import numpy as np
import pandas as pd
import torch

from task_b61_creator_coldstart_method import (
    ResidualRanker, features, make_pairs, metric_bundle, score_residual,
)


class ProtocolTests(unittest.TestCase):
    def test_macro_pairwise_and_ties(self):
        y = np.array([.1, .9, .2, .8])
        authors = np.array([1, 1, 2, 2])
        perfect = metric_bundle(y, y, authors)
        self.assertEqual(perfect["macro_pair_accuracy"], 1.)
        tied = metric_bundle(y, np.zeros(4), authors)
        self.assertEqual(tied["macro_pair_accuracy"], .5)
        self.assertEqual(tied["n_pair_authors"], 2)

    def test_top_boundary_ties_do_not_depend_on_row_order(self):
        y = np.array([1., 1., 0., 0., 0., 0., 0., 0., 0., 0.])
        score = np.arange(10, dtype=float)
        authors = np.arange(10)
        first = metric_bundle(y, score, authors)["precision_top10pct"]
        perm = np.array([1, 0, 2, 3, 4, 5, 6, 7, 8, 9])
        second = metric_bundle(y[perm], score[perm], authors[perm])["precision_top10pct"]
        self.assertEqual(first, second)

    def test_pair_sampling_never_crosses_authors(self):
        frame = pd.DataFrame({"author_id": [1, 1, 2, 2, 3],
                              "n_exposures": [30] * 5,
                              "effective_views": [10, 20, 4, 14, 8]})
        frame["effective_view_rate_beta11"] = (frame.effective_views + 1) / 32
        pairs, signs, weights = make_pairs(frame, 42)
        ids = frame.author_id.to_numpy()
        self.assertTrue(np.all(ids[pairs[:, 0]] == ids[pairs[:, 1]]))
        self.assertEqual(len(signs), 2)
        self.assertTrue(np.all((weights > 0) & (weights <= 1)))

    def test_single_video_score_is_batch_invariant(self):
        torch.manual_seed(3)
        model = ResidualRanker(4)
        x = np.arange(12, dtype=np.float32).reshape(3, 4)
        teacher = np.array([.1, .2, .3])
        all_scores = score_residual(model, x, teacher, "cpu")
        one_score = score_residual(model, x[1:2], teacher[1:2], "cpu")
        self.assertAlmostEqual(float(all_scores[1]), float(one_score[0]), places=6)

    def test_feature_fit_ignores_held_out_text_and_categories(self):
        train = pd.DataFrame({"duration": [10., 20., 30., 40.],
                              "category_id": [1, 2, 1, 2], "root_id": [1, 1, 2, 2],
                              "title": ["apple fruit", "banana fruit", "apple pie", "banana pie"],
                              "tag_name": ["food"] * 4})
        held = train.iloc[:1].copy()
        other = held.copy()
        other.loc[:, "category_id"] = 999
        other.loc[:, "title"] = "unseen held out vocabulary"
        x1, _ = features(train, [held], 42)
        x2, _ = features(train, [other], 42)
        np.testing.assert_array_equal(x1, x2)


if __name__ == "__main__":
    unittest.main()
