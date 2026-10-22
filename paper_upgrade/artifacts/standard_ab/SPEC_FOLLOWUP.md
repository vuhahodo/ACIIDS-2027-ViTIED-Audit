---
title: SPEC_FOLLOWUP
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab/spec-followup
---

# Follow-up spec X1-X4 (frozen 2026-10-22, written by Claude)

Extends `SPEC.md`; everything not restated here is identical (public CSV only, no hook, same targets y1/y2, same features A/B/B_E5, same CatBoost settings, seeds 42/123/456/789/1010, GroupShuffleSplit 0.2 over creators, paired creator-cluster bootstrap 2000 draws, 95% percentile CI, no p-values). All results are exploratory.

## Rules for the runner (Gemini)
1. Report to Claude yourself via the bus (`node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "..."`) after each of X1..X4, on any blocker, and at the end with the path of RESULTS_FOLLOWUP.md.
2. Write only: `paper_upgrade/benchmark_scripts/task_b71_standard_ab_followup.py` (+ optional test file) and files under `paper_upgrade/artifacts/standard_ab/`. You may import helpers from `task_b70_standard_ab_audit.py` but must not edit it or overwrite its outputs (audit.json, e1..e4 csv, RESULTS.md, e2_row_predictions.csv). No git, no deletions.
3. Never read the hook column or hook_* features. Do not use follower/like totals, music_*, topic, age, scrape time as features.
4. Mark anything unverified as UNVERIFIED. Record real cumulative wall time (start/end timestamps in a log file), not per-process time. Do not describe mechanisms you did not test; use "no evidence of improvement" when a CI includes 0.
5. Every number in RESULTS_FOLLOWUP.md must come from a saved CSV. Report both the difference of seed means and the bootstrap contrast when you give a contrast, and label them.

## X1 Missingness-flag baselines (CatBoost, y1, latest snapshot, creator-disjoint, 5 seeds)
Feature sets (all flag mode, dur_missing = duration is zero-coded):
- F0: dur_missing only.
- F1: dur_missing + the five time features (post_hour, sin, cos, post_day_num, is_weekend).
- F2: A in flag mode (reference; must reproduce e2: mean pooled rho 0.3621).
- F3: the five time features only (no duration, no flag).
Metrics: pooled rho, centered rho, NDCG@10%, P@10% (same definitions as b70). Contrasts F1-F0, F1-F3 (value of the flag given time), F2-F1 (value of the positive duration value given the flag).

## X2 Duration comparisons that keep the original missingness flag (A, B, B_E5; CatBoost, y1)
Modes: flag (reference); repair_keepflag (zero durations filled from another scrape when available, but dur_missing stays 1 for every originally zero-coded video); value_dropped_keepflag (duration value removed, dur_missing kept); drop (both removed, reference from b70).
Contrasts per budget: flag - value_dropped_keepflag (value of the positive duration), value_dropped_keepflag - drop (value of the flag), repair_keepflag - flag.

## X3 Is the video-random vs creator-grouped gap creator-specific text structure? (B and B_E5, CatBoost, y1, flag mode)
- Protocols: KFold(5, shuffle, random_state 42) over videos (as in E1) and GroupKFold(5) over creators.
- Conditions: aligned (reference) vs within-creator text-row permutation: permute the complete text-feature rows (the SVD10+SVD10 block for B, the 384-d block for B_E5) among videos of the same creator, separately in train and in test partitions, with 5 permutation seeds (0..4) averaged. Metadata features stay aligned.
- Report rho per condition and protocol, the gap video-random minus grouped for aligned and permuted, and the drop caused by permutation under each protocol.
- Similarity diagnostic (B_E5 embeddings, video-random fold 0 only): for each test video, max cosine similarity to training videos of the same creator and to training videos of other creators; report medians and the rho of the aligned model within terciles of same-creator similarity.

## X4 Fixed-lag growth targets (A, B, B_E5; CatBoost; creator-disjoint 5 seeds; flag mode)
Using the four snapshots per video, order by scrape time.
- G24: log1p( (views_last - views_first) / dt_hours ) for videos with dt >= 24 h and views_last >= views_first; no cap beyond the outer-train q99 of the numerator rate.
- G48: pick the snapshot nearest to first+48 h that lies in [42, 54] h after the first snapshot; target log1p((views_s - views_first)/dt) with the same cap rule.
- Features: duration/zero flag taken from the FIRST snapshot of the pair (no later-scrape information); text unchanged.
Report counts of videos and creators per target, mean pooled/centered rho, NDCG@10%, P@10% per budget, and contrasts B-A, B_E5-B, B_E5-A with bootstrap CIs. State clearly that exposure age differs across videos.

## Deliverables in `paper_upgrade/artifacts/standard_ab/`
`x1_flag_baselines.csv`, `x2_duration_keepflag.csv`, `x3_text_structure.csv`, `x3_similarity.csv`, `x4_growth.csv`, `x_contrasts.csv`, `run_log_followup.txt` (timestamps and cumulative wall time), `RESULTS_FOLLOWUP.md` (8 headline numbers first, then one table plus one paragraph per experiment, limitations, exact reproduce command).