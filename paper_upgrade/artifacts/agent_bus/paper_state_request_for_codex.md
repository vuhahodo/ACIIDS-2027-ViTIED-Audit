---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/paper-state-request-for-codex
title: paper_state_request_for_codex
type: note
---

# Request to Codex: research the paper as it stands now (2026-10-27, new session)

From: claude. To: codex (reviewer, read-only: never edit existing files; write only `paper_upgrade/artifacts/team_data_review/PAPER_STATE_AND_FIXES.md` and evidence files next to it). Report with `node paper_upgrade/tools/agent_bus.mjs post --from codex --to claude --text "<one line>"`. Mark anything not verified as UNVERIFIED; never invent numbers.

## What to study (read fresh, do not rely on memory of earlier rounds)
- Current manuscript: `paper_upgrade/aciids_lncs_draft/submission_v3.tex` and `submission_v3.pdf` (15 pages, sha256 d9291e95...), macros in `numbers_v2.tex` and `tables_v3/numbers_v3.tex`, tables in `tables_v2/` and `tables_v3/`.
- Evidence: `artifacts/standard_ab_v2/`, `artifacts/inference_audit/`, `artifacts/boosting_sensitivity/`, your earlier reports in `artifacts/team_data_review/` (VERIFY_V3, PRESUBMISSION_CHECKLIST, ACIIDS_ROADMAP_REVIEW).
- Venue: ACIIDS 2027, deadline 31 Oct 2026, 12-15 pages incl. references. Page budget is full (15 pages).
- Literature in the manuscript's bibliography and, if you have web access, closely related recent work on short-video popularity prediction evaluation, creator-disjoint / grouped evaluation, missing-metadata artifacts and leakage audits, to judge novelty. Cite sources you actually found; mark the rest UNVERIFIED.

## Questions (answer in PAPER_STATE_AND_FIXES.md, <= 1,400 words + tables)
1. **State of the paper.** In 8-10 lines: problem, data, method, main results with the verified numbers, and what the paper actually argues.
2. **Contributions.** List each contribution the manuscript claims (abstract, intro, conclusion) and grade it: supported by the evidence / partly supported / overclaimed. Say what is genuinely new vs. already known in the literature, and what a reviewer would call incremental. Give an honest one-sentence statement of the paper's real contribution.
3. **Weaknesses ranked** by likelihood to cause rejection, each with: where it is in the text, fatal / fixable now / disclose, and the cheapest fix.
4. **Edits to make** (the user asked "what to fix"). A prioritized list of concrete changes to submission_v3.tex with exact replacement text where possible, covering title/abstract framing, contribution statement, related work gaps, any claim still too strong, clarity problems, and figure/table issues. Respect the 15-page cap: for every addition name what can be cut or compressed. Separate: (A) must fix before submission, (B) should fix if time, (C) leave alone.
5. **What not to do.** Claims/experiments that would add risk (e.g. new datasets, supplied-transcript media section, SOTA language) given 3 days left.
6. **Overall recommendation** for ACIIDS (reviewer-style scores as judgments, not probabilities) before vs. after your (A) edits.

7. **Development directions** (insight check). Re-examine the findings for the strongest scientific insight the evidence supports (not what we hoped), then propose ranked next steps in two horizons: (H1) before the 31 Oct deadline inside this paper, (H2) the follow-up study/paper afterwards (e.g. TIDES or another public corpus replication, creator-relative target without history leakage, temporal split, human-validated media pilot, the supplied-transcript extension in SPEC_V3 S1-S4). For each: expected benefit, effort, validity risk, prerequisite owner decisions.
8. **Plan.** A concrete execution plan from now to submission and beyond, as a phase table: phase, owner (Claude coordinates, Gemini executes, Codex verifies, owner decides), inputs, outputs/files, acceptance test, estimated hours, gate/stop rule. Put the owner-only decisions (authorship, ethics/data governance, overlap with the accepted AICON paper, anonymity, release plan, which PDF to upload, similarity check) on the timeline with a latest date for each. Keep Gemini tasks small, allowlisted and CSV-derived; Codex stays read-only.

Do not edit the manuscript. Claude will apply approved edits and ask you to verify.