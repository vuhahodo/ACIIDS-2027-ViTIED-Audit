---
title: ROUND14_SUBMISSION_REVIEW_PLAN
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round14-submission-review-plan
---

# Round 14 submission review and visual revision plan (2026-10-20)

## Reviewed artifact

- `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`, 14 pages, and its source
  `paper_upgrade/aciids_lncs_draft/submission_lncs.tex`.
- The PDF has no detected overfull boxes or undefined references. The build log
  has five underfull-box notices. All pages rendered; no clipping was seen.
- Official ACIIDS 2027 submission guidance currently says 12--15 pages
  including figures, tables and references, with an extended 31 October 2026
  deadline: <https://aciids.pwr.edu.pl/2027/submit.html>.

## Review verdict

The formal format is acceptable, but the paper should not be submitted as-is.
The title/abstract still foreground a multi-head contribution, while the new
nested E5 condition selected its validation-best baseline in all five seeds:
selected-minus-comparator macro pair concordance is exactly 0, CI [0, 0].
This result is in `mixture_method/RESULTS.md` but not in the submission PDF.
The new E5/duration study uses uncapped log1p(views/age), whereas the frozen
primary paper uses the winsorized weighted composite; these results must not
be presented as a direct rerun of Table 4.

## Visual findings

1. Figure 1 on PDF page 3 repeats the A--D budget definitions already in
   Table 2. Embedded labels are about 4.8--6.2 pt at final size.
2. Figure 2 on page 9 is scaled from a 729 pt source into 0.78 column width;
   some final labels are about 3 pt. The two panels cannot be read comfortably
   at normal PDF zoom or in print.
3. Table 5 on page 10 is dense but its main contrast remains readable.
   Table 6 on page 11 uses some 6 pt text and gives considerable space to
   exploratory mixture variants without a confirmed method gain.
4. Results pages rely mostly on paragraphs and dense tables. The key message
   (pooled association, unresolved within/tail benefit, duration sensitivity)
   lacks a legible visual summary.

Springer recommends that figures stand alone, supplement rather than repeat
text, and use legible fonts and labels:
<https://www.springernature.com/gp/authors/campaigns/writing-a-manuscript/images>.

## Prioritized execution plan

### P0 — Scientific consistency before visual polish

1. Decide on the auditable-benchmark/negative-results framing. Recommended:
   remove an implied validated method gain from the title and abstract, keep
   the legacy post-hoc M7 analysis explicitly exploratory, and add one concise
   sentence reporting that the later nested E5 selector reverted to the
   comparator in all five reused outer seeds. Do not claim SOTA or independent
   confirmation. A full new-method paper would need independent evidence.
2. If retaining the RQ2 claim as a primary positive result, rerun E5-versus-
   TF-IDF and duration-missing/drop-all contrasts on the **exact frozen primary
   outcome**, same creator splits and CatBoost settings. Report paired creator
   intervals as a newly declared sensitivity family; do not reuse the old
   12/36-test Holm p-values. If this cannot be completed, describe the current
   E5 results only as an alternative-outcome sensitivity.
3. Keep the limitations about 2,702 unresolved zero durations, unvalidated
   VLM descriptors, repeated creator reuse, and retrospective reach.

### P1 — Make the main evidence legible

4. Remove the small Figure 1 or replace it with a nonredundant, single-column
   results graphic. Keep Table 2 as the authoritative budget definition.
5. Redraw Figure 2 at final column width. Stack the protocol comparison and
   duration-status forest plot vertically, use direct labels, show the zero
   line, and keep all final-size labels at least about 7--8 pt. Verify in
   grayscale and at 100% PDF zoom. If page space is tight, use the freed space
   from Figure 1 and allow up to 15 total pages.
6. Simplify Table 6 to the minimum legacy contrasts needed for the discussion
   (for example M0 versus inspected M7), moving M3/M4/M8 details to a linked
   audit artifact if permitted by the submission system. Keep the post-hoc
   caveat in the caption. Avoid silently blending old and new targets.

### P2 — Final quality gate

7. Rebuild PDF; check 12--15 pages, all figure text readable at 100%, all
   figures referenced, no overfull boxes, undefined references or clipped
   content, and captions understandable without the surrounding paragraph.
8. Recheck every number in abstract, results and conclusion against the exact
   table/CSV source. Confirm author/ethics/data-governance statements and any
   EasyChair anonymity requirement from the live submission workflow; these
   cannot be inferred from the available data.

No manuscript or submission PDF edits were made in this review pass.

## Implementation and final quality gate (2026-10-20)

The review plan above records the *pre-revision* state. Its P0--P2 changes
have now been implemented in `aciids_lncs_draft/submission_lncs.tex` and the
synced `ACIIDS_FINAL_FOR_SUBMISSION.pdf`:

- The title/abstract/conclusion frame an auditable creator cold-start
  benchmark. The inspected M7 mixture remains explicitly post-hoc, and the
  nested E5 selector's five-of-five fallback is reported. No validated
  algorithmic gain or independent confirmation is claimed.
- A new exact-primary-target E5/duration CatBoost sensitivity uses the same
  five split manifests and fold-specific target. The frozen TF--IDF/raw arm
  reproduces all 13,908 original B/D predictions exactly. Full results and
  unadjusted paired creator intervals are in
  `primary_e5_duration/RESULTS.md` and its CSVs; they are kept separate from
  the original Holm families and the alternative-outcome nested study.
- Redundant small Figure 1 was removed. The main-result vector figure is
  redrawn at final column width, with direct labels and a visible zero line;
  grayscale and final-page render were inspected. The figure now follows the
  Results heading in reading order. The mixture table is reduced to M0/M7;
  a six-row matched text/duration table makes the reviewer-critical sensitivity
  visible.
- The final PDF is **15 pages**, within the current 12--15-page guidance.
  All pages render, the result figure and new table are legible, and the log
  has no overfull boxes, undefined references, missing characters, or fatal
  errors. A few underfull-box warnings remain. The PDF has 20 references.

Remaining author-dependent items are human agreement against the automated
descriptors, verified provenance for the 2,702 unrecovered zero durations,
ethics/data-governance declarations, and the live submission system's
anonymity requirements. These were not invented or represented as complete.
