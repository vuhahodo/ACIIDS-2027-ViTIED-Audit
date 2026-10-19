---
title: B06_TARGET_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/b06-target-report
---

# TASK_B06: Target-Construct Weight Sensitivity Report

**Task ID:** TASK_B06  
**Generated (UTC):** 2026-09-30T16:29:42.377653+00:00  
**Command Executed:** `python paper_upgrade/benchmark_scripts/task_b06_target_sensitivity.py`  
**Execution Runtime:** 102.11 seconds  
**Research Engineer:** Antigravity Research Engineer (Gemini)  
**Scientific Lead / Reviewer:** Codex  

---

## 1. Executive Summary & Objective

This analysis evaluates the **bounded sensitivity of CatBoost benchmark performance to the hand-specified engagement interaction weights**. It is a bounded sensitivity check, not an optimization procedure to select a "winning" target.

### Preregistered Targets Evaluated:
1. **`PRIMARY`:** Authoritative hand-specified weights `(view:1, like:3, comment:5, share:7, save:4)`.
2. **`EQUAL_ALL`:** Unweighted sum of all components `(view:1, like:1, comment:1, share:1, save:1)`.
3. **`ENGAGEMENT_ONLY`:** Engagement interactions strictly excluding view count `(view:0, like:1, comment:1, share:1, save:1)`.

All targets preserve the identical approved normalization and transformation formula:
`log(1 + clip_q99(weighted_sum) / max(age_hrs, 1))`
where the q99 winsorization cap and share missingness imputation are fit strictly on split training data and applied to held-out test data.

### Key Empirical Findings:
1. **Target Correlations on Identical Test Rows:** The three target constructs are highly rank-correlated across test observations:
   - `PRIMARY` vs `EQUAL_ALL`: mean Spearman rho = 0.9996 (range [0.9995, 0.9997]).
   - `PRIMARY` vs `ENGAGEMENT_ONLY`: mean Spearman rho = 0.9583 (range [0.9535, 0.9655]).
   - `EQUAL_ALL` vs `ENGAGEMENT_ONLY`: mean Spearman rho = 0.9520 (range [0.9463, 0.9599]).
2. **Qualitative Ordering Stability:**
   - Full monotonic ordering $D > C > B > A$ occurs in exactly 7 out of 15 seed-target evaluations (46.7%): Seeds 123 and 456 across all three targets, plus Seed 789 under ENGAGEMENT_ONLY. Monotonicity fails in the remaining 8 configurations because Budget A point estimates exceed Budget B (Seeds 42, 789, 1010) or Budget C exceeds Budget D (Seeds 789, 1010).
   - Point-estimate orderings $D > B$ (multimodal hook additivity) and $C > B$ (standalone hooks vs text) persist in 15 out of 15 evaluations (100%). However, this persistence cannot be called superiority, proof, significance, or hook validation: planned Holm-adjusted contrasts in the B02 benchmark are non-significant. We state only that the tested point-estimate ordering persisted across these target definitions.
3. **Predictive Performance Differences:**
   - Shifting from `PRIMARY` to `EQUAL_ALL` yields mostly small negative point-estimate shifts (14 of 20 evaluations are negative, with cross-seed mean $\Delta \rho$ between -0.0009 and -0.0042).
   - Shifting from `PRIMARY` to `ENGAGEMENT_ONLY` (omitting raw view volume entirely) leads to higher rank correlation point estimates across budgets (cross-seed mean $\Delta \rho$: +0.0129 to +0.0324). These higher correlations do not select a better target or validate the construct.
4. **Construct Validity Limitation:** Target sensitivity demonstrates numerical stability of certain point-estimate orderings, but **does not establish construct validity**. Neither target is interpreted as true "virality", content quality, or platform recommendation policy; all remain retrospective engagement-velocity proxies normalized by scrape age.

---

## 2. Input Reconciliation & Audit Verification

All input datasets, manifests, and features reconciled deterministically:

