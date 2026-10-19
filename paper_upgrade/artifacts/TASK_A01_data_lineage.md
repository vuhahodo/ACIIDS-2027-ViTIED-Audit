---
title: TASK_A01_data_lineage
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/task-a01-data-lineage
---

# TASK_A01 Data Lineage and Artifact Freeze Audit

Generated (UTC): 2026-09-30T02:28:51.277791+00:00
Git commit: `f76e5490ab2a283403d441a1c0a746b05f86135c`

## Scope

Read-only inventory and hashing of relevant data, code, result, manuscript/reference, and experiment-output inputs. No model was rerun.

Files hashed: **147**

## Canonical CSV Inventory

| Path | Rows | Columns | Schema SHA-256 | ID/creator duplicate summary |
|---|---:|---:|---|---|
| `data/feats_stream_a.csv` | 1227 | 9 | `8bdd9bc3b94cf234…` | no obvious ID column |
| `data/feats_stream_b.csv` | 1227 | 29 | `2bbc5f61aeaae876…` | no obvious ID column |
| `data/feats_stream_c.csv` | 1227 | 23 | `64ce019dcc5854d3…` | no obvious ID column |
| `data/feats_train_a.csv` | 5819 | 9 | `8bdd9bc3b94cf234…` | no obvious ID column |
| `data/feats_train_b.csv` | 5819 | 29 | `2bbc5f61aeaae876…` | no obvious ID column |
| `data/feats_train_c.csv` | 5819 | 23 | `64ce019dcc5854d3…` | no obvious ID column |
| `data/stream_with_target.csv` | 1227 | 34 | `62a22a495f6ffff8…` | vid_id: 1227 unique/0 dup; user_name: 324 unique/903 dup |
| `data/streaming_data.csv` | 1227 | 31 | `5d87cd1a137c79aa…` | vid_id: 1227 unique/0 dup; user_name: 324 unique/903 dup |
| `data/train_with_target.csv` | 5819 | 34 | `62a22a495f6ffff8…` | vid_id: 5819 unique/0 dup; user_name: 356 unique/5463 dup |
| `data/training_data.csv` | 5819 | 31 | `5d87cd1a137c79aa…` | vid_id: 5819 unique/0 dup; user_name: 356 unique/5463 dup |
| `paper_upgrade/EXPERIMENT_REGISTRY.csv` | 4 | 16 | `a7d832bc26e7a76a…` | no obvious ID column |
| `viralscore_full/results/coldstart_creator_split_raw.csv` | 25 | 11 | `73d78da88a8439b6…` | no obvious ID column |
| `viralscore_full/results/coldstart_vs_original_comparison.csv` | 5 | 6 | `d590e0b427264326…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_agreement_scores.csv` | 2 | 6 | `05c97b4f43c09760…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_cluster_profile_k4.csv` | 4 | 11 | `1b490a5f973d786b…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_cluster_profile_k7.csv` | 7 | 11 | `1b490a5f973d786b…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_topic_breakdown_k4.csv` | 23 | 5 | `f22febf41b50e60a…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_topic_breakdown_k7.csv` | 38 | 5 | `f22febf41b50e60a…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_vs_ruleBased_crosstab_k4.csv` | 7 | 5 | `ae16da3ef6422757…` | no obvious ID column |
| `viralscore_full/results/hook_archetype_vs_ruleBased_crosstab_k7.csv` | 7 | 8 | `09322b805c166162…` | no obvious ID column |
| `viralscore_full/results/hooktype_best_per_topic.csv` | 6 | 6 | `cce36c5cadca7213…` | no obvious ID column |
| `viralscore_full/results/hooktype_best_per_topic_rerun.csv` | 6 | 6 | `cce36c5cadca7213…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_best_per_topic.csv` | 6 | 6 | `cce36c5cadca7213…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_kruskal_test.csv` | 5 | 4 | `64d7135bd13390ef…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_raw_assignments.csv` | 5819 | 4 | `4d4b23d78f39946d…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_top3_per_topic.csv` | 12 | 7 | `76657e1b2789f2cb…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_topic_counts.csv` | 6 | 8 | `f2dd7cce972ae241…` | no obvious ID column |
| `viralscore_full/results/hooktype_content_topic_mean_viralscore.csv` | 6 | 8 | `f2dd7cce972ae241…` | no obvious ID column |
| `viralscore_full/results/hooktype_creatordisjoint_best_per_topic.csv` | 6 | 6 | `cce36c5cadca7213…` | no obvious ID column |
| `viralscore_full/results/hooktype_creatordisjoint_kruskal_test.csv` | 5 | 4 | `64d7135bd13390ef…` | no obvious ID column |
| `viralscore_full/results/hooktype_creatordisjoint_topic_counts.csv` | 6 | 8 | `f2dd7cce972ae241…` | no obvious ID column |
| `viralscore_full/results/hooktype_creatordisjoint_topic_mean_viralscore.csv` | 6 | 8 | `f2dd7cce972ae241…` | no obvious ID column |
| `viralscore_full/results/hooktype_kruskal_test.csv` | 6 | 4 | `64d7135bd13390ef…` | no obvious ID column |
| `viralscore_full/results/hooktype_kruskal_test_rerun.csv` | 6 | 4 | `64d7135bd13390ef…` | no obvious ID column |
| `viralscore_full/results/hooktype_raw_assignments.csv` | 5756 | 5 | `3e318ccf70104538…` | no obvious ID column |
| `viralscore_full/results/hooktype_raw_assignments_rerun.csv` | 5756 | 5 | `3e318ccf70104538…` | no obvious ID column |
| `viralscore_full/results/hooktype_topic_counts.csv` | 6 | 5 | `ab838a2007369b16…` | no obvious ID column |
| `viralscore_full/results/hooktype_topic_counts_rerun.csv` | 6 | 5 | `ab838a2007369b16…` | no obvious ID column |
| `viralscore_full/results/hooktype_topic_mean_viralscore.csv` | 6 | 5 | `ab838a2007369b16…` | no obvious ID column |
| `viralscore_full/results/hooktype_topic_mean_viralscore_rerun.csv` | 6 | 5 | `ab838a2007369b16…` | no obvious ID column |
| `viralscore_full/results/model_comparison.csv` | 15 | 8 | `74d0dd4ff2d9b53a…` | no obvious ID column |
| `viralscore_full/results/model_comparison_creatordisjoint.csv` | 15 | 8 | `c44ee1f8c62ffdee…` | no obvious ID column |
| `viralscore_full/results/seed_sensitivity_full_raw.csv` | 75 | 9 | `b3e492188def8cee…` | no obvious ID column |
| `viralscore_full/results/seed_sensitivity_full_summary.csv` | 15 | 12 | `ca9cbd2bdeb934eb…` | no obvious ID column |
| `viralscore_full/results/seed_sensitivity_raw.csv` | 10 | 11 | `896f388a303d0c8b…` | no obvious ID column |
| `viralscore_full/results/seed_sensitivity_summary.csv` | 2 | 7 | `d9f46b6316585f3b…` | no obvious ID column |
| `viralscore_full/results/shap_feature_importance.csv` | 23 | 3 | `395287707363efc0…` | no obvious ID column |
| `viralscore_full/results/shap_feature_importance_creatordisjoint.csv` | 43 | 3 | `395287707363efc0…` | no obvious ID column |
| `viralscore_full/results/shap_feature_multiseed_avg.csv` | 43 | 3 | `20b855433d68aa91…` | no obvious ID column |
| `viralscore_full/results/shap_feature_multiseed_raw.csv` | 215 | 5 | `f02a9080fc7dc058…` | no obvious ID column |
| `viralscore_full/results/shap_feature_rank_stability.csv` | 43 | 5 | `4080ee9a5bdf9e88…` | no obvious ID column |
| `viralscore_full/results/shap_group_importance.csv` | 4 | 2 | `a1b71aa8eb8d3249…` | no obvious ID column |
| `viralscore_full/results/shap_group_importance_creatordisjoint.csv` | 5 | 2 | `a1b71aa8eb8d3249…` | no obvious ID column |
| `viralscore_full/results/shap_group_multiseed_raw.csv` | 25 | 3 | `2d4383b728cab2ed…` | no obvious ID column |
| `viralscore_full/results/shap_group_multiseed_summary.csv` | 5 | 5 | `93d27f226d78bb9f…` | no obvious ID column |
| `viralscore_full/results/topic_ablation.csv` | 3 | 7 | `8f372f38cf224600…` | no obvious ID column |
| `viralscore_full/results/topk_precision_raw.csv` | 75 | 6 | `72283d9846393568…` | no obvious ID column |
| `viralscore_full/results/topk_precision_summary.csv` | 15 | 6 | `712a9836cbff39d3…` | no obvious ID column |
| `viralscore_full/results/weight_sensitivity.csv` | 3 | 3 | `02cfdebd75b56a1b…` | no obvious ID column |
| `viralscore_full/results/weight_sensitivity_creatordisjoint.csv` | 6 | 4 | `68a8f6e373e5e053…` | no obvious ID column |

