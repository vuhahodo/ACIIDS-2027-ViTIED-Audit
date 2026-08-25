"""
Buoc 8: Xay dung lai TOAN BO ket qua chinh (Bang 2 model comparison, Bang 3 SHAP,
Bang 4/5 hook-type theo nganh) tren MOT tap train/test chinh MOI, phan tach TRIET DE
theo creator (0% overlap), thay cho tap train/test goc (99,4% overlap creator).

Phuong phap:
  1. Gop train+stream goc lai thanh 1 pool du lieu duy nhat.
  2. Chia lai theo CREATOR (khong phai video): 80% creator -> train moi, 20% -> test
     moi (GroupShuffleSplit, seed=42), dam bao ZERO creator trung giua 2 phia.
  3. Target Viral Score duoc tinh lai tu dau: share-median va winsor q99 duoc fit
     TREN TAP TRAIN MOI (khong dung lai gia tri fit tren tap train goc).
  4. Feature Set A/B/C duoc xay dung lai tren tap train/test moi (Set A = metadata,
     Set B = metadata + TF-IDF/SVD text, Set C = metadata + text + hook; TF-IDF/SVD
     fit tren train moi, transform sang test moi; refit lai trong tung fold GroupKFold
     khi tinh CV, giong dung phuong phap luan cua 03_model_comparison.py).
  5. 15 cau hinh (5 model x 3 bo dac trung) duoc danh gia bang GroupKFold CV (5 fold,
     nhom theo creator, chi trong noi bo train moi) + danh gia tren test moi.
  6. SHAP theo nhom duoc tinh lai cho CatBoost + Set C tren tap train/test moi.
  7. Phan tich hook-type theo nganh (nhu 07_hooktype_content_taxonomy.py) duoc chay
     lai tren tap TRAIN MOI (creator-disjoint) thay vi training_data.csv goc.

Day la thay the HOAN TOAN cho tap train/test chinh dung trong bai bao - khong con
99,4% creator chong lap nhu truoc.
"""
import sys
import pandas as pd
import numpy as np
import json
import ast
import re
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from scipy.stats import spearmanr, pearsonr, kruskal
from sklearn.metrics import mean_absolute_error, r2_score

import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostRegressor
import shap

RANDOM_STATE = 42
N_SPLITS_CV = 5
TEST_CREATOR_FRAC = 0.2
MIN_SAMPLES = 30

DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'

WEIGHTS = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}
WINSOR_PCTL = 99.0


# ---------------------------------------------------------------------------
# Target construction
# ---------------------------------------------------------------------------

def build_viral_score(df):
    df = df.copy()
    for c in ['vid_nview', 'vid_nlike', 'vid_nshare', 'vid_nsave', 'vid_ncomment', 'vid_existtime_hrs']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df['vid_nsave'] = df['vid_nsave'].fillna(0)
    df['vid_ncomment'] = df['vid_ncomment'].fillna(0)
    return df


def finalize_viral_score(df, share_impute_value, winsor_cap=None, fit_winsor=False, weights=None):
    """Viral Score = ln(1 + min(weighted_sum, q99)/max(existtime_hrs,1)), weighted_sum
    = w_v*view + w_l*like + w_c*comment + w_s*share + w_sv*save, q99 fit tren tap train."""
    if weights is None:
        weights = WEIGHTS
    df = df.copy()
    df['vid_nshare'] = df['vid_nshare'].fillna(share_impute_value)
    weighted = (
        weights['view'] * df['vid_nview'] + weights['like'] * df['vid_nlike'] +
        weights['comment'] * df['vid_ncomment'] + weights['share'] * df['vid_nshare'] +
        weights['save'] * df['vid_nsave']
    )
    if fit_winsor:
        winsor_cap = np.percentile(weighted.dropna(), WINSOR_PCTL)
    weighted = weighted.clip(upper=winsor_cap)
    exposure = df['vid_existtime_hrs'].clip(lower=1.0)
    df['viral_score'] = np.log1p(weighted / exposure)
    return df, winsor_cap


def first_topic(x):
    try:
        val = ast.literal_eval(x)
        if isinstance(val, list) and len(val) > 0:
            return val[0].lower()
    except Exception:
        pass
    return 'unknown'


