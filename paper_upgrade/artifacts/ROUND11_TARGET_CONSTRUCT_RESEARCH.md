---
title: ROUND11_TARGET_CONSTRUCT_RESEARCH
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round11-target-construct-research
---

# Round 11 — Target construct research (2026-10-20)

## Verdict

The existing 1/3/5/7/4 target is mathematically reproducible, but its weights
have no validated user-utility, retention, or business-cost interpretation.
Empirically it behaves almost exactly like age-normalized views. It is defensible
only as an **author-defined, views-dominated retrospective reach proxy**.
It must not be called a verified virality, viewer-satisfaction, or general
engagement ground truth. This study is post-hoc and **does not change** the
frozen ACIIDS target, splits, family-adjusted tests, or submission manuscript.

## Sources and protocol

- Source cohort: 7,046 selected ViTIED videos, 358 creators. Reuse the exact
  five creator-disjoint outer split manifest and Budget B/D feature builder from
  `task_b12_upgraded_benchmark.py`; every TF-IDF, SVD, imputer, missing-share
  median, and target cap is fitted only on the outer training creators.
- Same CatBoost regressor for all target/model contrasts: 500 iterations,
  depth 6, learning rate 0.05, RMSE. No scrape-time engagement, follower
  count, or age is included among input features. Predictions are scored on
  the corresponding held-out creators.
- Targets: original weighted capped score; uncapped
  `log1p(views/max(age_hours,1))`; the same view rate with a train-99th-percentile
  count cap; and train-capped `log1p((likes+comments+shares+saves)/max(views,1))`.
  The cap comparison separates removal of weights from removal of winsorization.
- Paired D–B Spearman intervals use 1,000 creator-cluster bootstrap draws,
  sampling the **same creator IDs across their appearances in all five seeds**.
  Intervals are descriptive and unadjusted for searching across target variants.
  The five overlapping outer splits are not independent datasets.
- The original weighted target's CatBoost B/D predictions reproduce
  `UPGRADED_BENCHMARK_METRICS.csv` **exactly** (maximum absolute Spearman
  difference 0.0). This validates pipeline alignment, not target validity.

## Label audit

| Outcome compared with weighted target | Mean held-out Spearman of labels | Mean top-10% overlap | Mean Spearman with video age |
|---|---:|---:|---:|
| Uncapped views/age | 0.9989 | 0.9725 | −0.3198 |
| Capped views/age | 0.9989 | 0.9725 | −0.3203 |
| Interactions/views | 0.0910 | 0.1511 | −0.1677 |

Views account for a median **91.0%** of the weighted numerator (10th percentile
77.9%); only 66/7,046 videos have views contributing under half. Counts have
181 missing shares in the selected pool. Age ranges from 30.8 to 22,403.6
hours (median 596.4). Dividing one cumulative snapshot by age estimates an
average since publication and does **not** reconstruct the content's view
trajectory or remove all age/cohort/exposure bias.

On the 6,949-video previously defined later-growth cohort, the five held-out
folds show mean Spearman 0.5766 between the original snapshot target and
observed subsequent interval view growth; views/age gives 0.5736. These are
descriptive comparisons, **not independent ground-truth validation**: both
labels share the final view count, first scrape ages differ, and follow-up
intervals are not a fixed time since publication.

## Matched model refits

| Target | CatBoost B pooled ρ | CatBoost D pooled ρ | Paired D–B Δρ, 95% creator-bootstrap CI | B/D macro within-creator pair accuracy | B/D P@Top-10%* |
|---|---:|---:|---:|---:|---:|
| Weighted original | 0.3643 | 0.4108 | +0.04659 [+0.02354,+0.07004] | 0.5341 / 0.5319 | 0.3274 / 0.3120 |
| Uncapped views/age | 0.3581 | 0.4044 | +0.04635 [+0.02266,+0.06936] | 0.5307 / 0.5281 | 0.3157 / 0.3147 |
| Capped views/age | 0.3582 | 0.4040 | +0.04585 [+0.02274,+0.06970] | 0.5287 / 0.5304 | 0.3114 / 0.3063 |
| Interactions/views | 0.2053 | 0.2130 | +0.00763 [−0.02597,+0.04437] | 0.5104 / 0.5105 | 0.1318 / 0.1176 |

\* P@Top-10% is a descriptive top-K overlap from each held-out seed; no new
cluster interval or multiplicity-adjusted test was computed for these rows.
The label definitions change what “top 10%” means, so absolute P@Top-10%
values across different targets are **not** a like-for-like quality comparison.

The paired difference between the *views/age* D–B gain and the *weighted*
D–B gain is −0.00023, 95% CI [−0.01032,+0.00892]. Thus there is no evidence
here that the arbitrary weights materially alter the reported pooled descriptor
increment; the interval does not prove exact equivalence. Neither target shows
a demonstrated within-creator pair-accuracy improvement from Budget D.

The separate source-panel experiment had D–B +0.0184, creator-bootstrap CI
[+0.0037,+0.0335] for later scrape-to-scrape view growth, but this is a
different post-hoc cohort/outcome; do not combine its p-value or CI with this
table or claim a fixed 24/48-hour post-publication forecast.

## Research decision

1. **ACIIDS benchmark:** leave the declared weighted primary target and
   statistical family frozen. Its abstract already discloses the
   views-dominated proxy. Consider changing only the language/title to
   “retrospective reach ranking” in a future editorial pass; do not silently
   replace this paper's primary results with post-hoc target refits.
2. **New method study:** preregister uncapped `log1p(views/max(age_hours,1))`
   as the primary *age-normalized cumulative reach* target. This removes
   unsupported utility weights and artificial top-end count ties. Keep
   interactions/views as a **separate conditional-response task**, not a
   component added to reach. Use later observed view growth as a distinct
   sensitivity outcome, with unequal initial ages and count revisions reported.
3. **Viral/fixed-horizon claim:** do not make one without a cohort observed at
   defined post-publication horizons. A relative top-decile label is only
   “high reach in this evaluated cohort,” not platform-defined virality.
   Score comparisons with other papers require the same target, features,
   split unit, and observation-time budget. This reused cohort is exploratory;
   it cannot supply independent confirmation for a new SOTA claim.

Related primary sources: the official
[ViTIED dataset](https://github.com/dthn-anna/ViTIED) documents repeated
snapshot collection; the independent Vietnamese
[two-tiered TikTok benchmark](https://github.com/UngHoangLong/A-Two-Tiered-Vietnamese-Benchmark-Dataset-for-TikTok-Engagement-Prediction-in-the-Cosmetics-Sector)
uses interactions/views for a different engagement-rate task;
[SnapUGC](https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/07122.pdf)
uses viewing behavior for continuation/retention; and the
[PVLDB horizon study](https://www.vldb.org/pvldb/vol15/p841-karamshuk.pdf)
distinguishes observation time from a defined future outcome horizon.

## Reproduction

`python paper_upgrade/benchmark_scripts/task_b62_target_research.py --bootstrap 1000`

Outputs: `target_research_round11/target_construct.csv`, `seed_metrics.csv`,
`predictions.csv`, `paired_creator_bootstrap.csv`, and `protocol.json`.
Unit tests: `python -m unittest discover -s paper_upgrade/benchmark_scripts -p test_task_b62_target_research.py`.
The analysis completed locally on CPU. Kaggle credentials were **not** used,
uploaded, or copied into the workspace; a GPU would not improve this
small tabular target audit.