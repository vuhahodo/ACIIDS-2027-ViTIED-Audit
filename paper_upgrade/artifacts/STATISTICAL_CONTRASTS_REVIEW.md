---
title: STATISTICAL_CONTRASTS_REVIEW
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/statistical-contrasts-review
---

# Independent Stage B Statistical Review

This review is based on `CREATOR_DISJOINT_RESULTS.csv`, `ROW_LEVEL_PREDICTIONS.csv`, and `STATISTICAL_CONTRASTS.csv`. It does not use the prose “Scientific Findings” section in `B02_BENCHMARK_REPORT.md`, because that section contains values that contradict the machine-readable contrasts and is therefore rejected as a quantitative source.

## Pooled row-level checks

There are 83,448 predictions: 5 seeds x 4 budgets x 3 models x 1,391.0 average held-out rows (the exact per-seed test counts are in `SPLIT_MANIFEST.csv`). Every model/budget combination has 6,954 predictions. The feature counts are A=6, B=26, C=20, D=40; the benchmark script fits TF-IDF/SVD and imputation within each creator-disjoint training partition and uses split-training target parameters.

Pooled Spearman / MAE from row-level predictions:

| Model | A | B | C | D |
|---|---:|---:|---:|---:|
| Ridge rho | 0.2972 | 0.3628 | 0.3095 | 0.3654 |
| Random Forest rho | 0.3426 | 0.3739 | 0.3946 | 0.4070 |
| CatBoost rho | 0.3653 | 0.3732 | 0.4135 | 0.4196 |

The corresponding pooled MAE values are Ridge 1.8837/1.8310/1.8576/1.8165, Random Forest 1.8547/1.8088/1.7909/1.7729, and CatBoost 1.8388/1.8177/1.7763/1.7686 for A/B/C/D.

## Paired creator-cluster contrasts

The machine-readable contrasts use 1,000 creator-cluster bootstrap resamples and Holm adjustment. No planned contrast is significant after adjustment. The closest result is CatBoost D versus B: delta rho +0.0444, CI [+0.0031,+0.0877], adjusted p=0.2144.

Interpretation: point estimates suggest hook information may add predictive association for tree models, but the planned uncertainty analysis does not establish a statistically resolved increment. Text-only and text-after-hook increments are unresolved. These are evidence-preserving negative/inconclusive results.

## Benchmark validity caveat

The benchmark artifacts support a bounded creator-disjoint predictive analysis, but the generated prose report contains stale contradictory numbers and must not be cited. A corrected report-generation task is required before any manuscript quantitative claim.