---
title: DATA_LINEAGE_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/data-lineage-report
---

# Authoritative Data Lineage and Artifact Inventory Report (TASK_P0.1-ORCH)

**Audit Timestamp (UTC):** `2026-09-30T04:22:16.036644+00:00`  
**Task ID:** `TASK_P0.1-ORCH`  
**Git Commit:** `f76e5490ab2a283403d441a1c0a746b05f86135c`  
**Repo Root:** `D:\HocTap\NCKH_2026\RIVF`  

---

## 1. Executive Cohort Reconciliation

| Metric | Value | Description |
|---|---:|---|
| **Reported Original ViTIED Snapshot** | `9,114` | Sample size in rejected CSoNet paper |
| **Claimed Inaccessible Link Exclusions** | `1,345` | Videos with dead source links in 2026 |
| **Claimed Seedance 2.0 Refusals** | `723` | Videos refused/classified harmful |
| **Calculated Exclusions Total** | `2,068` | Expected excluded count ($1,345 + 723$) |
| **Actual Retained Universe in Repo** | **`7,046`** | Rows across `training_data.csv` (5,819) and `streaming_data.csv` (1,227) |
| **Unique Video IDs (`vid_id`)** | `7,046` | 100% unique; zero duplicate rows |
| **Total Unique Creators** | `358` | Accounts across nominal train + stream |
| **Nominal Train/Stream Creator Overlap** | **`99.38%`** | **322 / 324 streaming creators appear in training set** |
| **Exclusion Logs in Repository** | `ABSENT` | Raw exclusion logs / 9,114-row snapshot not recoverable |
| **Authoritative Retained Entry Point** | **`N=7,046`** | Pooled raw rows from `training_data.csv` + `streaming_data.csv` |

---

## 2. Incompatibility and Provenance Warnings

### Warning 1: FEATURE_SET_C_DEFINITION_MISMATCH [CRITICAL]
data/feats_train_c.csv contains 23 columns (Set A + 14 Hook features, 0 text features). However, viralscore_full/08_full_creator_disjoint_pipeline.py defines Set C as 43 columns (Set B + 14 Hook features, i.e., A + Text + Hook). In TEAM_REVISION.pdf, Set C is defined as A+Hook (23 cols) and Set D is defined as A+Text+Hook (43 cols).

### Warning 2: SCRAPE_TIME_FEATURE_IN_PUBLICATION_BUDGET [HIGH]
feats_train_a.csv contains 'music_nused' and 'log_music_nused'. This metric represents platform-wide music usage accumulated up to scrape time (June/July 2025), not music usage at the exact moment of video publication. It is a scrape-time leakage risk and must be quarantined.

### Warning 3: MISSING_EXCLUSION_PROVENANCE_LOGS [HIGH]
The original snapshot of 9,114 rows and individual exclusion identifiers for the 1,345 dead links and 723 Seedance 2.0 refused videos are absent from the repository. All experiments in this workspace strictly execute on the N=7,046 retained cohort.

### Warning 4: NOMINAL_TRAIN_STREAM_CREATOR_OVERLAP [HIGH]
Nominal training_data.csv and streaming_data.csv share 322 / 324 creators (99.38%). The nominal train/stream split is NOT creator-disjoint. Repeated GroupShuffleSplit with zero creator overlap is strictly required.

### Warning 5: INCOMPATIBLE_RESULT_GENERATIONS [CRITICAL]
viralscore_full/results/ contains incompatible pipeline generations: Generation 1 (model_comparison_creatordisjoint.csv) uses older ratio-based target (Spearman ~0.22); Generation 2 (seed_sensitivity_full_summary.csv) uses log lifetime-average velocity target (Spearman ~0.435). These tables must never be pooled or cross-compared.

---

## 3. Authoritative Datasets Inventory (`data/`)

