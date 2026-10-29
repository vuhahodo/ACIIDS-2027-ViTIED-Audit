---
title: RESULTS_V2
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab-v2/results-v2-5
---

# Results V2: Full Public ViTIED Benchmark & Audit Suite
**Dataset:** Full Public ViTIED (training_data.csv + streaming_data.csv = 9,114 videos across 384 creators; 0.0% creator overlap in creator-disjoint outer splits E2, E3, E4, X1, X2, X4; E1 video-random KFold permits creator overlap by design).
**Protocol:** Strictly public CSVs only; zero AI hook descriptors; 5 creator-disjoint outer seeds (42, 123, 456, 789, 1010).
**Cumulative Benchmark Wall Time:** 3.0 hours (first start: 20:41:55 UTC to last completion: 23:44:16 UTC; cumulative execution split across modular invocations)

---

## 10 Headline Findings

1. **Full Dataset Universe:** 9,114 unique videos from 384 unique creators (7,409 initial cohort + 1,705 streaming cohort; exactly 0 video ID overlap, 348 overlapping creators).
2. **Zero-Duration Distribution:** 51.6% of videos (4,704 videos) have zero or missing durations (100.0% among photo URLs vs 49.5% among video URLs).
3. **Protocol Evaluation Sensitivity (E1):** CatBoost Budget B yields $\rho = 0.5716$ under video-random KFold(5) vs. $\rho = 0.3752$ under creator-grouped GroupKFold(5) (cross-protocol difference = $+0.1964$, 52.3% relative difference on text; gap is $+0.0089$ on metadata Budget A and $+0.0830$ on Budget B_E5).
4. **Primary Creator-Disjoint Performance (E2):** CatBoost achieves pooled Spearman $\rho = 0.3614$ on Budget A (metadata), $\rho = 0.3881$ on Budget B (metadata + TF-IDF/SVD), and $\rho = 0.4261$ on Budget B_E5 (metadata + multilingual E5).
5. **Text Incremental Contrast (E2):** CatBoost B - A pooled difference has a point estimate of $\Delta\rho = +0.0293$ (difference of seed means = $+0.0267$), but its 95% creator-cluster bootstrap CI $[-0.0175, +0.0724]$ spans zero (inconclusive positive estimate, no established incremental gain). Multilingual E5 over TF-IDF shows $\Delta\rho = +0.0412$ (95% CI $[+0.0080, +0.0737]$) in this exploratory family, specific to this target, split, and model architecture.
6. **Missingness Flag Predictive Ablation (X1):** In predictive feature baselines, F0 (missingness flag only) achieves mean pooled $\rho = 0.3161$, F1 (flag + time) achieves $\rho = 0.3160$, and F3 (time only) achieves $\rho = 0.0870$. The F1 minus F3 contrast is $\Delta\rho = +0.2349$ (95% CI $[+0.1637, +0.3018]$), reflecting the predictive value of the flag in this ablation rather than a causal mechanism.
7. **Duration Encoding Sensitivity (E3):** Flag-minus-drop on Budget B is $\Delta\rho = +0.1662$ (95% CI $[+0.1165, +0.2162]$); photo-minus-raw on Budget B is $\Delta\rho = -0.0038$ (95% CI $[-0.0105, +0.0024]$).
8. **Duration Repair Sensitivity (X2):** Among zero-coded videos, 1,074 latest-snapshot zeros are repairable from other scrapes across the 9,114 video union. Repairing these durations while preserving the original missingness indicator (`repair_keepflag` vs. `flag` on Budget B) yields $\Delta\rho = +0.0116$ (95% CI $[+0.0033, +0.0204]$, difference of seed means = $+0.0112$), which strictly excludes zero in this exploratory specification.
9. **Text Structure & Permutation Sensitivity (X3):** Under video-random KFold(5), within-creator text permutation reduces CatBoost Budget B pooled correlation by 0.0111 (from 0.5716 to 0.5606; protocol gap shifts modestly from 0.1964 to 0.1868), while under creator-grouped splits it changes by 0.0014. Note: Stage X3 evaluated 3 permutation seeds (0, 1, 2) rather than 5, as a coordinator-approved runtime adjustment to maintain execution time < 45 min.
10. **Post-Publication Growth Velocity (X4):** On retrospective view velocity targets, features are derived exclusively from the first snapshot of the interval while outcomes are computed from later views. For G24 (variable interval $\ge 24\text{ h}$), Budget B minus A yields $\Delta\rho = +0.1919$ (95% CI $[+0.1444, +0.2378]$). For G48 (scrape in the 42–54 h window), Budget B minus A yields $\Delta\rho = +0.0716$, but its bootstrap CI $[-0.0187, +0.1501]$ includes zero (inconclusive).

---

## Stage D1 & D2: Data Audit & Selection Analysis

### Summary Statistics
- **Total Videos:** 9,114
- **Total Creators:** 384
- **Initial Cohort:** 7,409 videos (372 creators)
- **Streaming Cohort:** 1,705 videos (360 creators)
- **Primary Target ICC:** 0.7556
- **Top-Decile Gini:** 0.7807 (28 creators hold 50% of top-decile videos)