# ---------------------------------------------------------------------------
# Feature Set A
# ---------------------------------------------------------------------------

def build_feature_set_a(df):
    df = df.copy()
    feats = pd.DataFrame(index=df.index)
    feats['vid_duration_sec'] = pd.to_numeric(df['vid_duration_sec'], errors='coerce')
    feats['music_nused'] = pd.to_numeric(df['music_nused'], errors='coerce')
    feats['log_music_nused'] = np.log1p(feats['music_nused'])
    feats['music_originality'] = df['music_originality'].map({True: 1, False: 0, 'True': 1, 'False': 0}).fillna(0)
    feats['post_hour'] = pd.to_numeric(df['post_hour'], errors='coerce')
    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    feats['post_day_num'] = df['post_day'].map(day_map)
    feats['is_weekend'] = feats['post_day_num'].isin([5, 6]).astype(int)
    feats['post_hour_sin'] = np.sin(2 * np.pi * feats['post_hour'] / 24)
    feats['post_hour_cos'] = np.cos(2 * np.pi * feats['post_hour'] / 24)
    return feats


# ---------------------------------------------------------------------------
# Feature Set B (TF-IDF/SVD)
# ---------------------------------------------------------------------------

def _fit_transform_text_svd(text_train, text_test, index_train, index_test,
                             prefix, n_components, max_features=500, min_df=3):
    """Fit TF-IDF + TruncatedSVD on a single text channel (train only), transform test."""
    tfidf = TfidfVectorizer(max_features=max_features, min_df=min_df, token_pattern=r"[^\s,']+")
    tfidf_train = tfidf.fit_transform(text_train)
    tfidf_test = tfidf.transform(text_test)

    n_comp = min(n_components, tfidf_train.shape[1] - 1, tfidf_train.shape[0] - 1)
    svd = TruncatedSVD(n_components=n_comp, random_state=RANDOM_STATE)
    svd_train = svd.fit_transform(tfidf_train)
    svd_test = svd.transform(tfidf_test)

    cols = [f'{prefix}_svd_{i}' for i in range(n_comp)]
    train_df = pd.DataFrame(svd_train, columns=cols, index=index_train)
    test_df = pd.DataFrame(svd_test, columns=cols, index=index_test)
    return train_df, test_df


def build_feature_set_b(df_train, df_test, feats_train_a, feats_test_a, n_components=10):
    """Set A + TF-IDF/SVD text signals from caption and hashtags, fit as two SEPARATE
    channels (caption_svd_*, hashtag_svd_*) instead of one concatenated channel, so
    their predictive contribution can be distinguished. n_components is per channel
    (default 10+10=20, same total dimensionality as the previous single-channel version)."""
    caption_train = df_train['vid_desc_clean'].fillna('')
    caption_test = df_test['vid_desc_clean'].fillna('')
    hashtag_train = df_train['vid_hashtags_normalized'].fillna('')
    hashtag_test = df_test['vid_hashtags_normalized'].fillna('')

    caption_train_df, caption_test_df = _fit_transform_text_svd(
        caption_train, caption_test, feats_train_a.index, feats_test_a.index,
        prefix='caption', n_components=n_components
    )
    hashtag_train_df, hashtag_test_df = _fit_transform_text_svd(
        hashtag_train, hashtag_test, feats_train_a.index, feats_test_a.index,
        prefix='hashtag', n_components=n_components
    )

    feats_train_b = pd.concat([feats_train_a, caption_train_df, hashtag_train_df], axis=1)
    feats_test_b = pd.concat([feats_test_a, caption_test_df, hashtag_test_df], axis=1)
    return feats_train_b, feats_test_b


# ---------------------------------------------------------------------------
# Hook rule-based features (dung trong Feature Set C)
# ---------------------------------------------------------------------------

AUDIO_KEY_MAP = {
    'has_music': 'music', 'music': 'music',
    'has_sfx': 'sfx', 'sfx': 'sfx',
    'has_ambient_sound': 'ambient', 'ambient': 'ambient',
    'has_action_sound': 'action_sound', 'action_sound': 'action_sound',
    'has_voice': 'voice',
}


