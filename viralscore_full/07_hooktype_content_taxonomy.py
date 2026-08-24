"""
Buoc 7: Phan loai Hook Type theo taxonomy NOI DUNG (7 nhom), thay the taxonomy shot-scale/
POV cua Ling et al. (2022) dung o 05_hooktype_by_topic.py / 05b_hooktype_by_topic_rerun.py.

CAN CU HOC THUAT (xem viralscore_full/hook_type.md muc 5 cho bang tong hop day du):
Taxonomy 7 nhom duoc xay dung tu tong hop nhieu nguon trong Main-Reference/hook, gom co so
tam ly hoc rieng cho tung nhom:

  1. Visual Salience Hook  - implicit first impression (Ngo, Paramita & Nguyen, 2025,
     Cogent Business & Management) + nghien cuu ve visual attention trong thumbnail.
  2. Emotional Hook (gom ca cuc tinh am: tieu cuc/phong dai/canh bao) - emotion arousal
     trong phan loai tone NLP (Mishra, 2025, "The Science of the First Three Seconds",
     46.605 video TikTok) va negativity bias (Rozin & Royzman, 2001).
  3. Curiosity Hook (gom ca ke chuyen/loi hua ket qua) - curiosity gap theory
     (Loewenstein, 1994) / Zeigarnik effect.
  4. Urgency Hook - Cialdini's Scarcity principle (Cialdini, 1984).
  5. Informational Hook - phan loai tone NLP (Mishra, 2025), nhom pho bien nhat (~96,8%).
  6. CTA Hook - behavioral prompt / direct-action cue, nguyen mau "Fast & CTA-heavy"
     (Mishra, 2025) va "CTA / Direct Action Hook" (Zhang et al., 2026, "Decoding the Hook").
  7. Social Proof Hook - Cialdini's Social Proof principle (Cialdini, 1984).

Vi VN-ViTIED-Hook khong co nhan noi dung-hook thu cong, nghien cuu nay dung mot bo tu khoa
(codebook) tieng Viet ap dung len van ban quan sat duoc trong hook (loi thoai da phien am +
chu tren man hinh, gop qua ca 5 khoang giay) cong voi mot tin hieu thi giac rieng cho Visual
Salience (chu the la nguoi + anh mat/huong nhin truc dien + co canh close/medium). Day la MOT
XAP XI rule-based, KHONG phai nhan gan thu cong hay phan loai bang mo hinh ngon ngu, va han
che nay duoc neu ro. Moi video duoc gan DUY NHAT MOT nhan hook-type, theo thu tu uu tien tu
tin hieu tu vung hep/dac trung nhat (Urgency, CTA) den tin hieu rong/mac dinh nhat
(Informational), phan anh dung tinh chat "nhom mac dinh" cua Informational trong tai lieu
tham khao (Mishra, 2025: 96,8% hook mang tone thong tin).
"""
import pandas as pd
import numpy as np
import json
import ast
import re
import warnings
warnings.filterwarnings('ignore')
from scipy.stats import kruskal

DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'
MIN_SAMPLES = 30
WEIGHTS = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}
WINSOR_PCTL = 99.0


# ---- target construction (giong 01_target_construction.py / 05b) ----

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


# ---- Codebook tu khoa (tieng Viet, khong dau-hoa de khop rong hon) ----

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


URGENCY_KW = [
    'co han', 'so luong co han', 'ngay bay gio', 'dung bo lo', 'nhanh tay', 'sap het',
    'chi con', 'gap lam', 'khan cap', 'truoc khi qua muon', 'con vai', 'sale soc',
    'flash sale', 'ket thuc hom nay', 'han cuoi', 'cuoi cung', 'chi trong hom nay',
    'con it suat', 'het han', 'nhanh len',
]

