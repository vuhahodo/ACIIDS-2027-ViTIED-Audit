"""
Buoc 11: Sensitivity theo seed phan chia creator - chay THAT (khong bia so).

Bai bao hien chi bao cao KET QUA TREN 1 LAN CHIA creator duy nhat (seed=42, dung o
08_full_creator_disjoint_pipeline.py). Script nay lap lai dung quy trinh do (split creator-
disjoint 80/20 + build target + Set B/Set C + CatBoost) tren 5 seed khac nhau, de dinh luong
phuong sai gan voi lua chon seed cu the, dung nhu review de xuat (nhung voi so lieu THAT).

Chi chay CatBoost (mo hinh manh nhat) tren Bo B va Bo C (2 cau hinh dan dau trong Bang 2),
khong chay lai toan bo 15 cau hinh de tiet kiem thoi gian.
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.impute import SimpleImputer
from scipy.stats import spearmanr, pearsonr
from sklearn.metrics import mean_absolute_error, r2_score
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


def make_catboost(seed):
    return CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                              random_state=seed, verbose=False)


def evaluate_test(model_fn, X_train, y_train, X_test, y_test):
    imputer = SimpleImputer(strategy='median')
    X_train_imp = imputer.fit_transform(X_train)
    X_test_imp = imputer.transform(X_test)
    model = model_fn()
    model.fit(X_train_imp, y_train)
    pred = model.predict(X_test_imp)
    rho, _ = spearmanr(y_test, pred)
    r, _ = pearsonr(y_test, pred)
    mae = mean_absolute_error(y_test, pred)
    r2 = r2_score(y_test, pred)
    return rho, r, mae, r2


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    creators_full = full_raw['user_name'].values

    results = []
    for seed in SEEDS:
        print(f"\n{'='*70}\n[seed={seed}] Chia creator moi + build target + features\n{'='*70}")
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=seed)
        tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
        new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
        new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)
        overlap = set(new_train_raw['user_name']) & set(new_test_raw['user_name'])
        assert len(overlap) == 0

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

        feats_train_a = pipe08.build_feature_set_a(train_t)
        feats_test_a = pipe08.build_feature_set_a(test_t)
        all_cols = sorted(set(feats_train_a.columns) | set(feats_test_a.columns))
        feats_train_a = feats_train_a.reindex(columns=all_cols, fill_value=0)
        feats_test_a = feats_test_a.reindex(columns=all_cols, fill_value=0)

        feats_train_b, feats_test_b = pipe08.build_feature_set_b(train_t, test_t, feats_train_a, feats_test_a)
        feats_train_c = pipe08.build_feature_set_c(train_t, feats_train_a)
        feats_test_c = pipe08.build_feature_set_c(test_t, feats_test_a)

        for fs_name, (X_tr, X_te) in [('SetB_metadata+text', (feats_train_b, feats_test_b)),
                                       ('SetC_metadata+hook', (feats_train_c, feats_test_c))]:
            rho, r, mae, r2 = evaluate_test(lambda: make_catboost(seed), X_tr, y_train, X_te, y_test)
            print(f"  [{fs_name}] CatBoost: Spearman={rho:.4f} R2={r2:.4f} MAE={mae:.4f}")
            results.append({'seed': seed, 'feature_set': fs_name, 'model': 'CatBoost',
                             'n_train_creators': n_train_creators, 'n_test_creators': n_test_creators,
                             'n_train_videos': len(new_train_raw), 'n_test_videos': len(new_test_raw),
                             'test_spearman': rho, 'test_pearson': r, 'test_mae': mae, 'test_r2': r2})

    results_df = pd.DataFrame(results)
    results_df.to_csv(f'{RESULTS_DIR}/seed_sensitivity_raw.csv', index=False)

    summary = results_df.groupby('feature_set').agg(
        spearman_mean=('test_spearman', 'mean'), spearman_std=('test_spearman', 'std'),
        spearman_min=('test_spearman', 'min'), spearman_max=('test_spearman', 'max'),
        r2_mean=('test_r2', 'mean'), r2_std=('test_r2', 'std'),
    ).round(4)
    print(f"\n{'='*70}\n=== TOM TAT: CatBoost tren 5 seed ({SEEDS}) ===\n{'='*70}")
    print(summary.to_string())
    summary.to_csv(f'{RESULTS_DIR}/seed_sensitivity_summary.csv')

    seed42_row_b = results_df[(results_df.seed == 42) & (results_df.feature_set == 'SetB_metadata+text')]
    seed42_row_c = results_df[(results_df.seed == 42) & (results_df.feature_set == 'SetC_metadata+hook')]
    print(f"\nDoi chieu voi Bang 2 (seed=42 dang bao cao trong bai): "
          f"SetB={seed42_row_b['test_spearman'].values[0]:.4f} (bai bao: 0.4994), "
          f"SetC={seed42_row_c['test_spearman'].values[0]:.4f} (bai bao: 0.4891)")

    print(f"\nDa luu {RESULTS_DIR}/seed_sensitivity_raw.csv va seed_sensitivity_summary.csv")
