---
title: TEMPORAL_SUPPORT_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/temporal-support-report
---

# Chronological Support and Feasibility Audit Report (TASK_C0-ORCH)

**Audit Execution Timestamp (UTC):** `2026-09-30T05:25:51.473948+00:00`  
**Authoritative Cohort Size:** 7,046 videos (5,636 training + 1,410 streaming) across 358 unique creators  
**Scientific Objective:** Determine whether a chronological unseen-creator stress test is statistically feasible without training predictive models.

---

## 1. Candidate Calendar Cutoffs & Partitioning Feasibility

Three prespecified candidate cutoffs were evaluated based strictly on calendar boundaries (prior to any model evaluation):

| Metric / Dimension | Candidate 1: `CUTOFF_JUN01` (2025-06-01) | Candidate 2: `CUTOFF_JUN10` (2025-06-10) | Candidate 3: `CUTOFF_JUN15` (2025-06-15) |
|---|:---:|:---:|:---:|
| **Calendar Boundary** | June 1, 2025 (Month start) | June 10, 2025 (10-Day mark) | June 15, 2025 (Mid-month) |
| **Training Videos ($t < T_{cut}$)** | **3,249** (46.1%) | **4,132** (58.6%) | **4,793** (68.0%) |
| **Training Creators** | 266 creators | 305 creators | 325 creators |
| **Test Videos (Unseen Creators)** | **1,820** (25.8%) | **999** (14.2%) | **603** (8.6%) |
| **Eligible Test Creators** | **92** unseen creators | **53** unseen creators | **33** unseen creators |
| **Dropped Later Videos (Seen Creators)** | 1,977 videos | 1,915 videos | 1,650 videos |
| **Creator Overlap in Test** | **0 (Strictly 0.0%)** | **0 (Strictly 0.0%)** | **0 (Strictly 0.0%)** |
| **Total Retained Cohort** | 5,069 (71.94%) | 5,131 (72.82%) | 5,396 (76.58%) |

> [!IMPORTANT]
> **Creator Attrition vs Cutoff Delay:**
> Because creators active in the platform repeatedly upload content, advancing the chronological cutoff sharply depletes the pool of **strictly unseen** creators in the subsequent test window:
> - On **June 1**, 92 creators have never posted before that date, yielding 1,820 test videos.
> - By **June 10**, only 53 unseen creators remain (999 test videos).
> - By **June 15**, only 33 unseen creators remain (603 test videos).
> - For reference, pushing to June 20 (80% chronological quantile) leaves merely 9 unseen creators (152 videos), causing catastrophic creator concentration (top-5 share = 73%).

---

## 2. Test Creator Concentration and Sample Representation

| Concentration Metric | Candidate 1 (`JUN01`) | Candidate 2 (`JUN10`) | Candidate 3 (`JUN15`) |
|---|:---:|:---:|:---:|
| **Videos per Creator (Mean)** | 19.78 | 18.85 | 18.27 |
| **Videos per Creator (Median [IQR])** | 21.0 [5.0] | 20.0 [5.0] | 20.0 [4.0] |
| **Range [Min - Max]** | [1 - 28] | [1 - 25] | [1 - 25] |
| **Top-1 Creator Share** | 1.54% | 2.5% | 4.15% |
| **Top-3 Creator Share** | 4.29% | 7.41% | 12.11% |
| **Top-5 Creator Share** | **7.03%** | **12.21%** | **20.07%** |
| **Creator Gini Index** | 0.1231 | 0.1422 | 0.1617 |

---

## 3. Train-Only Vocabulary and Out-of-Vocabulary (OOV) Diagnostics

All vocabulary sets and text tokenizers were fitted **strictly on training partition data**; zero test lexical representations were leaked into the vocabulary:

| Lexical Metric | Candidate 1 (`JUN01`) | Candidate 2 (`JUN10`) | Candidate 3 (`JUN15`) |
|---|:---:|:---:|:---:|
| **Train Vocabulary Size** | 10,724 types | 12,357 types | 13,536 types |
| **Token-Level OOV Rate** | **28.03%** | **25.56%** | **24.55%** |
| **Type-Level OOV Rate** | **57.04%** | **48.1%** | **42.74%** |
| **Documents with >= 1 OOV Token** | 90.22% | 89.99% | 84.58% |
| **Documents with Heavy OOV (>= 50%)** | 11.92% | 10.01% | 9.95% |

---

## 4. Feature Coverage, Missingness, and Topic Stability

| Distribution / Feature Metric | Candidate 1 (`JUN01`) | Candidate 2 (`JUN10`) | Candidate 3 (`JUN15`) |
|---|:---:|:---:|:---:|
| **Topic Distribution TVD (Shift)** | **0.4523** | **0.4023** | **0.3541** |
| **Train Weekend Posting %** | 25.76% | 27.47% | 26.46% |
| **Test Weekend Posting %** | 25.0% | 23.12% | 22.89% |
| **Train Empty Caption %** | 3.76% | 4.02% | 4.19% |
| **Test Empty Caption %** | 11.32% | 15.52% | 21.23% |
| **Train Empty Hashtag %** | 2.68% | 2.49% | 2.25% |
| **Test Empty Hashtag %** | 3.08% | 4.0% | 5.8% |
| **Hook Missingness (Train / Test)** | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |

---

## 5. Feasibility Verdict & Recommended Cutoff from Support Alone

1. **Primary Recommended Cutoff:** **`CUTOFF_JUN01` (2025-06-01 00:00:00+07:00)**
   - Provides substantial statistical sample size in the test set ($N=1,820$ videos) across **92 unseen creators**.
   - Exhibits minimal creator concentration (top-5 creators account for only 7.03%; Gini = 0.1231).
   - Balances train and test support while preserving 71.94% of total cohort volume without creator leakage.
2. **Sensitivity Cutoff:** **`CUTOFF_JUN10` (2025-06-10 00:00:00+07:00)**
   - Provides an intermediate validation check ($N=999$ test videos across 53 unseen creators; top-5 share = 12.21%).
3. **Borderline / Discouraged Cutoffs (>= June 15):**
   - Cutoff June 15 reduces unseen creators to 33. Later cutoffs (e.g., June 20) suffer from catastrophic creator depletion (9 creators) and excessive concentration (73% in 5 creators), violating minimum support requirements.