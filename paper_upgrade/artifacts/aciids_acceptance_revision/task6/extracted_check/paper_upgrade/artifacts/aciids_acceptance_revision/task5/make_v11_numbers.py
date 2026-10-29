"""Generate V11 manuscript values from verified revision CSVs."""

from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
src = ROOT / 'paper_upgrade/artifacts/aciids_acceptance_revision'
draft = ROOT / 'paper_upgrade/aciids_lncs_draft'
d = pd.read_csv(src / 'task2/estimand_comparison.csv')
z = pd.read_csv(src / 'task4/share_zero_contrasts.csv').set_index('metric')
age = pd.read_csv(src / 'task4/recording_no_age_contrasts.csv').set_index('metric')
common = json.loads((src / 'task4/indicator_common_support_summary.json').read_text(encoding='utf-8'))

def signed(x):
    return f'{x:+.3f}'.replace('-', '$-$')

rows = []
macros = []
for label, key, short in [('B$-$A', 'B_minus_A', 'BA'),
                          ('B$_{\\mathrm{E5}}-$B', 'E5_minus_B', 'EB')]:
    split = d[(d.contrast == key) & (d.estimand == 'mean_within_split')].iloc[0]
    pooled = d[(d.contrast == key) & (d.estimand == 'concatenated_appearances')].iloc[0]
    rows.append(f"{label} & {signed(split.original_estimate)} & {signed(split.bootstrap_mean)} & "
                f"[{signed(split.ci95_lower)}, {signed(split.ci95_upper)}] & "
                f"[{signed(split.ci975_bonf_lower)}, {signed(split.ci975_bonf_upper)}] & "
                f"{signed(pooled.original_estimate)} \\\\")
    macros.extend([
        f'\\newcommand{{\\vEleven{short}}}{{{signed(split.original_estimate)}}}',
        f'\\newcommand{{\\vEleven{short}Ci}}{{[{signed(split.ci95_lower)}, {signed(split.ci95_upper)}]}}',
        f'\\newcommand{{\\vEleven{short}Bonf}}{{[{signed(split.ci975_bonf_lower)}, {signed(split.ci975_bonf_upper)}]}}',
    ])
for key, short in [('BA_zero', 'BAZero'), ('EB_zero', 'EBZero'),
                   ('BA_change', 'BAChange'), ('EB_change', 'EBChange')]:
    q = z.loc[key]
    macros.extend([
        f'\\newcommand{{\\vEleven{short}}}{{{signed(q.original_estimate)}}}',
        f'\\newcommand{{\\vEleven{short}Ci}}{{[{signed(q.ci95_lower)}, {signed(q.ci95_upper)}]}}',
    ])
for key, short in [('flag_gain_noage', 'NoAgeFlag'),
                   ('flag_gain_age', 'AgeFlag'),
                   ('gain_change_with_age', 'AgeChange')]:
    q = age.loc[key]
    macros.extend([
        f'\\newcommand{{\\vEleven{short}}}{{{signed(q.original_estimate)}}}',
        f'\\newcommand{{\\vEleven{short}Ci}}{{[{signed(q.ci95_lower)}, {signed(q.ci95_upper)}]}}',
    ])
macros.extend([
    f'\\newcommand{{\\vElevenCommonGroups}}{{{common["eligible_creator_seed_groups"]}}}',
    f'\\newcommand{{\\vElevenCommonPosts}}{{{common["eligible_appearances"]:,}}}',
    f'\\newcommand{{\\vElevenCommonDiff}}{{{signed(common["mean_e5_minus_f0"])}}}',
    f'\\newcommand{{\\vElevenCommonCi}}{{[{signed(common["ci95_e5_minus_f0"][0])}, {signed(common["ci95_e5_minus_f0"][1])}]}}',
])
(draft / 'numbers_v11.tex').write_text('\n'.join(macros)+'\n', encoding='utf-8')
tab = '\n'.join([
    '\\begin{tabular}{lccccc}',
    '\\toprule',
    'Contrast & Split mean $\\Delta$ & Bootstrap mean & 95\\% CI & 97.5\\% Bonf. CI & Pooled diagnostic $\\Delta$\\\\',
    '\\midrule',
    *rows,
    '\\bottomrule',
    '\\end{tabular}',
])
(draft / 'tables_v11').mkdir(exist_ok=True)
(draft / 'tables_v11/tab_primary_estimand.tex').write_text(tab+'\n', encoding='utf-8')
