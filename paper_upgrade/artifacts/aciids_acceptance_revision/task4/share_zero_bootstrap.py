"""Paired creator bootstrap for the Share=0 target sensitivity."""

from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
old = pd.read_csv(ROOT / 'paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv')
old = old[(old.snapshot == 'latest') & (old.target == 'y1')]
new = pd.read_csv(OUT / 'share_zero_predictions.csv')
joined = new.merge(old[['seed', 'row_id', 'y_true', 'pred_CatBoost_A',
                         'pred_CatBoost_B', 'pred_CatBoost_B_E5']],
                   on=['seed', 'row_id'], suffixes=('_zero', '_original'),
                   validate='one_to_one')
assert np.allclose(joined.y_original, joined.y_true)
creators = joined.user_name.unique()
seeds = sorted(joined.seed.unique())
parts = {}
for seed in seeds:
    d = joined[joined.seed == seed].reset_index(drop=True)
    parts[seed] = (d, {c: np.flatnonzero(d.user_name.to_numpy() == c)
                       for c in d.user_name.unique()})
rng = np.random.default_rng(20261028)
results = []
for draw in range(2000):
    sampled = rng.choice(creators, size=len(creators), replace=True)
    contrasts = []
    for seed in seeds:
        d, idx_map = parts[seed]
        idx = np.concatenate([idx_map[c] for c in sampled if c in idx_map])
        q = d.iloc[idx]
        scores = {}
        for scenario, y in [('zero', 'y_share_zero'), ('original', 'y_original')]:
            for b in ['A', 'B', 'B_E5']:
                scores[(scenario, b)] = spearmanr(
                    q[y], q[f'pred_CatBoost_{b}_{scenario}']).statistic
        contrasts.append({
            'BA_zero': scores[('zero', 'B')] - scores[('zero', 'A')],
            'EB_zero': scores[('zero', 'B_E5')] - scores[('zero', 'B')],
            'BA_original': scores[('original', 'B')] - scores[('original', 'A')],
            'EB_original': scores[('original', 'B_E5')] - scores[('original', 'B')],
        })
    means = pd.DataFrame(contrasts).mean()
    results.append({'draw': draw, **means.to_dict(),
                    'BA_change': means.BA_zero - means.BA_original,
                    'EB_change': means.EB_zero - means.EB_original})
    if (draw + 1) % 200 == 0:
        print(f'draws {draw+1}/2000', flush=True)

res = pd.DataFrame(results)
res.to_csv(OUT / 'share_zero_bootstrap_draws.csv', index=False)
metrics = pd.read_csv(OUT / 'share_zero_seed_metrics.csv')
q0 = metrics.pivot(index='seed', columns='budget', values='rho_share_zero')
q1 = metrics.pivot(index='seed', columns='budget', values='rho_original')
original = {'BA_zero': (q0.B-q0.A).mean(), 'EB_zero': (q0.B_E5-q0.B).mean(),
            'BA_original': (q1.B-q1.A).mean(), 'EB_original': (q1.B_E5-q1.B).mean()}
original['BA_change'] = original['BA_zero'] - original['BA_original']
original['EB_change'] = original['EB_zero'] - original['EB_original']
summary = []
for metric, value in original.items():
    lo, hi = res[metric].quantile([.025, .975])
    summary.append({'metric': metric, 'original_estimate': value,
                    'bootstrap_mean': res[metric].mean(),
                    'ci95_lower': lo, 'ci95_upper': hi})
pd.DataFrame(summary).to_csv(OUT / 'share_zero_contrasts.csv', index=False)
(OUT / 'share_zero_bootstrap_spec.json').write_text(json.dumps({
    'draws': 2000, 'seed': 20261028, 'unit': 'creator',
    'estimand': 'mean of five within-split Spearman differences',
    'resampling': 'same creator multiplicity across split appearances and scenarios',
    'model fits': 'saved original and new Share=0 refit; no refit in bootstrap'
}, indent=2), encoding='utf-8')
