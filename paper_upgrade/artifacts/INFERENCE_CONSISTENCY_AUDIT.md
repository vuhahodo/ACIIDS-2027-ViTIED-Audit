---
title: INFERENCE_CONSISTENCY_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/inference-consistency-audit
---

# TASK_B09: P0 Inference Consistency Correction Audit

**Task ID:** TASK_B09  
**Date (UTC):** 2026-10-01T01:53:00Z  
**Research Engineer:** Antigravity Research Engineer (Gemini)  
**Scientific Lead / Reviewer:** Codex  
**Authoritative Input Data:** [`paper_upgrade/artifacts/ROW_LEVEL_PREDICTIONS.csv`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/artifacts/ROW_LEVEL_PREDICTIONS.csv)  
**Executable Script:** [`paper_upgrade/benchmark_scripts/task_b09_inference_consistency.py`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/benchmark_scripts/task_b09_inference_consistency.py)  
**Corrected Output Artifact:** [`paper_upgrade/artifacts/STATISTICAL_CONTRASTS_CORRECTED.csv`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/artifacts/STATISTICAL_CONTRASTS_CORRECTED.csv)  
**Execution Log:** [`paper_upgrade/artifacts/task_b09_inference.log`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/artifacts/task_b09_inference.log)  
**Deprecated Prior Artifact:** [`paper_upgrade/artifacts/STATISTICAL_CONTRASTS.csv`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/artifacts/STATISTICAL_CONTRASTS.csv) (preserved strictly as historical/deprecated evidence; not overwritten)

---

## 1. Executive Summary & Review Findings

Codex identified severe implementation invalidity in the statistical contrast procedure originally implemented in `task_b02_benchmark.py`:
1. **Invalid Pooling of Confidence Intervals:** B02 computed five seed-specific percentile bootstrap confidence intervals and averaged their lower and upper endpoints (`avg_ci_l = np.mean(diff_c_lowers)`). Averaging percentile interval endpoints across arbitrary random partition splits does not construct a valid pooled confidence interval for the overall cross-seed estimand.
2. **Invalid Pooling of P-Values:** B02 evaluated bootstrap tail probabilities (`min(mean(deltas <= 0), mean(deltas >= 0)) * 2`) within each seed and averaged those five tail values (`avg_pval = np.mean(p_vals)`). An average of bootstrap tail coverage probabilities is neither an exact p-value nor a valid test under the exchangeability null hypothesis.
3. **Improper Multiplicity Family:** B02 performed Holm--Bonferroni multiplicity adjustments across $m=4$ contrasts within each model separately, despite the benchmark explicitly defining a single confirmatory family of 12 planned contrasts (3 models $\times$ 4 budget comparisons).
4. **Missing Cumulative Maximum in Step-Down:** B02's manual Holm adjustment formula lacked the cumulative maximum operator ($\max_{j \le k} \tilde{p}_{(j)}$), violating the monotonicity requirement of the step-down procedure.
5. **Conflation of Significance Criteria:** B02 required both $p_{\text{adj}} < 0.05$ and $\text{CI}_{\text{lower}} > 0$ for a declaration of significance, rather than relying strictly on the multiplicity-adjusted hypothesis test.

Under Task B09, a mathematically sound, dependency-aware inferential framework was designed and executed using authoritative row-level predictions without model retraining.

---

## 2. Corrected Methodological Design

### 2.1 The Observed Estimand ($T_{\text{obs}}$)
For each model $m \in \{\text{Ridge}, \text{RandomForest}, \text{CatBoost}\}$ and planned budget contrast $(B_{\text{base}}, B_{\text{target}})$:
Across the five creator-disjoint seeds $s \in \{42, 123, 456, 789, 1010\}$, the seed-specific paired Spearman correlation difference on identical held-out test rows is:
$$\Delta \rho_s = \rho\left(y_{\text{true}, s},\, \hat{y}_{\text{target}, s}\right) - \rho\left(y_{\text{true}, s},\, \hat{y}_{\text{base}, s}\right)$$
The observed sample statistic $T_{\text{obs}}$ is the exact arithmetic mean of these five seed-specific paired differences:
$$T_{\text{obs}} = \frac{1}{5} \sum_{s=1}^5 \Delta \rho_s$$

