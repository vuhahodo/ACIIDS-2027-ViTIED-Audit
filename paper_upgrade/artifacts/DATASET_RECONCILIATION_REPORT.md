---
title: DATASET_RECONCILIATION_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/dataset-reconciliation-report
---

# Dataset Reconciliation and Information Budget Governance Report (TASK_A02)

**Audit Timestamp (UTC):** `2026-09-30T02:58:32.270860+00:00`  
**Final Determination:** **`REPRODUCIBLE_ON_RETAINED_COHORT_WITH_FORMAL_EXCLUSION_BOUNDS`**  
---

## 1. Executive Cohort Governance & Provenance Boundaries

Because the raw 9,114 snapshot and the exclusion log files (1,345 dead links, 723 Seedance refusals) do not exist anywhere in the repository or local archives, all claims in the upgraded paper are strictly bounded to the verified N=7,046 cohort as an independent, selected study population.

| Cohort Parameter | Audited Value | Note |
|---|---:|---|
| **Verified Retained Universe** | **`7,046`** | 100% unique `vid_id`s across nominal train (5,819) and stream (1,227) |
| **Nominal Train Creators** | `356` | Unique creators in training file |
| **Nominal Stream Creators** | `324` | Unique creators in streaming file |
| **Raw Stream Creator Overlap** | **`99.38%`** | **`322` of `324` streaming creators exist in training** |
| **Historical 9,114 Snapshot** | `UNAVAILABLE` | Recorded as unrecoverable historical antecedent |
| **Historical Exclusion Logs** | `UNAVAILABLE` | Dead-link (1,345) & refusal (723) row manifests absent |


## 2. Quarantined Predictors (Leakage Prevention)

The following candidate features are formally removed from all clean publication-time information budgets:

| Feature Name | Status | Scientific Reason |
|---|---|---|
| `music_nused` | **`QUARANTINED_FROM_CLEAN_BUDGETS`** | Scrape-time metric accumulated up to June/July 2025; constitutes temporal leakage for publication-time prediction. |
| `log_music_nused` | **`QUARANTINED_FROM_CLEAN_BUDGETS`** | Log transform of scrape-time metric; constitutes temporal leakage. |
| `user_nfollower` | **`EXCLUDED_FROM_CONTENT_BUDGETS`** | Creator profile feature; excluded to guarantee pure content-centric cold-start evaluation. |
| `user_total_likes` | **`EXCLUDED_FROM_CONTENT_BUDGETS`** | Creator profile feature; excluded for cold-start evaluation. |
| `user_nvideo` | **`EXCLUDED_FROM_CONTENT_BUDGETS`** | Creator profile feature; excluded for cold-start evaluation. |


## 3. Canonical Information Budget Hierarchy

To resolve the conflict between `data/feats_train_c.csv` (23 features) and `08_full_creator_disjoint_pipeline.py` (43 features), the canonical information budgets are governed as follows:

### BUDGET_A_CLEAN_METADATA (7 Features)
- **Description:** Clean publication-time video metadata and temporal cyclical features (excludes scrape-time music_nused)
- **Leakage Safe:** `True`
- **Features:** `vid_duration_sec, post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend, music_originality`

### BUDGET_B_METADATA_PLUS_TEXT (27 Features)
- **Description:** Budget A + Caption SVD (10) + Hashtag SVD (10) fit strictly inside training folds
- **Leakage Safe:** `True`
- **Features:** `vid_duration_sec, post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend, music_originality, caption_svd_0, caption_svd_1, caption_svd_2, caption_svd_3, caption_svd_4, caption_svd_5, caption_svd_6, caption_svd_7, caption_svd_8, caption_svd_9, hashtag_svd_0, hashtag_svd_1, hashtag_svd_2, hashtag_svd_3, hashtag_svd_4, hashtag_svd_5, hashtag_svd_6, hashtag_svd_7, hashtag_svd_8, hashtag_svd_9`

### BUDGET_C_METADATA_PLUS_HOOK (21 Features)
- **Description:** Budget A + 14 rule-based hook features extracted from first 5s multimodal JSON (TEAM_REVISION Set C)
- **Leakage Safe:** `True`
- **Features:** `vid_duration_sec, post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend, music_originality, hook_has_speech, hook_has_onscreen_text, hook_has_music, hook_has_sfx, hook_has_ambient, hook_has_voice, hook_n_scene_changes, hook_n_camera_moves, hook_n_speech_segments, hook_n_text_segments, hook_speech_word_count, hook_text_char_count, hook_scene_change_rate, hook_avg_words_per_speech_seg`

