#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_preprocess_and_label.py
--------------------------
1. Lọc nhiễu: Loại bỏ video có view < 100 (còn lại 7,001 video).
2. Winsorization (0.5% - 99.5%) cho các đặc trưng số.
3. Bayesian Smoothing (m0=10.0, C=0.033122) + Blom's INT -> target_normalized_gaussian ~ N(0, 1).
4. Tính Relative Z-Score trong nội bộ từng Creator:
   Z = (Score - Mean_u) / (Std_u + 1e-5), gán is_breakout = 1 khi Z >= 1.5.
5. Xuất:
   - dataset_with_breakout_labels.parquet
   - features_content_only.csv (18 cột nội dung)
   - features_full_fusion.csv (60 cột đầy đủ)
"""

import sys
import os
import numpy as np
import pandas as pd
import scipy.stats as stats

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def main():
    print("=" * 75)
    print(" [STAGE 1] TIỀN XỬ LÝ TARGET, GÁN NHÃN BREAKOUT & TÁCH BẢNG ĐẶC TRƯNG")
    print("=" * 75)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    in_parquet = os.path.join(base_dir, "data", "merged_7046_multimodal.parquet")
    if not os.path.exists(in_parquet):
        in_parquet = r"D:\DataGoc\merged_7046_multimodal.parquet"

    print(f"[*] Đang tải dữ liệu gốc từ: {in_parquet}")
    df = pd.read_parquet(in_parquet)
    initial_len = len(df)

    # 1. Lọc view < 100
    view_col = 'vid_nview' if 'vid_nview' in df.columns else 'view_count'
    df = df[df[view_col] >= 100].copy()
    print(f"[1/5] Lọc nhiễu view < 100: Loại bỏ {initial_len - len(df)} video (Còn lại: {len(df):,} video).")

    # 2. Winsorize đặc trưng số (0.5% - 99.5%)
    num_cols = ['duration_s', 'words_per_second', 'num_commercial_cues', 'hashtag_count',
                'user_nfollower', 'user_total_likes', 'user_nvideo']
    num_cols = [c for c in num_cols if c in df.columns]
    print(f"[2/5] Winsorization (0.5% - 99.5%) trên {len(num_cols)} cột số...")
    for col in num_cols:
        s = pd.to_numeric(df[col], errors='coerce')
        q05 = s.quantile(0.005)
        q995 = s.quantile(0.995)
        df[col] = np.clip(s, q05, q995)

    # 3. Bayesian Smoothing + Blom's INT
    print("[3/5] Áp dụng Bayesian Smoothing (m0=10.0, C=0.033122) & Blom's INT...")
    views = np.maximum(pd.to_numeric(df[view_col], errors='coerce').fillna(1).values, 1.0)
    likes = pd.to_numeric(df.get('vid_nlike', 0), errors='coerce').fillna(0).values
    comments = pd.to_numeric(df.get('vid_ncomment', 0), errors='coerce').fillna(0).values
    shares = pd.to_numeric(df.get('vid_nshare', 0), errors='coerce').fillna(0).values
    saves = pd.to_numeric(df.get('vid_nsave', 0), errors='coerce').fillna(0).values

    K = likes + comments + shares + saves
    N = views
    p_hat = K / N

    C = 0.033122
    m_0 = 10.0
    gamma = 25.0

    excess = np.maximum(0.0, p_hat - C)
    m_i = m_0 / (1.0 + gamma * (excess ** 2))
    smoothed_score = (K + m_i * C) / (N + m_i)
    df['bayesian_smoothed_score'] = smoothed_score

    # Blom's INT
    M = len(df)
    ranks = stats.rankdata(smoothed_score, method='average')
    prob_blom = (ranks - 0.375) / (M + 0.25)
    df['target_normalized_gaussian'] = stats.norm.ppf(prob_blom)
    print(f"  [✓] Target N(0,1) hoàn tất: Skewness = {stats.skew(df['target_normalized_gaussian']):+.4f}, Kurtosis = {stats.kurtosis(df['target_normalized_gaussian']):+.4f}")

    # 4. Relative Z-Score & is_breakout
    print("[4/5] Tính Within-Creator Relative Z-Score & gán nhãn is_breakout...")
    creator_col = 'user_name'
    raw_score = (K / N) * 100.0
    df['raw_engagement_rate'] = raw_score

    global_mean = float(raw_score.mean())
    global_std = float(raw_score.std())

    creator_stats = df.groupby(creator_col)['raw_engagement_rate'].agg(
        creator_mean='mean',
        creator_std='std',
        creator_count='count'
    ).reset_index()

    df = pd.merge(df, creator_stats, on=creator_col, how='left')

    # Cold-start handling
    is_cold = (df['creator_count'] <= 1) | (df['creator_std'].isna()) | (df['creator_std'] < 1e-5)
    df.loc[is_cold, 'creator_mean'] = global_mean
    df.loc[is_cold, 'creator_std'] = global_std

    df['relative_z_score'] = (df['raw_engagement_rate'] - df['creator_mean']) / (df['creator_std'] + 1e-5)
    df['is_breakout'] = (df['relative_z_score'] >= 1.5).astype(int)

    n_breakout = df['is_breakout'].sum()
    print(f"  [✓] Số video Breakout (Z >= 1.5): {n_breakout:,} ({n_breakout/len(df)*100:.2f}%)")

    # 5. Xuất các file theo yêu cầu
    print("[5/5] Đang xuất các file dữ liệu...")
    proc_dir = os.path.join(base_dir, "data", "processed")
    os.makedirs(proc_dir, exist_ok=True)

    # 1. dataset_with_breakout_labels.parquet
    out_parquet = os.path.join(proc_dir, "dataset_with_breakout_labels.parquet")
    df.to_parquet(out_parquet, index=False)
    # Mirror ra D:\DataGoc
    df.to_parquet(r"D:\DataGoc\dataset_with_breakout_labels.parquet", index=False)

    # 2. features_content_only.csv (18 cột nội dung sạch)
    content_cols = [
        'video_id', 'user_name',
        # Visual & Dựng phim
        'duration_s', 'video_pacing', 'has_visual_transition', 'num_frames_extracted',
        # Audio & Lời thoại
        'has_transcript', 'has_voice', 'has_background_music', 'audio_nature',
        'words_per_second', 'transcript_full', 'on_screen_text',
        # Thương mại & Cảm xúc
        'isAd', 'ad_sentiment', 'num_commercial_cues', 'first_ad_cue_time_ratio',
        # Hook 5s
        'hook'
    ]
    content_cols = [c for c in content_cols if c in df.columns]
    df_content = df[content_cols].copy()
    out_content = os.path.join(proc_dir, "features_content_only.csv")
    df_content.to_csv(out_content, index=False, encoding='utf-8-sig')
    df_content.to_csv(r"D:\DataGoc\features_content_only.csv", index=False, encoding='utf-8-sig')

    # 3. features_full_fusion.csv (60 cột)
    out_full = os.path.join(proc_dir, "features_full_fusion.csv")
    df.to_csv(out_full, index=False, encoding='utf-8-sig')
    df.to_csv(r"D:\DataGoc\features_full_fusion.csv", index=False, encoding='utf-8-sig')

    print(f"  [✓] Đã xuất thành công:")
    print(f"      1. {out_parquet} ({len(df):,} dòng)")
    print(f"      2. {out_content} ({df_content.shape[0]:,} dòng x {df_content.shape[1]} cột)")
    print(f"      3. {out_full} ({df.shape[0]:,} dòng x {df.shape[1]} cột)")
    print("=" * 75)

if __name__ == '__main__':
    main()
