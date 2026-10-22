"""Readable, single-column LNCS figure for the two benchmark questions.

Values are audited aggregates already reported in the submission manuscript.
The protocol bars compare different held-out sets, so the chart is descriptive.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


OUT = Path(__file__).resolve().parents[1] / "aciids_lncs_draft/figures/fig_submission_main_result.pdf"


def main():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.2,
        "axes.titlesize": 9.5, "axes.labelsize": 9.0,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "pdf.fonttype": 42,
    })
    fig, (split, delta) = plt.subplots(2, 1, figsize=(4.8, 4.35),
                                       gridspec_kw={"height_ratios": [0.85, 1.15]})
    fig.subplots_adjust(left=.24, right=.97, top=.94, bottom=.13, hspace=.70)

    scores = [0.5963, 0.4278]
    labels = ["Video-random\nKFold(5)", "Creator-grouped\nGroupKFold(5)"]
    bars = split.barh([1, 0], scores, height=.48,
                      color=["#d5e0e7", "#59788d"], edgecolor="#263e4d", linewidth=.8)
    split.set_yticks([1, 0], labels)
    split.set_xlim(0, .70)
    split.set_xticks([0, .2, .4, .6])
    split.set_xlabel("CatBoost D held-out Spearman $\\rho$")
    split.set_title("A. Evaluation unit (descriptive comparison)", loc="left", pad=8, weight="bold")
    for bar, value in zip(bars, scores):
        split.text(value + .015, bar.get_y() + bar.get_height()/2, f"{value:.3f}", va="center")

    labels = ["Original, all posts", "Zero-coded duration", "Positive duration", "Repaired full cohort"]
    estimates = np.array([.0466, .1021, .0203, .0285])
    lower = np.array([.0233, .0494, -.0127, .0031])
    upper = np.array([.0697, .1501, .0512, .0525])
    y = np.arange(3, -1, -1)
    marks = ["o", "s", "^", "D"]
    fills = ["#3d607c", "#b9703e", "white", "#3d607c"]
    for pos, value, lo, hi, marker, fill in zip(y, estimates, lower, upper, marks, fills):
        delta.errorbar(value, pos, xerr=[[value-lo], [hi-value]], fmt=marker,
                       ms=5.5, mfc=fill, mec="#253c4b", ecolor="#253c4b", color="#253c4b",
                       lw=1.15, capsize=2.6, zorder=3)
    delta.axvline(0, color="#666666", lw=.85, ls="--", zorder=1)
    delta.set_yticks(y, labels)
    delta.set_xlim(-.04, .17)
    delta.set_xticks([-.04, 0, .04, .08, .12, .16])
    delta.set_ylim(-.65, 3.65)
    delta.set_xlabel("CatBoost D minus B: pooled $\\Delta\\rho$ (95% CI)")
    delta.set_title("B. Opening-descriptor increment and duration coding", loc="left", pad=8, weight="bold")
    for ax in (split, delta):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="both", length=3, width=.7)
        ax.grid(axis="x", color="#e2e5e7", lw=.6, zorder=0)
        ax.set_axisbelow(True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