| File Path | Rows | Cols | Unique VIDs | Unique Creators | SHA-256 (first 12) | Classification |
|---|---:|---:|---:|---:|---|---|
| `data/feats_stream_a.csv` | 1,227 | 9 | - | - | `d2f92d949b3c` | Engineered feature tables |
| `data/feats_stream_b.csv` | 1,227 | 29 | - | - | `40f330e91442` | Engineered feature tables |
| `data/feats_stream_c.csv` | 1,227 | 23 | - | - | `f8aac448c09b` | Engineered feature tables |
| `data/feats_train_a.csv` | 5,819 | 9 | - | - | `5482c8f80676` | Engineered feature tables |
| `data/feats_train_b.csv` | 5,819 | 29 | - | - | `0d0d32153270` | Engineered feature tables |
| `data/feats_train_c.csv` | 5,819 | 23 | - | - | `ac373124f97a` | Engineered feature tables |
| `data/stream_with_target.csv` | 1,227 | 34 | 1227 | 324 | `fcbd842747fb` | Processed datasets with candidate targets |
| `data/streaming_data.csv` | 1,227 | 31 | 1227 | 324 | `cd721756200f` | Raw input snapshots (nominal train/stream) |
| `data/train_with_target.csv` | 5,819 | 34 | 5819 | 356 | `18b953ff938d` | Processed datasets with candidate targets |
| `data/training_data.csv` | 5,819 | 31 | 5819 | 356 | `b5a3681c86f1` | Raw input snapshots (nominal train/stream) |

---

## 4. Target Generations Mapping

| Generation | Target Name | Formula | Representative Result File | Performance | Status |
|---|---|---|---|---|---|
| **generation_1** | `viral_score_ratio` | `ln(1 + total_interactions / view_count)` | `viralscore_full/results/model_comparison_creatordisjoint.csv` | Spearman ~0.22, MAE ~11.4 | **SUPERSEDED / INCOMPATIBLE** |
| **generation_2** | `engagement_velocity_v1` | `ln(1 + min(sum(w_i * interaction_i), q99) / max(existtime_hours, 1))` | `viralscore_full/results/seed_sensitivity_full_summary.csv` | Spearman ~0.42-0.435, MAE ~1.75 | **AUTHORITATIVE_TARGET_V1** |

---

## 5. Feature Budget Generations Mapping

| Budget Regime | Set Name | Definition | Features Count | Status |
|---|---|---|:---:|---|
| **Legacy Set C (CSV)** | `Set C` | Set A + 14 Hook descriptors (no text) | 23 | Incompatible with pipeline script |
| **Legacy Set C (Code)**| `Set C` | Set A + TF-IDF Text + 14 Hook | 43 | Defined as Set D in TEAM_REVISION.pdf |
| **Frozen Stage B** | `Budget A` | Clean metadata (vid_duration_sec + 5 cyclical time transforms) | 6 | Publication-observable |
| **Frozen Stage B** | `Budget B` | Budget A + 20 fold-local caption/hashtag SVD components | 26 | Fold-local fit |
| **Frozen Stage B** | `Budget C` | Budget A + 14 Hook multimodal descriptors | 20 | Publication-observable |
| **Frozen Stage B** | `Budget D` | Budget A + 20 Text + 14 Hook comprehensive | 40 | Primary benchmark configuration |

---

## 6. Research Code Inventory (`viralscore_full/`)

| Script Path | Size (Bytes) | Lines | SHA-256 (first 12) |
|---|---:|---:|---|
| `viralscore_full/01_target_construction.py` | 6,839 | 123 | `07d63c19374f` |
| `viralscore_full/01b_weight_sensitivity.py` | 4,332 | 82 | `6ed2931b028c` |
| `viralscore_full/02_feature_engineering.py` | 6,593 | 136 | `7f280819576d` |
| `viralscore_full/02b_hook_features.py` | 6,675 | 144 | `69025defdca0` |
| `viralscore_full/03_model_comparison.py` | 10,545 | 187 | `ae08b59faf25` |
| `viralscore_full/04_shap_analysis.py` | 3,475 | 87 | `fa425854c9ee` |
| `viralscore_full/05_hooktype_by_topic.py` | 10,081 | 201 | `1a0afadbcfc5` |
| `viralscore_full/05b_hooktype_by_topic_rerun.py` | 8,993 | 221 | `6382a8bc0026` |
| `viralscore_full/06_coldstart_creator_split.py` | 17,605 | 360 | `cb53539231cc` |
| `viralscore_full/07_hooktype_content_taxonomy.py` | 14,610 | 313 | `8417e65aa2e8` |
| `viralscore_full/08_full_creator_disjoint_pipeline.py` | 33,655 | 665 | `3155e2403e0b` |
| `viralscore_full/10_hook_archetype_clustering.py` | 11,710 | 247 | `bce342332d6d` |
| `viralscore_full/11_seed_sensitivity.py` | 6,260 | 125 | `70bdebe3b4bc` |
| `viralscore_full/11b_seed_sensitivity_full.py` | 8,550 | 154 | `7d6521607e60` |
| `viralscore_full/12_generate_paper_figures.py` | 7,784 | 160 | `3d51598b5172` |
| `viralscore_full/13_multiseed_shap.py` | 7,242 | 151 | `8e7c11dc24ce` |
| `viralscore_full/16_hooktype_full_dataset.py` | 6,066 | 123 | `ee68cb69b124` |
| `viralscore_full/17_generate_figure1_workflow.py` | 2,843 | 64 | `6835f5a4b2c1` |
| `viralscore_full/18_weight_sensitivity_creatordisjoint.py` | 6,709 | 128 | `856e475faa4f` |
| `viralscore_full/19_topk_precision.py` | 6,895 | 144 | `1dd394c5248a` |