### BUDGET_D_ALL_CONTENT (41 Features)
- **Description:** Budget A + Text SVD (20) + Hook features (14) (TEAM_REVISION Set D / script 08 Set C)
- **Leakage Safe:** `True`
- **Features:** `vid_duration_sec, post_hour, post_hour_sin, post_hour_cos, post_day_num, is_weekend, music_originality, caption_svd_0, caption_svd_1, caption_svd_2, caption_svd_3, caption_svd_4, caption_svd_5, caption_svd_6, caption_svd_7, caption_svd_8, caption_svd_9, hashtag_svd_0, hashtag_svd_1, hashtag_svd_2, hashtag_svd_3, hashtag_svd_4, hashtag_svd_5, hashtag_svd_6, hashtag_svd_7, hashtag_svd_8, hashtag_svd_9, hook_has_speech, hook_has_onscreen_text, hook_has_music, hook_has_sfx, hook_has_ambient, hook_has_voice, hook_n_scene_changes, hook_n_camera_moves, hook_n_speech_segments, hook_n_text_segments, hook_speech_word_count, hook_text_char_count, hook_scene_change_rate, hook_avg_words_per_speech_seg`

> [!IMPORTANT]
> data/feats_train_c.csv in the repository has 23 columns (Set A [9] + Hook [14]). This corresponds exactly to BUDGET_C_METADATA_PLUS_HOOK (when including music_nused). In script 08, 'Set C' was defined as 43 columns (A + Text + Hook), which is now formally designated as BUDGET_D_ALL_CONTENT. This eliminates all naming ambiguities across TEAM_REVISION.pdf and scripts.


## 4. Target Reconciliation

- **Canonical Target ID:** `TARGET_ENGAGEMENT_VELOCITY_V2`

- **Formula:** `$log(1 + min(vid_nview + 3*vid_nlike + 5*vid_ncomment + 7*vid_nshare + 4*vid_nsave, q99) / max(vid_existtime_hrs, 1.0))$`

- **Weights:** `{'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}`

- **Winsorization Rule:** `Fitted ONLY on training fold (GroupKFold / GroupShuffleSplit) to prevent data leakage`


### Incompatible Generations Quarantine

Generation 1 artifacts are officially quarantined and must NEVER be pooled with Generation 2.

- **Quarantined Artifacts:** `viralscore_full/results/model_comparison_creatordisjoint.csv` (Evaluates legacy ratio target; reports Spearman ~0.22, MAE ~11.4; incompatible units.)

- **Authoritative Artifacts:** `viralscore_full/results/seed_sensitivity_full_summary.csv, viralscore_full/results/seed_sensitivity_full_raw.csv, viralscore_full/results/model_comparison.csv` (Evaluates canonical log engagement velocity; reports Spearman ~0.435, MAE ~1.75.)


## 5. Automated Assertion Suite

| Assertion ID | Status | Check Condition |
|---|:---:|---|
| `CHECK_EXACT_7046_ROWS` | **✅ PASS** | Verified deterministic condition |
| `CHECK_VID_UNIQUENESS` | **✅ PASS** | Verified deterministic condition |
| `CHECK_RAW_OVERLAP_DETECTED` | **✅ PASS** | Verified deterministic condition |
| `CHECK_NO_NULL_VID_OR_USER` | **✅ PASS** | Verified deterministic condition |
| `CHECK_TARGET_COLUMN_VALIDITY` | **✅ PASS** | Verified deterministic condition |
| `CHECK_MUSIC_NUSED_QUARANTINED` | **✅ PASS** | Verified deterministic condition |

**Overall Assertion Suite:** `ALL PASSED (6/6)`


## 6. Actions for Downstream Benchmark (Stage B Transition)

- 1. Bounded study population strictly to N=7,046 verified videos (formalized missing 9,114 snapshot).
- 2. Quarantined 'music_nused' and 'log_music_nused' from publication-time predictors.
- 3. Established canonical Budget nomenclature: Budget A (Metadata, 7), Budget B (A+Text, 27), Budget C (A+Hook, 21), Budget D (All Content, 41).
- 4. Standardized canonical Target 2 (log velocity) and quarantined Generation 1 ratio-target result files.
- 5. Automated assertion suite passed (6/6 checks).