"""Create the compact submission figure from audited aggregate results."""

from pathlib import Path

import matplotlib.pyplot as plt


OUT = Path(__file__).resolve().parents[1] / "aciids_lncs_draft" / "figures" / "fig_submission_protocol_duration.pdf"


def main() -> None:
    plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.0), gridspec_kw={"width_ratios": [0.9, 1.1]})

    ax = axes[0]
    labels = ["Video-random\nKFold", "Creator-grouped\nGroupKFold"]
    scores = [0.5963, 0.4278]
    bars = ax.bar(labels, scores, width=0.55, color=["#496c9b", "#288777"])
    ax.set_ylim(0, 0.7)
    ax.set_ylabel("Spearman correlation")
    ax.set_title("A. Same-five-fold protocol diagnostic")
    ax.spines[["top", "right"]].set_visible(False)
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 0.015, f"{score:.3f}", ha="center")

    ax = axes[1]
    labels = ["All posts", "Zero-coded duration", "Positive duration"]
    estimates = [0.0466, 0.1021, 0.0203]
    lows = [0.0233, 0.0494, -0.0127]
    highs = [0.0697, 0.1501, 0.0512]
    yy = [2, 1, 0]
    colors = ["#32669b", "#b47332", "#288777"]
    for y, est, lo, hi, color in zip(yy, estimates, lows, highs, colors):
        ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt="o", capsize=3, color=color, markersize=6)
        ax.text(hi + 0.004, y, f"{est:+.3f}", va="center", fontsize=8)
    ax.axvline(0, color="0.45", lw=0.8, ls="--")
    ax.set_yticks(yy, labels)
    ax.set_xlim(-0.035, 0.185)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel("CatBoost descriptor increment, D minus B")
    ax.set_title("B. Exploratory duration-status refits")
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout(w_pad=3.1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
