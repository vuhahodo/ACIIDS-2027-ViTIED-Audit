---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/search-head/results-g14b
title: RESULTS_G14B
type: note
---

# Results: Part B Cluster Evaluator Adaptation (G14B)

We audited the reference baseline-style evaluator link (Gupta et al., arXiv) where an outcome-predictive XGBoost model supplies SHAP importances as ad-hoc linear weights over cluster features. We replaced this link with metaheuristic search (DE) directly optimising ranking objectives on the simplex over the same 20 cluster features using nested inner-OOF evaluation across 5 creator folds.

### 1. Primary Hypothesis Family H3
- **Within-Creator Ordering (H3_1):** DE optimising creator-centred rho achieved 0.0419 compared to -0.0329 for the reference SHAP-weighted evaluator. The creator-cluster bootstrap delta is +0.0725 (95% CI [+0.0305, +0.1128]; Bonferroni [+0.0245, +0.1197]). H3_1 is supported.
- **Top-Decile Retrieval (H3_2):** DE optimising NDCG@10% achieved 0.6600 compared to 0.5000 for SHAP weighting. The bootstrap delta is +0.1475 (95% CI [+0.0821, +0.2086]; Bonferroni [+0.0706, +0.2170]). H3_2 is supported.

### 2. Context with XGBoost Direct
For separate context, non-linear XGBoost direct attains test-fold mean centered rho 0.0519 and NDCG@10% 0.6630. These serve as descriptive non-linear point estimates; no inferential contrast against XGBoost Direct was prespecified in the primary H3 family.

### 3. Conclusion
Direct metaheuristic search on the linear cluster evaluator yields statistically significant alignment gains over the reference SHAP-weighted baseline for both within-creator ordering (H3_1) and top-decile retrieval (H3_2) under creator cold start.
