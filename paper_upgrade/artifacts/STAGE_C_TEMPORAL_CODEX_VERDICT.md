---
title: STAGE_C_TEMPORAL_CODEX_VERDICT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/stage-c-temporal-codex-verdict
---

## Official review verdict: NOT_FEASIBLE for clean chronological benchmarking

The submitted audit is internally consistent and scientifically useful as a support/feasibility diagnostic, but it does not establish a valid chronological predictive benchmark because posting time is nearly identical to observed video age:

- Pearson(post time, age) = −0.9998
- Spearman(post time, age) = −0.9933

### Verified from the submitted table

- Partition arithmetic is correct for all cutoffs: train + test + dropped = 7,046.
- Retained counts and percentages are correct.
- Creator accounting is exact: train creators + unseen test creators = 358.
- `overlap_creators = 0` and `creator_leakage_in_test = 0` for all three candidates.
- Creator concentration increases materially from JUN01 to JUN15.
- OOV, missingness, topic-shift, and age-shift values are internally coherent with the reported partitions.
- JUN01 has the strongest statistical support: 1,820 test videos, 92 unseen creators, top-5 share 7.03%, Gini 0.1231.

### Scientific qualification

The support analysis supports JUN01 as the best available partition. However, the confounding analysis prevents interpreting model degradation or accuracy differences as temporal generalization.

The reports overstate one point: reduced age denominators do not mechanically guarantee an upward target shift. The target also depends on accumulated interactions and engagement dynamics. This is visible in the submitted results:

- JUN01 test median target: 4.1468 vs. train 3.9852
- JUN10 test median target: 3.5672 vs. train 4.2774
- JUN15 test median target: 3.2123 vs. train 4.4187

Therefore, replace claims such as “mechanistically guarantees target inflation” with:

> Chronological partitioning induces a severe and systematic observation-age shift. Because the target is age-normalized, target distributions and model errors are not identifiable as temporal drift independently of unequal post-scrape maturation.

## Decision

Stage C chronological benchmarking is classified as **NOT_FEASIBLE as a clean forecasting or temporal-drift evaluation**.

Do not report model performance from these splits as causal evidence of temporal degradation or generalization to future content.

The following may be retained:

- JUN01 as the primary descriptive support partition.
- JUN10 as an optional sensitivity partition.
- JUN15 only as a borderline descriptive analysis, not a recommended benchmark.

Any future benchmark should use an age-controlled design, such as a fixed post-publication observation window or age-matched landmark target. The audit should be accepted after revising the target-inflation language and explicitly labeling the proposed chronological splits as exploratory, unequal-observation-window stress tests.