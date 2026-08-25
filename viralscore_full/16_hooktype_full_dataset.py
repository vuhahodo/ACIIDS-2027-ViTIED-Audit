"""
Buoc 16: Chay lai phan tich hook-type theo nganh (Muc 3.3) tren TOAN BO 7.046
video cua VN-ViTIED-Hook, thay vi chi tren phan train cua lan chia creator-disjoint
(5.711 video) nhu truoc. Day la mot phan tich thong ke mo ta (khong phai mo hinh
du bao), nen khong can giu test set rieng de tranh ro ri - dung toan bo du lieu
giup tang co mau moi o nganh/hook-type, cai thien nang luc thong ke cua kiem dinh
Kruskal-Wallis.

Viral Score cho ca train va test deu da duoc tinh bang cung mot bo tham so
(share-median, winsor cap) FIT TREN TRAIN, dung phuong phap luan cua 08 - nen
gop train_t + test_t lai la hop le, khong ro ri thong tin gi them so voi da co.
"""
import sys
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
from scipy.stats import kruskal

import importlib.util


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pipe08 = load_module('pipe08', 'viralscore_full/08_full_creator_disjoint_pipeline.py')

from sklearn.model_selection import GroupShuffleSplit

RANDOM_STATE = 42
TEST_CREATOR_FRAC = 0.2
MIN_SAMPLES = 30
DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'

if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)
    creators_full = full_raw['user_name'].values

    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
    new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
    new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)
    assert len(set(new_train_raw['user_name']) & set(new_test_raw['user_name'])) == 0

    tb_train = pipe08.build_viral_score(new_train_raw)
    tb_test = pipe08.build_viral_score(new_test_raw)
    share_median = tb_train['vid_nshare'].median()
    train_t, winsor_cap = pipe08.finalize_viral_score(tb_train, share_median, fit_winsor=True)
    test_t, _ = pipe08.finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False)

    full_scored = pd.concat([train_t, test_t], axis=0, ignore_index=True)
    print(f"[data] Toan bo dataset: {len(full_scored)} video "
          f"({len(train_t)} train + {len(test_t)} test cua lan chia creator-disjoint)")

    # ---- Hook-type-by-topic analysis (TREN TOAN BO du lieu) ----
    df_ht = full_scored[['viral_score', 'topic', 'hook']].copy()
    df_ht['primary_topic'] = df_ht['topic'].apply(pipe08.first_topic)
    n_before = len(df_ht)
    df_ht = df_ht[df_ht['primary_topic'] != 'unknown'].copy()
    print(f"[filter] Loai bo {n_before - len(df_ht)} dong 'unknown' topic. Con lai {len(df_ht)} dong / "
          f"{df_ht['primary_topic'].nunique()} nganh nghe.")

    extracted = df_ht['hook'].apply(pipe08.extract_hook_text_and_visual)
    df_ht['hook_text'] = extracted.apply(lambda t: t[0])
    df_ht['visual_desc'] = extracted.apply(lambda t: t[1])
    df_ht['dominant_shot'] = extracted.apply(lambda t: t[2])
    df_ht['hook_type'] = df_ht.apply(
        lambda r: pipe08.classify_hook_type_content(r['hook_text'], r['visual_desc'], r['dominant_shot']), axis=1)

    print(f"\n=== Phan bo Hook Type noi dung (n={len(df_ht)} video, toan bo dataset) ===")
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
    print(f"\n=== Hook Type tot nhat cho tung nganh (toan bo dataset, >= {MIN_SAMPLES} video/nhom) ===")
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

    print(f"\nDa luu ket qua (tren toan bo {len(full_scored)} video) vao "
          f"{RESULTS_DIR}/hooktype_creatordisjoint_*.csv")
