#!/usr/bin/env python3
"""B12: nested creator-grouped Ridge and train-fold PCA target sensitivity."""
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ART = ROOT / 'paper_upgrade' / 'artifacts'
DATA = ROOT / 'data'
SEEDS = [42, 123, 456, 789, 1010]
WEIGHTS = {'vid_nview': 1., 'vid_nlike': 3., 'vid_ncomment': 5., 'vid_nshare': 7., 'vid_nsave': 4.}
COUNTS = list(WEIGHTS)
BUDGETS = ['BUDGET_A', 'BUDGET_B', 'BUDGET_C', 'BUDGET_D']
ALPHAS = np.logspace(-3, 3, 20)


def target_pair(train, test):
    """Fit heuristic and standardized-log PC1 targets using outer train only."""
    median_share = train['vid_nshare'].dropna().median()
    def heuristic(d):
        w = sum(weight * (d[col].fillna(median_share) if col == 'vid_nshare' else d[col].fillna(0))
                for col, weight in WEIGHTS.items())
        return w
    wtr, wte = heuristic(train), heuristic(test)
    cap = np.nanpercentile(wtr, 99)
    age_tr = pd.to_numeric(train['vid_existtime_hrs'], errors='coerce').clip(lower=1).to_numpy()
    age_te = pd.to_numeric(test['vid_existtime_hrs'], errors='coerce').clip(lower=1).to_numpy()
    ytr = np.log1p(np.minimum(wtr, cap) / age_tr)
    yte = np.log1p(np.minimum(wte, cap) / age_te)

    raw_tr = np.log1p(train[COUNTS].apply(pd.to_numeric, errors='coerce').clip(lower=0))
    raw_te = np.log1p(test[COUNTS].apply(pd.to_numeric, errors='coerce').clip(lower=0))
    med = raw_tr.median()
    zscaler = StandardScaler().fit(raw_tr.fillna(med))
    ztr = zscaler.transform(raw_tr.fillna(med))
    zte = zscaler.transform(raw_te.fillna(med))
    pca = PCA(n_components=1, random_state=0).fit(ztr)
    load = pca.components_[0].copy()
    # Fix the arbitrary PCA sign so larger aggregate standardized interactions map upward.
    if load.sum() < 0:
        load *= -1
    score_tr = ztr @ load
    score_te = zte @ load
    # Standardize PC1 scores using outer-training statistics, then define the
    # alternative log-rate as a linear log interaction score minus log exposure.
    score_mean = score_tr.mean()
    score_sd = score_tr.std(ddof=0)
    if not np.isfinite(score_sd) or score_sd == 0:
        score_sd = 1.0
    s_tr = (score_tr - score_mean) / score_sd
    s_te = (score_te - score_mean) / score_sd
    yp_tr = s_tr - np.log(age_tr)
    yp_te = s_te - np.log(age_te)
    return ytr, yte, yp_tr, yp_te, load, float(pca.explained_variance_ratio_[0]), wtr, wte


def features(train, test, hooks, seed):
    """Fit text vectorizers/SVD on train only; return all four budgets."""
    def metadata(d):
        m = pd.DataFrame(index=d.index)
        m['vid_duration_sec'] = pd.to_numeric(d['vid_duration_sec'], errors='coerce')
        hour = pd.to_numeric(d['post_hour'], errors='coerce')
        m['post_hour_sin'] = np.sin(2*np.pi*hour/24.)
        m['post_hour_cos'] = np.cos(2*np.pi*hour/24.)
        day = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6}
        m['post_day_num'] = d['post_day'].map(day).fillna(0)
        m['is_weekend'] = m['post_day_num'].isin([5, 6]).astype(int)
        m['post_hour'] = hour
        return m
    mt, mv = metadata(train), metadata(test)
    texts = [('vid_desc_clean', 'caption_svd'), ('vid_hashtags_normalized', 'hashtag_svd')]
    tt, tv = [], []
    for col, prefix in texts:
        tr_text = train[col].fillna('').astype(str)
        te_text = test[col].fillna('').astype(str)
        vectorizer = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        try:
            sparse_tr = vectorizer.fit_transform(tr_text)
            sparse_te = vectorizer.transform(te_text)
            svd = TruncatedSVD(n_components=min(10, sparse_tr.shape[1]-1), random_state=seed)
            a, b = svd.fit_transform(sparse_tr), svd.transform(sparse_te)
        except ValueError:
            a, b = np.zeros((len(train), 10)), np.zeros((len(test), 10))
        if a.shape[1] < 10:
            a = np.pad(a, ((0, 0), (0, 10-a.shape[1])))
            b = np.pad(b, ((0, 0), (0, 10-b.shape[1])))
        names = [f'{prefix}_{i}' for i in range(10)]
        tt.append(pd.DataFrame(a, columns=names, index=train.index))
        tv.append(pd.DataFrame(b, columns=names, index=test.index))
    text_tr, text_te = pd.concat(tt, axis=1), pd.concat(tv, axis=1)
    hk_tr, hk_te = hooks.loc[train.index], hooks.loc[test.index]
    return {
        'BUDGET_A': (mt, mv),
        'BUDGET_B': (pd.concat([mt, text_tr], axis=1), pd.concat([mv, text_te], axis=1)),
        'BUDGET_C': (pd.concat([mt, hk_tr], axis=1), pd.concat([mv, hk_te], axis=1)),
        'BUDGET_D': (pd.concat([mt, text_tr, hk_tr], axis=1), pd.concat([mv, text_te, hk_te], axis=1)),
    }