---

## 7. Results Directory Inventory (`viralscore_full/results/`)

| Result File Path | Rows | Cols | SHA-256 (first 12) | Classification |
|---|---:|---:|---|---|
| `viralscore_full/results/coldstart_creator_split_raw.csv` | 25 | 11 | `119b5fc2cff4` | Standard/Historical evaluation |
| `viralscore_full/results/coldstart_vs_original_comparison.csv` | 5 | 6 | `b3952c5c0a48` | Standard/Historical evaluation |
| `viralscore_full/results/hook_archetype_agreement_scores.csv` | 2 | 6 | `62587fcfc545` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_cluster_profile_k4.csv` | 4 | 11 | `2e9781526de3` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_cluster_profile_k7.csv` | 7 | 11 | `d9383a2bcb73` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_topic_breakdown_k4.csv` | 23 | 5 | `6cf1587af06a` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_topic_breakdown_k7.csv` | 38 | 5 | `a6e57f63a1db` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_vs_ruleBased_crosstab_k4.csv` | 7 | 5 | `8c9e17fd997d` | Hook archetype / topic analysis |
| `viralscore_full/results/hook_archetype_vs_ruleBased_crosstab_k7.csv` | 7 | 8 | `f964f1fa6e89` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_best_per_topic.csv` | 6 | 6 | `90ad9fc54698` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_best_per_topic_rerun.csv` | 6 | 6 | `90ad9fc54698` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_best_per_topic.csv` | 6 | 6 | `1c36a657a756` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_kruskal_test.csv` | 5 | 4 | `6a7914b7bfd3` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_raw_assignments.csv` | 5,819 | 4 | `d6c5c24b6a94` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_top3_per_topic.csv` | 12 | 7 | `4d88151a84cf` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_topic_counts.csv` | 6 | 8 | `85e6309a3fe3` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_content_topic_mean_viralscore.csv` | 6 | 8 | `0895fc1b1384` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_creatordisjoint_best_per_topic.csv` | 6 | 6 | `797e4ea7a313` | Creator-disjoint evaluation |
| `viralscore_full/results/hooktype_creatordisjoint_kruskal_test.csv` | 5 | 4 | `7b67fec3663e` | Creator-disjoint evaluation |
| `viralscore_full/results/hooktype_creatordisjoint_topic_counts.csv` | 6 | 8 | `8d5b76d57f7e` | Creator-disjoint evaluation |
| `viralscore_full/results/hooktype_creatordisjoint_topic_mean_viralscore.csv` | 6 | 8 | `7a60fd015a86` | Creator-disjoint evaluation |
| `viralscore_full/results/hooktype_kruskal_test.csv` | 6 | 4 | `a4e2f621fbe7` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_kruskal_test_rerun.csv` | 6 | 4 | `a4e2f621fbe7` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_raw_assignments.csv` | 5,756 | 5 | `36b8c954e463` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_raw_assignments_rerun.csv` | 5,756 | 5 | `653343668346` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_topic_counts.csv` | 6 | 5 | `5d8e0912ac97` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_topic_counts_rerun.csv` | 6 | 5 | `5d8e0912ac97` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_topic_mean_viralscore.csv` | 6 | 5 | `3d08b235abf2` | Hook archetype / topic analysis |
| `viralscore_full/results/hooktype_topic_mean_viralscore_rerun.csv` | 6 | 5 | `ecec87bd54cd` | Hook archetype / topic analysis |
| `viralscore_full/results/model_comparison.csv` | 15 | 8 | `937933c76275` | Standard/Historical evaluation |
| `viralscore_full/results/model_comparison_creatordisjoint.csv` | 15 | 8 | `498da629ed65` | Creator-disjoint evaluation |
| `viralscore_full/results/seed_sensitivity_full_raw.csv` | 75 | 9 | `2f10c0b7f399` | Multi-seed evaluation |
| `viralscore_full/results/seed_sensitivity_full_summary.csv` | 15 | 12 | `258dd9202017` | Multi-seed evaluation |
| `viralscore_full/results/seed_sensitivity_raw.csv` | 10 | 11 | `6fc6378e43af` | Multi-seed evaluation |
| `viralscore_full/results/seed_sensitivity_summary.csv` | 2 | 7 | `a26e1fd75fab` | Multi-seed evaluation |
| `viralscore_full/results/shap_feature_importance.csv` | 23 | 3 | `0e354e41f166` | SHAP interpretability |
| `viralscore_full/results/shap_feature_importance_creatordisjoint.csv` | 43 | 3 | `47d9d0c8a608` | Creator-disjoint evaluation |
| `viralscore_full/results/shap_feature_multiseed_avg.csv` | 43 | 3 | `58cf83950049` | SHAP interpretability |
| `viralscore_full/results/shap_feature_multiseed_raw.csv` | 215 | 5 | `382d4085603c` | SHAP interpretability |
| `viralscore_full/results/shap_feature_rank_stability.csv` | 43 | 5 | `d8b598935993` | SHAP interpretability |
| `viralscore_full/results/shap_group_importance.csv` | 4 | 2 | `d2a0d77783ca` | SHAP interpretability |
| `viralscore_full/results/shap_group_importance_creatordisjoint.csv` | 5 | 2 | `75fe47751ae9` | Creator-disjoint evaluation |
| `viralscore_full/results/shap_group_multiseed_raw.csv` | 25 | 3 | `cccfa6224ab5` | SHAP interpretability |
| `viralscore_full/results/shap_group_multiseed_summary.csv` | 5 | 5 | `f867bff3aeb6` | SHAP interpretability |
| `viralscore_full/results/topic_ablation.csv` | 3 | 7 | `0a431b3b578c` | Standard/Historical evaluation |
| `viralscore_full/results/topk_precision_raw.csv` | 75 | 6 | `23a8e12b6f10` | Standard/Historical evaluation |
| `viralscore_full/results/topk_precision_summary.csv` | 15 | 6 | `45608f21d770` | Standard/Historical evaluation |
| `viralscore_full/results/weight_sensitivity.csv` | 3 | 3 | `287efce6d45a` | Standard/Historical evaluation |
| `viralscore_full/results/weight_sensitivity_creatordisjoint.csv` | 6 | 4 | `07d1034f0eff` | Creator-disjoint evaluation |

