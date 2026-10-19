---
title: DUPLICATE_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/duplicate-audit
---

# Duplicate and Leakage Audit (TASK_P0.3-ORCH)

**Generated (UTC):** 2026-09-30T04:33:51.813943+00:00  
**Task:** TASK_P0.3-ORCH (Stage A Audit Freeze)  
**Script:** `paper_upgrade/audit_scripts/task_p0_3_duplicate_audit.py`  

---

## 1. Executive Summary & Row Reconciliation

- **Training file (`training_data.csv`):** 5,819 rows across 356 unique creators.
- **Streaming file (`streaming_data.csv`):** 1,227 rows across 324 unique creators.
- **Total cohort audited:** **7,046** rows = 5,819 + 1,227 across **358** unique creators.
- **Row integrity:** Exactly 7,046 rows audited; zero rows dropped, altered, or deduplicated.
- **Media Fingerprints:** **NOT_AVAILABLE.** Raw video/audio files or perceptual fingerprints are not present in the repository; perceptual duplicate matching remains an explicit empirical limitation.

### Key Findings at a Glance:
1. **Exact Identifiers (`vid_id`, `vid_url`, `full_row`):** 100% unique (0 duplicate groups, 0 excess rows, 0 collisions across files or creator splits).
2. **Hook Multimodal Annotations (`hook_json_exact`, `hook_json_canonical`):** 100% unique (7,046 distinct JSON payloads, 0 duplicate groups, 0 cross-split collisions).
3. **Caption Duplication:** 36 duplicate groups (229 excess rows); 200 rows belong to cross-creator duplicate groups. 8 normalized captions cross the seed-42 creator-disjoint train/test split.
4. **Hashtag Duplication:** 476 duplicate groups (1,501 excess rows); 599 rows in cross-creator groups. 63 hashtag sets cross the seed-42 creator-disjoint train/test split.
5. **Audio Platform Reuse (`music_id`):** 518 duplicate groups (1,702 excess rows); 187 music IDs cross the seed-42 creator-disjoint train/test split (mean=182.8 across 5 seeds). This confirms platform-wide popular audio reuse, not creator identity leakage.

---

## 2. Combined Cohort Duplicate Audit (All 7,046 Rows)

| Check | Unique Non-Empty Keys | Missing / Empty | Duplicate Groups | Excess Duplicate Rows | Within-Creator Groups | Cross-Creator Groups | Rows in Cross-Creator Groups |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `vid_id` | 7,046 | 0 | 0 | 0 | 0 | 0 | 0 |
| `vid_url` | 7,046 | 0 | 0 | 0 | 0 | 0 | 0 |
| `full_row` | 7,046 | 0 | 0 | 0 | 0 | 0 | 0 |
| `normalized_caption` | 6,404 | 413 | 36 | 229 | 20 | 16 | 200 |
| `normalized_hashtags` | 4,769 | 776 | 476 | 1,501 | 303 | 173 | 599 |
| `caption_hashtag_pair` | 6,750 | 0 | 50 | 296 | 41 | 9 | 223 |
| `creator_content_pair` | 6,829 | 0 | 76 | 217 | 76 | 0 | 0 |
| `music_id` | 5,327 | 17 | 518 | 1,702 | 138 | 380 | 1,866 |
| `music_metadata_pair` | 2,283 | 74 | 773 | 4,689 | 397 | 376 | 2,182 |
| `hook_json_exact` | 7,046 | 0 | 0 | 0 | 0 | 0 | 0 |
| `hook_json_canonical` | 7,046 | 0 | 0 | 0 | 0 | 0 | 0 |

---

## 3. Cross Nominal-File Split Collisions (`training_data.csv` vs `streaming_data.csv`)

Nominal-file collisions show how many keys are shared between the pre-existing train and stream CSV files:

| Check | Cross-File Shared Keys | Train Rows Affected | Stream Rows Affected | Total Rows Colliding | Max Train Mult. | Max Stream Mult. |
|:---|---:|---:|---:|---:|---:|---:|
| `vid_id` | 0 | 0 | 0 | 0 | 0 | 0 |
| `vid_url` | 0 | 0 | 0 | 0 | 0 | 0 |
| `full_row` | 0 | 0 | 0 | 0 | 0 | 0 |
| `normalized_caption` | 13 | 157 | 49 | 206 | 131 | 28 |
| `normalized_hashtags` | 158 | 797 | 283 | 1,080 | 27 | 8 |
| `caption_hashtag_pair` | 20 | 189 | 85 | 274 | 122 | 49 |
| `creator_content_pair` | 34 | 113 | 73 | 186 | 20 | 17 |
| `music_id` | 203 | 939 | 328 | 1,267 | 33 | 12 |
| `music_metadata_pair` | 338 | 2,552 | 725 | 3,277 | 51 | 17 |
| `hook_json_exact` | 0 | 0 | 0 | 0 | 0 | 0 |
| `hook_json_canonical` | 0 | 0 | 0 | 0 | 0 | 0 |

