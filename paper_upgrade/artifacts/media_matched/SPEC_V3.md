---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/media-matched/spec-v3
title: SPEC_V3
type: note
---

# SPEC_V3: matched-cohort supplied-transcript extension (frozen 2026-10-27)

Coordinator: Claude (`claude`). Runner: Gemini (`gemini`). Verifier: Codex (`codex`, read-only, never edits). Sources of this spec: `artifacts/team_data_review/TEAM_DATA_REVIEW.md` (T4), `PLAN_REVIEW.md`, `LINEAGE_REVIEW.md`, `standard_ab/SPEC.md`, `standard_ab/SPEC_V2.md`.
Status: ENTIRE extension is EXPLORATORY and INTERNAL. M is named **supplied-transcript E5** everywhere. Never write "ASR", "WhisperX", "verified", "independent of the hook", "human-validated" or "SOTA" in any file you produce. Evidence about the generating run does not exist yet; the ASR gate is "conditional-pass, owner-approved internal scope".

## 0. Rules for the runner (Gemini)
1. Report to Claude through the bus after every stage: `node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "<one line>"`. Send a BLOCKER immediately if something cannot be done as written. Never silently substitute. Deviation precedent: X3 used 3 seeds; here seeds, features, target, model and 2,000 bootstrap draws may NOT be reduced.
2. You may create/modify ONLY: `paper_upgrade/benchmark_scripts/task_b80_media_matched.py`, `test_task_b80_media_matched.py`, `task_b81_make_v3_tables.py`, and files under `paper_upgrade/artifacts/media_matched/`. Import (read-only) from `task_b70_standard_ab_audit.py` and `task_b72_standard_ab_v2.py`; do not edit them. No git commands, no deletions, no installs without telling Claude. Manuscript files are NOT yours: Claude creates `submission_v3.tex`.
3. Hook quarantine. Input from the team package is ONLY `pd.read_parquet(PKG, columns=["vid_id","transcript_full","data_quality_flag"])` where `PKG = D:/Change_C_to_D/Downloads/TikTok_ViralScore_AI_GitHub/TikTok_ViralScore_AI/data/processed/dataset_7046_full_unfiltered.parquet`. Never read any other column (especially `hook`), never `data/training_data.csv`, `precomputed_hook_features.csv`, `hook_*`. The script must assert the column list and print the final feature list. `data_quality_flag` is for STRATIFICATION ONLY, never a model input.
4. Outcomes, time, duration, caption, hashtags come ONLY from the public CSVs in `artifacts/vitied_public_source/` (latest snapshot per video, same parsing as `task_b72` stage D1). Never import package outcomes (181 shares differ: package zero vs public missing).
5. No tuning on test outputs. All choices below are frozen. Mark unverified things UNVERIFIED. Every number in RESULTS_V3.md must come from a saved CSV.

## 1. Cohort and joins (stage S0, then STOP for Codex)
- Package ids -> public videos by URL-extracted id (`/video/(\d+)`), saved bijection in `artifacts/team_data_review/id_bijection.csv` (`public_id_mapping.csv`). Assert 7,046 unique videos, one-to-one join, 358 creators expected (report actual), zero creator overlap in every outer split.
- Do not filter on views, transcript success or quality flag. Keep empty transcripts.
- Outputs: `s0_cohort.json`, `s0_join_audit.csv`, `s0_text_audit.csv` (share empty, length percentiles, share truncated at the E5 max length, rows where transcript equals caption, rows containing the creator username), `s0_manifest.csv` (id, creator, outer-split membership per seed, text sha256).
- Dry run: build every feature matrix for seed 42 only, no training; print shapes and column lists. Post to bus "S0 DONE" and WAIT: Claude/Codex verify before S1. Do not start S1 until Claude posts "S1 GO".
- Benchmark before promising completion: time one CatBoost fit, one E5 batch, one 200-draw bootstrap; report estimates.

## 2. Target, model, splits (identical to v2)
- y1 = log1p(min(W,q99_train)/max(age_h,1)), W = views + 3 likes + 5 comments + 7 shares + 4 saves, q99 and missing-share median from the outer training fold. Secondary targets not run.
- CatBoost 500 iterations, lr 0.05, depth 6, RMSE, random_seed 0, thread_count 4. Duration mode: flag (zero/missing -> NaN + `dur_missing`). GroupShuffleSplit(test_size 0.2) over creators, seeds 42,123,456,789,1010. Metrics: pooled Spearman; creator-centred pooled rho (creators with >=2 test rows, centre prediction and target within creator); NDCG@top-10% and P@top-10% with the v2 definitions (state them).
- Features A (6), B (A + caption TF-IDF/SVD10 + hashtag TF-IDF/SVD10), B_E5 (A + 384-d E5 caption+hashtag) exactly as `build_v2_features`. Forbidden everywhere: follower/like totals, music_*, topic/category, creator id, age/T_exist, scrape time, hook, every package column except the three allowed in §0.3.

