---
title: STAGE_A_GATE_REVIEW
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/stage-a-gate-review
---

# Stage A Scientific Gate Review

**Decision:** PASS_WITH_LIMITATIONS for the confirmatory creator-disjoint benchmark.

## Gate Answers

- **A. Lineage frozen?** Yes, for the retained repository cohort only: 7,046 rows from the two authoritative raw CSVs. The 9,114-row source snapshot and 2,068 row-level exclusion records are absent.
- **B. Authoritative cohort?** Pooled `training_data.csv` (5,819) + `streaming_data.csv` (1,227), with unique `vid_id` values and 358 creators.
- **C. Authoritative target?** `engagement_velocity_v1`: `log1p(min(weighted interactions, train-only q99) / max(age_hours, 1))`, with weights views=1, likes=3, comments=5, shares=7, saves=4 and train-only share imputation.
- **D. What does it measure?** Retrospective, scrape-age-normalized weighted engagement accumulation; it is not early virality, fixed-horizon response, or inherent viral potential.
- **E. Publication-observable features?** Six metadata/time fields plus caption/hashtag text transformed fold-locally. Hook fields are first-five-second early-observation descriptors, not zero-second metadata.
- **F. Exclusions?** `music_nused`, creator profile/history counts, target components, observed age, unknown-timing audio/topic fields, and diagnostic-only `hashtag_count`.
- **G. Creator-disjoint evaluation meaningful?** Yes, and required: nominal train/stream files share 322 creators. GroupShuffleSplit partitions have zero creator overlap.
- **H. Target-age dependence manageable?** Only with explicit age-regime reporting and cautious interpretation. Median ages differ (train 543h; stream 990h), and pooled age-target Spearman is about -0.325; no fixed-horizon labels exist.
- **I. Fatal leakage?** No fatal blocker for a bounded benchmark, but cross-creator normalized text and shared music-ID collisions remain. Perceptual media/audio checks are unavailable, so content disjointness is incomplete.
- **J. Working question survives?** Yes, narrowed to predictive association with retrospective engagement velocity among unseen creators, with information-budget and age-regime limitations stated.

## Required Interpretation Constraints

Benchmark results must not be called early prediction, causal hook effectiveness, or viral-potential estimation. Any text/hook increment is predictive association under the stated cohort and observation window.