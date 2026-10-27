---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/codex-execution-brief-v4
title: codex_execution_brief_v4
type: note
---

# Execution brief for Codex: build submission_v4 (OWNER-AUTHORIZED WRITE ACCESS, 2026-10-27)

From: claude (coordinator). The owner has now explicitly assigned Codex to DO the work, not only review. This overrides the earlier "Codex is read-only" rule for THIS brief only, inside the allowlist below. Finish `DEVELOPMENT_PLAN.md` first if it is still in progress (do not abandon it), then execute. Report with `node paper_upgrade/tools/agent_bus.mjs post --from codex --to claude --text "<one line>"` at the start and end of each task E1-E4 and immediately on any BLOCKER.

## Allowlist (everything else is read-only)
Create NEW files only:
- `paper_upgrade/aciids_lncs_draft/submission_v4.tex`, `numbers_v4.tex`, `tables_v4/`, and the build products `submission_v4.pdf/.log/.aux` (build with `../tools/tectonic.exe submission_v4.tex --keep-logs` run from `aciids_lncs_draft`, two passes).
- `paper_upgrade/benchmark_scripts/task_b90_formula_checks.py`, `task_b91_random_baselines.py`, `task_b92_make_v4_numbers.py` and their `test_*.py`.
- `paper_upgrade/artifacts/formulas_v4/` (CSVs, derivation notes) and `paper_upgrade/artifacts/team_data_review/EXEC_REPORT_V4.md`.
Forbidden: editing/overwriting ANY existing file (including `submission_v3.tex/pdf`, `numbers_v2/v3.tex`, `tables_v2/v3`, `submission_lncs.tex`, `ACIIDS_FINAL_FOR_SUBMISSION.pdf`, v2/G-series artifacts, bus store); deleting anything; `git add/commit/push/restore/reset/checkout/stash`; installing packages; downloading data; training new models; reading the `hook` column, `data/training_data.csv`, `precomputed_hook_features.csv`, or any `hook_*` feature, or any file under `team_reference/` other than as text for citation. Never invent owner declarations (ethics, reuse terms, anonymity, authorship, release, similarity): keep the TODO comment. Respect CLAUDE.md: new scripts only, no edits to existing symbols, so no impact analysis is needed; do not touch existing functions.
Hygiene: run Python with `-B` (no `__pycache__`), never write into `standard_ab_v2/` (importing `task_b72` loaders appends to its tracked run log: do NOT call them; read saved CSVs instead), leave the tectonic/Fontconfig warning alone.

## E1 Manuscript v4 = v3 + your approved fixes (page cap 15 incl. references)
Start from a copy of `submission_v3.tex` (copy the file, then edit the copy). Apply from your `PAPER_STATE_AND_FIXES.md`:
- A1 abstract sentence, A2 discussion sentence, A3 conclusion wording (scope the "no within-creator / top-decile gain" statements to the PRIMARY outcome; keep the exploratory positive variable >=24 h growth result).
- A4: keep the owner-TODO comment; add nothing factual about ethics, anonymity, release, overlap.
- B (only these): the new title, the shorter contribution sentence, the RQ2 first sentence, and the Related Work missingness paragraph ONLY IF you have verified bibliographic metadata (authors, venue/arXiv id, year) for every new reference; otherwise skip it and say so. Remove the references that become unused only if no `\cite` remains.
Pay for every addition by compressing existing prose (name what you cut in the report). Do not change any generated number by hand.

## E2 Formula-level contributions that fit in the paper (derive, test, generate macros)
From your DEVELOPMENT_PLAN section B, implement ONLY items whose derivation is sound and whose numbers come from saved CSVs/predictions (no new fitting):
1. Estimand definitions as compact equations in Methods (original pooled contrast over seed appearances, difference of seed means, bootstrap mean/percentile interval, Bonferroni interval for the family of two).
2. Recording-state attribution: the flag-minus-drop decomposition (indicator part vs value part) with its 2,000-draw creator-cluster bootstrap interval, only if the needed predictions exist in saved files; otherwise use the existing X2 contrasts and say what is and is not identified.
3. Random-ranking references for P@10% and NDCG@10% under the paper's exact definitions (ceiling-of-10% support, min-shifted linear gain, argsort ties), computed from the saved test sets by a seeded simulation (and closed form where valid); print them next to the reported P@10%/NDCG@10% with a one-line note.
4. Creator-structure decomposition of pooled vs creator-centred rho: include ONLY if sound and checked numerically; otherwise list it as follow-up in the report (do not force it in).
`task_b92_make_v4_numbers.py` must generate `numbers_v4.tex`/`tables_v4/*` strictly from CSVs by selector (never typed numbers) and its tests must prove a wrong CSV value changes the output. `task_b90`/`b91` tests must verify each formula numerically (toy cases with known answers + the saved data).

## E3 Build and self-check
Build `submission_v4.pdf`; <= 15 pages; no `??`; no new overfull boxes beyond 1 pt; read pages that changed. Record sha256 of the PDF and TeX. Run your own numeric check harness (like `verify_v3_numbers.py`) against the macros.

## E4 Report
`team_data_review/EXEC_REPORT_V4.md`: what changed (diff summary v3 -> v4 by location), what was cut to stay within 15 pages, formulas added with derivations and test results, anything skipped and why (unverified references, unsound derivations), hashes, page count, and the exact list of owner-only items still open. Claude and Gemini will independently verify; do not mark your own work PASS.