CTA_KW = [
    'dung luot', 'dung cuon', 'xem ngay', 'xem tiep di', 'theo doi ngay', 'theo doi minh',
    'follow minh', 'dang ky kenh', 'subscribe', 'binh luan xuong', 'comment xuong',
    'de lai binh luan', 'luu lai video', 'save video nay', 'chia se ngay', 'share bai nay',
    'mua ngay', 'dat hang ngay', 'click vao link', 'nhan vao', 'inbox ngay', 'like neu',
    'tag ban be', 'gui cho ban',
]

CURIOSITY_KW = [
    'ban co biet', 'ban co tin', 'tai sao', 'vi sao', 'dieu gi se xay ra',
    'bi mat', 'khong ai noi cho ban', 'su that la', 'it ai biet', 'chuyen gi da xay ra',
    'ket qua se khien', 'ban se khong tin', 'cach de', 'meo de', 'bi quyet', 'ly do',
    'lieu rang', 'thu xem dieu gi',
]

SOCIAL_PROOF_KW = [
    'moi nguoi deu', 'ai cung', 'trieu nguoi', 'hang nghin nguoi', 'hang trieu luot',
    'duoc yeu thich', 'dang la trend', 'dang hot', 'viral khap', 'ca mang xa hoi',
    'review tu khach hang', 'khach hang noi', 'ai cung dung', 'ban chay nhat',
]

EMOTIONAL_KW = [
    'dung bao gio', 'sai lam', 'nguy hiem', 'canh bao', 'kinh khung', 'soc', 'khong the tin',
    'dang so', 'te nhat', 'toi te nhat', 'hoi han', 'xau ho', 'tuyet voi nhat', 'hanh phuc',
    'cam dong', 'bat khoc', 'phan no', 'sung suong', 'hoang so',
]

VISUAL_GAZE_KW = [
    'nhin thang', 'nhin vao camera', 'nhin ve phia camera', 'anh mat', 'giao tiep bang mat',
    'nhin nguoi xem', 'huong mat ve',
]


def contains_any(text_nodiac, kw_list):
    return any(kw in text_nodiac for kw in kw_list)


def extract_hook_text_and_visual(raw_json):
    """Gop van ban quan sat duoc (loi thoai + chu tren man hinh) qua 5 khoang giay, va lay
    mode cua shot_size + gop mo ta thi giac de kiem tra tin hieu anh mat/huong nhin."""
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
    """Gan DUY NHAT mot nhan hook-type theo thu tu uu tien: tin hieu tu vung hep/dac trung
    nhat truoc, Informational lam nhan mac dinh (fallback) khi khong co tin hieu nao khac."""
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


