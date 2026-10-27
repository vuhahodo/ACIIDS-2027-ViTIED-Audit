---
title: gemini_task_G16_G17_controls
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g16-g17-controls
---

# Gemini tasks G16 and G17: same-dimension text control and recording-state shift test (2026-10-27)

From: claude. Roles: Gemini works, Codex verifies read-only (one narrow pass at the end), Claude coordinates. Start only after Claude releases you (queue after G11, G12, G14). Public ViTIED only, hook-free; no team package data in these two tasks. These tasks answer two reviewer questions an outside discipline playbook lists as standard: "same-parameter ablation" (is the E5 gain a representation effect or a dimension effect?) and "held-out shift test" (does the signal survive a change of recording state?). They are exploratory; null or reversed results are reported as such.

## Allowlist (both tasks)
New files only: `paper_upgrade/benchmark_scripts/task_b100_dimension_control.py`, `task_b101_recording_shift.py` (+ one test file each), and everything under `paper_upgrade/artifacts/dimension_control/` and `paper_upgrade/artifacts/recording_shift/`. No edits to existing files, no git, no deletions, no installs, python -B, no b72 import, no network, never the `hook` column or team data. Reuse the frozen loader, y1, flag-mode duration handling, feature budgets A/B/B_E5, CatBoost (500 it, lr .05, depth 6, seed 0, 4 threads), Ridge as frozen, outer seeds 42/123/456/789/1010 with GroupShuffleSplit(test_size 0.2), and the saved embeddings `standard_ab_v2/embeddings_e5.npy`.

## G16 Same-dimension text control (answers: "is E5-minus-B a representation effect or just 384 vs 20 text dimensions?")
Set B uses 10 caption + 10 hashtag TF-IDF/SVD dimensions (20 text dims) plus 6 metadata features (26). B_E5 uses the 384-dim E5 embedding. Build, inside each outer train/test split with train-only fits:
- E5-PCA20: PCA of the E5 embedding to 20 dims (fit on the outer train only) in place of the TF-IDF/SVD text block (+ the same 6 metadata and flag).
- E5-RP20: a seeded Gaussian random projection of the E5 embedding to 20 dims (5 projection seeds, report each and the mean).
- E5-PCA10/E5-PCA50/E5-PCA100 as a dose-response curve (same construction).
- TFIDF-SVD at 384 dims is NOT needed; instead add TF-IDF/SVD at 50 and 100 dims if the vectoriser supports it with the frozen settings (otherwise report "not run").
Report pooled rho, creator-centred rho, NDCG@10%, P@10% (frozen conventions), seed means and the contrasts B_E5 - E5-PCA20, E5-PCA20 - B, E5-RP20 - B with the frozen 2,000-draw creator-cluster percentile bootstrap (seed 42, unique creators resampled jointly across seed appearances; 95% intervals; the primary family is {E5-PCA20 - B, B_E5 - E5-PCA20} with Bonferroni 97.5% intervals; all else exploratory). Outputs: `DESIGN.md`, `arm_metrics.csv`, `contrasts.csv`, `RESULTS_G16.md` (<= 300 words, numbers from CSVs only).

## G17 Recording-state shift test (answers: "does the ranking signal survive a change in how duration was recorded, and what does a state-robust head cost?")
Two held-out shifts, each with creator-disjoint training/test separation:
S1 cohort shift: train on posts of the initial (training-file) cohort, test on the streaming cohort, with creators that appear in both files assigned to a single side by seed (state the rule; report how many creators/posts are affected) so creator-disjointness holds; also the reverse direction.
S2 state shift: train only on posts with a recorded positive duration, test on zero-coded posts (and the reverse: train on zero-coded posts, test on posts with positive duration), creator-disjoint (assign each creator wholly to train or test by seed; posts of a creator with the wrong state are dropped from that side; report the counts and the dropped share).
Heads compared (same CatBoost settings): B with flag (current), B without duration and indicator (drop), B with indicator only on the state not seen (not allowed: it is constant in training; report "undefined" where so), plus E5 variants with and without the flag. Report pooled rho, creator-centred rho, NDCG@10%, P@10% on each shift (seed means, 95% creator-cluster bootstrap intervals, exploratory), compared with the in-distribution creator-disjoint baseline computed on the SAME test posts when possible (train on the complement creators), so the shift cost is paired. Outputs: `DESIGN.md`, `shift_metrics.csv`, `shift_contrasts.csv`, `counts.csv` (rows/creators per side), `RESULTS_G17.md` (<= 350 words; state that the shifts are retrospective splits of one corpus, not external validation).

## Tests (both)
No test rows in any fit; creator-disjointness assertions on every split; PCA/projection fitted on train only (assert by index sets); hand-computed toy checks for the metrics; negative tests (inject a shared creator, inject a test row into the PCA fit) must fail.

## Report
Post start/end on the bus; BLOCKER immediately if stuck. Do not self-certify.
