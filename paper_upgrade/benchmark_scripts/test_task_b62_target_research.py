"""Target construction tests: train-only caps and construct separation."""
import unittest

import numpy as np
import pandas as pd

from task_b62_target_research import make_targets, top_overlap


def frame(views, shares=None):
    n = len(views)
    return pd.DataFrame({
        "vid_nview": views, "vid_nlike": [1.] * n,
        "vid_ncomment": [0.] * n, "vid_nshare": shares or [0.] * n,
        "vid_nsave": [0.] * n, "vid_existtime_hrs": [10.] * n,
    })


class TargetTests(unittest.TestCase):
    def test_simple_reach_is_exact_and_not_test_capped(self):
        train = frame([10., 20., 30., 40.])
        test = frame([1000.])
        labels, audit = make_targets(train, test)
        self.assertAlmostEqual(labels["test"]["view_rate"][0], np.log1p(100.))
        self.assertLess(labels["test"]["capped_view_rate"][0],
                        labels["test"]["view_rate"][0])
        self.assertLess(audit["caps"]["capped_view_rate"], 41.)

    def test_test_outcomes_do_not_change_train_calibration(self):
        train = frame([10., 20., 30., 40.], [1., None, 2., 3.])
        first, first_audit = make_targets(train, frame([50.]))
        second, second_audit = make_targets(train, frame([10_000.]))
        self.assertEqual(first_audit["caps"], second_audit["caps"])
        self.assertEqual(first_audit["train_share_median"], second_audit["train_share_median"])
        for target in first["train"]:
            np.testing.assert_array_equal(first["train"][target], second["train"][target])

    def test_top_overlap_identity(self):
        self.assertEqual(top_overlap(np.arange(20), np.arange(20)), 1.)


if __name__ == "__main__":
    unittest.main()
