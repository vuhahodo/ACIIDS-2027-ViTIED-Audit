---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task4/robustness-summary-1
title: ROBUSTNESS_SUMMARY
type: note
---

# Selective robustness audit, 2026-10-28

All numerical comparisons below are exploratory post-hoc checks on the public 9,114-post ViTIED cohort. Creator-disjoint five-seed splits and primary outcome construction are reused. The paired intervals resample creator clusters, condition on fitted models, and do not add independent datasets.

| Check | Evidence | Permitted conclusion |
|---|---|---|
| `Share` missing vs zero | `share_zero_refit.py`, saved predictions, `share_zero_contrasts.csv`: 258 latest `Share` strings. Under zero, B-A split-mean +0.0301, CI [-0.0168,+0.0743]; E5-B +0.0387, CI [+0.0055,+0.0693]. Paired changes from original: B-A +0.0034, CI [-0.0035,+0.0103]; E5-B +0.0007, CI [-0.0078,+0.0095]. | The primary text contrast changes little under this recoding. The semantics of `Share` remain unknown. |
| Timezone | `timezone_audit.json`: source `+07:00` publication hour/weekday, UTC age difference; converting publication features to UTC would change hour for all 9,114 posts and weekday for 4,104. | Existing feature derivation is internally coherent. There is no demonstrated UTC bug requiring a refit. Diagnostic recording-control fits use UTC calendar features and are separately identified. |
| Recording controls with/without log age | `recording_no_age.py`, `recording_no_age_contrasts.csv`: zero-indicator gain without log age +0.0678, CI [+0.0359,+0.1007]; with log age +0.0833, CI [+0.0464,+0.1204]; paired change +0.0155, CI [-0.0075,+0.0370]. | The indicator increment persists in both matched-control specifications; age's modification of the gain is unresolved. Both use scrape-time controls and are retrospective diagnostics. |
| GroupKFold coverage | `groupkfold_coverage.csv`: five folds, all 384 creators tested once, train/test overlap 0 in each fold. Existing frozen `standard_ab_v2/e1_protocol.csv`: CatBoost A .3464, B .3752, E5 .4128 as fold means. | GroupKFold covers each creator once; its test support and protocol differ from repeated GroupShuffleSplit, so it is a supplementary audit, not independent confirmation. |
| Indicator only vs E5 within creator | `indicator_common_support.py`, summary and row-level output: 236 eligible creator--split groups, 5,573 test appearances after requiring nonconstant outcome and both predictions. E5-minus-indicator centered split-mean -0.0241, paired creator-bootstrap CI [-0.0558,+0.0077]. | No evidence that either arm is better on this selected common support. The original .129 vs .106 descriptive comparison alone was insufficient. Constant indicator predictions exclude 149/385 creator--split groups. |

Media substitution remains unresolved: only 14 selected MP4s were measured, so the proposed four-arm matched refit would not have credible support. See `../task3/coverage_and_selection.md`.