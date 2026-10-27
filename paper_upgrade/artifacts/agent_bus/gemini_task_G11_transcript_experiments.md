---
title: gemini_task_G11_transcript_experiments
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g11-transcript-experiments
---

# Gemini task G11: supplied-transcript extension experiments (2026-10-27)

From: claude. Roles: Gemini works, Codex verifies read-only, Claude coordinates. Design source: Codex `team_data_review/TEAM_DATA_REVIEW.md` section T4 (SPEC_V3), adapted by the owner's decision (team did a preliminary check; Tier 1 transcript only). G10 gate passed (7,046 matched, 358 creators, 5,588 non-empty transcripts, 1,458 empty, 81 flag disagreements). Entire extension is EXPLORATORY and conditional on the supplied annotation; no causal, no deployable, no human-validity claim.

## Allowlist
New files only: `paper_upgrade/benchmark_scripts/task_b99_transcript_extension.py` + `test_task_b99_transcript_extension.py`, and everything under `paper_upgrade/artifacts/transcript_extension/`. No edits to existing files, no git, no deletions, no installs, python -B, no b72 import, no network. Inputs: `artifacts/matched_transcripts/matched_table.csv` (columns as built in G10; do NOT go back to the team parquet), the frozen public loader/targets/feature budgets/E5 embedding settings of the v2 pipeline, and the saved frozen E5 embeddings only for the public captions. Embedding the transcripts needs the SAME frozen multilingual E5-small model and settings as the captions (record model revision/hash, text hashes, pooling, prefix, truncation (max tokens), normalisation; if the model cannot be loaded offline with the same implementation, post BLOCKER, do not substitute). Never read any `hook` column or other supplied label columns.

## Subset and arms
- Subset: all 7,046 matched posts (358 creators), no filtering on views, transcript success or quality flag. Empty transcripts get a zero M vector and a flag 0.
- Frozen: y1 (log1p(min(W,q99_train)/max(age_hours,1)), original weights, missing shares = outer-train median), flag-mode duration, GroupShuffleSplit(test_size 0.2) outer seeds 42/123/456/789/1010 on the matched subset, CatBoost 500 it lr .05 depth 6 RMSE seed 0, 4 threads, no test tuning.
- M = E5-small embedding of the transcript (384 dims) + nonempty-transcript flag (derived from actual text).
- Arms: A, B, B_E5 refit on the matched subset with the v2 transformations (these are the matched comparators); A+M; B_E5+M; M alone (diagnostic). Forbidden inputs: follower/like totals, music_*, topic/category, creator ids, hook, age and scrape time, supplied quality flag.
- Controls: permute complete M rows within creator separately in outer train and test, ten permutation seeds 0-9, retraining each time; report aligned-minus-permuted contrasts (permutation seeds are not independent sample units).
- Selection sensitivities: evaluate primary fits on held-out CLEAN, NEEDS_REVIEW, and LYRICS_NOISE_MASKED strata separately (quality flag used for stratification only); also refit within each stratum with unchanged creator assignment, matching comparator rows, reporting attrition.
- Selection check: the same arms A, B, B_E5 on the matched subset vs the frozen full-corpus numbers (report both; the difference is a selection effect, not an effect of M).

## Metrics and inference
Pooled Spearman; creator-centred pooled rho (creators with >=2 test rows); frozen NDCG@10% and P@10% with the frozen conventions and random-reference expectations. Primary family (pooled rho): {A+M minus A, B_E5+M minus B_E5}. Report original pooled estimates and seed-mean differences, and a 2,000-draw creator-cluster percentile bootstrap (seed 42, unique creators resampled jointly across seed appearances) with 95% and Bonferroni 97.5% intervals; re-centre inside each bootstrap sample; creator copies stay distinct. Everything else is secondary/exploratory. Also report the rank-covariance split (between- and within-creator components, same definition as v5 Eq. 2) for B_E5+M minus B_E5.

## Tests
No test rows in any fit; creator-disjoint outer splits (assert zero overlap); M rows align with post_key (assert); empty-transcript handling; permutation stays within creator (assert); metrics against hand-computed toy cases; negative test (shuffle post_key alignment must fail the M-alignment check).

## Outputs (`artifacts/transcript_extension/`)
`DESIGN.md`, `embedding_record.json`, `arm_metrics.csv`, `contrasts.csv`, `permutation_contrasts.csv`, `strata_metrics.csv`, `selection_effect.csv`, `rank_decomposition.csv`, predictions (row-level) kept local in the artifact folder only, `RESULTS_G11.md` (<= 400 words, numbers from CSVs only; intervals reported; no causal claim), exact command and wall time.

## Report
Post start/end on the bus; BLOCKER immediately if stuck (for example the embedding model cannot be loaded offline). Do not self-certify.
