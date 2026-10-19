#!/usr/bin/env python3
"""Render the B12 report from completed model and official B09 artifacts."""
from pathlib import Path
import pandas as pd

ART = Path(__file__).resolve().parents[1] / 'artifacts'
metrics = pd.read_csv(ART / 'UPGRADED_BENCHMARK_METRICS.csv')
loadings = pd.read_csv(ART / 'PCA_TARGET_LOADINGS.csv')
correlations = pd.read_csv(ART / 'PCA_TARGET_CORRELATIONS.csv')
primary = pd.read_csv(ART / 'PRIMARY_STATISTICAL_CONTRASTS.csv')
pca = pd.read_csv(ART / 'PCA_STATISTICAL_CONTRASTS.csv')
alphas = pd.read_csv(ART / 'STANDARDIZED_RIDGE_ALPHA_SELECTION.csv')
budgets = ['BUDGET_A', 'BUDGET_B', 'BUDGET_C', 'BUDGET_D']
lines = [
    '# Upgraded benchmark report', '',
    '## Protocol and interpretation',
    'Five creator-disjoint outer splits (0% creator overlap) were evaluated. Ridge alpha was selected separately for each seed, target, and budget using five-fold GroupKFold on creator IDs. TF-IDF/SVD, median imputation, and standardization were fitted on each inner-training fold only; the selected Ridge was then refit on the outer-training partition. The tree settings match the manuscript (Random Forest: 200 trees, depth 12, minimum leaf 5; CatBoost: 500 iterations, depth 6, learning rate 0.05).',
    'The PCA outcome is a sensitivity target, not a replacement for the audited primary target and not evidence that the heuristic weights are valid. Within each outer training split, log1p interaction counts were standardized using training-only parameters and PCA was fitted on those standardized values. PC1 sign was oriented toward larger aggregate interaction counts; PC1 scores were then standardized using outer-training score statistics and y_PCA=s-log(max(age,1)). PCA loadings represent covariance structure, not user-effort preferences.', '',
    '## Standardized Ridge: primary target',
    '| Budget | Mean Spearman rho | SD | Selected alpha range |', '|---|---:|---:|---:|'
]
for b in budgets:
    q = metrics[(metrics.target == 'PRIMARY') & (metrics.model == 'Ridge') & (metrics.budget == b)].spearman
    a = alphas[(alphas.target == 'PRIMARY') & (alphas.budget == b)].alpha
    lines.append(f'| {b} | {q.mean():.4f} | {q.std(ddof=1):.4f} | [{a.min():.6g}, {a.max():.6g}] |')
lines += ['', '### Ridge paired contrasts (B09: 10,000 creator-cluster bootstrap replicates and 10,000 creator-level sign-flip permutations; Holm correction across the full 12-contrast family)', '| Contrast | Mean delta rho | 95% CI | Raw p | Holm p |', '|---|---:|---:|---:|---:|']
for _, r in primary[primary.model == 'Ridge'].iterrows():
    lines.append(f'| {r.contrast_id} | {r.mean_delta_spearman:+.4f} | [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}] | {r.raw_p_value:.4f} | {r.holm_adjusted_p_value:.4f} |')
r = primary[(primary.model == 'Ridge') & (primary.contrast_id == 'BUDGET_D_vs_BUDGET_B')].iloc[0]
lines += ['', f'For the standardized Ridge, D vs B is {r.mean_delta_spearman:+.4f} (95% CI [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}], Holm p={r.holm_adjusted_p_value:.4f}); scaling and grouped tuning therefore do not resolve an incremental hook-ranking gain.', '', '## Primary-target D vs B across estimators', '| Model | Mean delta rho | 95% CI | Raw p | Holm p |', '|---|---:|---:|---:|---:|']
for _, r in primary[primary.contrast_id == 'BUDGET_D_vs_BUDGET_B'].iterrows():
    lines.append(f'| {r.model} | {r.mean_delta_spearman:+.4f} | [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}] | {r.raw_p_value:.4f} | {r.holm_adjusted_p_value:.4f} |')