### Selection Audit (Old 7,046 vs. 2,068 Others)
| feature               |   old_7046_mean |   old_7046_sd |   other_2068_mean |   other_2068_sd |   standardized_difference_cohen_d | note                                         |
|:----------------------|----------------:|--------------:|------------------:|----------------:|----------------------------------:|:---------------------------------------------|
| primary_target_y1     |       4.39951   |      2.35373  |          4.1613   |        2.46463  |                         0.0988489 | Old selection has higher engagement velocity |
| zero_duration_share   |       0.513909  |      0.499842 |          0.523694 |        0.499559 |                        -0.0195864 | Zero duration rate comparison                |
| caption_missing_share |       0.0586148 |      0.234919 |          0.177466 |        0.382155 |                        -0.374764  | Caption missingness comparison               |
| unique_creators       |     358         |    nan        |        313        |      nan        |                       nan         | Creator representation                       |

*Interpretation:* The 7,046 videos retained in the earlier study had descriptively higher engagement velocity (Cohen's d = +0.09885, not statistically tested) and slightly lower zero-duration frequency (51.39% vs. 52.37%, Cohen's d = -0.0196) than the 2,068 public videos that were excluded due to AI parser errors and unavailable links.

---

## Stage E1: Protocol Optimism Audit
| scheme                 | budget   |   fold_mean_rho |   fold_sd_rho |   fold_0 |   fold_1 |   fold_2 |   fold_3 |   fold_4 |
|:-----------------------|:---------|----------------:|--------------:|---------:|---------:|---------:|---------:|---------:|
| creator_grouped_kfold5 | A        |        0.346357 |    0.0508634  | 0.400453 | 0.354135 | 0.270915 | 0.38123  | 0.325052 |
| creator_grouped_kfold5 | B        |        0.375219 |    0.0461447  | 0.429244 | 0.421321 | 0.338976 | 0.335562 | 0.350991 |
| creator_grouped_kfold5 | B_E5     |        0.412777 |    0.0561047  | 0.450003 | 0.464851 | 0.320734 | 0.411173 | 0.417126 |
| video_random_kfold5    | A        |        0.355301 |    0.00707576 | 0.356012 | 0.366718 | 0.34967  | 0.354932 | 0.349171 |
| video_random_kfold5    | B        |        0.571637 |    0.0106066  | 0.565767 | 0.582424 | 0.57152  | 0.557244 | 0.581228 |
| video_random_kfold5    | B_E5     |        0.495773 |    0.0140734  | 0.479486 | 0.503553 | 0.499148 | 0.483476 | 0.513204 |

*Interpretation:* The cross-protocol difference between video-random and creator-grouped splits is budget-dependent: A shows +0.0089, B shows +0.1964, and B_E5 shows +0.0830. Because fold compositions differ across protocols, this difference represents a cross-protocol evaluation sensitivity rather than a causal within-sample inflation estimate.

---

## Stage E2: Creator-Disjoint Benchmark & Contrasts

### Seed Metrics Summary
| model    | snapshot   | target   | budget   |   pooled_rho_mean |   pooled_rho_std |   centered_rho_mean |   centered_rho_std |   ndcg10_mean |   ndcg10_std |
|:---------|:-----------|:---------|:---------|------------------:|-----------------:|--------------------:|-------------------:|--------------:|-------------:|
| CatBoost | first      | y1       | A        |          0.332739 |        0.0551852 |            0.127181 |          0.0171301 |      0.677834 |    0.0151269 |
| CatBoost | first      | y1       | B        |          0.395399 |        0.0701782 |            0.135354 |          0.0390398 |      0.693632 |    0.0340755 |
| CatBoost | first      | y1       | B_E5     |          0.425401 |        0.0951422 |            0.120218 |          0.0382168 |      0.706671 |    0.0508106 |
| CatBoost | latest     | y1       | A        |          0.361361 |        0.0700042 |            0.114221 |          0.0180185 |      0.69573  |    0.0235478 |
| CatBoost | latest     | y1       | B        |          0.388096 |        0.0639393 |            0.113787 |          0.0253283 |      0.679721 |    0.023219  |
| CatBoost | latest     | y1       | B_E5     |          0.426089 |        0.0889073 |            0.106243 |          0.0156832 |      0.697034 |    0.0241926 |
| CatBoost | latest     | y2       | A        |          0.356895 |        0.0684527 |            0.112789 |          0.0168226 |      0.680785 |    0.0299023 |
| CatBoost | latest     | y2       | B        |          0.387658 |        0.0667756 |            0.112325 |          0.0302504 |      0.671449 |    0.0268039 |
| CatBoost | latest     | y2       | B_E5     |          0.424778 |        0.0912461 |            0.102549 |          0.0151562 |      0.688011 |    0.0193198 |
| Ridge    | latest     | y1       | A        |          0.352549 |        0.0716486 |            0.104249 |          0.0187695 |      0.686272 |    0.027409  |
| Ridge    | latest     | y1       | B        |          0.39723  |        0.0774079 |            0.087636 |          0.0131114 |      0.695878 |    0.0382188 |

