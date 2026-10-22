---
title: PRIMARY_TARGET_MATCHED_E5_DURATION_AUDIT
type: note
date: 2026-10-20
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/primary-e5-duration/results
---

# Matched primary-target text and duration sensitivity

## Scope and reproduction

- Script: `paper_upgrade/benchmark_scripts/task_b68_primary_e5_duration.py`.
- Input population: 7,046 selected ViTIED posts, 358 creators. The same five
  creator-disjoint split manifests and CatBoost settings as the frozen B12
  primary benchmark were used.
- Outcome: the **exact B12 fold-specific, train-capped weighted-composite
  log-rate target**, including training-fold share imputation and q99 cap.
- The `tfidf/raw` arm reproduces all 13,908 original CatBoost B/D held-out
  predictions exactly: maximum absolute difference is 0 for both target and
  prediction. This establishes a direct, matched extension of the frozen
  benchmark rather than an alternative-outcome comparison.
- Text arms: frozen training-fold TF--IDF/SVD (10 dimensions each for caption
  and hashtag) versus pretrained multilingual E5-small (384 dimensions;
  caption and hashtag text, `query:` prefix, masked mean pooling, L2
  normalization; no corpus fine-tuning).
- Duration arms: selected numeric zeros as recorded; zero to missing plus a
  missingness flag; duration removed while keeping that flag; both duration
  and flag removed; and 919 positive source values repaired while the remaining
  2,702 zeros are treated as missing plus flag. The last arm differs from the
  earlier Round 8 repair experiment, which kept the unrecovered zeros numeric.
- Inference: 3,000 shared paired creator-cluster bootstrap resamples of the
  241 unique held-out creators, averaged over five reused outer splits. These
  post-hoc sensitivity checks are outside the predeclared 12/36-test Holm
  families. CIs are unadjusted exploratory intervals; overlapping outer
  creator sets are **not** independent replications.

## Full results

Mean B/D columns are held-out Spearman correlation averaged over five outer
splits. The confidence interval applies to the *paired D--B difference*, not
to either score alone.

| Text | Duration treatment | B rho | D rho | D--B | 95% creator-bootstrap CI |
| --- | --- | ---: | ---: | ---: | ---: |
| TF--IDF/SVD | recorded zero | .3643 | .4108 | +.0466 | [+.0231,+.0696] |
| TF--IDF/SVD | missing + flag | .3690 | .4088 | +.0398 | [+.0174,+.0615] |
| TF--IDF/SVD | duration removed, flag kept | .3532 | .3909 | +.0377 | [+.0153,+.0605] |
| TF--IDF/SVD | duration and flag removed | .1997 | .2363 | +.0366 | [+.0094,+.0614] |
| TF--IDF/SVD | repaired + flag | .3224 | .3561 | +.0337 | [+.0096,+.0571] |
| E5 | recorded zero | .4155 | .4385 | +.0230 | [+.0043,+.0423] |
| E5 | missing + flag | .4112 | .4403 | +.0291 | [+.0111,+.0477] |
| E5 | duration removed, flag kept | .3947 | .4222 | +.0275 | [+.0074,+.0470] |
| E5 | duration and flag removed | .3211 | .3287 | +.0075 | [-.0153,+.0294] |
| E5 | repaired + flag | .3818 | .3993 | +.0175 | [-.0007,+.0361] |

The creator-paired interaction contrasts (E5 gain minus TF--IDF/SVD gain)
are as follows:

| Duration treatment | Difference in D--B gains | 95% CI |
| --- | ---: | ---: |
| recorded zero | -.0236 | [-.0395,-.0071] |
| missing + flag | -.0107 | [-.0263,+.0046] |
| duration removed, flag kept | -.0102 | [-.0268,+.0061] |
| duration and flag removed | -.0291 | [-.0531,-.0065] |
| repaired + flag | -.0162 | [-.0346,+.0012] |

## Interpretation and limits

The original D--B result is sensitive to text representation. E5 B with
recorded duration scores .4155 versus .3643 for TF--IDF/SVD B, and its
incremental descriptor gain is smaller by .0236 under a matched paired
comparison. The B-score comparison is descriptive; it has no reported direct
paired CI. E5 still has an unadjusted positive D--B interval when recorded
zeros or a missingness flag are retained. With both duration and its flag
removed, the E5 D--B interval spans zero. This does not prove absence of a
descriptor benefit, but it prevents claiming that opening descriptors provide
a robust increment independent of stronger text and duration status.

No analysis here validates VLM descriptor accuracy, supplies a common
post-publication horizon, establishes video-level causality, or independently
confirms a multi-head method. The source of 2,702 unrecovered zero durations
remains unresolved.

Machine-readable output: `PRIMARY_TARGET_MATCHED_SENSITIVITY.csv`,
`PRIMARY_TARGET_TEXT_INTERACTION.csv`, the ten condition-specific
`predictions.csv` files, and `PROTOCOL.json` in this directory. The frozen
benchmark and its predeclared inference artifacts were not overwritten.