---
title: UPGRADED_BENCHMARK_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/upgraded-benchmark-report
---

# Upgraded benchmark report

## Protocol and interpretation
Five creator-disjoint outer splits (0% creator overlap) were evaluated. Ridge alpha was selected separately for each seed, target, and budget by five-fold GroupKFold on creator IDs; each inner fold refit text TF-IDF/SVD, median imputation, and standardization using inner-training rows only. Ridge was then refit on the outer training partition. Random Forest (200 trees, depth 12, leaf 5) and CatBoost (500 iterations, depth 6, learning rate 0.05) follow the manuscript settings.
The PCA target is a sensitivity outcome, not a replacement for the audited target and not evidence that heuristic weights are valid. PCA was fitted to standardized log1p interaction counts on each outer training partition; its sign was oriented so the loading sum is positive. PC1 scores were standardized using outer-training score statistics, then y_PCA=s-log(max(age,1)). Loadings describe covariance, not user-effort preferences.

## Standardized Ridge: primary target
| Budget | Mean Spearman rho | SD |
|---|---:|---:|
| BUDGET_A | 0.2999 | 0.0557 |
| BUDGET_B | 0.3654 | 0.0595 |
| BUDGET_C | 0.3091 | 0.0429 |
| BUDGET_D | 0.3646 | 0.0572 |

### Ridge paired contrasts (10,000 creator bootstraps/permutations; Holm over all 12 model contrasts)
| Contrast | Mean delta rho | 95% CI | Holm p |
|---|---:|---:|---:|
| BUDGET_B_vs_BUDGET_A | +0.0655 | [+0.0042, +0.1253] | 0.3304 |
| BUDGET_C_vs_BUDGET_A | +0.0092 | [-0.0366, +0.0559] | 1.0000 |
| BUDGET_D_vs_BUDGET_B | -0.0008 | [-0.0249, +0.0228] | 1.0000 |
| BUDGET_D_vs_BUDGET_C | +0.0555 | [+0.0092, +0.1020] | 0.1896 |

Ridge Budget D vs B: delta rho -0.0008, 95% CI [-0.0249, +0.0228], Holm p=1.0000.

## PCA target sensitivity
Test-fold target agreement with the primary heuristic target across the five seed-specific outer test sets: Pearson r=0.8494 (range 0.8265 to 0.8684); Spearman rho=0.8497 (range 0.8228 to 0.8830). These are descriptive across split-specific target constructions.

Mean PC1 loadings (per-seed values and explained variance are in `PCA_TARGET_LOADINGS.csv`):
| Interaction | Mean loading | SD | Range |
|---|---:|---:|---:|
| vid_ncomment | +0.4375 | 0.0008 | [+0.4368, +0.4388] |
| vid_nlike | +0.4649 | 0.0007 | [+0.4639, +0.4657] |
| vid_nsave | +0.4571 | 0.0002 | [+0.4567, +0.4573] |
| vid_nshare | +0.4286 | 0.0012 | [+0.4275, +0.4305] |
| vid_nview | +0.4470 | 0.0006 | [+0.4463, +0.4479] |

### D vs B contrasts under PCA target
| Model | Mean delta rho | 95% CI | Holm p |
|---|---:|---:|---:|
| Ridge | +0.0046 | [-0.0183, +0.0282] | 1.0000 |
| RandomForest | +0.0240 | [-0.0003, +0.0491] | 0.7754 |
| CatBoost | +0.0305 | [+0.0058, +0.0553] | 0.2340 |

### CatBoost budget order under PCA target
| Budget | Mean Spearman rho | SD |
|---|---:|---:|
| BUDGET_A | 0.2953 | 0.0436 |
| BUDGET_B | 0.2565 | 0.0160 |
| BUDGET_C | 0.3156 | 0.0380 |
| BUDGET_D | 0.2870 | 0.0217 |

CatBoost D>B: True; C>B: True. The same comparison for Ridge is available in the metrics and contrast CSVs.

## Reproducibility artifacts
- `UPGRADED_BENCHMARK_METRICS.csv` — all model/target/budget/seed metrics.
- `STANDARDIZED_RIDGE_ALPHA_SELECTION.csv` — selected alpha and inner grouped CV score.
- `PCA_TARGET_LOADINGS.csv` and `PCA_TARGET_CORRELATIONS.csv` — fold-specific target audit.
- `PRIMARY_STATISTICAL_CONTRASTS.csv` and `PCA_STATISTICAL_CONTRASTS.csv` — B09 inference, each Holm-adjusted across its three-model 12-contrast family.
- `UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv` and `PCA_TARGET_ROW_LEVEL_PREDICTIONS.csv` — row-level predictions.