if __name__ == '__main__':
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')

    train_b = build_viral_score(train_raw)
    share_median = train_b['vid_nshare'].median()
    train_t, _ = finalize_viral_score(train_b, share_median, fit_winsor=True)

    print(f"[data] Tap train: {len(train_t)} video, {train_t['user_name'].nunique()} creator")

    df = train_t[['viral_score', 'topic', 'hook']].copy()
    df['primary_topic'] = df['topic'].apply(first_topic)

    n_before = len(df)
    df = df[df['primary_topic'] != 'unknown'].copy()
    print(f"[filter] Loai bo {n_before - len(df)} dong 'unknown' topic. Con lai {len(df)} dong / "
          f"{df['primary_topic'].nunique()} nganh nghe.")

    print("\n[processing] Trich xuat van ban hook + tin hieu thi giac cho tung video...")
    extracted = df['hook'].apply(extract_hook_text_and_visual)
    df['hook_text'] = extracted.apply(lambda t: t[0])
    df['visual_desc'] = extracted.apply(lambda t: t[1])
    df['dominant_shot'] = extracted.apply(lambda t: t[2])

    df['hook_type'] = df.apply(
        lambda r: classify_hook_type_content(r['hook_text'], r['visual_desc'], r['dominant_shot']), axis=1)

    print(f"\n=== Phan bo Hook Type noi dung (n={len(df)} video) ===")
    print(df['hook_type'].value_counts())
    print("\nTy le %:")
    print((df['hook_type'].value_counts(normalize=True) * 100).round(1))

    pivot_mean = df.pivot_table(index='primary_topic', columns='hook_type',
                                 values='viral_score', aggfunc='mean')
    pivot_count = df.pivot_table(index='primary_topic', columns='hook_type',
                                  values='viral_score', aggfunc='count')

    print("\n=== Viral Score trung binh theo Topic x Hook Type ===")
    print(pivot_mean.round(3))
    print("\n=== So luong video theo Topic x Hook Type ===")
    print(pivot_count)

    best_hook_per_topic = {}
    top3_rows = []
    for topic in df['primary_topic'].unique():
        sub = df[df['primary_topic'] == topic]
        stats = sub.groupby('hook_type')['viral_score'].agg(['mean', 'count'])
        stats = stats[stats['count'] >= MIN_SAMPLES]
        if len(stats) == 0:
            continue
        overall_mean = sub['viral_score'].mean()
        stats_ranked = stats.sort_values('mean', ascending=False)

        best_type = stats_ranked.index[0]
        best_hook_per_topic[topic] = {
            'best_hook_type': best_type,
            'best_hook_mean_vs': round(stats_ranked.loc[best_type, 'mean'], 3),
            'best_hook_n': int(stats_ranked.loc[best_type, 'count']),
            'topic_overall_mean_vs': round(overall_mean, 3),
            'uplift_vs_topic_avg': round(stats_ranked.loc[best_type, 'mean'] - overall_mean, 3),
        }

        for rank, (hook_type, row) in enumerate(stats_ranked.head(3).iterrows(), start=1):
            top3_rows.append({
                'primary_topic': topic,
                'rank': rank,
                'hook_type': hook_type,
                'mean_viral_score': round(row['mean'], 3),
                'n': int(row['count']),
                'topic_overall_mean_vs': round(overall_mean, 3),
                'uplift_vs_topic_avg': round(row['mean'] - overall_mean, 3),
            })

    best_df = pd.DataFrame(best_hook_per_topic).T.sort_values('uplift_vs_topic_avg', ascending=False)
    print(f"\n=== Hook Type tot nhat cho tung nganh nghe (>= {MIN_SAMPLES} video/nhom) ===")
    print(best_df)

    top3_df = pd.DataFrame(top3_rows)
    print(f"\n=== Top-3 Hook Type cho tung nganh nghe (>= {MIN_SAMPLES} video/nhom, xep theo Viral Score trung binh) ===")
    print(top3_df.to_string(index=False))

    print("\n=== Kruskal-Wallis test: hook_type co anh huong dang ke den viral_score trong tung topic? ===")
    kw_results = []
    for topic in df['primary_topic'].unique():
        sub = df[df['primary_topic'] == topic]
        groups = [g['viral_score'].values for _, g in sub.groupby('hook_type') if len(g) >= MIN_SAMPLES]
        if len(groups) < 2:
            continue
        stat, pval = kruskal(*groups)
        kw_results.append({'topic': topic, 'kruskal_stat': round(stat, 3), 'p_value': pval,
                            'significant_at_0.05': pval < 0.05})
        print(f"  {topic}: H={stat:.3f}, p={pval:.4g}, significant={pval < 0.05}")

    kw_df = pd.DataFrame(kw_results)

    pivot_mean.to_csv(f'{RESULTS_DIR}/hooktype_content_topic_mean_viralscore.csv')
    pivot_count.to_csv(f'{RESULTS_DIR}/hooktype_content_topic_counts.csv')
    best_df.to_csv(f'{RESULTS_DIR}/hooktype_content_best_per_topic.csv')
    top3_df.to_csv(f'{RESULTS_DIR}/hooktype_content_top3_per_topic.csv', index=False)
    kw_df.to_csv(f'{RESULTS_DIR}/hooktype_content_kruskal_test.csv', index=False)
    df[['primary_topic', 'hook_type', 'dominant_shot', 'viral_score']].to_csv(
        f'{RESULTS_DIR}/hooktype_content_raw_assignments.csv', index=False)

    print("\nDa luu ket qua vao results/hooktype_content_*.csv")
