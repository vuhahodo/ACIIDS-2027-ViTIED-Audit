---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/recording-shift/design
title: DESIGN
type: note
---

# Task G17: Recording-State Shift Sensitivity Design

## 1. Motivation & Scope
- **Reviewer Question:** Does the ranking signal survive a change in how duration was recorded, and what does a state-robust head cost?
- **Universe:** Public ViTIED only (9,114 posts across 384 creators; latest scrape snapshot). Strictly hook-free; no team package data.
- **Protocol:** Strict creator-disjoint separation ($C_{\text{train}} \cap C_{\text{test}} = \emptyset$). 5 outer seeds (`[42, 123, 456, 789, 1010]`).

## 2. Shift Definitions
1. **S1 Cohort Shift (Initial vs. Streaming):**
   - S1_forward: Train on initial cohort posts ($C_{\text{tr}}$), Test on streaming cohort posts ($C_{\text{te}}$).
   - S1_reverse: Train on streaming cohort posts ($C_{\text{tr}}$), Test on initial cohort posts ($C_{\text{te}}$).
   - In-distribution baseline: Trained on complement creators ($C_{\text{tr}}$) inside the test cohort, evaluated on the EXACT same test posts.
2. **S2 Duration State Shift (Positive Duration vs. Zero-coded Duration):**
   - S2_forward: Train on positive-duration posts ($C_{\text{tr}}$), Test on zero-coded posts ($C_{\text{te}}$).
   - S2_reverse: Train on zero-coded posts ($C_{\text{tr}}$), Test on positive-duration posts ($C_{\text{te}}$).
   - In-distribution baseline: Trained on complement creators ($C_{\text{tr}}$) inside the test state, evaluated on the EXACT same test posts.

## 3. Heads & Estimands
- Heads: `B_flag` (27 feats), `B_drop` (24 feats), `B_E5_flag` (391 feats), `B_E5_drop` (388 feats).
- On S2 training sets, the duration indicator is constant (ptp = 0), so indicator-only is undefined.
- Estimands:
  - **Flag vs. Drop Contrast:** $\Delta \rho = \rho_{\text{flag}} - \rho_{\text{drop}}$ under shift.
  - **Shift Cost:** $\Delta \rho = \rho_{\text{shift}} - \rho_{\text{in\_distribution}}$ on identical test posts.
- Inference: 2,000-draw paired creator-cluster bootstrap (seed 42).