### Contrasts (Difference of Seed Means & Paired Creator Bootstrap)
| model    | snapshot   | target   | contrast     | metric     |   diff_seed_means |   mean_delta |   ci_95_lower |   ci_95_upper |
|:---------|:-----------|:---------|:-------------|:-----------|------------------:|-------------:|--------------:|--------------:|
| CatBoost | latest     | y1       | B_minus_A    | pooled_rho |         0.0267349 |    0.0292621 |  -0.0175162   |     0.0724323 |
| CatBoost | latest     | y1       | B_E5_minus_B | pooled_rho |         0.0379932 |    0.041228  |   0.00803107  |     0.073744  |
| CatBoost | latest     | y1       | B_E5_minus_A | pooled_rho |         0.0647281 |    0.0704901 |   0.0262754   |     0.111461  |
| CatBoost | latest     | y2       | B_minus_A    | pooled_rho |         0.0307629 |    0.0334202 |  -0.0153683   |     0.0782123 |
| CatBoost | latest     | y2       | B_E5_minus_B | pooled_rho |         0.0371196 |    0.0403016 |   0.00656599  |     0.0746178 |
| CatBoost | latest     | y2       | B_E5_minus_A | pooled_rho |         0.0678825 |    0.0737218 |   0.0281854   |     0.115067  |
| Ridge    | latest     | y1       | B_minus_A    | pooled_rho |         0.0446811 |    0.0496031 |  -0.000241079 |     0.0951247 |
| CatBoost | first      | y1       | B_minus_A    | pooled_rho |         0.0626595 |    0.064526  |   0.00952878  |     0.11663   |
| CatBoost | first      | y1       | B_E5_minus_B | pooled_rho |         0.030002  |    0.0329462 |  -0.000882884 |     0.0669273 |
| CatBoost | first      | y1       | B_E5_minus_A | pooled_rho |         0.0926615 |    0.0974721 |   0.0448384   |     0.150531  |

### Per-Cohort Breakdown (Primary CatBoost y1)
| cohort    | budget   |   n_videos |   pooled_rho_mean |   pooled_rho_sd |   centered_rho |
|:----------|:---------|-----------:|------------------:|----------------:|---------------:|
| initial   | A        |       1490 |          0.342617 |       0.0815609 |      0.0968576 |
| initial   | B        |       1490 |          0.373248 |       0.0708956 |      0.100796  |
| initial   | B_E5     |       1490 |          0.42184  |       0.0948906 |      0.100009  |
| streaming | A        |        329 |          0.388351 |       0.0679012 |      0.0779402 |
| streaming | B        |        329 |          0.420133 |       0.0726938 |      0.0784103 |
| streaming | B_E5     |        329 |          0.423822 |       0.083663  |      0.0836382 |

---

## Stage E3: Duration Encoding Sensitivities
| mode     | budget   |    mean_rho |     sd_rho | contrast        |   mean_delta |   ci_95_lower |   ci_95_upper |
|:---------|:---------|------------:|-----------:|:----------------|-------------:|--------------:|--------------:|
| drop     | A        |  0.0869596  | 0.0266632  | nan             | nan          |  nan          | nan           |
| drop     | B        |  0.223187   | 0.0474062  | nan             | nan          |  nan          | nan           |
| drop     | B_E5     |  0.321274   | 0.0605079  | nan             | nan          |  nan          | nan           |
| flag     | A        |  0.361361   | 0.0700042  | nan             | nan          |  nan          | nan           |
| flag     | B        |  0.388096   | 0.0639393  | nan             | nan          |  nan          | nan           |
| flag     | B_E5     |  0.426089   | 0.0889073  | nan             | nan          |  nan          | nan           |
| raw      | A        |  0.361636   | 0.0693826  | nan             | nan          |  nan          | nan           |
| raw      | B        |  0.391398   | 0.0631817  | nan             | nan          |  nan          | nan           |
| raw      | B_E5     |  0.431282   | 0.0923933  | nan             | nan          |  nan          | nan           |
| repair   | A        |  0.329029   | 0.0466087  | nan             | nan          |  nan          | nan           |
| repair   | B        |  0.353504   | 0.0645952  | nan             | nan          |  nan          | nan           |
| repair   | B_E5     |  0.400183   | 0.0768797  | nan             | nan          |  nan          | nan           |
| contrast | A        |  0.281408   | 0.0342896  | flag_minus_drop |   0.281408   |    0.212807   |   0.347222    |
| contrast | B        |  0.166171   | 0.0254285  | flag_minus_drop |   0.166171   |    0.11649    |   0.216169    |
| contrast | B_E5     |  0.108502   | 0.0215846  | flag_minus_drop |   0.108502   |    0.066609   |   0.151221    |
| photo    | A        |  0.358729   | 0.0678252  | nan             | nan          |  nan          | nan           |
| photo    | B        |  0.387494   | 0.0631341  | nan             | nan          |  nan          | nan           |
| photo    | B_E5     |  0.429946   | 0.0870017  | nan             | nan          |  nan          | nan           |
| contrast | A        | -0.00242696 | 0.00160307 | photo_minus_raw |  -0.00242696 |   -0.0055832  |   0.000700827 |
| contrast | B        | -0.00384917 | 0.00327736 | photo_minus_raw |  -0.00384917 |   -0.0104517  |   0.00239554  |
| contrast | B_E5     | -0.00147671 | 0.0032466  | photo_minus_raw |  -0.00147671 |   -0.00771016 |   0.00501652  |

