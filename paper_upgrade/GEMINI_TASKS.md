---
title: GEMINI_TASKS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/gemini-tasks
---

# Gemini Execution Tasks

This file is the controlled task queue. Gemini may modify only files explicitly allowed by the active task. Codex reviews every task after completion and classifies it PASS, PASS_WITH_LIMITATIONS, REVISE, or REJECT.

## TASK_A01 — Data lineage and artifact freeze

- **TASK_ID:** TASK_A01
- **SCIENTIFIC_OBJECTIVE:** Establish one auditable inventory and hash manifest for the current dataset, code, manuscript/review inputs, and saved result artifacts.
- **WHY_THIS_IS_NEEDED:** The repository contains incompatible generations (including incompatible target and Set C/D definitions); no modeling is valid until provenance is frozen.
- **INPUT_FILES:** `data/*.csv`; `viralscore_full/*.py`; `viralscore_full/results/*.csv`; `viralscore_full/logs/*`; `paper_upgrade/*.pdf`; `paper_upgrade/*.md`; relevant root/reference manuscript files.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** All existing source code, data, results, PDFs, manuscripts, audit Markdown files, and registry files.
- **IMPLEMENTATION_REQUIREMENTS:** Read-only; calculate SHA-256 hashes, sizes, schemas, row counts, ID/creator counts where present, and explicit incompatibility checks. Never train models, drop rows, or overwrite outputs.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_a01_lineage.py`
- **EXPECTED_ARTIFACTS:** `paper_upgrade/artifacts/DATA_LINEAGE_REPORT.json` and `.md`, plus a reproducible log.
- **VALIDATION_CHECKS:** Script runs twice consistently; hashes and counts are deterministic; no existing file mtime/content changes.
- **ACCEPTANCE_CRITERIA:** Complete inventory; raw/derived distinction; explicit 7,046 vs 9,114 discrepancy; incompatible result-generation and Set C/D warnings; command and timestamp recorded.
- **STOP_CONDITIONS:** Missing/unreadable inputs, ambiguous file identity, any attempted write outside allowed paths, or any model execution.

## TASK_A02 — Prediction-time feature availability

- **TASK_ID:** TASK_A02
- **SCIENTIFIC_OBJECTIVE:** Classify every candidate predictor as publication-observable, early-observation, scrape-time, post-outcome, or unknown.
- **WHY_THIS_IS_NEEDED:** The frozen research question requires publication-observable information budgets; `music_nused` and creator fields may be unavailable at prediction time.
- **INPUT_FILES:** Frozen lineage artifacts, raw data schemas, feature-engineering scripts, README/manuscripts.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing research code/data/results/manuscripts and registry files.
- **IMPLEMENTATION_REQUIREMENTS:** No assumptions hidden in code; record evidence/source for each classification and unknowns explicitly. Do not infer timestamp availability from column names alone.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_a02_feature_availability.py`
- **EXPECTED_ARTIFACTS:** `FEATURE_AVAILABILITY_REPORT.md` and `.csv`.
- **VALIDATION_CHECKS:** Every feature in candidate Budgets A–D has exactly one status and rationale; target columns are excluded.
- **ACCEPTANCE_CRITERIA:** `music_nused` is not admitted unless publication-time evidence exists; creator profile/history excluded from unseen-creator content budgets; derived hook fields traced to source.
- **STOP_CONDITIONS:** Publication-time status cannot be established for a required feature; do not silently include it.

## TASK_A03 — Exact/text/shared-ID duplicate audit