def normalize_audio(audio):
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
    if not isinstance(visual, dict):
        return {'has_camera_change': False, 'has_scene_change': False}
    change_field = visual.get('change') or visual.get('change_from_previous_second')
    camera_field = visual.get('camera') or visual.get('camera_movement')
    has_scene_change = bool(change_field) and str(change_field).strip().lower() not in ('', 'none', 'null', 'không có thay đổi')
    has_camera_change = bool(camera_field) and str(camera_field).strip().lower() not in ('', 'tinh', 'static', 'none', 'null')
    return {'has_camera_change': has_camera_change, 'has_scene_change': has_scene_change}


def parse_hook_json(raw):
    try:
        return json.loads(raw)
    except Exception:
        return None


def extract_hook_features(raw_json):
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


def build_hook_features(df, feats_set_a):
    hook_feats = df['hook'].apply(extract_hook_features)
    hook_df = pd.DataFrame(list(hook_feats), index=df.index)
    hook_df['hook_scene_change_rate'] = hook_df['hook_n_scene_changes'] / 5.0
    hook_df['hook_avg_words_per_speech_seg'] = np.where(
        hook_df['hook_n_speech_segments'] > 0,
        hook_df['hook_speech_word_count'] / hook_df['hook_n_speech_segments'].replace(0, np.nan),
        0
    )
    return pd.concat([feats_set_a, hook_df], axis=1)


def build_feature_set_c(df_train, df_test, feats_train_a, feats_test_a):
    """Bo C = Bo B hop dac trung hook: metadata + caption/hashtag SVD (Bo B) + 14 dac trung
    hook, khong lap lai 9 cot metadata chung. Tra loi cau hoi lieu van ban va hook co
    bo sung thong tin cho nhau hay khong, thay vi chi canh tranh."""
    feats_train_b, feats_test_b = build_feature_set_b(df_train, df_test, feats_train_a, feats_test_a)
    feats_train_hook = build_hook_features(df_train, feats_train_a)
    feats_test_hook = build_hook_features(df_test, feats_test_a)
    hook_cols = [c for c in feats_train_hook.columns if c.startswith('hook_')]
    feats_train_c = pd.concat([feats_train_b, feats_train_hook[hook_cols]], axis=1)
    feats_test_c = pd.concat([feats_test_b, feats_test_hook[hook_cols]], axis=1)
    return feats_train_c, feats_test_c


# ---------------------------------------------------------------------------
# Hook-type content taxonomy (giong 07_hooktype_content_taxonomy.py)
# ---------------------------------------------------------------------------

def strip_accents(s):
    s = s.lower()
    repl = {
        'à': 'a', 'á': 'a', 'ạ': 'a', 'ả': 'a', 'ã': 'a', 'â': 'a', 'ầ': 'a', 'ấ': 'a', 'ậ': 'a', 'ẩ': 'a', 'ẫ': 'a',
        'ă': 'a', 'ằ': 'a', 'ắ': 'a', 'ặ': 'a', 'ẳ': 'a', 'ẵ': 'a',
        'è': 'e', 'é': 'e', 'ẹ': 'e', 'ẻ': 'e', 'ẽ': 'e', 'ê': 'e', 'ề': 'e', 'ế': 'e', 'ệ': 'e', 'ể': 'e', 'ễ': 'e',
        'ì': 'i', 'í': 'i', 'ị': 'i', 'ỉ': 'i', 'ĩ': 'i',
        'ò': 'o', 'ó': 'o', 'ọ': 'o', 'ỏ': 'o', 'õ': 'o', 'ô': 'o', 'ồ': 'o', 'ố': 'o', 'ộ': 'o', 'ổ': 'o', 'ỗ': 'o',
        'ơ': 'o', 'ờ': 'o', 'ớ': 'o', 'ợ': 'o', 'ở': 'o', 'ỡ': 'o',
        'ù': 'u', 'ú': 'u', 'ụ': 'u', 'ủ': 'u', 'ũ': 'u', 'ư': 'u', 'ừ': 'u', 'ứ': 'u', 'ự': 'u', 'ử': 'u', 'ữ': 'u',
        'ỳ': 'y', 'ý': 'y', 'ỵ': 'y', 'ỷ': 'y', 'ỹ': 'y',
        'đ': 'd',
    }
    return ''.join(repl.get(ch, ch) for ch in s)