---

## Stage E4: Within-Creator & Tail Retrieval
### Descriptive Metrics
| audit                 | budget   |   n_evaluations |   mean_within_rho |   median_within_rho |   sd_within_rho |
|:----------------------|:---------|----------------:|------------------:|--------------------:|----------------:|
| within_creator_min_5  | A        |             381 |          0.101039 |            0.116176 |       0.259763  |
| within_creator_min_5  | B        |             381 |          0.100474 |            0.112174 |       0.254843  |
| within_creator_min_5  | B_E5     |             381 |          0.100454 |            0.106154 |       0.237967  |
| within_creator_min_10 | A        |             377 |          0.104188 |            0.117589 |       0.255328  |
| within_creator_min_10 | B        |             377 |          0.101916 |            0.112174 |       0.25275   |
| within_creator_min_10 | B_E5     |             377 |          0.104974 |            0.107708 |       0.231887  |
| tail_ndcg10           | A        |               5 |          0.69573  |            0.699662 |       0.0235478 |
| tail_p10              | A        |               5 |          0.224308 |            0.229508 |       0.0310972 |
| tail_ndcg10           | B        |               5 |          0.679721 |            0.677625 |       0.023219  |
| tail_p10              | B        |               5 |          0.265391 |            0.258065 |       0.030192  |
| tail_ndcg10           | B_E5     |               5 |          0.697034 |            0.69441  |       0.0241926 |
| tail_p10              | B_E5     |               5 |          0.276237 |            0.261364 |       0.0288794 |

### Paired Creator Bootstrap Contrasts (E4 Contrasts)
| model    | snapshot   | target   | contrast     | metric       |   diff_seed_means |   mean_delta |   ci_95_lower |   ci_95_upper |
|:---------|:-----------|:---------|:-------------|:-------------|------------------:|-------------:|--------------:|--------------:|
| CatBoost | latest     | y1       | B_minus_A    | centered_rho |      -0.000434198 |  -0.00264512 |   -0.0322419  |     0.0256557 |
| CatBoost | latest     | y1       | B_minus_A    | ndcg10       |      -0.0160091   |  -0.00420444 |   -0.0533627  |     0.0434243 |
| CatBoost | latest     | y1       | B_minus_A    | p10          |       0.0410823   |   0.0457478  |   -0.0156635  |     0.106361  |
| CatBoost | latest     | y1       | B_E5_minus_B | centered_rho |      -0.00754362  |  -0.00495449 |   -0.0306926  |     0.0208309 |
| CatBoost | latest     | y1       | B_E5_minus_B | ndcg10       |       0.0173129   |   0.0141159  |   -0.0183627  |     0.0456598 |
| CatBoost | latest     | y1       | B_E5_minus_B | p10          |       0.0108463   |  -0.00281178 |   -0.0392015  |     0.0329714 |
| CatBoost | latest     | y1       | B_E5_minus_A | centered_rho |      -0.00797782  |  -0.00759961 |   -0.0351237  |     0.0205499 |
| CatBoost | latest     | y1       | B_E5_minus_A | ndcg10       |       0.00130379  |   0.00991142 |   -0.0281247  |     0.0456291 |
| CatBoost | latest     | y1       | B_E5_minus_A | p10          |       0.0519286   |   0.042936   |   -0.00565462 |     0.0979757 |
| CatBoost | first      | y1       | B_minus_A    | centered_rho |       0.00817335  |   0.00616553 |   -0.0242214  |     0.0375994 |
| CatBoost | first      | y1       | B_minus_A    | ndcg10       |       0.0157985   |   0.0147131  |   -0.0289048  |     0.053566  |
| CatBoost | first      | y1       | B_minus_A    | p10          |       0.0625623   |   0.052456   |   -0.0102996  |     0.115391  |
| CatBoost | first      | y1       | B_E5_minus_B | centered_rho |      -0.0151362   |  -0.0135773  |   -0.0381602  |     0.0114405 |
| CatBoost | first      | y1       | B_E5_minus_B | ndcg10       |       0.0130394   |   0.0108171  |   -0.0165331  |     0.0392717 |
| CatBoost | first      | y1       | B_E5_minus_B | p10          |       0.0135714   |   0.0222904  |   -0.0144728  |     0.059726  |
| CatBoost | first      | y1       | B_E5_minus_A | centered_rho |      -0.00696287  |  -0.00741174 |   -0.03986    |     0.0243249 |
| CatBoost | first      | y1       | B_E5_minus_A | ndcg10       |       0.0288379   |   0.0255302  |   -0.0210304  |     0.0706664 |
| CatBoost | first      | y1       | B_E5_minus_A | p10          |       0.0761337   |   0.0747464  |    0.0181606  |     0.130974  |