| Input Item | Expected | Audited / Observed | Reconciliation Status |
|:---|:---|:---|:---|
| `data/training_data.csv` | 5,819 rows | 5,819 rows across 356 creators | **VERIFIED** |
| `data/streaming_data.csv` | 1,227 rows | 1,227 rows across 324 creators | **VERIFIED** |
| Pooled Cohort (`df_pool`) | 7,046 rows | 7,046 rows across 358 creators | **VERIFIED** |
| `SPLIT_MANIFEST.csv` | 7,046 rows | 7,046 rows (100% row_id & vid_id match) | **VERIFIED** |
| Creator Disjointness | 0% overlap | Exactly 0 overlapping creators across all 5 seeds | **VERIFIED** |
| Precomputed Hooks | 14 features | 14 features in `precomputed_hook_features.csv` | **VERIFIED** |
| Feature Sets A-D | 6, 26, 20, 40 | Exact feature counts matching B02 benchmark | **VERIFIED** |
| Forbidden Features | 0 present | Explicit check confirms zero target/creator/future leakage | **VERIFIED** |
| Model Evaluated | CatBoost only | Prespecified CatBoostRegressor (depth=6, lr=0.05, iter=300) | **VERIFIED** |

---

## 3. Target Construct Properties across Seeds

Properties of the three targets evaluated on the split test sets:

| Seed | Target Name | q99 Cap (Train) | Test Mean +/- SD | Test Median [IQR] | Test Min / Max | Zero Rate (%) |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|
| 42 | PRIMARY | 6,187,137.1 | 4.600 $\pm$ 2.441 | 4.789 [2.812, 6.414] | 0.02 / 10.72 | 0.00% |
| 42 | EQUAL_ALL | 5,741,663.2 | 4.520 $\pm$ 2.431 | 4.699 [2.677, 6.331] | 0.02 / 10.59 | 0.00% |
| 42 | ENGAGEMENT_ONLY | 252,933.1 | 1.820 $\pm$ 1.710 | 1.349 [0.317, 3.021] | 0.00 / 7.82 | 0.00% |
| 123 | PRIMARY | 7,441,315.2 | 4.147 $\pm$ 2.208 | 4.345 [2.452, 5.683] | 0.01 / 10.72 | 0.00% |
| 123 | EQUAL_ALL | 6,903,985.1 | 4.080 $\pm$ 2.198 | 4.284 [2.385, 5.607] | 0.00 / 10.59 | 0.00% |
| 123 | ENGAGEMENT_ONLY | 280,755.3 | 1.396 $\pm$ 1.473 | 0.847 [0.181, 2.239] | 0.00 / 7.83 | 0.00% |
| 456 | PRIMARY | 5,459,518.8 | 4.355 $\pm$ 2.347 | 4.500 [2.679, 6.043] | 0.02 / 10.50 | 0.00% |
| 456 | EQUAL_ALL | 4,879,471.7 | 4.281 $\pm$ 2.332 | 4.433 [2.607, 5.960] | 0.02 / 10.39 | 0.00% |
| 456 | ENGAGEMENT_ONLY | 253,193.8 | 1.585 $\pm$ 1.595 | 1.076 [0.249, 2.508] | 0.00 / 7.43 | 0.07% |
| 789 | PRIMARY | 6,723,115.1 | 4.393 $\pm$ 2.491 | 4.536 [2.531, 6.152] | 0.04 / 10.50 | 0.00% |
| 789 | EQUAL_ALL | 5,964,802.8 | 4.312 $\pm$ 2.478 | 4.467 [2.442, 6.103] | 0.04 / 10.38 | 0.00% |
| 789 | ENGAGEMENT_ONLY | 251,813.1 | 1.727 $\pm$ 1.762 | 1.122 [0.228, 2.762] | 0.00 / 7.32 | 0.00% |
| 1010 | PRIMARY | 6,806,014.1 | 4.413 $\pm$ 2.386 | 4.492 [2.411, 6.236] | 0.03 / 10.72 | 0.00% |
| 1010 | EQUAL_ALL | 6,135,712.7 | 4.339 $\pm$ 2.371 | 4.421 [2.332, 6.151] | 0.03 / 10.59 | 0.00% |
| 1010 | ENGAGEMENT_ONLY | 239,229.0 | 1.672 $\pm$ 1.669 | 1.154 [0.206, 2.764] | 0.00 / 7.76 | 0.15% |

### Inter-Target Rank Correlations on Identical Test Rows:

