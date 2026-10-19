---
title: FEATURE_AVAILABILITY_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/feature-availability-report
---

# Feature Availability and Quarantine Audit Report (TASK_P0.2-ORCH-R1)

**Audit Timestamp (UTC):** `2026-09-30T04:27:20.605630+00:00`  
**Task ID:** `TASK_P0.2-ORCH-R1`  
**Repository Root:** `D:\HocTap\NCKH_2026\RIVF`  

---

## 1. Executive Summary & Status Distribution

Every candidate predictor has been classified based on auditable evidence into one of five mutually exclusive availability classes:

| Availability Status | Candidate Count | Operational Budget Allocation | Description |
|---|---:|---|---|
| **`publication-observable`** | 11 | Budget A (6), Budget B (26), Budget D (40) | Computable strictly from metadata and content available at publication time |
| **`early-observation`** | 14 | Budget C (20), Budget D (40) | Audiovisual descriptors observed within the first 5 seconds of the video |
| **`scrape-time`** | 6 | **QUARANTINED** (None) | Platform counts accumulated after publication up to scrape date; leakage risk |
| **`unknown`** | 6 | **EXCLUDED** (None) | Metadata fields lacking timestamped publication availability provenance |

---

## 2. Frozen Feature Budgets Specification

- **Budget A (Clean Metadata, 6 features):** `vid_duration_sec`, `post_hour`, `post_day_num`, `is_weekend`, `post_hour_sin`, `post_hour_cos`. Pure zero-second publication metadata. `music_nused` is strictly quarantined.
- **Budget B (Metadata + Text, 26 features):** Budget A (6) + 20 fold-local TF-IDF/SVD text components (10 caption SVD + 10 hashtag SVD). Fit strictly on training folds to prevent lexical leakage. Note: `hashtag_count` is diagnostic-only and strictly excluded from model inputs.
- **Budget C (Metadata + Hook, 20 features):** Budget A (6) + 14 Hook multimodal descriptors (voice, onscreen text, music, sfx, ambient, cuts, camera moves, word counts, character counts, cut rate, words/segment).
- **Budget D (Comprehensive, 40 features):** Budget A (6) + Text SVD (20) + Hook (14) = 40 total publication & early-observation features.

---

## 3. Quarantined & Excluded Features Rationale

1. **`music_nused` and `log_music_nused` [QUARANTINED]:** Represents platform-wide cumulative uses of the audio track at scrape time (June/July 2025). Highly correlated with post-outcome time and virality; cannot be known at publication.
2. **Creator Profile Fields (`user_nfollower`, `user_total_likes`, `user_nvideo`) [QUARANTINED]:** Scrape-time snapshot counts of influencer popularity. In the creator-disjoint cold-start evaluation, creator-level shortcuts are excluded.
3. **Elapsed Age (`vid_existtime_hrs`) [EXCLUDED]:** Time elapsed between post and scrape ($T_{scrape} - T_{post}$). Used exclusively in the denominator of the target velocity, never as an input predictor.
4. **Topic & Audio Metadata (`topic`, `music_originality`, `music_id`, `music_title`, `music_authorName`) [EXCLUDED]:** Timing provenance and annotation stability are undocumented; quarantined to preserve empirical integrity.
5. **`hashtag_count` [DIAGNOSTIC-ONLY]:** Publication-observable metadata count from publication hashtags. Excluded from Budgets B and D to strictly maintain the frozen 26-feature Budget B (6 metadata + 20 text SVD) and 40-feature Budget D (6 metadata + 20 text SVD + 14 hook).

---

## 4. Explicitly Excluded Outcome Columns

The following 10 target construction or target-derived columns are strictly excluded from candidate predictors: `engagement_velocity`, `has_missing_share`, `is_young_video`, `target`, `vid_ncomment`, `vid_nlike`, `vid_nsave`, `vid_nshare`, `vid_nview`, `viral_score`

---

## 5. Row-Level Classification Table