---

## Stage X1: Missingness-Flag Baselines
| f_name   |   n_feats |   pooled_rho_mean |   pooled_rho_sd |   centered_rho_mean |   centered_rho_sd |   ndcg10_mean |   ndcg10_sd |   p10_mean |     p10_sd |
|:---------|----------:|------------------:|----------------:|--------------------:|------------------:|--------------:|------------:|-----------:|-----------:|
| F0       |         1 |         0.316102  |       0.103661  |           0.128891  |         0.0402578 |      0.596249 |   0.0271377 |   0.149823 | 0.0371735  |
| F1       |         6 |         0.315989  |       0.0863579 |           0.092335  |         0.0165487 |      0.603821 |   0.038418  |   0.190727 | 0.0226796  |
| F2       |         7 |         0.361361  |       0.0700042 |           0.114221  |         0.0180185 |      0.69573  |   0.0235478 |   0.224308 | 0.0310972  |
| F3       |         5 |         0.0869596 |       0.0266632 |           0.0238169 |         0.0226013 |      0.536565 |   0.0323096 |   0.11626  | 0.00990681 |

---

## Stage X2: Duration Comparisons Retaining Flag
| mode                   | budget   |   pooled_rho_mean |   pooled_rho_sd |   centered_rho_mean |   centered_rho_sd |   ndcg10_mean |   ndcg10_sd |   p10_mean |     p10_sd |
|:-----------------------|:---------|------------------:|----------------:|--------------------:|------------------:|--------------:|------------:|-----------:|-----------:|
| drop                   | A        |         0.0869596 |       0.0266632 |           0.0238169 |         0.0226013 |      0.536565 |   0.0323096 |   0.11626  | 0.00990681 |
| drop                   | B        |         0.223187  |       0.0474062 |           0.0579114 |         0.0212347 |      0.623069 |   0.0503083 |   0.22012  | 0.0617794  |
| drop                   | B_E5     |         0.321274  |       0.0605079 |           0.0650365 |         0.0115948 |      0.654438 |   0.0370011 |   0.247401 | 0.0461956  |
| flag                   | A        |         0.361361  |       0.0700042 |           0.114221  |         0.0180185 |      0.69573  |   0.0235478 |   0.224308 | 0.0310972  |
| flag                   | B        |         0.388096  |       0.0639393 |           0.113787  |         0.0253283 |      0.679721 |   0.023219  |   0.265391 | 0.030192   |
| flag                   | B_E5     |         0.426089  |       0.0889073 |           0.106243  |         0.0156832 |      0.697034 |   0.0241926 |   0.276237 | 0.0288794  |
| repair_keepflag        | A        |         0.370405  |       0.0643271 |           0.123361  |         0.0254201 |      0.69155  |   0.0237964 |   0.223267 | 0.0341282  |
| repair_keepflag        | B        |         0.399271  |       0.0694225 |           0.125182  |         0.0255798 |      0.682348 |   0.0310437 |   0.2631   | 0.0199328  |
| repair_keepflag        | B_E5     |         0.431463  |       0.084503  |           0.108541  |         0.0222668 |      0.698326 |   0.024053  |   0.268642 | 0.0137891  |
| value_dropped_keepflag | A        |         0.315708  |       0.0861386 |           0.0922768 |         0.016898  |      0.606911 |   0.04398   |   0.189611 | 0.0221421  |
| value_dropped_keepflag | B        |         0.365089  |       0.0770965 |           0.115699  |         0.0189316 |      0.665967 |   0.0447432 |   0.253781 | 0.0371321  |
| value_dropped_keepflag | B_E5     |         0.413882  |       0.0941079 |           0.112817  |         0.0160848 |      0.675969 |   0.0365066 |   0.272099 | 0.0260134  |

---

## Stage X3: Text Structure & Permutation Audit
### Cross-Protocol Permutation Drops
| budget   |   vr_aligned_rho |   vr_aligned_sd |   cg_aligned_rho |   cg_aligned_sd |   aligned_gap |   vr_permuted_rho |   vr_permuted_sd |   cg_permuted_rho |   cg_permuted_sd |   permuted_gap |   vr_drop |    cg_drop |
|:---------|-----------------:|----------------:|-----------------:|----------------:|--------------:|------------------:|-----------------:|------------------:|-----------------:|---------------:|----------:|-----------:|
| B        |         0.571637 |       0.0106066 |         0.375219 |       0.0461447 |      0.196418 |          0.560586 |        0.0113778 |          0.373804 |        0.054746  |      0.186782  | 0.0110507 | 0.00141512 |
| B_E5     |         0.495773 |       0.0140734 |         0.412777 |       0.0561047 |      0.082996 |          0.483863 |        0.0131072 |          0.400669 |        0.0561448 |      0.0831939 | 0.0119103 | 0.0121083  |

