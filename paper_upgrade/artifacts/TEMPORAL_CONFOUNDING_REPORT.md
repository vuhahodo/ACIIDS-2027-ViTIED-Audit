---
title: TEMPORAL_CONFOUNDING_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/temporal-confounding-report
---

# Chronological Confounding and Target-Age Feasibility Report (TASK_C0-ORCH)

**Audit Execution Timestamp (UTC):** `2026-09-30T05:25:51.473948+00:00`  
**Authoritative Cohort:** 7,046 videos  
**Scope:** Rigorous quantification of posting time, target age ($T_{exist}$), and engagement velocity target confounding.

---

## 1. Executive Summary: The Structural Confounding Mechanism

In a single-scrape social media observational dataset (collected during June/July 2025), **posting timestamp and video age at scrape time are virtually perfectly collinear**:

- **Spearman(post_timestamp, age_at_scrape):** `-0.9933` ($p < 10^{-300}$)
- **Pearson(post_timestamp, age_at_scrape):** `-0.9998` ($p < 10^{-300}$)

Because the canonical target is defined as an hourly velocity normalized by observed age:

$$\text{target} = \log\left(1 + \frac{\text{Weighted Interactions}}{\max(T_{exist}, 1.0)}\right)$$

any chronological split where the model is trained on earlier videos ($t < T_{cut}$) and tested on later videos ($t \ge T_{cut}$) **induces a severe and systematic observation-age shift**:
1. Test videos have systematically smaller elapsed ages $T_{exist}$ at scrape time (days vs months in training).
2. Because the target is age-normalized, target distributions and model errors are not identifiable as temporal drift independently of unequal post-scrape maturation.
3. Differences in predictive error reflect an unresolvable mixture of genuine temporal dynamics and artifactual differences in engagement saturation across video lifecycles.

---

## 2. Target and Age Distribution Shifts Across Candidate Cutoffs

Target values were recomputed using the frozen TASK_A04 formula (train-only share median imputation and train-only 99th percentile winsor cap applied to test):

| Distribution Parameter | Candidate 1 (`JUN01`) | Candidate 2 (`JUN10`) | Candidate 3 (`JUN15`) |
|---|:---:|:---:|:---:|
| **Age Shift: Train Median [Mean]** | 1491.2h [2632.0h] | 1152.1h [2190.1h] | 961.8h [1943.6h] |
| **Age Shift: Test Median [Mean]** | **225.8h** [258.9h] | **176.3h** [196.9h] | **150.9h** [162.7h] |
| **Age Shift KS Statistic ($p$-val)** | **0.9893** ($p < 10^{-300}$) | **0.9783** ($p < 10^{-300}$) | **0.9703** ($p < 10^{-300}$) |
| **Target: Train Median [IQR]** | 3.9852 [3.4868] | 4.2774 [3.3715] | 4.4187 [3.3137] |
| **Target: Test Median [IQR]** | **4.1468** [3.7603] | **3.5672** [3.5403] | **3.2123** [3.2301] |
| **Target Shift KS Statistic ($p$-val)** | **0.1547** ($p=8.12e-25$) | **0.1106** ($p=5.03e-09$) | **0.1924** ($p=7.71e-18$) |

> [!WARNING]
> **Severe Downward Truncation of Test Lifetime:**
> - In `CUTOFF_JUN01`, median video age drops from **1491.2 hours** in train to **225.8 hours** in test.
> - In `CUTOFF_JUN15`, median video age in test is merely **150.9 hours** (less than 6 days old at scrape time).
> - As a direct consequence, the velocity target median shifts from **3.9852** to **4.1468** in `JUN01`, and from **4.4187** to **3.2123** in `JUN15` ($KS=0.1924$).

---

## 3. Empirical Correlation Structure (Spearman Rank Contrasts)

| Correlation Metric | Candidate 1 (`JUN01`) | Candidate 2 (`JUN10`) | Candidate 3 (`JUN15`) |
|---|:---:|:---:|:---:|
| **Spearman(post_time, age) [Train]** | -0.9969 | -0.9960 | -0.9956 |
| **Spearman(post_time, age) [Test]** | -0.9258 | -0.8439 | -0.7283 |
| **Spearman(age, target) [Train]** | -0.5054 | -0.4675 | -0.4382 |
| **Spearman(age, target) [Test]** | 0.0693 | 0.1271 | 0.1451 |
| **Spearman(post_time, target) [Train]** | 0.5190 | 0.4778 | 0.4491 |
| **Spearman(post_time, target) [Test]** | 0.0420 | 0.0179 | 0.0284 |

---

## 4. Scientific Feasibility and Identification Assessment

1. **Statistical Support Feasibility:**
   - **FEASIBLE with `CUTOFF_JUN01`**: A chronological unseen-creator evaluation is statistically well-supported if and only if an early calendar cutoff (`2025-06-01`) is adopted. This preserves 92 unseen creators ($N=1,820$ test videos) with low creator concentration.
2. **Identification & Causal Confounding Limitation:**
   - Any chronological stress test in this dataset is **intrinsically confounded with post-scrape observation window length**.
   - Because early videos were observed for months while late videos were observed for only days, differences in model error reflect both (a) genuine temporal drift in viral dynamics and (b) artifactual differences in engagement saturation across video lifecycles.
   - Therefore, any chronological test must be reported strictly as an **exploratory stress test under unequal observation windows**, not as clean evidence of causal forecasting.