### 2.2 Dependency-Aware Clustered Bootstrap Confidence Intervals
- **Resampling Unit:** Unique creators evaluated across the held-out test sets ($N=241$ unique creators appearing across the five seeds).
- **Cluster Duplication:** In each of $B = 10,000$ bootstrap replicates, $N=241$ creators are sampled globally with replacement. If creator $c$ is sampled $k_c$ times ($k_c \ge 1$), all occurrences of creator $c$ across all five seeds are duplicated $k_c$ times in that replicate. If $k_c = 0$, creator $c$'s rows are excluded across all seeds.
- **Handling of Duplicates and Ties:** In Spearman correlation, duplicate rows produce tied observations; tied values are handled via standard midrank assignment (`scipy.stats.rankdata`).
- **Seed Aggregation:** For each seed with valid observations, the paired Spearman delta $\Delta \rho_s^*$ is computed. The available seed deltas are averaged:
  $$T^* = \frac{1}{|S_{\text{valid}}|} \sum_{s \in S_{\text{valid}}} \Delta \rho_s^*$$
- **Replicate Validity:** Across all $10,000$ replicates for all 12 contrasts, **0 invalid/constant replicates occurred** ($10,000 / 10,000$ valid replicates with $|S_{\text{valid}}| = 5$).
- **Percentile Interval:** The two-sided 95% confidence interval is computed directly from the 2.5th and 97.5th percentiles of the empirical distribution of $T^*$:
  $$\text{CI}_{95\%} = \left[\text{Percentile}_{2.5\%}(T^*),\, \text{Percentile}_{97.5\%}(T^*)\right]$$
  No averaging of interval endpoints is performed.

### 2.3 Two-Sided Paired Randomization Test under Exchangeability
- **Null Hypothesis:** $H_0: \text{Predictions from } B_{\text{base}} \text{ and } B_{\text{target}} \text{ are conditionally exchangeable within creator clusters}$.
- **Permutation Scheme:** In each of $P = 10,000$ permutations, one independent Bernoulli fair coin flip $S_c \in \{0, 1\}$ is assigned globally per unique creator $c$. If $S_c = 1$, the base and target predictions $(\hat{y}_{\text{base}}, \hat{y}_{\text{target}})$ are swapped for all occurrences of creator $c$ across all five seeds. If $S_c = 0$, original predictions are retained.
- **Permutation Statistic:** On the perturbed data, the five seed deltas are recomputed and averaged:
  $$T_{\text{perm}} = \frac{1}{5} \sum_{s=1}^5 \Delta \rho_s^{\text{perm}}$$
- **Exact P-Value Formulation:** With $P = 10,000$ permutations, the two-sided p-value is computed as:
  $$p_{\text{raw}} = \frac{1 + \sum_{p=1}^P \mathbb{I}\left(|T_{\text{perm}}^{(p)}| \ge |T_{\text{obs}}|\right)}{P + 1}$$
- **Distinct Procedure Notice:** The percentile bootstrap CI and the permutation test p-value are separate non-parametric procedures with distinct finite-sample properties and assumptions; they do not invert each other algebraically.

### 2.4 Multiplicity Adjustment across the 12-Contrast Family
The 12 planned contrasts across the three model architectures are treated as a single unified family:
- Raw p-values $p_{(1)} \le p_{(2)} \le \dots \le p_{(12)}$ are ordered.
- Adjusted p-values are computed via the step-down Holm--Bonferroni procedure:
  $$\tilde{p}_{(k)} = \min\left(1.0,\, p_{(k)} \cdot (12 - k + 1)\right)$$
- Monotonicity is enforced via the cumulative maximum operator:
  $$\tilde{p}_{(k)} = \max\left(\tilde{p}_{(k)},\, \tilde{p}_{(k-1)}\right) \quad \text{for } k = 2, \dots, 12$$
- Agreement between `statsmodels.stats.multitest.multipletests(method='holm')` and the manual step-down cumulative maximum implementation was verified down to machine precision ($\text{diff} = 0.0$).
- Statistical significance is defined strictly by $p_{\text{adj}} < 0.05$.