### Pairwise Cosine Text Similarity Diagnostic (VR Fold 0)
| diagnostic      | tercile   |   n_videos |   sim_min |   sim_max |   median_max_sim_same |   median_max_sim_other |   tercile_rho |
|:----------------|:----------|-----------:|----------:|----------:|----------------------:|-----------------------:|--------------:|
| tercile_eval    | low       |        608 |  0.818439 |  0.901346 |              0.888406 |               0.912084 |      0.312849 |
| tercile_eval    | mid       |        607 |  0.901349 |  0.926964 |              0.913599 |               0.918228 |      0.471971 |
| tercile_eval    | high      |        608 |  0.927007 |  1        |              0.94886  |               0.9305   |      0.606644 |
| overall_medians | all       |       1823 |  0.818439 |  1        |              0.913599 |               0.919723 |      0.479486 |

---

## Stage X4: Fixed-Lag Growth Targets
| target   | budget   |   n_videos |   n_creators |   mean_n_test_videos |   pooled_rho_mean |   pooled_rho_sd |   centered_rho_mean |   centered_rho_sd |   ndcg10_mean |   ndcg10_sd |   p10_mean |    p10_sd |
|:---------|:---------|-----------:|-------------:|---------------------:|------------------:|----------------:|--------------------:|------------------:|--------------:|------------:|-----------:|----------:|
| G24      | A        |       9009 |          384 |               1800.4 |          0.272545 |       0.0253962 |          0.0473507  |         0.0372421 |      0.443431 |   0.0313085 |   0.180436 | 0.019537  |
| G24      | B        |       9009 |          384 |               1800.4 |          0.459842 |       0.0272387 |          0.0525949  |         0.0163839 |      0.531546 |   0.0109767 |   0.233892 | 0.0322096 |
| G24      | B_E5     |       9009 |          384 |               1800.4 |          0.456803 |       0.0154516 |          0.0443626  |         0.0143538 |      0.524779 |   0.0505119 |   0.187091 | 0.0177656 |
| G48      | A        |       1889 |          250 |                414.2 |          0.120587 |       0.0555463 |          0.0694841  |         0.071664  |      0.35986  |   0.0721743 |   0.164846 | 0.043371  |
| G48      | B        |       1889 |          250 |                414.2 |          0.189645 |       0.0462102 |          0.0533187  |         0.0335775 |      0.409708 |   0.0954104 |   0.182592 | 0.0256704 |
| G48      | B_E5     |       1889 |          250 |                414.2 |          0.207306 |       0.0662831 |          0.00166983 |         0.0375774 |      0.421607 |   0.102327  |   0.197101 | 0.0249547 |

---

