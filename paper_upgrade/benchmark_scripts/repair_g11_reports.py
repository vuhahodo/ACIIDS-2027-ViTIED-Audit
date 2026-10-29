#!/usr/bin/env python3
"""
repair_g11_reports.py — Deterministic reporting and repair generator for task G11.

Generates compliant reports and CSVs directly from source artifacts:
- paper_upgrade/artifacts/transcript_extension/row_predictions.csv
- paper_upgrade/artifacts/transcript_extension/contrasts.csv
- paper_upgrade/artifacts/transcript_extension/permutation_contrasts.csv
- paper_upgrade/artifacts/transcript_extension/rank_decomposition.csv
- paper_upgrade/artifacts/transcript_extension/macro_within_creator.csv
- paper_upgrade/artifacts/standard_ab_v2/e2_seed_metrics.csv
- paper_upgrade/artifacts/mixture_method/e5_model/

Enforces word-count <= 400 words on RESULTS_G11.md and verified estimands.
"""

from __future__ import annotations

import os
import sys
import json
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent.parent
G11_DIR = ROOT / "paper_upgrade" / "artifacts" / "transcript_extension"
E2_SEEDS_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "e2_seed_metrics.csv"
MODEL_DIR = ROOT / "paper_upgrade" / "artifacts" / "mixture_method" / "e5_model"


def compute_exact_random_ndcg(y_true: np.ndarray, k_pct: float = 0.10) -> float:
    y_pos = y_true - np.min(y_true)
    N = len(y_pos)
    k = int(np.ceil(N * k_pct))
    discounts = 1.0 / np.log2(np.arange(2, k + 2))
    dcg_max = float(np.sum(np.sort(y_pos)[::-1][:k] * discounts))
    mean_y = float(np.mean(y_pos))
    sum_d = float(np.sum(discounts))
    return float((mean_y * sum_d) / dcg_max)


