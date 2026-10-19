---
title: STAGE_C_FEASIBILITY_DECISION
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/stage-c-feasibility-decision
---

# Stage C Chronological Feasibility Decision (TASK_C0-ORCH)

**Audit Execution Timestamp (UTC):** `2026-09-30T05:25:51.473948+00:00`  
**Task ID:** `TASK_C0-ORCH`  
**Repository Root:** `d:/HocTap/NCKH_2026/RIVF`  
**Authoritative Cohort:** 7,046 videos across 358 unique creators  

---

## 1. Formal Feasibility Verdict

### **Verdict: NOT_FEASIBLE for Clean Chronological Forecasting**

Stage C chronological predictive benchmarking is officially classified as **`NOT_FEASIBLE`** as a clean forecasting or temporal-drift evaluation. No predictive model on this single-scrape dataset can establish causal out-of-time generalizability or chronological robustness.

---

## 2. Definitive Scientific Findings and Invariants

### A. Near-Perfect Collinearity Between Posting Date and Observation Age
- **Spearman Rank Correlation:** `-0.9933` ($p < 10^{-300}$)
- **Pearson Correlation:** `-0.9998` ($p < 10^{-300}$)
In a single-scrape collection protocol (conducted in late June/July 2025), a video's calendar posting date is mathematically collinear with its elapsed lifetime at scrape time ($T_{exist} = T_{scrape} - T_{post}$).

### B. Inseparable Confounding with Observation Window Length
- The canonical target is hourly engagement velocity: $\text{target} = \log(1 + \text{Weighted Interactions} / \max(T_{exist}, 1.0))$.
- Pre-cutoff training videos enjoyed months to accumulate views, likes, comments, and shares (median age ~1,000–1,500 hours).
- Post-cutoff test videos had merely days to accumulate interactions (median age drops to **225.8 hours** in `JUN01` and **150.9 hours** in `JUN15`).
- Because observation windows are fundamentally unequal, differences in prediction error reflect an unidentifiable mixture of genuine temporal shift and incomplete engagement saturation across video lifecycles.

### C. Support-Driven Candidate Trade-Offs (Strictly Zero Creator Overlap)
| Candidate Cutoff | Train Volume | Test Volume (Unseen Creators) | Top-5 Creator Share | Creator Gini | Classification & Status |
|---|:---:|:---:|:---:|:---:|---|
| **`CUTOFF_JUN01` (2025-06-01)** | 3,249 vids (266 cr) | **1,820 vids (92 cr)** | **7.03%** | 0.1231 | **Retained as Primary Descriptive Support Partition** |
| **`CUTOFF_JUN10` (2025-06-10)** | 4,132 vids (305 cr) | **999 vids (53 cr)** | **12.21%** | 0.1422 | **Retained as Secondary Sensitivity Partition** |
| **`CUTOFF_JUN15` (2025-06-15)** | 4,793 vids (325 cr) | 603 vids (33 cr) | 20.07% | 0.1617 | **Borderline Only (Discouraged; Creator Attrition)** |

---

## 3. Operational Governance & Constraints for Subsequent Tasks

1. **No Clean Forecasting Claims:**
   - Authors and automated pipelines are forbidden from describing any chronological evaluation on this data as evidence of 'temporal generalization' or 'real-world predictive forecasting'.
2. **Permissible Descriptive / Stress-Test Reporting:**
   - If temporal splits are reported in the manuscript, they must be explicitly designated as **exploratory stress tests under unequal observation windows**.
   - The primary research claims must rest entirely on the sound, creator-disjoint cross-validation protocol established in Stage A/B.
3. **Prerequisite for Future Chronological Benchmarks:**
   - Any future confirmatory temporal benchmark requires prospective data collection with fixed post-publication evaluation horizons (e.g., exactly 24h, 48h, or 7 days post-posting) rather than scrape-time snapshots.