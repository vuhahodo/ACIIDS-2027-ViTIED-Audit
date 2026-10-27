---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/transcript-extension/results-g11
title: RESULTS_G11
type: note
---

# Results G11: Supplied-Transcript Extension Experiments

**Execution Summary:** Resumed invocation completed in 930.94s reusing cached embeddings and component fits. All 30 primary fits, 100 permutation fits, and 30 stratum refits executed offline.

- **Primary Information Budget Contrasts (Pooled Spearman rho):**
  - **A+M minus A:** Delta rho = +0.0517 (95% CI [+0.0210, +0.0834]; Bonferroni 97.5% CI [+0.0175, +0.0894]). Pooled rho rises from 0.3600 to 0.4118.
  - **B_E5+M minus B_E5:** Delta rho = +0.0206 (95% CI [+0.0037, +0.0378]; Bonferroni 97.5% CI [+0.0020, +0.0407]). When caption and hashtag text embeddings are present (0.4201), adding transcript embeddings yields 0.4407.
  - **Diagnostic M Alone:** Pooled rho = 0.1658 (centered rho = 0.0136).
  - *Tail Benchmark:* Exact expected random NDCG@10% for pooled population is 0.5090489568.

- **Within-Creator Permutation Control:**
  Complete M rows permuted separately in train/test; models fitted on training data (10 seeds). Mean permuted rho = 0.4304 (SD 0.0018, range [0.4277, 0.4335]); aligned drop is +0.0104 (descriptive across 10 permutation seeds, each spanning five outer splits, not 100 independent units).

- **Rank Covariance Decomposition (B_E5+M vs B_E5):**
  Global split yields Delta C_between = +0.0219 and Delta C_within = -0.0013 (Delta rho = +0.0206).

- **Selection Audit Check (5-Seed Means):**
  Descriptive cross-cohort comparison using the same five seed values and split procedure on different cohorts: A (0.3591 vs 0.3614, delta -0.0023), B (0.3731 vs 0.3881, delta -0.0149), B_E5 (0.4183 vs 0.4261, delta -0.0077).

- **Macro Within-Creator Spearman (Secondary Complement):**
  A+M minus A: +0.0040 (95% CI [-0.0309, +0.0389]). B_E5+M minus B_E5: -0.0039 (95% CI [-0.0232, +0.0159]). Both span zero; descriptive covariance increment is between creators; no evidence of macro within-creator gain.

**Reproduction Command:** `python -B paper_upgrade/benchmark_scripts/task_b99_transcript_extension.py` && `python -B paper_upgrade/benchmark_scripts/repair_g11_reports.py`

**Scientific Disclosures:**
- The team reports a manual spot-check of 200 items; sampling design and results are not available to us. This is not independent descriptor/transcript validation.
- Pipeline cache-loader rejection test is explicitly DEFERRED / UNVERIFIED (text-hash consistency and array shape verified).
- Findings reflect retrospective cross-creator associations on supplied machine annotations, not causal content effects.
