---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task1/review-triage-1
title: REVIEW_TRIAGE
type: note
---

# Source and reviewer-claim triage (2026-10-28)

## Data unit and IDs

The public training and streaming CSVs have 29,636 and 5,114 snapshot rows. Their latest row per URL post ID gives 7,409 and 1,705 posts, respectively: 9,114 posts and 384 distinct creators in total. The URL path types are 8,731 `/video/` and 383 `/photo/`. An initial script counted only `/video/` and erroneously reported 8,731 as the whole corpus; that file (`data_integrity.csv`) is superseded by `data_integrity_corrected.csv`. Every source row has a parseable URL ID with the corrected two-kind pattern. Streaming numeric `vid_id` may differ from the URL ID, so comparisons to media filenames use the URL ID as a string, avoiding floating-point ID conversion.

Latest duration is `00:00` or `0` for 4,704 posts, including all 383 photo posts and 4,321 video-URL posts. Thus the suggestion that all zeros are photos is false. The published benchmark's 9,114-post denominator is correct. The model table uses `vid_id` as its grouping key, while the media index uses URL IDs; the verified public mapping must be retained for any matched analysis.

## Shares and time

The latest public snapshot has 258 literal `Share` strings in the streaming cohort, no other missing share tokens, and no such strings in the initial cohort. The parser maps `Share` to missing, and the primary target fills it with the training-fold median. The raw CSV alone does not tell whether `Share` represents zero. A zero-assumption refit is documented separately as a post-hoc sensitivity, not a correction to ground truth.

Source timestamps carry `+07:00`. The feature derivation extracts publication hour and weekday from those timezone-aware local timestamps. It converts timestamps to UTC when calculating post age. A displayed UTC scrape date can therefore differ from the Vietnam local date without implying an error. The manuscript should name both time bases and avoid saying publication hour was extracted in UTC.

## Media and inference

The owner-provided Drive folder contains a download index and MP4s. Its successful entries cover 4,348 of 9,114 public URL IDs; only 858 of 4,704 latest zero-coded posts have a successful MP4 index entry. The measured 14-file diagnostic is in `../task3/`; it establishes that some zero-coded video posts have a positive container duration, without identifying the mechanism or population prevalence.

The primary E5-minus-B point estimate differs when ranking all test appearances after concatenation versus averaging five within-split differences. Task 2 computes paired creator-cluster intervals for both estimands. The split-mean estimate is +0.03799, with 95% CI [+0.00614,+0.06703]; B-minus-A is +0.02673, CI [-0.01861,+0.07297]. These are conditional on saved fits, not new model validation. The paper must label whichever estimand it presents.

## Reviewer statements that must remain qualified

- The 15-page LNCS draft is within the then-checked ACIIDS 2027 normal full-paper range of 12–15 pages, but current venue guidance must be rechecked before submission.
- The CSVs and source logs do not establish that `Share` equals zero or identify why duration is zero-coded.
- A higher/lower score for E5 does not by itself establish a mechanism such as content quality or overfitting.
- Repeated creator-disjoint splits reuse creators across seeds; seed scores are descriptive, not independent confirmations.
- Neither media coverage nor an observational comparison warrants a causal or prospective claim.