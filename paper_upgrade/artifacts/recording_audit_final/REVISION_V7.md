---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/recording-audit-final/revision-v7
title: REVISION_V7
type: note
---

# Reviewer-driven v7 revision ? 2026-10-28

Source: aciids_lncs_draft/submission_v7.tex. Upload PDF: ACIIDS_FINAL_FOR_SUBMISSION.pdf. Earlier versions preserved. submission_lncs.tex was not edited or restored during this revision.

## Editorial changes
- New title: Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED.
- Abstract now states three findings and omits the incompatible cross-protocol gap arithmetic. Contributions added.
- Related Work expanded from 14 to 20 references, checked against primary online sources. New coverage: micro-video multimodal prediction, Instagram within-profile prediction, recommendation cold start, supervised learning with missing values.
- Removed DE/TreeSHAP head optimization, unexplained outcome/state codes, rank-covariance bounds and the stress-test table from the main manuscript. Existing research artifacts preserved.
- Removed the manual-200-item statement and earlier selected-subset narrative, which did not provide relevant validation evidence for this study.
- Explained GroupShuffleSplit versus GroupKFold and split-mean, concatenated centered and macro within-creator scores. Main tables retain frozen values.
- Removed redundant robustness and LightGBM tables while retaining relevant findings in prose. Nine tables now appear in numeric order. Figure placement and width adjusted without changing LNCS fonts or margins.

## Numerical correction found during revision
The old stress-test generator task_b104_make_v6_tables.py hardcodes centered rho=0.0543 and NDCG=0.7013 in its Set A base row. The 0.0543 value was not reproduced from the main frozen predictions: creator-centering the concatenated latest/y1 test appearances gives A=0.114154, B=0.111493, E5=0.105873. The primary table's split means are approximately 0.114, 0.114, 0.106. The old base value was removed, not rationalized as another valid estimand. My previous review incorrectly accepted that stress-test row; this revision corrects it. The old generator and outputs remain historical and must not be used for v7.

## New post-hoc recording audit
Code: benchmark_scripts/task_b105_recording_audit.py. Twenty fits: four arms by five creator-disjoint seeds. Same primary targets; labels matched frozen predictions within 1e-10. No creator ID input in predictive fits. Controls: log age, cohort, scrape day/hour, publication hour/weekday. CatBoost: 500 iterations, learning rate .05, depth 6, seed 0, four threads. Three paired 2,000-draw creator-cluster bootstrap contrasts, outside the declared two-primary-contrast family.

237/384 creators have both zero and positive durations; 106 all-zero, 41 no-zero. Zero prevalence across latest scrape days is 16.7?89.4%; age-quartile prevalence is 44.3?61.5%. Captions are absent in 8.6% of the corpus (initial 8.1%, streaming 10.6%). Source-last versus benchmark-last-non-null caption absence rates were checked and agree.

Original concatenated-appearance gains and nominal 95% percentile intervals:
- Controls+zero versus controls: +0.087836 [0.049388, 0.126891].
- Controls+caption absence versus controls: +0.017762 [0.005311, 0.030953].
- Both indicators versus zero arm: +0.002597 [-0.004758, 0.009908].

Descriptive full-corpus rank-residual correlations after creator fixed effects, a five-knot cubic age spline, cohort and scrape-day controls: zero indicator -0.139201; caption absence -0.036527. No CI or causal interpretation. These results narrow observable explanations; they do not identify scraper behavior or eliminate unmeasured confounding.

## Validation and delivery
- Two final Tectonic invocations completed; 15 pages, 9 tables, 20 references; no undefined references/citations or ?? in extracted text; no hook text.
- Final page contact sheet visually inspected. Minor TeX spacing warnings remain; maximum horizontal overfull is 0.83524 pt.
- Frozen headline means independently recalculated: A .361361, B .388096, E5 .426089.
- Local supplementary archive created and its verifier run successfully after extraction in a separate directory. It includes saved results and selected code; full refitting requires public CSVs and local E5 cache. No raw media or private labels are included.
- GitHub repo thanhkira16/RIVF is PRIVATE. No public availability claim or push was made. The manuscript describes an accompanying reproduction archive; upload it as supplementary material or finalize a persistent accessible link before submission.

## Administrative checks
Official ACIIDS 2027 submission guidance (https://aciids.pwr.edu.pl/2027/submit.html) states 12?15 pages including figures, tables and references; max 25 with possible extra charges; extended deadline 31 October 2026. That public page does not specify anonymity or an exact closing timezone. Author/ORCID correctness, author/institution ethics status, reuse terms, overlap with prior publications, similarity checking and submission-system rules still require owner confirmation. No approval or governance statement was invented.

PDF SHA256: 8da3f660e1a0723371d3f30b382b47f556ae572cff1f684ff37f3d0e6cc8aeb5