## Train/Stream Identifier Overlap

- `data/training_data.csv vs data/streaming_data.csv`: vid_id intersection **0**, creator intersection **322**.
- `data/train_with_target.csv vs data/stream_with_target.csv`: vid_id intersection **0**, creator intersection **322**.

## Set/Artifact Incompatibilities

- **Set C naming conflict:** viralscore_full/03_model_comparison.py and 02b_hook_features.py describe Set C as metadata+hook; 08_full_creator_disjoint_pipeline.py and 11b_seed_sensitivity_full.py use Set C as metadata+text+hook.
- **Feature matrix lineage:** data/feats_train_c.csv has 23 columns (9 metadata + 14 hook); it has no text SVD columns, while creator-disjoint source builds C by adding text to hook features.
- **Model-comparison generations:** model_comparison.csv and model_comparison_creatordisjoint.csv use different test column names and incompatible feature-set labels; they must not be pooled.
- **Raw table variants:** training_data.csv/streaming_data.csv omit targets, while train_with_target.csv/stream_with_target.csv add target/derived columns; encoding and missing-value differences require an authoritative lineage decision.
- **Dataset-size generation conflict:** The current retained creator-disjoint study uses 7,046 videos, while the rejected manuscript/review record refers to a 9,114-video analysis dataset. The 9,114-row source/manifest is not present in this repository, so exact reconstruction of that generation is impossible from local artifacts.

## Model-comparison Output Generations

- `viralscore_full/results/model_comparison.csv`: {'nonempty': 15, 'unique': 3, 'examples': ['SetB_metadata+text', 'SetC_metadata+hook', 'SetC_metadata+hook', 'SetB_metadata+text', 'SetB_metadata+text']}
- `viralscore_full/results/model_comparison_creatordisjoint.csv`: {'nonempty': 15, 'unique': 3, 'examples': ['SetC_metadata+text+hook', 'SetB_metadata+text', 'SetC_metadata+text+hook', 'SetC_metadata+text+hook', 'SetA_metadata']}

## Limitations and Freeze Decisions

- Hashes establish an artifact freeze but do not prove that a file was the artifact actually used to produce a manuscript table.
- PDFs/DOCX and binary figures are hashed; their embedded data are not re-extracted by this lightweight audit.
- No perceptual video/audio fingerprinting was performed because raw media or reliable fingerprints were not established.
- The conflicting Set C labels and model-comparison schemas require Codex to choose one authoritative generation before modeling.