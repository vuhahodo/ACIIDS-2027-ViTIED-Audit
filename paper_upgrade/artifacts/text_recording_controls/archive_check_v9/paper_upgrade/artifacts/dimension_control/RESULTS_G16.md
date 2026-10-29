---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/dimension-control/results-g16-3
title: RESULTS_G16
type: note
---

# Results: Same-Dimension Text Control (G16)

We audited whether dense embedding differences over TF-IDF at matched dimension reflect representation characteristics or dimension disparities (384 vs. 20 features). Across 5 creator-disjoint folds, compressed E5 embeddings at matched dimension (E5-PCA20, 20 text features) achieve 5-seed pooled Spearman rho of 0.4113, compared to 0.3881 for Budget B (TF-IDF/SVD-20) and 0.4261 for full 384-d Budget B_E5.

### 1. Primary Hypothesis Family
The primary contrast E5-PCA20 minus B is +0.0251 (95% CI [-0.0045, +0.0544]; Bonferroni [-0.0091, +0.0582]), with both nominal and Bonferroni intervals spanning zero. The contrast B_E5 minus E5-PCA20 is +0.0161 (95% CI [+0.0005, +0.0319]; Bonferroni [-0.0019, +0.0341]), crossing zero under Bonferroni adjustment. Because primary intervals include zero, results indicate an unresolved exploratory pattern rather than evidence that semantic representation drives the pooled gain.

### 2. Random Projection & Text Dose-Response
Across 5 random projection seeds (s0..s4), individual E5-RP20 arms yield pooled rho 0.3764 to 0.4045 (contrasts vs. B: s0 -0.0113 [-0.0438, +0.0232]; s1 +0.0008 [-0.0326, +0.0349]; s2 -0.0105 [-0.0447, +0.0248]; s3 -0.0142 [-0.0470, +0.0194]; s4 -0.0076 [-0.0437, +0.0265]; all cross zero). Their ensemble prediction (E5-RP20-mean) yields pooled delta +0.0315 [+0.0002, +0.0627]. Dose-response PCA yields pooled rho 0.4141 (10-d), 0.4113 (20-d), 0.4210 (50-d), and 0.4243 (100-d). Expanding TF-IDF SVD to 50 or 100 components yields no gain (-0.0009 and -0.0030). Macro within-creator contrasts remain unresolved (E5-PCA20 minus B delta: -0.0123 [-0.0398, +0.0148]).

### 3. Scope & Observational Framing
At matched 20 dimensions, the pooled difference between dense embeddings and sparse SVD remains exploratory and statistically inconclusive under creator-cluster bootstrap. Neither representation demonstrates within-creator engagement velocity ranking signal.