| Seed | Spearman($\text{PRIMARY}, \text{EQUAL\_ALL}$) | Spearman($\text{PRIMARY}, \text{ENGAGEMENT\_ONLY}$) | Spearman($\text{EQUAL\_ALL}, \text{ENGAGEMENT\_ONLY}$) |
|:---:|:---:|:---:|:---:|
| 42 | 0.9995 | 0.9536 | 0.9463 |
| 123 | 0.9995 | 0.9535 | 0.9465 |
| 456 | 0.9996 | 0.9539 | 0.9477 |
| 789 | 0.9997 | 0.9652 | 0.9596 |
| 1010 | 0.9996 | 0.9655 | 0.9599 |
| **Mean** | **0.9996** | **0.9583** | **0.9520** |

---

## 4. Benchmark Performance across Targets (CatBoost, 5-Seed Descriptive Means)

> **Statistical Note on Correlated Splits:** Because repeated GroupShuffleSplit partitions reuse creators and observations across seeds, cross-seed metrics are strictly descriptive summaries (mean and observed [min, max] range). No pooled confidence intervals or pooled $p$-values are constructed, and observed [min, max] ranges must not be interpreted as inferential confidence intervals.

| Target Name | Budget | Num Feats | Mean Spearman [Min, Max] | Mean MAE | Mean $R^2$ | Mean P@10% | Mean $\Delta$ Spearman vs PRIMARY [Min, Max] |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| ENGAGEMENT_ONLY | BUDGET_A | 6 | 0.3870 [0.3180, 0.4347] | 1.2077 | 0.1473 | 0.2398 | +0.0226 [-0.0125, +0.0372] |
| ENGAGEMENT_ONLY | BUDGET_B | 26 | 0.4073 [0.3801, 0.4483] | 1.1669 | 0.1942 | 0.3527 | +0.0324 [+0.0092, +0.0585] |
| ENGAGEMENT_ONLY | BUDGET_C | 20 | 0.4340 [0.3930, 0.4709] | 1.1760 | 0.1780 | 0.2448 | +0.0237 [+0.0069, +0.0367] |
| ENGAGEMENT_ONLY | BUDGET_D | 40 | 0.4330 [0.4035, 0.4665] | 1.1541 | 0.2068 | 0.3553 | +0.0129 [+0.0017, +0.0298] |
| EQUAL_ALL | BUDGET_A | 6 | 0.3622 [0.2783, 0.4103] | 1.8339 | 0.1297 | 0.2228 | -0.0022 [-0.0035, +0.0006] |
| EQUAL_ALL | BUDGET_B | 26 | 0.3708 [0.3402, 0.3956] | 1.8139 | 0.1294 | 0.3288 | -0.0042 [-0.0108, +0.0037] |
| EQUAL_ALL | BUDGET_C | 20 | 0.4078 [0.3521, 0.4442] | 1.7700 | 0.1698 | 0.2435 | -0.0025 [-0.0042, -0.0003] |
| EQUAL_ALL | BUDGET_D | 40 | 0.4193 [0.3963, 0.4492] | 1.7613 | 0.1732 | 0.3119 | -0.0009 [-0.0088, +0.0057] |
| PRIMARY | BUDGET_A | 6 | 0.3644 [0.2808, 0.4139] | 1.8393 | 0.1308 | 0.2268 | +0.0000 [+0.0000, +0.0000] |
| PRIMARY | BUDGET_B | 26 | 0.3749 [0.3510, 0.4015] | 1.8182 | 0.1309 | 0.3302 | +0.0000 [+0.0000, +0.0000] |
| PRIMARY | BUDGET_C | 20 | 0.4102 [0.3562, 0.4462] | 1.7768 | 0.1696 | 0.2545 | +0.0000 [+0.0000, +0.0000] |
| PRIMARY | BUDGET_D | 40 | 0.4201 [0.3960, 0.4579] | 1.7691 | 0.1734 | 0.3217 | +0.0000 [+0.0000, +0.0000] |

---

## 5. Qualitative Information Budget Ordering Stability

Examining whether the relative hierarchy of information budgets ($A, B, C, D$) changes under alternate target weights:

