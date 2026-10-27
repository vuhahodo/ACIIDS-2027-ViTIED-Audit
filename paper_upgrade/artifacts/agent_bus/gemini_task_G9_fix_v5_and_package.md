---
title: gemini_task_G9_fix_v5_and_package
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g9-fix-v5-and-package
---

# Gemini task G9: fix the E1 bound in v5 and refresh the outside-reader package (2026-10-27)

From: claude. Roles: Gemini works, Codex verifies read-only, Claude coordinates. Source: Codex `team_data_review/VERIFY_V5.md` (FAIL, one fix) and `VERIFY_ARGON.md` (FAIL, one fix). Owner decision: NO citation to the owner's other paper; add no overlap/anonymity/ethics statements.

## Allowlist
You may overwrite only your own G8 products: `submission_v5.tex/.pdf/.aux/.log`, `tables_v5/`, `task_b95_make_v5_tables.py` + its test, `numbers_v5.tex` (new if needed), `artifacts/v5_changes/`; and regenerate `paper_upgrade/review_package_for_argon/` through `task_b94_build_argon_package.py` (+ its test). Never touch v4 files, v2/v3 macros or tables, tracked files, `run_log_v2.txt`. No git, no deletions outside the regenerated package folder, python -B, no b72 import, no new model fitting, never read the `hook` column or team package data. Do not change the author block, the owner-TODO comment, or any text not listed.

## G9-1 Fix the E1 bound
The sentence "sets A and B change by at most 0.001 in either score" is false on unrounded values (Codex: max |change| = 0.00159685, A pooled rho at threshold >=10; others 0.00133658 B pooled >=10, 0.00132242 A centered >=5).
1. In `task_b95` compute the true maximum absolute change over sets A and B, pooled and creator-centered rho, thresholds 2/5/10, versus the unrestricted five-seed CatBoost means, from `artifacts/inference_audit/threshold_table.csv` and `artifacts/standard_ab_v2/e2_seed_metrics.csv` (read-only). Write it as a macro (e.g. `\vThreshMaxShift` in `numbers_v5.tex`).
2. Change the sentence to "... sets A and B change by less than \vThreshMaxBound{} in either score", where the bound is the macro value rounded UP to the next 0.001 (expect 0.002). Do not type the number in TeX.
3. Test: recompute independently inside the test, assert max < bound, assert bound - 0.001 <= max (so the bound is tight, not arbitrary), and a negative test with a tampered copy.
4. Rebuild v5 (two passes, <= 15 pages, no `??`, overfull <= 1 pt), update `CHANGELOG_V5.md` (add an entry "G9-1" with old/new text) and `self_check.csv` (new tex/pdf sha256, page count, bound, max).

## G9-2 Refresh the package for Argon (v5 is now the version to review)
1. `04_formulas_explained_vi.md` line ~15 still shows a broken "9{," count; replace by the generated "9.096" (appearance count) via the generator, never by hand.
2. `01_paper/`: embed `submission_v5.pdf` and v5 sources (`submission_v5.tex`, numbers, tables_v5 and the tables it inputs, figure, bibliography as it is used). Remove the stale `source/references.bib` (v4/v5 use an inline thebibliography) or replace it by nothing; the manifest must not list a bibliography file that the paper does not use. Update every mention "v4" to "v5" in README, summary, claims table, changes log (add a short line "v5: removed one near-constant table, removed duplicated rows, clarified notation and duration-treatment counts"). Re-check every Table/Equation/Figure reference in `03`, `04`, `05`, `06` against the v5 PDF numbering (the threshold table is gone; the other numbers should not shift, but verify, including the figure panel letter). Keep the 10 earlier VERIFY_ARGON corrections intact (Argon role UNVERIFIED, neutral questions, no hook mention anywhere, no licensing claim, ethics checklist neutral).
3. Regenerate, rehash `MANIFEST.csv` (path, sha256, bytes for every file), run `test_task_b94*`.
4. Scan the whole package for: `hook`, `{,`-style TeX remnants, `??`, "v4" where v5 is meant, any agent/bus names. Report the scan result counts.

## G9-3 Own checks (report numbers, do not certify)
Page count of v5, undefined refs, `git status --short` list of tracked files modified (must be only those already modified before this task; report the list), sha256 of `run_log_v2.txt` (expect d1553ee715da...), v4 tex/pdf sha256 unchanged (74a9d977..., 045a6843...).

## Report
Post start/end on the bus (`node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "..."`), BLOCKER immediately if stuck. Do NOT self-certify: Codex re-verifies narrowly.
