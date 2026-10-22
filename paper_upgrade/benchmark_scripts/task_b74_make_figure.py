"""Main figure of the standard-ViTIED manuscript, drawn from the CSV outputs only.

(a) post-random vs creator-grouped five-fold rho per input set;
(b) mean held-out rho per duration treatment for the three input sets.
Vector PDF at final column width; markers differ by set so the figure survives grayscale printing.
"""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SETS = ["A", "B", "B_E5"]
LABEL = {"A": "A", "B": "B", "B_E5": "B$_{E5}$"}
COLOR = {"A": "#444444", "B": "#0072B2", "B_E5": "#D55E00"}
MARK = {"A": "o", "B": "s", "B_E5": "^"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--png")
    a = ap.parse_args()
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 8,
                         "legend.fontsize": 7.5, "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42})
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(4.6, 5.0), gridspec_kw={"height_ratios": [1, 2.2], "hspace": 0.55})

    e1 = pd.read_csv(os.path.join(a.src, "e1_protocol.csv"))
    for i, s in enumerate(SETS):
        v = e1[(e1.scheme == "video_random_kfold5") & (e1.budget == s)].iloc[0].fold_mean_rho
        g = e1[(e1.scheme == "creator_grouped_kfold5") & (e1.budget == s)].iloc[0].fold_mean_rho
        y = len(SETS) - 1 - i
        ax1.plot([g, v], [y, y], color="#999999", lw=1.2, zorder=1)
        ax1.scatter([g], [y], marker="o", s=34, color=COLOR[s], zorder=3)
        ax1.scatter([v], [y], marker="D", s=34, facecolor="white", edgecolor=COLOR[s], linewidth=1.4, zorder=3)
        ax1.text(max(v, g) + 0.012, y, f"gap {v - g:+.2f}", va="center", fontsize=7.5)
    ax1.set_yticks(range(len(SETS)))
    ax1.set_yticklabels([LABEL[s] for s in SETS][::-1])
    ax1.set_xlim(0.30, 0.68)
    ax1.set_xlabel("Spearman $\\rho$ (five-fold mean)")
    ax1.scatter([], [], marker="o", s=34, color="black", label="creator-grouped")
    ax1.scatter([], [], marker="D", s=34, facecolor="white", edgecolor="black", linewidth=1.4, label="post-random")
    ax1.legend(loc="upper right", frameon=False, handletextpad=0.2, borderpad=0.1)
    ax1.set_title("(a) Evaluation unit", loc="left", fontsize=8.5)

    e3 = pd.read_csv(os.path.join(a.src, "e3_duration.csv"))
    e3 = e3[e3.contrast.isna()]
    x2 = pd.read_csv(os.path.join(a.src, "x2_duration_keepflag.csv"))
    rows = [("Drop value and flag", e3, "drop", "mean_rho"),
            ("Drop value, keep flag", x2, "value_dropped_keepflag", "pooled_rho_mean"),
            ("Repair, clear flag", e3, "repair", "mean_rho"),
            ("Repair, keep flag", x2, "repair_keepflag", "pooled_rho_mean"),
            ("Raw (zeros kept)", e3, "raw", "mean_rho"),
            ("Zero $\\rightarrow$ missing + flag", e3, "flag", "mean_rho")]
    for i, (lab, df, mode, col) in enumerate(rows):
        y = len(rows) - 1 - i
        for s in SETS:
            r = df[(df["mode"] == mode) & (df.budget == s)].iloc[0]
            ax2.scatter([r[col]], [y], marker=MARK[s], s=30, color=COLOR[s], zorder=3, label=LABEL[s] if i == 0 else None)
        ax2.axhline(y, color="#e6e6e6", lw=0.6, zorder=0)
    ax2.set_yticks(range(len(rows)))
    ax2.set_yticklabels([r[0] for r in rows][::-1])
    ax2.set_xlim(0.05, 0.47)
    ax2.set_xlabel("Spearman $\\rho$ (mean of five creator-disjoint splits)")
    ax2.legend(loc="lower left", frameon=False, title="Input set", title_fontsize=7.5, handletextpad=0.2, borderpad=0.1)
    ax2.set_title("(b) Duration treatment", loc="left", fontsize=8.5)
    fig.subplots_adjust(left=0.35, right=0.98, top=0.95, bottom=0.09)
    fig.savefig(a.out)
    if a.png:
        fig.savefig(a.png, dpi=200)
    print("figure written to", a.out)


if __name__ == "__main__":
    main()