| Seed | Target Name | Observed Ordering (Spearman) | Is Monotonic $D > C > B > A$? | $C > B$ (Hook > Text)? | $D > B$ (Hook Additive)? |
|:---:|:---|:---:|:---:|:---:|:---:|
| 42 | PRIMARY | D > C > A > B | False | True | True |
| 123 | PRIMARY | D > C > B > A | True | True | True |
| 456 | PRIMARY | D > C > B > A | True | True | True |
| 789 | PRIMARY | C > D > A > B | False | True | True |
| 1010 | PRIMARY | C > D > A > B | False | True | True |
| 42 | EQUAL_ALL | D > C > A > B | False | True | True |
| 123 | EQUAL_ALL | D > C > B > A | True | True | True |
| 456 | EQUAL_ALL | D > C > B > A | True | True | True |
| 789 | EQUAL_ALL | C > D > A > B | False | True | True |
| 1010 | EQUAL_ALL | C > D > A > B | False | True | True |
| 42 | ENGAGEMENT_ONLY | C > D > B > A | False | True | True |
| 123 | ENGAGEMENT_ONLY | D > C > B > A | True | True | True |
| 456 | ENGAGEMENT_ONLY | D > C > B > A | True | True | True |
| 789 | ENGAGEMENT_ONLY | D > C > B > A | True | True | True |
| 1010 | ENGAGEMENT_ONLY | C > D > B > A | False | True | True |

### Summary of Qualitative Stability:
- **Point-Estimate Ordering ($D > B$ and $C > B$):** In **15 out of 15 seed-target evaluations (100%)**, point estimates satisfy $D > B$ (multimodal hook additivity over text) and $C > B$ (standalone hooks over text). However, this point-estimate persistence cannot be called superiority, proof, significance, or hook validation: in the authoritative B02 benchmark, planned Holm-adjusted statistical contrasts failed to reach statistical significance. We state only that the tested point-estimate ordering persisted across these target definitions.
- **Strict Monotonic Progression ($D > C > B > A$):** Observed in exactly **7 out of 15 evaluations (46.7%)** (specifically Seeds 123 and 456 across all three targets, plus Seed 789 under `ENGAGEMENT_ONLY`). In the remaining 8 evaluations, strict monotonicity fails because Budget A exceeds Budget B in 8/15 evaluations (Seeds 42, 789, 1010) or Budget C point estimate exceeds Budget D in 6 evaluations (Seeds 789, 1010).
- **Conclusion on Ordering:** The tested point-estimate orderings ($D > B$ and $C > B$) persisted across all three hand-specified weighting schemes. However, this does not imply statistical significance or validate hook features causally.

---

## 6. Seed-Specific Creator-Cluster Bootstrap Inference for Target Differences

Paired creator-cluster bootstrap (1,000 resamples per seed clustered on `user_name`), evaluating the metric shift $\Delta \rho = \text{Spearman}_{\text{variant}} - \text{Spearman}_{\text{PRIMARY}}$ on identical split test rows:

