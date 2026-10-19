---
title: SOTA_PHASE4_MECHANISM_SPEC
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-phase4-mechanism-spec
---

# Phase 4 technical hypothesis: tail-constrained creator residual

Date: 2026-10-19. This is a falsifiable design for the *next* model, not an
implemented or proven algorithmic contribution. Phase 1--3 pilots show that
standard PairLogit, tail classification, simple score fusion, and the
released Tsinghua full-video visual/ASR features fail the simultaneous-gain
gate. The model must be tested before any novelty or SOTA claim.

## Mechanism to test

Let `z_i = E(media_i, text_i, metadata_i)` be a shared representation from
one frozen, documented encoder applied to both platforms. For a creator's
unlabelled candidate set available at prediction time, let `p_c` be a
permutation-invariant content prototype; if no support set exists, use a
global/domain prototype and report that cold-start stratum separately.
Never use held-out outcomes or post-publication engagement to form `p_c`.

Learn three heads: a global score `g(z_i)`, a creator-relative residual
`r(z_i - p_c)` constrained to have zero mean within a training creator
batch, and a top-tail score `t(z_i)`. The final score is

`s_i = g(z_i) + a(z_i, p_c) r(z_i - p_c) + b(z_i) t(z_i)`.

The gates `a,b` are learned with a *train-only* global/tail margin trust
region: when a pair is confidently separated by the global head and one
item is a top-tail training positive, the relative adjustment is penalized
if it reverses that margin. Uncertain within-creator pairs are downweighted
using the posterior uncertainty of their exposure-normalized response,
rather than treating a 20-exposure rate as precise as a 200-exposure rate.
The global, relative, and tail objectives share `E`; a gradient-conflict
control is compared against ordinary joint training. PCGrad is an existing
method (Yu et al., NeurIPS 2020), so simply using it is a baseline, not the
novelty. The research claim would have to be the creator-prototype residual
and tail-margin constraint *together*, with ablations showing both are
necessary and an independent-cohort gain.

This mechanism is deliberately asymmetric: the relative head may refine
ambiguous comparisons within a creator, while the global/tail margins
constrain its effect on confident high-value retrieval. The constraint
protects training examples only; it does not guarantee a held-out tail gain.

## Data requirements before implementation can support the paper

1. Use the released Tsinghua 8x256 features only for a within-platform
   exploratory baseline. The publisher's `video_feature_process.py` outputs
   four 768-dimensional ViT-B/16 vectors, so it cannot reproduce those
   released features on VN raw video.
2. Freeze one *new common media encoder* and extraction protocol (same
   temporal windows, image/audio preprocessing, checkpoint and hash) for
   raw Tsinghua and VN videos. The existing repo has URLs for all 7,046 VN
   videos; a deterministic 30-creator metadata probe reached 29 of them.
   Media recovery and governance are distinct outstanding steps.
3. Keep Tsinghua's observed `watch_time > 3 s` response and VN's engagement
   outcomes separate. Tsinghua's volunteer exposures are observational,
   not randomized. A fixed post-publication VN outcome and, ideally,
   impression/retention logs are needed for a virality claim. The Round 8
   later-scrape growth target is a sensitivity outcome, not a fixed horizon.
4. Make creator support and media failure rates explicit. Use the 1,427
   directly linked Tsinghua videos as provenance sensitivity and the 9,116
   rank-mapped eligible videos as the larger, qualified cohort.

## Locked evaluation gate

- Five creator-disjoint outer folds plus an independent time/domain holdout
  after collection. Fit preprocessing, encoder adaptation, calibration, and
  gate selection only on the corresponding training partition.
- Compare CatBoost text, CatBoost multimodal, PairLogit, tail classifier,
  ordinary three-head learning, PCGrad, and ablations removing prototype,
  uncertainty weights, or tail margin.
- Primary paired contrasts: pooled Spearman, creator-centered Spearman,
  NDCG@Top-10% and P@Top-10%, with bootstrap resampling creators jointly
  across repeated folds. Require positive point deltas on all four and
  nonnegative 95% CI lower bounds for within, NDCG and precision against
  each prespecified strong baseline. Adjust for model search and verify on
  an untouched cohort before a top-tier claim.
- Transfer test: train the common encoder on Tsinghua, freeze it, then
  evaluate on VN under the VN creator-disjoint protocol; separately measure
  VN-only and Tsinghua-only training, missing-media attrition, and any
  benefit from VN fine-tuning. Do not pool the platforms' target values.

The next implementation should begin only after the common media feature
space and VN media handling are established; otherwise an apparent transfer
gain could be a comparison between incompatible representations.

Primary reference for the existing gradient-surgery comparator:
https://papers.neurips.cc/paper_files/paper/2020/file/3fe78a8acf5fda99de95303940a2420c-Paper.pdf .
