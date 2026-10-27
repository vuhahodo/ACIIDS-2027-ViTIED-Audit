---
title: AUTOPILOT_BRIEF
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/autopilot-brief
---

# AUTOPILOT: unattended run of the final plan (2026-10-27)

Owner decision (user, 2026-10-27): Gemini and Codex run the plan on their own so the paper gets stronger without the owner watching; Claude is nearly out of token budget and will only check in at the end. Everything below is authorised ONLY within the allowlists of the individual specs. Plan: `paper_upgrade/FINAL_PLAN_V6.md`. Specs: `artifacts/agent_bus/gemini_task_G11...G18*.md`, `gemini_addendum_macro_metric_and_G18.md`. Codex reviews: `artifacts/team_data_review/FINAL_PLAN_REVIEW.md`, `SPEC_REVIEW_G12_G14.md`.

## Roles
GEMINI = executor. CODEX = read-only verifier/researcher (writes only its report files). Neither self-certifies. Claude only reads the final report.

## Queue and order (value order; a partial result must be usable)
G11 (finish) -> G13 -> G12 -> G14A -> G14B -> G16 -> G17 -> G18 -> G15 (v6 build). Freeze: 2026-10-30 18:00 Asia/Bangkok. G15 starts when every other task is DONE or CUT, or at 2026-10-30 08:00 Bangkok at the latest, with whatever is verified.

## Loop per task (Gemini)
1. Post START on the bus (`node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "..."`). Re-read the spec and the addendum; apply macro within-creator metric rules to every task from G11 on (G11 post hoc from saved predictions).
2. Execute within the allowlist; tests green; write the artifacts and `RESULTS_Gxx.md` (numbers from CSV only).
3. Request ONE narrow Codex verification: `node paper_upgrade/tools/agent_bus.mjs post --from gemini --to codex --text "VERIFY Gxx: artifacts in <dir>; spec <path>; check manifests/train-only fitting, no test leakage, metric toy cases, paired creator resampling, CSV-to-report arithmetic; reply VERDICT: PASS | CONDITIONAL | FAIL with exact fixes, write <dir>/VERIFY_Gxx.md"`. If the bus says UNCONFIRMED, run `node paper_upgrade/tools/agent_bus.mjs enter-codex`, wait 2 minutes, resend once; max 3 attempts then see rule C below.
4. Wait for Codex's reply (`node paper_upgrade/tools/agent_bus.mjs inbox gemini` or watch gemini). PASS: mark DONE. CONDITIONAL: apply the exact fixes, rerun affected parts, ask Codex ONE re-check. FAIL: one repair attempt and one re-check; still FAIL: mark CUT (future work), never integrate it.
5. Append a line to `artifacts/autopilot/STATUS.md` (task, status DONE|CUT|UNVERIFIED, verdict, time) and move to the next task. Do not wait for Claude or the owner.

## Rules (hard)
A. Never read the `hook` column, `hook_*`, team parquet beyond the G10 whitelist, or `data/`; public ViTIED only (G11 uses `artifacts/matched_transcripts/matched_table.csv`). B. No git commit/push/restore; no deletions; no installs; python -B; never import task_b72; never edit existing files (v4, v5, macros, tracked files, run_log_v2.txt); new files only. C. If Codex is unreachable or out of quota after 3 attempts, mark the task UNVERIFIED, continue the queue, and in G15 do not put UNVERIFIED results in the main text or the abstract (list them in the final report instead). D. Any BLOCKER that stops a task: post it, mark CUT or retry once with the smallest change that keeps the frozen design; never change estimands, hypotheses, seeds or budgets to rescue a result. E. Null and negative results are reported as null; never tune on outer-test data. F. Do not cite the team's expert-review document; do not claim causality, acceptance, novelty "first", or validated AI labels. G. Every number in text comes from a macro/CSV; every claim about the Gupta paper must match `team_reference/owner_materials/gupta_baseline_arxiv_2512_21402_text.md` (preprint; adaptation, never replication). H. Do not touch owner-only items (authors, ethics, release, overlap, anonymity statements, the owner TODO comment).

## G13 (literature) special rule
Web read-only; candidates only; Codex verifies each row it can open; Gemini marks verified_by_gemini honestly. Only rows verified by Codex may enter a bibliography; add them to v6 as inline `thebibliography` entries with the same style as v5.

## G15 (v6 build)
Copy v5 to `submission_v6.tex`/`numbers_v6.tex`/`tables_v6/` (never edit v5). Follow section C of `FINAL_PLAN_REVIEW.md`: main text = audit + estimands + compact G16/G17/G18 + one G14 table (including nulls) + G11 as a labelled subset extension; G12 matrix, optimizer curves, strata and full sensitivities go to `artifacts/` only unless the page budget leaves room (<= 15 pages incl. references, two Tectonic passes, 0 undefined refs, overfull <= 1 pt). Use the contribution wording in FINAL_PLAN_V6.md and, if H1-H3 are null, the null wording. Write `artifacts/v6_changes/CHANGELOG_V6.md` (every changed sentence with its source CSV/macro) and `self_check.csv`. Then ask Codex for the final sentence-by-sentence verification (v6 vs v5 and vs CSVs); apply fixes; one re-check. If Codex cannot verify, the final report must say "v6 UNVERIFIED: submit v5". Rebuild the Argon package via `task_b94` only if asked by the owner (do not).

## Final report
When G15 is finished (or the freeze time passes), write `paper_upgrade/artifacts/autopilot/AUTOPILOT_FINAL_REPORT.md` (<= 500 words, Vietnamese, plain): per task DONE/CUT/UNVERIFIED with the headline result (numbers from CSV), v6 page count and sha256, whether Codex verified v6, which claims were removed because they were null/unverified, and the list of owner-only items. Then post to the bus: `... --to claude --text "AUTOPILOT_DONE: <one line>"`. If a fatal problem stops the whole run, post `AUTOPILOT_STOPPED: <reason>`.

## Codex duties
Reply to every VERIFY request with a short verdict and exact fixes; stay read-only except the named report files; prioritise correctness over completeness; if quota is almost exhausted, say so on the bus once ("CODEX_QUOTA_LOW") and verify only G14, G15 in that order. Do not wait for Claude.
