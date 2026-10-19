---
title: REVIEWER_CONTROLS_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/reviewer-controls-report
---

# Reviewer controls

## Permuted-hook negative control
Within each creator-disjoint outer split, the full 14-dimensional hook rows were independently permuted across the training partition and across the held-out partition. The original joint distribution among hook descriptors is retained, but row-level alignment with outcomes is destroyed. Budget B and Budget D with permuted hooks were then fit/evaluated on the same split.
Mean D(noise hooks)-B paired Spearman change: +0.0111 (SD across five outer splits 0.0050; range +0.0072 to +0.0195). The aligned-hook D-B change on the same five seeds averaged +0.0466; aligned minus permuted difference averaged +0.0355. The permuted-hook result is attenuated, but it is not zero, so this single-permutation control does not fully exclude finite-sample or extra-feature effects and does not meet a literal zero-gain criterion.

## Video-random five-fold vs. creator-disjoint evaluation
Video-random KFold used shuffle=True, random_state=42, with fold-local target construction, text transforms, and model fitting. Creator-disjoint means are from the five frozen GroupShuffleSplit predictions. Relative gap is (video-random mean rho - creator-disjoint mean rho)/creator-disjoint mean rho. This cross-protocol gap is an optimism diagnostic, not a causal estimate of leakage.
| Model | Video-random rho (mean/SD) | Creator-disjoint Budget D rho (mean/SD) | Absolute gap | Relative gap | Test videos from creators seen in train |
|---|---:|---:|---:|---:|---:|
| CatBoost | 0.5963/0.0146 | 0.4108/0.0275 | +0.1854 | +45.1% | 100.0% |
| RandomForest | 0.5895/0.0221 | 0.4093/0.0269 | +0.1802 | +44.0% | 100.0% |

## Raw records
- `NOISE_HOOK_CONTROL.csv`
- `VIDEO_RANDOM_5FOLD_CONTROL.csv`
- `VIDEO_RANDOM_VS_CREATOR_DISJOINT_CONTROL.csv`