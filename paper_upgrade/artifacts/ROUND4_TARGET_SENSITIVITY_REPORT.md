---
title: ROUND4_TARGET_SENSITIVITY_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round4-target-sensitivity-report
---

# Reviewer Round 4: supplemental benchmark audit

## View-excluded target

The `ENGAGEMENT_ONLY` target omits views and uses the same outer creator-disjoint partitions, training-only share imputation and q99 cap, and log-rate transform as the primary outcome. It was rerun for Ridge, Random Forest, and CatBoost across all four budgets. The inference procedure used 10,000 creator-cluster bootstrap resamples, 10,000 creator-level paired prediction swaps, and Holm adjustment across the complete 12-contrast family.

| Model | D--B mean Δρ | 95% CI | Raw p | Holm p |
|---|---:|---:|---:|---:|
| Ridge | +0.0036 | [-0.0219, +0.0281] | 0.7848 | 1.0000 |
| Random Forest | +0.0248 | [+0.0012, +0.0479] | 0.0401 | 0.3609 |
| CatBoost | +0.0241 | [+0.0047, +0.0430] | 0.0161 | 0.1610 |

None survives Holm correction. This matched rerun supersedes the earlier CatBoost-only +0.0270 estimate for this target. The PCA and view-excluded targets both retain positive D--B point estimates for tree models, but neither supports a family-wise-confirmed gain.

## Age-residualized target

For each outer split, the primary target was regressed on log video age in the training rows. The fitted linear relation was applied unchanged to test rows; all models were then fit to the residual target. Mean D--B test Spearman differences (SD across five repeated outer seeds) were CatBoost +0.0479 (0.0096), Random Forest +0.0345 (0.0024), and Ridge +0.0038 (0.0052). This post-hoc diagnostic is descriptive and does not remove nonlinear or feature-dependent exposure confounding; it was not included in the confirmatory Holm family.

## Repeated noise-hook control

The 14-feature hook vectors were permuted independently within each outer training partition and within its held-out partition, never across the split boundary. Ten permutations per seed preserve the multivariate hook-row distribution while disrupting row/outcome alignment. The 50 runs are nested in five repeated outer splits, not independent evaluations. Across the five seed-level summaries, aligned-minus-permuted D--B differences were positive in all five seeds for CatBoost (mean +0.0411, SD 0.0127, range +0.0190 to +0.0509) and Random Forest (mean +0.0374, SD 0.0130, range +0.0265 to +0.0591). These are descriptive repeated-split contrasts, not a separate inferential test.

## Held-out subgroup diagnostics

- Source-cohort results are reported descriptively in `SOURCE_COHORT_HELDOUT_SUMMARY.csv`; the manuscript table gives CatBoost B/D performance and support by the initial and streaming cohorts.
- `WITHIN_CREATOR_HELDOUT_SUMMARY.csv` averages creator-specific rank correlations only for held-out creators with at least three rows; CatBoost means were 0.0954 (B) and 0.1013 (D), around 70 qualifying creators per seed. This is not an inferential within-creator D--B test.
- `DOMAIN_STRATIFIED_HELDOUT_SUMMARY.csv` reports topic-stratified held-out correlations. Support is uneven, and no adjusted or interaction model was fitted.

## Reproduction

- `python paper_upgrade/benchmark_scripts/task_b16_round4_sensitivity.py`
- `python paper_upgrade/benchmark_scripts/task_b17_source_cohort_summary.py`
- Outputs include `VIEW_EXCLUDED_ROW_LEVEL_PREDICTIONS.csv`, `VIEW_EXCLUDED_STATISTICAL_CONTRASTS.csv`, `AGE_RESIDUALIZED_TARGET_CONTRASTS.csv`, `SOURCE_COHORT_HELDOUT_SUMMARY.csv`, `WITHIN_CREATOR_HELDOUT_SUMMARY.csv`, and `DOMAIN_STRATIFIED_HELDOUT_SUMMARY.csv`.