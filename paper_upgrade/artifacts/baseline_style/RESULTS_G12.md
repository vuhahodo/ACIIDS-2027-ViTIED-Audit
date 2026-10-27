---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/baseline-style/results-g12
title: RESULTS_G12
type: note
---

# Results G12: Baseline-Style Pipeline (Text-Only Adaptation)

**Execution Summary:** Suite executed under 70/15/15 splits. Fits cached (fresh 40 fits unverified independently); 48-cell inference and macro analysis took 373.05s.

## Primary Outcome (Engagement Velocity y1)
- **Protocol 5-Seed Means (Pooled Spearman rho):**
  - P1 (post-random, transductive global): rho = 0.2554
  - P2 (post-random, inductive train-only): rho = 0.2565
  - P3 (creator-disjoint, transductive global): rho = 0.2096
  - P4 (creator-disjoint, inductive train-only): rho = 0.2148

- **Primary Contrasts (2,000-Draw Creator-Cluster Bootstrap):**
  - **P1 minus P2 (Global fit, post-random):** Delta rho = -0.0011 (95% CI [-0.0232, +0.0205]; Bonferroni 98.75% CI [-0.0281, +0.0281]).
  - **P3 minus P4 (Global fit, creator-disjoint):** Delta rho = -0.0052 (95% CI [-0.0332, +0.0221]; Bonferroni 98.75% CI [-0.0415, +0.0318]).
  - **P1 minus P3 (Cross-protocol gap, global fit):** Delta rho = +0.0458 (95% CI [-0.0106, +0.1058]; Bonferroni 98.75% CI [-0.0238, +0.1196]).
  - **P2 minus P4 (Cross-protocol gap, train-only):** Delta rho = +0.0417 (95% CI [-0.0108, +0.0987]; Bonferroni 98.75% CI [-0.0275, +0.1147]).

## Secondary Contrasts (contrasts.csv) & Random References
- `contrasts.csv` (48 cells) reports unadjusted 95% CIs across all 4 contrasts x 2 outcomes x 6 metrics. Zero draws undefined. Bonferroni covers solely the 4 primary contrasts.
- **Random References:** Post-random expected P@10% = 0.1001, NDCG@10% = 0.5019 (y1) / 0.1596 (y2); creator-disjoint expected P@10% = 0.1001, NDCG@10% = 0.5281 (y1) / 0.1742 (y2).

## Macro Within-Creator (>= 5 Posts)
- **Macro Mean Spearman rho:** P1 = 0.0443, P2 = 0.0664, P3 = 0.0171, P4 = 0.0305.
- **Paired Within-Split Contrasts:**
  - P1 minus P2: Delta = -0.0222 (95% CI [-0.0639, +0.0190], 109.2 eligible creators).
  - P3 minus P4: Delta = -0.0134 (95% CI [-0.0434, +0.0160], 57.0 eligible creators).

## Context Baseline
- Frozen CatBoost Budget A reference rho = 0.3614 (CatBoost/A/y1/latest = 0.361361; same y1 target; different 80/20 GroupShuffleSplit; context only, excluded from claims).

**Reproduction Command:** `python -B paper_upgrade/benchmark_scripts/task_b97_baseline_style.py`

*Note:* Text-only adaptation auditing evaluation units and transductive preprocessing on public ViTIED. Not a replication of Gupta et al.; excludes comparison against external 0.71 claim on proprietary YouTube Shorts.