| Feature | Target Budgets | Availability Status | Source / Derivation | Raw Schema | Rationale |
|---|---|---|---|:---:|---|
| `vid_duration_sec` | `A;B;C;D` | `publication-observable` | `vid_duration_sec/vid_duration` | True | Video duration is intrinsic to the uploaded video and appears in raw metadata; computable at publication time without post-outcome accumulation. |
| `post_hour` | `A;B;C;D` | `publication-observable` | `vid_postTime -> post_hour` | True | Extracted from publication timestamp vid_postTime. |
| `post_day_num` | `A;B;C;D` | `publication-observable` | `vid_postTime -> post_day` | True | Derived from publication timestamp; day of week is fixed at posting. |
| `is_weekend` | `A;B;C;D` | `publication-observable` | `post_day_num -> is_weekend` | False | Deterministic binary indicator from publication timestamp. |
| `post_hour_sin` | `A;B;C;D` | `publication-observable` | `post_hour -> sin` | True | Deterministic cyclical trigonometric transform of publication hour. |
| `post_hour_cos` | `A;B;C;D` | `publication-observable` | `post_hour -> cos` | True | Deterministic cyclical trigonometric transform of publication hour. |
| `caption_text` | `B;D` | `publication-observable` | `vid_caption/vid_desc_clean` | True | Video caption text posted at publication time. Tokenization and vectorization are strictly fold-local. |
| `hashtag_text` | `B;D` | `publication-observable` | `vid_hashtags/vid_hashtags_normalized` | True | Hashtag strings attached to video at publication time. |
| `hashtag_count` | `none (diagnostic-only)` | `publication-observable` | `vid_hashtags -> hashtag_count` | True | Deterministic integer count of publication hashtags. Available at publication time, but strictly excluded from Budgets B and D (diagnostic-only) to preserve the frozen 20-component text SVD budget (A=6, B=26, C=20, D=40). |
| `caption_tfidf_svd` | `B;D` | `publication-observable` | `vid_desc_clean -> fold-local TF-IDF/SVD` | True | SVD components (10 dim) fit strictly on training fold only, avoiding vocabulary leakage. |
| `hashtag_tfidf_svd` | `B;D` | `publication-observable` | `vid_hashtags_normalized -> fold-local TF-IDF/SVD` | True | SVD components (10 dim) fit strictly on training fold only, avoiding vocabulary leakage. |
| `hook_has_speech` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of speech presence in the first 5 seconds from Seedance 2.0 post-hoc annotation of publication content. |
| `hook_has_onscreen_text` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of visual text on screen in first 5 seconds. |
| `hook_has_music` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of background music presence in first 5 seconds; distinct from platform-wide music_nused. |
| `hook_has_sfx` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of sound effects in first 5 seconds. |
| `hook_has_ambient` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of ambient/background noise in first 5 seconds. |
| `hook_has_voice` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Binary indicator of human voice presence in first 5 seconds. |
| `hook_n_scene_changes` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Count of camera cuts / scene transitions in first 5 seconds. |
| `hook_n_camera_moves` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Count of dynamic camera movements in first 5 seconds. |
| `hook_n_speech_segments` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Count of discrete speech segments in first 5 seconds. |
| `hook_n_text_segments` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Count of discrete text overlays in first 5 seconds. |
| `hook_speech_word_count` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Total transcribed words in speech across first 5 seconds. |
| `hook_text_char_count` | `C;D` | `early-observation` | `hook JSON, first 0-5 seconds` | False | Total characters in visual on-screen text across first 5 seconds. |
| `hook_scene_change_rate` | `C;D` | `early-observation` | `hook_n_scene_changes -> /5` | False | Rate of scene transitions per second across the 5-second hook. |
| `hook_avg_words_per_speech_seg` | `C;D` | `early-observation` | `hook speech counts -> ratio` | False | Average word density per speech segment in first 5 seconds. |
| `music_nused` | `none` | `scrape-time` | `music_nused` | True | Platform-wide cumulative count of videos using this music at scrape time (June/July 2025). Severe temporal leakage risk; quarantined. |
| `log_music_nused` | `none` | `scrape-time` | `music_nused -> log1p` | True | Log transform of scrape-time music_nused; inherits scrape-time leakage; quarantined. |
| `user_nfollower` | `none` | `scrape-time` | `user_nfollower` | True | Creator follower count snapshot at scrape time; no historical publication-time value; quarantined. |
| `user_total_likes` | `none` | `scrape-time` | `user_total_likes` | True | Creator cumulative likes snapshot at scrape time; post-outcome leakage; quarantined. |
| `user_nvideo` | `none` | `scrape-time` | `user_nvideo` | True | Creator cumulative video count snapshot at scrape time; quarantined. |
| `vid_existtime_hrs` | `none` | `scrape-time` | `vid_scrapeTime - vid_postTime` | False | Video age at scrape time. Used strictly as target denominator/design variable, never as a predictor. |
| `music_originality` | `none` | `unknown` | `music_originality` | True | Platform categorization of music; publication timing and stability unverified; quarantined. |
| `topic` | `none` | `unknown` | `topic` | True | Content category label; annotation source, timestamp, and human validation provenance undocumented; excluded from predictor budgets. |
| `music_id` | `none` | `unknown` | `music_id` | True | Platform audio ID; timing/availability at posting not established. |
| `music_title` | `none` | `unknown` | `music_title` | True | Music track title; availability at publication unverified. |
| `music_authorName` | `none` | `unknown` | `music_authorName` | True | Music artist name; availability at publication unverified. |
| `profile_url` | `none` | `unknown` | `profile_url` | True | Creator profile URL; metadata identifier excluded from predictor sets. |