def grouped_ridge_alpha(train, y, groups, hooks, seed, budget):
    """Nested GroupKFold: every imputer, scaler, TF-IDF and SVD sees inner-train only."""
    cv = GroupKFold(n_splits=5)
    fold_mats = []
    for itr, iva in cv.split(train, y, groups):
        a, b = train.iloc[itr], train.iloc[iva]
        mats = features(a, b, hooks, seed)
        xtr, xva = mats[budget]
        imp = SimpleImputer(strategy='median').fit(xtr)
        xa, xb = imp.transform(xtr), imp.transform(xva)
        scaler = StandardScaler().fit(xa)
        fold_mats.append((scaler.transform(xa), scaler.transform(xb), np.asarray(y)[itr], np.asarray(y)[iva]))
    scores = []
    for alpha in ALPHAS:
        vals = []
        for xa, xb, ya, yv in fold_mats:
            pred = Ridge(alpha=float(alpha)).fit(xa, ya).predict(xb)
            vals.append(spearmanr(yv, pred).statistic)
        scores.append(np.nanmean(vals))
    return float(ALPHAS[int(np.nanargmax(scores))]), float(np.nanmax(scores))


def main():
    start = time.time()
    ART.mkdir(parents=True, exist_ok=True)
    train_src = pd.read_csv(DATA / 'training_data.csv')
    stream_src = pd.read_csv(DATA / 'streaming_data.csv')
    pool = pd.concat([train_src, stream_src], ignore_index=True)
    pool['row_id'] = np.arange(len(pool))
    manifest = pd.read_csv(ART / 'SPLIT_MANIFEST.csv')
    assert len(pool) == 7046 and pool.user_name.nunique() == 358
    assert np.array_equal(pool.row_id, manifest.row_id)
    assert np.array_equal(pool.vid_id.astype(str), manifest.vid_id.astype(str))
    hookdf = pd.read_csv(ART / 'precomputed_hook_features.csv').set_index('row_id')
    hooks = hookdf.filter(regex=r'^hook_')
    assert len(hooks.columns) == 14
    for seed in SEEDS:
        col = f'split_seed_{seed}'
        trc = set(manifest.loc[manifest[col] == 'train', 'user_name'])
        tec = set(manifest.loc[manifest[col] == 'test', 'user_name'])
        assert not trc & tec

    predictions, metrics, loading_rows, corr_rows, alpha_rows = [], [], [], [], []
    for seed in SEEDS:
        print(f'B12 seed {seed}: preparing outer fold', flush=True)
        col = f'split_seed_{seed}'
        train_idx = manifest.index[manifest[col] == 'train'].to_numpy()
        test_idx = manifest.index[manifest[col] == 'test'].to_numpy()
        tr, te = pool.loc[train_idx].copy(), pool.loc[test_idx].copy()
        ytr, yte, pytr, pyte, loads, evr, wtr, wte = target_pair(tr, te)
        rho = spearmanr(yte, pyte).statistic
        pr = pearsonr(yte, pyte).statistic
        corr_rows.append({'seed': seed, 'pearson_r': pr, 'spearman_rho': rho, 'pc1_explained_variance': evr})
        for name, val in zip(COUNTS, loads):
            loading_rows.append({'seed': seed, 'interaction': name, 'pc1_loading': val, 'pc1_explained_variance': evr})
        # Outer transforms use outer-train only and serve trees and final Ridge fit.
        outer = features(tr, te, hooks, seed)
        for budget, (xtr, xte) in outer.items():
            imp = SimpleImputer(strategy='median').fit(xtr)
            xa, xb = imp.transform(xtr), imp.transform(xte)
            scaler = StandardScaler().fit(xa)
            xas, xbs = scaler.transform(xa), scaler.transform(xb)
            for target_name, target_tr, target_te in [('PRIMARY', ytr, yte), ('PCA', pytr, pyte)]:
                alpha, cv_rho = grouped_ridge_alpha(tr, target_tr, tr.user_name.to_numpy(), hooks, seed, budget)
                ridge = Ridge(alpha=alpha).fit(xas, target_tr)
                ridge_pred = ridge.predict(xbs)
                alpha_rows.append({'seed': seed, 'target': target_name, 'budget': budget, 'alpha': alpha, 'inner_group_cv_mean_spearman': cv_rho})
                model_specs = {
                    'Ridge': ridge_pred,
                    'RandomForest': RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_leaf=5,
                        random_state=seed, n_jobs=-1).fit(xa, target_tr).predict(xb),
                    'CatBoost': CatBoostRegressor(iterations=500, depth=6, learning_rate=0.05,
                        loss_function='RMSE', random_seed=seed, verbose=False, thread_count=-1).fit(xa, target_tr).predict(xb),
                }
                yy = target_te
                for model, pred in model_specs.items():
                    for ix, (yt, yp) in enumerate(zip(yy, pred)):
                        predictions.append({'row_id': int(test_idx[ix]), 'vid_id': str(te.iloc[ix].vid_id),
                            'user_name': te.iloc[ix].user_name, 'seed': seed, 'model': model,
                            'budget': budget, 'y_true': float(yt), 'y_pred': float(yp), 'target': target_name})
                    metrics.append({'seed': seed, 'target': target_name, 'budget': budget, 'model': model,
                                    'spearman': float(spearmanr(yy, pred).statistic)})
            print(f'  completed {budget}', flush=True)

    pred_df = pd.DataFrame(predictions)
    for target_name, out_name in [('PRIMARY', 'UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv'),
                                  ('PCA', 'PCA_TARGET_ROW_LEVEL_PREDICTIONS.csv')]:
        p = pred_df[pred_df.target == target_name].drop(columns='target')
        p.to_csv(ART / out_name, index=False)
    pd.DataFrame(metrics).to_csv(ART / 'UPGRADED_BENCHMARK_METRICS.csv', index=False)
    pd.DataFrame(loading_rows).to_csv(ART / 'PCA_TARGET_LOADINGS.csv', index=False)
    pd.DataFrame(corr_rows).to_csv(ART / 'PCA_TARGET_CORRELATIONS.csv', index=False)
    pd.DataFrame(alpha_rows).to_csv(ART / 'STANDARDIZED_RIDGE_ALPHA_SELECTION.csv', index=False)

    from paper_upgrade.benchmark_scripts import task_b09_inference_consistency as b09
    for target_name, fn in [('PRIMARY', 'UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv'),
                            ('PCA', 'PCA_TARGET_ROW_LEVEL_PREDICTIONS.csv')]:
        b09.run_inference_audit(n_boot=10000, n_perm=10000, seed=42,
            predictions_path=ART / fn,
            corrected_csv_path=ART / f'{target_name}_STATISTICAL_CONTRASTS.csv',
            log_path=ART / f'{target_name}_inference.log')

    # Reconcile observed contrasts and create a concise, reproducible summary.
    mdf = pd.DataFrame(metrics)
    pca_summary = pd.DataFrame(corr_rows)
    loads = pd.DataFrame(loading_rows).groupby('interaction').pc1_loading.agg(['mean','std','min','max'])
    lines = [
        '# Upgraded benchmark report', '',
        '## Protocol and interpretation',
        'Five creator-disjoint outer splits (0% creator overlap) were evaluated. Ridge alpha was selected separately for each seed, target, and budget by five-fold GroupKFold on creator IDs; each inner fold refit text TF-IDF/SVD, median imputation, and standardization using inner-training rows only. Ridge was then refit on the outer training partition. Random Forest (200 trees, depth 12, leaf 5) and CatBoost (500 iterations, depth 6, learning rate 0.05) follow the manuscript settings.',
        'The PCA target is a sensitivity outcome, not a replacement for the audited target and not evidence that heuristic weights are valid. PCA was fitted to standardized log1p interaction counts on each outer training partition; its sign was oriented so the loading sum is positive. PC1 scores were standardized using outer-training score statistics, then y_PCA=s-log(max(age,1)). Loadings describe covariance, not user-effort preferences.', '',
        '## Standardized Ridge: primary target',
    ]
    q = mdf[(mdf.target == 'PRIMARY') & (mdf.model == 'Ridge')].groupby('budget').spearman.agg(['mean','std'])
    lines += ['| Budget | Mean Spearman rho | SD |', '|---|---:|---:|']
    for b in BUDGETS:
        lines.append(f'| {b} | {q.loc[b,"mean"]:.4f} | {q.loc[b,"std"]:.4f} |')
    primary_inf = pd.read_csv(ART / 'PRIMARY_STATISTICAL_CONTRASTS.csv')
    lines += ['', '### Ridge paired contrasts (10,000 creator bootstraps/permutations; Holm over all 12 model contrasts)',
              '| Contrast | Mean delta rho | 95% CI | Holm p |', '|---|---:|---:|---:|']
    for _, r in primary_inf[primary_inf.model == 'Ridge'].iterrows():
        lines.append(f'| {r.contrast_id} | {r.mean_delta_spearman:+.4f} | [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}] | {r.holm_adjusted_p_value:.4f} |')
    d_b = primary_inf[(primary_inf.model == 'Ridge') & (primary_inf.contrast_id == 'BUDGET_D_vs_BUDGET_B')].iloc[0]
    lines += ['', f'Ridge Budget D vs B: delta rho {d_b.mean_delta_spearman:+.4f}, 95% CI [{d_b.bootstrap_ci_95_lower:+.4f}, {d_b.bootstrap_ci_95_upper:+.4f}], Holm p={d_b.holm_adjusted_p_value:.4f}.',
              '', '## PCA target sensitivity',
              f'Test-fold target agreement with the primary heuristic target across the five seed-specific outer test sets: Pearson r={pca_summary.pearson_r.mean():.4f} (range {pca_summary.pearson_r.min():.4f} to {pca_summary.pearson_r.max():.4f}); Spearman rho={pca_summary.spearman_rho.mean():.4f} (range {pca_summary.spearman_rho.min():.4f} to {pca_summary.spearman_rho.max():.4f}). These are descriptive across split-specific target constructions.',
              '', 'Mean PC1 loadings (per-seed values and explained variance are in `PCA_TARGET_LOADINGS.csv`):',
              '| Interaction | Mean loading | SD | Range |', '|---|---:|---:|---:|']
    for interaction, r in loads.iterrows():
        lines.append(f'| {interaction} | {r["mean"]:+.4f} | {r["std"]:.4f} | [{r["min"]:+.4f}, {r["max"]:+.4f}] |')
    pca_inf = pd.read_csv(ART / 'PCA_STATISTICAL_CONTRASTS.csv')
    lines += ['', '### D vs B contrasts under PCA target', '| Model | Mean delta rho | 95% CI | Holm p |', '|---|---:|---:|---:|']
    for _, r in pca_inf[pca_inf.contrast_id == 'BUDGET_D_vs_BUDGET_B'].iterrows():
        lines.append(f'| {r.model} | {r.mean_delta_spearman:+.4f} | [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}] | {r.holm_adjusted_p_value:.4f} |')
    lines += ['', '### CatBoost budget order under PCA target', '| Budget | Mean Spearman rho | SD |', '|---|---:|---:|']
    cs = mdf[(mdf.target == 'PCA') & (mdf.model == 'CatBoost')].groupby('budget').spearman.agg(['mean','std'])
    for b in BUDGETS:
        lines.append(f'| {b} | {cs.loc[b,"mean"]:.4f} | {cs.loc[b,"std"]:.4f} |')
    lines += ['', f'CatBoost D>B: {cs.loc["BUDGET_D","mean"] > cs.loc["BUDGET_B","mean"]}; C>B: {cs.loc["BUDGET_C","mean"] > cs.loc["BUDGET_B","mean"]}. The same comparison for Ridge is available in the metrics and contrast CSVs.',
              '', '## Reproducibility artifacts', '- `UPGRADED_BENCHMARK_METRICS.csv` — all model/target/budget/seed metrics.', '- `STANDARDIZED_RIDGE_ALPHA_SELECTION.csv` — selected alpha and inner grouped CV score.', '- `PCA_TARGET_LOADINGS.csv` and `PCA_TARGET_CORRELATIONS.csv` — fold-specific target audit.', '- `PRIMARY_STATISTICAL_CONTRASTS.csv` and `PCA_STATISTICAL_CONTRASTS.csv` — B09 inference, each Holm-adjusted across its three-model 12-contrast family.', '- `UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv` and `PCA_TARGET_ROW_LEVEL_PREDICTIONS.csv` — row-level predictions.', '', '']
    (ART / 'UPGRADED_BENCHMARK_REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'B12 complete in {(time.time()-start)/60:.1f} min; report: {ART / "UPGRADED_BENCHMARK_REPORT.md"}', flush=True)


if __name__ == '__main__':
    main()
