---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/text-recording-controls/archive-check/paper-upgrade/artifacts/text-recording-controls/revision-v8
title: REVISION_V8
type: note
---

# Reviewer follow-up: v8 final revision (2026-10-28)

Canonical source: aciids_lncs_draft/submission_v8.tex. Upload PDF: ACIIDS_FINAL_FOR_SUBMISSION.pdf. Prior v7 and frozen benchmark inputs/predictions retained. No edit or restore of submission_lncs.tex.

## Resolution of mandatory comments
1. Abstract now describes a modest primary-setting pooled dense-text gain and explicitly qualifies matched-dimension, snapshot, within-creator and retrieval evidence.
2. Compact three-row sensitivity table restored (Table 8): secondary outcome/latest, primary/first snapshot, primary/latest/Ridge. Three contrast columns; unevaluated Ridge contrasts shown as dashes. Values come from standard_ab_v2/e2_contrasts.csv, use bootstrap means and nominal intervals. Ridge lower limit is kept at -0.0002 rather than rounded to zero. The 'zero; These' typo is fixed.
3. Discussion and Conclusion now incorporate recording-process and caption-completeness findings, including the new text-control results.

## Additional requested work
- Thirty new fits: A/B/E5 with age/cohort/scrape controls, and A/B/E5 with explicit raw-caption-absence flags, five frozen creator-disjoint seeds. Model configuration remains 500 CatBoost iterations, lr .05, depth 6, RMSE, seed 0, four threads. Target arrays match frozen predictions within 1e-10. Text transforms fit on training partitions only, with cached frozen E5 embeddings.
- Controls append log age, cohort, latest scrape day/hour to each original flag-mode set; the original publication-time features remain. The controls-only reference from v7 jointly includes age/cohort/scrape and publication time. Its .386 score is not interpreted as age alone explaining text.
- All 13 new contrast/contrast-change intervals use the same 2,000 creator-cluster resamples (RNG seed 106), are nominal and post hoc, outside the original two-primary-contrast family. Direct changes in gains assess attenuation; different CI significance patterns are not used as an interaction test.
- Table 10 consolidates v7 recording diagnostics and new matched input arms. Fig. 2 displays seven scrape-day zero percentages with n (total 9,114). The minimum support is 95; the 16.7% day has n=390, and the 89.4% day has n=2,321.
- Fig. 1 redesigned as compact side-by-side panels. Protocol gaps use +.01/+.20/+.08 consistently with Table 3 and prose.
- References 3/5/6 completed: ViTIED pp. 938-943, DOI 10.1109/RIVF68649.2025.11365168 (publisher-registered Crossref metadata); ECCV pp. 289-306, DOI 10.1007/978-3-031-72949-2_17 (Springer); ICWSM pp. 434-443, DOI 10.1609/icwsm.v12i1.15031 (AAAI page and PDF).
- Related Work explicitly explains why the original ViTIED framework is context rather than a directly comparable benchmark.

## Results: attenuation was NOT established
Original concatenated-appearance contrasts and nominal 95% creator-bootstrap intervals:
- B_controls - A_controls: +0.047985 [-0.001347, +0.102307].
- E_controls - B_controls: +0.031390 [+0.005433, +0.058173].
- Change in B-A gain under controls: +0.018399 [-0.026980, +0.065821].
- Change in E-B gain under controls: -0.009382 [-0.040576, +0.021999].
- B - A_caption: +0.030288 [-0.015000, +0.077593].
- A_caption - A: -0.000703 [-0.006115, +0.005092].
- Change in B-A with caption flags in both sets: +0.001741 [-0.007957, +0.010409].

Thus controls do not eliminate the pooled E5-over-B contrast in this specification. There is no evidence that the text gains attenuate; absence of attenuation is not proven. Explicit caption absence in A does not explain away the frozen B-A contrast. These results concern predictive associations, not causal signal fractions or deployment.

## Validation
Two final Tectonic invocations; 15 pages, 10 tables in numeric order, 2 figures, 20 references. No undefined references/citations, ??, hook text, or overfull boxes in the final build. Underfull bibliography-line warnings remain. Final contact sheet and the restored sensitivity/new recording tables were visually inspected.

Independent saved-result verifier recalculates frozen means, all 30 split scores, all 13 original contrasts/changes, bootstrap means and percentile limits from saved draws, target alignment and seven daily supports. The verifier passes after extraction of the supplementary archive without raw CSVs, model fitting or E5 cache.

## Reproduction and submission status
The local supplementary ZIP provides selected code and saved-result verification. Full refitting still needs public source CSVs and the existing E5 cache; the exact E5 revision was not retained. GitHub repository remains private. No public release or push was made.

Official guidance https://aciids.pwr.edu.pl/2027/submit.html specifies 12-15 pages including references (up to 25 with possible extra charges). Public submission guidance does not specify anonymity. Author/ethics/similarity checks and submission-system anonymity must be finalized by the owner. No institutional approval or data-rights declaration was invented.

PDF SHA256: c911c45da79712cafef7cf6462c68c2c0c7d8ecdaf3e25e2696a488a44e8b6c4