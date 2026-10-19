#!/usr/bin/env python3
"""Round-4 follow-up: view-excluded target inference and age-residual sensitivity.

The view-excluded outcome is evaluated on the same five creator-disjoint outer
splits and all three model families. The age-residualized analysis is explicitly
exploratory: CatBoost Budget B/D, with residualization fit on each outer train.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12
from paper_upgrade.benchmark_scripts import task_b09_inference_consistency as b09

ART, DATA = b12.ART, b12.DATA
SEEDS = b12.SEEDS


def view_excluded_target(train, test):
    cols = ['vid_nlike', 'vid_ncomment', 'vid_nshare', 'vid_nsave']
    share_med = pd.to_numeric(train['vid_nshare'], errors='coerce').median()
    def total(frame):
        vals = frame[cols].apply(pd.to_numeric, errors='coerce')
        vals['vid_nshare'] = vals['vid_nshare'].fillna(share_med)
        return vals.drop(columns='vid_nshare').fillna(0).sum(axis=1).to_numpy() + vals['vid_nshare'].to_numpy()
    wt, wv = total(train), total(test)
    cap = np.nanpercentile(wt, 99)
    at = pd.to_numeric(train.vid_existtime_hrs, errors='coerce').clip(lower=1).to_numpy()
    av = pd.to_numeric(test.vid_existtime_hrs, errors='coerce').clip(lower=1).to_numpy()
    return np.log1p(np.minimum(wt, cap) / at), np.log1p(np.minimum(wv, cap) / av)


def models_fit_predict(train, ytr, xtr, xte, seed, budget, hooks):
    imp = SimpleImputer(strategy='median').fit(xtr)
    xa, xb = imp.transform(xtr), imp.transform(xte)
    scaler = StandardScaler().fit(xa)
    xas, xbs = scaler.transform(xa), scaler.transform(xb)
    alpha, _ = b12.grouped_ridge_alpha(train, ytr, train.user_name.to_numpy(), hooks, seed, budget)
    return {
        'Ridge': Ridge(alpha=alpha).fit(xas, ytr).predict(xbs),
        'RandomForest': RandomForestRegressor(n_estimators=200, max_depth=12,
            min_samples_leaf=5, random_state=seed, n_jobs=-1).fit(xa, ytr).predict(xb),
        'CatBoost': CatBoostRegressor(iterations=500, depth=6, learning_rate=0.05,
            loss_function='RMSE', random_seed=seed, verbose=False, thread_count=-1).fit(xa, ytr).predict(xb),
    }


def main():
    pool = pd.concat([pd.read_csv(DATA/'training_data.csv'), pd.read_csv(DATA/'streaming_data.csv')], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART/'SPLIT_MANIFEST.csv')
    hookdf = pd.read_csv(ART/'precomputed_hook_features.csv').set_index('row_id')
    hooks = hookdf.filter(regex=r'^hook_')
    view_preds, residual_rows = [], []
    for seed in SEEDS:
        print(f'Round-4 sensitivity seed {seed}', flush=True)
        split = manifest[f'split_seed_{seed}']
        itrain = manifest.index[split == 'train'].to_numpy()
        itest = manifest.index[split == 'test'].to_numpy()
        tr, te = pool.iloc[itrain].copy(), pool.iloc[itest].copy()
        yv_tr, yv_te = view_excluded_target(tr, te)
        mats = b12.features(tr, te, hooks, seed)
        for budget, (xtr, xte) in mats.items():
            preds = models_fit_predict(tr, yv_tr, xtr, xte, seed, budget, hooks)
            for model, pred in preds.items():
                for j, (yt, yp) in enumerate(zip(yv_te, pred)):
                    view_preds.append({'row_id': int(itest[j]), 'vid_id': str(te.iloc[j].vid_id),
                        'user_name': te.iloc[j].user_name, 'seed': seed, 'model': model,
                        'budget': budget, 'y_true': float(yt), 'y_pred': float(yp)})

        # Regress primary target on log age in outer train, then apply the same
        # fitted linear relationship to held-out rows before predicting residuals.
        yp_tr, yp_te, *_ = b12.target_pair(tr, te)
        logat = np.log(pd.to_numeric(tr.vid_existtime_hrs, errors='coerce').clip(lower=1).to_numpy())
        logav = np.log(pd.to_numeric(te.vid_existtime_hrs, errors='coerce').clip(lower=1).to_numpy())
        design_tr = np.column_stack([np.ones(len(logat)), logat])
        design_te = np.column_stack([np.ones(len(logav)), logav])
        coef = np.linalg.lstsq(design_tr, yp_tr, rcond=None)[0]
        yr_tr, yr_te = yp_tr - design_tr @ coef, yp_te - design_te @ coef
        for budget in ['BUDGET_B', 'BUDGET_D']:
            xtr, xte = mats[budget]
            pred = models_fit_predict(tr, yr_tr, xtr, xte, seed, budget, hooks)
            for model, values in pred.items():
                rho = float(spearmanr(yr_te, values).statistic)
                residual_rows.append({'seed': seed, 'model': model, 'budget': budget,
                    'spearman_residual_target': rho})

    view_df = pd.DataFrame(view_preds)
    view_path = ART/'VIEW_EXCLUDED_ROW_LEVEL_PREDICTIONS.csv'
    view_df.to_csv(view_path, index=False)
    b09.run_inference_audit(n_boot=10000, n_perm=10000, seed=4204,
        predictions_path=view_path,
        corrected_csv_path=ART/'VIEW_EXCLUDED_STATISTICAL_CONTRASTS.csv',
        log_path=ART/'VIEW_EXCLUDED_inference.log')
    residual_df = pd.DataFrame(residual_rows)
    residual_df.to_csv(ART/'AGE_RESIDUALIZED_TARGET_RESULTS.csv', index=False)
    wide = residual_df.pivot(index=['seed', 'model'], columns='budget', values='spearman_residual_target')
    wide['delta_D_minus_B'] = wide['BUDGET_D'] - wide['BUDGET_B']
    wide.reset_index().to_csv(ART/'AGE_RESIDUALIZED_TARGET_CONTRASTS.csv', index=False)
    print('\nView-excluded D-B contrasts:')
    inf = pd.read_csv(ART/'VIEW_EXCLUDED_STATISTICAL_CONTRASTS.csv')
    print(inf[inf.contrast_id == 'BUDGET_D_vs_BUDGET_B'][['model','mean_delta_spearman','bootstrap_ci_95_lower','bootstrap_ci_95_upper','raw_p_value','holm_adjusted_p_value']].to_string(index=False))
    print('\nAge-residualized D-B seed-level deltas:')
    print(wide.reset_index().groupby('model').delta_D_minus_B.agg(['mean','std','min','max']).to_string())


if __name__ == '__main__':
    main()
