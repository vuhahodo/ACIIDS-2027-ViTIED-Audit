---
title: ACIIDS_SUBMISSION_HANDOFF
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-submission-handoff
---

# ACIIDS submission draft handoff — 2026-10-19

## Files

- Submission source: `paper_upgrade/aciids_lncs_draft/submission_lncs.tex`.
- Submission PDF: `paper_upgrade/ACIIDS_SUBMISSION_DRAFT.pdf` (14 pages after the DASA-inspired writing revision, LNCS/LNAI; build completed without undefined references, undefined citations, fatal errors, or overfull boxes). Fontconfig and underfull warnings remain but do not block PDF generation.
- Upload copy: `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` (byte-identical to the submission PDF above).
- Full 25-page research master remains at `paper_upgrade/aciids_lncs_draft/main_lncs.tex` and `paper_upgrade/TEAM_REVISION.pdf`; do not submit the full master by mistake.
- Submission figure source: `paper_upgrade/benchmark_scripts/task_b27_submission_figure.py`; output `paper_upgrade/aciids_lncs_draft/figures/fig_submission_protocol_duration.pdf`.

## Editorial and scientific decisions

The submission version places protocol sensitivity first: same-five-fold video-random vs creator-grouped CatBoost D `0.5963` vs `0.4278`. It reports the primary CatBoost D--B `+0.0466`, the entire 12-test primary family, Holm adjustments, the broader 36-test adjustment, within-creator refit `+0.0095` with CI crossing zero, 3,621 zero-coded duration records with unknown source meaning, exploratory duration-stratum refits, alternate-target uncertainty, and lack of top-decile evidence. It calls the target a views-dominated author-defined retrospective proxy. It states that descriptor human validation is future work. It does not claim a causal content effect, fixed-horizon forecast, or percentage of gain attributable to creators.

The submission version is the concise manuscript. The research master retains detailed sensitivity outputs and tables for later appendix/rebuttal. Round 8 added the public-source snapshot and duration-repair audit; see `ROUND8_SOURCE_PANEL_AND_REPAIR.md`. The later DASA-inspired writing pass added explicit RQ1/RQ2, aligned Results with those questions, defined A--D in a feature-set table, and separated Data/Study Design from Experimental Protocol. No underlying dataset or code was deleted. The 14-page PDF was visually checked, including the abstract, figures, tables, and references; no clipped text, overlapping figures, or malformed equation was observed. References end on page 14.

## Venue check

The [ACIIDS 2027 submission page](https://aciids.pwr.edu.pl/2027/submit.html) states 12--15 pages including references, absolute maximum 25 pages, possible charges above standard length, LNCS/LNAI PDF, and extended deadline 31 October 2026. The current 14-page PDF meets the stated page range. The public page does not state an author-anonymity rule; the author should check any track-specific EasyChair instructions before submission.

## Author facts still needed before upload

1. Confirm authors, affiliations, and whether the submitted PDF should identify them. The draft currently contains the existing author block and ORCIDs.
2. ViTIED is a published public academic dataset; its secondary analysis is documented in the manuscript and is not treated as an unresolved IRB task. Only answer venue-specific declarations about the authors' own processing if the submission system asks for them.
3. Confirm before any optional release of scripts, row-level CSV/JSON descriptors, post URLs, or video media. The PDF makes no unverified public-release claim.
4. Of the 3,621 duration=`00:00` records, 919 have positive duration in another public scrape. The remaining 2,702 are unresolved; do not call them videos shorter than five seconds.
5. Confirm exact LLM prompt and request settings if they can be recovered. The draft says their provenance has not been verified.

Human labeling may be performed later, as requested by the author. The manuscript explicitly reports its absence as a limitation. No claim of acceptance can be made before peer review.
