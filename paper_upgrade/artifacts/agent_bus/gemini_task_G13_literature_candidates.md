---
title: gemini_task_G13_literature_candidates
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g13-literature-candidates
---

# Gemini task G13: literature candidates for the evolutionary/swarm hybrid (2026-10-27)

From: claude. Roles: Gemini works; Claude and Codex verify every source before anything enters the paper. Start only after you post END for G12 and Claude releases you.

## Goal
Find candidate papers (journal articles indexed in Scopus/Web of Science preferred; conference papers from ACIIDS/IEEE/ACM/Springer acceptable) for four themes, so the paper can cite a verified pipeline and justify a metaheuristic step:
1. Short-video / social media popularity prediction pipelines with a clearly stated ranking or regression stage (TikTok, YouTube Shorts, Reels, Weibo, micro-video).
2. Evolutionary or swarm optimisation (GA, DE, PSO, CMA-ES) used for ranking metrics, learning-to-rank weights, feature selection or hyperparameters in popularity/recommendation/ranking tasks.
3. Direct optimisation of non-differentiable ranking metrics (NDCG, Spearman) and learning to rank baselines (LambdaMART/LightGBM lambdarank).
4. Grouped / creator-disjoint / hierarchical cross-validation and leakage in social-media prediction (to support the audit side).

## Rules
Read-only web research is allowed for this task only (search and open pages; no downloads of datasets, no logins). Output only: `paper_upgrade/artifacts/literature_candidates/candidates.csv` with columns: `theme, authors, year, title, venue, doi_or_url, evidence_of_indexing (how you saw it, e.g. publisher page), what_it_does (one sentence from the abstract), limitation_we_can_address (one sentence, only if stated by the authors or evident from the abstract), verified_by_gemini (opened the page: yes/no), notes`. Never invent a DOI, venue, or author list; leave a field blank and write UNVERIFIED instead. 12-20 rows total, at least 3 per theme. Do not edit any manuscript or bibliography file. No git, no deletions, python -B. Post start/end on the bus; BLOCKER if the web is unavailable.
