---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/v4-independent-check/results-g6
title: RESULTS_G6
type: note
---

# Results G6: Independent Recomputation of Manuscript v4 Numbers

Independent verification of the new numbers and equations in `submission_v4.tex` completed with **4/4 macro matches** and **0 mismatches**.

### Key Findings
1. **Random-Reference Expectations (Eq. 14):** Closed-form expectations across the five primary test sets average $P@10\% = 0.1003$ (macro `\vFourRandomP` = `0.1003`, match: yes) and $\mathrm{NDCG}@10\% = 0.5079$ (macro `\vFourRandomN` = `0.5079`, match: yes; `tab_main.tex` table row = 0.508 / 0.100). Seeded Monte Carlo simulations (5,000 permutations/seed) confirm both closed forms within Monte Carlo error ($|\Delta| < 0.0004$).
2. **Primary Estimands & Bootstrap (Eq. 12, 13):** For CatBoost flag mode ($y_1$, latest snapshot), $B - A$ yields unresampled pooled $\widehat{\Delta}_{\mathrm{pool}} = +0.0296$ (macro $+0.030$), seed-mean difference $+0.0267$ ($+0.027$), bootstrap mean $+0.0293$ ($+0.029$), 95% CI $[-0.0175, +0.0724]$ ($[-0.018, +0.072]$), and Bonferroni 97.5% CI $[-0.0265, +0.0794]$ ($[-0.026, +0.079]$). For $B_{\mathrm{E5}} - B$, pooled is $+0.0408$ ($+0.041$), seed-mean $+0.0380$ ($+0.038$), bootstrap mean $+0.0412$ ($+0.041$), 95% CI $[+0.0080, +0.0737]$ ($[+0.008, +0.074]$), and Bonferroni 97.5% CI $[+0.0031, +0.0780]$ ($[+0.003, +0.078]$). All reproduce `contrast_estimands.csv` and manuscript macros.
3. **Duration Decomposition Identity (Eq. 16):** $R_F - R_D = (R_I - R_D) + (R_F - R_I)$ holds to floating-point machine precision ($0.0$) across all budgets in saved bootstrap means. Absolute residuals against rounded manuscript macro centers are 0.001 for A, 0.000 for B, and 0.001 for $B_{\mathrm{E5}}$. Joint bootstrap draws were not saved, so no paired attribution-share interval is inferable.
4. **Global Rank Covariance (Eq. 11):** The decomposition identity $\rho = C_{\mathrm{between}} + C_{\mathrm{within}}$ holds identically (residual $< 10^{-16}$). The $B_{\mathrm{E5}} - B$ pooled gain $+0.0408$ splits into $C_{\mathrm{between}} = +0.0430$ (macro `\vFourRankBetweenGain` = `+0.0430`, match: yes) and $C_{\mathrm{within}} = -0.0023$ (macro `\vFourRankWithinGain` = `-0.0023`, match: yes).

### Reproduction & Limitations
- **Command:** `python -B paper_upgrade/benchmark_scripts/task_b93_v4_independent_check.py`
- **Wall Time:** 8.17 seconds.
- **Limitations:** Descriptive rank decompositions and retrospective associations only; no causal attribution or early virality forecast.