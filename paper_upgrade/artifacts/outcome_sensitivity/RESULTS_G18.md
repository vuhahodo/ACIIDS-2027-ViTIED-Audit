---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/outcome-sensitivity/results-g18
title: RESULTS_G18
type: note
---

# Results: Outcome-Definition Sensitivity Suite (G18)

We evaluated whether findings depend on heuristic engagement weights W = V + 3L + 5C + 7S + 4F or log-velocity scaling. Across 9,114 public posts, outcomes W1 (views only, rho=0.9988), W2 (equal weights, rho=0.9996), and W3 (milder heuristic, rho=0.9997) correlate strongly with frozen W0. Actions-only W4 retains high rank agreement (rho=0.9534). Across 210 creator-disjoint CatBoost fits (5 outer seeds), pooled ranking patterns remain consistent, while within-creator gains remain unresolved.

### 1. Reproduction of Frozen Benchmark (W0)
Under frozen W0 flag mode, 5-seed mean test-fold Spearman rho yields Budget A = 0.3614, Budget B = 0.3881, and Budget B_E5 = 0.4261, reproducing frozen reference means (0.361, 0.388, 0.426) within 0.001 tolerance. Concatenating all 5 test folds into a single global array (in rank_bounds.csv) yields 0.3589, 0.3885, and 0.4293. Primary paired B - A contrast is +0.0293 (95% CI [-0.0175, +0.0724]); B_E5 - B is +0.0412 (95% CI [+0.0080, +0.0737]; Bonferroni [+0.0031, +0.0780]). Macro within-creator differences span zero (B - A: -0.0003 [-0.0301, +0.0282]; B_E5 - B: -0.0003 [-0.0270, +0.0250]).

### 2. Sign Stability Across Sensitivity Variants
- **Pooled B_E5 - B**: Strictly positive across all variants (W0: +0.0412 [+0.0080, +0.0737]; W1: +0.0462 [+0.0133, +0.0795]; W2: +0.0452 [+0.0133, +0.0770]; W3: +0.0453 [+0.0102, +0.0794]; W4: +0.0271 [+0.0003, +0.0548]; rank-normal T1: +0.0350 [+0.0012, +0.0680]).
- **Pooled B - A**: 95% CIs cross zero across all variants (W0: [-0.0175, +0.0724]; W1: [-0.0181, +0.0752]; W2: [-0.0118, +0.0777]; W3: [-0.0184, +0.0746]; W4: [-0.0102, +0.0641]; T1: [-0.0130, +0.0774]).
- **Duration Flag-Minus-Drop**: Positive across all variants (A: +0.2717 to +0.3366; B: +0.1629 to +0.2069; B_E5: +0.1022 to +0.1209; indicator baseline rho 0.3103 to 0.3509).
- **Macro Within-Creator**: CIs cross zero across all variants for both B - A (-0.0067 to +0.0102) and B_E5 - B (-0.0118 to +0.0002).

### 3. Disclosures & Scope
Findings establish pooled observational ranking stability under creator cold start; they do not show causal content effects or within-creator velocity gains.