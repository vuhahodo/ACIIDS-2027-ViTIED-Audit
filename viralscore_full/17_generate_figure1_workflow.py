"""
Buoc 17: Sinh lai Hinh 1 (workflow tong quan) khop voi pipeline hien tai:
- Giai doan 3: cong thuc Viral Score moi (engagement rate, CSoNet2026-style)
- Giai doan 5: giao thuc danh gia gop (GroupKFold CV + tap kiem dinh, lap lai 5 seed)
- Giai doan 7: phan tich hook-type chay tren TOAN BO du lieu (khong chi tap huan luyen)
"""
import warnings
warnings.filterwarnings('ignore')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.patches import FancyArrowPatch

OUT_DIR = 'viralscore_full/paper_figures'

stages = [
    ("1. Dataset refreshing and content filtering",
     "Availability refresh, Seedance 2.0 safety filtering", '#e8f6f0', '#1a7a5e'),
    ("2. Hook annotation",
     "Second-by-second multimodal labeling of first 5s", '#e8f6f0', '#1a7a5e'),
    ("3. Viral Score construction",
     "Weighted engagement (view/like/comment/share/save),\nwinsorized at p99, normalized by exist-time, log-scaled", '#eee8fa', '#5b3fa8'),
    ("4. Feature engineering",
     "Three nested sets: Set A, Set B (+text), Set C (+hook)", '#eee8fa', '#5b3fa8'),
    ("5. Model training and evaluation",
     "5 models x 3 feature sets; GroupKFold CV + held-out test,\nrepeated over 5 creator-disjoint splits (seeds)", '#fbeae5', '#a83c1e'),
    ("6. Model interpretation",
     "Grouped SHAP importance across feature groups,\naveraged over the 5 splits", '#fbeae5', '#a83c1e'),
    ("Hook-type analysis by content industry",
     "Built on hook annotations from stage 2, run on the full dataset", '#fdf1de', '#a8701e'),
]

fig, ax = plt.subplots(figsize=(9, 12))
ax.set_xlim(0, 10)
ax.set_ylim(0, len(stages) * 1.6)
ax.axis('off')

box_w, box_h = 9, 1.15
y_positions = []
for i, (title, subtitle, face, edge) in enumerate(stages):
    y = (len(stages) - 1 - i) * 1.6 + 0.3
    y_positions.append(y)
    box = FancyBboxPatch((0.5, y), box_w, box_h,
                          boxstyle="round,pad=0.08,rounding_size=0.12",
                          linewidth=1.6, edgecolor=edge, facecolor=face)
    ax.add_patch(box)
    ax.text(5, y + box_h - 0.32, title, ha='center', va='center',
            fontsize=13, color=edge, fontweight='bold')
    ax.text(5, y + box_h - 0.75, subtitle, ha='center', va='center',
            fontsize=10, color=edge)

for i in range(len(stages) - 1):
    y_top = y_positions[i]
    y_bot = y_positions[i + 1] + box_h
    arrow = FancyArrowPatch((5, y_top), (5, y_bot),
                             arrowstyle='-|>', mutation_scale=18,
                             linewidth=1.4, color='#444444')
    ax.add_patch(arrow)

plt.tight_layout()
plt.savefig(f'{OUT_DIR}/figure1_workflow.png', dpi=150, bbox_inches='tight')
plt.close()
print(f'Saved {OUT_DIR}/figure1_workflow.png')