- **TASK_ID:** TASK_A03
- **SCIENTIFIC_OBJECTIVE:** Quantify duplicate and near-duplicate risks that can cross creator splits.
- **WHY_THIS_IS_NEEDED:** Creator disjointness does not prevent duplicated captions, hashtags, sounds, templates, or media from crossing folds.
- **INPUT_FILES:** Raw CSVs, IDs, captions, hashtags, creator IDs, music IDs, hook JSON; raw media only if present.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing research code/data/results/manuscripts and registry files.
- **IMPLEMENTATION_REQUIREMENTS:** Audit exact IDs, normalized text, shared music IDs, hook JSON, and available fingerprints. Record unavailable perceptual video/audio checks as limitations; no invented fingerprints.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_a03_duplicate_audit.py`
- **EXPECTED_ARTIFACTS:** `DUPLICATE_AUDIT.md`, `.csv`, and cluster membership file if generated.
- **VALIDATION_CHECKS:** Counts reconcile to raw rows; duplicate definitions are explicit; no rows silently removed.
- **ACCEPTANCE_CRITERIA:** Cross-file ID overlap, within/cross-creator duplicate counts, shared IDs, and unavailable checks reported with split implications.
- **STOP_CONDITIONS:** Missing source fields or media; report limitations and continue with available checks.

## TASK_A04 — Target construct and target-age audit

- **TASK_ID:** TASK_A04
- **SCIENTIFIC_OBJECTIVE:** Characterize the retrospective engagement-velocity outcome, denominator/weights, age distribution, and age-regime stability without changing the target.
- **WHY_THIS_IS_NEEDED:** The outcome must not be called Viral Score or interpreted as early virality without construct evidence.
- **INPUT_FILES:** Raw train/stream CSVs, target-construction scripts and saved target outputs, frozen lineage artifacts.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing target/code/data/results/manuscripts and registry files.
- **IMPLEMENTATION_REQUIREMENTS:** Recompute only descriptive quantities using the existing approved target formula; do not alter weights, winsorization, denominators, rows, or splits. Report age bins defined before outcome comparisons.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_a04_target_audit.py`
- **EXPECTED_ARTIFACTS:** `TARGET_VALIDITY_REPORT.md`, `.csv`, and figures if lightweight.
- **VALIDATION_CHECKS:** Formula matches the authoritative target script; train/test and pooled age quantiles reconcile; no target-derived predictors used.
- **ACCEPTANCE_CRITERIA:** Exact target formula, missingness, weight/winsor sensitivity already available, age distributions, target-age associations, and early-prediction limitation documented.
- **STOP_CONDITIONS:** Target generations cannot be reconciled; report contradiction and stop Stage A review.

## Later gated tasks

P0.5 benchmark, chronological stress tests, TF-IDF/SVD reviewer experiments, and explainability redesign will be added only after Codex reviews and accepts all Stage A artifacts. No task may tune against final test results or rewrite manuscript claims.

## TASK_B01 — Confirmatory split and feature-budget manifest (no models)

- **TASK_ID:** TASK_B01
- **SCIENTIFIC_OBJECTIVE:** Freeze the exact repeated creator-disjoint splits, row IDs, target version, and Budget A/B/C/D feature definitions for the confirmatory benchmark.
- **WHY_THIS_IS_NEEDED:** All budgets and models must use identical splits and fold-local preprocessing; historical Set C definitions are incompatible.
- **INPUT_FILES:** `data/training_data.csv`, `data/streaming_data.csv`, accepted Stage A artifacts, approved target formula, source hook extractor.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/benchmark_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing research code/data/results/manuscripts, Stage A scripts/artifacts, `GEMINI_TASKS.md`, and registry.
- **IMPLEMENTATION_REQUIREMENTS:** Use pooled 7,046 raw rows; preserve row IDs; create exactly GroupShuffleSplit seeds 42, 123, 456, 789, and 1010 with zero creator overlap; define A=duration+posting-time transforms only; B=A+fold-local caption/hashtag text; C=A+14 auditable hook descriptors; D=A+B text+C hook. Exclude music_nused, music_originality, topic, creator fields, age, and all target components. Build fold-local TF-IDF/SVD transformers but do not fit models. Record content-collision counts per split; do not silently drop rows.
- **COMMAND_TO_RUN:** `python paper_upgrade/benchmark_scripts/task_b01_manifest.py`
- **EXPECTED_ARTIFACTS:** `SPLIT_MANIFEST.csv`, `FEATURE_BUDGET_MANIFEST.csv`, `B01_PROTOCOL.md`, and reproducibility log.
- **VALIDATION_CHECKS:** Row counts reconcile to 7,046; each split has zero creator overlap; identical row IDs are used across budgets; feature names/counts are explicit; no target columns or excluded fields appear; no model imports/execution.
- **ACCEPTANCE_CRITERIA:** Codex can independently reconstruct every split and feature-budget definition from artifacts without inspecting historical Set C labels.
- **STOP_CONDITIONS:** Any creator overlap, target-derived feature, inconsistent row universe, or inability to construct fold-local text/hook features.

## TASK_B02 — Confirmatory benchmark and clustered contrasts

