---
title: SOTA_PHASE3_TSINGHUA_AUDIT_AND_TRANSFER_GATE
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-phase3-tsinghua-audit-and-transfer-gate
---

# Phase 3: Tsinghua-FIB data audit and simultaneous-gain gate

Date: 2026-10-19. This study is exploratory and separate from the frozen
ACIIDS manuscript. Source: the publisher's
https://github.com/tsinghua-fib-lab/ShortVideo_dataset and its linked Dropbox
sample and HTTPS portal. The official README documents public portal access.
No TikTok outcome or media is treated as equivalent to this platform's
observed watch response.

## Acquisition and reproducibility

One-command pipeline:

```text
python paper_upgrade/benchmark_scripts/task_b47_tsinghua_pipeline.py
```

The pipeline downloads/caches the 1,497,301,809-byte Dropbox ZIP and the
159,920,078-byte official `interaction_sampled.csv`, audits the samples,
derives an audited ID crosswalk, fetches validated visual features and ASR,
runs author-disjoint text and multimodal pilots, writes paired bootstrap
tables, then applies the predeclared success gate. Use `--start` and `--stop`
to resume an interrupted stage. Generated row data and logs are ignored by
Git and stored under `paper_upgrade/artifacts/tsinghua_sample_audit/`;
downloaded data live under ignored `paper_upgrade/external_data/`.
`source_manifest.json` records source URLs, file sizes and local SHA-256
fingerprints. `pipeline_run_manifest.json` records Python/library versions,
script hashes, stage status and elapsed time. The publisher did not provide
checksums for these files; local fingerprints establish identity of this
download, not publisher verification.

## Critical source audit

The Dropbox ZIP contains 10 MP4 files, 10 English and Chinese ASR files,
10 visual `.npy` files, and `interaction.csv`. The 10 media filenames are
`1`--`10`, while the CSV uses hashed `pid` values; no direct join is valid.

The ZIP CSV has 6,767,010 rows, but only 1,019,574 unique records under
`user_id, pid, author_id, exposed_time, watch_time, duration, cvm_like,
click`. This removes 5,747,436 repeated interaction identities. These
records cover 153,561 videos and 81,870 authors. At least 20 observed
exposures leave 9,116 videos; 1,241 authors have at least two eligible
videos. At least 50 exposures leave 1,896 videos and only 199 authors
with two eligible videos. Median exposure count is three. These are
*observed* display events in a volunteer panel; they are not randomized.
The 1,019,574 unique-record count is six above the 1,019,568 interactions
reported in the paper; this small difference has not been reconciled with
the publisher and is retained in the source audit rather than silently
adjusted.

The HTTPS portal's `interaction_sampled.csv` uses sequential `pid` values
consistent with media filenames. After duplicate removal, it contains
129,483 interactions, 31,496 videos and 23,242 authors. At least 20
exposures leave only 696 videos and 22 authors with multiple eligible
videos. The sampled CSV alone is too small for credible within-author
ranking inference.

The >=20-exposure eligibility rule reduces rate noise but conditions the
benchmark on an observed post-distribution quantity. All conclusions apply
only to this exposed subset; they cannot be generalized to unseen videos or
interpreted as an unbiased estimate of a platform's organic virality.

`task_b42_tsinghua_media_crosswalk.py` joins the two CSVs using identical
non-`pid` interaction fields and accepts only one-to-one video mappings
with matching authors. It finds 121,088 matching interaction rows and
29,300 uniquely mapped videos; no ambiguous `pid` appears in this accepted
subset. Of those mapped videos, 1,427 have at least 20 exposures and 76
authors have at least two eligible videos. This is the available supervised
multimodal cohort. The source-provided visual feature for a checked ID is
an `(8, 256)` float array; English ASR is a text file. The experiment uses
these publisher-extracted features. Their eight temporal vectors are **not**
verified to represent the opening five seconds. Raw MP4s are not downloaded.

An additional mapping audit found that `pid_media` equals the one-based
ascending rank of the hashed full-cohort `pid` for **all 29,300 direct
anchors**. The portal directory indexes list exactly 153,561 numbered visual
features and 153,561 numbered English ASR files, with complete coverage of
`1..153561`. Script `task_b48_tsinghua_rank_mapping_audit.py` saves the
full ranked mapping and a `directly_verified_by_interaction` flag. For the
remaining 124,261 videos the mapping is a strongly checked inference, not
an independently observed join. The initial multimodal pilot conservatively
uses only the 1,427 direct, exposure-eligible videos. A larger sensitivity
run can use the inferred mapping with this distinction preserved.

