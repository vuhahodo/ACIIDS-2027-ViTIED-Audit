---
title: DASA_STYLE_WRITING_REVISION
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/dasa-style-writing-revision
---

# DASA-inspired writing revision of the ACIIDS submission

Date: 2026-10-19. Reference read: `DASA26_Submitted_Paper_INTERNAL_REFERENCE.pdf`
(six-page IEEE manuscript accepted with major revisions). The ACIIDS paper keeps
Springer LNCS/LNAI formatting; IEEE two-column layout is not copied.

## Writing decisions

- Replaced the dense abstract with a 156-word problem--design--principal
  finding--limitation narrative. The DASA reviewers asked its authors to revise
  their abstract, so its number-heavy abstract was not copied.
- Introduction now states two research questions: RQ1 concerns the evaluation
  unit; RQ2 concerns descriptor increments under creator-disjoint evaluation
  and their sensitivity. Contributions report empirical findings and their
  methods, rather than listing standard split practices as standalone novelty.
- Related Work now separates outcome horizons, short-video input/engagement
  measurement, and leakage/generalization. It ends by stating the unresolved
  gap addressed by this study.
- Data and Study Design defines the cohort, outcomes, and a table mapping the
  A--D short labels to concrete feature sets. A--D are input sets, not outcome
  classes or a proposed model architecture.
- Experimental Protocol separates partitions/estimators from metrics/inference.
  Results now answer RQ1 first, RQ2 second, and then present post-hoc
  measurement sensitivity. Discussion retains implications and limitations.
- Removed one low-priority descriptor subgroup paragraph from the short
  submission version. Full analysis remains in the research master/artifacts.

## Build and limits

Source: `paper_upgrade/aciids_lncs_draft/submission_lncs.tex`.
Upload PDF: `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` (14 pages).
The PDF compiles with no undefined references/citations, fatal errors, or
overfull boxes. Pages and key tables/figures were visually checked. The
previous source is backed up as
`paper_upgrade/artifacts/submission_lncs_before_dasa_style_revision.tex`.

This is a writing/organization pass. No model was refitted and no scientific
number was changed. Machine descriptors still lack human validation; the
primary target remains views dominated and retrospective. DASA's positive
acceptance decision cannot be transferred to ACIIDS or used as evidence that
this paper will be accepted.