---

## 8. Manuscripts and Audit Documentation Inventory

| File Path | Size (Bytes) | SHA-256 (first 12) |
|---|---:|---|
| `DEFI_VN-ViTIED-Hook_IEEE.pdf` | 682,226 | `e20281737df2` |
| `Main-Reference/CSoNet2026_Viral_Score_Prediction.md` | 34,415 | `2743918be762` |
| `VN_ViTIED_Hook_Paper_VI.md` | 66,622 | `9563e377a431` |
| `paper_upgrade/CLAIM_EVIDENCE_MATRIX.md` | 6,757 | `d85ec38fa17d` |
| `paper_upgrade/CURRENT_PAPER.pdf` | 601,573 | `cd81fa88672d` |
| `paper_upgrade/EXPERIMENT_PLAN.md` | 19,179 | `c988870b37c0` |
| `paper_upgrade/GEMINI_TASKS.md` | 17,699 | `cbb6fdd1e7d9` |
| `paper_upgrade/RESEARCH_AUDIT.md` | 19,162 | `e930b57e44d3` |
| `paper_upgrade/REVIEWERS.md` | 8,683 | `db01ccf0de59` |
| `paper_upgrade/REVIEWER_ACTION_MATRIX.md` | 5,867 | `2b38bcff1ca9` |
| `paper_upgrade/TEAM_REVISION.pdf` | 682,226 | `e20281737df2` |