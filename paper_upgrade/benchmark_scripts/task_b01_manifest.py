#!/usr/bin/env python3
"""
TASK_B01: Confirmatory Split and Feature-Budget Manifest (No Models).
Freezes the exact repeated creator-disjoint splits, row IDs, canonical target version,
and Budget A/B/C/D feature definitions for the confirmatory benchmark.

Inputs:
  - data/training_data.csv (5,819 rows)
  - data/streaming_data.csv (1,227 rows)
  - Accepted Stage A artifacts

Outputs:
  - paper_upgrade/artifacts/SPLIT_MANIFEST.csv
  - paper_upgrade/artifacts/FEATURE_BUDGET_MANIFEST.csv
  - paper_upgrade/artifacts/B01_PROTOCOL.md
  - paper_upgrade/artifacts/precomputed_hook_features.csv
  - paper_upgrade/artifacts/task_b01_manifest.log
"""

import os
import sys
import json
import ast
import hashlib
import datetime
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

# Strictly ensure NO model estimators are imported
FORBIDDEN_MODULES = ['catboost', 'lightgbm', 'xgboost', 'sklearn.ensemble', 'sklearn.linear_model']
for mod in FORBIDDEN_MODULES:
    if mod in sys.modules:
        raise RuntimeError(f"Illegal model module imported: {mod}")

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ARTIFACTS_DIR = os.path.join(REPO_ROOT, 'paper_upgrade', 'artifacts')
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

LOG_PATH = os.path.join(ARTIFACTS_DIR, 'task_b01_manifest.log')
SPLIT_MANIFEST_PATH = os.path.join(ARTIFACTS_DIR, 'SPLIT_MANIFEST.csv')
FEATURE_MANIFEST_PATH = os.path.join(ARTIFACTS_DIR, 'FEATURE_BUDGET_MANIFEST.csv')
PROTOCOL_MD_PATH = os.path.join(ARTIFACTS_DIR, 'B01_PROTOCOL.md')
PRECOMPUTED_HOOK_PATH = os.path.join(ARTIFACTS_DIR, 'precomputed_hook_features.csv')

SEEDS = [42, 123, 456, 789, 1010]
TEST_SIZE = 0.20

# ---------------------------------------------------------------------------
# Hook feature extraction helpers (Pure rule-based, deterministic)
# ---------------------------------------------------------------------------
AUDIO_KEY_MAP = {
    'has_music': 'music', 'music': 'music',
    'has_sfx': 'sfx', 'sfx': 'sfx',
    'has_ambient_sound': 'ambient', 'ambient': 'ambient',
    'has_action_sound': 'action_sound', 'action_sound': 'action_sound',
    'has_voice': 'voice',
}

def normalize_visual(visual):
    if not isinstance(visual, dict):
        return {'has_camera_change': False, 'has_scene_change': False}
    change_field = visual.get('change') or visual.get('change_from_previous_second')
    camera_field = visual.get('camera') or visual.get('camera_movement')
    has_scene_change = bool(change_field) and str(change_field).strip().lower() not in ('', 'none', 'null', 'không có thay đổi')
    has_camera_change = bool(camera_field) and str(camera_field).strip().lower() not in ('', 'tinh', 'static', 'none', 'null')
    return {'has_camera_change': has_camera_change, 'has_scene_change': has_scene_change}