## Text/metadata baseline pilot

The outcome is Beta(1,1)-smoothed `watch_time > 3 s` response per video.
This is an exposure-conditioned observational response measure, not a
fixed-age viral-reach target. Five author-disjoint outer seeds are
42, 123, 456, 789, 1010. TF-IDF/SVD, imputation and one-hot vocabularies
are fitted on training data only. PairLogit pairs are confined to training
authors. The `pareto_gate` selects score weights from a frozen grid on an
inner author-disjoint validation fold and retains CatBoost if no candidate
improves all four validation metrics. No held-out outcome selects weights.

| Model | Pooled rho | Creator-centered rho | NDCG@Top-10% | P@Top-10% |
|---|---:|---:|---:|---:|
| CatBoost metadata | 0.28272 | 0.05874 | 0.85386 | 0.15056 |
| CatBoost metadata + title/tag | 0.27095 | 0.05787 | 0.85754 | 0.15603 |
| Within-author PairLogit | 0.04716 | 0.05851 | 0.81139 | 0.11909 |
| Tail classifier | 0.20120 | 0.06211 | 0.84674 | 0.15059 |
| Inner-validation Pareto gate | 0.27124 | 0.05694 | 0.85626 | 0.15168 |

Paired 500-draw bootstrap samples the 4,695 distinct held-out authors
jointly across their repeated appearances in the five folds. Relative to
CatBoost text, PairLogit has pooled rho delta -0.22378, CI
[-0.25606, -0.18895], centered rho +0.00064, CI
[-0.05915, +0.06577], and NDCG -0.04616, CI [-0.06104, -0.03023].
The Pareto gate has centered rho -0.00093, CI [-0.01119, +0.00983],
and NDCG -0.00128, CI [-0.00524, +0.00198]. It selected nonzero pair/tail
weights in only one of five splits. These results do not break the tradeoff.
The high absolute NDCG and low precision should be read together: continuous
smoothed-rate relevance can give a high NDCG even when top-decile overlap
is modest.

## Success criterion and transfer boundary

`task_b46_sota_success_gate.py` requires all four paired point deltas
(pooled, creator-centered, NDCG@Top-10%, P@Top-10%) to be positive and the
three 95% creator-bootstrap lower bounds for within ranking, NDCG and
precision to be nonnegative against the stated baseline. No
text-pilot contrast passes. A gate pass on exploratory five-seed data alone
would still require independent replication and correction for model search.
The Pareto score selector is a preregistered feasibility control in this
phase, not an original architecture or a top-tier algorithmic claim.

Tsinghua visual/ASR-to-VN media transfer cannot yet be claimed: the VN repo
contains TikTok page URLs and machine-derived JSON descriptors, but no
corresponding verified raw video/audio files or embeddings. The platforms'
outcomes also differ. A valid transfer experiment requires obtaining and
governing VN media, applying the same frozen encoder to both datasets, and
testing an independently specified creator-disjoint VN contrast. Do not
impute the absent VN media from descriptors and present it as observed
transfer.

The publisher's `video_feature_process.py` is not a reproducible recipe for
the released visual arrays: it uniformly samples four frames and uses
torchvision ViT-B/16, producing four 768-dimensional vectors, whereas the
released arrays are eight 256-dimensional vectors. The exact extractor for
the released 8x256 representation remains unverified. Thus applying that
script to VN video would create a different feature space. A new common
encoder must be frozen and run on raw media from both datasets for an actual
media-transfer test.

A read-only `yt-dlp` availability audit sampled one URL from each of 30
deterministically selected VN creators: 29 returned video metadata and one
returned no video formats. No VN video bytes were downloaded. This supports
the feasibility of a governed media-recovery pilot, but does not establish
coverage of all 7,046 videos, download rights, or a transferable result.
See `vn_media_availability_sample.csv` and its summary JSON.

## Directly verified multimodal pilot

All 1,427 directly verified, exposure-eligible videos have publisher visual
features and English ASR locally. The `linked_media_fetch_manifest.csv`
records each local SHA-256 and download status: 2,854/2,854 files present,
12,598,499 bytes in total. Raw MP4s are not used. The visual vector is
available for all selected IDs; one directly linked English ASR file is
empty, and eight ASR files are empty in the full 9,116-video cohort. Empty
ASR is retained as a missing modality rather than synthesized text. The
visual vector is summarized by first temporal feature, mean and standard
deviation, then
compressed by training-only PCA; ASR is represented by training-only
TF-IDF/SVD. Thus this is a supervised video-derived-feature experiment,
not end-to-end video learning.