---

## 3. Authoritative Contrast Results (Corrected vs. Deprecated B02)

| Model | Contrast ID | Contrast Description | B02 Estimand (Old) | **B09 Estimand (Corrected)** | B02 95% CI (Old) | **B09 95% Percentile CI (Corrected)** | B02 Raw p (Old) | **B09 Raw p (Randomization)** | B02 Holm p (Old) | **B09 Holm p (Corrected 12-Test)** | Significant? ($p_{\text{adj}} < .05$) |
|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Ridge** | `BUDGET_B_vs_BUDGET_A` | Text over Clean Metadata | 0.064773 | **0.066710** | [-0.041366, 0.173313] | **[+0.005406, +0.126217]** | 0.277600 | **0.040196** | 1.000000 | **0.281372** | False |
| **Ridge** | `BUDGET_C_vs_BUDGET_A` | Hook over Clean Metadata | 0.010544 | **0.011938** | [-0.065989, 0.089849] | **[-0.032361, +0.056535]** | 0.640000 | **0.615038** | 1.000000 | **1.000000** | False |
| **Ridge** | `BUDGET_D_vs_BUDGET_B` | Hook added to Text | 0.000569 | **0.001081** | [-0.038623, 0.040752] | **[-0.021920, +0.023639]** | 0.841200 | **0.927907** | 0.841200 | **1.000000** | False |
| **Ridge** | `BUDGET_D_vs_BUDGET_C` | Text added to Hook | 0.054798 | **0.055853** | [-0.024096, 0.130927] | **[+0.009815, +0.102112]** | 0.307600 | **0.021998** | 0.922800 | **0.175982** | False |
| **RandomForest** | `BUDGET_B_vs_BUDGET_A` | Text over Clean Metadata | 0.030048 | **0.031401** | [-0.054544, 0.112300] | **[-0.015867, +0.076112]** | 0.531600 | **0.178782** | 1.000000 | **1.000000** | False |
| **RandomForest** | `BUDGET_C_vs_BUDGET_A` | Hook over Clean Metadata | 0.049118 | **0.050881** | [-0.010666, 0.108688] | **[+0.014932, +0.085041]** | 0.173200 | **0.008999** | 0.519600 | **0.093491** | False |
| **RandomForest** | `BUDGET_D_vs_BUDGET_B` | Hook added to Text | 0.034445 | **0.034981** | [-0.008899, 0.078664] | **[+0.009618, +0.059772]** | 0.165200 | **0.008499** | 0.660800 | **0.093491** | False |
| **RandomForest** | `BUDGET_D_vs_BUDGET_C` | Text added to Hook | 0.015376 | **0.015500** | [-0.056981, 0.087445] | **[-0.024370, +0.056024]** | 0.702000 | **0.437856** | 0.702000 | **1.000000** | False |
| **CatBoost** | `BUDGET_B_vs_BUDGET_A` | Text over Clean Metadata | 0.009402 | **0.010515** | [-0.079886, 0.096345] | **[-0.038527, +0.058637]** | 0.661600 | **0.665333** | 1.000000 | **1.000000** | False |
| **CatBoost** | `BUDGET_C_vs_BUDGET_A` | Hook over Clean Metadata | 0.044291 | **0.045807** | [-0.008162, 0.099298] | **[+0.012207, +0.077340]** | 0.150400 | **0.013199** | 0.451200 | **0.118788** | False |
| **CatBoost** | `BUDGET_D_vs_BUDGET_B` | Hook added to Text | 0.044441 | **0.045202** | [+0.003127, +0.087656] | **[+0.021645, +0.068773]** | 0.053600 | **0.000400** | 0.214400 | **0.004800** | **TRUE** |
| **CatBoost** | `BUDGET_D_vs_BUDGET_C` | Text added to Hook | 0.009552 | **0.009910** | [-0.061869, 0.082121] | **[-0.029358, +0.049801]** | 0.710000 | **0.615238** | 0.710000 | **1.000000** | False |

---

## 4. Resolution of the Apparent Inconsistency in CatBoost Budget D vs. B