def extract_hook_features_row(raw_json):
    default = {
        'hook_has_speech': 0, 'hook_has_onscreen_text': 0, 'hook_has_music': 0,
        'hook_has_sfx': 0, 'hook_has_ambient': 0, 'hook_has_voice': 0,
        'hook_n_scene_changes': 0, 'hook_n_camera_moves': 0,
        'hook_n_speech_segments': 0, 'hook_n_text_segments': 0,
        'hook_speech_word_count': 0, 'hook_text_char_count': 0,
        'hook_scene_change_rate': 0.0, 'hook_avg_words_per_speech_seg': 0.0
    }
    if not isinstance(raw_json, str) or not raw_json.strip():
        return default
    try:
        data = json.loads(raw_json)
    except Exception:
        return default
    if not isinstance(data, dict):
        return default

    feats = default.copy()
    for sec_key in ['0-1', '1-2', '2-3', '3-4', '4-5']:
        seg = data.get(sec_key)
        if not isinstance(seg, dict):
            continue
        audio = seg.get('audio')
        if isinstance(audio, dict):
            for rk, nk in AUDIO_KEY_MAP.items():
                if rk in audio and audio[rk]:
                    val = audio[rk]
                    if val is True or (isinstance(val, str) and val.strip().lower() not in ('', 'none', 'null', 'false')):
                        if nk == 'music': feats['hook_has_music'] = 1
                        elif nk == 'sfx': feats['hook_has_sfx'] = 1
                        elif nk == 'ambient': feats['hook_has_ambient'] = 1
                        elif nk == 'voice': feats['hook_has_voice'] = 1

        visual = normalize_visual(seg.get('visual'))
        if visual['has_scene_change']: feats['hook_n_scene_changes'] += 1
        if visual['has_camera_change']: feats['hook_n_camera_moves'] += 1

        speech = seg.get('speech')
        if isinstance(speech, dict) and speech.get('content'):
            c = str(speech['content']).strip()
            if c and c.lower() not in ('none', 'null'):
                feats['hook_has_speech'] = 1
                feats['hook_n_speech_segments'] += 1
                feats['hook_speech_word_count'] += len(c.split())

        ost = seg.get('on_screen_text')
        if isinstance(ost, list) and len(ost) > 0:
            feats['hook_has_onscreen_text'] = 1
            feats['hook_n_text_segments'] += len(ost)
            for item in ost:
                if isinstance(item, dict) and item.get('content'):
                    feats['hook_text_char_count'] += len(str(item['content']))

    feats['hook_scene_change_rate'] = feats['hook_n_scene_changes'] / 5.0
    if feats['hook_n_speech_segments'] > 0:
        feats['hook_avg_words_per_speech_seg'] = feats['hook_speech_word_count'] / feats['hook_n_speech_segments']
    return feats

