---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/search-head/design
title: DESIGN
type: note
---

# Task G14A Study Design: Search-Optimised Ranking Head

## 1. Frozen Hypotheses
- **H1:** Optimising the top-decile objective (NDCG@10%) directly with a metaheuristic (DE) improves NDCG@10% over the strongest conventional head.
- **H2:** Optimising a within-creator objective (creator-centred Spearman rho) directly with a metaheuristic (DE) improves creator-centred rho over the strongest conventional head.
- **Secondary:** Pooled rho, P@10%, optimizer comparisons (GA, PSO, Random, Optuna).

## 2. Experimental Rigor & Leakage Guards
- **Data:** Public ViTIED only (9,114 posts, 384 creators, latest snapshot). Zero multimodal hook features.
- **Outer Splits:** 5 creator-disjoint outer seeds (42, 123, 456, 789, 1010), GroupShuffleSplit(0.20).
- **Nested OOF Fitting:** 6 base models (CatBoost A, CatBoost B, CatBoost B_E5, Ridge B_E5, indicator-only, text-only E5 Ridge) fitted via 5-fold creator GroupKFold strictly on outer train.
- **Inductive Normalization:** Empirical CDF score normalizer fitted exclusively on training OOF scores; applied unchanged to test scores.
- **Candidate Head Comparison:** Conventional comparators selected per outer seed strictly by inner-OOF objective (never outer test).
- **Search Budget:** 5 runs per optimizer, strictly limited to 2,000 evaluations each.
- **Inference:** 2,000-draw creator-cluster bootstrap with 95% and Bonferroni 97.5% confidence intervals.