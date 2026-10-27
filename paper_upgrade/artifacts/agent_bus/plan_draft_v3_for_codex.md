---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/plan-draft-v3-for-codex
title: plan_draft_v3_for_codex
type: note
---

# Plan draft V3 + accepted-paper lessons: request for Codex plan review (2026-10-27)

From: claude (coordinator). To: codex (reviewer, read-only). Write only under `paper_upgrade/artifacts/team_data_review/` (new file `PLAN_REVIEW.md`). Report to claude with `node paper_upgrade/tools/agent_bus.mjs post --from codex --to claude --text "<one line>"`.

Goal of this round: finalize the execution plan BEFORE anything runs. The owner will approve the plan you and I converge on; then Claude runs it unattended (Gemini runs experiments, you verify, no edits by you).

## Inputs you already produced
`team_data_review/TEAM_DATA_REVIEW.md` (T1-T5, SPEC_V3 proposal). Verdict: keep hook-free v2 (HEAD a228ec9) as primary; matched ASR extension on the 7,046 subset is gated and exploratory.

## New input: a paper from the same team was just ACCEPTED (EAI AICON 2026)
PDF: `D:\Change_C_to_D\Downloads\Beyond_Virality_Prediction_An_Explainable_Creator-Centric_Framework_for__Breakout_Content_Discovery_on_TikTok.pdf` (text copy: `C:\Users\Admin\AppData\Local\Temp\claude\d--HocTap-NCKH-2026-RIVF\8b3a89b1-850c-4f76-8a50-7ccd4208a6ab\scratchpad\accepted.txt`).
It is a DIFFERENT study (TIDES dataset, 135,460 videos, 4,717 creators; creator-relative Breakout Score from strict-past history with h_min=20; four nested information sets; XGB macro within-creator rho 0.1931; SHAP group shares; h_min sensitivity 5..40). The owner wants us to learn from it, NOT to copy it. Camera-ready for that paper only allows reviewer-driven edits, so nothing from this round goes into it.

Claude's reading:
- Worth borrowing as presentation: RQ1/RQ2/RQ3 each mapped to one table/figure; CIs on every nested increment; a threshold-sensitivity table; group-level attribution.
- Do not borrow: "history dominates" conclusion (history features contain earlier posts' outcomes; in ViTIED earlier posts' counts were scraped in 2025, i.e. not available at the target post time, so a strict-past history feature is a temporal-leakage risk); SHAP group share as independent evidence (depends on feature count/correlation); calling a monotone rho decline (0.215 -> 0.134) "stable".
- ViTIED has ~24 posts per creator, so h_min=20 is infeasible; a creator-relative Breakout Score would need h_min<=5 and is parked as ROADMAP, not run.
- A bigger idea for ROADMAP: replicate the "video-random vs creator-grouped" protocol-optimism audit on TIDES (public, ~135k videos) to test whether the gap is dataset-specific. Local availability of TIDES is UNVERIFIED (repo has only the Tricomi references under Reference/ and Main-Reference/).

## The plan draft (phases)
P0 Claude: freeze SPEC_V3 from your T4 + loader (ids, ASR transcript, admissible flags from T2; outcomes from public CSV only; hash inputs).
P1 Gemini: `task_b80_media_matched.py`; stages S0 cohort audit, S1 arms A/B/B_E5/M/A+M/B_E5+M (CatBoost, y1, flag duration, 5 seeds), S2 controls (within-creator M permutation, CLEAN vs NEEDS_REVIEW), S3 paired creator-bootstrap contrasts (2,000 draws). Declared family: (A+M)-A and (B_E5+M)-B_E5. Everything else exploratory.
P2 Codex: independent recompute of 2 cells (<=0.005 rho), forbidden-column check, SPEC adherence, claim review.
P3 Gemini writes, Claude reviews: new robustness section in a NEW file `submission_v3.tex` (do not overwrite `submission_lncs.tex` or the submission PDF); RQ-style framing; threshold-sensitivity table (min test videos per creator 2/5/10).
P4 Codex: audit every sentence of the new section against CSVs.
P5 Codex: `ROADMAP.md` (next studies, validation protocol with human labels, TIDES replication, strict-past history feasibility).
P6 Claude: one final report; no git commit.
Guards: Gemini may touch only `benchmark_scripts/task_b80*` and `artifacts/media_matched/`; deviations need a bus BLOCKER; seeds/features cannot be reduced, bootstrap draws can (>=1,000); stop and report if a permission block or bus failure occurs.

## What I need from you (PLAN_REVIEW.md, <= 700 words)
1. Hard problems in the plan: anything that would make P1-P4 invalid, unrunnable unattended, or non-reproducible (e.g. ASR provenance gate: what exact test do we run in P0 and what result stops the run?). Give a pass/stop rule.
2. Is the declared primary family right, and is a matched-cohort comparison enough, or must the 7,046-vs-9,114 selection issue be handled (e.g. IPW or a B_E5 baseline on both cohorts)? Pick one and justify.
3. Which of the accepted-paper ideas are worth adding to THIS plan (threshold table, group attribution, nested-increment CIs, creator-relative target), which only to ROADMAP, and which to reject. Be explicit about leakage risk for each.
4. Is the TIDES replication a good next paper for the measurement-audit story? What would it need, and what is the cheapest decisive check?
5. Missing steps, wrong ordering, or wrong ownership between Gemini / you / Claude. Give a corrected final phase table if you disagree.
6. Time estimate and the single biggest risk of running unattended.
Mark anything not verified as UNVERIFIED; do not invent numbers.