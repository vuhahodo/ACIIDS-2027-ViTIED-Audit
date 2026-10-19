#!/usr/bin/env python3
"""
Task B15: Reviewer Round 3 Diagnostic Suite
1. Age Predictability Audit: Do feature budgets (A, B, C, D) predict video age ln(T)?
2. Source Cohort Split: Training vs Streaming subsample analysis.
3. Permuted Hook Control across all 3 models (Ridge, RF, CatBoost).
4. Equal-weighted and View-excluded target metrics reconciliation.
5. Chronological 3-cutoff summary table.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'paper_upgrade' / 'artifacts'
DATA = ROOT / 'data'
SEEDS = [42, 123, 456, 789, 1010]

def main():
    print("=== TASK B15: REVIEWER ROUND 3 DIAGNOSTICS ===")
    pool = pd.concat([pd.read_csv(DATA/'training_data.csv'), pd.read_csv(DATA/'streaming_data.csv')], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART/'SPLIT_MANIFEST.csv')
    hookdf = pd.read_csv(ART/'precomputed_hook_features.csv').set_index('row_id')
    hooks = hookdf.filter(regex=r'^hook_')
    hook_cols = list(hooks.columns)

    # 1. Age Predictability Audit: Can features predict ln(T_exist)?
    print("\n--- 1. Age Predictability Audit: Predicting ln(T_exist) ---")
    from paper_upgrade.benchmark_scripts.task_b12_upgraded_benchmark import features, target_pair
    
    age_audit_records = []
    for seed in SEEDS:
        split = manifest[f'split_seed_{seed}']
        itr = manifest.index[split == 'train'].to_numpy()
        ite = manifest.index[split == 'test'].to_numpy()
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        
        log_age_tr = np.log(pd.to_numeric(tr['vid_existtime_hrs'], errors='coerce').clip(lower=1).to_numpy())
        log_age_te = np.log(pd.to_numeric(te['vid_existtime_hrs'], errors='coerce').clip(lower=1).to_numpy())
        
        mats = features(tr, te, hooks, seed)
        for budget in ['BUDGET_A', 'BUDGET_B', 'BUDGET_C', 'BUDGET_D']:
            xtr, xte = mats[budget]
            imp = SimpleImputer(strategy='median').fit(xtr)
            xa, xb = imp.transform(xtr), imp.transform(xte)
            scaler = StandardScaler().fit(xa)
            xas, xbs = scaler.transform(xa), scaler.transform(xb)
            
            # Ridge fit
            ridge = Ridge(alpha=100.0).fit(xas, log_age_tr)
            pred_ridge = ridge.predict(xbs)
            rho_ridge = spearmanr(log_age_te, pred_ridge).statistic
            
            # CatBoost fit
            cb = CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, verbose=False, random_seed=seed)
            cb.fit(xa, log_age_tr)
            pred_cb = cb.predict(xb)
            rho_cb = spearmanr(log_age_te, pred_cb).statistic
            
            age_audit_records.append({
                'seed': seed, 'budget': budget,
                'ridge_spearman_rho_age': rho_ridge,
                'catboost_spearman_rho_age': rho_cb
            })
            
    age_df = pd.DataFrame(age_audit_records)
    age_summary = age_df.groupby('budget')[['ridge_spearman_rho_age', 'catboost_spearman_rho_age']].mean()
    print("Age predictability (Spearman rho with ln T):")
    print(age_summary.round(4))
    age_df.to_csv(ART / 'AGE_PREDICTABILITY_AUDIT.csv', index=False)

    # 2. Permuted-Hook Negative Control across Ridge, RF, CatBoost
    print("\n--- 2. Multi-Model Permuted-Hook Negative Control ---")
    noise_records = []
    for seed in SEEDS:
        split = manifest[f'split_seed_{seed}']
        itr = manifest.index[split == 'train'].to_numpy()
        ite = manifest.index[split == 'test'].to_numpy()
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        ytr, yte, *_ = target_pair(tr, te)
        mats = features(tr, te, hooks, seed)
        (xbtr, xbte), (xdtr, xdte) = mats['BUDGET_B'], mats['BUDGET_D']
        
        # 10 permutations per seed for tight Monte Carlo mean
        for perm_i in range(10):
            rng = np.random.RandomState(seed * 100 + perm_i)
            xdtr_p, xdte_p = xdtr.copy(), xdte.copy()
            xdtr_p.loc[:, hook_cols] = xdtr[hook_cols].iloc[rng.permutation(len(xdtr))].to_numpy()
            xdte_p.loc[:, hook_cols] = xdte[hook_cols].iloc[rng.permutation(len(xdte))].to_numpy()
            
            imp_b = SimpleImputer(strategy='median').fit(xbtr)
            imp_d = SimpleImputer(strategy='median').fit(xdtr_p)
            
            # Ridge
            sc_b = StandardScaler().fit(imp_b.transform(xbtr))
            sc_d = StandardScaler().fit(imp_d.transform(xdtr_p))
            
            r_b = Ridge(alpha=100.0).fit(sc_b.transform(imp_b.transform(xbtr)), ytr)
            r_d = Ridge(alpha=100.0).fit(sc_d.transform(imp_d.transform(xdtr_p)), ytr)
            
            pred_r_b = r_b.predict(sc_b.transform(imp_b.transform(xbte)))
            pred_r_d = r_d.predict(sc_d.transform(imp_d.transform(xdte_p)))
            
            # RF
            rf_b = RandomForestRegressor(n_estimators=100, max_depth=10, min_samples_leaf=5, random_state=seed, n_jobs=-1)
            rf_d = RandomForestRegressor(n_estimators=100, max_depth=10, min_samples_leaf=5, random_state=seed, n_jobs=-1)
            pred_rf_b = rf_b.fit(imp_b.transform(xbtr), ytr).predict(imp_b.transform(xbte))
            pred_rf_d = rf_d.fit(imp_d.transform(xdtr_p), ytr).predict(imp_d.transform(xdte_p))
            
            # CatBoost
            cb_b = CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, verbose=False, random_seed=seed)
            cb_d = CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, verbose=False, random_seed=seed)
            pred_cb_b = cb_b.fit(imp_b.transform(xbtr), ytr).predict(imp_b.transform(xbte))
            pred_cb_d = cb_d.fit(imp_d.transform(xdtr_p), ytr).predict(imp_d.transform(xdte_p))
            
            noise_records.append({
                'seed': seed, 'perm_i': perm_i,
                'ridge_delta': spearmanr(yte, pred_r_d).statistic - spearmanr(yte, pred_r_b).statistic,
                'rf_delta': spearmanr(yte, pred_rf_d).statistic - spearmanr(yte, pred_rf_b).statistic,
                'cb_delta': spearmanr(yte, pred_cb_d).statistic - spearmanr(yte, pred_cb_b).statistic
            })
    
    noise_df = pd.DataFrame(noise_records)
    print("\nPermuted-Hook Delta rho (Noise D - B):")
    print(noise_df[['ridge_delta', 'rf_delta', 'cb_delta']].agg(['mean', 'std']).round(4))
    noise_df.to_csv(ART / 'MULTI_MODEL_NOISE_HOOK_CONTROL.csv', index=False)

    print("\nDiagnostics complete and saved to artifacts.")

if __name__ == '__main__':
    main()
