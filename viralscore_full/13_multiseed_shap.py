"""
Buoc 13: SHAP theo nhom cho Random Forest + Bo C, lap lai tren ca 5 lan chia creator
(khong chi seed=42), theo de xuat phan bien: kiem tra do on dinh cua ty trong
dong gop tung nhom SHAP va thu hang cac dac trung qua nhieu lan chia.

Cho moi seed: chia lai creator-disjoint 80/20, xay lai target + Bo A/Bo C, fit
Random Forest tren Bo C, tinh SHAP TreeExplainer tren tap kiem dinh, gom theo nhom.
Luu ket qua tho + tom tat TB/std qua 5 seed. Rieng seed=42 (lan chia bao cao
chinh), them bieu do SHAP summary (beeswarm) o cap do dac trung don le.
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.impute import SimpleImputer
import shap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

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
OUT_DIR = 'viralscore_full/paper_figures'


def categorize(f):
    if f.startswith('hook_'):
        return 'Hook (5s đầu)'
    if f.startswith('caption_svd_') or f.startswith('hashtag_svd_'):
        return 'Text (caption/hashtag)'
    if f in ['post_hour', 'post_day_num', 'is_weekend', 'post_hour_sin', 'post_hour_cos']:
        return 'Timing'
    if f in ['music_nused', 'log_music_nused', 'music_originality']:
        return 'Music'
    if f in ['vid_duration_sec']:
        return 'Kỹ thuật Video/Nội dung'
    return 'Other'


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    creators_full = full_raw['user_name'].values

    all_group_rows = []
    all_feature_rows = []
    pooled_shap_values = []
    pooled_X_te_imp = []

    for seed in SEEDS:
        print(f"\n{'='*70}\n[seed={seed}] SHAP Random Forest + Bo C\n{'='*70}")
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=seed)
        tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
        new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
        new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)
        assert len(set(new_train_raw['user_name']) & set(new_test_raw['user_name'])) == 0

        tb_train = pipe08.build_viral_score(new_train_raw)
        tb_test = pipe08.build_viral_score(new_test_raw)
        share_median = tb_train['vid_nshare'].median()
        train_t, winsor_cap = pipe08.finalize_viral_score(tb_train, share_median, fit_winsor=True)
        test_t, _ = pipe08.finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False)
        y_train = train_t['viral_score']

        feats_train_a = pipe08.build_feature_set_a(train_t)
        feats_test_a = pipe08.build_feature_set_a(test_t)
        all_cols = sorted(set(feats_train_a.columns) | set(feats_test_a.columns))
        feats_train_a = feats_train_a.reindex(columns=all_cols, fill_value=0)
        feats_test_a = feats_test_a.reindex(columns=all_cols, fill_value=0)

        feats_train_c, feats_test_c = pipe08.build_feature_set_c(train_t, test_t, feats_train_a, feats_test_a)

        imputer = SimpleImputer(strategy='median')
        X_tr_imp = pd.DataFrame(imputer.fit_transform(feats_train_c), columns=feats_train_c.columns)
        X_te_imp = pd.DataFrame(imputer.transform(feats_test_c), columns=feats_test_c.columns)

        model = pipe08.RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                             random_state=seed, n_jobs=-1)
        model.fit(X_tr_imp, y_train)
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_te_imp)
        mean_abs_shap = np.abs(shap_values).mean(axis=0)
        importance_df = pd.DataFrame({'feature': X_te_imp.columns, 'mean_abs_shap': mean_abs_shap})
        importance_df['group'] = importance_df['feature'].apply(categorize)
        importance_df['rank'] = importance_df['mean_abs_shap'].rank(ascending=False, method='first').astype(int)
        importance_df['seed'] = seed
        all_feature_rows.append(importance_df)

        group_importance = importance_df.groupby('group')['mean_abs_shap'].sum().sort_values(ascending=False)
        group_pct = (group_importance / group_importance.sum() * 100).round(2)
        print(group_pct)
        for grp, pct in group_pct.items():
            all_group_rows.append({'seed': seed, 'group': grp, 'pct': pct})

        pooled_shap_values.append(shap_values)
        pooled_X_te_imp.append(X_te_imp)

    group_raw_df = pd.DataFrame(all_group_rows)
    group_raw_df.to_csv(f'{RESULTS_DIR}/shap_group_multiseed_raw.csv', index=False)

    group_summary = group_raw_df.groupby('group')['pct'].agg(['mean', 'std', 'min', 'max']).round(2) \
        .sort_values('mean', ascending=False)
    print(f"\n{'='*70}\n=== TOM TAT: Ty trong SHAP theo nhom, TB/std qua 5 seed ===\n{'='*70}")
    print(group_summary.to_string())
    group_summary.to_csv(f'{RESULTS_DIR}/shap_group_multiseed_summary.csv')

    feature_raw_df = pd.concat(all_feature_rows, ignore_index=True)
    feature_raw_df.to_csv(f'{RESULTS_DIR}/shap_feature_multiseed_raw.csv', index=False)

    # On dinh thu hang: voi moi dac trung, TB hang + so lan lot top-15 qua 5 seed
    rank_stats = feature_raw_df.groupby('feature').agg(
        mean_rank=('rank', 'mean'), std_rank=('rank', 'std'),
        n_top15=('rank', lambda r: (r <= 15).sum()),
        mean_abs_shap=('mean_abs_shap', 'mean'),
    ).sort_values('mean_rank').round(2)
    rank_stats.to_csv(f'{RESULTS_DIR}/shap_feature_rank_stability.csv')
    print(f"\n=== 15 dac trung co hang trung binh thap nhat (on dinh nhat) qua 5 seed ===")
    print(rank_stats.head(15).to_string())

    # Beeswarm summary plot: gop SHAP values cua CA 5 seed (moi seed la mot tap
    # video kiem dinh khac nhau, khong trung lap vi creator-disjoint), thay vi
    # chi dung mot lan chia dai dien duy nhat.
    pooled_shap_values = np.concatenate(pooled_shap_values, axis=0)
    pooled_X_te_imp = pd.concat(pooled_X_te_imp, axis=0, ignore_index=True)
    plt.rcParams.update({'font.size': 10})
    shap.summary_plot(pooled_shap_values, pooled_X_te_imp, show=False, max_display=15)
    plt.tight_layout()
    plt.savefig(f'{OUT_DIR}/figure3b_shap_beeswarm.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"\nBeeswarm gop {pooled_X_te_imp.shape[0]} video tu ca 5 lan chia creator.")
    print(f"Da luu {RESULTS_DIR}/shap_group_multiseed_raw.csv, shap_group_multiseed_summary.csv, "
          f"shap_feature_multiseed_raw.csv, shap_feature_rank_stability.csv, va {OUT_DIR}/figure3b_shap_beeswarm.png")
