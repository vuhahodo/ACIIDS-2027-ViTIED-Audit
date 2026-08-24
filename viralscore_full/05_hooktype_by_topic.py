"""
Buoc 5: Phan loai Hook Type (co can cu hoc thuat) va phan tich hieu qua theo nganh nghe

CAN CU HOC THUAT:
Taxonomy hook-type trong script nay duoc xay dung dua tren codebook cua Ling, Blackburn,
De Cristofaro & Stringhini (WebSci 2022), "Slapping Cats, Bopping Heads, and Oreo Shakes:
Understanding Indicators of Virality in TikTok Short Videos" (arXiv:2111.02452). Codebook
goc cua ho gom 2 truc chinh lien quan truc tiep den cach quay video va da duoc kiem chung
thuc nghiem la co anh huong den kha nang lan truyen tren 400 video TikTok gan nhan thu cong:

  F.2 Scale (dua tren dinh nghia shot trong film studies - Arijon 1991; Tsingalis et al.
  2012): close-up / medium shot / long shot. Ho phat hien video dung close-up hoac medium
  shot pho bien hon dang ke trong nhom video viral so voi non-viral, trong khi long/wide
  shot lien quan toi kha nang viral thap hon.

  F.3 Point of View: first-person / second-person (nhan vat quay truc dien vao camera,
  noi voi nguoi xem) / third-person. Ho phat hien second-person view chiem 70% video viral
  so voi 60% video non-viral trong dataset cua ho.

Do bo du lieu VN-ViTIED-Hook khong co nhan POV thu cong (khac voi Ling et al., ho gan nhan
thu cong tung video), nghien cuu nay xap xi truc POV bang mot proxy suy luan duoc tu du lieu
da co: su hien dien cua loi thoai (hook_has_speech) duoc dung nhu dai dien gan dung cho
"nhan vat noi truc tiep voi nguoi xem" (dac trung cua second-person view trong dinh nghia
cua Ling et al. - "the character is talking to the viewer in front of the camera"). Day la
mot xap xi, KHONG phai nhan POV thu cong chinh xac, va han che nay duoc neu ro trong bai bao.

Ket hop 2 truc (Scale chuan hoa tu truong shot_size trong annotation hook, va Speech-proxy-
cho-POV), taxonomy 4 loai hook duoc dinh nghia nhu sau:

  1. close_medium_narrated : shot_size la close/medium (theo Ling et al: scale thuan loi
                              cho virality) VA co loi thoai (proxy cho second-person view)
                              -> ket hop ca hai yeu to ma Ling et al. tim thay co loi cho
                              virality (F.2 + F.3)
  2. close_medium_silent   : shot_size la close/medium NHUNG khong co loi thoai
                              -> chi dat yeu to Scale thuan loi, thieu yeu to POV/thoai
  3. wide_or_mixed_narrated: shot_size la wide/mixed/pov NHUNG co loi thoai
                              -> dat yeu to POV/thoai nhung khong dat yeu to Scale thuan loi
  4. wide_or_mixed_silent  : shot_size la wide/mixed/pov VA khong co loi thoai
                              -> khong dat ca hai yeu to ma Ling et al. tim thay co loi

Video khong co shot_size xac dinh duoc (annotation thieu/khong ro) bi loai khoi phan tich
nay (khac voi cac dac trung hook_* khac trong Feature Set C, van giu nguyen cho du bao
Viral Score vi SimpleImputer da xu ly gia tri thieu o do).
"""
import pandas as pd
import numpy as np
import ast
import json
from scipy.stats import kruskal

MIN_SAMPLES = 30

# ---- Chuan hoa shot_size theo dinh nghia F.2 Scale cua Ling et al. 2022 ----

def normalize_shot_size(raw):
    """Anh xa moi bien the ghi nhan trong annotation ve 4 nhom: close, medium, wide, pov.
    'mixed'/'other' (vi du split-screen, chuyen canh giua nhieu shot_size trong 1 giay)
    duoc coi la khong xac dinh ro rang mot Scale duy nhat, tra ve None."""
    if raw is None:
        return None
    if isinstance(raw, (list, dict)):
        return None  # cau truc bat thuong (annotation loi) - khong xac dinh duoc mot Scale ro rang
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
    """Lay shot_size xuat hien nhieu nhat (mode) qua 5 khoang giay cua hook - dai dien
    cho Scale chu dao cua video, tuong tu cach Ling et al. gan 1 nhan Scale/video."""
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
    """4 loai hook dua tren to hop Scale (Ling et al. F.2) x Speech-proxy-cho-POV (F.3)."""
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
    train = pd.read_csv('d:/NCKH/DEFI2/data/train_with_target.csv')
    feats_c = pd.read_csv('d:/NCKH/DEFI2/data/feats_train_c.csv')

    df = train[['viral_score', 'topic', 'hook']].copy()
    df['primary_topic'] = df['topic'].apply(first_topic)
    df['hook_has_speech'] = feats_c['hook_has_speech']

    n_before = len(df)
    df = df[df['primary_topic'] != 'unknown'].copy()
    print(f"[filter] Loai bo {n_before - len(df)} dong 'unknown' topic. Con lai {len(df)} dong / "
          f"{df['primary_topic'].nunique()} nganh nghe.")

    print("\n[processing] Trich xuat Scale (shot_size) chu dao cho tung video...")
    df['dominant_shot'] = df['hook'].apply(get_video_dominant_shot)
    n_no_shot = df['dominant_shot'].isna().sum()
    print(f"[filter] {n_no_shot} video ({n_no_shot/len(df)*100:.1f}%) khong xac dinh duoc "
          f"Scale ro rang (annotation thieu hoac chi co shot_size dang 'mixed') - loai khoi "
          f"phan tich hook-type, van giu trong Feature Set C cho du bao Viral Score.")
    df_valid = df.dropna(subset=['dominant_shot']).copy()

    df_valid['hook_type'] = df_valid.apply(
        lambda r: classify_hook_type(r['dominant_shot'], r['hook_has_speech'] == 1), axis=1)

    print(f"\n=== Phan bo Hook Type (n={len(df_valid)} video co Scale xac dinh) ===")
    print(df_valid['hook_type'].value_counts())
    print("\nTy le %:")
    print((df_valid['hook_type'].value_counts(normalize=True) * 100).round(1))

    print("\n=== Phan bo Scale (shot_size chu dao) rieng, doi chieu voi Ling et al. 2022 ===")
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

    pivot_mean.to_csv('d:/NCKH/DEFI2/viralscore_full/results/hooktype_topic_mean_viralscore.csv')
    pivot_count.to_csv('d:/NCKH/DEFI2/viralscore_full/results/hooktype_topic_counts.csv')
    best_df.to_csv('d:/NCKH/DEFI2/viralscore_full/results/hooktype_best_per_topic.csv')
    kw_df.to_csv('d:/NCKH/DEFI2/viralscore_full/results/hooktype_kruskal_test.csv', index=False)
    df_valid[['primary_topic', 'hook_type', 'dominant_shot', 'hook_has_speech', 'viral_score']].to_csv(
        'd:/NCKH/DEFI2/viralscore_full/results/hooktype_raw_assignments.csv', index=False)

    print("\nDa luu ket qua vao results/hooktype_*.csv")
