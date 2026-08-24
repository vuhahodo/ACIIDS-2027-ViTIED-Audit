"""
Bước 2b: Trích đặc trưng từ Hook (5 giây đầu video)
Tạo Feature Set C = Feature Set A + đặc trưng hook (rule-based, đếm/tổng hợp qua 5 khoảng giây)

Chuẩn hóa schema: cột 'hook' chứa JSON không đồng nhất giữa các bản ghi (nhiều biến thể
đặt tên trường visual/audio). Lớp chuẩn hóa dưới đây ánh xạ mọi biến thể về một schema
thống nhất trước khi trích đặc trưng, tránh bỏ sót dữ liệu do KeyError.
"""
import pandas as pd
import numpy as np
import json
import re

# ---- Chuẩn hóa schema ----

AUDIO_KEY_MAP = {
    'has_music': 'music', 'music': 'music',
    'has_sfx': 'sfx', 'sfx': 'sfx',
    'has_ambient_sound': 'ambient', 'ambient': 'ambient',
    'has_action_sound': 'action_sound', 'action_sound': 'action_sound',
    'has_voice': 'voice',
}

def normalize_audio(audio):
    """Trả về dict chuẩn hóa {music,sfx,ambient,action_sound,voice} kiểu bool, mặc định False."""
    out = {'music': False, 'sfx': False, 'ambient': False, 'action_sound': False, 'voice': False}
    if not isinstance(audio, dict):
        return out
    for raw_key, norm_key in AUDIO_KEY_MAP.items():
        if raw_key in audio:
            val = audio[raw_key]
            if isinstance(val, bool):
                out[norm_key] = out[norm_key] or val
            elif isinstance(val, str):
                out[norm_key] = out[norm_key] or (val.strip().lower() not in ('', 'none', 'null'))
    return out

def normalize_visual(visual):
    """Trích các trường then chốt bất kể biến thể tên field."""
    if not isinstance(visual, dict):
        return {'has_camera_change': False, 'has_scene_change': False, 'shot_size': None}
    change_field = visual.get('change') or visual.get('change_from_previous_second')
    camera_field = visual.get('camera') or visual.get('camera_movement')
    shot_field = visual.get('shot_size') or visual.get('shot_type')
    has_scene_change = bool(change_field) and str(change_field).strip().lower() not in ('', 'none', 'null', 'không có thay đổi')
    has_camera_change = bool(camera_field) and str(camera_field).strip().lower() not in ('', 'tinh', 'static', 'none', 'null')
    return {
        'has_camera_change': has_camera_change,
        'has_scene_change': has_scene_change,
        'shot_size': str(shot_field).strip().lower() if shot_field else None,
    }

def parse_hook_json(raw):
    try:
        return json.loads(raw)
    except Exception:
        return None

def extract_hook_features(raw_json):
    """
    Trích 12 đặc trưng rule-based từ 5 khoảng giây (0-1 .. 4-5) của hook:
      - hook_has_speech, hook_has_onscreen_text, hook_has_music, hook_has_sfx,
        hook_has_ambient, hook_has_voice
      - hook_n_scene_changes, hook_n_camera_moves
      - hook_n_speech_segments, hook_n_text_segments
      - hook_speech_word_count, hook_text_char_count
    """
    default = {
        'hook_has_speech': 0, 'hook_has_onscreen_text': 0, 'hook_has_music': 0,
        'hook_has_sfx': 0, 'hook_has_ambient': 0, 'hook_has_voice': 0,
        'hook_n_scene_changes': 0, 'hook_n_camera_moves': 0,
        'hook_n_speech_segments': 0, 'hook_n_text_segments': 0,
        'hook_speech_word_count': 0, 'hook_text_char_count': 0,
    }
    data = parse_hook_json(raw_json)
    if not isinstance(data, dict) or len(data) == 0:
        return default

    feats = dict(default)
    for interval_key in ['0-1', '1-2', '2-3', '3-4', '4-5']:
        seg = data.get(interval_key)
        if not isinstance(seg, dict):
            continue

        audio = normalize_audio(seg.get('audio'))
        if audio['music']: feats['hook_has_music'] = 1
        if audio['sfx']: feats['hook_has_sfx'] = 1
        if audio['ambient']: feats['hook_has_ambient'] = 1
        if audio['voice']: feats['hook_has_voice'] = 1

        visual = normalize_visual(seg.get('visual'))
        if visual['has_scene_change']: feats['hook_n_scene_changes'] += 1
        if visual['has_camera_change']: feats['hook_n_camera_moves'] += 1

        speech = seg.get('speech')
        if isinstance(speech, dict) and speech.get('content'):
            content = str(speech['content']).strip()
            if content and content.lower() not in ('none', 'null'):
                feats['hook_has_speech'] = 1
                feats['hook_n_speech_segments'] += 1
                feats['hook_speech_word_count'] += len(content.split())

        ost = seg.get('on_screen_text')
        if isinstance(ost, list) and len(ost) > 0:
            feats['hook_has_onscreen_text'] = 1
            feats['hook_n_text_segments'] += len(ost)
            for item in ost:
                if isinstance(item, dict) and item.get('content'):
                    feats['hook_text_char_count'] += len(str(item['content']))

    return feats

def build_feature_set_c(df, feats_set_a):
    """Feature Set A + 12 đặc trưng hook."""
    hook_feats = df['hook'].apply(extract_hook_features)
    hook_df = pd.DataFrame(list(hook_feats), index=df.index)
    # đặc trưng phái sinh: mật độ thay đổi cảnh trong 5s, tỉ lệ có thoại
    hook_df['hook_scene_change_rate'] = hook_df['hook_n_scene_changes'] / 5.0
    hook_df['hook_avg_words_per_speech_seg'] = np.where(
        hook_df['hook_n_speech_segments'] > 0,
        hook_df['hook_speech_word_count'] / hook_df['hook_n_speech_segments'].replace(0, np.nan),
        0
    )
    return pd.concat([feats_set_a, hook_df], axis=1)

if __name__ == '__main__':
    train = pd.read_csv('/home/claude/viralscore/data/train_with_target.csv')
    stream = pd.read_csv('/home/claude/viralscore/data/stream_with_target.csv')
    feats_train_a = pd.read_csv('/home/claude/viralscore/data/feats_train_a.csv')
    feats_stream_a = pd.read_csv('/home/claude/viralscore/data/feats_stream_a.csv')

    feats_train_c = build_feature_set_c(train, feats_train_a)
    feats_stream_c = build_feature_set_c(stream, feats_stream_a)

    print("Feature Set C shape (train):", feats_train_c.shape)
    print("\nHook feature coverage (train, % non-zero/has-signal):")
    hook_cols = [c for c in feats_train_c.columns if c.startswith('hook_')]
    for c in hook_cols:
        nonzero_pct = (feats_train_c[c] != 0).mean() * 100
        print(f"  {c}: {nonzero_pct:.1f}% non-zero, mean={feats_train_c[c].mean():.3f}")

    feats_train_c.to_csv('/home/claude/viralscore/data/feats_train_c.csv', index=False)
    feats_stream_c.to_csv('/home/claude/viralscore/data/feats_stream_c.csv', index=False)
    print("\nSaved Feature Set C.")