lines += ['', '## PCA target sensitivity', f'Across the five seed-specific test sets, target agreement with the primary heuristic target averaged Pearson r={correlations.pearson_r.mean():.4f} (range {correlations.pearson_r.min():.4f}–{correlations.pearson_r.max():.4f}) and Spearman rho={correlations.spearman_rho.mean():.4f} (range {correlations.spearman_rho.min():.4f}–{correlations.spearman_rho.max():.4f}). Mean PC1 explained variance was {correlations.pc1_explained_variance.mean():.4f}. These are descriptive across fold-specific target constructions.', '', 'Mean loadings (per-seed estimates in `PCA_TARGET_LOADINGS.csv`):', '| Interaction | Mean loading | SD | Range |', '|---|---:|---:|---:|']
for key, g in loadings.groupby('interaction'):
    lines.append(f'| {key} | {g.pc1_loading.mean():+.4f} | {g.pc1_loading.std(ddof=1):.4f} | [{g.pc1_loading.min():+.4f}, {g.pc1_loading.max():+.4f}] |')
lines += ['', '### PCA-target D vs B (same B09 inference; Holm across 12 contrasts)', '| Model | Mean delta rho | 95% CI | Raw p | Holm p |', '|---|---:|---:|---:|---:|']
for _, r in pca[pca.contrast_id == 'BUDGET_D_vs_BUDGET_B'].iterrows():
    lines.append(f'| {r.model} | {r.mean_delta_spearman:+.4f} | [{r.bootstrap_ci_95_lower:+.4f}, {r.bootstrap_ci_95_upper:+.4f}] | {r.raw_p_value:.4f} | {r.holm_adjusted_p_value:.4f} |')
lines += ['', '### PCA-target budget means (Spearman rho)', '| Model | A | B | C | D | D>B and C>B? |', '|---|---:|---:|---:|---:|:---:|']
for model in ['Ridge', 'RandomForest', 'CatBoost']:
    vals = [metrics[(metrics.target == 'PCA') & (metrics.model == model) & (metrics.budget == b)].spearman.mean() for b in budgets]
    lines.append(f'| {model} | {vals[0]:.4f} | {vals[1]:.4f} | {vals[2]:.4f} | {vals[3]:.4f} | {"Yes" if vals[3] > vals[1] and vals[2] > vals[1] else "No"} |')
lines += ['', 'The relative ordering is not invariant under this alternative target. CatBoost has D>B but not C>B; Ridge also has D>B but not C>B. Random Forest has both inequalities in its descriptive means, but the D–B paired contrast does not survive inference, and C–B was not part of the prespecified contrast family. The CatBoost D–B contrast is not resolved under the PCA target (see adjusted inference above).', '', '## Reproducibility artifacts', '- `UPGRADED_BENCHMARK_METRICS.csv` — per-seed model metrics by target and budget.', '- `UPGRADED_PRIMARY_RESULTS.csv` — primary-target ranking, calibration, and top-decile metrics.', '- `STANDARDIZED_RIDGE_ALPHA_SELECTION.csv` — selected alpha and inner grouped-CV score.', '- `PCA_TARGET_LOADINGS.csv`, `PCA_TARGET_CORRELATIONS.csv` — fold-specific PCA audit.', '- `PRIMARY_STATISTICAL_CONTRASTS.csv`, `PCA_STATISTICAL_CONTRASTS.csv` — official B09 inference output.', '- `UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv`, `PCA_TARGET_ROW_LEVEL_PREDICTIONS.csv` — row-level predictions.', '- `PRIMARY_inference.log`, `PCA_inference.log` — full B09 execution records.', '']
(ART / 'UPGRADED_BENCHMARK_REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
print(ART / 'UPGRADED_BENCHMARK_REPORT.md')
