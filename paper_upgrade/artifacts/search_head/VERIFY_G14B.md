---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/search-head/verify-g14-b
title: VERIFY_G14B
type: note
---

﻿# Codex final re-verification: G14B

Verdict: PASS

The production P@10 helper now returns top-k intersection size divided by k, and `part_b_metrics.csv` has nonbinary precision values consistent with that definition. The added toy test checks perfect, reversed, and half-overlap cases; `TEST_LOG_PART_B.txt` records 7/7 passing.

The prior nested inner-OOF design fix remains present, the XGBoost Direct results are labeled descriptive context, and the H3 contrasts remain consistent with the report and CSV. No remaining issue found in this narrow recheck.

The full five-seed nested search execution remains UNVERIFIED beyond the supplied regenerated artifacts and test log; no independent rerun was performed.