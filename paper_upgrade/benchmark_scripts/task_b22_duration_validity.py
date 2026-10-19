#!/usr/bin/env python3
"""Audit zero-coded duration and rerun CatBoost B/D duration sensitivities."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

DATA = ROOT / 'data'
ART = ROOT / 'paper_upgrade' / 'artifacts'
SEEDS = [42, 123, 456, 789, 1010]


def group_mask(frame, group):
    d = pd.to_numeric(frame['vid_duration_sec'], errors='coerce')
    if group == 'all':
        return pd.Series(True, index=frame.index)
    if group == 'duration_zero':
        return d.eq(0)
    if group == 'duration_positive':
        return d.gt(0)
    raise ValueError(group)


def apply_duration_encoding(pair, tr, te, encoding):
    xtr, xte = (pair[0].copy(), pair[1].copy())
    dtr = pd.to_numeric(tr['vid_duration_sec'], errors='coerce')
    dte = pd.to_numeric(te['vid_duration_sec'], errors='coerce')
    if encoding == 'raw_zero':
        return xtr, xte
    if encoding == 'known_flag':
        xtr['vid_duration_sec'] = dtr.gt(0).astype(float)
        xte['vid_duration_sec'] = dte.gt(0).astype(float)
        return xtr, xte
    if encoding == 'log_duration_plus_unknown_flag':
        xtr['vid_duration_sec'] = np.log1p(dtr.clip(lower=0))
        xte['vid_duration_sec'] = np.log1p(dte.clip(lower=0))
        xtr['duration_unknown'] = dtr.le(0).astype(float)
        xte['duration_unknown'] = dte.le(0).astype(float)
        return xtr, xte
    if encoding == 'duration_bins_plus_unknown_flag':
        for x, d in ((xtr, dtr), (xte, dte)):
            x.drop(columns=['vid_duration_sec'], inplace=True)
            x['dur_unknown'] = d.le(0).astype(float)
            x['dur_5_19'] = d.between(5, 19, inclusive='both').astype(float)
            x['dur_20_39'] = d.between(20, 39, inclusive='both').astype(float)
            x['dur_40_plus'] = d.ge(40).astype(float)
        return xtr, xte
    raise ValueError(encoding)


def load_pool():
    pool = pd.concat([
        pd.read_csv(DATA / 'training_data.csv'),
        pd.read_csv(DATA / 'streaming_data.csv')
    ], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART / 'SPLIT_MANIFEST.csv')
    assert len(pool) == len(manifest) == 7046
    assert np.array_equal(pool.vid_id.astype(str), manifest.vid_id.astype(str))
    hooks = pd.read_csv(ART / 'precomputed_hook_features.csv').set_index('row_id')
    return pool, manifest, hooks.filter(regex=r'^hook_')


def main():
    ART.mkdir(parents=True, exist_ok=True)
    pool, manifest, hooks = load_pool()
    rows, pred_rows = [], []
    treatments = {
        'all': ['raw_zero', 'known_flag', 'log_duration_plus_unknown_flag', 'duration_bins_plus_unknown_flag'],
        'duration_positive': ['raw_zero', 'duration_bins_plus_unknown_flag'],
        'duration_zero': ['raw_zero'],
    }
    for seed in SEEDS:
        split = manifest[f'split_seed_{seed}'].to_numpy()
        tr_all = pool.loc[split == 'train'].copy()
        te_all = pool.loc[split == 'test'].copy()
        ytr_all, yte_all, *_ = b12.target_pair(tr_all, te_all)
        ytr_all = pd.Series(ytr_all, index=tr_all.index)
        yte_all = pd.Series(yte_all, index=te_all.index)
        for group, encodings in treatments.items():
            mt = group_mask(tr_all, group)
            me = group_mask(te_all, group)
            tr, te = tr_all.loc[mt].copy(), te_all.loc[me].copy()
            ytr, yte = ytr_all.loc[tr.index], yte_all.loc[te.index]
            if len(tr) < 100 or len(te) < 100:
                continue
            matrices = b12.features(tr, te, hooks, seed)
            for encoding in encodings:
                budget_pred = {}
                for budget in ('BUDGET_B', 'BUDGET_D'):
                    xtr, xte = apply_duration_encoding(matrices[budget], tr, te, encoding)
                    if xtr.columns.tolist() != xte.columns.tolist():
                        raise ValueError('train/test columns differ')
                    imp = b12.SimpleImputer(strategy='median').fit(xtr)
                    xtr_i, xte_i = imp.transform(xtr), imp.transform(xte)
                    model = CatBoostRegressor(
                        iterations=500, depth=6, learning_rate=0.05,
                        loss_function='RMSE', random_seed=seed,
                        verbose=False, allow_writing_files=False, thread_count=4
                    )
                    model.fit(xtr_i, ytr.to_numpy())
                    pred = model.predict(xte_i)
                    budget_pred[budget] = pred
                    pred_rows.extend({
                        'seed': seed, 'population': group, 'duration_encoding': encoding,
                        'budget': budget, 'row_id': int(idx), 'vid_id': str(te.loc[idx, 'vid_id']),
                        'creator': str(te.loc[idx, 'user_name']), 'duration_sec': float(te.loc[idx, 'vid_duration_sec']),
                        'target': float(yte.loc[idx]), 'prediction': float(p)
                    } for idx, p in zip(te.index, pred))
                for subname, submask in [('all_test_rows', pd.Series(True, index=te.index))]:
                    yy = yte.loc[submask]
                    rb = spearmanr(yy, budget_pred['BUDGET_B'][np.asarray(submask)]).statistic
                    rd = spearmanr(yy, budget_pred['BUDGET_D'][np.asarray(submask)]).statistic
                    rows.append({
                        'seed': seed, 'population': group, 'duration_encoding': encoding,
                        'evaluation_stratum': subname, 'n_train': len(tr), 'n_test': len(te),
                        'n_train_creators': tr.user_name.nunique(), 'n_test_creators': te.user_name.nunique(),
                        'rho_B': rb, 'rho_D': rd, 'delta_D_minus_B': rd-rb
                    })
                if group == 'duration_positive':
                    dtest = pd.to_numeric(te.vid_duration_sec, errors='coerce')
                    for label, mask in [
                        ('5_19', dtest.between(5, 19, inclusive='both')),
                        ('20_39', dtest.between(20, 39, inclusive='both')),
                        ('40_plus', dtest.ge(40))
                    ]:
                        if int(mask.sum()) < 20:
                            continue
                        ysub = yte.loc[mask]
                        bpred = budget_pred['BUDGET_B'][np.asarray(mask)]
                        dpred = budget_pred['BUDGET_D'][np.asarray(mask)]
                        rb = spearmanr(ysub, bpred).statistic
                        rd = spearmanr(ysub, dpred).statistic
                        rows.append({
                            'seed': seed, 'population': group, 'duration_encoding': encoding,
                            'evaluation_stratum': label, 'n_train': len(tr), 'n_test': int(mask.sum()),
                            'n_train_creators': tr.user_name.nunique(),
                            'n_test_creators': te.loc[mask, 'user_name'].nunique(),
                            'rho_B': rb, 'rho_D': rd, 'delta_D_minus_B': rd-rb
                        })
    result = pd.DataFrame(rows)
    result.to_csv(ART / 'ROUND6_DURATION_VALIDITY_SEED_RESULTS.csv', index=False)
    pd.DataFrame(pred_rows).to_csv(ART / 'ROUND6_DURATION_VALIDITY_PREDICTIONS.csv', index=False)
    print('Duration counts:', pd.to_numeric(pool.vid_duration_sec, errors='coerce').value_counts().head().to_dict())
    print(result.groupby(['population','duration_encoding','evaluation_stratum']).agg(
        n_seeds=('seed','nunique'), n_test_min=('n_test','min'), n_test_max=('n_test','max'),
        creators_test_min=('n_test_creators','min'), creators_test_max=('n_test_creators','max'),
        rho_B_mean=('rho_B','mean'), rho_D_mean=('rho_D','mean'), delta_mean=('delta_D_minus_B','mean'),
        delta_sd=('delta_D_minus_B','std')).to_string())


if __name__ == '__main__':
    main()