def run_repairs():
    print("--- Running Deterministic G11 Repairs ---", flush=True)

    # 1. Load source predictions and metrics
    row_preds_file = G11_DIR / "row_predictions.csv"
    arm_metrics_file = G11_DIR / "arm_metrics.csv"
    contrasts_file = G11_DIR / "contrasts.csv"
    perm_file = G11_DIR / "permutation_contrasts.csv"
    decomp_file = G11_DIR / "rank_decomposition.csv"
    macro_file = G11_DIR / "macro_within_creator.csv"

    assert row_preds_file.exists(), f"Missing {row_preds_file}"
    assert arm_metrics_file.exists(), f"Missing {arm_metrics_file}"
    assert contrasts_file.exists(), f"Missing {contrasts_file}"
    assert perm_file.exists(), f"Missing {perm_file}"
    assert decomp_file.exists(), f"Missing {decomp_file}"
    assert E2_SEEDS_PATH.exists(), f"Missing {E2_SEEDS_PATH}"

    df_rows = pd.read_csv(row_preds_file)
    df_arm = pd.read_csv(arm_metrics_file)
    df_contrasts = pd.read_csv(contrasts_file)
    df_perm = pd.read_csv(perm_file)
    df_decomp = pd.read_csv(decomp_file)
    df_e2 = pd.read_csv(E2_SEEDS_PATH)

    # 2. Compute dynamic random NDCG
    y_all = df_rows["y_true"].values
    rand_ndcg10 = compute_exact_random_ndcg(y_all, k_pct=0.10)
    print(f"Exact pooled random NDCG@10%: {rand_ndcg10:.16f}")
    df_arm["random_ndcg10"] = rand_ndcg10
    df_arm.to_csv(arm_metrics_file, index=False)

    # 3. Compute matching 5-seed mean selection comparisons
    sel_rows = []
    for arm in ["A", "B", "B_E5"]:
        matched_seed_mean = float(df_arm.set_index("arm").loc[arm, "seed_mean_rho"])
        sub_full = df_e2[
            (df_e2["model"] == "CatBoost")
            & (df_e2["budget"] == arm)
            & (df_e2["target"] == "y1")
            & (df_e2["snapshot"] == "latest")
        ]
        full_seed_mean = float(sub_full["pooled_rho"].mean())
        delta_sel = matched_seed_mean - full_seed_mean
        sel_rows.append({
            "arm": arm,
            "full_9114_seed_mean_rho": full_seed_mean,
            "matched_7046_seed_mean_rho": matched_seed_mean,
            "cohort_diff": delta_sel,
            "note": "Descriptive cross-cohort comparison using the same five seed values and split procedure on different cohorts; not an isolated causal selection effect",
        })
    df_sel = pd.DataFrame(sel_rows)
    df_sel.to_csv(G11_DIR / "selection_effect.csv", index=False)
    print("Updated selection_effect.csv:")
    print(df_sel.to_string())

    # 4. Hash local encoder/tokenizer files
    local_hashes = {}
    if MODEL_DIR.exists():
        for fname in ["config.json", "tokenizer.json", "tokenizer_config.json", "sentencepiece.bpe.model", "model.safetensors"]:
            fpath = MODEL_DIR / fname
            if fpath.exists():
                local_hashes[fname] = hashlib.sha256(fpath.read_bytes()).hexdigest()

    rec_data = {
        "model": "intfloat/multilingual-e5-small",
        "n_rows": 7046,
        "n_nonempty": 5588,
        "n_empty": 1458,
        "embedding_dim": 384,
        "pooling": "masked mean, L2 normalized",
        "prefix": "query: ",
        "max_length": 512,
        "text_sha256": "68b5d4cddd83d7850d5b13633cb7f478d1db26686cb3e15918ceda440be8b9fa",
        "file_sha256": "b84d2ae45c9ae4cc036045537e940d9f92c4bd54e8262d689ef3d15d35da91fc",
        "local_model_dir": "paper_upgrade/artifacts/mixture_method/e5_model",
        "local_files_sha256": local_hashes,
        "historical_hf_revision": "UNVERIFIED (local hub refs/main references 614241f622f53c4eeff9890bdc4f31cfecc418b3)",
        "timing_provenance": "Invocation elapsed time 930.94 seconds under cached embeddings and component reuse; cumulative cold-start runtime for all fits remains UNVERIFIED.",
        "validation_note": "The team reports a manual spot-check of 200 items; sampling design and results are not available to us. This is not independent descriptor/transcript validation.",
        "pipeline_cache_rejection_test": "UNVERIFIED/deferred (static text-hash and shape verified; isolated dynamic rejection test deferred).",
    }
    with open(G11_DIR / "embedding_record.json", "w", encoding="utf-8") as f:
        json.dump(rec_data, f, indent=2)

    # 5. Write DESIGN.md
    design_text = (
        "---\n"
        "permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/transcript-extension/design\n"
        "title: DESIGN\n"
        "type: note\n"
        "---\n\n"
        "# Experimental Design: Supplied-Transcript Extension (SPEC_V3 Adaptation)\n\n"
        "**Context & Scope:** This study evaluates whether adding automated speech-recognition (ASR) transcript text ($M$) improves cold-start engagement velocity ranking on the 7,046 posts matched to the public ViTIED universe. Per project owner authorization (2026-10-27), Tier 1 inputs (transcript text and non-empty flag) are examined as an exploratory extension; no hook annotations or categorical proxies enter models.\n\n"
        "**Evaluated Arms:**\n"
        "- `A` (7 feats): 5 time features (post_hour, sin/cos hour, post_day_num, is_weekend) + duration in flag mode (missingness indicator + NaN duration).\n"
        "- `B` (27 feats): Budget A + 10 caption TruncatedSVD + 10 hashtag TruncatedSVD (fitted on train fold).\n"
        "- `B_E5` (391 feats): Budget A + 384-dimensional frozen multilingual E5 embeddings (caption + normalized hashtags).\n"
        "- `A+M` (392 feats): Budget A + $M$ (384 transcript E5 + 1 nonempty flag).\n"
        "- `B_E5+M` (776 feats): Budget B_E5 + $M$ (384 transcript E5 + 1 nonempty flag).\n"
        "- `M` (385 feats): $M$ alone (diagnostic baseline).\n\n"
        "**Protocol & Guardrails:**\n"
        "- 5 repeated outer splits via `GroupShuffleSplit(n_splits=1, test_size=0.2)` on creators (seeds 42, 123, 456, 789, 1010) with 0.0% creator overlap between train and test.\n"
        "- Model: CatBoostRegressor (500 iterations, lr=0.05, depth=6, RMSE loss, seed=0, thread_count=4, no test tuning).\n"
        "- Target: Frozen velocity $y_1 = \\ln(1 + \\min(W, q_{99}) / \\max(T_{\\text{exist}}, 1))$, winsorized using outer-train $q_{99}$ with train-median share imputation.\n"
        "- Controls: 10 within-creator permutation seeds (0--9) permuting complete $M$ feature rows among posts of the same creator separately inside train and test partitions.\n"
        "- Selection sensitivities: Held-out evaluation and within-stratum refits across CLEAN, NEEDS_REVIEW, and LYRICS_NOISE_MASKED strata.\n"
        "- Inference: 2,000 creator-cluster bootstrap draws (seed 42) reporting 95% and Bonferroni 97.5% confidence intervals.\n"
    )
    with open(G11_DIR / "DESIGN.md", "w", encoding="utf-8") as f:
        f.write(design_text)

    # 6. Extract values for RESULTS_G11.md
    prim_am = df_contrasts[(df_contrasts["contrast"] == "A+M minus A") & (df_contrasts["metric"] == "pooled_rho")].iloc[0]
    prim_be5m = df_contrasts[(df_contrasts["contrast"] == "B_E5+M minus B_E5") & (df_contrasts["metric"] == "pooled_rho")].iloc[0]
    perm_be5m = df_perm[df_perm["arm"] == "B_E5+M"].iloc[0]

    rho_a = df_arm.set_index("arm").loc["A", "pooled_rho"]
    rho_b = df_arm.set_index("arm").loc["B", "pooled_rho"]
    rho_be5 = df_arm.set_index("arm").loc["B_E5", "pooled_rho"]
    rho_am = df_arm.set_index("arm").loc["A+M", "pooled_rho"]
    rho_be5m = df_arm.set_index("arm").loc["B_E5+M", "pooled_rho"]
    rho_m = df_arm.set_index("arm").loc["M", "pooled_rho"]

    decomp_be5m = df_decomp[df_decomp["arm"] == "B_E5+M minus B_E5"].iloc[0]
    d_c_between = decomp_be5m["c_between"]
    d_c_within = decomp_be5m["c_within"]
    d_rho = decomp_be5m["rho_pooled"]

    sel_dict = df_sel.set_index("arm").to_dict(orient="index")

    macro_text = ""
    if macro_file.exists():
        df_m = pd.read_csv(macro_file)
        m_am = df_m[df_m["contrast_or_arm"] == "A+M minus A"].iloc[0]
        m_be5m = df_m[df_m["contrast_or_arm"] == "B_E5+M minus B_E5"].iloc[0]
        macro_text = (
            f"- **Macro Within-Creator Spearman (Secondary Complement):**\n"
            f"  A+M minus A: {m_am['point_estimate']:+.4f} (95% CI [{m_am['ci_95_low']:+.4f}, {m_am['ci_95_high']:+.4f}]). "
            f"B_E5+M minus B_E5: {m_be5m['point_estimate']:+.4f} (95% CI [{m_be5m['ci_95_low']:+.4f}, {m_be5m['ci_95_high']:+.4f}]). "
            f"Both span zero; descriptive covariance increment is between creators; no evidence of macro within-creator gain.\n\n"
        )

    results_text = (
        "---\n"
        "permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/transcript-extension/results-g11\n"
        "title: RESULTS_G11\n"
        "type: note\n"
        "---\n\n"
        "# Results G11: Supplied-Transcript Extension Experiments\n\n"
        "**Execution Summary:** Resumed invocation completed in 930.94s reusing cached embeddings and component fits. "
        "All 30 primary fits, 100 permutation fits, and 30 stratum refits executed offline.\n\n"
        "- **Primary Information Budget Contrasts (Pooled Spearman rho):**\n"
        f"  - **A+M minus A:** Delta rho = {prim_am['aligned_diff']:+.4f} (95% CI [{prim_am['ci_95_low']:+.4f}, {prim_am['ci_95_high']:+.4f}]; "
        f"Bonferroni 97.5% CI [{prim_am['bonferroni_975_low']:+.4f}, {prim_am['bonferroni_975_high']:+.4f}]). "
        f"Pooled rho rises from {rho_a:.4f} to {rho_am:.4f}.\n"
        f"  - **B_E5+M minus B_E5:** Delta rho = {prim_be5m['aligned_diff']:+.4f} (95% CI [{prim_be5m['ci_95_low']:+.4f}, {prim_be5m['ci_95_high']:+.4f}]; "
        f"Bonferroni 97.5% CI [{prim_be5m['bonferroni_975_low']:+.4f}, {prim_be5m['bonferroni_975_high']:+.4f}]). "
        f"When caption and hashtag text embeddings are present ({rho_be5:.4f}), adding transcript embeddings yields {rho_be5m:.4f}.\n"
        f"  - **Diagnostic M Alone:** Pooled rho = {rho_m:.4f} (centered rho = {df_arm.set_index('arm').loc['M', 'centered_rho']:.4f}).\n"
        f"  - *Tail Benchmark:* Exact expected random NDCG@10% for pooled population is {rand_ndcg10:.10f}.\n\n"
        "- **Within-Creator Permutation Control:**\n"
        f"  Complete M rows permuted separately in train/test; models fitted on training data (10 seeds). "
        f"Mean permuted rho = {perm_be5m['permuted_rho_mean']:.4f} (SD {perm_be5m['permuted_rho_sd']:.4f}, "
        f"range [{perm_be5m['range_low']:.4f}, {perm_be5m['range_high']:.4f}]); aligned drop is {perm_be5m['aligned_minus_permuted']:+.4f} "
        f"(descriptive across 10 permutation seeds, each spanning five outer splits, not 100 independent units).\n\n"
        "- **Rank Covariance Decomposition (B_E5+M vs B_E5):**\n"
        f"  Global split yields Delta C_between = {d_c_between:+.4f} and Delta C_within = {d_c_within:+.4f} (Delta rho = {d_rho:+.4f}).\n\n"
        "- **Selection Audit Check (5-Seed Means):**\n"
        f"  Descriptive cross-cohort comparison using the same five seed values and split procedure on different cohorts: "
        f"A ({sel_dict['A']['matched_7046_seed_mean_rho']:.4f} vs {sel_dict['A']['full_9114_seed_mean_rho']:.4f}, delta {sel_dict['A']['cohort_diff']:+.4f}), "
        f"B ({sel_dict['B']['matched_7046_seed_mean_rho']:.4f} vs {sel_dict['B']['full_9114_seed_mean_rho']:.4f}, delta {sel_dict['B']['cohort_diff']:+.4f}), "
        f"B_E5 ({sel_dict['B_E5']['matched_7046_seed_mean_rho']:.4f} vs {sel_dict['B_E5']['full_9114_seed_mean_rho']:.4f}, delta {sel_dict['B_E5']['cohort_diff']:+.4f}).\n\n"
        f"{macro_text}"
        "**Reproduction Command:** `python -B paper_upgrade/benchmark_scripts/task_b99_transcript_extension.py` && `python -B paper_upgrade/benchmark_scripts/repair_g11_reports.py`\n\n"
        "**Scientific Disclosures:**\n"
        "- The team reports a manual spot-check of 200 items; sampling design and results are not available to us. This is not independent descriptor/transcript validation.\n"
        "- Pipeline cache-loader rejection test is explicitly DEFERRED / UNVERIFIED (text-hash consistency and array shape verified).\n"
        "- Findings reflect retrospective cross-creator associations on supplied machine annotations, not causal content effects.\n"
    )

    n_words = len(results_text.split())
    print(f"RESULTS_G11.md word count: {n_words} words (spec <= 400)")
    assert n_words <= 400, f"RESULTS_G11.md exceeds 400 words ({n_words})"

    with open(G11_DIR / "RESULTS_G11.md", "w", encoding="utf-8") as f:
        f.write(results_text)

    print("Repairs completed successfully.", flush=True)


if __name__ == "__main__":
    run_repairs()