- **TASK_ID:** TASK_B02
- **SCIENTIFIC_OBJECTIVE:** Estimate predictive performance and A/B/C/D contrasts under the frozen creator-disjoint information budgets.
- **WHY_THIS_IS_NEEDED:** This is the primary evidence for the approved research question; no significance may be inferred from seed SD.
- **INPUT_FILES:** Accepted TASK_B01 artifacts and Stage A artifacts; raw data.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/benchmark_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing research code/data/results/manuscripts, Stage A outputs, `GEMINI_TASKS.md`, and registry.
- **IMPLEMENTATION_REQUIREMENTS:** Use only Ridge/Linear baseline, Random Forest, CatBoost. Same five creator splits and fold-local text transforms for all budgets/models. Store row-level predictions with row ID, creator ID, split, fold, budget, model, target, prediction. Compute Spearman primary; MAE, R², Precision@Top10%, NDCG secondary. For planned A/B/C/D contrasts compute effect estimates, paired creator-cluster bootstrap 95% CIs, paired randomization/permutation where valid, and multiple-comparison-adjusted inference. No tuning on held-out test; no model additions.
- **COMMAND_TO_RUN:** `python paper_upgrade/benchmark_scripts/task_b02_benchmark.py`
- **EXPECTED_ARTIFACTS:** `CREATOR_DISJOINT_RESULTS.csv`, `ROW_LEVEL_PREDICTIONS.csv`, `STATISTICAL_CONTRASTS.csv`, fold-level metrics, logs, and runtime manifest.
- **VALIDATION_CHECKS:** All budgets/models share split IDs; row-level predictions reconcile; bootstrap clusters are creators; correction family is declared; registry row is populated by Codex after review.
- **ACCEPTANCE_CRITERIA:** Complete evidence with uncertainty and negative results preserved; no claim relies on point estimates or seed SD alone.
- **STOP_CONDITIONS:** Leakage, missing row-level predictions, invalid clustering, target/split changes, or underpowered/degenerate folds.

## TASK_B02A — Benchmark implementation only

