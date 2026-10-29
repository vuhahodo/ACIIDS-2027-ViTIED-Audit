"""Matched post-hoc recording control without log age; same five held-out creator splits."""

from pathlib import Path
import sys
import time
import json

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b102_outcome_sensitivity import load_dataset, build_targets_for_variant  # noqa: E402

OUT = Path(__file__).resolve().parent
age_pred = pd.read_csv(ROOT / 'paper_upgrade/artifacts/recording_audit_final/predictions.csv')
df, _ = load_dataset()
df['zero'] = (df.vid_duration_sec.fillna(0) <= 0).astype(int)
df['scrape_day'] = df.t_scrape.dt.strftime('%Y-%m-%d')
base = pd.DataFrame({'cohort': df.cohort, 'scrape_day': df.scrape_day,
                     'scrape_hour': df.t_scrape.dt.hour,
                     'post_hour': df.t_post.dt.hour,
                     'post_weekday': df.t_post.dt.dayofweek})
start = time.time()
rows = []
metrics = []
for seed in [42, 123, 456, 789, 1010]:
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2,
                                    random_state=seed).split(df, groups=df.user_name))
    assert not set(df.user_name.iloc[tr]) & set(df.user_name.iloc[te])
    yt, yv, _ = build_targets_for_variant(df.iloc[tr], df.iloc[te], 'W0', tr, te)
    original = age_pred[age_pred.seed == seed].set_index('row_id').loc[te]
    assert np.allclose(yv, original.y.to_numpy(), atol=1e-10)
    row = pd.DataFrame({'seed': seed, 'row_id': te,
                        'creator': df.user_name.iloc[te].to_numpy(), 'y': yv})
    for name in ['controls', 'duration']:
        x = base.copy()
        if name == 'duration':
            x['zero'] = df.zero
        m = CatBoostRegressor(iterations=500, learning_rate=.05, depth=6,
                              random_seed=0, loss_function='RMSE', thread_count=4,
                              verbose=False, allow_writing_files=False)
        m.fit(x.iloc[tr], yt, cat_features=['cohort', 'scrape_day'])
        p = m.predict(x.iloc[te])
        row[name] = p
        metrics.append({'seed': seed, 'arm': name,
                        'rho_no_age': spearmanr(yv, p).statistic})
    rows.append(row)
    print(f'seed {seed} done in {time.time()-start:.1f}s', flush=True)

pd.concat(rows, ignore_index=True).to_csv(OUT / 'recording_no_age_predictions.csv', index=False)
pd.DataFrame(metrics).to_csv(OUT / 'recording_no_age_metrics.csv', index=False)
(OUT / 'recording_no_age_run.json').write_text(json.dumps({
    'seconds': time.time()-start, 'n_fits': len(metrics),
    'comparison': 'recording_audit_final/predictions.csv uses same controls plus log age',
    'post_hour_basis': 'UTC, matched to recording_audit_final diagnostic',
    'interpretation': 'retrospective recording diagnostic, not publication-time deployment'
}, indent=2), encoding='utf-8')
