---
title: ROUND9_BENCHMARK_AND_TCR_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round9-benchmark-and-tcr-audit
---

# Round 9: benchmark protocol and submission correction

Date: 2026-10-20. Submission source: paper_upgrade/aciids_lncs_draft/submission_lncs.tex.
This audit does not change the frozen primary splits, budgets, target, or 12/36-test
families.

## Frozen benchmark verification

task_b59_protocol_audit.py checks the pooled input against SPLIT_MANIFEST.csv,
the 14 descriptor columns, and the implemented task_b12_upgraded_benchmark.py
feature matrices for every seed. Full counts are in ROUND9_PROTOCOL_AUDIT.md.

- 7,046 unique video IDs and 358 creators; source rows, split rows, and descriptor
  rows align.
- Every split has 286 train creators, 72 test creators, zero creator and video
  overlap. Across the five test sets, 241 distinct creators appear.
- Implemented feature sets have exactly 6/26/20/40 columns and match
  FEATURE_BUDGET_MANIFEST.csv. No forbidden scrape-time, engagement, age, or
  creator-identity columns enter A--D.
- The feature pipeline fits TF-IDF/SVD on train and transforms test.
  Ridge inner GroupKFold calls it with inner-train and inner-validation rows.
  The target pipeline fits the q99 cap and missing-share median on outer train.
- This audit does not establish descriptor accuracy, near-duplicate-media
  independence, candidate exclusion provenance, or temporal generalization.

## Exploratory three-head ranking correction

The prior M0--M8 ablation (task_b57_pareto_ablation_grid.py) converted raw
held-out outputs to percentile ranks within each held-out batch. That code
does not implement the frozen training ECDF described in the previous paper
draft. The demo API (paper_upgrade/app/api.py) uses synthetic reference
distributions and hand-written score formulas, not the fitted benchmark heads;
its latency and deployment claims are not benchmark evidence.

task_b58_train_ecdf_audit.py refits the recovered-duration Budget B/D global
regressors, the PairLogit ranker, and the tail classifier on each outer training
partition. Its B/D held-out predictions reproduce the Round 8 sensitivity
predictions within 1e-6. Each head's ECDF is fitted on its training
predictions and applied unchanged to held-out scores. The script saves all
nine model seed metrics and row-level predictions under
tcr_train_ecdf_audit/. It makes 1,000 paired creator-cluster bootstrap draws
over 241 distinct test creators:

| Contrast | Metric | Delta | 95% percentile CI |
|---|---|---:|---:|
| M7 minus recovered-duration D | Pooled Spearman | +0.017980 | [-0.000412, +0.036191] |
| M7 minus recovered-duration D | Creator-centered Spearman | +0.022733 | [+0.006105, +0.038578] |
| M7 minus recovered-duration D | NDCG@Top-10% | +0.004979 | [-0.009609, +0.026097] |
| M7 minus recovered-duration D | P@Top-10% | +0.017510 | [-0.000941, +0.038831] |
| M7 minus recovered-duration B | Pooled Spearman | +0.046511 | [+0.018383, +0.075973] |
| M7 minus recovered-duration B | Creator-centered Spearman | +0.015173 | [-0.005915, +0.036940] |

The mixture weights were inspected after exploratory work, so these intervals
are descriptive, unadjusted for weight/model selection, and do not validate
M7 as a new algorithm. ECDF reference values are in-sample training outputs;
future algorithm research should select weights on creator-grouped inner
validation and evaluate on an untouched outer partition. The repaired-duration
mixture is not numerically pooled with the original-duration primary benchmark.

## Submission manuscript changes and handoff

The submission now has two benchmark research questions, a compact protocol
table, a shorter abstract, and a limited exploratory mixture result. It
removes unsupported statements that top-decile retrieval clearly degrades,
that the three-head mixture resolves pooled and tail objectives, and that a
production API with measured sub-5 ms inference was evaluated. Duration
repair and missing descriptor validation remain explicit limitations.

The source compiles to a 13-page LNCS PDF (two Tectonic passes), with no
undefined citations/references or overfull boxes in the build log. Before
upload, the authors must confirm the intended author/affiliation presentation
and any track-specific EasyChair requirements. No claim of acceptance follows
from these checks.