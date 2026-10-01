"""Generate deterministic English figures from frozen ACIIDS artifacts."""
from pathlib import Path
import csv
import collections
import statistics
import math

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "aciids_lncs_draft" / "figures"
ART = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def workflow():
    fig, ax = plt.subplots(figsize=(11, 3.2))
    ax.axis("off")
    boxes = [
        (0.03, "Raw\ncohort", "lineage +\ndeduplication"),
        (0.22, "Timing\nquarantine", "publication vs.\nearly observed"),
        (0.41, "Budgets\nA--D", "metadata / text /\nhook descriptors"),
        (0.60, "Creator-disjoint\nsplits", "5 repeated\nseeds"),
        (0.79, "Models +\ninference", "CatBoost / RF /\nRidge + Holm"),
    ]
    colors = ["#dbeafe", "#fef3c7", "#dcfce7", "#ede9fe", "#fee2e2"]
    for i, (x, title, detail) in enumerate(boxes):
        patch = FancyBboxPatch((x, 0.32), 0.14, 0.38, boxstyle="round,pad=0.02",
                               facecolor=colors[i], edgecolor="#334155", linewidth=1.2)
        ax.add_patch(patch)
        ax.text(x + 0.07, 0.56, title, ha="center", va="center", weight="bold")
        ax.text(x + 0.07, 0.40, detail, ha="center", va="center", fontsize=8)
        if i < len(boxes) - 1:
            ax.add_patch(FancyArrowPatch((x + 0.145, 0.51), (boxes[i + 1][0] - 0.005, 0.51),
                                         arrowstyle="->", mutation_scale=13, color="#475569"))
    ax.text(0.5, 0.90, "Auditable information-budget benchmark for cold-start generalization",
            ha="center", va="center", fontsize=13, weight="bold")
    fig.savefig(OUT / "aciids_workflow.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def performance():
    rows = list(csv.DictReader((ART / "CREATOR_DISJOINT_RESULTS.csv").open(encoding="utf-8")))
    grouped = collections.defaultdict(list)
    for r in rows:
        grouped[(r["model"], r["budget"])].append(float(r["spearman"]))
    budgets = ["BUDGET_A", "BUDGET_B", "BUDGET_C", "BUDGET_D"]
    labels = ["A", "B", "C", "D"]
    models = ["Ridge", "RandomForest", "CatBoost"]
    colors = ["#64748b", "#2563eb", "#dc2626"]
    fig, ax = plt.subplots(figsize=(8.8, 4.7))
    offsets = [-0.24, 0, 0.24]
    for model, color, offset in zip(models, colors, offsets):
        means = [statistics.mean(grouped[(model, b)]) for b in budgets]
        sds = [statistics.stdev(grouped[(model, b)]) for b in budgets]
        ax.errorbar([i + offset for i in range(4)], means, yerr=sds, fmt="o-", capsize=3,
                    linewidth=1.8, markersize=5, color=color, label=model)
    ax.set_xticks(range(4), labels)
    ax.set_xlabel("Information budget")
    ax.set_ylabel("Spearman rank correlation (mean $\\pm$ SD)")
    ax.set_title("Creator-disjoint performance across audited budgets")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncol=3, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "model_performance.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def shap_groups():
    rows = list(csv.DictReader((ART / "SHAP_GROUP_IMPORTANCE.csv").open(encoding="utf-8")))
    order = ["Text_SVD", "Metadata_Technical", "Hook_Multimodal", "Metadata_Temporal"]
    display = ["Text SVD", "Technical metadata", "Hook multimodal", "Temporal metadata"]
    values = {r["feature_group"]: float(r["relative_share_pct"]) for r in rows}
    vals = [values[k] for k in order]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    bars = ax.barh(display[::-1], vals[::-1], color=["#7c3aed", "#f59e0b", "#10b981", "#3b82f6"])
    ax.set_xlabel("Relative mean absolute SHAP share (%)")
    ax.set_title("CatBoost Budget D: grouped TreeSHAP importance")
    ax.set_xlim(0, max(vals) * 1.22)
    for bar, val in zip(bars, vals[::-1]):
        ax.text(val + 0.7, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", weight="bold")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "shap_groups.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def budget_taxonomy():
    """Show the observation horizon and feature composition of each budget."""
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.text(5, 4.85, "Information budgets separate availability from modality",
            ha="center", va="center", fontsize=13, weight="bold")
    ax.text(0.55, 4.25, "Budget", weight="bold", color="#334155")
    ax.text(2.0, 4.25, "Publication-observable", weight="bold", color="#1d4ed8")
    ax.text(6.15, 4.25, "First 5 seconds", weight="bold", color="#c2410c")
    rows = [("A", "Metadata", "", "6"), ("B", "Metadata + text", "", "26"),
            ("C", "Metadata", "Hook descriptors", "20"),
            ("D", "Metadata + text", "Hook descriptors", "40")]
    ys = [3.45, 2.65, 1.85, 1.05]
    for (budget, pub, hook, n), y in zip(rows, ys):
        ax.text(0.55, y + 0.18, budget, fontsize=13, weight="bold", color="#0f172a")
        ax.add_patch(Rectangle((1.65, y), 3.9 if "text" in pub else 2.0, 0.38,
                               facecolor="#dbeafe", edgecolor="#2563eb", linewidth=1))
        ax.text(1.8, y + 0.19, pub, va="center", fontsize=9)
        if hook:
            ax.add_patch(Rectangle((6.0, y), 2.1, 0.38, facecolor="#ffedd5",
                                   edgecolor="#ea580c", linewidth=1))
            ax.text(6.15, y + 0.19, hook, va="center", fontsize=9)
        ax.text(8.55, y + 0.19, f"{n} features", va="center", fontsize=9, weight="bold")
    ax.text(5, 0.32,
            "Excluded from every budget: scrape-time engagement, creator profile, music usage",
            ha="center", va="center", fontsize=8, color="#991b1b",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#fef2f2", edgecolor="#fca5a5"))
    fig.tight_layout()
    fig.savefig(OUT / "budget_taxonomy.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def temporal_confounding():
    """Visualize the age truncation that invalidates a clean chronological test."""
    rows = list(csv.DictReader((ART / "TEMPORAL_SUPPORT_TABLE.csv").open(encoding="utf-8")))
    labels = ["Jun 01", "Jun 10", "Jun 15"]
    train = [float(r["age_train_median"]) for r in rows]
    test = [float(r["age_test_median"]) for r in rows]
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    x = range(len(labels))
    width = 0.32
    ax.bar([i - width / 2 for i in x], train, width, label="Train median age", color="#2563eb")
    ax.bar([i + width / 2 for i in x], test, width, label="Test median age", color="#f97316")
    ax.set_xticks(list(x), labels)
    ax.set_ylabel("Video age at scrape (hours; median)")
    ax.set_title("Chronological splits change video maturity, not only calendar time", pad=12)
    ax.set_yscale("log")
    ax.set_ylim(bottom=50, top=4500)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=True, facecolor="white", framealpha=0.9, edgecolor="none", ncol=2, loc="upper right")
    for i, (tr, te) in enumerate(zip(train, test)):
        ax.text(i - width / 2, tr * 1.15, f"{tr:.0f}h", ha="center", va="bottom", fontsize=8.5, weight="bold", color="#1e3a8a")
        ax.text(i + width / 2, te * 1.15, f"{te:.0f}h", ha="center", va="bottom", fontsize=8.5, weight="bold", color="#c2410c")
    fig.tight_layout()
    fig.savefig(OUT / "temporal_confounding.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def dataset_overview():
    """Summarize the verified cohort and the retrospective target."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.25),
                             gridspec_kw={"width_ratios": [1.0, 1.25]})
    ax = axes[0]
    labels = ["Training", "Streaming", "Pooled"]
    rows = [5819, 1227, 7046]
    bars = ax.bar(labels, rows, color=["#2563eb", "#f97316", "#64748b"])
    ax.set_ylabel("Videos")
    ax.set_title("Verified cohort size")
    ax.set_ylim(0, 8200)
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, rows):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 150, f"{value:,}",
                ha="center", fontsize=8.5, weight="bold")
    ax = axes[1]
    components = ["Views", "Likes", "Comments", "Shares", "Saves"]
    weights = [1, 3, 5, 7, 4]
    bars = ax.barh(components[::-1], weights[::-1],
                   color=["#94a3b8", "#f59e0b", "#ef4444", "#10b981", "#3b82f6"])
    ax.set_xlabel("Weight in $W_i$")
    ax.set_title("Retrospective target construction")
    ax.set_xlim(0, 8.2)
    ax.grid(axis="x", alpha=0.25)
    for bar, value in zip(bars, weights[::-1]):
        ax.text(value + 0.18, bar.get_y() + bar.get_height() / 2, str(value),
                va="center", fontsize=8.5, weight="bold")
    fig.suptitle("Dataset is a pooled single-scrape cohort, not a prospective stream",
                 fontsize=12, weight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "dataset_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def error_analysis():
    """Show calibration and residual structure for the headline model."""
    path = ART / "ROW_LEVEL_PREDICTIONS.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    rows = [r for r in rows if r["seed"] == "42" and r["budget"] == "BUDGET_D"
            and r["model"] == "CatBoost"]
    truth = [float(r["y_true"]) for r in rows]
    pred = [float(r["y_pred"]) for r in rows]
    residual = [p - y for p, y in zip(pred, truth)]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.25))
    ax = axes[0]
    ax.scatter(truth, pred, s=5, alpha=0.18, color="#2563eb", edgecolors="none")
    lo, hi = min(truth + pred), max(truth + pred)
    ax.plot([lo, hi], [lo, hi], "--", color="#dc2626", linewidth=1)
    ax.set_xlabel("Observed target $y$")
    ax.set_ylabel("Predicted target $\\hat{y}$")
    ax.set_title("Prediction calibration")
    ax.grid(alpha=0.2)
    ax = axes[1]
    ax.hist(residual, bins=35, color="#f97316", alpha=0.88, edgecolor="white")
    ax.axvline(0, color="#334155", linestyle="--", linewidth=1)
    ax.set_xlabel("Residual $\\hat{y}-y$")
    ax.set_ylabel("Videos")
    ax.set_title("Residual distribution")
    ax.grid(axis="y", alpha=0.2)
    fig.suptitle("Where CatBoost Budget D succeeds and fails (seed 42)",
                 fontsize=12, weight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "error_analysis.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def ablation():
    """Show the sensitivity of ranking quality to feature-group removal."""
    rows = list(csv.DictReader((ART / "B04_ABLATION_RESULTS.csv").open(encoding="utf-8")))
    grouped = collections.defaultdict(list)
    for r in rows:
        if r["condition"] != "Full_Model_Control":
            grouped[r["condition"]].append(float(r["delta_spearman_vs_full"]))
    order = ["Ablate_Metadata_Technical", "Ablate_All_Metadata",
             "Ablate_Hook_Multimodal", "Ablate_Text_SVD",
             "Ablate_Metadata_Temporal", "Ablate_Hook_and_Text",
             "Permutation_Null_Control"]
    labels = ["Duration", "All metadata", "Hook", "Text", "Temporal", "Hook + text", "Shuffled target"]
    means = [statistics.mean(grouped[k]) for k in order]
    sds = [statistics.stdev(grouped[k]) if len(grouped[k]) > 1 else 0 for k in order]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    colors = ["#dc2626" if v < -0.02 else "#64748b" for v in means]
    bars = ax.barh(labels[::-1], means[::-1], xerr=sds[::-1], color=colors[::-1],
                   alpha=0.9, capsize=3)
    ax.axvline(0, color="#334155", linewidth=1)
    ax.set_xlabel("$\\Delta$ Spearman relative to full Budget D")
    ax.set_title("Ablation sensitivity across repeated seeds")
    ax.grid(axis="x", alpha=0.25)
    ax.set_xlim(-0.58, 0.04)
    for bar, value, sd in zip(bars, means[::-1], sds[::-1]):
        offset = -(sd + 0.012) if value < 0 else 0.008
        ha = "right" if value < 0 else "left"
        ax.text(value + offset,
                bar.get_y() + bar.get_height() / 2, f"{value:+.3f}",
                va="center", ha=ha, fontsize=8.5, weight="bold", color="#1e293b")
    fig.tight_layout()
    fig.savefig(OUT / "ablation_sensitivity.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    workflow()
    performance()
    shap_groups()
    budget_taxonomy()
    temporal_confounding()
    dataset_overview()
    error_analysis()
    ablation()
    print("ACIIDS_FIGURES_GENERATED")