| Seed | Target Variant | Budget | Observed $\Delta \rho$ | 95% Bootstrap CI | Bootstrap $p$-value | 95% CI Spans Zero? |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| 42 | EQUAL_ALL | BUDGET_A | -0.0035 | [-0.0090, +0.0016] | 0.2000 | True |
| 42 | ENGAGEMENT_ONLY | BUDGET_A | +0.0209 | [-0.0157, +0.0603] | 0.2640 | True |
| 42 | EQUAL_ALL | BUDGET_B | -0.0058 | [-0.0195, +0.0067] | 0.3660 | True |
| 42 | ENGAGEMENT_ONLY | BUDGET_B | +0.0379 | [-0.0105, +0.0823] | 0.1060 | True |
| 42 | EQUAL_ALL | BUDGET_C | -0.0019 | [-0.0100, +0.0058] | 0.6940 | True |
| 42 | ENGAGEMENT_ONLY | BUDGET_C | +0.0247 | [-0.0159, +0.0704] | 0.2060 | True |
| 42 | EQUAL_ALL | BUDGET_D | -0.0088 | [-0.0206, +0.0017] | 0.1080 | True |
| 42 | ENGAGEMENT_ONLY | BUDGET_D | +0.0082 | [-0.0457, +0.0567] | 0.6660 | True |
| 123 | EQUAL_ALL | BUDGET_A | -0.0033 | [-0.0079, +0.0015] | 0.1780 | True |
| 123 | ENGAGEMENT_ONLY | BUDGET_A | +0.0326 | [-0.0030, +0.0738] | 0.0760 | True |
| 123 | EQUAL_ALL | BUDGET_B | -0.0090 | [-0.0259, +0.0073] | 0.3360 | True |
| 123 | ENGAGEMENT_ONLY | BUDGET_B | +0.0271 | [-0.0312, +0.0831] | 0.3260 | True |
| 123 | EQUAL_ALL | BUDGET_C | -0.0026 | [-0.0094, +0.0046] | 0.4940 | True |
| 123 | ENGAGEMENT_ONLY | BUDGET_C | +0.0276 | [-0.0072, +0.0725] | 0.1460 | True |
| 123 | EQUAL_ALL | BUDGET_D | +0.0004 | [-0.0129, +0.0137] | 0.9380 | True |
| 123 | ENGAGEMENT_ONLY | BUDGET_D | +0.0171 | [-0.0384, +0.0779] | 0.5380 | True |
| 456 | EQUAL_ALL | BUDGET_A | -0.0026 | [-0.0081, +0.0019] | 0.3200 | True |
| 456 | ENGAGEMENT_ONLY | BUDGET_A | +0.0372 | [-0.0055, +0.0780] | 0.0880 | True |
| 456 | EQUAL_ALL | BUDGET_B | -0.0108 | [-0.0241, +0.0041] | 0.1360 | True |
| 456 | ENGAGEMENT_ONLY | BUDGET_B | +0.0291 | [-0.0298, +0.0876] | 0.3640 | True |
| 456 | EQUAL_ALL | BUDGET_C | -0.0042 | [-0.0119, +0.0039] | 0.3120 | True |
| 456 | ENGAGEMENT_ONLY | BUDGET_C | +0.0367 | [-0.0112, +0.0819] | 0.1040 | True |
| 456 | EQUAL_ALL | BUDGET_D | +0.0003 | [-0.0124, +0.0127] | 0.9500 | True |
| 456 | ENGAGEMENT_ONLY | BUDGET_D | +0.0075 | [-0.0476, +0.0626] | 0.7720 | True |
| 789 | EQUAL_ALL | BUDGET_A | -0.0024 | [-0.0079, +0.0031] | 0.4160 | True |
| 789 | ENGAGEMENT_ONLY | BUDGET_A | +0.0348 | [-0.0003, +0.0693] | 0.0520 | True |
| 789 | EQUAL_ALL | BUDGET_B | +0.0011 | [-0.0114, +0.0130] | 0.8280 | True |
| 789 | ENGAGEMENT_ONLY | BUDGET_B | +0.0585 | [+0.0066, +0.1059] | 0.0240 | False |
| 789 | EQUAL_ALL | BUDGET_C | -0.0033 | [-0.0124, +0.0066] | 0.4640 | True |
| 789 | ENGAGEMENT_ONLY | BUDGET_C | +0.0228 | [-0.0217, +0.0642] | 0.3320 | True |
| 789 | EQUAL_ALL | BUDGET_D | -0.0019 | [-0.0134, +0.0093] | 0.7880 | True |
| 789 | ENGAGEMENT_ONLY | BUDGET_D | +0.0298 | [-0.0294, +0.0765] | 0.2240 | True |
| 1010 | EQUAL_ALL | BUDGET_A | +0.0006 | [-0.0039, +0.0052] | 0.7480 | True |
| 1010 | ENGAGEMENT_ONLY | BUDGET_A | -0.0125 | [-0.0482, +0.0186] | 0.4700 | True |
| 1010 | EQUAL_ALL | BUDGET_B | +0.0037 | [-0.0057, +0.0144] | 0.4360 | True |
| 1010 | ENGAGEMENT_ONLY | BUDGET_B | +0.0092 | [-0.0462, +0.0595] | 0.7560 | True |
| 1010 | EQUAL_ALL | BUDGET_C | -0.0003 | [-0.0085, +0.0074] | 0.9280 | True |
| 1010 | ENGAGEMENT_ONLY | BUDGET_C | +0.0069 | [-0.0287, +0.0377] | 0.7340 | True |
| 1010 | EQUAL_ALL | BUDGET_D | +0.0057 | [-0.0060, +0.0174] | 0.3300 | True |
| 1010 | ENGAGEMENT_ONLY | BUDGET_D | +0.0017 | [-0.0481, +0.0449] | 0.9780 | True |

