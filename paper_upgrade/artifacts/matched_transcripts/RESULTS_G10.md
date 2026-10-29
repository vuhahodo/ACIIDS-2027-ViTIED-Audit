---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/matched-transcripts/results-g10
title: RESULTS_G10
type: note
---

# Results G10: Matched Supplied Transcripts Table

**Execution Summary:** Completed in 1.93 seconds. All join gates passed strictly.

- **Universe & Matching:** Extracted 7,046 distinct URL IDs from the package; joined 1:1 to public ViTIED snapshot records via `public_id_mapping.csv`. Matched set spans 358 creators; unmatched set spans 313 creators (287 overlapping creators).
- **Transcript Completeness:** Retained 5,588 non-empty transcripts and 1,458 empty/missing transcripts. Supplied `has_transcript` flags (5,669 True, 1,377 False) disagree with text non-emptiness on exactly 81 posts (all 81 have `has_transcript=True` but empty text).
- **Quality Stratification:** CLEAN: 4,143 (58.8%); NEEDS_REVIEW: 2,493 (35.4%); LYRICS_NOISE_MASKED: 410 (5.8%).
- **Hygiene Diagnostics (5,588 non-empty):** Mean character length is 837.6 (median 822.0; range 5--6,903); mean whitespace token length is 193.5 (median 189.0; range 1--1,614). Creator username/handle appears in 0 transcripts. Caption equals transcript in 0 cases; caption is contained in transcript in 39 cases (0.70%). Cross-creator duplicate text occurs in 21 cases (0.38%). Transcripts with >50% non-letter characters occur in 6 cases (0.11%).
- **Selection Audit:** Matched 7,046 vs unmatched 2,068 shows primary target $y_1$ mean 4.40 vs 4.16 (Cohen's $d = +0.099$), zero-duration share 51.4% vs 52.4% ($d = -0.020$), and caption missingness 5.86% vs 17.75% ($d = -0.375$).

**Reproduction Command:** `python -B paper_upgrade/benchmark_scripts/task_b96_matched_transcripts.py`