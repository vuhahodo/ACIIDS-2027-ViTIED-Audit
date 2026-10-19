#!/usr/bin/env python3
"""Reviewer controls: independently permuted hook features and video-random CV."""
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.model_selection import KFold
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b12_upgraded_benchmark import (  # noqa: E402
    ART, DATA, SEEDS, target_pair, features,
)


def cat(seed):
    return CatBoostRegressor(iterations=500, depth=6, learning_rate=0.05,
        loss_function='RMSE', random_seed=seed, verbose=False, thread_count=-1)


def main():
    start = time.time()
    pool = pd.concat([pd.read_csv(DATA/'training_data.csv'), pd.read_csv(DATA/'streaming_data.csv')], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART/'SPLIT_MANIFEST.csv')
    hookdf = pd.read_csv(ART/'precomputed_hook_features.csv').set_index('row_id')
    hooks = hookdf.filter(regex=r'^hook_')
    hook_cols = list(hooks.columns)
    assert len(hook_cols) == 14
    noise_rows, random_rows = [], []

    # Control 1: paired Budget B vs. Budget D with the complete hook vectors
    # independently shuffled within outer train and test partitions.
    for seed in SEEDS:
        print(f'Noise-hook control seed {seed}', flush=True)
        split = manifest[f'split_seed_{seed}']
        itr = manifest.index[split == 'train'].to_numpy()
        ite = manifest.index[split == 'test'].to_numpy()
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        ytr, yte, *_ = target_pair(tr, te)
        mats = features(tr, te, hooks, seed)
        (xbtr, xbte), (xdtr, xdte) = mats['BUDGET_B'], mats['BUDGET_D']
        # Preserve each 14-dimensional hook row while breaking row-target alignment.
        rng = np.random.RandomState(seed+914)
        xdtr, xdte = xdtr.copy(), xdte.copy()
        xdtr.loc[:, hook_cols] = xdtr[hook_cols].iloc[rng.permutation(len(xdtr))].to_numpy()
        xdte.loc[:, hook_cols] = xdte[hook_cols].iloc[rng.permutation(len(xdte))].to_numpy()
        imp_b = SimpleImputer(strategy='median').fit(xbtr)
        pred_b = cat(seed).fit(imp_b.transform(xbtr), ytr).predict(imp_b.transform(xbte))
        imp_n = SimpleImputer(strategy='median').fit(xdtr)
        pred_n = cat(seed).fit(imp_n.transform(xdtr), ytr).predict(imp_n.transform(xdte))
        rho_b = float(spearmanr(yte, pred_b).statistic)
        rho_n = float(spearmanr(yte, pred_n).statistic)
        noise_rows.append({'seed': seed, 'rho_budget_b': rho_b, 'rho_noise_hook_d': rho_n,
                           'delta_noise_d_minus_b': rho_n-rho_b})

    # Control 2: conventional shuffled-video five-fold CV; transformations remain fold-local.
    # Compare with existing five-seed group-held-out predictions using identical estimators.
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    for fold, (itr, ite) in enumerate(kf.split(pool), start=1):
        print(f'Video-random fold {fold}/5', flush=True)
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        train_creators = set(tr.user_name)
        seen_test_fraction = float(te.user_name.isin(train_creators).mean())
        ytr, yte, *_ = target_pair(tr, te)
        xtr, xte = features(tr, te, hooks, 1000+fold)['BUDGET_D']
        imp = SimpleImputer(strategy='median').fit(xtr)
        xa, xb = imp.transform(xtr), imp.transform(xte)
        models = {
            'CatBoost': cat(1000+fold),
            'RandomForest': RandomForestRegressor(n_estimators=200, max_depth=12,
                min_samples_leaf=5, random_state=1000+fold, n_jobs=-1),
        }
        for name, model in models.items():
            pred = model.fit(xa, ytr).predict(xb)
            random_rows.append({'fold': fold, 'model': name,
                'spearman': float(spearmanr(yte, pred).statistic),
                'test_fraction_creators_seen_in_train': seen_test_fraction,
                'train_creators': len(train_creators), 'test_creators': te.user_name.nunique()})

    noise = pd.DataFrame(noise_rows)
    random = pd.DataFrame(random_rows)
    noise.to_csv(ART/'NOISE_HOOK_CONTROL.csv', index=False)
    random.to_csv(ART/'VIDEO_RANDOM_5FOLD_CONTROL.csv', index=False)
    disjoint = pd.read_csv(ART/'UPGRADED_PRIMARY_RESULTS.csv')
    aligned_cb = disjoint[(disjoint.model == 'CatBoost') & disjoint.budget.isin(['BUDGET_B','BUDGET_D'])].pivot(
        index='seed', columns='budget', values='spearman')
    noise = noise.set_index('seed')
    noise['aligned_hook_delta_d_minus_b'] = aligned_cb.BUDGET_D-aligned_cb.BUDGET_B
    noise['aligned_minus_noise_delta'] = noise.aligned_hook_delta_d_minus_b-noise.delta_noise_d_minus_b
    noise.reset_index().to_csv(ART/'NOISE_HOOK_CONTROL.csv', index=False)
    summary = []
    for model in ['CatBoost', 'RandomForest']:
        rvals = random[random.model == model].spearman
        dvals = disjoint[(disjoint.model == model) & (disjoint.budget == 'BUDGET_D')].spearman
        gap = float(rvals.mean()-dvals.mean())
        summary.append({'model': model, 'video_random_mean_rho': float(rvals.mean()),
            'video_random_sd': float(rvals.std(ddof=1)), 'creator_disjoint_mean_rho': float(dvals.mean()),
            'creator_disjoint_sd': float(dvals.std(ddof=1)), 'absolute_gap': gap,
            'relative_gap_percent_of_disjoint': 100*gap/float(dvals.mean()),
            'mean_test_fraction_creators_seen_in_train': float(random[random.model == model].test_fraction_creators_seen_in_train.mean())})
    summary_df = pd.DataFrame(summary)
    summary_df.to_csv(ART/'VIDEO_RANDOM_VS_CREATOR_DISJOINT_CONTROL.csv', index=False)
    lines = ['# Reviewer controls', '',
        '## Permuted-hook negative control',
        'Within each creator-disjoint outer split, the full 14-dimensional hook rows were independently permuted across the training partition and across the held-out partition. The original joint distribution among hook descriptors is retained, but row-level alignment with outcomes is destroyed. Budget B and Budget D with permuted hooks were then fit/evaluated on the same split.',
        f'Mean D(noise hooks)-B paired Spearman change: {noise.delta_noise_d_minus_b.mean():+.4f} (SD across five outer splits {noise.delta_noise_d_minus_b.std(ddof=1):.4f}; range {noise.delta_noise_d_minus_b.min():+.4f} to {noise.delta_noise_d_minus_b.max():+.4f}). The aligned-hook D-B change on the same five seeds averaged {noise.aligned_hook_delta_d_minus_b.mean():+.4f}; aligned minus permuted difference averaged {noise.aligned_minus_noise_delta.mean():+.4f}. The permuted-hook result is attenuated, but it is not zero, so this single-permutation control does not fully exclude finite-sample or extra-feature effects and does not meet a literal zero-gain criterion.', '',
        '## Video-random five-fold vs. creator-disjoint evaluation',
        'Video-random KFold used shuffle=True, random_state=42, with fold-local target construction, text transforms, and model fitting. Creator-disjoint means are from the five frozen GroupShuffleSplit predictions. Relative gap is (video-random mean rho - creator-disjoint mean rho)/creator-disjoint mean rho. This cross-protocol gap is an optimism diagnostic, not a causal estimate of leakage.',
        '| Model | Video-random rho (mean/SD) | Creator-disjoint Budget D rho (mean/SD) | Absolute gap | Relative gap | Test videos from creators seen in train |',
        '|---|---:|---:|---:|---:|---:|']
    for _, r in summary_df.iterrows():
        lines.append(f'| {r.model} | {r.video_random_mean_rho:.4f}/{r.video_random_sd:.4f} | {r.creator_disjoint_mean_rho:.4f}/{r.creator_disjoint_sd:.4f} | {r.absolute_gap:+.4f} | {r.relative_gap_percent_of_disjoint:+.1f}% | {r.mean_test_fraction_creators_seen_in_train:.1%} |')
    lines += ['', '## Raw records', '- `NOISE_HOOK_CONTROL.csv`', '- `VIDEO_RANDOM_5FOLD_CONTROL.csv`', '- `VIDEO_RANDOM_VS_CREATOR_DISJOINT_CONTROL.csv`', '']
    (ART/'REVIEWER_CONTROLS_REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
    print('\nNoise control:\n', noise.to_string(index=False), '\n\nProtocol comparison:\n', summary_df.to_string(index=False),
          f'\nCompleted in {(time.time()-start)/60:.1f} min.', flush=True)


if __name__ == '__main__':
    main()
