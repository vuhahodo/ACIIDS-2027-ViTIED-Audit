---
title: SPEC
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab/spec
---

# Standard-ViTIED A/B(+E5) audit: frozen experiment spec (2026-10-22)

Coordinator: Claude (`claude`). Experiment runner: Gemini (`gemini`). Cross-checker: Codex (`codex`, run/verify only, NO code edits).
Owner decision: the 14 AI-generated hook descriptors (Budgets C/D) are not used anywhere. Only the public ViTIED data is used.

## Rules for the runner (Gemini)
1. Report to Claude through the bus, not only in your own chat:
   `node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "<one line>"`.
   Send a short progress message after each phase (P0..P4), and a final message with the path of RESULTS.md and the 8 headline numbers. Send a BLOCKER message immediately if something cannot be done as written (do not silently substitute).
2. You may create/modify ONLY: `paper_upgrade/benchmark_scripts/task_b70_standard_ab_audit.py` (+ optional `test_task_b70_standard_ab_audit.py`) and files under `paper_upgrade/artifacts/standard_ab/`. No edits to any other file, no git commands, no deletions, no installs without telling Claude.
3. Never read the `hook` column, `data/training_data.csv`, `precomputed_hook_features.csv`, or any `hook_*` feature. Input is ONLY `paper_upgrade/artifacts/vitied_public_source/training_data.csv`. The script must assert this and print the final feature list.
4. Do not tune anything on test outputs. All choices below are frozen; if you think a choice is wrong, send a BLOCKER message instead of changing it.
5. Mark anything not verified as UNVERIFIED. Never invent numbers; every number in RESULTS.md must come from a CSV you saved.

## P0 Data audit
- One row per `vid_id`: keep the snapshot with the latest `vid_scrapeTime` (primary). Also build the "first snapshot" table for one sensitivity run (E2 primary spec only).
- `T_exist` = (scrape time - post time) in hours; drop rows with missing time or T <= 0 and report the count. Creator group = `user_name`.
- Report: videos, creators, snapshots per video, zero-duration share overall and by URL type (`/photo/` vs `/video/`), age distribution (median, range), post-time vs age Spearman, share of missing caption/hashtags.
- Report the difference from the old 7,046-video selection (old selection depended on AI parse success, ours does not).
- ICC (one-way random effects on primary target y over creators) and top-decile concentration (Gini over creators, share of creators with no top-decile post, number of creators holding half of top-decile posts).

## Targets (frozen)
- Primary y1 = log1p( min(W, q99_train) / max(T_exist, 1h) ), W = views + 3*likes + 5*comments + 7*shares + 4*saves; q99 from the outer training fold; missing shares filled with train median.
- Secondary y2 = log1p( views / max(T_exist, 1h) ), no cap.
- Metrics use the same target the model was trained on.

## Features (frozen). Forbidden: follower/like totals, music_*, topic, age/T_exist, scrape time, hook.
- A (6): vid_duration_sec, post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend (from `vid_postTime`).
- B = A + caption TF-IDF(500 terms, min_df 3)->SVD10 + hashtag TF-IDF(500, min_df 3)->SVD10; vectorizer and SVD fitted on the outer training fold only (random_state 0).
- B_E5 = A + 384-d multilingual E5-small embedding of caption+hashtags text (`query:` prefix, masked mean pooling, L2 normalised), frozen model, no fine-tuning. Model files: look under `paper_upgrade/artifacts/mixture_method/e5_model`; copy the loading/pooling approach from `task_b64_nested_mixture.py` or `task_b68_primary_e5_duration.py` (READ ONLY, and do not import anything that touches the hook column). If the model cannot be loaded offline, send a BLOCKER and skip E5.
- Extra metadata flag P: `is_photo` = URL contains `/photo/` (publication-time information).

## Duration modes (apply to A, B, B_E5)
- raw: duration as recorded (zeros kept).
- flag (PRIMARY mode): zero duration -> NaN plus indicator `dur_missing`; CatBoost handles NaN natively; Ridge uses train-median imputation.
- drop: duration and indicator removed.
- repair (sensitivity only; uses information from other scrapes, so NOT a publication-time setting): zero -> positive duration from another snapshot of the same video if one exists, remaining zeros -> NaN + indicator.
- photo: raw mode plus `is_photo`.

## Models and splits (frozen)
- CatBoost: 500 iterations, lr 0.05, depth 6, RMSE, random_seed 0, thread_count 4, verbose off. Secondary (A/B, flag mode only): Ridge with standardisation and creator-grouped 5-fold alpha search over 20 log-spaced values in [1e-3, 1e3].
- Outer splits: GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed) over creators for seeds 42, 123, 456, 789, 1010. Record train/test creator and video counts per seed and confirm zero creator overlap.
- Metrics per seed and cell: pooled Spearman rho; creator-centred Spearman (centre y and prediction within each test creator, creators with >=2 test videos, then pooled rho); NDCG@top-10% and P@top-10% (reuse the definitions in `task_b02_benchmark.py` if present, copying the functions; state which definition you used).
- Inference: paired creator-cluster bootstrap, 2000 draws, resampling the unique test creators jointly across the five seed appearances (same scheme as the paper). 95% percentile CIs only. No p-values, no Holm: everything is exploratory on already-inspected splits except that the declared primary family is {B-A, B_E5-B} on y1, CatBoost, flag mode, pooled rho.

## Experiments
- E1 protocol optimism: for A, B, B_E5 (flag mode, y1, CatBoost) compare KFold(5, shuffle, random_state 42) over videos vs GroupKFold(5) over creators. Report mean/SD rho per fold and the gap.
- E2 creator-disjoint benchmark: A, B, B_E5 x {y1, y2} x flag mode x 5 seeds, CatBoost (+Ridge for A/B on y1). Contrasts: B-A, B_E5-B, B_E5-A with bootstrap CIs. Also run the primary spec (y1, flag) on the first-snapshot table.
- E3 duration sensitivity: A, B, B_E5 x {raw, flag, drop, repair, photo} on y1, CatBoost. Report rho per cell and the paired contrasts flag-minus-drop and photo-minus-raw for each budget (how much of the apparent signal is duration/missingness).
- E4 within-creator and tail: for every E2 cell report creator-centred rho, NDCG@10%, P@10%, with paired CIs for the same three contrasts.
- Plausibility only (not targets; flag anything far outside and explain): previous VN-ViTIED numbers were CatBoost A ~0.36, B ~0.36, B_E5 ~0.42 pooled rho under raw duration on the old 7,046 cohort.
- Stretch (only after E0-E4 are complete and reported): growth target log1p((views_last - views_first)/dt) restricted to videos with >=24 h between snapshots, same budgets, flag mode.

## Deliverables in `paper_upgrade/artifacts/standard_ab/`
`audit.json`, `e1_protocol.csv`, `e2_seed_metrics.csv`, `e2_contrasts.csv`, `e3_duration.csv`, `e4_within_tail.csv`, `RESULTS.md` (tables + 1 paragraph per experiment, limitations, exact command to reproduce, wall time). RESULTS.md must open with the 8 headline numbers: n videos, n creators, zero-duration share, CatBoost B-A and B_E5-B (y1, flag) with CIs, video-random vs creator-grouped rho for B, flag-minus-drop contrast for B, photo-minus-raw contrast for B.