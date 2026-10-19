---
title: SOTA_PHASE1_PILOT_AND_DATA_DECISION
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-phase1-pilot-and-data-decision
---

# Phase 1 decision: creator-relative and tail-ranking pilot

Date: 2026-10-19. This is a new exploratory study, outside the manuscript's
12/36-test families. It does not change the ACIIDS submission or frozen results.

## Decision

The best next research path is a **creator-relative, exposure-aware multimodal
ranker**, tested on a prospective cohort with outcomes at a common age after
publication. The current repo can test ranking objectives but cannot validate
real audiovisual understanding, viewer retention, or platform exposure.

The first pilot shows that a within-creator ranking objective can recover some
relative ordering signal. It does **not** solve top-decile retrieval. Therefore,
the next stage is not to claim SOTA from this pilot or optimize an ensemble on
the five held-out splits. It is to acquire a stronger outcome and content panel,
then learn and evaluate the global, within-creator, and tail objectives jointly.

## VN-ViTIED-Hook pilot protocol

Script: `paper_upgrade/benchmark_scripts/task_b33_creator_tail_pilot.py`.
Run: `python paper_upgrade/benchmark_scripts/task_b33_creator_tail_pilot.py`.

- Five frozen creator-disjoint seeds: 42, 123, 456, 789, 1010.
- Source-recovered duration sensitivity: replace only the 919 recoverable
  zero-coded durations, exactly as in Round 8. Frozen Round 8 CatBoost B/D
  predictions are the paired comparators; train targets are recomputed using
  the outer-training cap and checked against frozen held-out targets.
- Inputs: Budget D's six metadata, 20 fold-fitted text, and 14 machine
  descriptor columns. Creator ID is only a group label, never an input.
- `within_pairlogit`: CatBoost PairLogit, 500 trees, depth six; automatically
  generated pairs are confined to videos of one training creator.
- `global_tail`: CatBoost binary classifier, 500 trees, depth six; the positive
  class is above the *outer-training* 90th percentile of the primary target.
- `fixed_fusion`: 0.50 baseline D + 0.25 within-pair ranker + 0.25 tail head,
  after per-test-batch percentile scaling of each score. The weights were fixed
  before the five held-out results were inspected. This is a batch-ranking
  procedure; a single-video deployment would need train-calibrated score maps.
- Metrics match the existing repo: pooled Spearman, creator-centered pooled
  Spearman, NDCG@Top-10% of videos, and P@Top-10% of videos.

Mean held-out scores across five splits:

| Model | Pooled rho | Creator-centered rho | NDCG@Top-10% | P@Top-10% |
|---|---:|---:|---:|---:|
| Budget B | 0.31707 | 0.10494 | 0.69639 | 0.28415 |
| Budget D | 0.34560 | 0.09738 | 0.69023 | 0.27910 |
| Within PairLogit | 0.22412 | 0.13335 | 0.63965 | 0.20216 |
| Global tail classifier | 0.30219 | 0.08750 | 0.69786 | 0.30041 |
| Fixed fusion | 0.36310 | 0.11969 | 0.69854 | 0.29504 |

The 500-draw paired creator-cluster bootstrap samples the 241 distinct
held-out creators jointly across their appearances in all five seeds.
Script: `task_b34_creator_tail_inference.py`; row-level predictions and all
20 contrast intervals are in `creator_tail_pilot/`.

| Contrast | Delta creator-centered rho [95% CI] | Delta NDCG@Top-10% [95% CI] |
|---|---:|---:|
| PairLogit - D | +0.03598 [+0.00115,+0.07474] | -0.05058 [-0.09803,-0.00566] |
| Fusion - D | +0.02231 [+0.00484,+0.03709] | +0.00831 [-0.00878,+0.03019] |
| Fusion - B | +0.01475 [-0.00906,+0.03751] | +0.00215 [-0.02300,+0.02714] |

Fusion minus D pooled rho is +0.01749, CI [-0.00044,+0.03349]; P@Top-10%
is +0.01594, CI [-0.00455,+0.03669]. The component ablation is informative:
adding only 25% PairLogit to 75% D gives a centered-rho gain +0.01987,
CI [+0.00867,+0.03099], but NDCG gain +0.00113, CI [-0.01407,+0.01928].
Adding only the tail head gives P@Top-10% +0.01698, CI [-0.00352,+0.03461],
and centered rho -0.00264, CI [-0.01311,+0.00716].

