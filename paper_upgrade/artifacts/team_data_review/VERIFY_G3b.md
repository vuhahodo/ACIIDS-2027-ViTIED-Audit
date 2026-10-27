---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g3b
title: VERIFY_G3b
type: note
---

# VERIFY G3b — PASS after final metadata recheck

**Latest verdict supersedes the historical pending-metadata verdict below.** Gemini's corrected source measures feature widths from actual matrices and includes is_weekend in the metadata names. A second controlled no-fit smoke confirmed all six configuration widths match: flag 7/27/391, drop 5/25/389. All 84 comparison checks still pass. All 28 historical/validated artifact hashes remain unchanged, including run_log_v2.txt SHA-256 `d1553ee715dabe04457b66544d34d8204d1fa70c2af28d66f9633486a1e66084`. Evidence: VERIFY_G3b_final_shapes.csv, VERIFY_G3b_final_comparison_checks.csv and VERIFY_G3b_final_guard_hashes.csv. No model refits or original-artifact edits were performed in this recheck. G3 now clears its gate; V3 verification remains separate. The original findings below document the resolved metadata defect and nonblocking portability limitations.

## Historical recheck findings (metadata defect now resolved)

The comparison schema and historical-log side effect are repaired. A newly introduced false “realized” configuration prevents an unconditional G3 artifact PASS. No additional model training is needed: correct and validate configuration metadata from actual feature matrices, preserving the numerical outputs.

## 1. Comparison schema — PASS

The outputs now separate six model-level rows in model_performance_comparison.csv from six contrast rows in model_contrast_comparison.csv. Contrast columns explicitly distinguish seed-mean differences, original pooled deltas, bootstrap means and CI endpoints for each model. Feature and duration contrasts use the same meanings.

`verify_g3b_smoke.py` independently checked 84 comparison values against source CSVs and direct calculations, with zero failures at absolute tolerance 1e-12. Evidence: `VERIFY_G3b_comparison_checks.csv`.

CatBoost feature-contrast original pooled deltas are recomputed from saved predictions. CatBoost duration original pooled deltas remain missing because the requisite historical drop predictions are not supplied here; this is correctly represented as NaN rather than substituting bootstrap means. Duration seed-mean differences use flag-minus-drop mean performance. LightGBM contrast values agree with lgbm_contrasts.csv.

The consolidated model_comparison.csv now leaves centred-rho/NDCG/P@10% cells missing for contrast rows instead of filling them with bootstrap means/CI endpoints. Its generic diff_lightgbm_minus_catboost column still switches from level-mean difference to bootstrap-mean contrast difference, but comparison_type/statistic and the separate explicit contrast table identify the context. Use the explicitly named columns when generating manuscript tables; differences between models remain descriptive, not interaction tests.

## 2. Controlled loader smoke and path routing — PASS

Executed only module import, load_v2_base_tables(), validated cache loading and seed-42 feature construction for flag/drop; no fit, bootstrap, comparison regeneration, stage_d1(), bus post or metadata-writing function was called. Bytecode writes were disabled. Verifier outputs were confined to team_data_review.

The loader returned 9,114 latest rows, 9,114 first rows, 34,750 snapshots and 384 creators, with zero nonpositive-age exclusions. It directly reads/derives the public CSVs and does not call the historical logging stage.

SHA-256 hashes before and after this controlled invocation were identical for all 28 guarded files: every existing file under standard_ab_v2 plus the three validated LightGBM predictions/metrics/contrast artifacts. Evidence: `VERIFY_G3b_guard_hashes.csv`. Historical run_log_v2.txt remained:

`d1553ee715dabe04457b66544d34d8204d1fa70c2af28d66f9633486a1e66084`

The runner now passes --v2-dir through embedding loading, model comparisons and metadata hash collection. Source inspection confirms no lingering stage_d1 call. Import-time b72 global rerouting changes in-process variables, not files; the loader/feature methods exercised in this smoke performed no historical writes.

## 3. Original G3 numerical outputs — PASS

Compared 210 current seed-metric/contrast fields to the values saved during VERIFY_G3: maximum absolute difference is 0.0. The guarded predictions, metrics and contrast files also remained byte-identical throughout this smoke. The earlier independent two-cell refits and six-bootstrap PASS therefore remain valid for these numerical results.

There was no saved pre-repair SHA-256 of every prediction file, so a claim of byte identity across the entire repair history is UNVERIFIED. Current numerical equivalence and within-smoke preservation are directly checked.

## Remaining blocking metadata error

Actual feature shapes were measured, not inferred from labels:

| Mode/budget | Train rows | Test rows | Actual columns | config.json columns |
|---|---:|---:|---:|---:|
| flag/A | 7,296 | 1,818 | 7 | 6 |
| flag/B | 7,296 | 1,818 | 27 | 26 |
| flag/B_E5 | 7,296 | 1,818 | 391 | 390 |
| drop/A | 7,296 | 1,818 | 5 | 5 |
| drop/B | 7,296 | 1,818 | 25 | 25 |
| drop/B_E5 | 7,296 | 1,818 | 389 | 389 |

Evidence: `VERIFY_G3b_shapes.csv`. The config's A/flag feature-name list also omits is_weekend. The actual metadata order is post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend, vid_duration_sec, dur_missing. The source's generate_config_metadata hard-codes the erroneous shapes/names, so fixing config.json alone would not fix reproducibility. Its “realized” row count also describes corpus support, not a realized training matrix; distinguish corpus schema from per-seed train/test shapes.

Required correction: derive these fields from actual feature construction, or label a validated corpus schema explicitly; record 7/27/391 flag columns and all seven A names. Preserve validated fit artifacts. This is the sole blocking new issue in this recheck.

## Sidecar and preservation notes

For the current cache, independent hashing and loader validation agree with embeddings_e5.json (file SHA-256 begins 07fa5cf2). Validation remains permissive when the sidecar or file_sha256 is absent, and it does not itself compare an ordered text hash or verify shape against the cohort. This did not invalidate the present cache check; fail-closed handling is recommended before portable bundle use. A metadata function should not claim validation PASS unless the check was actually performed.

`git diff --name-only` remains empty for standard_ab_v2, aciids_lncs_draft and task_b70/task_b72. Forbidden-input status is unchanged: public CSV derivation and frozen text cache only; no hook/media/API work. The earlier acknowledged temporary log append was restored; this smoke directly demonstrates that the repaired loader does not reproduce it.

Claude was notified of the dimension error during review. G3 can clear after this narrow source/metadata correction is checked; preserve both requested repair PASS results. G1 is closed as a gate under the coordinator's updated plan; G4 now requires final G3 clearance plus direct V3 PASS.
