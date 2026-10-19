#!/usr/bin/env python3
"""Author-disjoint multimodal pilot on all 9,116 exposure-eligible videos.

The media IDs not in the direct interaction crosswalk use the fully audited
rank mapping and are marked as inferred in every prediction row.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from task_b40_tsinghua_text_pilot import SEEDS, choose_weights, percentile, scores
from task_b44_tsinghua_multimodal_pilot import MEDIA, MODELS, fit_predict


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"


def load_cohort() -> tuple[pd.DataFrame, np.ndarray]:
    cohort = pd.read_csv(OUT / "video_cohort.csv")
    title = pd.read_csv(OUT / "video_text.csv")
    mapping = pd.read_csv(OUT / "full_media_rank_mapping.csv",
                          usecols=["pid", "pid_media_rank_inferred",
                                   "directly_verified_by_interaction"])
    cohort = cohort.merge(title, on="pid", validate="one_to_one")
    cohort = cohort.merge(mapping, on="pid", validate="one_to_one")
    cohort = cohort[cohort.eligible_20].reset_index(drop=True)
    assert len(cohort) == 9116 and cohort.pid_media_rank_inferred.is_unique
    visual = []
    asr = []
    for mid in cohort.pid_media_rank_inferred.astype(int):
        vf = MEDIA / "video_feature_total" / f"{mid}.npy"
        af = MEDIA / "asr_en" / f"{mid}.txt"
        if not vf.exists() or not af.exists():
            raise FileNotFoundError(f"Missing mapped media/ASR for {mid}")
        arr = np.load(vf, allow_pickle=False)
        if arr.shape != (8, 256) or not np.isfinite(arr).all():
            raise ValueError(f"Invalid visual feature {vf}")
        visual.append(np.concatenate([arr[0], arr.mean(0), arr.std(0)]))
        asr.append(af.read_text(encoding="utf-8", errors="replace"))
    cohort["asr_en"] = asr
    return cohort, np.asarray(visual, dtype=np.float32)


def main() -> None:
    cohort, visual = load_cohort()
    metrics, rows, selections = [], [], []
    for seed in SEEDS:
        outer = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
        train_idx, test_idx = next(outer.split(cohort, groups=cohort.author_id))
        train, test = cohort.iloc[train_idx].copy(), cohort.iloc[test_idx].copy()
        assert not set(train.author_id) & set(test.author_id)
        inner = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed + 10000)
        a_idx, v_idx = next(inner.split(train, groups=train.author_id))
        a, v = train.iloc[a_idx], train.iloc[v_idx]
        inner_pred = fit_predict(a, v, visual[train_idx[a_idx]], visual[train_idx[v_idx]], seed)
        wr, wt, _ = choose_weights(v.effective_view_rate_beta11.to_numpy(float),
                                   v.author_id.to_numpy(),
                                   {"catboost_text": inner_pred["multimodal_catboost"],
                                    "within_pairlogit": inner_pred["multimodal_pairlogit"],
                                    "tail_classifier": inner_pred["multimodal_tail"]})
        pred = fit_predict(train, test, visual[train_idx], visual[test_idx], seed)
        if wr == 0 and wt == 0:
            pred["pareto_gate"] = pred["multimodal_catboost"].copy()
        else:
            pred["pareto_gate"] = ((1 - wr - wt) * percentile(pred["multimodal_catboost"])
                                    + wr * percentile(pred["multimodal_pairlogit"])
                                    + wt * percentile(pred["multimodal_tail"]))
        selections.append({"seed": seed, "pair_weight": wr, "tail_weight": wt,
                           "n_train": len(train), "n_test": len(test),
                           "direct_test_videos": int(test.directly_verified_by_interaction.sum())})
        y = test.effective_view_rate_beta11.to_numpy(float)
        authors = test.author_id.to_numpy()
        for name in MODELS:
            sc = scores(y, np.asarray(pred[name]), authors)
            metrics.append({"seed": seed, "model": name, "n_test": len(test),
                            "pooled_spearman": sc[0], "creator_centered_spearman": sc[1],
                            "ndcg_top10pct": sc[2], "precision_top10pct": sc[3]})
            rows.extend({"seed": seed, "model": name, "pid_full": int(pid),
                         "pid_media": int(mid), "author_id": int(author),
                         "directly_verified_by_interaction": bool(verified),
                         "y_true": float(yi), "y_pred": float(pi)}
                        for pid, mid, author, verified, yi, pi in zip(
                            test.pid, test.pid_media_rank_inferred, authors,
                            test.directly_verified_by_interaction, y, pred[name]))
        print(f"seed={seed} test={len(test)} selected pair={wr} tail={wt}", flush=True)
    pd.DataFrame(metrics).to_csv(OUT / "full_multimodal_seed_metrics.csv", index=False)
    pd.DataFrame(rows).to_csv(OUT / "full_multimodal_predictions.csv", index=False)
    pd.DataFrame(selections).to_csv(OUT / "full_multimodal_inner_selection.csv", index=False)
    print(pd.DataFrame(metrics).groupby("model")[["pooled_spearman", "creator_centered_spearman",
                                                "ndcg_top10pct", "precision_top10pct"]].mean().round(5).to_string())


if __name__ == "__main__":
    main()
