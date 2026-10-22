---
title: RESULTS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab/results
---

# Standard-ViTIED A/B(+E5) Audit Results

## 8 Headline Numbers
1. **Number of videos:** 7,409
2. **Number of creators:** 372
3. **Zero-duration share:** 51.38% (3,807 / 7,409 videos)
4. **CatBoost B minus A ($y_1$, flag mode):** Bootstrap paired $\Delta\rho = +0.0349$ (95% CI $[-0.0149, +0.0824]$); difference of seed means = $+0.0200$ (0.3821 vs. 0.3621). (Difference of fold means and paired creator-cluster bootstrap over pooled test creators estimate distinct quantities).
5. **CatBoost B_E5 minus B ($y_1$, flag mode):** $\Delta\rho = +0.0493$ (95% CI $[+0.0181, +0.0826]$)
6. **Video-random vs. Creator-grouped rho for Budget B:** Video-random $\rho = 0.5737$ vs. Creator-grouped $\rho = 0.3494$ (Cross-protocol gap $= +0.2243$, +64.2% relative)
7. **Flag-minus-drop contrast for Budget B:** $\Delta\rho = +0.1661$ (95% CI $[+0.1244, +0.2084]$)
8. **Photo-minus-raw contrast for Budget B:** $\Delta\rho = -0.0038$ (95% CI $[-0.0107, +0.0025]$)

---

## P0: Data Audit Summary
- **Snapshots per video:** All 7,409 videos have exactly 4 snapshots (min=4, median=4.0, mean=4.0, max=4).
- **Duration by URL Type:**
  - Photo URLs (`/photo/`): 312 videos (100.0% zero duration).
  - Video URLs (`/video/`): 7,097 videos (49.2% zero duration).
- **Age Distribution ($T_{\text{exist}}$):** Median = 543.37 h (range [40.42, 15335.20] h).
- **Post-time vs. Age Correlation:** Spearman $\rho = -0.9918$ (confounding confirmed).
- **Missing Text Share:** Captions missing = 8.62%, Hashtags missing = 0.00%.
- **Comparison to Old Cohort (7,046 videos):** Overlap = 5,819 videos. 1,590 new videos included because no multimodal AI hook parse was required.
- **Intraclass Correlation (ICC(1)):** $0.7590$ on primary target $y_1$ across creators.
- **Top-Decile Concentration:** Gini = $0.7835$; 53.0% of creators have zero top-decile posts; just 27 creators hold half of all top-decile posts.

---

## E1: Protocol Optimism (Video-Random vs. Creator-Grouped)
| Budget | Video-Random Mean $\rho$ (SD) | Creator-Grouped Mean $\rho$ (SD) | Optimism Gap (Abs) | Relative Optimism |
| :--- | :---: | :---: | :---: | :---: |
| **A (Meta)** | 0.3525 (0.0299) | 0.3346 (0.0732) | +0.0179 | +5.3% |
| **B (TF-IDF)** | 0.5737 (0.0168) | 0.3494 (0.0319) | +0.2243 | +64.2% |
| **B_E5 (E5)** | 0.5063 (0.0122) | 0.4057 (0.0600) | +0.1006 | +24.8% |

*Finding:* Video-random CV shows a substantial cross-protocol gap over creator-grouped CV (+64.2% relative on Budget B) evaluated on different held-out sets; exact explanatory mechanisms remain untested.

---

## E2: Creator-Disjoint Benchmark & Contrasts (5 Outer Seeds)
### Seed-Level Averages (CatBoost, Latest Snapshot, Flag Mode)
- **Primary Target $y_1$:**
  - Budget A (Meta): Mean $\rho = 0.3621$
  - Budget B (TF-IDF): Mean $\rho = 0.3821$
  - Budget B_E5 (E5): Mean $\rho = 0.4345$
- **Secondary Target $y_2$ (Log Views Velocity):**
  - Budget A (Meta): Mean $\rho = 0.3580$
  - Budget B (TF-IDF): Mean $\rho = 0.3825$
  - Budget B_E5 (E5): Mean $\rho = 0.4291$

### Paired Clustered Contrasts (2,000 Draws)
| Model | Target | Snapshot | Contrast | Mean $\Delta\rho$ | 95% Bootstrap CI |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| CatBoost | y1 | latest | B_minus_A | +0.0349 | [-0.0149, +0.0824] |
| CatBoost | y1 | latest | B_E5_minus_B | +0.0493 | [+0.0181, +0.0826] |
| CatBoost | y1 | latest | B_E5_minus_A | +0.0842 | [+0.0422, +0.1238] |
| CatBoost | y2 | latest | B_minus_A | +0.0396 | [-0.0096, +0.0869] |
| CatBoost | y2 | latest | B_E5_minus_B | +0.0447 | [+0.0126, +0.0776] |
| CatBoost | y2 | latest | B_E5_minus_A | +0.0843 | [+0.0419, +0.1247] |
| Ridge | y1 | latest | B_minus_A | +0.0784 | [+0.0310, +0.1255] |
| CatBoost | y1 | first | B_minus_A | +0.0912 | [+0.0353, +0.1455] |
| CatBoost | y1 | first | B_E5_minus_B | +0.0324 | [-0.0024, +0.0678] |
| CatBoost | y1 | first | B_E5_minus_A | +0.1236 | [+0.0658, +0.1778] |