URGENCY_KW = ['co han', 'so luong co han', 'ngay bay gio', 'dung bo lo', 'nhanh tay', 'sap het',
              'chi con', 'gap lam', 'khan cap', 'truoc khi qua muon', 'con vai', 'sale soc',
              'flash sale', 'ket thuc hom nay', 'han cuoi', 'cuoi cung', 'chi trong hom nay',
              'con it suat', 'het han', 'nhanh len']
CTA_KW = ['dung luot', 'dung cuon', 'xem ngay', 'xem tiep di', 'theo doi ngay', 'theo doi minh',
          'follow minh', 'dang ky kenh', 'subscribe', 'binh luan xuong', 'comment xuong',
          'de lai binh luan', 'luu lai video', 'save video nay', 'chia se ngay', 'share bai nay',
          'mua ngay', 'dat hang ngay', 'click vao link', 'nhan vao', 'inbox ngay', 'like neu',
          'tag ban be', 'gui cho ban']
CURIOSITY_KW = ['ban co biet', 'ban co tin', 'tai sao', 'vi sao', 'dieu gi se xay ra',
                'bi mat', 'khong ai noi cho ban', 'su that la', 'it ai biet', 'chuyen gi da xay ra',
                'ket qua se khien', 'ban se khong tin', 'cach de', 'meo de', 'bi quyet', 'ly do',
                'lieu rang', 'thu xem dieu gi']
SOCIAL_PROOF_KW = ['moi nguoi deu', 'ai cung', 'trieu nguoi', 'hang nghin nguoi', 'hang trieu luot',
                    'duoc yeu thich', 'dang la trend', 'dang hot', 'viral khap', 'ca mang xa hoi',
                    'review tu khach hang', 'khach hang noi', 'ai cung dung', 'ban chay nhat']
EMOTIONAL_KW = ['dung bao gio', 'sai lam', 'nguy hiem', 'canh bao', 'kinh khung', 'soc', 'khong the tin',
                'dang so', 'te nhat', 'toi te nhat', 'hoi han', 'xau ho', 'tuyet voi nhat', 'hanh phuc',
                'cam dong', 'bat khoc', 'phan no', 'sung suong', 'hoang so']
VISUAL_GAZE_KW = ['nhin thang', 'nhin vao camera', 'nhin ve phia camera', 'anh mat', 'giao tiep bang mat',
                   'nhin nguoi xem', 'huong mat ve']


def contains_any(text_nodiac, kw_list):
    return any(kw in text_nodiac for kw in kw_list)


def extract_hook_text_and_visual(raw_json):
    try:
        data = json.loads(raw_json)
    except Exception:
        return '', '', None
    if not isinstance(data, dict) or len(data) == 0:
        return '', '', None
    speech_parts, text_parts, visual_desc_parts, shot_sizes = [], [], [], []
    for interval_key in ['0-1', '1-2', '2-3', '3-4', '4-5']:
        seg = data.get(interval_key)
        if not isinstance(seg, dict):
            continue
        speech = seg.get('speech')
        if isinstance(speech, dict) and speech.get('content'):
            c = str(speech['content']).strip()
            if c and c.lower() not in ('none', 'null'):
                speech_parts.append(c)
        ost = seg.get('on_screen_text')
        if isinstance(ost, list):
            for item in ost:
                if isinstance(item, dict) and item.get('content'):
                    text_parts.append(str(item['content']))
        visual = seg.get('visual')
        if isinstance(visual, dict):
            if visual.get('description'):
                visual_desc_parts.append(str(visual['description']))
            ss = visual.get('shot_size')
            if ss:
                s = str(ss).lower().strip()
                if 'close' in s or s.startswith('close'):
                    shot_sizes.append('close')
                elif 'medium' in s or s == 'trung':
                    shot_sizes.append('medium')
                elif 'wide' in s:
                    shot_sizes.append('wide')
    dominant_shot = pd.Series(shot_sizes).mode().iloc[0] if shot_sizes else None
    return ' '.join(speech_parts + text_parts), ' '.join(visual_desc_parts), dominant_shot


