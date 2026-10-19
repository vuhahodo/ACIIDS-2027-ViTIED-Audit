---
title: SOTA_PHASE2_EXTERNAL_TRANSFER_AND_DATASET_CHOICE
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-phase2-external-transfer-and-dataset-choice
---

# Phase 2: independent platform transfer and next dataset decision

Date: 2026-10-19. This exploratory transfer study is separate from the
VN-ViTIED-Hook experiment and its prespecified test families. It measures
long-view response under KuaiRand-Pure randomized impressions, not TikTok
virality or post-publication reach.

## Reproduction

With the officially released KuaiRand-Pure archive and Phase 1 adapter in
`paper_upgrade/external_data/KuaiRand-Pure/`, run:

```text
python paper_upgrade/benchmark_scripts/task_b35_kuairand_pure_adapter.py
python paper_upgrade/benchmark_scripts/task_b36_kuairand_transfer_pilot.py
python paper_upgrade/benchmark_scripts/task_b37_kuairand_transfer_inference.py
```

The scripts write cohort, author splits, predictions, five-seed scores, and
paired author-bootstrap intervals to the ignored
`paper_upgrade/artifacts/creator_tail_pilot/` directory. See the Phase 1
report for archive provenance, MD5, license, and cohort construction.

## Protocol and support

- Analyze videos with at least 50 randomized impressions: 7,334 videos,
  6,322 authors. Only 808 authors have at least two eligible videos (1,820
  videos), so the within-author estimand has limited support.
- Outcome is the Beta(1,1)-smoothed long-view rate. The regression target is
  its logit. This is an exposure-response task, with a different construct
  and platform from the VN benchmark.
- Five author-disjoint train/test partitions use the frozen seeds 42, 123,
  456, 789, 1010. Each split fits its preprocessing on training rows only.
- Inputs are basic video duration, resolution, video type, upload type, and
  music type. Author ID is a grouping label, never a model feature. Post-hoc
  video statistics, visibility, upload date, and uncertain tags are excluded.
- Comparators are CatBoost regression, within-author PairLogit trained only
  on authors with multiple training videos, top-training-decile classification,
  and an untuned 0.50/0.25/0.25 percentile-score fusion.
- NDCG@Top-10% uses the top 10% of all eligible test videos and continuous
  long-view relevance. Creator-centered Spearman uses held-out authors with
  at least two eligible test videos. Test multi-author video counts across
  seeds are 387, 343, 381, 421, and 335.

Mean held-out scores across five seeds:

| Model | Pooled rho | Creator-centered rho | NDCG@Top-10% | P@Top-10% |
|---|---:|---:|---:|---:|
| Regression | 0.30463 | 0.07239 | 0.56411 | 0.21523 |
| Within PairLogit | 0.06775 | 0.14095 | 0.41781 | 0.13796 |
| Tail classifier | 0.27263 | 0.06583 | 0.54228 | 0.21139 |
| Fixed fusion | 0.27893 | 0.08789 | 0.53810 | 0.19629 |

Five-seed paired contrasts with 500 author-cluster bootstrap draws are below.
The bootstrap samples the 4,251 distinct authors appearing in any held-out
fold jointly across their repeated appearances. For the centered metric,
only authors with at least two distinct eligible videos in the original fold
contribute. Intervals are descriptive, without multiplicity adjustment.

| Contrast | Delta centered rho [95% CI] | Delta NDCG@Top-10% [95% CI] |
|---|---:|---:|
| PairLogit - regression | +0.06856 [-0.02309, +0.16299] | -0.14631 [-0.17127, -0.11530] |
| Fusion - regression | +0.01550 [-0.02785, +0.05720] | -0.02612 [-0.04292, -0.01248] |
| Tail classifier - regression | -0.00657 [-0.08809, +0.06203] | -0.02183 [-0.04046, -0.00257] |

The PairLogit within-author point estimate improves but its interval includes
zero, while top-decile retrieval falls. Fusion loses NDCG relative to the
regression baseline. This independent-platform pilot does not confirm a
simultaneous gain or establish an algorithmic contribution. It does show that
adding standard pairwise and tail objectives is insufficient; the next model
must handle the global/relative/tail tradeoff explicitly. Sparse videos per
author and weak item covariates likely limit transfer, but this is an inference
from the cohort and results, not a demonstrated causal explanation.

## Dataset choice

| Dataset | Access and relevant fields | Role | Constraint |
|---|---|---|---|
| KuaiRand-Pure | Official Zenodo record https://zenodo.org/records/10439422 ; downloaded and checked in Phase 1. Random impression feedback and video author IDs. | Independent exposure-response audit; possible pretraining or auxiliary response head. | Only 808 authors have at least two eligible videos; no verified raw-media support for the intended audiovisual hypothesis. |
| Tsinghua-FIB ShortVideo (WWW 2025) | Official https://github.com/tsinghua-fib-lab/ShortVideo_dataset gives a sampled-data portal and tiny Dropbox version. `interaciton_filtered.csv` has `pid`, `author_id`, `exposed_time`, `watch_time`, engagement flags, duration and title; release lists video files, visual features and ASR. | Highest-priority public candidate for a content-plus-author transfer cohort. First download the *sampled metadata* and audit distinct videos per author, feedback per video, time order and media availability. | The paper reports 153,561 videos and 10,000 volunteer users, but the accessible sample may differ. Feedback is observational; author support and selection bias must be measured before using it as a benchmark. Downloading the full media collection is a separate storage/rights decision. |
| SnapUGC | Official https://github.com/dasongli1/SnapUGC_Engagement offers engagement labels and media. | Audiovisual representation pretraining or external tail comparison. | Reviewed release does not verify a creator ID suitable for creator-disjoint within ranking. |

The Tsinghua repository states that the sample is at
`http://fi.ee.tsinghua.edu.cn/datasets/short-video-dataset` with username
`videodata` and password `ShortVideo@10000`; the same README links a tiny
Dropbox version. These are publisher-provided public access instructions.
Before integration, inspect the metadata first, hash and record source files,
check its usage terms, then create video-level feedback estimates and
author-disjoint splits. Never join the Tsinghua rows to VN rows as though the
outcomes were comparable. Use any media encoder learned there as a transferred
representation, then assess it on VN only if the corresponding VN media can
be recovered and governed appropriately.

## Research decision and evidence gate

Prioritize a prospectively collected, fixed-age VN outcome panel with repeated
videos per creator and logged impressions/retention. In parallel, audit the
Tsinghua sampled metadata for author support and media linkage. The technical
thesis to test is an audiovisual model with a shared content representation,
a creator-relative residual ranking mechanism, and an exposure-aware tail
objective whose gradients are balanced against global ranking. The concrete
novelty must be in that coupling and its generalization across unseen
creators and time; three off-the-shelf heads alone are not novel.

Freeze creator/time/domain splits and both primary metrics before fitting the
next model. Require simultaneous positive, creator-clustered gains in
within-creator ranking and top-decile retrieval against tuned global,
pairwise, and multimodal baselines on an independent cohort before claiming
the desired advance. Neither current pilot meets that gate.
