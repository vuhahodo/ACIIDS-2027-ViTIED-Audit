"""Post-hoc indicator-only versus E5 centered ranking on identical eligible rows."""

from pathlib import Path
import sys
import json
import time

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'paper_upgrade/benchmark_scripts'))
import task_b72_standard_ab_v2 as base  # noqa: E402

OUT = Path(__file__).resolve().parent
old = pd.read_csv(ROOT / 'paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv')
old = old[(old.snapshot == 'latest') & (old.target == 'y1')]
latest, _, _, _ = base.stage_d1()
indicator = (latest.vid_duration_sec.fillna(0) <= 0).astype(float).to_numpy()[:, None]
records = []
eligible = []
start = time.time()
for seed in base.SEEDS:
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2,
                                    random_state=seed).split(latest, groups=latest.user_name))
    yt, yv = base.build_v2_targets(latest.iloc[tr], latest.iloc[te], 'y1')
    frozen = old[old.seed == seed].set_index('row_id').loc[te]
    assert np.allclose(yv, frozen.y_true.to_numpy(), atol=1e-9)
    model = CatBoostRegressor(iterations=500, learning_rate=.05, depth=6,
                              loss_function='RMSE', random_seed=0,
                              thread_count=2, verbose=False)
    model.fit(indicator[tr], yt)
    f0 = model.predict(indicator[te])
    d = pd.DataFrame({'seed': seed, 'row_id': te,
                      'creator': latest.user_name.iloc[te].to_numpy(),
                      'y': yv, 'f0': f0,
                      'e5': frozen.pred_CatBoost_B_E5.to_numpy()})
    records.append(d)
    for creator, group in d.groupby('creator'):
        valid = len(group) >= 2 and np.ptp(group.y) > 0 and np.ptp(group.f0) > 0 and np.ptp(group.e5) > 0
        eligible.append({'seed': seed, 'creator': creator, 'posts': len(group),
                         'eligible': valid, 'f0_constant': np.ptp(group.f0) == 0,
                         'e5_constant': np.ptp(group.e5) == 0,
                         'y_constant': np.ptp(group.y) == 0})
    print(f'seed {seed} fit in {time.time()-start:.1f}s', flush=True)

pred = pd.concat(records, ignore_index=True)
pred.to_csv(OUT / 'indicator_common_support_predictions.csv', index=False)
elig = pd.DataFrame(eligible)
elig.to_csv(OUT / 'indicator_common_support_eligibility.csv', index=False)
joined = pred.merge(elig[['seed', 'creator', 'eligible']], on=['seed', 'creator'])
joined = joined[joined.eligible].copy()
for col in ['y', 'f0', 'e5']:
    joined[col+'_centered'] = joined[col] - joined.groupby(['seed', 'creator'])[col].transform('mean')
joined.to_csv(OUT / 'indicator_common_support_centered.csv', index=False)
parts = {}
for seed, q in joined.groupby('seed'):
    q = q.reset_index(drop=True)
    parts[seed] = (q, {c: np.flatnonzero(q.creator.to_numpy() == c)
                       for c in q.creator.unique()})
point = []
for seed, (q, _) in parts.items():
    point.append({'seed': seed, 'creators': q.creator.nunique(), 'posts': len(q),
                  'f0_rho': spearmanr(q.y_centered, q.f0_centered).statistic,
                  'e5_rho': spearmanr(q.y_centered, q.e5_centered).statistic})
point = pd.DataFrame(point)
point['e5_minus_f0'] = point.e5_rho - point.f0_rho
point.to_csv(OUT / 'indicator_common_support_seed_metrics.csv', index=False)
creators = joined.creator.unique()
rng = np.random.default_rng(20261030)
draws = []
for j in range(2000):
    sampled = rng.choice(creators, size=len(creators), replace=True)
    vals = []
    for seed, (q, index) in parts.items():
        loc = np.concatenate([index[c] for c in sampled if c in index])
        r = q.iloc[loc]
        vals.append(spearmanr(r.y_centered, r.e5_centered).statistic -
                    spearmanr(r.y_centered, r.f0_centered).statistic)
    draws.append({'draw': j, 'e5_minus_f0': np.mean(vals)})
    if (j+1) % 500 == 0:
        print(f'bootstrap {j+1}', flush=True)
draws = pd.DataFrame(draws)
draws.to_csv(OUT / 'indicator_common_support_draws.csv', index=False)
(OUT / 'indicator_common_support_summary.json').write_text(json.dumps({
    'eligible_creator_seed_groups': int(elig.eligible.sum()),
    'all_creator_seed_groups': len(elig),
    'eligible_appearances': len(joined),
    'all_appearances': len(pred),
    'mean_f0_rho': point.f0_rho.mean(), 'mean_e5_rho': point.e5_rho.mean(),
    'mean_e5_minus_f0': point.e5_minus_f0.mean(),
    'ci95_e5_minus_f0': draws.e5_minus_f0.quantile([.025,.975]).tolist(),
    'bootstrap_draws': 2000,
    'scope': 'common eligible creator-split groups; excludes constant F0 predictions',
}, indent=2), encoding='utf-8')
