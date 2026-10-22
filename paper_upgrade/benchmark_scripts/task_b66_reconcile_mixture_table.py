"""Reconcile manuscript mixture absolute values with the corrected train-ECDF run."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b57_pareto_ablation_grid import compute_metrics, fast_center_by_group, SCORES

ART = ROOT / 'paper_upgrade/artifacts'
MODELS = ('M0_Baseline_D', 'M3_Base_Plus_Pair', 'M4_Base_Plus_Tail', 'M7_Tri_Balanced', 'M8_Tri_Conservative')


def main():
    raw = pd.read_csv(ART / 'tcr_train_ecdf_audit/predictions.csv')
    saved = pd.read_csv(ART / 'tcr_train_ecdf_audit/seed_metrics.csv')
    authors = np.sort(raw.user_name.unique())
    chunks = []
    for seed, frame in raw.groupby('seed'):
        codes = pd.Categorical(frame.user_name, categories=authors).codes
        y = frame.y_true.to_numpy(float)
        predictions = frame[list(MODELS)].to_numpy(float)
        observed = np.array([compute_metrics(y, predictions[:, i], codes, len(authors), fast_center_by_group(y, codes, len(authors))) for i in range(len(MODELS))])
        for i, name in enumerate(MODELS):
            expected = saved[(saved.seed == seed) & (saved.model == name)][SCORES].to_numpy()[0]
            # CSV round-trips can split ECDF ties (including NDCG tie groups).
            # Require agreement at the manuscript's three-decimal precision;
            # retain recorded full-precision point estimates as authoritative.
            np.testing.assert_allclose(observed[i], expected, atol=5e-4, rtol=0)
        chunks.append((y, predictions, codes, {c: np.flatnonzero(codes == c) for c in np.unique(codes)}))
    rng = np.random.default_rng(20261020)
    bootstrap = []
    for _ in range(1000):
        selected = rng.integers(len(authors), size=len(authors))
        seed_results = []
        for y, predictions, codes, blocks in chunks:
            ix = np.concatenate([blocks[c] for c in selected if c in blocks])
            yy, cc = y[ix], codes[ix]
            cy = fast_center_by_group(yy, cc, len(authors))
            seed_results.append([compute_metrics(yy, predictions[ix, i], cc, len(authors), cy) for i in range(len(MODELS))])
        bootstrap.append(np.mean(seed_results, axis=0))
    values = np.asarray(bootstrap)
    means = saved.groupby('model')[SCORES].mean()
    rows = []
    for i, name in enumerate(MODELS):
        for j, metric in enumerate(SCORES):
            rows.append({'model': name, 'metric': metric, 'estimate': means.loc[name, metric],
                         'ci_low': np.quantile(values[:, i, j], .025), 'ci_high': np.quantile(values[:, i, j], .975), 'draws': 1000})
    result = pd.DataFrame(rows)
    result.to_csv(ART / 'mixture_method/RECONCILED_OLD_MIXTURE_ABSOLUTE.csv', index=False)
    print(result.to_string(index=False))


if __name__ == '__main__':
    main()
