---
title: ROUND9_PROTOCOL_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round9-protocol-audit
---

# Protocol audit: frozen A--D benchmark

One unique row per video; 7,046 videos from 358 creators. Input, manifest, and descriptor row IDs align.

| Seed | Train videos | Test videos | Train creators | Test creators | Creator overlap |
|---:|---:|---:|---:|---:|---:|
| 42 | 5711 | 1335 | 286 | 72 | 0 |
| 123 | 5605 | 1441 | 286 | 72 | 0 |
| 456 | 5671 | 1375 | 286 | 72 | 0 |
| 789 | 5591 | 1455 | 286 | 72 | 0 |
| 1010 | 5698 | 1348 | 286 | 72 | 0 |

The five test sets contain 241 distinct creators in total; test appearances across seeds are correlated.

## Feature budget audit

| Budget | Implemented columns | Manifest columns | Forbidden columns |
|---|---:|---:|---:|
| BUDGET_A | 6 | 6 | 0 |
| BUDGET_B | 26 | 26 | 0 |
| BUDGET_C | 20 | 20 | 0 |
| BUDGET_D | 40 | 40 | 0 |

TF-IDF/SVD fitting is implemented inside `features(train, test, ...)`; the test text is transformed with the train-fitted objects. Ridge inner folds call `features(inner_train, inner_validation, ...)` and refit imputation/scaling on inner train. The target cap and missing-share median are fitted on the outer train in `target_pair`. This audit verifies the implemented call path and row/column invariants; it does not validate media-derived descriptor accuracy or candidate exclusion provenance.