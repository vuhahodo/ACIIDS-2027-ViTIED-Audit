---
title: TARGET_VALIDITY_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/target-validity-report
---

# Target Validity and Target-Age Report (TASK_A04)

Generated (UTC): 2026-09-30T02:38:05.806574+00:00

## Formula Verification

The exact approved implementation was verified in both `viralscore_full/01_target_construction.py` and `viralscore_full/08_full_creator_disjoint_pipeline.py`.

`weighted_interaction = 1·views + 3·likes + 5·comments + 7·shares + 4·saves`

`target = ln(1 + min(weighted_interaction, train_p99) / max(vid_existtime_hrs, 1))`

- Train-only share imputation: median `vid_nshare` = **16**; applied to train and stream missing shares.
- Train-only winsorization: weighted-interaction p99 cap = **6.78815e+06**; applied to train, stream, and pooled descriptive calculations.
- Missing `vid_nsave` and `vid_ncomment` follow the implementation's `fillna(0)` behavior.
- Rows with missing required inputs remain in the audit and are counted; no rows are dropped.

## Row Reconciliation and Missingness

- Train: **5819** rows; stream: **1227** rows; pooled: **7046** rows.
- Missing shares: train 0, stream 181, pooled 181.
- Videos younger than 24 hours: train 0, stream 0, pooled 0.

## Age Quantiles (hours)

| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 40.419 | 81.636 | 126.381 | 270.013 | 543.357 | 1204.472 | 5270.191 | 9934.490 | 15335.198 |
| stream | 30.830 | 56.419 | 65.410 | 354.012 | 990.407 | 2206.875 | 8828.401 | 14448.712 | 22403.624 |
| pooled | 30.830 | 64.405 | 103.709 | 272.816 | 596.352 | 1372.456 | 6142.033 | 10957.120 | 22403.624 |

## Target Quantiles

| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 0.0056 | 0.0690 | 0.4039 | 2.6713 | 4.7109 | 6.1068 | 8.1711 | 9.4512 | 10.8844 |
| stream | 0.0346 | 0.0695 | 0.2655 | 2.3288 | 4.0903 | 5.7877 | 8.1209 | 8.9605 | 10.0567 |
| pooled | 0.0056 | 0.0689 | 0.3639 | 2.5959 | 4.5984 | 6.0719 | 8.1622 | 9.4259 | 10.8844 |

## Weighted-Interaction Quantiles

| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 31.000 | 186.180 | 525.000 | 8330.000 | 73620.000 | 224113.000 | 1684467.900 | 6774814.840 | 6788146.220 |
| stream | 112.000 | 213.780 | 403.200 | 6098.000 | 66715.000 | 247223.000 | 2199636.000 | 6231534.660 | 6788146.220 |
| pooled | 31.000 | 196.000 | 506.250 | 7912.000 | 72408.500 | 226532.250 | 1824593.500 | 6754817.771 | 6788146.220 |

## Preregistered Age Bins

Bins were defined before outcome comparison: `<48h`, `48-168h`, `168-720h`, and `>720h`. The sample contains no <24h videos, but the first bin is retained to expose the support limitation.

| Scope | Bin | n | Age median | Target mean | Target median | Target SD | Missing shares |
|---|---|---:|---:|---:|---:|---:|---:|
| train | <48h | 2 | 43.67277777777778 | 7.909466469543323 | 7.909466469543323 | 0.42588597538722384 | 0 |
| train | 48-168h | 653 | 130.21083333333334 | 4.8051188346113545 | 4.801904254553545 | 2.4148301686776863 | 0 |
| train | 168-720h | 2850 | 371.9690277777778 | 5.081320884463169 | 5.3073328658764165 | 2.156175118316998 | 0 |
| train | >720h | 2314 | 1495.6293055555554 | 3.592864854326919 | 3.8952112146237057 | 2.2781565926432417 | 0 |
| stream | <48h | 4 | 33.485 | 7.747523048804292 | 7.800389841881838 | 0.778981557597485 | 0 |
| stream | 48-168h | 251 | 88.66944444444445 | 4.880674487382611 | 4.617410959531958 | 2.4018170214168486 | 57 |
| stream | 168-720h | 213 | 521.2966666666666 | 4.490763414692488 | 4.362589984697385 | 2.2734533003294777 | 20 |
| stream | >720h | 759 | 1780.576111111111 | 3.734988311961777 | 3.9481910591468283 | 2.3051362233226897 | 104 |
| pooled | <48h | 6 | 37.65236111111111 | 7.801504189050636 | 7.909466469543323 | 0.6382449729202861 | 0 |
| pooled | 48-168h | 904 | 115.9525 | 4.826097229352044 | 4.76587894524612 | 2.410132765535599 | 57 |
| pooled | 168-720h | 3063 | 380.8908333333333 | 5.040253714675 | 5.261809488419298 | 2.1693579955826503 | 20 |
| pooled | >720h | 3073 | 1561.3397222222222 | 3.627967914640896 | 3.9099822033640974 | 2.2852958970261965 | 104 |

## Age–Target Association

| Scope | Spearman(age, target) |
|---|---:|
| train | -0.31938390780263143 |
| stream | -0.33771571796582517 |
| pooled | -0.3253134705458155 |

This is a descriptive association. Because the target divides by observed lifetime age, it does not validate fixed-horizon forecasting or remove lifecycle confounding.

## Saved Weight-Sensitivity Evidence

The saved weight-sensitivity CSVs were read but not rerun. Their small changes in rank correlation establish only sensitivity to the tested weights, not construct validity. Full row-level values are in `TARGET_VALIDITY_REPORT.csv`.

## Early-Prediction Limitation

The current data cannot support early virality or fixed-horizon forecasting: target age is measured at scrape time, the minimum observed age is above 24 hours, and there are no longitudinal interaction snapshots at fixed post-publication horizons. The outcome must be described as retrospective engagement velocity.

## Limitations

- The weighted coefficients are hand-specified and not externally construct-validated.
- Winsorization and share imputation stabilize computation but do not establish that the target measures virality.
- Age and posting time are entangled because all outcomes were observed near a later scrape date.
- No model fitting or inferential comparison was performed in TASK_A04.

Detailed descriptive records are in `TARGET_VALIDITY_REPORT.csv`.