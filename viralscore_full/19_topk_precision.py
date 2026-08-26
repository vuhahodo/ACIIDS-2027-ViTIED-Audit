"""
Buoc 19: Tinh Precision@Top10% nhu mot metric bo tro (xem ghi chu o Muc 2.4 cua bai bao),
tren dung 15 cau hinh (5 model x 3 bo dac trung) va 5 lan chia creator-disjoint (seed
42/123/456/789/1010) da dung cho Bang 2, tai su dung cac ham build target/feature va
split tu 08_full_creator_disjoint_pipeline.py (khong sao chep logic).

Precision@Top10%: voi n = round(0.1 * len(test)), lay tap Top-n video theo Viral Score
THUC TE tren tap kiem dinh va tap Top-n video theo Viral Score DU DOAN; Precision =
|giao| / n. Vi hai tap co cung kich thuoc n, Precision@Top10% = Recall@Top10% =
F1@Top10% trong dinh nghia nay (dong nhat voi mo ta o Muc 2.4).
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.impute import SimpleImputer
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
TOP_FRAC = 0.10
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


def precision_at_topk(y_true, y_pred, top_frac=TOP_FRAC):
    """Precision@TopK% voi threshold la Top-n theo gia tri THUC TE tren chinh tap kiem dinh
    (option 'percentile cua Viral Score thuc te o tap kiem dinh' neu trong Muc 2.4)."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    n = len(y_true)
    k = max(1, round(top_frac * n))
    true_top = set(np.argsort(-y_true)[:k])
    pred_top = set(np.argsort(-y_pred)[:k])
    return len(true_top & pred_top) / k, k


def evaluate_test_topk(model_fn, X_train, y_train, X_test, y_test):
    imputer = SimpleImputer(strategy='median')
    X_train_imp = imputer.fit_transform(X_train)
    X_test_imp = imputer.transform(X_test)
    model = model_fn()
    model.fit(X_train_imp, y_train)
    pred = model.predict(X_test_imp)
    precision, k = precision_at_topk(y_test, pred)
    return precision, k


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
        feats_train_c, feats_test_c = pipe08.build_feature_set_c(train_t, test_t, feats_train_a, feats_test_a)

        feature_sets = {
            'SetA_metadata': (feats_train_a, feats_test_a),
            'SetB_metadata+text': (feats_train_b, feats_test_b),
            'SetC_metadata+text+hook': (feats_train_c, feats_test_c),
        }

        model_fns = model_fns_for_seed(seed)
        for model_name, model_fn in model_fns.items():
            for fs_name, (X_tr, X_te) in feature_sets.items():
                precision, k = evaluate_test_topk(model_fn, X_tr, y_train, X_te, y_test)
                print(f"  [seed={seed}] {model_name} {fs_name}: Precision@Top10%={precision:.4f} (n_top={k})")
                all_results.append({'seed': seed, 'feature_set': fs_name, 'model': model_name,
                                     'n_test': len(y_test), 'n_top': k, 'precision_at_top10pct': precision})

    results_df = pd.DataFrame(all_results)
    results_df.to_csv(f'{RESULTS_DIR}/topk_precision_raw.csv', index=False)

    summary = results_df.groupby(['feature_set', 'model']).agg(
        precision_mean=('precision_at_top10pct', 'mean'),
        precision_std=('precision_at_top10pct', 'std'),
        precision_min=('precision_at_top10pct', 'min'),
        precision_max=('precision_at_top10pct', 'max'),
    ).round(4).reset_index().sort_values('precision_mean', ascending=False)

    print(f"\n{'='*70}\n=== TOM TAT: Precision@Top10% tren 15 cau hinh x 5 seed ({SEEDS}) ===\n{'='*70}")
    print(summary.to_string(index=False))
    summary.to_csv(f'{RESULTS_DIR}/topk_precision_summary.csv', index=False)

    print(f"\nDa luu {RESULTS_DIR}/topk_precision_raw.csv va topk_precision_summary.csv")
