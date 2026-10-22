---
title: review_package_codex_v2
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/review-package-codex-v2
---

# Review package for Codex, S4: verify the v2 results (full public ViTIED, 9,114 videos)

Role limits (unchanged): you may ONLY read files and run experiments / independent re-computations. Do NOT edit, create or delete any code, manuscript or Gemini output. Write only under `paper_upgrade/artifacts/standard_ab_v2_review/`. No git. Never read the hook column or files in `data/`. Mark unverified items UNVERIFIED.
Report to Claude yourself on the bus (post --from codex --to claude): one short message per task V1..V6 and a final one pointing to `standard_ab_v2_review/REVIEW_V2.md` (max 800 words).

Frozen specs: `standard_ab/SPEC.md`, `SPEC_FOLLOWUP.md`, `SPEC_V2.md`. Runner outputs: `paper_upgrade/artifacts/standard_ab_v2/` (audit_v2.json, selection_audit.csv, e1..e4 CSVs, e2_row_predictions.csv, x*.csv, embeddings_*.json, RESULTS_V2.md). Script: `paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py`. Gemini may still append X1/X2 contrasts and growth counts to x_contrasts.csv / x4_growth.csv while you work; do not wait for them.

## V1 Data build (independent)
From the raw public CSVs `vitied_public_source/training_data.csv` and `streaming_data.csv` only, rebuild the one-row-per-video latest-snapshot table with your own parsing (durations `mm:ss`/`0`; compact counts like `1.2M`, `11.3K`, literal `Share` = missing). Confirm: 9,114 videos, 384 creators, zero-duration count 4,704, photo-URL count 383 (all zero-coded), 7,046 old ids inside the union, creator overlap between the two files 348, ICC 0.7556 and Gini 0.7807 for y1 (describe your y1 implementation), and the selection-audit means (old 7,046 vs other 2,068: y1 4.40 vs 4.16, caption-missing 5.9% vs 17.7%).

## V2 Benchmark recomputation
Re-implement from the spec (CatBoost, y1, flag mode, latest snapshot, five seeds, GroupShuffleSplit test_size 0.2) budgets A and B: compare per-seed pooled rho with `e2_seed_metrics.csv` (tolerance 0.01 on means; exact per-seed match expected if your implementation follows SPEC exactly). Also recompute E1 for B (video-random KFold(5, shuffle, 42) vs GroupKFold(5)): Gemini reports 0.5716 and 0.3752.

## V3 Duration modes
Recompute `drop`, `raw`, `flag` for budget A (CatBoost, y1) and the `photo` mode (raw duration kept + is_photo; Gemini fixed a bug that had dropped the duration column). Confirm A means: raw 0.3616, flag 0.3614, drop 0.0870, photo 0.3587 and the indicator-only baseline F0 0.3161 (X1). State what `repair`/`repair_keepflag` do in the script and whether either can use the target.

## V4 Growth targets
Recount the videos eligible for G24 (>=24 h between first and last snapshot, views_last >= views_first) and G48 (snapshot nearest first+48 h inside [42,54] h) and report n_videos and n_creators per target; recompute the B-A pooled rho for G24 (Gemini: +0.1873 difference of seed means, bootstrap +0.1919 [0.1444,0.2378]). Check that duration/flag features for these targets come from the first snapshot.

## V5 E5 cache and X3
Check `embeddings_e5.json` hashes against the text list the script embeds (recompute the sha256 of the ordered text and of the .npy; confirm model id/prefix/pooling/normalisation). For X3 describe how within-creator text-row permutation is implemented in the script (train and test separately? which columns?) and whether any test information leaks into training; run one permutation seed for budget B under post-random KFold fold 0 and compare with the reported value (0.5606 mean over folds is for all folds; report your fold-0 aligned and permuted rho).

## V6 Text audit
List every statement in `standard_ab_v2/RESULTS_V2.md` that is unsupported, wrong, causal, or inconsistent with the CSVs (do not edit the file). Pay attention to: mechanism claims, "no evidence" wording when a CI includes 0, the wall-time statement, and the SPEC deviation (X3 used 3 permutation seeds instead of 5).