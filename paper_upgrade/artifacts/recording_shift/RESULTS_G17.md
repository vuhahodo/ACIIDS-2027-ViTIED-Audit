---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/recording-shift/results-g17
title: RESULTS_G17
type: note
---

# Task G17: Recording-State Shift Sensitivity Results

## Core Findings & Context
We evaluate whether the ranking signal survives shifts in data recording state and quantify transport cost against in-distribution baselines evaluated on identical held-out test posts across 5 outer creator-disjoint seeds. **Crucially, these shifts represent retrospective partitions of a single platform corpus (public ViTIED, 9,114 posts, 384 creators), not external prospective validation.**

## 1. S1 Cohort Shift (Initial vs. Streaming)
- Across 9,114 posts, 348 of 384 creators appear in both cohorts (6,886 initial posts, 1,563 streaming posts). Seed 80/20 partitioning assigns 275–280 overlapping creators to train (dropping 1,472–1,529 posts) and 68–73 to test (dropping 1,342–1,391 posts), ensuring 0.0% creator overlap.
- In S1_forward (train initial, test streaming), CatBoost Budget B yields pooled rho 0.3465 with duration flag vs. 0.1649 without duration (flag increment: +0.1817). B_E5 achieves pooled rho 0.3573.
- **Shift Transport Cost:** In S1_forward, shift cost deltas span zero for both B_flag (+0.0152; 95% CI [-0.0534, +0.0835]) and B_E5_flag (+0.0294; 95% CI [-0.0191, +0.0776]), establishing neither a penalty nor benefit. In contrast, S1_reverse and S2_forward show negative shift costs (S1_reverse B_flag: -0.0752 [-0.1231, -0.0282]; S2_forward B_flag: -0.1830 [-0.2678, -0.0971]).

## 2. S2 Duration State Shift (Positive vs. Zero-coded)
- In S2_forward (train positive-duration, test zero-coded), B_flag attains pooled rho 0.1243 vs. 0.1341 for B_drop (increment: -0.0097). B_E5_flag achieves 0.1470.
- In S2 training sets, duration missingness is degenerate (ptp = 0), rendering duration indicator heads undefined during training.

## 3. Takeaway
Retrospective recording-state shifts demonstrate that ranking associations remain positive across cohort and duration-recording splits. While S1_forward shift costs include zero, S1_reverse and S2_forward confirm that model performance drops when evaluated out-of-distribution.