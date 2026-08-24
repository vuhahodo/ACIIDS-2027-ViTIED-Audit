"""
Buoc 6: Cold-start creator-disjoint holdout (phan hoi review - muc (a))

VAN DE (tu review):
Trong thiet lap goc, 99.4% creator trong tap streaming/test da xuat hien trong tap
train (xem audit_creator_overlap() trong 03_model_comparison.py). Diem so tren tap
nay do kha nang "du bao video moi cua mot creator DA BIET", khong phai kha nang
cold-start cho mot creator HOAN TOAN MOI ma model chua tung thay video nao.

CACH LAM:
Gop toan bo du lieu (train + stream) lai, sau do chia lai theo CREATOR (khong phai
theo video): 80% creator lam train, 20% creator con lai lam test. Vi moi video cua
mot creator chi thuoc mot phia, day la mot cold-start test THAT SU - model khong
he thay bat ky video nao cua cac creator trong test tai thoi diem train.

So sanh 2 kich ban tren CUNG mot tap du lieu hop nhat:
  (1) video-disjoint / creator-overlap (nhu thiet lap goc): GroupKFold theo creator
      CHI trong noi bo train, nhung tap test van co the chua creator da xuat hien
      trong train (mo phong lai tinh huong 99.4% overlap cua thiet lap goc).
  (2) creator-disjoint that (cold-start): chia creator truoc, dam bao ZERO overlap
      creator giua train/test.

Neu Spearman o kich ban (2) giam dang ke so voi (1), day la bang chung dinh luong
cho han che ma review da neu: hieu nang bao cao trong bai bao hien tai lac quan hon
kha nang cold-start thuc te.

Chi chay cau hinh tot nhat (CatBoost + SetC) de giu thoi gian chay hop ly; co the
mo rong sang cac cau hinh khac bang cach doi MODELS_TO_RUN / FEATURE_SETS_TO_RUN.
"""
import pandas as pd
import numpy as np
import json
import ast
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from scipy.stats import spearmanr, pearsonr
from sklearn.metrics import mean_absolute_error, r2_score

import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostRegressor

RANDOM_STATE = 42
N_SPLITS_CV = 5
N_COLDSTART_REPEATS = 5          # nhieu lan chia ngau nhien de bao cao trung binh +- std, tranh may-rui 1 lan chia
TEST_CREATOR_FRAC = 0.2

DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'

WEIGHTS = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}
WINSOR_PCTL = 99.0


# ---------------------------------------------------------------------------
# Tai su dung logic tu 01_target_construction.py, 02_feature_engineering.py,
# 02b_hook_features.py (sao chep gon lai o day de script nay tu chua, khong
# phu thuoc duong dan /home/claude/... cu va khong doi lai cac file goc).
# ---------------------------------------------------------------------------

def build_viral_score(df):
    df = df.copy()
    for c in ['vid_nview', 'vid_nlike', 'vid_nshare', 'vid_nsave', 'vid_ncomment', 'vid_existtime_hrs']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df['vid_nsave'] = df['vid_nsave'].fillna(0)
    df['vid_ncomment'] = df['vid_ncomment'].fillna(0)
    return df


def finalize_viral_score(df, share_impute_value, winsor_cap=None, fit_winsor=False):
    df = df.copy()
    df['vid_nshare'] = df['vid_nshare'].fillna(share_impute_value)
    weighted = (
        WEIGHTS['view'] * df['vid_nview'] + WEIGHTS['like'] * df['vid_nlike'] +
        WEIGHTS['comment'] * df['vid_ncomment'] + WEIGHTS['share'] * df['vid_nshare'] +
        WEIGHTS['save'] * df['vid_nsave']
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


def build_feature_set_a(df):
    df = df.copy()
    feats = pd.DataFrame(index=df.index)
    feats['vid_duration_sec'] = pd.to_numeric(df['vid_duration_sec'], errors='coerce')
    feats['hashtag_count'] = pd.to_numeric(df['hashtag_count'], errors='coerce').fillna(0)
    feats['has_caption'] = df['vid_caption'].notna().astype(int)
    feats['caption_len'] = df['vid_caption'].fillna('').apply(len)
    feats['music_nused'] = pd.to_numeric(df['music_nused'], errors='coerce')
    feats['log_music_nused'] = np.log1p(feats['music_nused'])
    feats['music_originality'] = df['music_originality'].map({True: 1, False: 0, 'True': 1, 'False': 0}).fillna(0)
    feats['post_hour'] = pd.to_numeric(df['post_hour'], errors='coerce')
    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    feats['post_day_num'] = df['post_day'].map(day_map)
    feats['is_weekend'] = feats['post_day_num'].isin([5, 6]).astype(int)
    feats['post_hour_sin'] = np.sin(2 * np.pi * feats['post_hour'] / 24)
    feats['post_hour_cos'] = np.cos(2 * np.pi * feats['post_hour'] / 24)
    topics = df['topic'].apply(first_topic)
    topic_dummies = pd.get_dummies(topics, prefix='topic')
    feats = pd.concat([feats, topic_dummies], axis=1)
    return feats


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


def build_feature_set_c(df, feats_set_a):
    hook_feats = df['hook'].apply(extract_hook_features)
    hook_df = pd.DataFrame(list(hook_feats), index=df.index)
    hook_df['hook_scene_change_rate'] = hook_df['hook_n_scene_changes'] / 5.0
    hook_df['hook_avg_words_per_speech_seg'] = np.where(
        hook_df['hook_n_speech_segments'] > 0,
        hook_df['hook_speech_word_count'] / hook_df['hook_n_speech_segments'].replace(0, np.nan),
        0
    )
    return pd.concat([feats_set_a, hook_df], axis=1)


# ---------------------------------------------------------------------------
# Model + evaluation helpers
# ---------------------------------------------------------------------------

def make_catboost():
    return CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                              random_state=RANDOM_STATE, verbose=False)