## Consolidated Follow-Up Contrasts (X1, X2, X4)
| experiment   | target   | budget   | contrast                          | metric       |   diff_seed_means |   bootstrap_mean_delta |   ci_95_lower |   ci_95_upper |
|:-------------|:---------|:---------|:----------------------------------|:-------------|------------------:|-----------------------:|--------------:|--------------:|
| X1           | y1       | A        | F1_minus_F0                       | pooled_rho   |      -0.000112585 |            0.0829152   |   0.0492681   |    0.115582   |
| X1           | y1       | A        | F1_minus_F0                       | centered_rho |      -0.0365555   |            0.00467566  |  -0.0209071   |    0.0332696  |
| X1           | y1       | A        | F1_minus_F0                       | ndcg10       |       0.00757195  |            0.035349    |  -0.0150344   |    0.0835053  |
| X1           | y1       | A        | F1_minus_F0                       | p10          |       0.0409046   |            0.0568949   |   0.00680891  |    0.105089   |
| X1           | y1       | A        | F1_minus_F3                       | pooled_rho   |       0.22903     |            0.234861    |   0.163671    |    0.301827   |
| X1           | y1       | A        | F1_minus_F3                       | centered_rho |       0.0685181   |            0.068684    |   0.036323    |    0.103346   |
| X1           | y1       | A        | F1_minus_F3                       | ndcg10       |       0.0672561   |            0.0756358   |   0.0357239   |    0.116406   |
| X1           | y1       | A        | F1_minus_F3                       | p10          |       0.0744677   |            0.079864    |   0.0457966   |    0.11422    |
| X1           | y1       | A        | F2_minus_F1                       | pooled_rho   |       0.0453717   |            0.0465472   |   0.0305635   |    0.0632543  |
| X1           | y1       | A        | F2_minus_F1                       | centered_rho |       0.0218863   |            0.0221324   |   0.00398753  |    0.0421133  |
| X1           | y1       | A        | F2_minus_F1                       | ndcg10       |       0.0919083   |            0.0982443   |   0.0583608   |    0.137054   |
| X1           | y1       | A        | F2_minus_F1                       | p10          |       0.033581    |            0.0485837   |   0.00333695  |    0.096091   |
| X2           | y1       | A        | flag_minus_value_dropped_keepflag | pooled_rho   |       0.0456533   |            0.0468015   |   0.0309275   |    0.063674   |
| X2           | y1       | A        | flag_minus_value_dropped_keepflag | centered_rho |       0.0219445   |            0.0223398   |   0.00426389  |    0.042478   |
| X2           | y1       | A        | flag_minus_value_dropped_keepflag | ndcg10       |       0.0888189   |            0.0963171   |   0.0568117   |    0.135444   |
| X2           | y1       | A        | flag_minus_value_dropped_keepflag | p10          |       0.0346975   |            0.0483801   |   0.00335076  |    0.0951897  |
| X2           | y1       | B        | flag_minus_value_dropped_keepflag | pooled_rho   |       0.0230069   |            0.0219592   |   0.00648422  |    0.038189   |
| X2           | y1       | B        | flag_minus_value_dropped_keepflag | centered_rho |      -0.00191222  |           -0.00158779  |  -0.0145043   |    0.0111402  |
| X2           | y1       | B        | flag_minus_value_dropped_keepflag | ndcg10       |       0.0137535   |            0.0175885   |   0.000180013 |    0.0364646  |
| X2           | y1       | B        | flag_minus_value_dropped_keepflag | p10          |       0.0116097   |            0.0141381   |  -0.0138592   |    0.0446936  |
| X2           | y1       | B_E5     | flag_minus_value_dropped_keepflag | pooled_rho   |       0.0122072   |            0.0131927   |   0.000249635 |    0.0272716  |
| X2           | y1       | B_E5     | flag_minus_value_dropped_keepflag | centered_rho |      -0.00657329  |           -0.00560098  |  -0.0190599   |    0.00742453 |
| X2           | y1       | B_E5     | flag_minus_value_dropped_keepflag | ndcg10       |       0.0210642   |            0.0237924   |   0.00378954  |    0.0454879  |
| X2           | y1       | B_E5     | flag_minus_value_dropped_keepflag | p10          |       0.00413748  |            0.00725124  |  -0.0204324   |    0.0340457  |
| X2           | y1       | A        | value_dropped_keepflag_minus_drop | pooled_rho   |       0.228748    |            0.234607    |   0.163092    |    0.30133    |
| X2           | y1       | A        | value_dropped_keepflag_minus_drop | centered_rho |       0.0684599   |            0.0684767   |   0.0358585   |    0.103279   |
| X2           | y1       | A        | value_dropped_keepflag_minus_drop | ndcg10       |       0.0703455   |            0.0775629   |   0.0376931   |    0.117766   |
| X2           | y1       | A        | value_dropped_keepflag_minus_drop | p10          |       0.0733512   |            0.0800676   |   0.0453928   |    0.115131   |
| X2           | y1       | B        | value_dropped_keepflag_minus_drop | pooled_rho   |       0.141902    |            0.144212    |   0.0919863   |    0.193535   |
| X2           | y1       | B        | value_dropped_keepflag_minus_drop | centered_rho |       0.0577879   |            0.0576605   |   0.0326882   |    0.0843487  |
| X2           | y1       | B        | value_dropped_keepflag_minus_drop | ndcg10       |       0.0428986   |            0.0464544   |   0.0090884   |    0.0817716  |
| X2           | y1       | B        | value_dropped_keepflag_minus_drop | p10          |       0.033661    |            0.0365048   |  -0.0167873   |    0.0825994  |
| X2           | y1       | B_E5     | value_dropped_keepflag_minus_drop | pooled_rho   |       0.0926075   |            0.0953098   |   0.0540122   |    0.135508   |
| X2           | y1       | B_E5     | value_dropped_keepflag_minus_drop | centered_rho |       0.0477803   |            0.0471519   |   0.0235477   |    0.0723468  |
| X2           | y1       | B_E5     | value_dropped_keepflag_minus_drop | ndcg10       |       0.0215311   |            0.0237357   |  -0.00781713  |    0.0543154  |
| X2           | y1       | B_E5     | value_dropped_keepflag_minus_drop | p10          |       0.0246983   |            0.0164677   |  -0.0234487   |    0.0539677  |
| X2           | y1       | A        | repair_keepflag_minus_flag        | pooled_rho   |       0.00904433  |            0.00942502  |  -0.000421798 |    0.0197035  |
| X2           | y1       | A        | repair_keepflag_minus_flag        | centered_rho |       0.00913963  |            0.0087634   |  -0.000998965 |    0.018783   |
| X2           | y1       | A        | repair_keepflag_minus_flag        | ndcg10       |      -0.00417956  |           -0.000525195 |  -0.01054     |    0.00982538 |
| X2           | y1       | A        | repair_keepflag_minus_flag        | p10          |      -0.0010418   |            0.000582566 |  -0.0133821   |    0.0138896  |
| X2           | y1       | B        | repair_keepflag_minus_flag        | pooled_rho   |       0.011175    |            0.0115776   |   0.00334407  |    0.0203775  |
| X2           | y1       | B        | repair_keepflag_minus_flag        | centered_rho |       0.011395    |            0.0113789   |   0.00161606  |    0.0208131  |
| X2           | y1       | B        | repair_keepflag_minus_flag        | ndcg10       |       0.0026271   |           -0.000194142 |  -0.00973211  |    0.00891772 |
| X2           | y1       | B        | repair_keepflag_minus_flag        | p10          |      -0.00229016  |           -0.0044157   |  -0.0217403   |    0.0137449  |
| X2           | y1       | B_E5     | repair_keepflag_minus_flag        | pooled_rho   |       0.0053734   |            0.00506891  |  -0.00405645  |    0.0145554  |
| X2           | y1       | B_E5     | repair_keepflag_minus_flag        | centered_rho |       0.00229779  |            0.00239835  |  -0.00792826  |    0.0126257  |
| X2           | y1       | B_E5     | repair_keepflag_minus_flag        | ndcg10       |       0.00129239  |           -0.00258087  |  -0.0181419   |    0.0119669  |
| X2           | y1       | B_E5     | repair_keepflag_minus_flag        | p10          |      -0.00759499  |           -0.00424507  |  -0.024652    |    0.0163743  |
| X4_G24       | G24      | B        | B_minus_A                         | pooled_rho   |       0.187297    |            0.19193     |   0.144395    |    0.237785   |
| X4_G24       | G24      | B        | B_minus_A                         | centered_rho |       0.00524429  |            0.0037008   |  -0.0329565   |    0.0393694  |
| X4_G24       | G24      | B        | B_minus_A                         | ndcg10       |       0.0881151   |            0.10349     |   0.0583834   |    0.147884   |
| X4_G24       | G24      | B        | B_minus_A                         | p10          |       0.0534554   |            0.0503559   |   0.00221915  |    0.0969239  |
| X4_G24       | G24      | B_E5     | B_E5_minus_B                      | pooled_rho   |      -0.00303894  |           -0.00264047  |  -0.0245354   |    0.0192236  |
| X4_G24       | G24      | B_E5     | B_E5_minus_B                      | centered_rho |      -0.0082323   |           -0.00759889  |  -0.0324084   |    0.0162262  |
| X4_G24       | G24      | B_E5     | B_E5_minus_B                      | ndcg10       |      -0.00676779  |           -0.00969226  |  -0.041765    |    0.022582   |
| X4_G24       | G24      | B_E5     | B_E5_minus_B                      | p10          |      -0.0468004   |           -0.0300361   |  -0.0631238   |    0.00606671 |
| X4_G48       | G48      | B        | B_minus_A                         | pooled_rho   |       0.0690574   |            0.0716289   |  -0.0187125   |    0.150088   |
| X4_G48       | G48      | B        | B_minus_A                         | centered_rho |      -0.0161654   |           -0.00916357  |  -0.071774    |    0.0542738  |
| X4_G48       | G48      | B        | B_minus_A                         | ndcg10       |       0.049848    |            0.0708642   |  -0.00771944  |    0.145232   |
| X4_G48       | G48      | B        | B_minus_A                         | p10          |       0.0177459   |            0.0441117   |  -0.0271955   |    0.112362   |
| X4_G48       | G48      | B_E5     | B_E5_minus_B                      | pooled_rho   |       0.0176612   |            0.0210869   |  -0.0561002   |    0.101275   |
| X4_G48       | G48      | B_E5     | B_E5_minus_B                      | centered_rho |      -0.0516489   |           -0.0405996   |  -0.094195    |    0.0119255  |
| X4_G48       | G48      | B_E5     | B_E5_minus_B                      | ndcg10       |       0.0118988   |           -0.0268997   |  -0.10321     |    0.0502721  |
| X4_G48       | G48      | B_E5     | B_E5_minus_B                      | p10          |       0.0145094   |           -0.0272888   |  -0.101323    |    0.0516616  |

---

## Limitations
1. Primary evaluations reflect pooled cross-creator rank association. Creator-centered evaluations (E4) remain substantially smaller (~0.10) with paired bootstrap intervals including zero for top-tail retrieval (NDCG@10%, P@10%).
2. The operational cause of zero-coded durations remains UNVERIFIED: while photo URLs are 100% zero-coded (383/383), the platform origin and meaning of the remaining zero values among video URLs are not verified.
3. Machine-derived hook descriptors and Doubao outputs are completely quarantined and excluded from this benchmark.
4. Stage X3 evaluated 3 permutation seeds (0, 1, 2) instead of the frozen 5 seeds as an approved runtime deviation to keep execution under 45 minutes.
5. Post-publication growth targets (X4) evaluate retrospective view velocity across differing exposure durations; G24 evaluates variable intervals $\ge 24\text{ h}$ and G48 evaluates the 42–54 h window, using first-snapshot features and later scrape outcomes.

## Reproduction Command
```bash
python paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py --stage all
```