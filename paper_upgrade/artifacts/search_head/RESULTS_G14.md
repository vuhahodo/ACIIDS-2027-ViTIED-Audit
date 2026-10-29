---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/search-head/results-g14
title: RESULTS_G14
type: note
---

# Results: Search-Optimised Ranking Head vs Strong Baselines (G14A)

We investigated whether directly optimising ranking and retrieval objectives on the simplex via metaheuristic search improves performance over conventional ranking heads under strict creator cold-start constraints. Across 5 outer seeds, search optimizers operated under an identical budget of 5 independent runs of 2,000 fitness evaluations on outer-train out-of-fold (OOF) base scores.

### 1. Primary Hypothesis Evaluation
- **H1 (Top-Decile Retrieval):** DE optimising NDCG@10% (DE-O3) achieved an average test NDCG@10% of 0.7033 against a test mean of 0.6873 for the strongest conventional comparator selected per seed strictly on inner-OOF performance (equal weighting test NDCG@10% is 0.7050 for separate context). The paired creator-cluster bootstrap contrast delta was +0.0344 (95% CI [+0.0122, +0.0564]; Bonferroni [+0.0097, +0.0595]). H1 is supported.
- **H2 (Within-Creator Ordering):** DE optimising creator-centred rho (DE-O2) achieved a test creator-centred rho of 0.1370 against a test mean of 0.1138 for the strongest conventional comparator selected per seed on inner-OOF performance (equal weighting test centered rho is 0.1315 for separate context). The paired creator-cluster bootstrap contrast delta was +0.0293 (95% CI [+0.0191, +0.0399]; Bonferroni [+0.0181, +0.0417]). H2 is supported.

### 2. Search Dynamics, Weight Stability & Overfitting
Budget curves across 100, 500, and 2,000 evaluations demonstrate that metaheuristics rapidly locate high-fitness regions on the 6-dimensional simplex within 500 evaluations. Tracking inner-OOF fitness against outer-test performance reveals that while test scores improve over single models, an overfit gap remains. Weight distributions across outer seeds show that dense text representations (B_E5) consistently receive the majority weight share.

### 3. Conclusion & Scope
Direct metaheuristic search on the combination simplex yields positive gains over conventional comparators under Bonferroni-adjusted creator-cluster bootstrap for both top-decile retrieval (H1: delta +0.0344) and creator centering (H2: delta +0.0293). Findings represent observational ranking improvements under creator cold start, not causal creator content efficacy.