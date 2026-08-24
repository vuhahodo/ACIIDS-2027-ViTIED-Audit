"""
Buoc 12: Sinh lai cac hinh cho bai bao tu KET QUA THAT hien tai (creator-disjoint),
thay cho cac hinh cu (model_comparison_bar.png, shap_grouped.png, shap_summary.png trong
viralscore_full/figures/) von duoc tinh tren pipeline/tap du lieu CU, khong con khop voi
so lieu dang bao cao trong VN_ViTIED_Hook_Paper_VI.md.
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
# Figure 2: 15-configuration model comparison (Bang 2)
# ---------------------------------------------------------------------------
df = pd.read_csv(f'{RESULTS_DIR}/model_comparison_creatordisjoint.csv')
set_order = ['SetA_metadata', 'SetB_metadata+text', 'SetC_metadata+hook']
set_label = {'SetA_metadata': 'Bộ A', 'SetB_metadata+text': 'Bộ B', 'SetC_metadata+hook': 'Bộ C'}
model_order = ['CatBoost', 'LightGBM', 'XGBoost', 'RandomForest', 'LinearRegression']
model_label = {'CatBoost': 'CatBoost', 'LightGBM': 'LightGBM', 'XGBoost': 'XGBoost',
               'RandomForest': 'Random Forest', 'LinearRegression': 'Linear Regression'}
colors = {'CatBoost': '#4C72B0', 'LightGBM': '#DD8452', 'XGBoost': '#55A868',
          'RandomForest': '#C44E52', 'LinearRegression': '#8172B2'}

fig, ax = plt.subplots(figsize=(10, 5.5))
bar_width = 0.15
x_base = range(len(set_order))
for i, model in enumerate(model_order):
    vals = []
    for fs in set_order:
        row = df[(df.feature_set == fs) & (df.model == model)]
        vals.append(row['test_spearman'].values[0] if len(row) else 0)
    xs = [x + (i - 2) * bar_width for x in x_base]
    ax.bar(xs, vals, width=bar_width, label=model_label[model], color=colors[model])

ax.set_xticks(list(x_base))
ax.set_xticklabels([set_label[s] for s in set_order])
ax.set_ylabel('Spearman kiểm định (tập creator-disjoint)')
ax.set_title('So sánh 15 cấu hình mô hình trên tập kiểm định creator-disjoint')
ax.legend(loc='lower right', ncol=2, fontsize=9)
ax.set_ylim(0, 0.6)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure2_model_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure2_model_comparison.png')

# ---------------------------------------------------------------------------
# Figure 3: SHAP grouped importance (Bang 4), CatBoost + Set C - bieu do pie
# ---------------------------------------------------------------------------
shap_grp = pd.read_csv(f'{RESULTS_DIR}/shap_group_importance_creatordisjoint.csv')
shap_grp.columns = ['group', 'pct']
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
ax.set_title("SHAP theo nhóm - CatBoost + Bộ C (tập kiểm định creator-disjoint)")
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
ax.set_title(f'Phân bố hook-type nội dung, tập train creator-disjoint (n={int(total)})')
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
ax.set_title('Loại hook tốt nhất theo ngành (tập train creator-disjoint)')
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure5_hooktype_best_per_topic.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved figure5_hooktype_best_per_topic.png')

print('\nDa sinh xong 4 hinh moi trong', OUT_DIR)
