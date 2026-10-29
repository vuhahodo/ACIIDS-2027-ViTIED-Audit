---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/presubmission-checklist
title: PRESUBMISSION_CHECKLIST
type: note
---

# ACIIDS pre-submission checklist

Prepared 2026-10-27 for the current submission_v3.pdf. Scientific text and G3 have PASS verdicts; **G4 verification is still pending**. This checklist does not authorize upload or a git commit.

## Venue and file checks

- [x] Official [ACIIDS 2027 submission guidelines](https://aciids.pwr.edu.pl/2027/submit.html) checked this turn: extended deadline **31 October 2026**, Springer LNCS/LNAI PDF, normally **12–15 pages including references**, absolute maximum 25 with possible additional charges. Submit through EasyChair. Exact cutoff time/timezone and track-specific instructions are **UNVERIFIED**; owner must check the live submission form.
- [x] Reviewed v3 PDF has **15 pages**, no extracted `??` reference markers, and visual spots at the abstract/new tables show no clipping. It is at the upper end of the stated normal range. Recount and visually read the final file after any change.
- [ ] **Anonymity/blind-review requirement UNVERIFIED.** The public guidelines inspected do not specify it. Current v3 visibly includes names, affiliations, ORCIDs and email addresses. Owner must check the selected track/EasyChair instructions before choosing an identified or anonymized upload; do not assume either rule.
- [ ] G4 must pass a clean-directory smoke that parses the actual v3 macro dependencies, validates source hashes and does not use copied headline constants. Verify the bundle's rights/redaction scope and reproduction instructions.
- [ ] Confirm the upload file explicitly. Current reviewed draft is `aciids_lncs_draft/submission_v3.pdf`; do not assume ACIIDS_FINAL_FOR_SUBMISSION.pdf has been synchronized to it. Record the final byte hash and check the EasyChair preview/receipt.

Reviewed v3 SHA-256: `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329`. Final verification records are in VERIFY_V3.md and VERIFY_V3_final_artifact_hashes.json.

## Comparison with the supplied accepted AICON paper

| Item | ACIIDS v3 | Supplied AICON manuscript |
|---|---|---|
| Authors | Nga Le-Thi-Thu; Ha Do-Phuc-Vu; Thanh Truong-Cong-Hoang | Same three, plus Bich Le-Thi-Ngoc; order differs |
| Dataset described | Full public ViTIED: 9,114 posts, 384 creators | TIDES: experimental cohort 135,460 posts, 4,717 creators |
| Outcome/question | Retrospective views-dominated average-rate proxy; protocol and duration-recording audit | Creator-relative Breakout Score from historical context; information-source analysis |
| Main evidence | Creator-disjoint/post-random gap, duration flag/drop/repair, text sensitivity, within/tail distinctions | Nested content/style/text/history sets, macro ranking, top-K, SHAP and historical-depth sensitivity |
| Tables/figures | Protocol/duration plots and audit/contrast/threshold tables | Model-set line plot, SHAP group plots/top-feature bars and different model/history tables |

Acceptance status is owner-reported, not independently confirmed by an acceptance letter. The supplied PDF/text identify a different study. Dataset names and cohort sizes differ; **raw video/creator disjointness between ViTIED and TIDES is UNVERIFIED** without both identifier sets. A TIDES-named folder path containing ViTIED media proves neither dataset identity nor independence.

Read-only text screen: after Unicode/whitespace normalization, line-break dehyphenation and reference/page-furniture removal, **zero identical normalized sentences of at least 12 words** were found among 165 v3 and 154 AICON extracted sentence units. The longest shared aligned token block was **11 words**, an institutional affiliation phrase. These units can include headings/table text; PDF segmentation is imperfect. Shared authorship/affiliation and common methodological vocabulary are expected. These counts are **not a plagiarism percentage or a clearance certificate**.

Caption/table-content review and visual comparison of the v3 main figure with all three AICON figures found **no apparent reused table or figure**. The displayed analyses/numbers differ. Conceptual parallels remain: nested inputs, creator-disjoint evaluation, rank metrics, threshold sensitivity and RQ-to-results organization. The AICON history-depth threshold changes available history/cohort construction; v3's test-post threshold changes the evaluation population with fits held fixed. Do not present these as the same experiment. PDF raster-hash matching alone cannot exclude graphic reuse because v3's figure is vector-based.

Evidence: PRESUBMISSION_sentence_overlap.csv, PRESUBMISSION_shared_phrases.csv, PRESUBMISSION_overlap_summary.json, presubmission_overlap_check.py and the rendered comparison pages in this directory.

## Owner confirmations before upload

- [ ] All authors approve content, author order, affiliations, ORCIDs, correspondence and submission; the difference from AICON's author list is deliberate and agreed.
- [ ] Run the team's authorized similarity checker on the final PDF, review actual matches including self-overlap and shared methods, and retain its report. The official venue states original/unpublished work, prohibits simultaneous submission, and screens self-plagiarism. This local two-document check does not cover other papers, theses or web sources. [Official policy](https://aciids.pwr.edu.pl/2027/submit.html)
- [ ] Confirm AICON's accepted/camera-ready version, publication status and material overlap; determine the appropriate related-work citation and any confidential disclosure to the editor/track. Current v3 does not cite that paper. Shared authors alone do not establish duplicate publication; owner must accurately distinguish datasets, targets, experiments and contribution. Do not copy figures/text or add new science to its closed camera-ready.
- [ ] Confirm ViTIED CSV reuse terms, required attribution and the authors' actual ethics/data-governance status. Public accessibility is not an unrestricted media/derived-data release licence. Do not invent approval, exemption or consent statements.
- [ ] Confirm the truthful release plan and the existing “available upon reasonable request” promise. The supplied-transcript/media extension remains internal; do not add unverified annotation or hook-independence claims to the submission.
- [ ] Human read of the entire final PDF, bibliography/reference accuracy and EasyChair metadata; choose the correct track, confirm cutoff/timezone, upload the intended bytes, and retain receipt. Registration/presentation obligations apply if accepted under the published guidelines.

**Ready for final submission decision only after G4 PASS and the owner confirmations above.** No acceptance outcome is guaranteed.