| Model | Pooled rho | Creator-centered rho | NDCG@Top-10% | P@Top-10% |
|---|---:|---:|---:|---:|
| CatBoost title/tag | 0.19178 | -0.16839 | 0.84736 | 0.19458 |
| CatBoost + visual/ASR | 0.19358 | -0.01277 | 0.85062 | 0.17340 |
| Multimodal PairLogit | -0.00763 | 0.08647 | 0.79266 | 0.03448 |
| Multimodal tail classifier | 0.20076 | 0.02924 | 0.82971 | 0.17340 |
| Inner-validation Pareto gate | 0.19358 | -0.01277 | 0.85062 | 0.17340 |

The 500-draw paired creator bootstrap includes 905 distinct authors across
the five held-out folds, but the centered metric is identified by the much
smaller 76-author multi-video support. Adding visual/ASR to CatBoost text
gives centered rho delta +0.15562, CI [-0.13445, +0.42866]; NDCG
+0.00326, CI [-0.02128, +0.02496]; precision -0.02118,
CI [-0.09117, +0.05332]. The interval for within ranking is wide and
includes negative effects. PairLogit again reduces pooled rho and NDCG.
Inner validation selected zero pair and tail weights on all five splits, so
the corrected Pareto gate is exactly the multimodal CatBoost score. No
direct-subset contrast passes the simultaneous success gate.

## Larger mapping sensitivity

`task_b52_tsinghua_resumable_fetch.py` and `task_b50`/`task_b51` extend the
same protocol to all 9,116 videos with at least 20 observed exposures,
including the 7,689 videos whose media ID comes only from the rank-rule
inference. This increases potential multi-video author support to 1,241.
Predictions carry the direct/inferred flag, and the larger run is a separate
mapping sensitivity, not a replacement for the directly verified analysis.

The resumable downloader completed 18,232/18,232 visual/ASR files (80,047,269
bytes), with no recorded failures. Each file's SHA-256 is in
`full_media_fetch_manifest.csv`. The full pilot uses exactly the same five
creator-disjoint seeds and the same train-only feature fitting as the direct
pilot. As a consistency control, all 9,139 held-out CatBoost text prediction
rows across the five seeds match the separate text pilot *exactly* (maximum
absolute prediction and target differences both zero).

| Model | Pooled rho | Creator-centered rho | NDCG@Top-10% | P@Top-10% |
|---|---:|---:|---:|---:|
| CatBoost title/tag | 0.27095 | 0.05787 | 0.85754 | 0.15603 |
| CatBoost + visual/ASR | 0.25131 | 0.05186 | 0.85355 | 0.14300 |
| Multimodal PairLogit | 0.02929 | 0.00325 | 0.80950 | 0.11244 |
| Multimodal tail classifier | 0.14755 | 0.00153 | 0.83166 | 0.12992 |
| Inner-validation Pareto gate | 0.24927 | 0.05122 | 0.85545 | 0.14300 |

The paired 500-draw creator bootstrap spans 4,695 distinct held-out authors.
Adding visual/ASR to CatBoost text has pooled rho delta -0.01964,
CI [-0.03324, -0.00862]; creator-centered rho -0.00602,
CI [-0.04594, +0.03762]; NDCG -0.00400,
CI [-0.01149, +0.00306]; precision -0.01413,
CI [-0.04005, +0.00584]. The larger, better supported cohort does not
replicate the direct subset's positive within point estimate. The
multimodal PairLogit loses pooled rho -0.22202,
CI [-0.25708, -0.18550], and NDCG -0.04405,
CI [-0.05775, -0.02741], relative to multimodal CatBoost.

The Pareto gate selected nonzero weights in three of five inner validation
folds, but on outer tests it changes pooled rho -0.00204,
CI [-0.00642, +0.00143], centered rho -0.00063,
CI [-0.01228, +0.01168], and NDCG +0.00190,
CI [-0.00261, +0.00548], relative to multimodal CatBoost. Precision's
point delta is zero. No full-cohort contrast passes the simultaneous gate.
The evidence says that this released full-video visual/ASR representation
and these standard heads do not solve the joint objective under the tested
protocol. It does not establish that all audiovisual signals are useless,
or that no future model can improve the task.
