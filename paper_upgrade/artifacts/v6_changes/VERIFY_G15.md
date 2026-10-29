---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/v6-changes/verify-g15
title: VERIFY_G15
type: note
---

﻿# Codex final re-verification: G15 submission v6

Verdict: PASS

- `tab_stress_test.tex` now labels B_E5 vs B as 390 vs 26 and both comparison rows use W0-W4/T1; these agree with the frozen feature dimensions and G18 variants.
- The table generator emits the corrected labels. The changelog now maps the changed table cells and sentence edits to source artifacts/macros.
- `submission_v6.tex` and `submission_lncs.tex` match the self-check SHA-256; the synchronized submission PDF matches its recorded SHA-256. Both final PDFs are 15 pages. The final log reports zero undefined references, one amsmath warning, and 0.83524 pt maximum overfull, matching the self-check/changelog.
- The previously checked G16/G17 prose corrections and 200-item qualification remain present.

Non-blocking note: the generator docstring still says “Outcome Stability (W0--W5)” although the emitted table correctly says W0-W4/T1. This documentation comment does not affect generated output. The build was not independently rerun in this review; independent regeneration remains UNVERIFIED.