def classify_hook_type_content(text_raw, visual_desc_raw, dominant_shot):
    text = strip_accents(text_raw)
    visual_desc = strip_accents(visual_desc_raw)
    if contains_any(text, URGENCY_KW):
        return 'Urgency Hook'
    if contains_any(text, CTA_KW):
        return 'CTA Hook'
    if contains_any(text, CURIOSITY_KW) or '?' in text_raw:
        return 'Curiosity Hook'
    if contains_any(text, SOCIAL_PROOF_KW):
        return 'Social Proof Hook'
    if contains_any(text, EMOTIONAL_KW):
        return 'Emotional Hook'
    if contains_any(visual_desc, VISUAL_GAZE_KW) and dominant_shot in ('close', 'medium'):
        return 'Visual Salience Hook'
    return 'Informational Hook'


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

def make_catboost():
    return CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                              random_state=RANDOM_STATE, verbose=False)


MODEL_FNS = {
    'LinearRegression': lambda: LinearRegression(),
    'RandomForest': lambda: RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                                    random_state=RANDOM_STATE, n_jobs=-1),
    'XGBoost': lambda: xgb.XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                         random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
    'LightGBM': lambda: lgb.LGBMRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                           random_state=RANDOM_STATE, verbosity=-1),
    'CatBoost': make_catboost,
}


def groupkfold_cv_generic(model_fn, X, y, groups, n_splits=N_SPLITS_CV):
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(X, y, groups):
        imputer = SimpleImputer(strategy='median')
        X_tr = imputer.fit_transform(X.iloc[tr_idx])
        X_val = imputer.transform(X.iloc[val_idx])
        model = model_fn()
        model.fit(X_tr, y.iloc[tr_idx])
        pred = model.predict(X_val)
        rho, _ = spearmanr(y.iloc[val_idx], pred)
        scores.append(rho)
    return np.mean(scores)


def groupkfold_cv_setB(model_fn, train_raw, feats_train_a, y, groups, n_splits=N_SPLITS_CV):
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(feats_train_a, y, groups):
        df_fold_train = train_raw.iloc[tr_idx].reset_index(drop=True)
        df_fold_val = train_raw.iloc[val_idx].reset_index(drop=True)
        feats_fold_train_a = feats_train_a.iloc[tr_idx].reset_index(drop=True)
        feats_fold_val_a = feats_train_a.iloc[val_idx].reset_index(drop=True)
        feats_fold_train_b, feats_fold_val_b = build_feature_set_b(
            df_fold_train, df_fold_val, feats_fold_train_a, feats_fold_val_a
        )
        imputer = SimpleImputer(strategy='median')
        X_tr = imputer.fit_transform(feats_fold_train_b)
        X_val = imputer.transform(feats_fold_val_b)
        model = model_fn()
        model.fit(X_tr, y.iloc[tr_idx])
        pred = model.predict(X_val)
        rho, _ = spearmanr(y.iloc[val_idx], pred)
        scores.append(rho)
    return np.mean(scores)


def groupkfold_cv_setC(model_fn, train_raw, feats_train_a, y, groups, n_splits=N_SPLITS_CV):
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(feats_train_a, y, groups):
        df_fold_train = train_raw.iloc[tr_idx].reset_index(drop=True)
        df_fold_val = train_raw.iloc[val_idx].reset_index(drop=True)
        feats_fold_train_a = feats_train_a.iloc[tr_idx].reset_index(drop=True)
        feats_fold_val_a = feats_train_a.iloc[val_idx].reset_index(drop=True)
        feats_fold_train_c, feats_fold_val_c = build_feature_set_c(
            df_fold_train, df_fold_val, feats_fold_train_a, feats_fold_val_a
        )
        imputer = SimpleImputer(strategy='median')
        X_tr = imputer.fit_transform(feats_fold_train_c)
        X_val = imputer.transform(feats_fold_val_c)
        model = model_fn()
        model.fit(X_tr, y.iloc[tr_idx])
        pred = model.predict(X_val)
        rho, _ = spearmanr(y.iloc[val_idx], pred)
        scores.append(rho)
    return np.mean(scores)