*Note on B minus A metrics:* Difference of 5-seed means is $\bar{\rho}_B - \bar{\rho}_A = 0.3821 - 0.3621 = +0.0200$. The paired creator-cluster bootstrap contrast is $+0.0349$ (95% CI $[-0.0149, +0.0824]$). These differ because the former averages fold-level test correlations, whereas the latter resamples unique test creators across pooled seed predictions.

---

## E3: Duration Sensitivity (CatBoost, $y_1$, 5 Outer Seeds)
| Duration Mode | Budget A Mean $\rho$ (SD) | Budget B Mean $\rho$ (SD) | Budget B_E5 Mean $\rho$ (SD) |
| :--- | :---: | :---: | :---: |
| **raw** | 0.3606 (0.0642) | 0.3838 (0.0415) | 0.4362 (0.0465) |
| **flag** | 0.3621 (0.0647) | 0.3821 (0.0419) | 0.4345 (0.0487) |
| **drop** | 0.0882 (0.0358) | 0.2152 (0.0210) | 0.3311 (0.0501) |
| **repair** | 0.3178 (0.0297) | 0.3489 (0.0147) | 0.4003 (0.0157) |
| **photo** | 0.3626 (0.0646) | 0.3798 (0.0408) | 0.4347 (0.0432) |

### Paired Duration Contrasts (2,000 Draws)
| Budget | Contrast | Mean $\Delta\rho$ | 95% Bootstrap CI |
| :--- | :--- | :---: | :---: |
| A | flag_minus_drop | +0.2897 | [+0.2236, +0.3578] |
| A | photo_minus_raw | +0.0021 | [-0.0003, +0.0044] |
| B | flag_minus_drop | +0.1661 | [+0.1244, +0.2084] |
| B | photo_minus_raw | -0.0038 | [-0.0107, +0.0025] |
| B_E5 | flag_minus_drop | +0.1008 | [+0.0652, +0.1347] |
| B_E5 | photo_minus_raw | -0.0021 | [-0.0095, +0.0053] |

*Finding:* Duration coding is a major determinant of observed performance. Dropping duration causes a large performance drop across all budgets. Adding photo format indicators has no discernable effect (photo-minus-raw is approximately 0 across all budgets).

---

## E4: Within-Creator and Tail Retrieval Contrasts (CatBoost, $y_1$, Flag Mode)
| Contrast | Metric | Mean Delta | 95% Bootstrap CI |
| :--- | :--- | :---: | :---: |
| B_minus_A | centered_rho | +0.0076 | [-0.0192, +0.0337] |
| B_minus_A | ndcg10 | +0.0345 | [-0.0108, +0.0800] |
| B_minus_A | p10 | +0.0609 | [-0.0068, +0.1307] |
| B_E5_minus_B | centered_rho | -0.0102 | [-0.0397, +0.0200] |
| B_E5_minus_B | ndcg10 | -0.0069 | [-0.0350, +0.0215] |
| B_E5_minus_B | p10 | -0.0266 | [-0.0684, +0.0172] |
| B_E5_minus_A | centered_rho | -0.0026 | [-0.0350, +0.0273] |
| B_E5_minus_A | ndcg10 | +0.0277 | [-0.0122, +0.0662] |
| B_E5_minus_A | p10 | +0.0344 | [-0.0207, +0.0869] |

*Finding:* For within-creator ranking and tail retrieval (NDCG@10% and P@10%), there is no evidence of improvement across any budget contrast; all 95% bootstrap confidence intervals include 0.

---

## Execution Environment & Reproducibility
- **Exact command to reproduce:** `python paper_upgrade/benchmark_scripts/task_b70_standard_ab_audit.py --phase all`
- **Total wall time:** per-process timings only; cumulative wall time not recorded (artifact timestamps span about 57-75 min)
- **Random Seeds:** 42, 123, 456, 789, 1010
- **Input Data:** `paper_upgrade/artifacts/vitied_public_source/training_data.csv` (strictly zero hook descriptors). The script also reads `SPLIT_MANIFEST.csv` (old cohort IDs) solely for the cohort overlap diagnostic. E5 cache provenance is UNVERIFIED, and duration 'repair' uses later-scrape information.
- **Verification:** Numbers are generated by task_b70 into the listed CSVs; A/B seed rhos independently reproduced by Codex.