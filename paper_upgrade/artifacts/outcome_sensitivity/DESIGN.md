---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/outcome-sensitivity/design
title: DESIGN
type: note
---

# G18: Outcome-Definition Sensitivity Study Design

## 1. Study Motivation & Scope
- **Motivation:** Engagement velocity benchmarks typically construct an arbitrary weighted composite $W = V + 3L + 5C + 7S + 4F$ followed by log-velocity transformation $y = \ln(1 + \min(W, q_{99})/\max(T, 1))$. Reviewers may ask whether ranking order, duration-recording sensitivity, and text representation gains depend on these specific heuristic weights or the logarithmic velocity functional form.
- **Universe:** Full public ViTIED (9,114 posts across 384 creators; latest scrape snapshot). Strictly hook-free; zero multimodal AI descriptors; no team package data.
- **Evaluation Design:** 5 outer seeds (`[42, 123, 456, 789, 1010]`) with `GroupShuffleSplit(test_size=0.20)` by creator (`user_name`), guaranteeing 0.0% creator overlap between train and test.
- **Model:** Frozen CatBoost regressor (`iterations=500`, `learning_rate=0.05`, `depth=6`, `random_seed=0`, `loss_function=RMSE`).

## 2. Outcome Variants Tested (6 Total)
Every variant maintains the outer-train 99th percentile cap $q_{99,\text{train}}$ and outer-train median share imputation:
1. **W0 (Frozen Composite):** Heuristic weights $(1, 3, 5, 7, 4)$ on $(V, L, C, S, F)$. Benchmark anchor.
2. **W1 (Views Only):** Weights $(1, 0, 0, 0, 0)$. Isolates reach from user actions.
3. **W2 (Equal Weights):** Weights $(1, 1, 1, 1, 1)$. Unit weight for every logged engagement signal.
4. **W3 (Milder Heuristic):** Weights $(1, 1, 2.5, 6, 4)$ on $(V, L, C, S, F)$. Milder action progression.
5. **W4 (Actions Only without Views):** Weights $(0, 3, 5, 7, 4)$. Isolates active engagement from passive reach.
6. **T1 (Train-Fold Rank-Normal Transform on W0):** Outer-train labels transformed to standard normal scores $z_i = \Phi^{-1}((r_i - 0.5)/N)$; test evaluation strictly on held-out original $y_1$ Spearman rank correlation.

## 3. Fit Structure (210 Total Fits)
For each variant (6) and outer seed (5), 7 CatBoost models are fitted:
- **Budget A:** Flag mode (duration + indicator; 7 features) and Drop mode (time features only; 5 features).
- **Budget B:** Flag mode (27 features) and Drop mode (25 features) with 10 caption + 10 hashtag SVD components fitted train-only.
- **Budget B_E5:** Flag mode (391 features) and Drop mode (389 features) with 384-d frozen E5 embeddings.
- **Indicator-Only Model:** Single binary feature (`dur_missing`).
Total fits: 6 x 5 x 7 = 210 fits.

## 4. Inference & Family Prespecification
- **Primary Hypothesis Family ($m=2$ under W0 Flag):**
  - $\{B - A, B\_E5 - B\}$ with 95% and Bonferroni 97.5% creator-cluster percentile bootstrap intervals (2,000 draws, seed 42).
- **Secondary Family:** Macro within-creator Spearman difference for $\{B - A, B\_E5 - B\}$ under W0.
- **Descriptive Sensitivities:** All contrasts under W1--W4 and T1, duration flag-minus-drop differences, and indicator-only levels are descriptive sensitivity diagnostics without formal family multiplicity adjustment.

## 5. Scope & Limitations
- All models represent retrospective ranking associations on scrape-time observational data; they do NOT establish causal content efficacy or prospective virality forecasting.