- **TASK_ID:** TASK_B02A
- **SCIENTIFIC_OBJECTIVE:** Implement the frozen benchmark and inference functions without executing model fits.
- **WHY_THIS_IS_NEEDED:** Separating implementation review from execution prevents silent target/split changes and keeps the task atomic.
- **INPUT_FILES:** Accepted B01 manifests and Stage A artifacts.
- **FILES_ALLOWED_TO_MODIFY:** New `paper_upgrade/benchmark_scripts/task_b02_benchmark.py` only; optional syntax log under `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** All existing code/data/results/manuscripts, Stage A/B01 artifacts, GEMINI_TASKS, and registry.
- **IMPLEMENTATION_REQUIREMENTS:** Implement only Ridge/LinearRegression, Random Forest, CatBoost; exact target v1 with split-training parameters; fold-local TF-IDF/SVD; same split/budget IDs; row-level prediction schema; creator-cluster bootstrap/permutation/Holm functions. No tuning and no model execution.
- **COMMAND_TO_RUN:** `python -m py_compile paper_upgrade/benchmark_scripts/task_b02_benchmark.py`
- **EXPECTED_ARTIFACTS:** Syntax-check log only; no metrics.
- **VALIDATION_CHECKS:** Static inspection confirms no alternative splits, target, features, estimators, or test-based tuning.
- **ACCEPTANCE_CRITERIA:** Codex accepts implementation before execution task.
- **STOP_CONDITIONS:** Any model fit, output overwrite, or forbidden file change.

## TASK_B02B — Execute benchmark and inference

- **TASK_ID:** TASK_B02B
- **SCIENTIFIC_OBJECTIVE:** Execute accepted B02A once and generate row-level predictions, metrics, and clustered contrasts.
- **WHY_THIS_IS_NEEDED:** This is the confirmatory evidence for the frozen research question.
- **INPUT_FILES:** Accepted B02A script, B01 manifests, Stage A artifacts, raw data.
- **FILES_ALLOWED_TO_MODIFY:** New artifacts under `paper_upgrade/artifacts/` and a run log only.
- **FILES_FORBIDDEN_TO_MODIFY:** Source scripts, data/results, manuscripts, GEMINI_TASKS, and registry.
- **IMPLEMENTATION_REQUIREMENTS:** Run exactly the approved command, preserve negative results, no tuning or extra models, and record runtime/hash/configuration metadata.
- **COMMAND_TO_RUN:** `python paper_upgrade/benchmark_scripts/task_b02_benchmark.py`
- **EXPECTED_ARTIFACTS:** `CREATOR_DISJOINT_RESULTS.csv`, `ROW_LEVEL_PREDICTIONS.csv`, `STATISTICAL_CONTRASTS.csv`, fold metrics, and run log.
- **VALIDATION_CHECKS:** Codex checks row counts, split identity, feature lineage, bootstrap clusters, correction family, and reproducibility.
- **ACCEPTANCE_CRITERIA:** Complete metrics and uncertainty with no manuscript claims generated.
- **STOP_CONDITIONS:** Any leakage, missing row-level outputs, invalid inference, or resource failure.

## TASK_B02A-R1 — Correct fold-local target preprocessing

- **TASK_ID:** TASK_B02A-R1
- **SCIENTIFIC_OBJECTIVE:** Remove target-preprocessing leakage from internal GroupKFold validation.
- **WHY_THIS_IS_NEEDED:** B02A currently fits share imputation and the p99 winsor cap on the entire split-training partition before GroupKFold, allowing validation-label distribution to influence labels.
- **INPUT_FILES:** `paper_upgrade/benchmark_scripts/task_b02_benchmark.py`, accepted B01 manifests, TASK_A04 formula.
- **FILES_ALLOWED_TO_MODIFY:** `paper_upgrade/benchmark_scripts/task_b02_benchmark.py` only.
- **FILES_FORBIDDEN_TO_MODIFY:** All data/results/manuscripts/artifacts except an optional syntax log, GEMINI_TASKS, and registry.
- **IMPLEMENTATION_REQUIREMENTS:** For every GroupKFold fold, fit share median and weighted-interaction p99 cap using only that fold's training indices; compute fold-training and fold-validation targets with those parameters. For final held-out test, fit parameters only on the complete split-training indices and apply to test. Record fold-specific parameters in fold metrics and runtime metadata. Keep target version/formula otherwise unchanged.
- **COMMAND_TO_RUN:** `python -m py_compile paper_upgrade/benchmark_scripts/task_b02_benchmark.py`
- **EXPECTED_ARTIFACTS:** Updated script and syntax-check result; no model metrics.
- **VALIDATION_CHECKS:** Static inspection confirms no split-level target parameters are used for CV labels; final test remains split-training-only.
- **ACCEPTANCE_CRITERIA:** Codex verifies fold-local target fitting before B02B execution.
- **STOP_CONDITIONS:** Any target/split/feature change or model execution.

## TASK_P0.1-ORCH - Data lineage and artifact freeze (orchestration run)

- **TASK_ID:** TASK_P0.1-ORCH
- **SCIENTIFIC_OBJECTIVE:** Freeze the authoritative dataset lineage, row universe, identifiers, schemas, target generations, feature generations, code versions, and existing-output provenance for the approved Stage A audit.
- **WHY_THIS_IS_NEEDED:** No predictive benchmark is scientifically interpretable until the retained cohort and competing artifact generations are reconciled and reproducibly documented.
- **INPUT_FILES:** `data/*.csv`, `viralscore_full/`, `paper_upgrade/RESEARCH_AUDIT.md`, `paper_upgrade/EXPERIMENT_PLAN.md`, existing `paper_upgrade/artifacts/` and `viralscore_full/results/`.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`; no source data or manuscript edits.
- **FILES_FORBIDDEN_TO_MODIFY:** Raw data, target-generation code, feature-generation code, existing results, manuscripts/PDFs, `EXPERIMENT_REGISTRY.csv`, and all files outside the allowed paths.
- **IMPLEMENTATION_REQUIREMENTS:** Compute hashes, exact row counts, unique `vid_id` and creator counts, schemas/null summaries, identify missing original-row/exclusion provenance, map target and feature generations, and state the authoritative retained entry point without silently repairing or dropping rows. Record conflicts and unavailable provenance explicitly.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_p0_1_data_lineage.py`
- **EXPECTED_ARTIFACTS:** `paper_upgrade/artifacts/DATA_LINEAGE_REPORT.md`, `DATA_LINEAGE_REPORT.json`, and a reproducibility log.
- **VALIDATION_CHECKS:** Counts reconcile to source files; hashes are recorded; target/feature generations are explicitly distinguished; no files outside the allow-list are modified; command is rerunnable.
- **ACCEPTANCE_CRITERIA:** Codex can independently identify the authoritative cohort and all lineage limitations from the artifacts; no unsupported claim of recovering absent rows or exclusions.
- **STOP_CONDITIONS:** Contradictory row universes or target definitions cannot be reconciled; required provenance is absent; any silent row removal or source-code modification occurs.

## TASK_P0.2-ORCH - Prediction-time feature availability audit

- **TASK_ID:** TASK_P0.2-ORCH
- **SCIENTIFIC_OBJECTIVE:** Classify every candidate predictor as publication-observable, early-observation, scrape-time/post-publication, outcome-derived, or unknown using auditable evidence.
- **WHY_THIS_IS_NEEDED:** The frozen question concerns information available at publication or in the first five seconds; unavailable or mature engagement features would invalidate information-budget claims.
- **INPUT_FILES:** Authoritative lineage artifacts, raw and engineered data schemas, feature-generation scripts, README/manuscript descriptions, hook extraction metadata.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Raw data, target/feature-generation code, existing results, manuscripts/PDFs, `EXPERIMENT_REGISTRY.csv`, and files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Produce one row per candidate feature with source field, availability class, evidence, and rationale. Explicitly quarantine `music_nused`, creator profile/history, target components, age-at-scrape, and unknown timing fields unless evidence establishes availability. Trace each hook field to the five-second observation window. Do not infer availability from names alone.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_p0_2_feature_availability.py`
- **EXPECTED_ARTIFACTS:** `FEATURE_AVAILABILITY_REPORT.md`, `FEATURE_AVAILABILITY_REPORT.csv`, and reproducibility log.
- **VALIDATION_CHECKS:** All candidate Budget A-D fields appear exactly once; excluded fields are explicit; publication-observable and early-observation sets are reproducible; no rows or source files are changed.
- **ACCEPTANCE_CRITERIA:** Codex can reconstruct the authoritative clean metadata, text, and hook budgets and identify all unavailable/uncertain fields from the report.
- **STOP_CONDITIONS:** Timing evidence is unavailable for a required field; report it as unknown/excluded rather than guessing or modifying data.

## TASK_P0.2-ORCH-R1 - Correct budget membership contradiction

- **TASK_ID:** TASK_P0.2-ORCH-R1
- **SCIENTIFIC_OBJECTIVE:** Reconcile the feature-availability report with the frozen Budget A-D definitions.
- **WHY_THIS_IS_NEEDED:** The current report lists `hashtag_count` in Budgets B/D while those budgets are defined as A plus exactly 20 fold-local text SVD components; inconsistent membership would invalidate reproducibility.
- **INPUT_FILES:** `paper_upgrade/audit_scripts/task_p0_2_feature_availability.py`, current P0.2 report/CSV.
- **FILES_ALLOWED_TO_MODIFY:** The P0.2 audit script and its new artifacts/log only.
- **FILES_FORBIDDEN_TO_MODIFY:** Raw data, target/feature-generation code, existing results, manuscripts/PDFs, registry, and all files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Keep the frozen budgets exactly A=6, B=A+20 SVD, C=A+14 hook, D=A+20 SVD+14 hook. Mark `hashtag_count` as classified/available metadata but not a member of B/D (or otherwise explicitly label it diagnostic-only); do not add it to model inputs. Rerun the audit.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_p0_2_feature_availability.py`
- **EXPECTED_ARTIFACTS:** Corrected `FEATURE_AVAILABILITY_REPORT.md`, `.csv`, and log.
- **VALIDATION_CHECKS:** Budget counts remain 6/26/20/40; no row assigns `hashtag_count` to B or D; script exits 0; no source files change.
- **ACCEPTANCE_CRITERIA:** Corrected report is internally consistent and auditable.
- **STOP_CONDITIONS:** Any budget count or feature definition changes beyond this correction.

## TASK_P0.3-ORCH - Duplicate and leakage audit

- **TASK_ID:** TASK_P0.3-ORCH
- **SCIENTIFIC_OBJECTIVE:** Quantify exact, normalized-text, shared-ID, and available duplicate risks that could cross creator-disjoint partitions.
- **WHY_THIS_IS_NEEDED:** Creator disjointness does not prevent duplicated captions, hashtags, music identifiers, URLs, hook records, or repeated rows from crossing folds.
- **INPUT_FILES:** Authoritative raw CSVs, IDs, creator IDs, captions, hashtags, URLs, music IDs/titles/authors, hook JSON/features, lineage artifacts, and split manifests if available.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Raw data, target/feature code, existing results, manuscripts/PDFs, registry, and files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Audit exact `vid_id`/URL, normalized captions, hashtags, caption+hashtag combinations, shared music IDs/metadata, hook JSON/content IDs, within/cross-creator duplicate counts, and cross nominal-file/split collisions. Do not perform perceptual media matching if raw media/fingerprints are unavailable; record that limitation explicitly. Do not remove rows or alter splits.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_p0_3_duplicate_audit.py`
- **EXPECTED_ARTIFACTS:** `DUPLICATE_AUDIT.md`, `DUPLICATE_AUDIT.csv`, and reproducibility log.
- **VALIDATION_CHECKS:** Counts reconcile to all 7,046 source rows; duplicate definitions are explicit; cross-creator and cross-file counts are separately reported; unavailable perceptual checks are stated.
- **ACCEPTANCE_CRITERIA:** Codex can determine whether exact/text/shared-ID duplication threatens creator-disjoint evaluation and which controls are required.
- **STOP_CONDITIONS:** Required source fields are absent or contradictory; report limitation and continue supported checks, never invent fingerprints.

## TASK_C0-ORCH - Chronological support and confounding feasibility audit

- **TASK_ID:** TASK_C0-ORCH
- **SCIENTIFIC_OBJECTIVE:** Determine whether a chronological unseen-creator stress test is scientifically feasible without training predictive models.
- **WHY_THIS_IS_NEEDED:** Posting date, creator history, and observed target age are entangled; chronological evaluation must be support-driven and not selected by model performance.
- **INPUT_FILES:** Authoritative 7,046-row raw cohort, target audit artifacts, feature-availability artifacts, duplicate audit, and existing split/lineage manifests.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/audit_scripts/` and `paper_upgrade/artifacts/`; update `GEMINI_TASKS.md` only for task status.
- **FILES_FORBIDDEN_TO_MODIFY:** Raw data, target/feature code, all predictive benchmark scripts/results, manuscripts/PDFs, `EXPERIMENT_REGISTRY.csv`, and files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Enumerate at most three prespecified candidate chronological cutoffs based only on calendar support (not model performance). For each, define train as videos before cutoff and test as later videos whose creators never occur in train. Report video/creator counts, videos per eligible test creator, target-age and target distributions, topic/posting-time distributions, caption/hashtag/hook coverage, train-only vocabulary/OOV diagnostics, feature missingness, creator overlap, retained proportion, and major shifts. Quantify Spearman(posting_time,target_age) and Spearman(target_age,target). Do not fit predictive models or fit vocabulary on test data.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_c0_temporal_support.py`
- **EXPECTED_ARTIFACTS:** `TEMPORAL_SUPPORT_TABLE.csv`, `TEMPORAL_SUPPORT_REPORT.md`, `TEMPORAL_CONFOUNDING_REPORT.md`, and reproducibility log.
- **VALIDATION_CHECKS:** Every candidate has zero creator overlap by independent recomputation; all vocabulary diagnostics are train-fitted; counts reconcile to 7,046; no model imports/fits; cutoffs are justified without downstream performance.
- **ACCEPTANCE_CRITERIA:** Codex can recommend at most one primary and one sensitivity cutoff from support alone, or classify Stage C NOT_FEASIBLE if support/identification is inadequate.
- **STOP_CONDITIONS:** Insufficient unseen creators/test videos, severe creator concentration, feature coverage collapse, unresolvable age confounding, or cutoff choice requiring model outcomes. Do not proceed to chronological predictive modeling.

## TASK_PAPER-01 - Evidence-grounded manuscript reconstruction map

- **TASK_ID:** TASK_PAPER-01
- **SCIENTIFIC_OBJECTIVE:** Map each manuscript claim, table, figure, and reviewer-facing statement to accepted evidence or mark it unsupported/abandoned before any prose rewrite.
- **WHY_THIS_IS_NEEDED:** The existing manuscript contains stale Stage C claims and contradictory benchmark prose; rewriting before claim adjudication risks reintroducing invalid conclusions.
- **INPUT_FILES:** `paper_upgrade/RESEARCH_AUDIT.md`, `CLAIM_EVIDENCE_MATRIX.md`, `EXPERIMENT_REGISTRY.csv`, accepted Stage A/B/C0 artifacts, current manuscript PDFs/Markdown, `REVIEWERS.md`.
- **FILES_ALLOWED_TO_MODIFY:** New files only under `paper_upgrade/artifacts/`; no manuscript or source-code edits.
- **FILES_FORBIDDEN_TO_MODIFY:** All manuscripts/PDFs, raw data, research code, benchmark outputs, registry, and files outside the artifact allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Extract current major claims and classify each as supported, partially supported, unsupported, or prohibited. Propose a paper structure centered on retrospective engagement velocity, controlled information budgets, and unseen-creator evaluation. Explicitly quarantine chronological/causal/early-virality claims and stale significant hook-uplift claims. Do not invent citations or results.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_paper_01_claim_map.py`
- **EXPECTED_ARTIFACTS:** `PAPER_CLAIM_EVIDENCE_MAP.md`, `PAPER_RECONSTRUCTION_OUTLINE.md`, and reproducibility log.
- **VALIDATION_CHECKS:** Every quantitative claim maps to an existing registry/artifact entry; unsupported claims are listed; no manuscript files change; no models run.
- **ACCEPTANCE_CRITERIA:** Codex can use the artifacts to authorize a later manuscript rewrite without relying on stale Stage C material.
- **STOP_CONDITIONS:** Evidence cannot support a proposed claim; mark it abandoned rather than repairing it rhetorically.

## TASK_PAPER-01-R1 - Correct claim-map quantitative inconsistencies

- **TASK_ID:** TASK_PAPER-01-R1
- **SCIENTIFIC_OBJECTIVE:** Correct the evidence map and reconstruction outline using only verified machine-readable artifacts.
- **WHY_THIS_IS_NEEDED:** The first draft contains unsupported numeric discrepancies: it calls five repeated GroupShuffleSplit seeds “5-fold,” gives an incorrect winsor p99, uses an incorrect nominal train/stream row split, and reports CatBoost Budget D rho inconsistent with the seed summary.
- **INPUT_FILES:** Current `PAPER_CLAIM_EVIDENCE_MAP.md`, `PAPER_RECONSTRUCTION_OUTLINE.md`, `CREATOR_DISJOINT_RESULTS.csv`, `TARGET_VALIDITY_REPORT.md`, `DATA_LINEAGE_REPORT.md`, `SPLIT_MANIFEST.csv`, `STATISTICAL_CONTRASTS.csv`.
- **FILES_ALLOWED_TO_MODIFY:** Only `PAPER_CLAIM_EVIDENCE_MAP.md`, `PAPER_RECONSTRUCTION_OUTLINE.md`, and a correction log under `paper_upgrade/artifacts/`.
- **FILES_FORBIDDEN_TO_MODIFY:** Manuscripts/PDFs, raw data, research code, benchmark outputs, registry, and files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Use exactly: 5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV); source raw rows 5,819 training + 1,227 streaming; target q99 approximately 6,788,146.22; CatBoost mean Spearman A/B/C/D approximately 0.3644/0.3749/0.4102/0.4201. Correct duplicate counts from `DUPLICATE_AUDIT.csv`. Preserve prohibited/unsupported claims and do not add new quantitative claims.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_paper_01_claim_map.py`
- **EXPECTED_ARTIFACTS:** Corrected map, corrected outline, correction log.
- **VALIDATION_CHECKS:** Every numeric value can be located in a cited artifact; no “5-fold” wording; no p99 or cohort split mismatch; no manuscript edits.
- **ACCEPTANCE_CRITERIA:** Codex independently parses and verifies all corrected values.
- **STOP_CONDITIONS:** Any value cannot be traced to an artifact; mark it unresolved rather than guessing.

## TASK_PAPER-02 - Evidence-grounded manuscript draft

- **TASK_ID:** TASK_PAPER-02
- **SCIENTIFIC_OBJECTIVE:** Produce a complete new manuscript draft grounded only in accepted Stage A/B/C0 evidence.
- **WHY_THIS_IS_NEEDED:** The rejected manuscript and teammate revision contain invalid early-virality, leakage, significance, and chronological claims; a separate draft prevents accidental preservation of those claims.
- **INPUT_FILES:** `PAPER_RECONSTRUCTION_OUTLINE.md`, `PAPER_CLAIM_EVIDENCE_MAP.md`, accepted audit artifacts, `REVIEWERS.md`, `RESEARCH_AUDIT.md`, and current paper only for non-empirical background/context.
- **FILES_ALLOWED_TO_MODIFY:** Create only `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md` and `paper_upgrade/artifacts/task_paper_02_rewrite.log`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing manuscripts/PDFs, raw data, research code, experiment outputs, registry, and files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Write a complete conference-style manuscript draft with title, abstract, introduction, related methodological threats, dataset/lineage, target definition, information budgets, creator-disjoint protocol, models/metrics/inference, results, temporal feasibility audit, limitations, conclusion, reproducibility statement, and references only from existing repository materials. Use technical outcome name `retrospective engagement velocity`; never claim early virality, causal hook effects, clean temporal generalization, or statistical significance where Holm inference is null. Preserve negative/inconclusive results and explicitly disclose missing exclusion provenance, duplicate collisions, annotation validation limits, and age confounding. Do not invent citations, numbers, or experiments.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_paper_02_rewrite.py`
- **EXPECTED_ARTIFACTS:** `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md` and rewrite log.
- **VALIDATION_CHECKS:** Every quantitative statement maps to an accepted artifact/registry row; forbidden phrases/claims are absent; all four budgets and exact CatBoost means are correct; original files unchanged; no model execution.
- **ACCEPTANCE_CRITERIA:** Codex can trace the draft’s empirical claims to artifacts and identify no unsupported causal/forecasting claim.
- **STOP_CONDITIONS:** Missing evidence for any proposed statement; omit or label it as limitation rather than extrapolating.

## TASK_PAPER-02-R1 - Scientific correction of reconstructed manuscript

- **TASK_ID:** TASK_PAPER-02-R1
- **SCIENTIFIC_OBJECTIVE:** Correct unsupported wording, temporal table values, and citation provenance in the new manuscript draft without changing the evidence base.
- **WHY_THIS_IS_NEEDED:** The draft contains temporal values inconsistent with `TEMPORAL_SUPPORT_TABLE.csv`, overstates proof/generalization, and may include references not verifiable from repository materials.
- **INPUT_FILES:** `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md`, accepted artifacts, corrected claim map/outline, current repository reference/material folders.
- **FILES_ALLOWED_TO_MODIFY:** Only `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md` and `paper_upgrade/artifacts/task_paper_02_rewrite.log`.
- **FILES_FORBIDDEN_TO_MODIFY:** Existing manuscripts/PDFs, code, data, experiment outputs, registry, and all files outside the allow-list.
- **IMPLEMENTATION_REQUIREMENTS:** Correct June 10 values to test median age 176.3h, train median age 1,152.1h, Gini 0.1422; June 15 values to test median 150.9h, train median 961.8h, Gini 0.1617. Replace “prove/genuine” with bounded evidence language (“supports an association”); replace “zero benefit” with “no resolved/inferentially supported benefit.” Remove or mark as unavailable any citation not verifiable in repository materials; do not invent replacements. Preserve all negative/inconclusive results and forbidden-claim warnings.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_paper_02_rewrite.py`
- **EXPECTED_ARTIFACTS:** Corrected `MANUSCRIPT_RECONSTRUCTED.md` and rewrite log.
- **VALIDATION_CHECKS:** Search for stale temporal values/overclaims; every citation is traceable or explicitly marked unresolved; existing manuscript/PDF files remain unchanged; no models run.
- **ACCEPTANCE_CRITERIA:** Codex verifies corrected values and wording against artifacts.
- **STOP_CONDITIONS:** Citation provenance cannot be established; leave citation as unresolved rather than fabricating metadata.

## TASK_PAPER-02-R2 - Correct information-budget timing language

- **TASK_ID:** TASK_PAPER-02-R2
- **SCIENTIFIC_OBJECTIVE:** Ensure the manuscript distinguishes publication-observable metadata/text from first-five-second hook observations.
- **WHY_THIS_IS_NEEDED:** Calling all four budgets publication-observable misstates the information budget for hook descriptors.
- **INPUT_FILES:** `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md`, `FEATURE_AVAILABILITY_REPORT.md`.
- **FILES_ALLOWED_TO_MODIFY:** Only `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md` and rewrite log.
- **FILES_FORBIDDEN_TO_MODIFY:** All other files.
- **IMPLEMENTATION_REQUIREMENTS:** Replace abstract/contribution wording so A/B are publication-observable and C/D include first-five-second early-observation descriptors. Preserve the rest of the corrected draft and do not add claims.
- **COMMAND_TO_RUN:** `python paper_upgrade/audit_scripts/task_paper_02_rewrite.py`
- **EXPECTED_ARTIFACTS:** Updated manuscript and log.
- **VALIDATION_CHECKS:** No statement calls C/D zero-second publication-observable; no other file changes.
- **ACCEPTANCE_CRITERIA:** Timing language matches feature-availability artifact.
- **STOP_CONDITIONS:** Any unrelated manuscript or evidence change.