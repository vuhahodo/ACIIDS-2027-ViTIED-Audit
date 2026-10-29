---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/recording-shift/verify-g17
title: VERIFY_G17
type: note
---

﻿# Codex re-verification: G17 recording-state shift

Verdict: PASS

The updated S1 results paragraph now reports dropped-post ranges of 1,472–1,529 on the train side and 1,342–1,391 on the test side, consistent with `counts.csv`. The previous range discrepancy is resolved. Earlier findings on split support, paired test sets, and S1-forward uncertainty remain applicable. `TEST_LOG.txt` reports 5/5 tests passing, including production partition and feature-index guards.

The full 160-fit execution remains UNVERIFIED beyond the supplied artifacts and log; this narrow recheck did not regenerate model fits.