---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g2-1
title: VERIFY_G2
type: note
---

# VERIFY G2 — PASS for supplied E2 data

Independent verifier: `verify_g2_independent.py`. Evidence: `VERIFY_G2_checks.csv` (969 checks, zero failures, absolute tolerance 1e-12) and `VERIFY_G2_primary_draws.csv` (2,000 independently regenerated draws for each primary contrast). No Gemini audit functions or original benchmark helpers were imported or executed. Historical inputs and Gemini outputs remain unchanged.

## Primary estimates and inference

| CatBoost latest/y1 contrast | Original pooled delta | Difference of seed means | Bootstrap mean | 95% percentile interval | 97.5% Bonferroni interval |
|---|---:|---:|---:|---|---|
| B−A | +0.029586 | +0.026735 | +0.029262 | [−0.017516,+0.072432] | [−0.026457,+0.079389] |
| E5−B | +0.040771 | +0.037993 | +0.041228 | [+0.008031,+0.073744] | [+0.003066,+0.077991] |

Each figure above was recomputed from saved test predictions. The verifier uses a joint rank-correlation matrix for the three prediction columns rather than Gemini's pairwise helper; independently regenerated draw means and percentile bounds match the output within tolerance.

The original pooled statistic uses 9,096 seed appearances of 6,218 distinct videos from 264 distinct held-out creators. These are not 9,096 independent posts or all corpus creators. Repeated appearances remain in the estimand; this is different from the mean of five split correlations.

The audited bootstrap correctly samples the unique creator list with replacement, retaining every selected creator's rows jointly across all seed appearances and using the same resample for candidate and comparator. It duplicates a selected cluster's rows rather than deduplicating them. For pooled Spearman, explicit copy labels are unnecessary because no within-cluster transformation follows. RandomState seed 42 agrees with the historical helper's recorded default. The two primary intervals correctly use percentiles 1.25/98.75, restricted to CatBoost/latest/y1/{B−A,E5−B}; these are Bonferroni intervals, not Holm intervals.

All ten historical E2 contrasts have corresponding output rows. I independently verified both unresampled pooled deltas and seed-mean differences for all ten. The two primary bootstrap distributions were independently regenerated; the eight other bootstrap distributions were reviewed in source but not independently rerun. Their bootstrap endpoints are therefore not separately certified by this verification.

Inference remains exploratory and conditional on the fitted models, realized splits and reused sample. The E5−B interval excluding zero does not demonstrate within-creator gain, causal content effects, generality across models/corpora, or newly confirmatory evidence.

## Thresholds and undefined statistics

All 33 threshold rows were checked. For every reported condition/model/budget/threshold and seed, eligibility counts, pooled rho and creator-centred rho match independent calculations. Across seeds, means and SDs of all four metrics match; tail metrics use v2's ceiling-of-10% support, min-shifted linear NDCG gain and existing argsort/tie conventions. These conventions should remain explicit in manuscript/reproduction documentation.

For CatBoost/latest/y1/A, mean creator/video support is 77.0/1819.2 at threshold 2, 76.2/1816.2 at 5, and 75.4/1811.2 at 10. Across the five appearances, thresholds 5 and 10 exclude four/eight creator appearances and 15/40 video appearances respectively. Neither the models nor a preferred threshold were selected using these outputs.

The per-creator undefined-count rows match independent accounting. Available model cells contain no partial missing predictions and no constant creator groups in the checked threshold populations. Unavailable Ridge conditions correctly report 385 undefined creator–seed evaluations each rather than zero correlations. Both independently regenerated primary bootstrap distributions contain zero undefined draws. All threshold metric fields are finite. No duplicate (seed,snapshot,target,video ID) prediction rows were found.

Nonblocking hardening: `undefined_counts.csv` explicitly logs bootstrap undefined counts only for B−A. Add analogous exposure/count rows for every contrast and threshold statistic on future regeneration. The helper's mean/percentile calls currently propagate any NaN draw; they would not provide complete accounting if a future dataset produced one. The current primary draws have none. The centred-rho helper excludes constant creator groups, matching v2; do not generalize that implementation to other populations without declaring its eligibility rule.

The combined `unresampled_centered_rho` columns centre within creators across appearances, whereas per-seed columns centre inside each seed. Preserve those different labels; the combined value is not an average within-creator score or evidence of strict-past creator-relative prediction.

## Inputs, claims and file preservation

Static source audit: task_b83 reads only e2_row_predictions.csv and e2_contrasts.csv, uses standard scientific libraries, fits no models, calls no API and reads no hook/media/platform features. Writes are confined to the selected output directory under its default invocation. The script does not edit manuscript, original predictions or benchmark helpers. Its `independent_check.csv` headline numbers match independent raw-row calculations; however, manuscript comparison targets are hard-coded. Future G4 smoke tests must parse the actual manuscript macros rather than trust these constants.

`git diff --name-only` reports no tracked modifications in aciids_lncs_draft, standard_ab_v2, task_b70 or task_b72. This verifies those tracked paths against HEAD, not every possible write during execution. No pre/post filesystem hash manifest exists; an absolute claim that no existing file anywhere was modified is UNVERIFIED. Earlier shared-tree auxiliary/bus changes remain outside this attribution.

G2 can clear its gate. G1 repair and G3 still require separate verification before G4 finalization. Report original point estimates as such, bootstrap means only as diagnostics, and keep the historical split means visible where relevant.