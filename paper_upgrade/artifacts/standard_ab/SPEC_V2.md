---
title: SPEC_V2
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab/spec-v2
---

# Spec V2: full public ViTIED (training + streaming), frozen 2026-10-22 by Claude

Supersedes the dataset definition of `SPEC.md` and `SPEC_FOLLOWUP.md`; all other frozen choices (targets, budgets A/B/B_E5, duration modes, CatBoost/Ridge settings, seeds, splits, metrics, bootstrap, experiments E1-E4 and X1-X4) stay exactly as written there. The earlier run on `training_data.csv` alone (7,409 videos) is kept untouched and is relabelled "training-file-only sensitivity".

## Why
The public ViTIED repository has two files: `training_data.csv` (7,409 videos, 4 snapshots each) and `streaming_data.csv` (1,705 videos, 3 snapshots each, 2 for one video; contains all 1,227 videos of the old streaming cohort plus 478 others). Their union is 9,114 videos from 384 creators, the original candidate set of the old paper (9,114 candidates, 7,046 kept after AI-parse success and link filtering). The union is the complete standard dataset. Both are in `paper_upgrade/artifacts/vitied_public_source/`. (Files in `data/` and `D:\Change_C_to_D\Downloads\` are identical hook-bearing local copies; do NOT read them.)

## Rules for the runner (Gemini)
1. Report to Claude yourself via the bus after each stage D1, D2, E1..E4, X1..X4, and on any blocker; final message points to `RESULTS_V2.md`.
2. Write only: `paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py` (+ optional test) and files under `paper_upgrade/artifacts/standard_ab_v2/`. You may import helpers from task_b70/task_b71 but must not edit them or overwrite anything in `standard_ab/`. No git, no deletions.
3. Never read the hook column or hook_* features or the files in `data/`. Never use follower/like totals, music_*, topic, age, scrape time as features.
4. Real cumulative wall time in `run_log_v2.txt` (start/end timestamps per stage).
5. Mark unverified items UNVERIFIED. No mechanism claims without a test; use "no evidence of improvement" when a CI includes 0. Every number in RESULTS_V2.md comes from a saved CSV.

## D1 Build the v2 table
- Load both public CSVs; add `cohort` = initial (training file) or streaming. Assert the two video-id sets are disjoint (expected: 0 overlap) and report counts.
- Derive from RAW columns for BOTH files with ONE function (do not use stored derived columns): `vid_duration_sec` (parse `mm:ss`, `hh:mm:ss`, plain `0`; unparsable -> NaN and report the count), caption cleaning, normalized hashtags, hashtag count, post hour/day. Report how often the new derivation equals the stored derived columns on the training file (diagnostic only; if the match rate for duration is below 99.9%, send a BLOCKER).
- One row per `vid_id` = latest `vid_scrapeTime`. T_exist in hours as before; drop T <= 0 and report counts.
- Cohort covariate is NOT a model feature.

## D2 Audit (extends P0)
Videos, creators (overall and per cohort), snapshots per video, zero-duration share overall/per cohort/photo vs video URL, age distribution per cohort, post-time vs age Spearman, ICC and top-decile concentration (as in P0), creator overlap between cohorts. Selection audit: compare the 7,046 old-table videos (ids in `SPLIT_MANIFEST.csv`, READ ONLY for ids) against the 2,068 others on y1, zero-duration share, caption missingness, creators; report standardized differences. State that the old table was selected by AI parse success and link availability.

## E5 embedding cache
Recompute embeddings for all 9,114 videos in vid_id order; store a JSON sidecar with model name/revision string, tokenizer, prefix, pooling, normalization, n rows, sha256 of the ordered text list and of the embedding file. Validate on load by hash (not by count only).

## Experiments
Repeat E1, E2, E3, E4 (SPEC.md) and X1, X2, X3, X4 (SPEC_FOLLOWUP.md) on the v2 table. Additions:
- Per-cohort report: for the primary specification (CatBoost, y1, flag mode, latest snapshot) also report pooled and centered rho separately for test videos from the initial and the streaming cohort, per budget.
- First-snapshot sensitivity (as in E2) on v2.
- Report both the difference of seed means and the bootstrap contrast for every contrast, labelled.

## Deliverables in `paper_upgrade/artifacts/standard_ab_v2/`
`audit_v2.json`, `selection_audit.csv`, `e1_protocol.csv`, `e2_seed_metrics.csv`, `e2_contrasts.csv`, `e3_duration.csv`, `e4_within_tail.csv`, `x1_flag_baselines.csv`, `x2_duration_keepflag.csv`, `x3_text_structure.csv`, `x3_similarity.csv`, `x4_growth.csv`, `x_contrasts.csv`, `cohort_breakdown.csv`, `embeddings_*.json/npy`, `run_log_v2.txt`, `RESULTS_V2.md` (10 headline numbers first, one table + one paragraph per stage, limitations, reproduce command).