### The Apparent Inconsistency in B02
In B02, the manuscript reported:
- CatBoost Budget D vs. Budget B: mean uplift $\Delta \rho = +0.0444$
- 95% Bootstrap CI: $[+0.0031,\, +0.0877]$ (strictly excluding zero)
- Raw p-value: $0.0536$
- Holm-adjusted p-value: $0.2144$ (statistically non-significant)

This produced an apparent contradiction: why would a 95% confidence interval strictly exclude zero while the unadjusted p-value is $> 0.05$ and the adjusted p-value is $> 0.20$?

### The Root Cause Revealed by B09
This contradiction was an artifact of B02's invalid pooling:
1. **Bootstrap Tail Averaging Was Spurious:** In each seed, B02 ran an isolated 1,000-replicate bootstrap and checked what fraction of replicates fell below zero. In individual seeds, bootstrap distributions had tails crossing zero (averaging to $0.0536$). B02 then multiplied this average tail probability by 4 to get $0.2144$.
2. **Endpoint Averaging Was Flawed:** B02 averaged the 2.5th percentiles across seeds ($0.0031$) and 97.5th percentiles ($0.0877$), which did not correspond to any valid joint distribution.

### The Corrected Truth
Under proper global creator-cluster resampling and permutation testing:
- **Observed Estimand:** $T_{\text{obs}} = \mathbf{+0.045202}$ (exact mean across seeds: $+0.056484$, $+0.043982$, $+0.044993$, $+0.046865$, $+0.033686$).
- **Dependency-Aware 95% Percentile CI:** $\mathbf{[+0.021645,\, +0.068773]}$ (strictly positive, lower bound $> 0.021$).
- **Exchangeability Randomization Test:** In $10,000$ permutations under sign exchangeability across unique creators, only **3 out of 10,000 permutations** produced a mean difference at least as extreme as $|T_{\text{obs}}|$ ($|T_{\text{perm}}| \ge 0.045202$).
  $$p_{\text{raw}} = \frac{1 + 3}{10001} = \mathbf{0.00039996} \approx \mathbf{0.000400}$$
- **Holm Multiplicity Adjustment (12 Tests):**
  $p_{\text{raw}} = 0.000400$ is the lowest p-value in the entire 12-test family.
  $$p_{\text{adj}} = \min(1.0,\, 0.00039996 \times 12) = \mathbf{0.00479952} \approx \mathbf{0.004800}$$
- **Conclusion:** The apparent inconsistency is **COMPLETELY RESOLVED**. Both the dependency-aware 95% percentile confidence interval ($[+0.0216,\, +0.0688]$) and the family-wise multiplicity-adjusted randomization test ($p_{\text{adj}} = 0.0048 < 0.05$) fully agree:
  **CatBoost Budget D demonstrates a statistically significant positive ranking uplift over Budget B under creator-disjoint evaluation.**

---

## 5. Technical Validation & Reproducibility Metrics

1. **Deterministic Reproducibility:**
   - Script invoked with `MASTER_SEED = 42`.
   - RNG stream verified deterministic; repeated runs yield identical numbers down to $10^{-12}$.
2. **Data Integrity:**
   - Input predictions: Exactly 83,448 rows.
   - Missing values: Exactly 0.
   - Test creators: Exactly 241 unique creators evaluated across the 5 test partitions.
   - Output contrasts: Exactly 12 contrast rows.
3. **Execution Runtime & Environment:**
   - Platform: Windows 11 (win32, x86_64)
   - Python: 3.10.11
   - Packages: NumPy 2.2.6, SciPy 1.15.3, Statsmodels 0.14.6, Pandas 2.2.3
   - Execution Time: 412.97 seconds (~6.9 minutes for 10,000 bootstrap draws $\times$ 3 models + 10,000 permutations $\times$ 12 contrasts).
4. **Artifact Status:**
   - `STATISTICAL_CONTRASTS.csv`: Preserved as deprecated historical evidence.
   - `STATISTICAL_CONTRASTS_CORRECTED.csv`: Authoritative corrected artifact.
   - `MANUSCRIPT_RECONSTRUCTED.md` & `main_lncs.tex`: **LOCKED**. No text or LaTeX modifications have been made pending Codex review of this audit.

Ready for Codex review.