Among creator/seed groups with at least 10 held-out videos, descriptive mean
per-creator Spearman is B 0.1020, D 0.0937, PairLogit 0.1199, and fusion
0.1070 (335 creator-seed groups; repeated creators are not independent).

**Interpretation:** The pairwise objective moves the intended within-creator
metric, at a large cost to pooled ranking and tail retrieval. Fixed fusion
partly repairs that tradeoff, but its within-creator increment over B and its
tail increments over both B and D remain unresolved. The pilot is not a new
algorithmic contribution or evidence of SOTA. It is an objective-alignment
feasibility result. Intervals are exploratory, based on 500 draws, with no
multiplicity adjustment or independent confirmation. The retrospective target,
model-generated descriptors, and 2,702 persistently zero-coded durations
remain limitations.

## External dataset acquisition and integration

### KuaiRand-Pure: acquired, checked, and adapted

Official source: https://zenodo.org/records/10439422 ; dataset documentation:
https://github.com/chongminggao/KuaiRand . The 47,432,272-byte archive is
under ignored `paper_upgrade/external_data/KuaiRand-Pure/`. Its MD5 is
`0820331067a3784d9691136f772b35a7`, equal to the publisher's value.
The included license is CC BY-SA 4.0. Recreate the video-level audit and
author-disjoint manifest with:

`python paper_upgrade/benchmark_scripts/task_b35_kuairand_pure_adapter.py`

The adapter uses only randomized impression logs for outcomes and only
`video_features_basic_pure.csv` for intrinsic item fields; it excludes
`video_features_statistic_pure.csv`, whose monthly aggregates are post-hoc.
It writes exposure counts, raw and Beta(1,1)-smoothed click/like/long-view
rates, and five author-disjoint split columns. These are a **different task**
from TikTok retrospective views and must be reported separately, not pooled
with VN-ViTIED-Hook rows.

Audit: 1,186,059 randomized impressions; 7,583 videos from 6,510 authors;
median 162 random impressions/video. With at least 50 impressions, 7,334
videos remain. Only 808 authors have two or more eligible videos (1,820
videos), and only 17 have five or more. KuaiRand-Pure is useful for checking
exposure-conditioned response and some limited author-disjoint transfer; it
is too sparse per author to be the flagship within-creator ranking benchmark.
See `creator_tail_pilot/kuairand_pure_support.json`.

### Other public data

- SnapUGC: https://github.com/dasongli1/SnapUGC_Engagement . The authors
  provide train/validation downloads and NAWP/ECR engagement targets for
  about 90,000 Snapchat videos. Public documentation reviewed here does not
  establish a usable creator ID. Candidate for audiovisual representation
  pretraining or external tail validation, subject to schema/rights audit;
  not a verified creator-disjoint within-creator benchmark.
- MicroLens: https://github.com/westlake-repl/MicroLens . Raw video/audio/text
  and interaction variants are available through the project site. It is a
  possible encoder pretraining/baseline source. The reviewed release does not
  establish the author grouping needed for this paper's primary estimand.
  Its authors also restrict secondary distribution of modified data.

## Next experiment and evidence gates

1. Build a prospective VN cohort with **several videos per creator**. Freeze
   publication-time caption, media, duration, topic/trend context, and any
   creator history strictly before each posting. Record outcomes at fixed
   post-publication ages, plus impressions and retention if accessible.
2. Audit raw first-five-second media and obtain blinded human validation for
   event-level speech, OCR, scene changes, and audio. Keep uncertain or missing
   modalities explicit; do not treat generated JSON as audiovisual ground truth.
3. Train a shared content encoder with a global reach head, a creator-relative
   residual/pairwise head, and an exposure-conditioned tail head. The proposed
   research novelty must be an explicit mechanism that prevents the relative
   head from learning creator/domain shortcuts while preserving global
   transfer, not merely the presence of three standard losses.
4. Freeze the primary within-creator and top-tail metrics and creator/time/
   domain holdouts before model selection. Compare against tuned CatBoost,
   learning-to-rank, strong multimodal and retrieval baselines. Use creator-
   clustered inference, report media and data-collection failure rates, and
   require a positive out-of-cohort tail result before claiming progress on
   the stated goal.