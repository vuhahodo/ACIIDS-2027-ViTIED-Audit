"""
Buoc 11b: Mo rong seed sensitivity (Buoc 11) sang DAY DU 15 cau hinh (5 model x 3 bo dac
trung), thay vi chi CatBoost tren Bo B/Bo C. Voi moi seed trong SEEDS, lap lai dung quy
trinh cua 08_full_creator_disjoint_pipeline.py: chia creator-disjoint 80/20, xay lai target,
Bo A/B/C tu dau tren train moi, roi danh gia ca GroupKFold CV (5 fold, refit TF-IDF rieng
moi fold cho Bo B) + test-set cho tung cau hinh, dung cac ham dung chung tu 08 (khong sao
chep logic).

Model random_state duoc gan bang chinh seed cua lan chia creator do (giong quy uoc da dung
o 11_seed_sensitivity.py), de moi lan chia la mot lan lap doc lap hoan chinh.
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostRegressor

import importlib.util


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pipe08 = load_module('pipe08', 'viralscore_full/08_full_creator_disjoint_pipeline.py')

SEEDS = [42, 123, 456, 789, 1010]
TEST_CREATOR_FRAC = 0.2
DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'


def model_fns_for_seed(seed):
    return {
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


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    creators_full = full_raw['user_name'].values

    all_results = []
    for seed in SEEDS:
        print(f"\n{'='*70}\n[seed={seed}] Chia creator moi + build target + features\n{'='*70}")
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=seed)
        tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
        new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
        new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)
        overlap = set(new_train_raw['user_name']) & set(new_test_raw['user_name'])
        assert len(overlap) == 0, "Loi: van con creator trung giua train/test moi!"

        n_train_creators = new_train_raw['user_name'].nunique()
        n_test_creators = new_test_raw['user_name'].nunique()
        print(f"  Train: {len(new_train_raw)} video / {n_train_creators} creator | "
              f"Test: {len(new_test_raw)} video / {n_test_creators} creator")

        tb_train = pipe08.build_viral_score(new_train_raw)
        tb_test = pipe08.build_viral_score(new_test_raw)
        share_median = tb_train['vid_nshare'].median()
        train_t, winsor_cap = pipe08.finalize_viral_score(tb_train, share_median, fit_winsor=True)
        test_t, _ = pipe08.finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False)
        y_train = train_t['viral_score']
        y_test = test_t['viral_score']
        groups_train = train_t['user_name'].values

        feats_train_a = pipe08.build_feature_set_a(train_t)
        feats_test_a = pipe08.build_feature_set_a(test_t)
        all_cols = sorted(set(feats_train_a.columns) | set(feats_test_a.columns))
        feats_train_a = feats_train_a.reindex(columns=all_cols, fill_value=0)
        feats_test_a = feats_test_a.reindex(columns=all_cols, fill_value=0)

        feats_train_b, feats_test_b = pipe08.build_feature_set_b(train_t, test_t, feats_train_a, feats_test_a)
        feats_train_c, feats_test_c = pipe08.build_feature_set_c(train_t, test_t, feats_train_a, feats_test_a)

        feature_sets = {
            'SetA_metadata': (feats_train_a, feats_test_a),
            'SetB_metadata+text': (feats_train_b, feats_test_b),
            'SetC_metadata+text+hook': (feats_train_c, feats_test_c),
        }

        model_fns = model_fns_for_seed(seed)
        for model_name, model_fn in model_fns.items():
            for fs_name in ['SetA_metadata']:
                X_tr, X_te = feature_sets[fs_name]
                cv_rho = pipe08.groupkfold_cv_generic(model_fn, X_tr, y_train, groups_train)
                test_rho, test_r, test_mae, test_r2 = pipe08.evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
                gap = cv_rho - test_rho
                print(f"  [seed={seed}] {model_name} {fs_name}: CV={cv_rho:.4f} Test={test_rho:.4f} Gap={gap:.4f}")
                all_results.append({'seed': seed, 'feature_set': fs_name, 'model': model_name,
                                     'cv_spearman': cv_rho, 'test_spearman': test_rho,
                                     'test_pearson': test_r, 'test_mae': test_mae, 'test_r2': test_r2,
                                     'generalization_gap': gap})

            cv_rho = pipe08.groupkfold_cv_setB(model_fn, train_t, feats_train_a, y_train, groups_train)
            X_tr, X_te = feature_sets['SetB_metadata+text']
            test_rho, test_r, test_mae, test_r2 = pipe08.evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
            gap = cv_rho - test_rho
            print(f"  [seed={seed}] {model_name} SetB_metadata+text (refit TF-IDF moi fold): "
                  f"CV={cv_rho:.4f} Test={test_rho:.4f} Gap={gap:.4f}")
            all_results.append({'seed': seed, 'feature_set': 'SetB_metadata+text', 'model': model_name,
                                 'cv_spearman': cv_rho, 'test_spearman': test_rho,
                                 'test_pearson': test_r, 'test_mae': test_mae, 'test_r2': test_r2,
                                 'generalization_gap': gap})

            cv_rho = pipe08.groupkfold_cv_setC(model_fn, train_t, feats_train_a, y_train, groups_train)
            X_tr, X_te = feature_sets['SetC_metadata+text+hook']
            test_rho, test_r, test_mae, test_r2 = pipe08.evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
            gap = cv_rho - test_rho
            print(f"  [seed={seed}] {model_name} SetC_metadata+text+hook (refit TF-IDF moi fold): "
                  f"CV={cv_rho:.4f} Test={test_rho:.4f} Gap={gap:.4f}")
            all_results.append({'seed': seed, 'feature_set': 'SetC_metadata+text+hook', 'model': model_name,
                                 'cv_spearman': cv_rho, 'test_spearman': test_rho,
                                 'test_pearson': test_r, 'test_mae': test_mae, 'test_r2': test_r2,
                                 'generalization_gap': gap})

    results_df = pd.DataFrame(all_results)
    results_df.to_csv(f'{RESULTS_DIR}/seed_sensitivity_full_raw.csv', index=False)

    summary = results_df.groupby(['feature_set', 'model']).agg(
        cv_spearman_mean=('cv_spearman', 'mean'), cv_spearman_std=('cv_spearman', 'std'),
        test_spearman_mean=('test_spearman', 'mean'), test_spearman_std=('test_spearman', 'std'),
        test_spearman_min=('test_spearman', 'min'), test_spearman_max=('test_spearman', 'max'),
        test_r2_mean=('test_r2', 'mean'), test_r2_std=('test_r2', 'std'),
        test_mae_mean=('test_mae', 'mean'),
        gap_mean=('generalization_gap', 'mean'),
    ).round(4).reset_index().sort_values('test_spearman_mean', ascending=False)

    print(f"\n{'='*70}\n=== TOM TAT: 15 cau hinh tren 5 seed ({SEEDS}) ===\n{'='*70}")
    print(summary.to_string(index=False))
    summary.to_csv(f'{RESULTS_DIR}/seed_sensitivity_full_summary.csv', index=False)

    print(f"\nDa luu {RESULTS_DIR}/seed_sensitivity_full_raw.csv va seed_sensitivity_full_summary.csv")
