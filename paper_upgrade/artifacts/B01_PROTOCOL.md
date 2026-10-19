---
title: B01_PROTOCOL
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/b01-protocol
---

# Confirmatory Benchmark Protocol & Manifest Specification (TASK_B01)

**Timestamp (UTC):** `2026-09-30T02:59:55.150124+00:00`  
**Cohort Universe:** `N = 7,046` verified unique videos across 358 creators.

---

## 1. Split Architecture & Creator-Disjoint Validation

5 independent `GroupShuffleSplit` configurations (80% train creators / 20% test creators) with 0% creator overlap:


| Split Seed | Train Videos | Test Videos | Train Creators | Test Creators | Creator Overlap | Caption Collisions | Hashtag Collisions | Music ID Collisions |
|:---:|---:|---:|---:|---:|:---:|---:|---:|---:|
| **42** | 5,711 | 1,335 | 286 | 72 | **0%** | 8 | 63 | 187 |
| **123** | 5,605 | 1,441 | 286 | 72 | **0%** | 6 | 74 | 165 |
| **456** | 5,671 | 1,375 | 286 | 72 | **0%** | 7 | 66 | 182 |
| **789** | 5,591 | 1,455 | 286 | 72 | **0%** | 8 | 79 | 202 |
| **1010** | 5,698 | 1,348 | 286 | 72 | **0%** | 9 | 61 | 185 |


## 2. Feature Budget Governance

| Budget ID | Total Features | Constituent Groups | Fold-Local Transformers Required | Leakage Safe |
|---|---:|---|:---:|:---:|
| **BUDGET_A** | 6 | Clean Publication Metadata & Temporal Cyclical | None | ✅ YES |
| **BUDGET_B** | 26 | Budget A + 10 Caption SVD + 10 Hashtag SVD | TF-IDF + TruncatedSVD fit on train only | ✅ YES |
| **BUDGET_C** | 20 | Budget A + 14 Multimodal Hook Descriptors | Pure rule-based extractor (no fitting) | ✅ YES |
| **BUDGET_D** | 40 | Budget A + 20 Text SVD + 14 Hook Descriptors | TF-IDF + TruncatedSVD fit on train only | ✅ YES |


## 3. Strict Preprocessing Rules for Benchmark (TASK_B02)

1. **Fold-Local Text Transformation:** `TfidfVectorizer(max_features=500, min_df=3)` and `TruncatedSVD(n_components=10)` MUST be fitted strictly on the training fold of each seed/fold and used to transform the test fold. NEVER fit globally.

2. **Fold-Local Target Winsorization:** The canonical target engagement velocity uses $q_{99}$ clipping fitted exclusively on the training fold.

3. **Identical Splits across All Models:** All models (Ridge, Random Forest, CatBoost) and all budgets (A, B, C, D) MUST execute on the exact identical row index splits recorded in `SPLIT_MANIFEST.csv`.

4. **Row-Level Prediction Archiving:** Every test prediction must be archived with row ID, creator ID, seed, budget, model, true target, and predicted value.

5. **Forbidden Features:** No creator identity, follower count, total likes, video count, scrape-time `music_nused`, `music_originality`, target age, or raw interaction counts may enter any feature matrix.