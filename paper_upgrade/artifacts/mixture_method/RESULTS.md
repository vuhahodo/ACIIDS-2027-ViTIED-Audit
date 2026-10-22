---
title: RESULTS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/mixture-method/results
---

# Nested mixture implementation and results

Status: exploratory; reused outer tests are not independent confirmation.

Primary: macro within-creator pair concordance; secondary pooled Spearman, continuous-relevance NDCG@10%, P@10%.
Selection guards: pooled rho and P@10% must stay within 0.01 and 0.02 of both regression and the validation-best comparator.
Outer acceptance additionally requires a positive two-sided 95% primary interval and one-sided 95% guard intervals.

## vitied/tfidf_missing_D
Criteria passed: False. Independent confirmation: false. SOTA supported: false.

| Model | Macro pairs | Pooled rho | P@10% | NDCG@10% |
|---|---:|---:|---:|---:|
| regression | 0.5339 | 0.4122 | 0.3145 | 0.7047 |
| pairwise | 0.5430 | 0.2501 | 0.2034 | 0.6236 |
| yetirank | 0.5404 | 0.2412 | 0.1965 | 0.6173 |
| fixed_M7 | 0.5385 | 0.4186 | 0.3165 | 0.7120 |
| icc_mixture | 0.5349 | 0.4128 | 0.3263 | 0.7146 |
| selected | 0.5357 | 0.4185 | 0.3178 | 0.7062 |
| best_baseline | 0.5361 | 0.4187 | 0.3192 | 0.7089 |

| Selected minus validation-best baseline | Delta | 95% CI |
|---|---:|---|
| macro_pair | -0.00040 | [-0.00186, +0.00097] |
| pooled_rho | -0.00015 | [-0.00244, +0.00219] |
| precision10 | -0.00138 | [-0.01301, +0.00609] |
| ndcg10 | -0.00272 | [-0.00912, +0.00217] |
| pooled_rho_vs_regression | +0.00632 | [-0.00901, +0.02138] |
| precision10_vs_regression | +0.00335 | [-0.01670, +0.03112] |

Selections: 1010: adaptive_0.001 vs fixed_M7; 123: regression vs regression; 42: fixed_M7 vs fixed_M7; 456: adaptive_0.001 vs global_0.01; 789: fixed_M7 vs fixed_M7

## vitied/e5_missing_D
Criteria passed: False. Independent confirmation: false. SOTA supported: false.

| Model | Macro pairs | Pooled rho | P@10% | NDCG@10% |
|---|---:|---:|---:|---:|
| regression | 0.5368 | 0.4373 | 0.3133 | 0.7194 |
| pairwise | 0.5433 | 0.1779 | 0.2007 | 0.6132 |
| yetirank | 0.5333 | 0.1519 | 0.1818 | 0.5974 |
| fixed_M7 | 0.5429 | 0.4236 | 0.3300 | 0.7239 |
| icc_mixture | 0.5440 | 0.4106 | 0.3316 | 0.7246 |
| selected | 0.5394 | 0.4292 | 0.3102 | 0.7157 |
| best_baseline | 0.5394 | 0.4292 | 0.3102 | 0.7157 |

| Selected minus validation-best baseline | Delta | 95% CI |
|---|---:|---|
| macro_pair | +0.00000 | [+0.00000, +0.00000] |
| pooled_rho | +0.00000 | [+0.00000, +0.00000] |
| precision10 | +0.00000 | [+0.00000, +0.00000] |
| ndcg10 | +0.00000 | [+0.00000, +0.00000] |
| pooled_rho_vs_regression | -0.00807 | [-0.01805, +0.00152] |
| precision10_vs_regression | -0.00310 | [-0.01766, +0.01366] |

Selections: 1010: regression vs regression; 123: fixed_M7 vs fixed_M7; 42: fixed_M7 vs fixed_M7; 456: regression vs regression; 789: regression vs regression

## tsinghua/tfidf_missing_B
Criteria passed: False. Independent confirmation: false. SOTA supported: false.

| Model | Macro pairs | Pooled rho | P@10% | NDCG@10% |
|---|---:|---:|---:|---:|
| regression | 0.5106 | 0.2886 | 0.1556 | 0.8342 |
| pairwise | 0.5143 | 0.0690 | 0.1186 | 0.7709 |
| yetirank | 0.5239 | 0.0450 | 0.1251 | 0.7596 |
| fixed_M7 | 0.5013 | 0.2682 | 0.1465 | 0.8301 |
| icc_mixture | 0.5163 | 0.2191 | 0.1364 | 0.8254 |
| selected | 0.5106 | 0.2886 | 0.1556 | 0.8342 |
| best_baseline | 0.5106 | 0.2886 | 0.1556 | 0.8342 |

| Selected minus validation-best baseline | Delta | 95% CI |
|---|---:|---|
| macro_pair | +0.00000 | [+0.00000, +0.00000] |
| pooled_rho | +0.00000 | [+0.00000, +0.00000] |
| precision10 | +0.00000 | [+0.00000, +0.00000] |
| ndcg10 | +0.00000 | [+0.00000, +0.00000] |
| pooled_rho_vs_regression | -0.00001 | [-0.00002, +0.00000] |
| precision10_vs_regression | +0.00000 | [-0.00055, +0.00000] |

Selections: 1010: regression_ecdf vs regression_ecdf; 123: regression vs regression; 42: regression vs regression; 456: regression vs regression; 789: regression vs regression

## Duration and text sensitivity

Separate post-hoc family; no inherited primary 12/36-test p-values.

| Text | Duration | D-B pooled rho | 95% CI |
|---|---|---:|---|
| tfidf | raw | +0.0464 | [+0.0226, +0.0694] |
| tfidf | missing | +0.0445 | [+0.0211, +0.0669] |
| tfidf | drop_keep_flag | +0.0430 | [+0.0182, +0.0665] |
| tfidf | drop_all | +0.0422 | [+0.0134, +0.0688] |
| tfidf | recovered | +0.0440 | [+0.0210, +0.0655] |
| e5 | raw | +0.0196 | [+0.0000, +0.0387] |
| e5 | missing | +0.0282 | [+0.0090, +0.0476] |
| e5 | drop_keep_flag | +0.0329 | [+0.0103, +0.0546] |
| e5 | drop_all | +0.0146 | [-0.0075, +0.0356] |
| e5 | recovered | +0.0239 | [+0.0060, +0.0426] |

## External validity and provenance

Tsinghua uses exposure-conditioned effective-view rate, not ViTIED cumulative reach. It is a transfer check, not identical-task replication.
The cosmetics TikTok repository documents creator IDs and text but a different interactions/view outcome; no matched unseen reach cohort has been verified.
Sources: https://github.com/UngHoangLong/A-Two-Tiered-Vietnamese-Benchmark-Dataset-for-TikTok-Engagement-Prediction-in-the-Cosmetics-Sector ; https://github.com/tsinghua-fib-lab/ShortVideo_dataset .
Human descriptor validation remains deferred. An observed performance gain cannot establish descriptor accuracy, creator-causal decomposition or editing effects.
Calibration uses in-sample head-training reference values; gate inputs are creator-OOF predictions. This is train-only ECDF calibration, not an OOF calibration-reference claim.
Bootstrap intervals condition on fitted models and do not include the uncertainty of rerunning model selection or previously exploring these cohorts.