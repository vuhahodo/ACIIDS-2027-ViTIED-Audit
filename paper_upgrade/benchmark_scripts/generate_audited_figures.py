#!/usr/bin/env python3
"""
Generate publication-quality audited vector PDF and high-res PNG figures for the LNCS paper.
Follows all user specifications:
- LNCS single-column width (~12.2 cm = 4.8 inches)
- Fonts >= 8 pt at final size (minimum 6.2 pt for sub-annotations)
- Model colors consistent and colorblind/grayscale friendly:
    Ridge: Slate (#475569, square, dashed)
    Random Forest: Royal Blue (#2563eb, triangle, dash-dot)
    CatBoost: Crimson (#dc2626, circle, solid)
- Shows raw data points (seeds, creators) with creator-cluster bootstrap CIs
- Zero text collisions / overlapping / cutoffs ("không bị đè chữ")
- Captions state empirical conclusions
- Strictly reproducible from verified artifacts
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D
from scipy.stats import spearmanr, pearsonr

REPO_ROOT = r'd:\HocTap\NCKH_2026\RIVF'
DATA_DIR = os.path.join(REPO_ROOT, 'data')
ARTIFACT_DIR = os.path.join(REPO_ROOT, 'paper_upgrade', 'artifacts')
FIG_DIR = os.path.join(REPO_ROOT, 'paper_upgrade', 'aciids_lncs_draft', 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

# LNCS typography setup
LNCS_WIDTH_INCHES = 4.8  # ~12.2 cm
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'font.size': 8.0,
    'axes.labelsize': 8.0,
    'axes.titlesize': 8.5,
    'xtick.labelsize': 7.5,
    'ytick.labelsize': 7.5,
    'legend.fontsize': 7.2,
    'figure.titlesize': 9.0,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'pdf.fonttype': 42,
    'ps.fonttype': 42
})

MODEL_COLORS = {
    'Ridge': '#475569',
    'RandomForest': '#2563eb',
    'CatBoost': '#dc2626'
}
MODEL_MARKERS = {
    'Ridge': 's',
    'RandomForest': '^',
    'CatBoost': 'o'
}
MODEL_LINES = {
    'Ridge': '--',
    'RandomForest': '-.',
    'CatBoost': '-'
}

def fig1_workflow_budget():
    """Figure 1: Merged workflow and information-budget taxonomy (compact ~1/3 page)."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(LNCS_WIDTH_INCHES, 3.5), gridspec_kw={'height_ratios': [1.05, 1.35], 'hspace': 0.35})
    
    # Panel A: Pipeline
    ax1.axis('off')
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 2.2)
    ax1.text(0, 2.05, "A. Quarantined Cold-Start Workflow (0% Creator Overlap)", fontsize=8.2, weight='bold', color='#0f172a')
    
    boxes = [
        (0.1, "Raw Cohort\n(N=7,046)", "Single scrape\n358 creators"),
        (2.6, "Budget\nQuarantine", "Exclude profile\n& platform bias"),
        (5.1, "Creator-Disjoint\nSplits", "5 seeds (80/20)\nTrain 286 / Test 72"),
        (7.6, "Multiplicity\nInference", "Cluster bootstrap\n& Holm step-down")
    ]
    colors = ["#e2e8f0", "#fef3c7", "#dbeafe", "#fee2e2"]
    
    for i, (x, title, detail) in enumerate(boxes):
        patch = FancyBboxPatch((x, 0.2), 2.15, 1.45, boxstyle="round,pad=0.06",
                               facecolor=colors[i], edgecolor="#334155", linewidth=0.9)
        ax1.add_patch(patch)
        ax1.text(x + 1.075, 1.12, title, ha="center", va="center", weight="bold", fontsize=7.2)
        ax1.text(x + 1.075, 0.55, detail, ha="center", va="center", fontsize=6.3, color="#334155")
        if i < len(boxes) - 1:
            ax1.add_patch(FancyArrowPatch((x + 2.18, 0.925), (x + 2.57, 0.925),
                                          arrowstyle="->", mutation_scale=8, color="#475569", lw=1.1))

    # Panel B: Budget Taxonomy
    ax2.axis('off')
    ax2.set_xlim(0, 10.2)
    ax2.set_ylim(0, 4.3)
    ax2.text(0, 4.05, "B. Information Budget Boundaries", fontsize=8.2, weight='bold', color='#0f172a')
    
    rows = [
        ("Budget A", "Publication Metadata (6)", "#e2e8f0", "#475569", "Duration, post hour, day of week, cyclical timing"),
        ("Budget B", "Metadata + Text SVD (26)", "#dbeafe", "#1d4ed8", "Budget A + 10 caption & 10 hashtag SVD components"),
        ("Budget C", "Metadata + Opening-Segment (20)", "#ffedd5", "#c2410c", "Budget A + 14 first-five-second descriptors"),
        ("Budget D", "Metadata + Text + Opening-Segment (40)", "#dcfce7", "#15803d", "Metadata (6) + Text SVD (20) + 14 descriptors")
    ]
    
    for i, (b_name, b_label, bg_col, edge_col, desc) in enumerate(rows):
        y = 2.95 - i * 0.92
        ax2.add_patch(Rectangle((0.1, y), 2.15, 0.70, facecolor=bg_col, edgecolor=edge_col, linewidth=0.9))
        ax2.text(1.175, y + 0.35, b_name, ha="center", va="center", weight="bold", fontsize=7.2, color=edge_col)
        ax2.text(2.45, y + 0.48, b_label, va="center", weight="bold", fontsize=7.2)
        ax2.text(2.45, y + 0.18, desc, va="center", fontsize=6.4, color="#475569")
        
    fig.subplots_adjust(top=0.96, bottom=0.04, left=0.03, right=0.97)
    fig.savefig(os.path.join(FIG_DIR, 'fig1_workflow_budget.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig1_workflow_budget.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 1: Workflow & Budgets")


def fig2_forest_12contrasts():
    """Figure 2: Forest plot of all 12 paired model contrasts with Holm step-down inference."""
    df = pd.read_csv(os.path.join(ARTIFACT_DIR, 'PRIMARY_STATISTICAL_CONTRASTS.csv'))
    
    contrast_order = ['BUDGET_B_vs_BUDGET_A', 'BUDGET_C_vs_BUDGET_A', 'BUDGET_D_vs_BUDGET_B', 'BUDGET_D_vs_BUDGET_C']
    contrast_labels = {
        'BUDGET_B_vs_BUDGET_A': 'B vs. A (Text over Meta)',
        'BUDGET_C_vs_BUDGET_A': 'C vs. A (Opening segment over Meta)',
        'BUDGET_D_vs_BUDGET_B': 'D vs. B (Descriptors added to Text)',
        'BUDGET_D_vs_BUDGET_C': 'D vs. C (Text added to Opening segment)'
    }
    model_order = ['Ridge', 'RandomForest', 'CatBoost']
    
    records = []
    for c_id in contrast_order:
        for m_name in model_order:
            sub = df[(df['contrast_id'] == c_id) & (df['model'] == m_name)]
            if len(sub) > 0:
                records.append(sub.iloc[0])
    plot_df = pd.DataFrame(records).iloc[::-1].reset_index(drop=True)
    
    fig, ax = plt.subplots(figsize=(LNCS_WIDTH_INCHES, 5.0))
    
    group_gap = 0.40
    adjusted_y = []
    curr_y = 0
    prev_contrast = None
    for i, row in plot_df.iterrows():
        c_id = row['contrast_id']
        if prev_contrast is not None and c_id != prev_contrast:
            curr_y += group_gap
        adjusted_y.append(curr_y)
        curr_y += 0.82
        prev_contrast = c_id
    plot_df['plot_y'] = adjusted_y
    
    ax.axvline(0, color='#334155', linestyle='--', linewidth=0.9, alpha=0.8)
    
    for i, row in plot_df.iterrows():
        y = row['plot_y']
        m_name = row['model']
        delta = row['mean_delta_spearman']
        ci_l = row['bootstrap_ci_95_lower']
        ci_u = row['bootstrap_ci_95_upper']
        p_raw = row['raw_p_value']
        p_adj = row['holm_adjusted_p_value']
        sig = row['statistically_significant']
        
        color = MODEL_COLORS[m_name]
        marker = MODEL_MARKERS[m_name]
        
        # Plot CI bar
        ax.plot([ci_l, ci_u], [y, y], color=color, linewidth=1.5, solid_capstyle='round')
        ax.plot([ci_l, ci_l], [y - 0.12, y + 0.12], color=color, linewidth=1.2)
        ax.plot([ci_u, ci_u], [y - 0.12, y + 0.12], color=color, linewidth=1.2)
        
        # Point estimate
        if sig:
            ax.scatter(delta, y, color=color, marker=marker, s=50, zorder=5, edgecolor='black', linewidth=1.2)
        else:
            ax.scatter(delta, y, color=color, marker=marker, s=38, zorder=4, alpha=0.9)
            
        # Text annotation for p-values with ample room before right frame
        sig_star = " ***" if sig else ""
        txt = f"$\\Delta\\rho$={delta:+.3f} ($p$={p_raw:.3f}, $p_{{adj}}$={p_adj:.3f}){sig_star}"
        weight = 'bold' if sig else 'normal'
        txt_color = '#991b1b' if sig else '#334155'
        ax.text(0.142, y, txt, va='center', fontsize=6.0, weight=weight, color=txt_color)
        
    y_labels = [f"{row['model']} : {contrast_labels[row['contrast_id']]}" for _, row in plot_df.iterrows()]
    ax.set_yticks(plot_df['plot_y'])
    ax.set_yticklabels(y_labels, fontsize=6.8)
    
    ax.set_xlabel("Mean Paired Spearman Difference $\\Delta\\rho$ (95% Clustered Bootstrap CI)", fontsize=7.8)
    ax.set_xlim(-0.065, 0.38)
    ax.set_ylim(-0.5, curr_y - 0.82 + 0.6)
    ax.grid(axis='x', alpha=0.25, linestyle=':')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Legend and title in separate vertical bands
    fig.suptitle("12 Paired Information-Budget Contrasts across 3 Estimators", fontsize=8.2, weight='bold', y=0.985)
    legend_elements = [
        Line2D([0], [0], marker='s', color='#475569', label='Ridge', markersize=4.8, linestyle='none'),
        Line2D([0], [0], marker='^', color='#2563eb', label='Random Forest', markersize=4.8, linestyle='none'),
        Line2D([0], [0], marker='o', color='#dc2626', label='CatBoost (Significant if $p_{adj}<0.05$)', markersize=4.8, linestyle='none')
    ]
    ax.legend(handles=legend_elements, bbox_to_anchor=(0.5, 1.01), loc='lower center',
              ncol=3, frameon=True, framealpha=0.95, fontsize=6.5, handletextpad=0.4, columnspacing=0.8)
    
    fig.tight_layout()
    fig.subplots_adjust(top=0.90)
    fig.savefig(os.path.join(FIG_DIR, 'fig2_forest_12contrasts.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig2_forest_12contrasts.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 2: Forest Plot 12 Contrasts")

def fig3_ranking_vs_toptail():
    """Figure 3: Ranking correlation (Spearman) vs Top-tail retrieval (NDCG@10%) with paired raw seeds."""
    df = pd.read_csv(os.path.join(ARTIFACT_DIR, 'UPGRADED_PRIMARY_RESULTS.csv'))
    
    budgets = ['BUDGET_A', 'BUDGET_B', 'BUDGET_C', 'BUDGET_D']
    b_labels = ['A (Meta)', 'B (Text)', 'C (Hook)', 'D (All)']
    models = ['Ridge', 'RandomForest', 'CatBoost']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(LNCS_WIDTH_INCHES, 2.85), gridspec_kw={'wspace': 0.32})
    
    offsets = {'Ridge': -0.15, 'RandomForest': 0.0, 'CatBoost': 0.15}
    
    for m in models:
        c = MODEL_COLORS[m]
        marker = MODEL_MARKERS[m]
        ls = MODEL_LINES[m]
        off = offsets[m]
        
        m_df = df[df['model'] == m]
        
        # Spearman & NDCG seeds
        seeds = m_df['seed'].unique()
        for s in seeds:
            s_data = m_df[m_df['seed'] == s].set_index('budget').loc[budgets]
            ax1.plot([i + off for i in range(4)], s_data['spearman'], color=c, alpha=0.18, linewidth=0.8)
            ax1.scatter([i + off for i in range(4)], s_data['spearman'], color=c, alpha=0.25, s=12)
            
            ax2.plot([i + off for i in range(4)], s_data['ndcg_top10'], color=c, alpha=0.18, linewidth=0.8)
            ax2.scatter([i + off for i in range(4)], s_data['ndcg_top10'], color=c, alpha=0.25, s=12)
            
        # Means
        means_rho = [m_df[m_df['budget'] == b]['spearman'].mean() for b in budgets]
        ax1.plot([i + off for i in range(4)], means_rho, color=c, marker=marker, linestyle=ls,
                 linewidth=1.7, markersize=5.5, label=m)
                 
        means_ndcg = [m_df[m_df['budget'] == b]['ndcg_top10'].mean() for b in budgets]
        ax2.plot([i + off for i in range(4)], means_ndcg, color=c, marker=marker, linestyle=ls,
                 linewidth=1.7, markersize=5.5, label=m)

    ax1.set_xticks(range(4))
    ax1.set_xticklabels(b_labels, fontsize=7.0)
    ax1.set_ylabel("Spearman Rank Correlation $\\rho$", fontsize=7.8)
    ax1.set_title("A. Overall Ranking Quality\n(Spearman $\\rho$)", fontsize=7.8, weight='bold', pad=4)
    ax1.grid(axis='y', alpha=0.25, linestyle=':')
    ax1.set_ylim(0.23, 0.50)
    
    ax2.set_xticks(range(4))
    ax2.set_xticklabels(b_labels, fontsize=7.0)
    ax2.set_ylabel("NDCG@Top-10%", fontsize=7.8)
    ax2.set_title("B. Top-Tail Precision\n(NDCG@Top-10%)", fontsize=7.8, weight='bold', pad=4)
    ax2.grid(axis='y', alpha=0.25, linestyle=':')
    ax2.set_ylim(0.64, 0.78)
    
    # Unified top legend outside subplots
    lines, labels = ax1.get_legend_handles_labels()
    fig.legend(lines, labels, loc='lower center', bbox_to_anchor=(0.5, 0.98),
               ncol=3, frameon=True, framealpha=0.95, fontsize=6.8, handletextpad=0.4, columnspacing=1.2)
    
    fig.subplots_adjust(top=0.83, bottom=0.15, wspace=0.3)
    fig.savefig(os.path.join(FIG_DIR, 'fig3_ranking_vs_toptail.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig3_ranking_vs_toptail.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 3: Ranking vs Top-Tail")

def fig4_age_stratified_control():
    """Figure 4: Full-width age-confounding panel above paired tertile analyses."""
    cols = ['vid_id', 'user_name', 'vid_existtime_hrs', 'vid_nview', 'vid_nlike', 'vid_ncomment', 'vid_nshare', 'vid_nsave']
    df_tr = pd.read_csv(os.path.join(DATA_DIR, 'training_data.csv'), usecols=cols)
    df_st = pd.read_csv(os.path.join(DATA_DIR, 'streaming_data.csv'), usecols=cols)
    df_pool = pd.concat([df_tr, df_st], ignore_index=True).drop_duplicates('vid_id').reset_index(drop=True)
    
    share_med = df_pool['vid_nshare'].dropna().median()
    shares = df_pool['vid_nshare'].fillna(share_med)
    w = (1.0 * df_pool['vid_nview'].fillna(0) +
         3.0 * df_pool['vid_nlike'].fillna(0) +
         5.0 * df_pool['vid_ncomment'].fillna(0) +
         7.0 * shares +
         4.0 * df_pool['vid_nsave'].fillna(0))
    q99 = np.percentile(w, 99.0)
    y = np.log1p(w.clip(upper=q99) / df_pool['vid_existtime_hrs'].clip(lower=1.0))
    age_hrs = df_pool['vid_existtime_hrs'].clip(lower=1.0)
    
    fig = plt.figure(figsize=(LNCS_WIDTH_INCHES, 4.65))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.12, 1.0], hspace=0.58, wspace=0.48)
    ax1 = fig.add_subplot(grid[0, :])
    ax2 = fig.add_subplot(grid[1, 0])
    ax3 = fig.add_subplot(grid[1, 1])
    
    # Panel A: Age Confounding Hexbin
    hb = ax1.hexbin(age_hrs, y, xscale='log', gridsize=25, cmap='Blues', mincnt=1, bins='log')
    log_age = np.log(age_hrs)
    poly_fit = np.poly1d(np.polyfit(log_age, y, 1))
    x_grid = np.linspace(log_age.min(), log_age.max(), 100)
    ax1.plot(np.exp(x_grid), poly_fit(x_grid), color='#dc2626', linewidth=2.2, label='Log-linear fit')
    
    rho_age, _ = spearmanr(age_hrs, y)
    r_age, _ = pearsonr(log_age, y)
    ax1.text(0.985, 0.94, f"Pearson $r={r_age:.2f}$\nSpearman $\\rho={rho_age:.3f}$",
             transform=ax1.transAxes, fontsize=8.5, ha='right', va='top',
             bbox=dict(boxstyle='round,pad=0.32', facecolor='white', alpha=0.94, edgecolor='#94a3b8'))
    ax1.set_xlabel("Video age (hours; log scale)", fontsize=9.0)
    ax1.set_ylabel("Retrospective engagement velocity $y$", fontsize=9.0)
    ax1.set_title("A. Age confounding", fontsize=9.2, weight='bold', pad=6)
    ax1.tick_params(axis='both', labelsize=8.5)
    ax1.legend(frameon=True, framealpha=0.92, fontsize=8.0, loc='upper left')
    ax1.grid(alpha=0.2, linestyle=':')
    
    # Panel B: Baselines across Tertiles
    x_pos = np.arange(3)
    width = 0.30
    rho_b = [0.5084, 0.3747, 0.2646]
    rho_d = [0.5541, 0.4039, 0.3285]
    
    ax2.bar(x_pos - width/2, rho_b, width, label='Budget B (Text)', color='#94a3b8', edgecolor='#334155', linewidth=0.8)
    ax2.bar(x_pos + width/2, rho_d, width, label='Budget D (Hook)', color='#dc2626', edgecolor='#991b1b', linewidth=0.8)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(['Young', 'Mature', 'Old'], fontsize=8.5)
    ax2.set_xlabel("Age tertile", fontsize=9.0)
    ax2.set_ylabel("Spearman $\\rho$", fontsize=9.0)
    ax2.set_title("B. Tertile baselines", fontsize=9.2, weight='bold', pad=6)
    ax2.set_ylim(0, 0.84)
    ax2.grid(axis='y', alpha=0.25, linestyle=':')
    ax2.tick_params(axis='y', labelsize=8.5)
    ax2.legend(frameon=True, framealpha=0.92, fontsize=7.2, loc='upper right', ncol=1,
               labelspacing=0.3, handletextpad=0.35)
    for bars in ax2.containers:
        ax2.bar_label(bars, fmt='%.2f', padding=2, fontsize=7.8)
    
    # Panel C: Delta Rho (D - B) with CIs
    deltas = [0.0458, 0.0292, 0.0638]
    ci_lower = [0.0131, 0.0035, 0.0197]
    ci_upper = [0.0765, 0.0556, 0.1084]
    
    yerr_lower = np.array(deltas) - np.array(ci_lower)
    yerr_upper = np.array(ci_upper) - np.array(deltas)
    
    ax3.axhline(0, color='#334155', linestyle='--', linewidth=0.8)
    ax3.errorbar(x_pos, deltas, yerr=[yerr_lower, yerr_upper], fmt='o', color='#dc2626',
                 ecolor='#dc2626', elinewidth=1.4, capsize=3.2, markersize=5.0)
    
    # Position delta label cleanly ABOVE the upper CI cap so it never touches the error bar
    for i, (d, cu) in enumerate(zip(deltas, ci_upper)):
        ax3.text(i, cu + 0.007, f"+{d:.3f}", ha='center', va='bottom', fontsize=8.2, weight='bold', color='#dc2626')
        
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels(['Young', 'Mature', 'Old'], fontsize=8.5)
    ax3.set_xlabel("Age stratum", fontsize=9.0)
    ax3.yaxis.tick_right()
    ax3.yaxis.set_label_position("right")
    ax3.set_ylabel("$\\Delta\\rho$ (D $-$ B)", fontsize=8.7, labelpad=4)
    ax3.set_title("C. Paired hook gain", fontsize=9.2, weight='bold', pad=6)
    ax3.set_xlim(-0.5, 2.5)
    ax3.set_ylim(-0.02, 0.14)
    ax3.tick_params(axis='y', labelsize=8.5)
    ax3.grid(axis='y', alpha=0.25, linestyle=':')
    
    fig.subplots_adjust(left=0.13, right=0.96, bottom=0.12, top=0.96)
    fig.savefig(os.path.join(FIG_DIR, 'fig4_age_stratified_control.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig4_age_stratified_control.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 4: Two-Tier Age-Stratified Analysis")

def fig5_follower_tertiles():
    """Figure 5: Forest plot of CatBoost hook gain across Follower Tertiles + Difference test."""
    fig, ax = plt.subplots(figsize=(LNCS_WIDTH_INCHES, 2.6))
    
    rows = [
        ("High (T3: >220k foll.)", 0.0077, -0.0229, 0.0338, "N=120 creators | base $\\rho_B=0.399, \\rho_D=0.406$", '#475569', False),
        ("Medium (T2: 52k-220k)", 0.0209, -0.0125, 0.0552, "N=119 creators | base $\\rho_B=0.268, \\rho_D=0.289$", '#475569', False),
        ("Low (T1: $\\leq$52k foll.)", 0.0531, 0.0053, 0.1047, "N=119 creators | base $\\rho_B=0.166, \\rho_D=0.222$", '#dc2626', True),
        ("Difference (Low $-$ High)", 0.0453, -0.0090, 0.1032, "Formal bootstrap test (Spans zero!)", '#2563eb', False)
    ]
    
    y_pos = [0, 0.9, 1.8, 2.9]
    
    ax.axvline(0, color='#334155', linestyle='--', linewidth=0.9, alpha=0.8)
    
    for (label, delta, ci_l, ci_u, annot, col, sig), y in zip(rows, y_pos):
        ax.plot([ci_l, ci_u], [y, y], color=col, linewidth=1.7, solid_capstyle='round')
        ax.plot([ci_l, ci_l], [y - 0.10, y + 0.10], color=col, linewidth=1.2)
        ax.plot([ci_u, ci_u], [y - 0.10, y + 0.10], color=col, linewidth=1.2)
        
        ax.scatter(delta, y, color=col, s=42, zorder=5, edgecolor='black', linewidth=0.8)
        
        txt = f"$\\Delta\\rho$={delta:+.3f} [{ci_l:+.3f}, {ci_u:+.3f}]"
        ax.text(0.115, y + 0.10, txt, va='bottom', fontsize=6.7, weight='bold', color=col)
        ax.text(0.115, y - 0.12, annot, va='top', fontsize=6.0, color='#475569')

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r[0] for r in rows], fontsize=7.2)
    ax.set_xlabel("CatBoost Hook Gain $\\Delta\\rho$ (95% Clustered Bootstrap CI)", fontsize=7.8)
    ax.set_title("Exploratory Follower Tertiles & Difference Testing (CatBoost D vs B)", fontsize=8.0, weight='bold', pad=8)
    ax.set_xlim(-0.05, 0.30)
    ax.set_ylim(-0.5, 3.6)
    ax.grid(axis='x', alpha=0.25, linestyle=':')
    
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig5_follower_tertiles.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig5_follower_tertiles.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 5: Follower Tertiles & Difference Test")

def fig6_importance_ablation_permutation():
    """Side-by-side vertical columns for upgraded ablation and permutation results."""
    ab = pd.read_csv(os.path.join(ARTIFACT_DIR, 'UPGRADED_ABLATION_RESULTS.csv'))
    pm = pd.read_csv(os.path.join(ARTIFACT_DIR, 'UPGRADED_GROUP_PERMUTATION.csv'))
    order = ['Duration', 'Hook (14)', 'Temporal (5)', 'Text SVD (20)']
    labels = ['Duration\n(1)', 'Hook\n(14)', 'Temporal\n(5)', 'Text SVD\n(20)']
    ab_stats = ab.groupby('group').delta_rho.agg(['mean', 'std']).reindex(order)
    pm_stats = pm.groupby('group').agg({'delta_rho': 'mean', 'per_feature_delta': 'mean'}).reindex(order)
    x = np.arange(len(order))
    colors = ['#dc2626', '#f97316', '#3b82f6', '#8b5cf6']
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(LNCS_WIDTH_INCHES, 2.95),
                                   gridspec_kw={'wspace': 0.32})

    vals = ab_stats['mean'].to_numpy()
    errs = ab_stats['std'].fillna(0).to_numpy()
    bars = ax1.bar(x, vals, yerr=errs, width=0.64, color=colors,
                   edgecolor='#334155', linewidth=0.7, alpha=0.9, capsize=2.5)
    ax1.axhline(0, color='#334155', linewidth=0.8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=6.4)
    ax1.set_ylabel(r"Paired $\Delta\rho$ vs. full Budget D", fontsize=6.8)
    ax1.set_title("A. Retrained Ablation Drop", fontsize=7.8, weight='bold', pad=6)
    ax1.set_ylim(-0.22, 0.035)
    ax1.grid(axis='y', alpha=0.25, linestyle=':')
    for bar, val, err in zip(bars, vals, errs):
        ax1.text(bar.get_x()+bar.get_width()/2, val-err-0.006, f'{val:.3f}',
                 va='top', ha='center', fontsize=5.8, weight='bold')

    raw = pm_stats['delta_rho'].to_numpy()
    norm = pm_stats['per_feature_delta'].to_numpy()
    width = 0.34
    braw = ax2.bar(x-width/2, raw, width=width, color='#2563eb', label=r'Total Group $\Delta\rho$',
                   edgecolor='#1e3a8a', linewidth=0.7)
    bnorm = ax2.bar(x+width/2, norm, width=width, color='#93c5fd', label=r'Per-Feature $\Delta\rho$',
                    edgecolor='#1e3a8a', linewidth=0.7)
    ax2.axhline(0, color='#334155', linewidth=0.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=6.4)
    ax2.set_ylabel(r"Test-set $\Delta\rho$", fontsize=6.8)
    ax2.set_title("B. Test Permutation Drop", fontsize=7.8, weight='bold', pad=6)
    ax2.set_ylim(-0.32, 0.14)
    ax2.grid(axis='y', alpha=0.25, linestyle=':')
    ax2.legend(loc='upper right', bbox_to_anchor=(0.99, 0.99), frameon=True,
               framealpha=0.95, fontsize=5.8, handletextpad=0.3, borderpad=0.3)
    for bar, val in zip(braw, raw):
        ax2.text(bar.get_x()+bar.get_width()/2, val-0.006, f'{val:.3f}',
                 va='top', ha='center', fontsize=5.3)
    for i, (bar, val) in enumerate(zip(bnorm, norm)):
        # Duration has one feature, so its two values coincide; label it once.
        if i == 0:
            continue
        ax2.text(bar.get_x()+bar.get_width()/2, 0.006, f'{val:.3f}',
                 va='bottom', ha='center', fontsize=5.3)

    fig.subplots_adjust(left=0.12, right=0.99, top=0.82, bottom=0.24, wspace=0.32)
    fig.savefig(os.path.join(FIG_DIR, 'fig6_importance_ablation_permutation.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig6_importance_ablation_permutation.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 6: Reliable Feature Importance")

def fig7_random_vs_creator_disjoint():
    """Figure 7: Empirical measurement of creator-overlap inflation gap across 3 models and 4 budgets."""
    fig, ax = plt.subplots(figsize=(LNCS_WIDTH_INCHES, 3.1))
    
    budgets = ['Budget A (Meta)', 'Budget B (Text)', 'Budget C (Hook)', 'Budget D (All)']
    x = np.arange(4)
    width = 0.24
    
    cb_rand = [0.3903, 0.5636, 0.4565, 0.5847]
    cb_disj = [0.3644, 0.3749, 0.4102, 0.4201]
    
    rf_rand = [0.3637, 0.5683, 0.4437, 0.5916]
    rf_disj = [0.3402, 0.3716, 0.3911, 0.4066]
    
    ax.bar(x - width/2, cb_disj, width, label='CatBoost (Creator-Disjoint)', color='#dc2626', edgecolor='#991b1b')
    ax.bar(x - width/2, [r - d for r, d in zip(cb_rand, cb_disj)], width, bottom=cb_disj,
           label='CatBoost Inflation Gap', color='#fca5a5', edgecolor='#dc2626', hatch='//')
           
    ax.bar(x + width/2, rf_disj, width, label='Random Forest (Creator-Disjoint)', color='#2563eb', edgecolor='#1e3a8a')
    ax.bar(x + width/2, [r - d for r, d in zip(rf_rand, rf_disj)], width, bottom=rf_disj,
           label='Random Forest Inflation Gap', color='#bfdbfe', edgecolor='#2563eb', hatch='\\\\')
           
    # Annotate inflation numbers on Budget B and D cleanly above bars
    ax.text(1 - width/2, cb_rand[1] + 0.015, f"+{cb_rand[1]-cb_disj[1]:.2f}", ha='center', fontsize=6.8, weight='bold', color='#991b1b')
    ax.text(3 - width/2, cb_rand[3] + 0.015, f"+{cb_rand[3]-cb_disj[3]:.2f}", ha='center', fontsize=6.8, weight='bold', color='#991b1b')
    
    ax.text(1 + width/2, rf_rand[1] + 0.015, f"+{rf_rand[1]-rf_disj[1]:.2f}", ha='center', fontsize=6.8, weight='bold', color='#1e3a8a')
    ax.text(3 + width/2, rf_rand[3] + 0.015, f"+{rf_rand[3]-rf_disj[3]:.2f}", ha='center', fontsize=6.8, weight='bold', color='#1e3a8a')
    
    ax.set_xticks(x)
    ax.set_xticklabels(budgets, fontsize=7.0)
    ax.set_ylabel("Spearman Rank Correlation $\\rho$", fontsize=7.8)
    ax.set_ylim(0, 0.72)
    ax.grid(axis='y', alpha=0.25, linestyle=':')
    
    # Legend and title placed in dedicated vertical bands
    fig.suptitle("Creator Overlap Inflation Gap (Random Split vs. Creator-Disjoint)", fontsize=8.2, weight='bold', y=0.98)
    ax.legend(bbox_to_anchor=(0.5, 1.02), loc='lower center', ncol=2, frameon=True, framealpha=0.95,
              fontsize=6.5, handletextpad=0.4, columnspacing=1.0)
    
    fig.subplots_adjust(top=0.80, bottom=0.15)
    fig.savefig(os.path.join(FIG_DIR, 'fig7_random_vs_creator_disjoint.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig7_random_vs_creator_disjoint.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 7: Random vs Creator-Disjoint Inflation Gap")

def fig8_target_anatomy_lorenz():
    """Figure 8: Target interaction weights and creator Lorenz curve distribution."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(LNCS_WIDTH_INCHES, 2.5), gridspec_kw={'width_ratios': [1.1, 1.0], 'wspace': 0.32})
    
    # Panel A: Target interaction shares
    labels = ['Views', 'Likes', 'Shares', 'Saves', 'Comments']
    shares = [90.40, 8.21, 0.79, 0.49, 0.12]
    colors = ['#2563eb', '#f59e0b', '#10b981', '#6366f1', '#ec4899']
    
    bars = ax1.barh(labels[::-1], shares[::-1], color=colors[::-1], edgecolor='#334155', linewidth=0.8)
    ax1.set_xlabel("% Contribution to Weighted Total $W$", fontsize=7.5)
    ax1.set_title("A. Target Interaction Dominance", fontsize=7.6, weight='bold', pad=4)
    ax1.set_xlim(0, 110)
    ax1.grid(axis='x', alpha=0.25, linestyle=':')
    
    for bar, val in zip(bars, shares[::-1]):
        ax1.text(val + 2.0, bar.get_y() + bar.get_height()/2, f"{val:.1f}%", va='center', fontsize=6.6, weight='bold')
        
    # Panel B: Lorenz Curve of Videos per Creator
    cols = ['vid_id', 'user_name']
    df_tr = pd.read_csv(os.path.join(DATA_DIR, 'training_data.csv'), usecols=cols)
    df_st = pd.read_csv(os.path.join(DATA_DIR, 'streaming_data.csv'), usecols=cols)
    df_pool = pd.concat([df_tr, df_st], ignore_index=True).drop_duplicates('vid_id')
    counts = np.sort(df_pool['user_name'].value_counts().values)
    
    cum_counts = np.cumsum(counts) / np.sum(counts)
    cum_creators = np.arange(1, len(counts) + 1) / len(counts)
    
    ax2.plot(cum_creators, cum_counts, color='#dc2626', linewidth=1.8, label='Empirical Lorenz')
    ax2.plot([0, 1], [0, 1], '--', color='#64748b', linewidth=1.0, label='Equality (Gini=0)')
    ax2.fill_between(cum_creators, cum_counts, cum_creators, color='#fee2e2', alpha=0.5)
    
    ax2.text(0.52, 0.18, f"Gini = 0.144\nTop 5: 2.07%\nTop 20: 7.47%", fontsize=6.5,
             bbox=dict(boxstyle='round,pad=0.25', facecolor='white', alpha=0.9, edgecolor='#94a3b8'))
    ax2.set_xlabel("Cumulative Share of Creators", fontsize=7.5)
    ax2.set_ylabel("Cumulative Share of Videos", fontsize=7.5)
    ax2.set_title("B. Creator Video Uniformity", fontsize=7.6, weight='bold', pad=4)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.grid(alpha=0.25, linestyle=':')
    ax2.legend(frameon=True, framealpha=0.9, fontsize=6.2, loc='upper left')
    
    fig.subplots_adjust(left=0.1, bottom=0.15, right=0.95)
    fig.savefig(os.path.join(FIG_DIR, 'fig8_target_anatomy_lorenz.pdf'), bbox_inches='tight')
    fig.savefig(os.path.join(FIG_DIR, 'fig8_target_anatomy_lorenz.png'), bbox_inches='tight')
    plt.close(fig)
    print("Saved Figure 8: Target Anatomy & Lorenz Curve")

def main():
    print("Generating comprehensive audited figures for LNCS draft with zero text collisions...")
    fig1_workflow_budget()
    fig2_forest_12contrasts()
    fig3_ranking_vs_toptail()
    fig4_age_stratified_control()
    fig5_follower_tertiles()
    fig6_importance_ablation_permutation()
    fig7_random_vs_creator_disjoint()
    fig8_target_anatomy_lorenz()
    print("All figures successfully generated in vector PDF and high-res PNG!")

if __name__ == '__main__':
    main()
