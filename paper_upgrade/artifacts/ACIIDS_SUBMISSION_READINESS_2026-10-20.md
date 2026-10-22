---
title: ACIIDS_SUBMISSION_READINESS_2026-10-20
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-submission-readiness-2026-10-20
---

# ACIIDS submission readiness (2026-10-20)

Submission source: `paper_upgrade/aciids_lncs_draft/submission_lncs.tex`.
Upload PDF: `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`.

## Changes in this pass

- Retitled the submission as a retrospective **reach-ranking** audit, aligning the title, abstract, and keywords with the views-dominated primary outcome. The frozen target, splits, reported estimates, and statistical families were not changed.
- Added post-hoc held-out label comparisons to the outcome definition: mean Spearman 0.9989 against uncapped views/hour and 0.0910 against interactions/views, from `ROUND11_TARGET_CONSTRUCT_RESEARCH.md`. These comparisons are descriptive and not an independent validation cohort.
- Made explicit that the later view-growth sensitivity uses text/descriptors from the selected last-row record; it cannot establish first-scrape feature availability or deployment-time forecasting.

## Mechanical checks

- Two Tectonic builds succeeded; the upload PDF is synchronized with the source.
- PDF has 14 A4 pages, within the ACIIDS 2027 stated standard 12--15-page range.
- Static audit: 15 bibliography entries are all cited; 15 labels resolve; every figure and table is cited before its environment; no empty page or fatal LaTeX error.
- Tectonic emitted underfull-box and local Fontconfig warnings, but no overfull box, undefined reference/citation, or fatal error. These checks are not visual proofreading or plagiarism screening.

## Human confirmation before EasyChair upload

1. Confirm author names, affiliations, ORCIDs, correspondence emails, and any track-specific anonymity instruction.
2. Read the rendered PDF visually, especially page 1, figures, tables, and references; run institutional spelling/grammar and similarity checks. Automated source/PDF checks do not certify either.
3. Confirm that this is original work not submitted simultaneously elsewhere; venue policy disallows simultaneous submission and self-plagiarism.
4. Confirm any declarations EasyChair requests about dataset processing and release. Do not claim human validation of machine descriptors or verified availability of the original model prompt/media.
5. Upload `ACIIDS_FINAL_FOR_SUBMISSION.pdf`, not the 25-page research master. Official ACIIDS 2027 page currently lists 31 October 2026 as the extended deadline; recheck EasyChair at submission time.

Official venue requirements: https://aciids.pwr.edu.pl/2027/submit.html .

## Reviewer-style editorial pass

- Corrected the gain-difference row label to specify log-views gain minus interactions/view gain; the estimate and interval were not changed.
- Removed internal revision-history wording from the ECDF method and mixture results, while retaining the fact that mixture weights were selected post hoc.
- Renamed the variance/tail subsection and clarified that the descriptive ICC and Gini were calculated by different formulas on the full cohort. Rechecked the saved diagnostics: ICC `0.772562`; Gini `0.772681`.
- Added three directly relevant references on grouped validation, watch-time engagement, and short-video behavior data. The manuscript now presents its methodological audit contribution in the Introduction.
- Explained that duration-coding sensitivity is compatible with a descriptor-as-missing-duration-proxy hypothesis but does not establish it. Added a limited data-provenance/availability statement without claiming public release of code, descriptors, or media.
- Verified first-page author order in the built PDF: Nga Le-Thi-Thu; Ha Do-Phuc-Vu; Thanh Truong-Cong-Hoang.

No acceptance or SOTA claim follows from this audit.