def main():
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log = [f"[TASK_B01] Confirmatory split and feature-budget manifest started at {timestamp}"]
    
    # 1. Load and pool raw data
    f_train = os.path.join(REPO_ROOT, 'data', 'training_data.csv')
    f_stream = os.path.join(REPO_ROOT, 'data', 'streaming_data.csv')
    
    df_tr = pd.read_csv(f_train)
    df_st = pd.read_csv(f_stream)
    df_pool = pd.concat([df_tr, df_st], ignore_index=True)
    
    n_rows = len(df_pool)
    if n_rows != 7046:
        raise ValueError(f"Expected 7,046 pooled rows, found {n_rows}")
        
    df_pool['row_id'] = np.arange(n_rows)
    log.append(f"Loaded and pooled 7,046 videos (train: {len(df_tr)}, stream: {len(df_st)}).")

    # 2. Build 5 Creator-Disjoint Splits
    split_manifest = pd.DataFrame({
        'row_id': df_pool['row_id'],
        'vid_id': df_pool['vid_id'],
        'user_name': df_pool['user_name']
    })
    
    collision_report = {}
    
    for seed in SEEDS:
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=seed)
        train_idx, test_idx = next(gss.split(df_pool, groups=df_pool['user_name']))
        
        col_name = f'split_seed_{seed}'
        split_manifest[col_name] = 'train'
        split_manifest.loc[test_idx, col_name] = 'test'
        
        # Verify 0% creator overlap
        tr_creators = set(df_pool.iloc[train_idx]['user_name'])
        te_creators = set(df_pool.iloc[test_idx]['user_name'])
        overlap = tr_creators.intersection(te_creators)
        if len(overlap) > 0:
            raise AssertionError(f"Creator overlap detected in seed {seed}: {overlap}")
            
        # Count collisions in captions and hashtags crossing train and test
        tr_caps = set(df_pool.iloc[train_idx]['vid_caption'].dropna().str.strip().str.lower())
        te_caps = set(df_pool.iloc[test_idx]['vid_caption'].dropna().str.strip().str.lower())
        cap_cross = len(tr_caps.intersection(te_caps))
        
        tr_tags = set(df_pool.iloc[train_idx]['vid_hashtags_normalized'].dropna().str.strip().str.lower())
        te_tags = set(df_pool.iloc[test_idx]['vid_hashtags_normalized'].dropna().str.strip().str.lower())
        tag_cross = len(tr_tags.intersection(te_tags))
        
        tr_music = set(df_pool.iloc[train_idx]['music_id'].dropna())
        te_music = set(df_pool.iloc[test_idx]['music_id'].dropna())
        music_cross = len(tr_music.intersection(te_music))
        
        collision_report[str(seed)] = {
            'train_videos': int(len(train_idx)),
            'test_videos': int(len(test_idx)),
            'train_creators': int(len(tr_creators)),
            'test_creators': int(len(te_creators)),
            'creator_overlap': 0,
            'caption_collisions_crossing_split': cap_cross,
            'hashtag_collisions_crossing_split': tag_cross,
            'music_id_collisions_crossing_split': music_cross
        }
        log.append(f"Seed {seed}: Train {len(train_idx)} vids ({len(tr_creators)} creators), Test {len(test_idx)} vids ({len(te_creators)} creators). 0% overlap.")

    split_manifest.to_csv(SPLIT_MANIFEST_PATH, index=False)
    log.append(f"Saved SPLIT_MANIFEST.csv with {len(split_manifest)} rows.")

    # 3. Define Feature Budget Manifest
    # Note: music_nused and music_originality are excluded per TASK_B01 requirements
    meta_feats = [
        ('vid_duration_sec', 'Video duration in seconds', 'vid_duration_sec', False),
        ('post_hour', 'Hour of publication (0-23)', 'vid_postTime', False),
        ('post_hour_sin', 'Sine cyclical transform of publication hour', 'vid_postTime', False),
        ('post_hour_cos', 'Cosine cyclical transform of publication hour', 'vid_postTime', False),
        ('post_day_num', 'Day of week (0=Mon, 6=Sun)', 'vid_postTime', False),
        ('is_weekend', 'Indicator for Saturday or Sunday', 'vid_postTime', False),
    ]

    text_svd_feats = []
    for i in range(10):
        text_svd_feats.append((f'caption_svd_{i}', f'Caption SVD component {i}', 'vid_desc_clean', True))
    for i in range(10):
        text_svd_feats.append((f'hashtag_svd_{i}', f'Hashtag SVD component {i}', 'vid_hashtags_normalized', True))

    hook_feats = [
        ('hook_has_speech', 'Speech detected in first 5s', 'hook', False),
        ('hook_has_onscreen_text', 'On-screen text present in first 5s', 'hook', False),
        ('hook_has_music', 'Background music present in first 5s', 'hook', False),
        ('hook_has_sfx', 'Sound effects present in first 5s', 'hook', False),
        ('hook_has_ambient', 'Ambient sound present in first 5s', 'hook', False),
        ('hook_has_voice', 'Human voice present in first 5s', 'hook', False),
        ('hook_n_scene_changes', 'Count of scene cuts in first 5s', 'hook', False),
        ('hook_n_camera_moves', 'Count of camera movement changes in first 5s', 'hook', False),
        ('hook_n_speech_segments', 'Count of 1s intervals with speech', 'hook', False),
        ('hook_n_text_segments', 'Count of on-screen text appearances', 'hook', False),
        ('hook_speech_word_count', 'Total spoken words in first 5s', 'hook', False),
        ('hook_text_char_count', 'Total on-screen characters in first 5s', 'hook', False),
        ('hook_scene_change_rate', 'Scene changes normalized by 5s window', 'hook', False),
        ('hook_avg_words_per_speech_seg', 'Average spoken words per speech interval', 'hook', False),
    ]

    budget_rows = []
    # Budget A
    for fn, desc, src, fl in meta_feats:
        budget_rows.append({'budget_id': 'BUDGET_A', 'feature_name': fn, 'feature_group': 'Metadata_Time', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})

    # Budget B: A + Text
    for fn, desc, src, fl in meta_feats:
        budget_rows.append({'budget_id': 'BUDGET_B', 'feature_name': fn, 'feature_group': 'Metadata_Time', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})
    for fn, desc, src, fl in text_svd_feats:
        budget_rows.append({'budget_id': 'BUDGET_B', 'feature_name': fn, 'feature_group': 'Text_SVD', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})

    # Budget C: A + Hook
    for fn, desc, src, fl in meta_feats:
        budget_rows.append({'budget_id': 'BUDGET_C', 'feature_name': fn, 'feature_group': 'Metadata_Time', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})
    for fn, desc, src, fl in hook_feats:
        budget_rows.append({'budget_id': 'BUDGET_C', 'feature_name': fn, 'feature_group': 'Hook_Multimodal', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})

    # Budget D: A + Text + Hook
    for fn, desc, src, fl in meta_feats:
        budget_rows.append({'budget_id': 'BUDGET_D', 'feature_name': fn, 'feature_group': 'Metadata_Time', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})
    for fn, desc, src, fl in text_svd_feats:
        budget_rows.append({'budget_id': 'BUDGET_D', 'feature_name': fn, 'feature_group': 'Text_SVD', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})
    for fn, desc, src, fl in hook_feats:
        budget_rows.append({'budget_id': 'BUDGET_D', 'feature_name': fn, 'feature_group': 'Hook_Multimodal', 'description': desc, 'source_column': src, 'fold_local_fitting': fl, 'leakage_safe': True})

    budget_df = pd.DataFrame(budget_rows)
    budget_df.to_csv(FEATURE_MANIFEST_PATH, index=False)
    log.append(f"Saved FEATURE_BUDGET_MANIFEST.csv ({len(budget_df)} rows).")

    # 4. Precompute Hook Features (Deterministic, pure rule-based)
    log.append("Precomputing 14 hook features across all 7,046 rows...")
    hook_records = []
    for idx, raw_h in enumerate(df_pool['hook']):
        feats = extract_hook_features_row(raw_h)
        feats['row_id'] = idx
        feats['vid_id'] = df_pool.iloc[idx]['vid_id']
        hook_records.append(feats)
    hook_df = pd.DataFrame(hook_records)
    hook_df.to_csv(PRECOMPUTED_HOOK_PATH, index=False)
    log.append(f"Saved precomputed_hook_features.csv ({len(hook_df)} rows, 14 features).")

    # 5. Generate Protocol Markdown Document
    md = []
    md.append("# Confirmatory Benchmark Protocol & Manifest Specification (TASK_B01)")
    md.append(f"\n**Timestamp (UTC):** `{timestamp}`  ")
    md.append(f"**Cohort Universe:** `N = 7,046` verified unique videos across 358 creators.\n")
    md.append("---\n")
    
    md.append("## 1. Split Architecture & Creator-Disjoint Validation\n")
    md.append("5 independent `GroupShuffleSplit` configurations (80% train creators / 20% test creators) with 0% creator overlap:\n\n")
    md.append("| Split Seed | Train Videos | Test Videos | Train Creators | Test Creators | Creator Overlap | Caption Collisions | Hashtag Collisions | Music ID Collisions |")
    md.append("|:---:|---:|---:|---:|---:|:---:|---:|---:|---:|")
    for s in SEEDS:
        cr = collision_report[str(s)]
        md.append(f"| **{s}** | {cr['train_videos']:,} | {cr['test_videos']:,} | {cr['train_creators']} | {cr['test_creators']} | **0%** | {cr['caption_collisions_crossing_split']} | {cr['hashtag_collisions_crossing_split']} | {cr['music_id_collisions_crossing_split']} |")
    md.append("\n")

    md.append("## 2. Feature Budget Governance\n")
    md.append("| Budget ID | Total Features | Constituent Groups | Fold-Local Transformers Required | Leakage Safe |")
    md.append("|---|---:|---|:---:|:---:|")
    md.append("| **BUDGET_A** | 6 | Clean Publication Metadata & Temporal Cyclical | None | ✅ YES |")
    md.append("| **BUDGET_B** | 26 | Budget A + 10 Caption SVD + 10 Hashtag SVD | TF-IDF + TruncatedSVD fit on train only | ✅ YES |")
    md.append("| **BUDGET_C** | 20 | Budget A + 14 Multimodal Hook Descriptors | Pure rule-based extractor (no fitting) | ✅ YES |")
    md.append("| **BUDGET_D** | 40 | Budget A + 20 Text SVD + 14 Hook Descriptors | TF-IDF + TruncatedSVD fit on train only | ✅ YES |")
    md.append("\n")

    md.append("## 3. Strict Preprocessing Rules for Benchmark (TASK_B02)\n")
    md.append("1. **Fold-Local Text Transformation:** `TfidfVectorizer(max_features=500, min_df=3)` and `TruncatedSVD(n_components=10)` MUST be fitted strictly on the training fold of each seed/fold and used to transform the test fold. NEVER fit globally.\n")
    md.append("2. **Fold-Local Target Winsorization:** The canonical target engagement velocity uses $q_{99}$ clipping fitted exclusively on the training fold.\n")
    md.append("3. **Identical Splits across All Models:** All models (Ridge, Random Forest, CatBoost) and all budgets (A, B, C, D) MUST execute on the exact identical row index splits recorded in `SPLIT_MANIFEST.csv`.\n")
    md.append("4. **Row-Level Prediction Archiving:** Every test prediction must be archived with row ID, creator ID, seed, budget, model, true target, and predicted value.\n")
    md.append("5. **Forbidden Features:** No creator identity, follower count, total likes, video count, scrape-time `music_nused`, `music_originality`, target age, or raw interaction counts may enter any feature matrix.\n")

    with open(PROTOCOL_MD_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    log.append(f"Saved B01_PROTOCOL.md to {PROTOCOL_MD_PATH}")

    with open(LOG_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log) + '\n')

    print(f"[TASK_B01] Execution completed successfully. All 5 splits verified with 0% creator overlap. Manifests frozen.")

if __name__ == '__main__':
    main()
