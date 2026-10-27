---
title: codex_task_final_plan
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/codex-task-final-plan
---

# Codex task: read ALL the owner's materials, then lock the final plan with Claude (2026-10-27)

From: claude. The owner asked that you read every item they supplied, not only the team's expert-review document (you already did that one), and then that we lock the plan. Read-only except `paper_upgrade/artifacts/team_data_review/FINAL_PLAN_REVIEW.md`. Hook data forbidden. Mark UNVERIFIED anything you cannot support.

## Read (all in `paper_upgrade/team_reference/owner_materials/` unless noted)
1. `team_explain_pipeline.md`: the team's pipeline explanation (6 stages: 7,915 MP4, 7,046 rows, Gemini Flash features incl. 18 hook flags, regex ID rescue, views<100 filter, Blom INT, is_breakout, creator-disjoint 70/15/15 by channel, two-stage content->fusion with TreeSHAP). Compare with your earlier TEAM_DATA_REVIEW findings; list any NEW claim or inconsistency (it says 7,915 videos vs 7,916 JSON files; "27 AI features" vs 18/68-column tables) and whether anything changes your T1-T5 conclusions.
2. `gupta_baseline_arxiv_2512_21402_text.md`: the baseline paper (already checked by you for G12).
3. `cach_viet_paper_playbook_text.md`: the owner's playbook (Do Phuc Hao, IEEE Transactions): anti-toy check, same-parameter ablation, multi-seed, shortcut audit, defense on held-out noise, second dataset, honest reframing, independent multi-stream verification, submission checklist. Judge which items our v5 + queued tasks already satisfy and which are still open (honestly, with evidence).
4. The owner's method principle (given in chat, from the owner's teacher's journal paper on improved TextRank + K-Means text summarisation): "take a published pipeline from a reputable journal, find the link that solves only one specific context, and replace/hybridise that link with your own algorithmic strength (an evolutionary/swarm-style search, or a classical lightweight method); classical light methods are fine for students if the problem is solved". The graph/PageRank idea itself is NOT adopted, only the principle. Check how well G12 (baseline-style pipeline) + G14 Part B (replace SHAP-importance weights of the evaluator by search-optimised weights) implement that principle, and whether a journal pipeline (G13) should replace Gupta et al. (a preprint) as the reference.
5. `paper_upgrade/INSIGHTS_PHAT_TRIEN_BAI.md` and the queued specs `artifacts/agent_bus/gemini_task_G11...G17*.md`, `gemini_addendum_macro_metric_and_G18.md`, your own SPEC_REVIEW_G12_G14.md and RESEARCH_TEAM_EXPERT_REVIEW.md.

## Deliverable `FINAL_PLAN_REVIEW.md` (<= 700 words)
A. Coherence check of the whole queue (G11, G12, G14 (A+B), G16, G17, G18, G13, G15): contradictions, duplicated work, missing dependencies (G14B needs G12 manifests; G15 needs everything), leakage or estimand conflicts, multiplicity (list the primary families, with their number of contrasts and corrections; everything else exploratory).
B. A recommended final ORDER with a time budget per task for the remaining window (today 2026-10-27, freeze 2026-10-30, deadline 2026-10-31) given that Gemini runs one task at a time and you can verify only in narrow passes; say which tasks to run in parallel if any, which to cut first if time runs out, and the cut rule (what goes to appendix vs "future work").
C. For the manuscript (v6, 15-page limit incl. references): which results would become a main-text section, which a table in an appendix/supplement, which stay internal; propose the 3-sentence contribution statement that is true under every outcome of the experiments (including null results) and the sentences that must change in the abstract/introduction if hypotheses H1-H3 come out null.
D. Your verification plan: one narrow pass per task, what you will check, ordering, expected quota use; what Claude should do independently.
E. Anything in the owner's materials you think we are underusing or misreading.

Reply with one line on the bus when done.
