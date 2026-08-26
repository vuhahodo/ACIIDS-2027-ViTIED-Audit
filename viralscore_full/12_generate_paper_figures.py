"""
Buoc 12: Sinh lai cac hinh cho bai bao tu KET QUA THAT hien tai (creator-disjoint).
Figure 2 gop GroupKFold CV va danh gia qua 5 lan chia creator (Buoc 11b) thanh MOT
thi nghiem duy nhat (khong tach rieng single-split va multi-seed nhu truoc).
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS_DIR = 'viralscore_full/results'
OUT_DIR = 'viralscore_full/paper_figures'

plt.rcParams.update({'font.size': 11})

# ---------------------------------------------------------------------------
# Figure 2: 15-configuration model comparison, GroupKFold CV + 5-lan chia creator
# gop lam MOT thi nghiem duy nhat (Bang 2) - cot = TB, error bar = std qua 5 seed.
# Hai panel: (a) Spearman kiem dinh, (b) Precision@Top10% - dung khop voi ca hai
# cum chi so duoc bao cao trong Bang 2 sau khi gop them cot Precision@Top10%.
# ---------------------------------------------------------------------------
df = pd.read_csv(f'{RESULTS_DIR}/seed_sensitivity_full_summary.csv')
df_prec = pd.read_csv(f'{RESULTS_DIR}/topk_precision_summary.csv')
set_order = ['SetA_metadata', 'SetB_metadata+text', 'SetC_metadata+text+hook']
set_label = {'SetA_metadata': 'Bộ A (metadata)', 'SetB_metadata+text': 'Bộ B (metadata+text)',
             'SetC_metadata+text+hook': 'Bộ C (metadata+text+hook)'}
set_colors = {'SetA_metadata': '#4c72b0', 'SetB_metadata+text': '#dd8452', 'SetC_metadata+text+hook': '#55a868'}
model_order = ['LinearRegression', 'RandomForest', 'XGBoost', 'LightGBM', 'CatBoost']

fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.2))
bar_width = 0.25
x_base = range(len(model_order))

ax = axes[0]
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
ax.set_ylabel('Spearman kiểm định TB ± std', fontsize=10)
ax.set_title('(a) Spearman kiểm định')
ax.legend(frameon=True, loc='upper right', fontsize=9)
for spine in ['top', 'right']:
    ax.spines[spine].set_visible(False)
ax.grid(axis='y', linestyle='-', linewidth=0.5, color='#dddddd', alpha=0.8)
ax.set_axisbelow(True)

ax = axes[1]
for i, fs in enumerate(set_order):
    means, stds = [], []
    for model in model_order:
        row = df_prec[(df_prec.feature_set == fs) & (df_prec.model == model)]
        means.append(row['precision_mean'].values[0] if len(row) else 0)
        stds.append(row['precision_std'].values[0] if len(row) else 0)
    xs = [x + (i - 1) * bar_width for x in x_base]
    ax.bar(xs, means, width=bar_width, yerr=stds, capsize=3,
           label=set_label[fs], color=set_colors[fs], edgecolor='none')
ax.set_xticks(list(x_base))
ax.set_xticklabels(model_order, rotation=15)
ax.set_ylim(0, 0.45)
ax.set_ylabel('Precision@Top10% TB ± std', fontsize=10)
ax.set_title('(b) Precision@Top10% (metric bổ trợ)')
ax.legend(frameon=True, loc='upper right', fontsize=9)
for spine in ['top', 'right']:
    ax.spines[spine].set_visible(False)
ax.grid(axis='y', linestyle='-', linewidth=0.5, color='#dddddd', alpha=0.8)
ax.set_axisbelow(True)

fig.suptitle('So sánh hiệu năng dự báo Viral Score: 15 cấu hình × 5 lần chia creator (42/123/456/789/1010)',
             fontsize=12)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(f'{OUT_DIR}/figure2_model_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure2_model_comparison.png')

# ---------------------------------------------------------------------------
# Figure 3: SHAP grouped importance (Bang 3), CatBoost + Set C - bieu do pie
# TB qua 5 lan chia creator (khong chi seed=42), tu Buoc 13_multiseed_shap.py
# ---------------------------------------------------------------------------
shap_grp = pd.read_csv(f'{RESULTS_DIR}/shap_group_multiseed_summary.csv')
shap_grp = shap_grp.rename(columns={'mean': 'pct'})[['group', 'pct']]
shap_grp = shap_grp.sort_values('pct', ascending=False)

pie_colors = ['#4C72B0', '#DD8452', '#55A868', '#C44E52', '#8172B2']

fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    shap_grp['pct'], labels=shap_grp['group'], autopct='%1.1f%%',
    startangle=90, colors=pie_colors[:len(shap_grp)],
    wedgeprops={'edgecolor': 'white', 'linewidth': 1.5},
    textprops={'fontsize': 11},
)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
ax.set_title("SHAP theo nhóm - CatBoost + Bộ C, TB qua 5 lần chia creator")
ax.axis('equal')
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure3_shap_grouped.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure3_shap_grouped.png (pie chart)')

# ---------------------------------------------------------------------------
# Figure 4: Hook-type distribution (7 nhom, tap train creator-disjoint)
# ---------------------------------------------------------------------------
counts = pd.read_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_topic_counts.csv', index_col=0)
dist = counts.sum(axis=0).sort_values(ascending=False)
total = dist.sum()
pct = (dist / total * 100).round(1)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(range(len(dist)), dist.values, color='#55A868')
ax.set_yscale('log')
ax.set_xticks(range(len(dist)))
ax.set_xticklabels(dist.index, rotation=30, ha='right')
ax.set_ylabel('Số video (thang log)')
ax.set_title(f'Phân bố hook-type nội dung, toàn bộ VN-ViTIED-Hook (n={int(total)})')
for bar, n, p in zip(bars, dist.values, pct.values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.1,
            f'{int(n)}\n({p:.1f}%)', ha='center', fontsize=8.5)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure4_hooktype_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure4_hooktype_distribution.png')

# ---------------------------------------------------------------------------
# Figure 5: Hook-type tot nhat theo nganh, uplift so voi trung binh nganh (Bang 5)
# ---------------------------------------------------------------------------
best = pd.read_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_best_per_topic.csv', index_col=0)
best = best.sort_values('uplift_vs_topic_avg', ascending=True)

fig, ax = plt.subplots(figsize=(8, 4.5))
colors_bar = ['#4C72B0' if v >= 0 else '#C44E52' for v in best['uplift_vs_topic_avg']]
bars = ax.barh(best.index, best['uplift_vs_topic_avg'], color=colors_bar)
for bar, (idx, row) in zip(bars, best.iterrows()):
    label = f"{row['best_hook_type']} ({row['uplift_vs_topic_avg']:+.3f})"
    x = bar.get_width()
    ax.text(x + (0.01 if x >= 0 else -0.01), bar.get_y() + bar.get_height() / 2,
            label, va='center', ha='left' if x >= 0 else 'right', fontsize=8.5)
ax.axvline(0, color='black', linewidth=0.8)
ax.set_xlabel('Uplift Viral Score so với trung bình ngành')
ax.set_title('Loại hook tốt nhất theo ngành (toàn bộ VN-ViTIED-Hook)')
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure5_hooktype_best_per_topic.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure5_hooktype_best_per_topic.png')

print('\nDa sinh xong 4 hinh moi trong', OUT_DIR)
