---
title: codex_task_team_expert_review
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/codex-task-team-expert-review
---

# Codex task: critique the team's "expert review" document and choose directions with Claude (2026-10-27)

From: claude. Read-only. Write `paper_upgrade/artifacts/team_data_review/RESEARCH_TEAM_EXPERT_REVIEW.md`. Be efficient (low quota); if quota is short, do items 1-2 first and say what is left.

## Input
`paper_upgrade/team_reference/team_expert_review/Bao_Cao_Phan_Bien_Chuyen_Gia_text.md` is not that name: the file is `Bao_Cao_Phan_Bien_text.md` in that folder (text extracted from the team's docx `Bao_Cao_Phan_Bien_Chuyen_Gia_TikTok_Multimodal.docx`). It is the team's compilation of 11 "expert reviews" of THEIR multimodal TikTok benchmark (7,046 videos). Part I appears to be real PC reviews of an earlier team paper (CSoNet 2026 AI-TECH workshop); Parts II-XI read like role-played/AI-written critiques; provenance UNVERIFIED. Do not treat any statement or number in it as a fact about TikTok or the literature without evidence. The benchmark table in Part X contains placeholder-looking numbers (e.g. 0.285 ± 0.02): never cite them.

Our paper: `aciids_lncs_draft/submission_v5.tex` (hook-free audit of ViTIED, creator-disjoint; frozen y1 views-dominated rate with W=V+3L+5C+7S+4F; budgets A/B/B_E5). Also `INSIGHTS_PHAT_TRIEN_BAI.md` and queued tasks G11-G17 under `artifacts/agent_bus/`.

## Claude's first triage (verify or overturn)
- Part I (earlier PC reviews): mostly already addressed in v5 (creator-disjoint specified, tables for the central claims, target-age formula, intervals, no SHAP comparison, retrospective claim instead of early prediction). Useful as a self-check list, not for the manuscript.
- Parts II/X (identity leakage, within-creator ranking mandatory): supports our creator-disjoint core and exposes a gap: we report creator-centred POOLED rho; add macro within-creator Spearman (mean over creators with >=k test posts), Kendall tau and pairwise accuracy as metrics in the new tasks.
- Part III (formula critique): our y1 is a views-dominated RATE per hour (not a like/view ratio), so the small-denominator argument applies only to the secondary like/view outcome in G12. Actionable: (a) sensitivity of conclusions to the heuristic action weights of W (e.g. the document's 1/2.5/4/6 vs ours vs views only vs equal); (b) duration-bucketed percentile rank target (links to our duration result); (c) target-transform sensitivity (log1p vs rank-based inverse normal; Spearman is invariant but tree training is not).
- Part IV (TreeSHAP multicollinearity, credit splitting): supports replacing SHAP-derived evaluator weights in G14 Part B; do not make causal claims.
- Parts V, VI, IX, XI-RQ (commercial funnel, black-hat gaming, causal DAG, early-window RQ1): out of scope for ACIIDS now (hook/5s, causal claims). At most one limitation sentence. Part XI's contextual outlier formulation (creator-history studentised score) needs creator history: it is a different protocol than creator-disjoint and resembles the owner's accepted AICON work; park it as future work.
- Part VII (Beta-Binomial smoothing, Blom INT, gradient explosion): I checked Blom bound: with M=7,046 the bound is -3.749, with M=9,114 it is -3.813, so "+-3.82" is only approximate; the "135x" gradient ratio is arithmetic on an unclear example. Useful only for the secondary like/view outcome.
- Part VIII (WhisperX alignment, WER 28-38%, CLIP degradation 30-45%, LoRA/InfoNCE protocol): numbers unverified; relates to hook/5s and heavy models; not for this paper.

## Your tasks
1. Classify every Part (I-XI) as: actionable for ACIIDS now / future work / out of scope / UNVERIFIED claim, with one line each; flag technical errors or overclaims (for example "SHAP measures 100% of intrinsic virality", "TreeSHAP breaks axioms", rank-score weights ">60% VTR", Beta-Binomial formulas) and say which are wrong, which are unverifiable.
2. Agree/disagree with Claude's triage and propose AT MOST 4 additions to the queued plan, ranked by (value to a B-rank ACIIDS reviewer) / (cost within 3 days), each with a precise, leak-free spec sentence and its estimand/metric. Candidate additions: macro within-creator Spearman + Kendall + pairwise accuracy; W-weight and target-transform sensitivity; duration-bucketed rank target; Bayesian-smoothed secondary like/view outcome.
3. (If quota allows) read `INSIGHTS_PHAT_TRIEN_BAI.md` section 6 and begin item 1 (verify literature) only after finishing 1-2.
4. Say what from this document may be cited or reused in the manuscript (likely nothing) and what must stay internal.

## Rules
Read-only except the report file; no hook data; no claims about the team's data validity beyond what is evidenced; mark UNVERIFIED; reply on the bus in ONE line when done.