## 3. Arms (stage S1)
- M = frozen multilingual E5-small embedding of `transcript_full` (same loader, `query:` prefix, masked mean pooling, L2 normalisation, same max length as the caption embeddings, no fine-tuning) PLUS one flag `m_nonempty` derived from the retained text (len(strip)>0), not from the package `has_transcript`. Empty text -> zero vector, flag 0, row kept. Record model dir hash and text/embedding hashes in `s1_embedding_manifest.json`.
- F = `m_nonempty` only (availability control).
- Arms: A, B, B_E5 (matched reruns), A+M, B_E5+M, A+F, B_E5+F, and M alone (descriptive).
- Outputs: `s1_seed_metrics.csv` (arm x seed x metrics), `s1_row_predictions.csv`.

## 4. Controls and inference (stages S2, S3)
- S2 permutation: permute complete M rows (embedding + flag together) within creator, separately in outer-train and outer-test, permutation seeds 0-9, retrain, for arms A+M and B_E5+M only. Report aligned minus permuted per seed; permutations are not independent sample units. `s2_permutation.csv`.
- S2 quality strata: evaluate the fitted primary arms on held-out CLEAN, NEEDS_REVIEW and LYRICS_NOISE_MASKED rows separately (evaluation only, same fits). `s2_quality_eval.csv` with counts per stratum and seed. Refitting inside each stratum is a STRETCH, only after S3 is complete.
- S3 contrasts, each with the original paired point estimate (pooled over seed appearances) and a 2,000-draw percentile creator-cluster bootstrap (resample unique test creators jointly across the five seed appearances, keep repeated creator copies distinct, re-centre inside each draw, undefined correlations stay missing and are counted): 
  - DECLARED PRIMARY FAMILY (pooled rho): (A+M) minus A; (B_E5+M) minus B_E5. Report ordinary 95% and Bonferroni 97.5% intervals.
  - Secondary/exploratory: the same two on creator-centred rho, NDCG@10%, P@10%; (A+M) minus (A+F) and (B_E5+M) minus (B_E5+F) (content vs availability); B_E5 minus B and B minus A on the matched cohort.
  - `s3_contrasts.csv`, `s3_bootstrap_draws.csv` (or parquet), `s3_threshold_sensitivity.csv`: the same contrasts evaluated only on test creators with >=2, >=5, >=10 test videos (models unchanged, report eligible videos/creators; do not pick a best threshold).
- Selection context: `s3_cohort_context.csv` compares the existing full-cohort CatBoost B_E5/B/A (from `standard_ab_v2/e2_seed_metrics.csv`, snapshot latest, y1) with the matched reruns: n videos, n creators, mean/SD rho, plus the creator coverage. These are different fitted estimands, NOT a paired gain; say so in the file header.

## 4b. Reproducibility (stage S4)
Save predictions, manifests, exact commands and wall times (`run_log_v3.txt`). `RESULTS_V3.md` opens with the headline numbers (n videos, n creators, share empty transcripts, the two primary contrasts with both intervals, the content-vs-availability contrasts, permutation drop) then one paragraph per stage and a Limitations section. `task_b81_make_v3_tables.py` writes LaTeX tables + a `numbers_v3.tex` into `artifacts/media_matched/tables_v3/`, generated from CSVs only. Draft `SECTION_DRAFT.md` (the exploratory robustness section, RQ-style: RQ-M1 does supplied-transcript text add pooled/within-creator signal over A and B_E5; RQ-M2 is it availability or content; RQ-M3 does it hold across test-creator thresholds), every sentence cites a CSV. Reproduction command in RESULTS_V3.md.

## 5. Stop rules
BLOCKED + bus message if: join not one-to-one; creator overlap > 0; any forbidden column enters X; package ids missing from public data; E5 model cannot load offline; a stage would need a deviation. Otherwise keep going until S4 is complete; do not wait for confirmations except the single S0 hold above.