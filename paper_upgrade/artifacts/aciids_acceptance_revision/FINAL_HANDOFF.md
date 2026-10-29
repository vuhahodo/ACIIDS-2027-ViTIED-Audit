---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/final-handoff
title: FINAL_HANDOFF
type: note
---

# ACIIDS Track 2 V11 handoff, 2026-10-28

## Deliverables

- Teacher review: `paper_upgrade/ACIIDS_BAI_BAO_TIENG_VIET_V11.docx` (Vietnamese full text; generated from the same V11 source, with nine tables, one figure, 20 references). `paper_upgrade/artifacts/aciids_vietnamese/ACIIDS_BAI_BAO_TIENG_VIET_V11_preview.pdf` is an approximate Pandoc/Tectonic render of that DOCX, not a native Word export.
- English preview: `paper_upgrade/aciids_lncs_draft/submission_v11.tex` and `paper_upgrade/ACIIDS_V11_PREVIEW.pdf` (15 pages; matching PDF hash with draft build). The older `ACIIDS_FINAL_FOR_SUBMISSION.pdf` remains the prior version until the teacher/owner approves the English text.
- Saved-results archive: `paper_upgrade/ACIIDS_V11_REPRODUCTION.zip` (142 entries). In-archive SHA-256 verification passes for 141 payload files; the previous extracted-archive and inherited frozen-result verifiers passed before the final documentation-only repack. TeX rebuild from the extracted archive succeeds. No raw ViTIED CSV, MP4 or E5 cache is in the archive.
- Detailed audit: `task1/REVIEW_TRIAGE.md`, `task2/estimand_comparison.csv`, `task3/coverage_and_selection.md`, `task4/ROBUSTNESS_SUMMARY.md`, plus scripts/predictions/bootstrap draws and claim ledger under this directory.

## Main findings

The public corpus is 9,114 posts from 384 creators, including 383 photo-URL posts. Latest duration is zero-coded for 4,704 posts. Seven selected zero-coded MP4s have positive container duration (15.883–69.567 seconds); this does not estimate the population rate or identify the scraper mechanism.

For CatBoost on the primary target, the split-mean B-A contrast is +0.0267 (95% creator-bootstrap CI [-0.0186,+0.0730]); E5-B is +0.0380 ([+0.0061,+0.0670]). The two-contrast Bonferroni 97.5% interval for E5-B is [+0.0024,+0.0717]. These intervals condition on saved fits and reused creator splits. Concatenated-appearance point estimates differ and are now labeled separately.

The switch from pooled to split-mean as the preferred estimand followed the V10 audit and was not preregistered. The manuscript discloses this timing; its intervals remain exploratory.

Recoding the 258 latest `Share` strings as zero and refitting changes E5-B by +0.0007 (paired CI [-0.0078,+0.0095]); its meaning remains unknown. A zero-duration indicator adds ranking signal on matched recording controls with and without log age. On common eligible within-creator support, E5-minus-indicator is -0.0241 (CI [-0.0558,+0.0077]), so neither arm is established as better there. No causal, early-forecasting, SOTA or validated-content claim is made.

## Remaining author/venue gates

1. Teacher/owner reads the Vietnamese DOCX and settles the English wording. Author order, affiliations, ORCIDs, ethics/data-governance and overlap with earlier work require author confirmation.
2. Check the active EasyChair anonymity and track-selection instructions, run a similarity review, and attach the reproduction archive or provide an accessible supplement as appropriate.
3. The media four-arm refit is unresolved because only 14 selected files were measured; 4,348 posts have successful media-index entries but their container durations and content completeness have not been measured exhaustively. This is disclosed in the paper.
4. After approval, sync V11 (or the teacher-revised successor) into the upload PDF and submit. The official site lists 31 October 2026 as the extended deadline; the homepage gives 23:59 AoE. No upload or push was performed.

**Scientific limit:** Better presentation and the added checks may improve reviewability, but acceptance is a Program Committee decision and cannot be guaranteed.
