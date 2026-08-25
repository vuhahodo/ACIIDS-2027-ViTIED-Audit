"""
Buoc 12b: Sinh hinh minh hoa cho ket qua seed-sensitivity DAY DU 15 cau hinh (Buoc 11b),
bieu do cot nhom co error bar (std qua 5 lan chia creator), tuong ung Bang 3 mo rong trong
bai bao.
"""
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS_DIR = 'viralscore_full/results'
OUT_DIR = 'viralscore_full/paper_figures'

plt.rcParams.update({'font.size': 11})

df = pd.read_csv(f'{RESULTS_DIR}/seed_sensitivity_full_summary.csv')
set_order = ['SetA_metadata', 'SetB_metadata+text', 'SetC_metadata+text+hook']
set_label = {'SetA_metadata': 'Bộ A (metadata)', 'SetB_metadata+text': 'Bộ B (metadata+text)',
             'SetC_metadata+text+hook': 'Bộ C (metadata+text+hook)'}
set_colors = {'SetA_metadata': '#4c72b0', 'SetB_metadata+text': '#dd8452', 'SetC_metadata+text+hook': '#55a868'}
model_order = ['LinearRegression', 'RandomForest', 'XGBoost', 'LightGBM', 'CatBoost']

fig, ax = plt.subplots(figsize=(9, 5.2))
bar_width = 0.25
x_base = range(len(model_order))
for i, fs in enumerate(set_order):
    means, stds = [], []
    for model in model_order:
        row = df[(df.feature_set == fs) & (df.model == model)]
        means.append(row['test_spearman_mean'].values[0] if len(row) else 0)
        stds.append(row['test_spearman_std'].values[0] if len(row) else 0)
    xs = [x + (i - 1) * bar_width for x in x_base]
    ax.bar(xs, means, width=bar_width, yerr=stds, capsize=3,
           label=set_label[fs], color=set_colors[fs], edgecolor='none')

ax.set_xticks(list(x_base))
ax.set_xticklabels(model_order, rotation=15)
ax.set_ylim(0, 0.6)
ax.set_ylabel('Spearman kiểm định TB ± std (5 lần chia creator)', fontsize=10)
ax.set_title('Độ nhạy theo lần chia creator: 15 cấu hình x 5 seed (42/123/456/789/1010)')
ax.legend(frameon=True, loc='upper left')
for spine in ['top', 'right']:
    ax.spines[spine].set_visible(False)
ax.grid(axis='y', linestyle='-', linewidth=0.5, color='#dddddd', alpha=0.8)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure2b_seed_sensitivity_full.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure2b_seed_sensitivity_full.png')
