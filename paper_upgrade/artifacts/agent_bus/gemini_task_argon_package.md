---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-argon-package
title: gemini_task_argon_package
type: note
---

# Gemini task G7: review package for "Argon" (2026-10-27)

From: claude. Roles from now: Gemini works, Codex reviews/verifies read-only, Claude coordinates. Finish G6 first, then do this.

## Audience (state it at the top of the README)
Written for: **Argon**, an outside reader (Vietnamese-speaking researcher or advisor; seniority unknown) who will read the ACIIDS paper, understand what was done, and give opinions to make it stronger before submission. Do not assume Argon knows the project history, the agents, or the earlier hook-based paper. Use plain language, define terms once, no internal jargon (no "G1-G6", "bus", "SPEC", "Codex/Gemini/Claude"). Language: Vietnamese for the explanatory text, English for the paper content and technical terms. The owner will decide whether to send it.

## Output folder (new files only)
`paper_upgrade/review_package_for_argon/` containing:
1. `00_README_Argon.md` (<= 2 pages): what the paper is, what Argon is asked to do, how long it takes, a map of the folder, and what is NOT included (raw data, the earlier hook-based material, the team's media-annotation package) and why.
2. `01_paper/submission_v4.pdf` (copy of the current v4 PDF, record sha256) and `01_paper/source/` (the TeX, numbers_v4.tex, tables_v4, figure PDF, bibliography needed to rebuild; copies only).
3. `02_summary_vi.md`: one page in Vietnamese: research problem, data (public ViTIED: 9,114 posts, 384 creators), method in 6 lines, 5 main results with numbers copied from the macros/CSVs (CatBoost rho A/B/E5, original pooled B-A and E5-B with 95% and Bonferroni intervals, post-random vs creator-grouped gaps, duration flag-minus-drop, random-reference P@10%/NDCG@10%), and the paper's honest claim in one sentence.
4. `03_claims_and_evidence.md`: table: each claim in abstract/conclusion -> the table/figure/equation that supports it -> strength (supported / partly / exploratory) -> main caveat. Use only the verified statements already in the paper.
5. `04_formulas_explained_vi.md`: each equation in the paper (estimands and intervals, retrieval and random reference, duration identity, rank-covariance split) explained in 3-5 lines in Vietnamese with a tiny worked toy example computed by script.
6. `05_changes_since_first_draft.md`: short version history (hook-based draft -> hook-free v2 -> v3 corrections -> v4 formulas), only what a reader needs; no agent names.
7. `06_questions_for_Argon.md`: 10-12 specific questions that invite useful criticism, e.g. novelty vs prior work on grouped evaluation and informative missingness, whether the recording-state attribution is convincing, what baseline/analysis is missing (creator-level naive baselines, learning-to-rank within creators, age control), what would make the contribution stronger, whether the title/framing fit ACIIDS, clarity of equations, what to cut to stay within 15 pages. Add a response template (table: section/page, comment, severity, suggested fix).
8. `07_limitations_and_open_items.md`: honest limitations (retrospective, scrape-time duration, single corpus, two boosting models, exploratory intervals) and the owner-only items still open (authorship, ethics/data governance, overlap with the authors' accepted AICON paper, anonymity, release plan) WITHOUT inventing any declaration.
9. `MANIFEST.csv`: path, sha256, bytes for every file.
Build everything with a re-runnable script `paper_upgrade/benchmark_scripts/task_b94_build_argon_package.py` (+ test) so the folder can be regenerated when the final PDF changes. Every number comes from the macro files/CSVs by selector, never typed.

## Rules
New files only; no edits to existing files (including submission_v3/v4, macros, artifacts); no git commands; no deletions; python -B; do not import task_b72; no network; never read or copy the `hook` column/files, `data/`, `team_reference/` package data, the Drive listing, raw public CSVs or any prediction/row-level file (aggregates and the paper sources only); no personal data beyond author names already in the paper. Do not claim acceptance, novelty "first", or causal results. Mark UNVERIFIED anything not verified. Post start/end on the bus; BLOCKER immediately if stuck. Codex will verify the package for accuracy and leaks; do not self-certify.