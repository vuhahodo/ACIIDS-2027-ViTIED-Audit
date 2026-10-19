#!/usr/bin/env python3
"""Write a concise report from the completed upgraded attribution run."""
from pathlib import Path
import pandas as pd

art = Path(__file__).resolve().parents[1] / 'artifacts'
ab = pd.read_csv(art/'UPGRADED_ABLATION_RESULTS.csv')
mod = pd.read_csv(art/'HOOK_MODALITY_ABLATION.csv')
perm = pd.read_csv(art/'UPGRADED_GROUP_PERMUTATION.csv')
shap = pd.read_csv(art/'UPGRADED_SHAP_GROUP_IMPORTANCE.csv')
modsh = pd.read_csv(art/'HOOK_MODALITY_SHAP.csv')
lines = ['# Upgraded CatBoost attribution and hook-modality analysis', '',
 'All analyses use the upgraded CatBoost Budget D specification (500 iterations, depth 6, learning rate 0.05) across the same five creator-disjoint outer splits. Ablation values are paired changes in test Spearman rho (ablated minus full); group permutation changes predictions with model weights frozen. No inferential tests comparing the three modality groups were prespecified, so the ordering below is descriptive.', '',
 '## Retrained group ablation', '| Removed group | Mean delta rho | SD across splits |', '|---|---:|---:|']
for group, g in ab.groupby('group'):
    lines.append(f'| {group} | {g.delta_rho.mean():+.4f} | {g.delta_rho.std(ddof=1):.4f} |')
lines += ['', '## Hook modality ablation',
 'Stored feature names do not exactly match the task aliases. `hook_has_text` maps to `hook_has_onscreen_text`, and `hook_has_audio` maps to `hook_has_speech`. The six-feature cue/presence group therefore includes an on-screen-text indicator and is not pure audio.',
 '| Group | Stored features | Mean delta rho | SD |', '|---|---:|---:|---:|']
counts = {'Audio/presence cues (includes on-screen text)': 6, 'Visual dynamics': 3, 'Linguistic pacing': 5}
for group, g in mod.groupby('group'):
    lines.append(f'| {group} | {counts[group]} | {g.delta_rho.mean():+.4f} | {g.delta_rho.std(ddof=1):.4f} |')
lines += ['', 'The audio/presence block has the largest observed ablation decrease, followed by linguistic pacing and visual dynamics. This is not evidence of statistically significant differences among modalities.', '', '## Updated TreeSHAP group shares', '| Feature group | Mean absolute SHAP | Share of total |', '|---|---:|---:|']
for _, r in shap.iterrows():
    lines.append(f'| {r.feature_group} | {r["mean"]:.4f} | {r.relative_share_pct:.2f}% |')
lines += ['', '### Within-hook summed SHAP by modality', '| Modality | Mean absolute SHAP sum |', '|---|---:|']
for group, g in modsh.groupby('modality'):
    lines.append(f'| {group} | {g.mean_abs_shap.mean():.4f} |')
lines += ['', '## Frozen-weight group permutation', '| Group | Mean delta rho | SD across splits |', '|---|---:|---:|']
for group, g in perm.groupby('group'):
    lines.append(f'| {group} | {g.delta_rho.mean():+.4f} | {g.delta_rho.std(ddof=1):.4f} |')
lines += ['', '## Outputs', '- `UPGRADED_ABLATION_RESULTS.csv`', '- `HOOK_MODALITY_ABLATION.csv`', '- `UPGRADED_GROUP_PERMUTATION.csv`', '- `UPGRADED_SHAP_FEATURE_VALUES.csv`', '- `UPGRADED_SHAP_GROUP_IMPORTANCE.csv`', '- `HOOK_MODALITY_SHAP.csv`', '']
out = art/'UPGRADED_HOOK_MODALITY_REPORT.md'
out.write_text('\n'.join(lines), encoding='utf-8')
print(out)
