"""
Chay lai 05_hooktype_by_topic.py tren moi truong hien tai (khong con file trung gian
/home/claude/viralscore/data/*.csv). Script nay tu chua: doc raw data, tinh lai target
+ Feature Set C (giong 06_coldstart_creator_split.py), roi ap dung dung logic phan loai
hook-type + Kruskal-Wallis nhu 05_hooktype_by_topic.py GOC, tren dung TAP TRAIN nhu bai
bao (khong gop voi stream) de doi chieu truc tiep voi Bang 4/5 da cong bo.
"""
import pandas as pd
import numpy as np
import json
import ast
import warnings
warnings.filterwarnings('ignore')
from scipy.stats import kruskal

DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'
MIN_SAMPLES = 30
WEIGHTS = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}
WINSOR_PCTL = 99.0


# ---- target construction (giong 01_target_construction.py) ----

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


# ---- hook feature extraction (giong 02b_hook_features.py, chi can hook_has_speech) ----

def extract_hook_has_speech(raw_json):
    try:
        data = json.loads(raw_json)
    except Exception:
        return 0
    if not isinstance(data, dict) or len(data) == 0:
        return 0
    for interval_key in ['0-1', '1-2', '2-3', '3-4', '4-5']:
        seg = data.get(interval_key)
        if not isinstance(seg, dict):
            continue
        speech = seg.get('speech')
        if isinstance(speech, dict) and speech.get('content'):
            content = str(speech['content']).strip()
            if content and content.lower() not in ('none', 'null'):
                return 1
    return 0


# ---- hook-type taxonomy (identique a 05_hooktype_by_topic.py) ----

def normalize_shot_size(raw):
    if raw is None:
        return None
    if isinstance(raw, (list, dict)):
        return None
    if isinstance(raw, float) and pd.isna(raw):
        return None
    s = str(raw).lower().strip()
    if s in ('', 'none', 'null', 'nan'):
        return None
    if any(tok in s for tok in ['mixed', 'split', 'grid', 'hon_hop', 'hỗn hợp', '|', '/', ' then ', ' to ', '→']):
        return None
    if 'pov' in s:
        return 'pov'
    if 'extreme close' in s or 'close-up' in s or s == 'close' or s.startswith('close'):
        return 'close'
    if 'wide' in s or s == 'full screen':
        return 'wide'
    if 'medium' in s or s == 'trung' or s == 'can':
        return 'medium'
    return None


def get_video_dominant_shot(raw_json):
    try:
        h = json.loads(raw_json)
    except Exception:
        return None
    sizes = []
    for k, v in h.items():
        vis = v.get('visual', {}) if isinstance(v, dict) else {}
        norm = normalize_shot_size(vis.get('shot_size'))
        if norm:
            sizes.append(norm)
    if not sizes:
        return None
    return pd.Series(sizes).mode().iloc[0]


def classify_hook_type(shot_group, has_speech):
    favorable_scale = shot_group in ('close', 'medium')
    if favorable_scale and has_speech:
        return 'close_medium_narrated'
    if favorable_scale and not has_speech:
        return 'close_medium_silent'
    if not favorable_scale and has_speech:
        return 'wide_or_mixed_narrated'
    return 'wide_or_mixed_silent'


def first_topic(x):
    try:
        val = ast.literal_eval(x)
        if isinstance(val, list) and len(val) > 0:
            return val[0].lower()
    except Exception:
        pass
    return 'unknown'


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')

    train_b = build_viral_score(train_raw)
    share_median = train_b['vid_nshare'].median()
    train_t, _ = finalize_viral_score(train_b, share_median, fit_winsor=True)

    print(f"[data] Tap train: {len(train_t)} video, {train_t['user_name'].nunique()} creator")

    df = train_t[['viral_score', 'topic', 'hook']].copy()
    df['primary_topic'] = df['topic'].apply(first_topic)
    df['hook_has_speech'] = df['hook'].apply(extract_hook_has_speech)

    n_before = len(df)
    df = df[df['primary_topic'] != 'unknown'].copy()
    print(f"[filter] Loai bo {n_before - len(df)} dong 'unknown' topic. Con lai {len(df)} dong / "
          f"{df['primary_topic'].nunique()} nganh nghe.")

    print("\n[processing] Trich xuat Scale (shot_size) chu dao cho tung video...")
    df['dominant_shot'] = df['hook'].apply(get_video_dominant_shot)
    n_no_shot = df['dominant_shot'].isna().sum()
    print(f"[filter] {n_no_shot} video ({n_no_shot/len(df)*100:.1f}%) khong xac dinh duoc "
          f"Scale ro rang - loai khoi phan tich hook-type.")
    df_valid = df.dropna(subset=['dominant_shot']).copy()

    df_valid['hook_type'] = df_valid.apply(
        lambda r: classify_hook_type(r['dominant_shot'], r['hook_has_speech'] == 1), axis=1)

    print(f"\n=== Phan bo Hook Type (n={len(df_valid)} video co Scale xac dinh) ===")
    print(df_valid['hook_type'].value_counts())
    print("\nTy le %:")
    print((df_valid['hook_type'].value_counts(normalize=True) * 100).round(1))

    print("\n=== Phan bo Scale (shot_size chu dao) ===")
    print(df_valid['dominant_shot'].value_counts())

    pivot_mean = df_valid.pivot_table(index='primary_topic', columns='hook_type',
                                        values='viral_score', aggfunc='mean')
    pivot_count = df_valid.pivot_table(index='primary_topic', columns='hook_type',
                                         values='viral_score', aggfunc='count')

    print("\n=== Viral Score trung binh theo Topic x Hook Type ===")
    print(pivot_mean.round(3))
    print("\n=== So luong video theo Topic x Hook Type ===")
    print(pivot_count)

    best_hook_per_topic = {}
    for topic in df_valid['primary_topic'].unique():
        sub = df_valid[df_valid['primary_topic'] == topic]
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
    print(f"\n=== Hook Type tot nhat cho tung nganh nghe (>= {MIN_SAMPLES} video/nhom) ===")
    print(best_df)

    print("\n=== Kruskal-Wallis test: hook_type co anh huong dang ke den viral_score trong tung topic? ===")
    kw_results = []
    for topic in df_valid['primary_topic'].unique():
        sub = df_valid[df_valid['primary_topic'] == topic]
        groups = [g['viral_score'].values for _, g in sub.groupby('hook_type') if len(g) >= MIN_SAMPLES]
        if len(groups) < 2:
            continue
        stat, pval = kruskal(*groups)
        kw_results.append({'topic': topic, 'kruskal_stat': round(stat, 3), 'p_value': pval,
                            'significant_at_0.05': pval < 0.05})
        print(f"  {topic}: H={stat:.3f}, p={pval:.4g}, significant={pval < 0.05}")

    kw_df = pd.DataFrame(kw_results)

    pivot_mean.to_csv(f'{RESULTS_DIR}/hooktype_topic_mean_viralscore_rerun.csv')
    pivot_count.to_csv(f'{RESULTS_DIR}/hooktype_topic_counts_rerun.csv')
    best_df.to_csv(f'{RESULTS_DIR}/hooktype_best_per_topic_rerun.csv')
    kw_df.to_csv(f'{RESULTS_DIR}/hooktype_kruskal_test_rerun.csv', index=False)
    df_valid[['primary_topic', 'hook_type', 'dominant_shot', 'hook_has_speech', 'viral_score']].to_csv(
        f'{RESULTS_DIR}/hooktype_raw_assignments_rerun.csv', index=False)

    print("\nDa luu ket qua vao results/hooktype_*_rerun.csv")