*\* Note: Bootstrap $p$-values denoted as '< 0.002*' represent instances where zero of 1,000 bootstrap resamples crossed zero; they are below the empirical Monte Carlo resolution of the two-sided procedure ($2 / 1{,}000 = 0.002$) and must not be interpreted as exact zero.*

### Inferential Observations:
1. **`EQUAL_ALL` vs `PRIMARY`:**
   - In 20 out of 20 seed-budget evaluations (100%), the 95% creator-cluster bootstrap confidence interval spans zero.
   - Point estimates of Spearman rank correlation differ by less than $\pm 0.011$ across all evaluations. Specifically, **14 out of 20 evaluations are small negative** (cross-seed mean $\Delta \rho$ ranges from -0.0042 to -0.0009 across budgets), confirming that `EQUAL_ALL` deltas versus `PRIMARY` are mostly small negative, not positive.
2. **`ENGAGEMENT_ONLY` vs `PRIMARY`:**
   - In 19 out of 20 evaluations (95%), the 95% creator-cluster bootstrap confidence interval spans zero.
   - In 1 evaluation (Seed 789, Budget B), the bootstrap CI is strictly positive ($[+0.0066, +0.1059]$).
   - Point estimates of Spearman rank correlation show a slight positive shift across budgets (cross-seed mean $\Delta \rho$: $+0.0226$ for A, $+0.0324$ for B, $+0.0237$ for C, $+0.0129$ for D). These higher correlations do not select a "better" target and do not validate the construct.

---

## 7. Critical Methodological Distinctions & Limitations

1. **Target-Construct Sensitivity vs. Construct Optimization:**
   - This experiment tests sensitivity to hand-specified weights; it does **not optimize weights** (e.g. via regression, PCA, factor analysis, or grid search) to maximize test set performance.
   - Choosing a "winner" based on performance would be circular and invalid; higher correlation under `ENGAGEMENT_ONLY` does not justify adopting it as a superior construct.
2. **Weight Sensitivity Does Not Establish Construct Validity:**
   - Demonstrating that qualitative point-estimate orderings persist across $(1,3,5,7,4)$, $(1,1,1,1,1)$, and $(0,1,1,1,1)$ establishes **numerical and ordering robustness to weighting choices**.
   - It **does not prove construct validity**; none of these three targets are proven to measure intrinsic "virality," content quality, or platform recommendation policy. All three remain retrospective engagement-velocity proxies normalized by scrape age.
3. **No Cross-Seed Inferential Pooling:**
   - As emphasized throughout, repeated GroupShuffleSplit partitions share creators and data points. Cross-seed means and min/max ranges are strictly descriptive summaries, not inferential intervals. Seed-specific bootstrap CIs are valid only conditional on that specific split.
4. **Age Collinearity Preserved:**
   - All three variants divide by $\max(\text{age\_hrs}, 1)$ in accordance with the audited target formula. Therefore, all three targets remain subject to the structural post-time/age collinearity identified in Stage A/C.
5. **CatBoost Specificity:**
   - As preregistered in the task directive, evaluations were conducted using the accepted benchmark CatBoost regressor. Ridge and Random Forest models were excluded to bound computational overhead and avoid multiplicity.

---

## 8. Artifacts Created & Reproducibility Summary

1. `paper_upgrade/benchmark_scripts/task_b06_target_sensitivity.py` (Complete execution script)
2. `paper_upgrade/artifacts/B06_TARGET_RESULTS.csv` (Detailed evaluation metrics and deltas for all 60 runs)
3. `paper_upgrade/artifacts/B06_TARGET_ROW_PREDICTIONS.csv` (Row-level predictions for all test rows across seeds, targets, and budgets)
4. `paper_upgrade/artifacts/B06_TARGET_REPORT.md` (This comprehensive scientific report)
5. `paper_upgrade/artifacts/task_b06_target.log` (Execution log with timestamps)

---

## 9. Submission to Codex for Independent Review

The evidence base for TASK_B06 is submitted to Codex for scientific review. No manuscript edits have been made.