"""Protocol tests: ties, multiplicity, OOF isolation and single-video scoring."""
import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
import pandas as pd
from paper_upgrade.benchmark_scripts import task_b64_nested_mixture as m


class ProtocolTests(unittest.TestCase):
    def test_concordance_excludes_outcome_ties(self):
        y = np.array([1., 1., 2., 7.])
        g = np.array(['a', 'a', 'a', 'b'])
        correct = m.metrics(y, y, g)
        self.assertEqual(correct['macro_pair'], 1.)
        self.assertEqual(correct['n_pairs'], 2)
        self.assertEqual(correct['n_creators'], 1)
        self.assertEqual(m.metrics(y, np.ones(4), g)['macro_pair'], .5)

    def test_creator_multiplicity_weights_macro(self):
        y = np.array([1., 2., 1., 2.])
        pred = np.array([1., 2., 2., 1.])
        g = np.array(['a', 'a', 'b', 'b'])
        self.assertAlmostEqual(m.metrics(y, pred, g, {'a': 3, 'b': 1})['macro_pair'], .75)
        # Direct row repetition agrees with weighted-cluster pooled metrics.
        ix = np.array([0, 1, 0, 1, 0, 1, 2, 3])
        weighted = m.metrics(y, pred, g, {'a': 3, 'b': 1})
        direct = m.metrics(y[ix], pred[ix], g[ix])
        for key in m.METRICS[1:]:
            self.assertAlmostEqual(weighted[key], direct[key])

    def test_top_boundary_prediction_ties_order_invariant(self):
        y = np.arange(20, dtype=float)
        score = np.ones(20)
        groups = np.repeat(['a', 'b'], 10)
        first = m.metrics(y, score, groups)
        reverse = m.metrics(y[::-1], score, groups[::-1])
        self.assertAlmostEqual(first['precision10'], .1)
        self.assertEqual(first['precision10'], reverse['precision10'])
        self.assertAlmostEqual(first['ndcg10'], reverse['ndcg10'])

    def test_single_video_batch_invariance(self):
        heads = np.array([[.1, .8, .5], [.3, .2, .9], [.9, .4, .7]])
        missing = np.array([False, True, False])
        weights = np.arange(15, dtype=float).reshape(5, 3) / 10
        batch = m.gate_predict(weights, heads, missing)
        single = np.array([m.gate_predict(weights, heads[i:i+1], missing[i:i+1])[0] for i in range(3)])
        np.testing.assert_allclose(batch, single, atol=1e-14)
        ref = np.array([0., 1., 2.])
        np.testing.assert_array_equal(m.ecdf(ref, np.array([.5, 1.5])), [.3333333333333333, .6666666666666666])

    def test_creator_equal_pair_weights_and_missing_strata(self):
        y = np.array([1., 2., 3., 1., 2.])
        groups = np.array(['a', 'a', 'a', 'b', 'b'])
        pairs, weights = m.pair_table(y, groups)
        self.assertAlmostEqual(weights[groups[pairs[:, 0]] == 'a'].sum(), .5)
        self.assertAlmostEqual(weights[groups[pairs[:, 0]] == 'b'].sum(), .5)
        status = np.array([True, True, False, False, False])
        p, _ = m.pair_table(y, groups, status, 'both_positive')
        self.assertTrue((~status[p]).all())

    def test_nested_oof_never_calls_heads_with_same_creator(self):
        study = m.Study.__new__(m.Study)
        study.args = SimpleNamespace(folds=5)
        study.pool = pd.DataFrame({'user_name': np.repeat(np.arange(10), 2)})
        seen = []
        def heads(train_ix, test_ix, seed, tag):
            self.assertTrue(set(study.pool.loc[train_ix].user_name).isdisjoint(study.pool.loc[test_ix].user_name))
            seen.extend(test_ix.tolist())
            return {'heads': np.ones((len(test_ix), 3))}
        study.heads = heads
        result = study.oof(np.arange(20), 42, 'test')
        self.assertEqual(sorted(seen), list(range(20)))
        self.assertTrue(np.isfinite(result).all())

    def test_selection_falls_back_when_guards_fail(self):
        scores = {'baseline': {'macro_pair': .55, 'pooled_rho': .4, 'precision10': .3},
                  'gate': {'macro_pair': .6, 'pooled_rho': .38, 'precision10': .31}}
        self.assertEqual(m.select_candidate(scores, ['gate'], ['baseline']), ('baseline', 'baseline'))

    def test_comparator_cannot_sacrifice_global_ranking(self):
        scores = {'regression': {'macro_pair': .53, 'pooled_rho': .4, 'precision10': .3},
                  'pairwise': {'macro_pair': .60, 'pooled_rho': .2, 'precision10': .2},
                  'adaptive': {'macro_pair': .55, 'pooled_rho': .395, 'precision10': .30}}
        self.assertEqual(m.select_candidate(scores, ['adaptive'], ['regression', 'pairwise']), ('regression', 'adaptive'))

    def test_constant_outcome_and_singletons(self):
        result = m.metrics(np.ones(3), np.arange(3.), np.array(['a', 'a', 'b']))
        self.assertTrue(np.isnan(result['macro_pair']))
        self.assertEqual(result['n_pairs'], 0)
        self.assertEqual(m.icc(np.ones(3), np.array(['a', 'a', 'b'])), 0.)

    def test_gate_does_not_reintroduce_dropped_missingness_flag(self):
        study = m.Study.__new__(m.Study)
        study.pool = pd.DataFrame({'vid_duration_sec': [0., 30., 0.]})
        study.panel = pd.DataFrame({'row_id': [0, 1, 2], 'recovered_positive_duration': [20., 30., np.nan]})
        study.args = SimpleNamespace(duration='drop_all')
        np.testing.assert_array_equal(study.gate_missing(np.arange(3)), [False, False, False])
        study.args.duration = 'recovered'
        np.testing.assert_array_equal(study.gate_missing(np.arange(3)), [False, False, True])
        np.testing.assert_array_equal(study.missing(np.arange(3)), [True, False, True])

    def test_gate_learns_informative_head(self):
        y = np.tile([0., 1., 2.], 10)
        groups = np.repeat(np.arange(10), 3)
        heads = np.column_stack((1 - y / 2, y / 2, np.full(30, .5)))
        missing = np.zeros(30, bool)
        weights, info = m.fit_gate(heads, missing, y, groups, .001, True)
        self.assertTrue(info['converged'])
        pred = m.gate_predict(weights, heads, missing)
        self.assertEqual(m.metrics(y, pred, groups)['macro_pair'], 1.)
        self.assertTrue(((pred >= 0) & (pred <= 1)).all())

    def test_bootstrap_covers_comparator_and_regression_guards(self):
        rows = []
        for seed in (42, 123):
            for creator in range(4):
                for value in range(3):
                    rows.append({'seed': seed, 'row_id': creator * 3 + value,
                                 'user_name': creator, 'y_true': float(value),
                                 'selected': float(value), 'best_baseline': -float(value),
                                 'regression': -float(value)})
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            pd.DataFrame(rows).to_csv(path / 'predictions.csv', index=False)
            m.bootstrap(path, 8)
            result = pd.read_csv(path / 'paired_creator_bootstrap.csv').set_index('metric')
            self.assertEqual(len(result), 6)
            self.assertAlmostEqual(result.loc['macro_pair', 'estimate'], 1.)
            self.assertAlmostEqual(result.loc['pooled_rho_vs_regression', 'estimate'], 2.)
            decision = json.loads((path / 'decision.json').read_text())
            self.assertTrue(decision['criteria_passed'])
            self.assertFalse(decision['sota_claim_supported'])


if __name__ == '__main__':
    unittest.main()