def evaluate_test(model_fn, X_train, y_train, X_test, y_test):
    imputer = SimpleImputer(strategy='median')
    X_train_imp = imputer.fit_transform(X_train)
    X_test_imp = imputer.transform(X_test)
    model = model_fn()
    model.fit(X_train_imp, y_train)
    pred = model.predict(X_test_imp)
    rho, _ = spearmanr(y_test, pred)
    r, _ = pearsonr(y_test, pred)
    mae = mean_absolute_error(y_test, pred)
    r2 = r2_score(y_test, pred)
    return rho, r, mae, r2


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    print(f"[data] Pool hop nhat: {len(full_raw)} video, {full_raw['user_name'].nunique()} creator duy nhat")

    creators_full = full_raw['user_name'].values
    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))

    new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
    new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)
    overlap = set(new_train_raw['user_name']) & set(new_test_raw['user_name'])
    assert len(overlap) == 0, "Loi: van con creator trung giua train/test moi!"
    print(f"[split] Train moi: {len(new_train_raw)} video, {new_train_raw['user_name'].nunique()} creator")
    print(f"[split] Test moi: {len(new_test_raw)} video, {new_test_raw['user_name'].nunique()} creator")
    print(f"[split] Creator overlap: {len(overlap)} (0% - phan tach triet de)")

    # ---- Target ----
    tb_train = build_viral_score(new_train_raw)
    tb_test = build_viral_score(new_test_raw)
    share_median = tb_train['vid_nshare'].median()
    train_t, winsor_cap = finalize_viral_score(tb_train, share_median, fit_winsor=True)
    test_t, _ = finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False)
    y_train = train_t['viral_score']
    y_test = test_t['viral_score']
    groups_train = train_t['user_name'].values

    # ---- Feature sets ----
    feats_train_a = build_feature_set_a(train_t)
    feats_test_a = build_feature_set_a(test_t)
    all_cols = sorted(set(feats_train_a.columns) | set(feats_test_a.columns))
    feats_train_a = feats_train_a.reindex(columns=all_cols, fill_value=0)
    feats_test_a = feats_test_a.reindex(columns=all_cols, fill_value=0)

    feats_train_b, feats_test_b = build_feature_set_b(train_t, test_t, feats_train_a, feats_test_a)
    feats_train_c, feats_test_c = build_feature_set_c(train_t, test_t, feats_train_a, feats_test_a)

    feature_sets = {
        'SetA_metadata': (feats_train_a, feats_test_a),
        'SetB_metadata+text': (feats_train_b, feats_test_b),
        'SetC_metadata+text+hook': (feats_train_c, feats_test_c),
    }

    # ---- 15-configuration comparison ----
    results = []
    for model_name, model_fn in MODEL_FNS.items():
        for fs_name in ['SetA_metadata']:
            X_tr, X_te = feature_sets[fs_name]
            print(f"[GroupKFold CV] {model_name} on {fs_name}...")
            cv_rho = groupkfold_cv_generic(model_fn, X_tr, y_train, groups_train)
            test_rho, test_r, test_mae, test_r2 = evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
            gap = cv_rho - test_rho
            print(f"  CV Spearman={cv_rho:.4f} | Test Spearman={test_rho:.4f} | Gap={gap:.4f}")
            results.append({'feature_set': fs_name, 'model': model_name, 'cv_spearman': cv_rho,
                             'test_spearman': test_rho, 'test_pearson': test_r,
                             'test_mae': test_mae, 'test_r2': test_r2, 'generalization_gap': gap})

        print(f"[GroupKFold CV] {model_name} on SetB_metadata+text (refit TF-IDF moi fold)...")
        cv_rho = groupkfold_cv_setB(model_fn, train_t, feats_train_a, y_train, groups_train)
        X_tr, X_te = feature_sets['SetB_metadata+text']
        test_rho, test_r, test_mae, test_r2 = evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
        gap = cv_rho - test_rho
        print(f"  CV Spearman={cv_rho:.4f} | Test Spearman={test_rho:.4f} | Gap={gap:.4f}")
        results.append({'feature_set': 'SetB_metadata+text', 'model': model_name, 'cv_spearman': cv_rho,
                         'test_spearman': test_rho, 'test_pearson': test_r,
                         'test_mae': test_mae, 'test_r2': test_r2, 'generalization_gap': gap})

        print(f"[GroupKFold CV] {model_name} on SetC_metadata+text+hook (refit TF-IDF moi fold)...")
        cv_rho = groupkfold_cv_setC(model_fn, train_t, feats_train_a, y_train, groups_train)
        X_tr, X_te = feature_sets['SetC_metadata+text+hook']
        test_rho, test_r, test_mae, test_r2 = evaluate_test(model_fn, X_tr, y_train, X_te, y_test)
        gap = cv_rho - test_rho
        print(f"  CV Spearman={cv_rho:.4f} | Test Spearman={test_rho:.4f} | Gap={gap:.4f}")
        results.append({'feature_set': 'SetC_metadata+text+hook', 'model': model_name, 'cv_spearman': cv_rho,
                         'test_spearman': test_rho, 'test_pearson': test_r,
                         'test_mae': test_mae, 'test_r2': test_r2, 'generalization_gap': gap})

    results_df = pd.DataFrame(results).sort_values('test_spearman', ascending=False)
    print("\n=== FINAL RANKING (creator-disjoint test, by test Spearman) ===")
    print(results_df.to_string(index=False))
    results_df.to_csv(f'{RESULTS_DIR}/model_comparison_creatordisjoint.csv', index=False)

    # ---- SHAP (best config: CatBoost + Set C) ----
    print("\n[SHAP] Fitting CatBoost + Set C on new train, explaining on new test...")
    X_tr, X_te = feature_sets['SetC_metadata+text+hook']
    imputer = SimpleImputer(strategy='median')
    X_tr_imp = pd.DataFrame(imputer.fit_transform(X_tr), columns=X_tr.columns)
    X_te_imp = pd.DataFrame(imputer.transform(X_te), columns=X_te.columns)
    shap_model = make_catboost()
    shap_model.fit(X_tr_imp, y_train)
    explainer = shap.TreeExplainer(shap_model)
    shap_values = explainer.shap_values(X_te_imp)
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    importance_df = pd.DataFrame({'feature': X_te_imp.columns, 'mean_abs_shap': mean_abs_shap}) \
        .sort_values('mean_abs_shap', ascending=False)

    def categorize(f):
        if f.startswith('topic_'):
            return 'Topic'
        if f.startswith('hook_'):
            return 'Hook (5s đầu)'
        if f.startswith('caption_svd_') or f.startswith('hashtag_svd_'):
            return 'Text (caption/hashtag)'
        if f in ['post_hour', 'post_day_num', 'is_weekend', 'post_hour_sin', 'post_hour_cos']:
            return 'Timing'
        if f in ['music_nused', 'log_music_nused', 'music_originality']:
            return 'Music'
        if f in ['vid_duration_sec']:
            return 'Video/Content Technical'
        return 'Other'

    importance_df['group'] = importance_df['feature'].apply(categorize)
    group_importance = importance_df.groupby('group')['mean_abs_shap'].sum().sort_values(ascending=False)
    group_pct = (group_importance / group_importance.sum() * 100).round(1)
    print("\n=== Grouped SHAP importance (%) - creator-disjoint ===")
    print(group_pct)
    print("\n=== Top 15 features by mean |SHAP| ===")
    print(importance_df.head(15).to_string(index=False))

    importance_df.to_csv(f'{RESULTS_DIR}/shap_feature_importance_creatordisjoint.csv', index=False)
    group_pct.to_csv(f'{RESULTS_DIR}/shap_group_importance_creatordisjoint.csv')

    # ---- Hook-type-by-topic analysis (chi tren train moi) ----
    print("\n[hook-type] Phan tich hook-type theo nganh tren train moi (creator-disjoint)...")
    df_ht = train_t[['viral_score', 'topic', 'hook']].copy()
    df_ht['primary_topic'] = df_ht['topic'].apply(first_topic)
    n_before = len(df_ht)
    df_ht = df_ht[df_ht['primary_topic'] != 'unknown'].copy()
    print(f"[filter] Loai bo {n_before - len(df_ht)} dong 'unknown' topic. Con lai {len(df_ht)} dong / "
          f"{df_ht['primary_topic'].nunique()} nganh nghe.")

    extracted = df_ht['hook'].apply(extract_hook_text_and_visual)
    df_ht['hook_text'] = extracted.apply(lambda t: t[0])
    df_ht['visual_desc'] = extracted.apply(lambda t: t[1])
    df_ht['dominant_shot'] = extracted.apply(lambda t: t[2])
    df_ht['hook_type'] = df_ht.apply(
        lambda r: classify_hook_type_content(r['hook_text'], r['visual_desc'], r['dominant_shot']), axis=1)

    print(f"\n=== Phan bo Hook Type noi dung (n={len(df_ht)} video, train moi) ===")
    print(df_ht['hook_type'].value_counts())
    print((df_ht['hook_type'].value_counts(normalize=True) * 100).round(1))

    pivot_mean = df_ht.pivot_table(index='primary_topic', columns='hook_type', values='viral_score', aggfunc='mean')
    pivot_count = df_ht.pivot_table(index='primary_topic', columns='hook_type', values='viral_score', aggfunc='count')

    best_hook_per_topic = {}
    for topic in df_ht['primary_topic'].unique():
        sub = df_ht[df_ht['primary_topic'] == topic]
        stats = sub.groupby('hook_type')['viral_score'].agg(['mean', 'count'])
        stats = stats[stats['count'] >= MIN_SAMPLES]
        if len(stats) == 0:
            continue
        best_type = stats['mean'].idxmax()
        overall_mean = sub['viral_score'].mean()
        best_hook_per_topic[topic] = {
            'best_hook_type': best_type,
            'best_hook_mean_vs': round(stats.loc[best_type, 'mean'], 3),
            'best_hook_n': int(stats.loc[best_type, 'count']),
            'topic_overall_mean_vs': round(overall_mean, 3),
            'uplift_vs_topic_avg': round(stats.loc[best_type, 'mean'] - overall_mean, 3),
        }
    best_df = pd.DataFrame(best_hook_per_topic).T.sort_values('uplift_vs_topic_avg', ascending=False)
    print(f"\n=== Hook Type tot nhat cho tung nganh (train moi, >= {MIN_SAMPLES} video/nhom) ===")
    print(best_df)

    kw_results = []
    for topic in df_ht['primary_topic'].unique():
        sub = df_ht[df_ht['primary_topic'] == topic]
        groups_kw = [g['viral_score'].values for _, g in sub.groupby('hook_type') if len(g) >= MIN_SAMPLES]
        if len(groups_kw) < 2:
            continue
        stat, pval = kruskal(*groups_kw)
        kw_results.append({'topic': topic, 'kruskal_stat': round(stat, 3), 'p_value': pval,
                            'significant_at_0.05': pval < 0.05})
        print(f"  {topic}: H={stat:.3f}, p={pval:.4g}, significant={pval < 0.05}")
    kw_df = pd.DataFrame(kw_results)

    pivot_mean.to_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_topic_mean_viralscore.csv')
    pivot_count.to_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_topic_counts.csv')
    best_df.to_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_best_per_topic.csv')
    kw_df.to_csv(f'{RESULTS_DIR}/hooktype_creatordisjoint_kruskal_test.csv', index=False)

    print("\n=== TOM TAT SO LIEU DE CAP NHAT BAI BAO ===")
    print(f"Train moi: {len(new_train_raw)} video, {new_train_raw['user_name'].nunique()} creator")
    print(f"Test moi: {len(new_test_raw)} video, {new_test_raw['user_name'].nunique()} creator")
    print(f"Tong: {len(full_raw)} video, {full_raw['user_name'].nunique()} creator duy nhat")
    print("\nDa luu toan bo ket qua vao viralscore_full/results/*_creatordisjoint*.csv")
