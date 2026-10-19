#!/usr/bin/env python3
"""Recompute upgraded CatBoost ablation, grouped permutation, TreeSHAP and hook modalities."""
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from catboost import CatBoostRegressor, Pool
from sklearn.impute import SimpleImputer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b12_upgraded_benchmark import (  # noqa: E402
    ART, DATA, SEEDS, target_pair, features,
)

MODALITIES = {
    # Exact stored schema. The first block includes on-screen text and is not pure audio.
    'Audio/presence cues (includes on-screen text)': [
        'hook_has_speech', 'hook_has_onscreen_text', 'hook_has_music',
        'hook_has_sfx', 'hook_has_ambient', 'hook_has_voice'],
    'Visual dynamics': ['hook_n_scene_changes', 'hook_n_camera_moves', 'hook_scene_change_rate'],
    'Linguistic pacing': ['hook_n_speech_segments', 'hook_n_text_segments',
        'hook_speech_word_count', 'hook_text_char_count', 'hook_avg_words_per_speech_seg'],
}
GROUPS = {
    'Duration': ['vid_duration_sec'],
    'Hook (14)': sum(MODALITIES.values(), []),
    'Temporal (5)': ['post_hour', 'post_hour_sin', 'post_hour_cos', 'post_day_num', 'is_weekend'],
    'Text SVD (20)': [*[f'caption_svd_{i}' for i in range(10)], *[f'hashtag_svd_{i}' for i in range(10)]],
}


def fit_model(x, y, seed):
    model = CatBoostRegressor(iterations=500, depth=6, learning_rate=0.05,
        loss_function='RMSE', random_seed=seed, verbose=False, thread_count=-1)
    return model.fit(x, y)


def main():
    t0 = time.time()
    pool = pd.concat([pd.read_csv(DATA/'training_data.csv'), pd.read_csv(DATA/'streaming_data.csv')], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART/'SPLIT_MANIFEST.csv')
    hookdf = pd.read_csv(ART/'precomputed_hook_features.csv').set_index('row_id')
    hooks = hookdf.filter(regex=r'^hook_')
    assert set(sum(MODALITIES.values(), [])) == set(hooks.columns) and len(hooks.columns) == 14
    modality_rows, ablation_rows, permutation_rows, shap_rows = [], [], [], []

    for seed in SEEDS:
        print(f'B13 seed {seed}: fit and explain upgraded CatBoost D', flush=True)
        split = manifest[f'split_seed_{seed}']
        itrain = manifest.index[split == 'train'].to_numpy()
        itest = manifest.index[split == 'test'].to_numpy()
        tr, te = pool.iloc[itrain].copy(), pool.iloc[itest].copy()
        ytr, yte, _, _, _, _, _, _ = target_pair(tr, te)
        xtr, xte = features(tr, te, hooks, seed)['BUDGET_D']
        imputer = SimpleImputer(strategy='median').fit(xtr)
        xa, xb = imputer.transform(xtr), imputer.transform(xte)
        names = list(xtr.columns)
        full = fit_model(xa, ytr, seed)
        full_pred = full.predict(xb)
        full_rho = float(spearmanr(yte, full_pred).statistic)

        # Mean absolute exact TreeSHAP on each held-out creator-disjoint test fold.
        shap_vals = full.get_feature_importance(data=Pool(xb, label=yte), type='ShapValues')[:, :-1]
        for j, name in enumerate(names):
            shap_rows.append({'seed': seed, 'feature': name, 'feature_group':
                ('Text_SVD' if name.startswith(('caption_', 'hashtag_')) else
                 'Hook' if name.startswith('hook_') else
                 'Duration' if name == 'vid_duration_sec' else 'Temporal'),
                'mean_abs_shap': float(np.abs(shap_vals[:, j]).mean())})

        # Retrained ablation of the established four feature groups and each hook modality.
        all_drop = {**GROUPS, **MODALITIES}
        for group, cols in all_drop.items():
            keep = [i for i, name in enumerate(names) if name not in cols]
            reduced = fit_model(xa[:, keep], ytr, seed)
            rho = float(spearmanr(yte, reduced.predict(xb[:, keep])).statistic)
            row = {'seed': seed, 'group': group, 'rho_full': full_rho,
                   'rho_ablated': rho, 'delta_rho': rho-full_rho}
            (modality_rows if group in MODALITIES else ablation_rows).append(row)

        # Frozen-weight group permutation; all columns in a group share the same row permutation.
        rng = np.random.RandomState(seed + 7013)
        for group, cols in GROUPS.items():
            idx = [i for i, name in enumerate(names) if name in cols]
            deltas = []
            for _ in range(20):
                perm = rng.permutation(len(xb))
                xp = xb.copy()
                xp[:, idx] = xb[perm][:, idx]
                deltas.append(float(spearmanr(yte, full.predict(xp)).statistic-full_rho))
            permutation_rows.append({'seed': seed, 'group': group, 'delta_rho': float(np.mean(deltas)),
                                     'sd_permutations': float(np.std(deltas, ddof=1)),
                                     'per_feature_delta': float(np.mean(deltas)/len(idx))})

    ab = pd.DataFrame(ablation_rows)
    mo = pd.DataFrame(modality_rows)
    pe = pd.DataFrame(permutation_rows)
    sh = pd.DataFrame(shap_rows)
    ab.to_csv(ART/'UPGRADED_ABLATION_RESULTS.csv', index=False)
    mo.to_csv(ART/'HOOK_MODALITY_ABLATION.csv', index=False)
    pe.to_csv(ART/'UPGRADED_GROUP_PERMUTATION.csv', index=False)
    sh.to_csv(ART/'UPGRADED_SHAP_FEATURE_VALUES.csv', index=False)

    # Same aggregation as the earlier report: per-seed mean |SHAP| by group, then sum/normalize.
    seed_group = sh.groupby(['seed','feature_group']).mean_abs_shap.sum().reset_index()
    group_summary = seed_group.groupby('feature_group').mean_abs_shap.agg(['mean','std']).reset_index()
    total = group_summary['mean'].sum()
    group_summary['relative_share_pct'] = group_summary['mean']/total*100
    group_summary.to_csv(ART/'UPGRADED_SHAP_GROUP_IMPORTANCE.csv', index=False)
    hook_sh = sh[sh.feature_group == 'Hook'].groupby(['seed','feature']).mean_abs_shap.mean().reset_index()
    modality_features = {v: k for k, vs in MODALITIES.items() for v in vs}
    hook_sh['modality'] = hook_sh.feature.map(modality_features)
    modality_sh = hook_sh.groupby(['seed','modality']).mean_abs_shap.sum().reset_index()
    modality_sh.to_csv(ART/'HOOK_MODALITY_SHAP.csv', index=False)
    print('\nGroup ablation means (delta rho vs full):\n', ab.groupby('group').delta_rho.agg(['mean','std']).round(4).to_string(), flush=True)
    print('\nHook modality ablation means (delta rho vs full):\n', mo.groupby('group').delta_rho.agg(['mean','std']).round(4).to_string(), flush=True)
    print('\nTreeSHAP shares:\n', group_summary.round(4).to_string(index=False), flush=True)
    print('\nModality TreeSHAP totals:\n', modality_sh.groupby('modality').mean_abs_shap.mean().sort_values(ascending=False).round(4).to_string(), flush=True)
    print('\nGrouped permutation means:\n', pe.groupby('group').delta_rho.agg(['mean','std']).round(4).to_string(), flush=True)
    print(f'B13 completed in {(time.time()-t0)/60:.1f} min.', flush=True)


if __name__ == '__main__':
    main()
