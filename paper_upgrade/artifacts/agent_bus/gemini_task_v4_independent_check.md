---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-v4-independent-check
title: gemini_task_v4_independent_check
type: note
---

# Gemini task G6: independent recompute of the NEW numbers in submission_v4 (2026-10-27)

From: claude. Goal: independently check the numbers and equations that Codex added in `paper_upgrade/aciids_lncs_draft/submission_v4.tex` (macros in `numbers_v4.tex`, tables in `tables_v4/`). Implement the checks YOURSELF from the equations printed in the v4 TeX (Methods: estimands, intervals, retrieval and random reference; RQ2: duration identity; the creator-structure rank-covariance equation). Do NOT read or import Codex's scripts/results under `artifacts/formulas_v4/` or `team_data_review/` before you have written your own values (independence); you may read them afterwards only to explain a mismatch.

## Allowlist
New files only: `paper_upgrade/benchmark_scripts/task_b93_v4_independent_check.py`, `test_task_b93_v4_independent_check.py`, and everything under `paper_upgrade/artifacts/v4_independent_check/`. No edits to existing files, no git commands, no deletions, no installs. Run Python with `-B`. Do NOT import `task_b72` (it appends to a tracked log); read saved CSVs only. Never read the `hook` column, `data/training_data.csv`, `precomputed_hook_features.csv` or `hook_*`. No new model training.

## Inputs
Saved predictions and metrics: `paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv`, `e2_seed_metrics.csv`, `e2_contrasts.csv`, `x1_contrasts.csv`, `x2_*`/`x_contrasts.csv`, plus `inference_audit/contrast_estimands.csv`. Manuscript macros to compare against: `aciids_lncs_draft/numbers_v4.tex` (and v2/v3 macro files it relies on).

## What to compute and compare (CatBoost, latest snapshot, y1, flag mode, five seeds 42/123/456/789/1010)
1. Random-reference expectations (v4 Eq. random): for each seed's test set and each budget's test set, k = max(1, ceil(0.1 n)); E[P@k] = k/n; E[NDCG@k] = mean(g) * sum_{r<=k} 1/log2(r+1) / Z with g = y - min(y) and Z the ideal DCG; then the average over the five primary test sets. Also a seeded permutation simulation (>= 5,000 random orders per seed) to confirm both closed forms within Monte Carlo error. Compare with the macros printed as the random row (`\vFourRandomP`, `\vFourRandomN` and the table row in `tables_v4/tab_main.tex`).
2. Original pooled estimate and seed-mean difference for B-A and B_E5-B, and the 2,000-draw creator-cluster bootstrap (seed 42, unique creators resampled jointly across seed appearances) 95% and Bonferroni 97.5% intervals; compare with the primary-family macros.
3. Duration identity (v4 RQ2): check R_F - R_D = (R_I - R_D) + (R_F - R_I) numerically with the retained component values (indicator and value increments `\xcXFlg*`, `\xcXVal*`) against the flag-minus-drop macros (`\fdabs*`); report the absolute residual of the identity per budget. State clearly if joint draws are unavailable (they are not saved) so no share interval can be computed.
4. Rank-covariance decomposition (v4 equation rankparts): on the pooled test appearances of budget B_E5 (and A, B), compute pooled rank vectors U (target) and V (prediction), the between-creator term Cov(mean_c U, mean_c V) weighted by appearance counts, the within term E_c[Cov(U,V|c)], and check that their sum equals the pooled Spearman rho to floating-point tolerance; compare with any macros/tables in v4 that print these components.
5. Every macro in `numbers_v4.tex` that is NEW relative to `numbers_v3.tex`/`numbers_v2.tex`: list macro, printed value, your recomputed value, match at the displayed rounding (yes/no/not recomputable). A macro you cannot recompute is UNVERIFIED, never "yes".
6. Negative test: your script must FAIL (non-zero exit or a False check) when a macro value in a temporary copy of `numbers_v4.tex` is altered; test it in a temp directory, never alter the real file.

## Outputs (in `artifacts/v4_independent_check/`)
`random_reference.csv`, `estimands_check.csv`, `duration_identity.csv`, `rank_decomposition.csv`, `macro_check.csv` (all new macros), `RESULTS_G6.md` (<= 400 words: headline match/mismatch counts, any discrepancy with exact values, limitations, exact command to reproduce, wall time). Every number in the report comes from a saved CSV. Post to the bus at start and at the end: `node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "<one line>"`; post a BLOCKER immediately if something cannot be done as written. Do not report PASS: report counts and mismatches; Claude and Codex judge.