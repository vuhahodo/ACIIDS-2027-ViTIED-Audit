"""Creator-cluster comparison of zero-indicator gain with and without log age."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
noage = pd.read_csv(OUT / 'recording_no_age_predictions.csv')
age = pd.read_csv(ROOT / 'paper_upgrade/artifacts/recording_audit_final/predictions.csv')
d = noage.merge(age[['seed', 'row_id', 'y', 'controls', 'duration']],
                on=['seed', 'row_id'], suffixes=('_noage', '_age'), validate='one_to_one')
assert np.allclose(d.y_noage, d.y_age)
parts = {}
for seed, part in d.groupby('seed'):
    part = part.reset_index(drop=True)
    parts[seed] = (part, {c: np.flatnonzero(part.creator.to_numpy() == c)
                          for c in part.creator.unique()})
creators = d.creator.unique()
rng = np.random.default_rng(20261029)
draws = []
for j in range(2000):
    sampled = rng.choice(creators, size=len(creators), replace=True)
    scores = []
    for seed, (part, index) in parts.items():
        loc = np.concatenate([index[c] for c in sampled if c in index])
        q = part.iloc[loc]
        y = q.y_noage
        n = spearmanr(y, q.duration_noage).statistic - spearmanr(y, q.controls_noage).statistic
        a = spearmanr(y, q.duration_age).statistic - spearmanr(y, q.controls_age).statistic
        scores.append((n, a))
    n, a = np.mean(scores, axis=0)
    draws.append({'draw': j, 'flag_gain_noage': n,
                  'flag_gain_age': a, 'gain_change_with_age': a-n})
    if (j+1) % 500 == 0:
        print(j+1, flush=True)
res = pd.DataFrame(draws)
res.to_csv(OUT / 'recording_no_age_bootstrap_draws.csv', index=False)
point = []
for seed, (q, _) in parts.items():
    y = q.y_noage
    point.append((spearmanr(y,q.duration_noage).statistic-spearmanr(y,q.controls_noage).statistic,
                  spearmanr(y,q.duration_age).statistic-spearmanr(y,q.controls_age).statistic))
n,a = np.mean(point, axis=0)
values = {'flag_gain_noage': n, 'flag_gain_age': a, 'gain_change_with_age': a-n}
pd.DataFrame([{'metric': k, 'original_estimate': v,
               'bootstrap_mean': res[k].mean(),
               'ci95_lower': res[k].quantile(.025),
               'ci95_upper': res[k].quantile(.975)} for k,v in values.items()]
             ).to_csv(OUT / 'recording_no_age_contrasts.csv', index=False)