---

## 4. Cross Creator-Disjoint Split Collisions (`SPLIT_MANIFEST.csv`)

In a creator-disjoint split, creators in the test set never appear in training. This table quantifies content and identifier overlap that crosses this creator boundary:

| Check | Seed 42 Shared Keys | Seed 42 Train Rows | Seed 42 Test Rows | Seed 42 Total Rows | 5-Seed Min Shared | 5-Seed Max Shared | 5-Seed Mean Shared |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `vid_id` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `vid_url` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `full_row` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `normalized_caption` | 8 | 134 | 43 | 177 | 6 | 9 | 7.6 |
| `normalized_hashtags` | 63 | 209 | 83 | 292 | 63 | 82 | 71.8 |
| `caption_hashtag_pair` | 4 | 164 | 22 | 186 | 3 | 6 | 4.8 |
| `creator_content_pair` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `music_id` | 187 | 837 | 364 | 1,201 | 165 | 202 | 184.2 |
| `music_metadata_pair` | 190 | 1,096 | 443 | 1,539 | 164 | 194 | 182.8 |
| `hook_json_exact` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `hook_json_canonical` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |

---

## 5. Check Definitions

- **`vid_id`**: Exact non-empty vid_id string.
- **`vid_url`**: Exact non-empty vid_url string after surrounding whitespace trim.
- **`full_row`**: Exact equality of all 31 columns in the target-free raw table, preserving stored strings and column order.
- **`normalized_caption`**: vid_caption after Unicode NFKC, casefold, whitespace collapse, and trim; empty values excluded from duplicate-key counts.
- **`normalized_hashtags`**: vid_hashtags after Unicode NFKC, casefold, whitespace collapse, and trim; empty values excluded.
- **`caption_hashtag_pair`**: Pair of normalized vid_caption and normalized vid_hashtags; empty pair represents absence of textual metadata.
- **`creator_content_pair`**: Tuple of normalized user_name, caption, and hashtags; detects repeated content within a creator and identical content attributed to multiple creators.
- **`music_id`**: Exact non-empty music_id string after trim; shared IDs represent platform audio reuse, not necessarily leakage.
- **`music_metadata_pair`**: Pair of normalized music_title and normalized music_authorName; identifies shared underlying audio tracks regardless of music_id assignment.
- **`hook_json_exact`**: Exact trimmed hook JSON string; no parsing or semantic equivalence applied.
- **`hook_json_canonical`**: JSON parsed and serialized with sorted keys; malformed JSON falls back to trimmed raw text.

---

## 6. Perceptual Media Fingerprinting Assessment

> **Status: NOT_AVAILABLE**
> 
> The repository contains structured snapshot metadata and Seedance 2.0 multimodal JSON annotations, but does **not** contain raw MP4 video binaries, decoded WAV/MP3 audio streams, or perceptual media hashes (such as pHash, PDQ, Chromaprint, or neural frame embeddings).
> 
> **Scientific Implication:** Near-duplicate videos (e.g., re-encoded copies, mirror accounts reposting identical video clips with altered captions, or background music variations) cannot be algorithmically detected from text/metadata alone. While the evaluation protocol guarantees strict **creator disjointness**, it cannot strictly prove **media-level disjointness**. This constraint must remain an explicit limitation in the manuscript.

---

## 7. Modeling Controls & Recommendations for Codex

1. **No Silent Observation Deduplication:** All 7,046 rows represent valid snapshot instances. Do not drop rows based on repeated text or shared music IDs; preserve the audited cohort.
2. **Fold-Local Text Transformation:** Because 8 normalized captions and 63 hashtag sets cross creator boundaries under seed 42, TF-IDF vectorizers and SVD projections must be fitted strictly inside each training fold (never globally) to prevent vocabulary/information leakage.
3. **Platform Audio Reuse is Not Leakage:** The 187 shared `music_id`s and 190 shared `music_metadata_pair`s reflect platform-wide audio trends. However, per TASK_P0.2-ORCH-R1, scrape-time `music_nused` is strictly quarantined, and raw `music_id` should not be used as an unregularized high-cardinality predictor.
4. **Hook Uniqueness Confirmed:** Hook annotation JSONs (`hook_json_exact` and `hook_json_canonical`) are 100% unique across all 7,046 videos. Multimodal hook representations carry zero cross-split duplicate leakage.

Artifacts generated: `paper_upgrade/artifacts/DUPLICATE_AUDIT.csv` and `paper_upgrade/artifacts/DUPLICATE_AUDIT.md`.