MODEL_FNS = {
    'CatBoost': make_catboost,
    'LightGBM': lambda: lgb.LGBMRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                           random_state=RANDOM_STATE, verbosity=-1),
    'XGBoost': lambda: xgb.XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                         random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
    'RandomForest': lambda: RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                                    random_state=RANDOM_STATE, n_jobs=-1),
    'LinearRegression': lambda: LinearRegression(),
}

# Chi chay cau hinh tot nhat trong bai bao mac dinh; co the them model khac vao day.
MODELS_TO_RUN = ['CatBoost', 'LightGBM', 'RandomForest', 'XGBoost', 'LinearRegression']


def fit_eval(model_fn, X_tr, y_tr, X_te, y_te):
    imputer = SimpleImputer(strategy='median')
    X_tr_imp = imputer.fit_transform(X_tr)
    X_te_imp = imputer.transform(X_te)
    model = model_fn()
    model.fit(X_tr_imp, y_tr)
    pred = model.predict(X_te_imp)
    rho, _ = spearmanr(y_te, pred)
    r, _ = pearsonr(y_te, pred)
    mae = mean_absolute_error(y_te, pred)
    r2 = r2_score(y_te, pred)
    return rho, r, mae, r2


def groupkfold_cv_spearman(model_fn, X, y, groups, n_splits=N_SPLITS_CV):
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(X, y, groups):
        rho, _, _, _ = fit_eval(model_fn, X.iloc[tr_idx], y.iloc[tr_idx], X.iloc[val_idx], y.iloc[val_idx])
        scores.append(rho)
    return np.mean(scores), np.std(scores)


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')

    # --- Xay dung target tren TOAN BO du lieu hop nhat, nhung van fit winsor/median
    # tren "train" theo nghia goc (training_data.csv) de khong thay doi dinh nghia target
    # so voi bai bao; chi hop nhat SAU KHI target da duoc tinh xong, dung cho muc dich
    # chia lai theo creator.
    train_b = build_viral_score(train_raw)
    stream_b = build_viral_score(stream_raw)
    share_median = train_b['vid_nshare'].median()
    train_t, winsor_cap = finalize_viral_score(train_b, share_median, fit_winsor=True)
    stream_t, _ = finalize_viral_score(stream_b, share_median, winsor_cap=winsor_cap, fit_winsor=False)

    full = pd.concat([train_t, stream_t], axis=0, ignore_index=True)
    print(f"[data] Hop nhat train+stream: {len(full)} video, {full['user_name'].nunique()} creator duy nhat")

    feats_a_full = build_feature_set_a(full)
    all_cols = sorted(feats_a_full.columns)
    feats_a_full = feats_a_full.reindex(columns=all_cols, fill_value=0)
    feats_c_full = build_feature_set_c(full, feats_a_full)

    y_full = full['viral_score']
    creators_full = full['user_name'].values

    # -----------------------------------------------------------------
    # Kich ban (1): tai lap thiet lap goc - train/test nhu file gc,
    # de lam diem doi chieu tren CUNG code path (dam bao so sanh cong bang).
    # -----------------------------------------------------------------
    idx_train_orig = full.index[:len(train_t)]
    idx_test_orig = full.index[len(train_t):]
    X_c_train_orig = feats_c_full.loc[idx_train_orig]
    X_c_test_orig = feats_c_full.loc[idx_test_orig]
    y_train_orig = y_full.loc[idx_train_orig]
    y_test_orig = y_full.loc[idx_test_orig]
    groups_train_orig = creators_full[:len(train_t)]

    overlap_creators = set(full.loc[idx_train_orig, 'user_name']) & set(full.loc[idx_test_orig, 'user_name'])
    overlap_pct = len(overlap_creators) / full.loc[idx_test_orig, 'user_name'].nunique() * 100
    print(f"[scenario 1 - original split] creator overlap train/test: {overlap_pct:.1f}% "
          f"(tai lap ~99.4% da bao cao trong bai bao)")

    # -----------------------------------------------------------------
    # Kich ban (2): cold-start creator-disjoint that su.
    # Chia CREATOR (khong phai video) thanh 80/20, lap lai N lan voi seed khac nhau
    # de bao cao trung binh +- std, tranh ket luan tu 1 lan chia may-rui.
    # -----------------------------------------------------------------
    coldstart_results = []
    for repeat in range(N_COLDSTART_REPEATS):
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=RANDOM_STATE + repeat)
        tr_idx, te_idx = next(gss.split(feats_c_full, y_full, groups=creators_full))

        n_train_creators = pd.Series(creators_full[tr_idx]).nunique()
        n_test_creators = pd.Series(creators_full[te_idx]).nunique()
        overlap_check = set(creators_full[tr_idx]) & set(creators_full[te_idx])
        assert len(overlap_check) == 0, "Loi: van con creator trung giua train/test cold-start!"

        for model_name in MODELS_TO_RUN:
            model_fn = MODEL_FNS[model_name]
            rho, r, mae, r2 = fit_eval(
                model_fn,
                feats_c_full.iloc[tr_idx], y_full.iloc[tr_idx],
                feats_c_full.iloc[te_idx], y_full.iloc[te_idx],
            )
            coldstart_results.append({
                'repeat': repeat, 'model': model_name, 'feature_set': 'SetC_metadata+hook',
                'n_train_creators': n_train_creators, 'n_test_creators': n_test_creators,
                'n_train_videos': len(tr_idx), 'n_test_videos': len(te_idx),
                'test_spearman': rho, 'test_pearson': r, 'test_mae': mae, 'test_r2': r2,
            })
            print(f"[coldstart repeat={repeat}] {model_name}: Spearman={rho:.4f} R2={r2:.4f} "
                  f"(train creators={n_train_creators}, test creators={n_test_creators})")

    coldstart_df = pd.DataFrame(coldstart_results)
    coldstart_summary = coldstart_df.groupby('model').agg(
        test_spearman_mean=('test_spearman', 'mean'),
        test_spearman_std=('test_spearman', 'std'),
        test_r2_mean=('test_r2', 'mean'),
        test_r2_std=('test_r2', 'std'),
        test_mae_mean=('test_mae', 'mean'),
    ).sort_values('test_spearman_mean', ascending=False)

    # -----------------------------------------------------------------
    # Kich ban (1) tren CUNG code path (khong phai doc lai model_comparison.csv cu)
    # de dam bao so sanh cong bang giua "creator-overlap" va "creator-disjoint".
    # -----------------------------------------------------------------
    orig_results = []
    for model_name in MODELS_TO_RUN:
        model_fn = MODEL_FNS[model_name]
        rho, r, mae, r2 = fit_eval(model_fn, X_c_train_orig, y_train_orig, X_c_test_orig, y_test_orig)
        orig_results.append({'model': model_name, 'feature_set': 'SetC_metadata+hook',
                              'test_spearman': rho, 'test_pearson': r, 'test_mae': mae, 'test_r2': r2})
    orig_df = pd.DataFrame(orig_results).set_index('model')

    print("\n" + "=" * 78)
    print("SO SANH: 'creator-overlap' (thiet lap goc, ~99% overlap) vs 'creator-disjoint' (cold-start that)")
    print("=" * 78)
    comparison = pd.DataFrame({
        'original_setup_test_spearman': orig_df['test_spearman'],
        'coldstart_test_spearman_mean': coldstart_summary['test_spearman_mean'],
        'coldstart_test_spearman_std': coldstart_summary['test_spearman_std'],
    })
    comparison['drop'] = comparison['original_setup_test_spearman'] - comparison['coldstart_test_spearman_mean']
    comparison['drop_pct'] = (comparison['drop'] / comparison['original_setup_test_spearman'] * 100).round(1)
    comparison = comparison.sort_values('original_setup_test_spearman', ascending=False)
    print(comparison.round(4).to_string())

    coldstart_df.to_csv(f'{RESULTS_DIR}/coldstart_creator_split_raw.csv', index=False)
    comparison.to_csv(f'{RESULTS_DIR}/coldstart_vs_original_comparison.csv')
    print(f"\nSaved: {RESULTS_DIR}/coldstart_creator_split_raw.csv")
    print(f"Saved: {RESULTS_DIR}/coldstart_vs_original_comparison.csv")

    print("\nDien giai: neu 'drop' duong va dang ke, day la bang chung dinh luong cho thay")
    print("hieu nang bao cao trong thiet lap goc (99.4% creator overlap) lac quan hon kha nang")
    print("cold-start thuc su cho creator hoan toan moi - dung de bo sung vao phan Han che (4).")
