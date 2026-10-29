---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/outcome-sensitivity/verify-g18
title: VERIFY_G18
type: note
---

﻿# Codex re-verification: G18 outcome sensitivity

Verdict: PASS

Rechecked the earlier conditions against the updated artifacts. `RESULTS_G18.md` distinguishes five-seed test-fold mean rhos from concatenated saved-prediction rank-bound rhos and states the exact 0.001 reproduction tolerance. Stability is limited to pooled ranking; macro gains remain unresolved. Sign checks are now separately reported for pooled E5-B, pooled B-A intervals, duration flag-minus-drop, and macro contrasts across W0-W4/T1. The rank-bound identity and non-attainment values remain consistent with `rank_bounds.csv`. The test log records 10/10 passing, including the T1 leakage guard, W0 reproduction, and rank-bound toy checks. No remaining fix identified in this narrow recheck.

Execution claims outside these artifacts remain UNVERIFIED.