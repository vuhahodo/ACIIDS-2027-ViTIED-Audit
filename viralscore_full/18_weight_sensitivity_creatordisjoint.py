"""
Buoc 18: Mo rong kiem dinh do nhay trong so Viral Score (tiep theo 01b_weight_sensitivity.py,
nhung chay tren pipeline creator-disjoint hien tai thay vi tap train/stream cu 99,4% overlap).

Voi seed=42 (lan chia bao cao chinh), xay lai Viral Score cho MOI bo trong so, roi
danh gia cau hinh dan dau (xac dinh tu Bang 2) bang GroupKFold CV + tap kiem dinh.
So sanh Spearman kiem dinh giua cac bo trong so de kiem tra tinh on dinh cua thu hang.
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.impute import SimpleImputer
from scipy.stats import spearmanr

import importlib.util


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pipe08 = load_module('pipe08', 'viralscore_full/08_full_creator_disjoint_pipeline.py')

SEED = 42
TEST_CREATOR_FRAC = 0.2
DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'

WEIGHT_SETS = {
    'goc (1,3,5,7,4)':          {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0},
    'dong deu (1,1,1,1,1)':     {'view': 1.0, 'like': 1.0, 'comment': 1.0, 'share': 1.0, 'save': 1.0},
    'thien share (1,2,3,10,3)': {'view': 1.0, 'like': 2.0, 'comment': 3.0, 'share': 10.0, 'save': 3.0},
    'thien like (1,5,2,2,2)':   {'view': 1.0, 'like': 5.0, 'comment': 2.0, 'share': 2.0, 'save': 2.0},
    'thien comment (1,2,8,2,2)': {'view': 1.0, 'like': 2.0, 'comment': 8.0, 'share': 2.0, 'save': 2.0},
    'share cuc doan (1,1,1,15,1)': {'view': 1.0, 'like': 1.0, 'comment': 1.0, 'share': 15.0, 'save': 1.0},
}

# Cau hinh dan dau, xac dinh tu Bang 2 (11b_seed_sensitivity_full.py) - MODEL_NAME/FS_NAME
# duoc dien sau khi biet ket qua Bang 2 moi.
MODEL_NAME = 'CatBoost'
FS_NAME = 'SetC_metadata+text+hook'


def model_fn_for(model_name, seed):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    import lightgbm as lgb
    import xgboost as xgb
    from catboost import CatBoostRegressor
    fns = {
        'LinearRegression': lambda: LinearRegression(),
        'RandomForest': lambda: RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                                        random_state=seed, n_jobs=-1),
        'XGBoost': lambda: xgb.XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                             random_state=seed, n_jobs=-1, verbosity=0),
        'LightGBM': lambda: lgb.LGBMRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                               random_state=seed, verbosity=-1),
        'CatBoost': lambda: CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                                               random_state=seed, verbose=False),
    }
    return fns[model_name]


if __name__ == '__main__':
    if MODEL_NAME is None or FS_NAME is None:
        print("LOI: dien MODEL_NAME/FS_NAME (cau hinh dan dau tu Bang 2) truoc khi chay script nay.")
        sys.exit(1)

    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    creators_full = full_raw['user_name'].values

    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=SEED)
    tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
    new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
    new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)

    print(f"Kiem dinh do nhay trong so Viral Score - cau hinh {MODEL_NAME} + {FS_NAME}, seed={SEED}\n")
    results = []
    for wname, weights in WEIGHT_SETS.items():
        tb_train = pipe08.build_viral_score(new_train_raw)
        tb_test = pipe08.build_viral_score(new_test_raw)
        share_median = tb_train['vid_nshare'].median()
        train_t, winsor_cap = pipe08.finalize_viral_score(tb_train, share_median, fit_winsor=True, weights=weights)
        test_t, _ = pipe08.finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False, weights=weights)
        y_train = train_t['viral_score']
        y_test = test_t['viral_score']
        groups_train = train_t['user_name'].values

        feats_train_a = pipe08.build_feature_set_a(train_t)
        feats_test_a = pipe08.build_feature_set_a(test_t)
        all_cols = sorted(set(feats_train_a.columns) | set(feats_test_a.columns))
        feats_train_a = feats_train_a.reindex(columns=all_cols, fill_value=0)
        feats_test_a = feats_test_a.reindex(columns=all_cols, fill_value=0)

        if FS_NAME == 'SetA_metadata':
            X_tr, X_te = feats_train_a, feats_test_a
            cv_rho = pipe08.groupkfold_cv_generic(model_fn_for(MODEL_NAME, SEED), X_tr, y_train, groups_train)
        elif FS_NAME == 'SetB_metadata+text':
            feats_train_b, feats_test_b = pipe08.build_feature_set_b(train_t, test_t, feats_train_a, feats_test_a)
            X_tr, X_te = feats_train_b, feats_test_b
            cv_rho = pipe08.groupkfold_cv_setB(model_fn_for(MODEL_NAME, SEED), train_t, feats_train_a, y_train, groups_train)
        else:
            feats_train_c, feats_test_c = pipe08.build_feature_set_c(train_t, test_t, feats_train_a, feats_test_a)
            X_tr, X_te = feats_train_c, feats_test_c
            cv_rho = pipe08.groupkfold_cv_setC(model_fn_for(MODEL_NAME, SEED), train_t, feats_train_a, y_train, groups_train)

        test_rho, test_r, test_mae, test_r2 = pipe08.evaluate_test(model_fn_for(MODEL_NAME, SEED), X_tr, y_train, X_te, y_test)
        print(f"{wname}: CV Spearman={cv_rho:.4f}, Test Spearman={test_rho:.4f}")
        results.append({'weight_set': wname, 'cv_spearman': cv_rho, 'test_spearman': test_rho})

    results_df = pd.DataFrame(results)
    base_rho = results_df.loc[results_df.weight_set.str.startswith('goc'), 'test_spearman'].values[0]
    results_df['abs_diff_vs_goc'] = (results_df['test_spearman'] - base_rho).abs()
    print("\n=== Tom tat ===")
    print(results_df.to_string(index=False))
    results_df.to_csv(f'{RESULTS_DIR}/weight_sensitivity_creatordisjoint.csv', index=False)
    print(f"\nChenh lech Spearman kiem dinh toi da so voi bo trong so goc: {results_df['abs_diff_vs_goc'].max():.4f}")
    print(f"\nDa luu {RESULTS_DIR}/weight_sensitivity_creatordisjoint.csv")
