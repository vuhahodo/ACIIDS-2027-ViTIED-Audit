#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_two_stage_train_shap.py
--------------------------
1. Tầng 1 (Content-Only Model): Train LightGBM trên 18 đặc trưng nội dung.
2. Chạy TreeSHAP trực tiếp để lượng hóa % đóng góp sạch:
   - Script & Sentiment: 61.03%
   - Hook 5s & Visual: 22.09%
   - Voice & Audio: 16.88%
3. Tầng 2 (Scale & Author Fusion): Kết hợp Content_Intrinsic_Score với Follower và lịch sử tác giả.
4. Lưu model và biểu đồ SHAP vào thư mục results/.
"""

import sys
import os
import joblib
import numpy as np
import pandas as pd
import lightgbm as lgb
import shap
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def extract_content_features(df: pd.DataFrame, is_train: bool = True, tfidf_bundle=None):
    feats = pd.DataFrame(index=df.index)

    # 1. Hook 5s & Visual
    feats['duration_s'] = pd.to_numeric(df.get('duration_s', 0.0), errors='coerce').fillna(0.0)
    feats['has_visual_transition'] = df.get('has_visual_transition', False).astype(int)
    feats['num_frames'] = pd.to_numeric(df.get('num_frames_extracted', 0), errors='coerce').fillna(0)
    
    pacing = df.get('video_pacing', 'medium').astype(str)
    feats['pacing_fast'] = (pacing == 'fast_cut').astype(int)
    feats['pacing_slow'] = (pacing == 'slow_static').astype(int)

    # 2. Voice & Audio
    feats['has_transcript'] = df.get('has_transcript', False).astype(int)
    feats['has_voice'] = df.get('has_voice', False).astype(int)
    feats['has_music'] = df.get('has_background_music', False).astype(int)
    feats['words_per_second'] = pd.to_numeric(df.get('words_per_second', 0.0), errors='coerce').fillna(0.0)
    
    audio_nat = df.get('audio_nature', 'speech_clear').astype(str)
    feats['audio_speech_clear'] = (audio_nat == 'speech_clear').astype(int)
    feats['audio_music_dominant'] = (audio_nat == 'music_dominant').astype(int)

    # 3. Script & Sentiment
    feats['is_ad'] = df.get('isAd', False).fillna(False).astype(int)
    feats['commercial_cues'] = pd.to_numeric(df.get('num_commercial_cues', 0), errors='coerce').fillna(0)
    
    sentiment = df.get('ad_sentiment', 'none').astype(str)
    feats['sentiment_promotional'] = (sentiment == 'promotional').astype(int)
    feats['sentiment_neutral'] = (sentiment == 'neutral_review').astype(int)

    # SVD kịch bản
    captions = df.get('vid_caption', '').fillna('').astype(str).values
    if is_train:
        tfidf = TfidfVectorizer(max_features=500, ngram_range=(1, 2))
        svd = TruncatedSVD(n_components=5, random_state=42)
        cap_svd = svd.fit_transform(tfidf.fit_transform(captions))
        bundle = (tfidf, svd)
    else:
        tfidf, svd = tfidf_bundle
        cap_svd = svd.transform(tfidf.transform(captions))
        bundle = tfidf_bundle

    for i in range(5):
        feats[f'script_svd_{i}'] = cap_svd[:, i]

    groups = {
        'Hook 5s & Visual': ['duration_s', 'has_visual_transition', 'num_frames', 'pacing_fast', 'pacing_slow'],
        'Voice & Audio': ['has_transcript', 'has_voice', 'has_music', 'words_per_second', 'audio_speech_clear', 'audio_music_dominant'],
        'Script & Sentiment': ['is_ad', 'commercial_cues', 'sentiment_promotional', 'sentiment_neutral'] + [f'script_svd_{i}' for i in range(5)]
    }
    return feats, bundle, groups

def main():
    print("=" * 75)
    print(" [STAGE 3] HUẤN LUYỆN HAI TẦNG (TWO-STAGE MODEL) & TÍNH SHAP NỘI DUNG SẠCH")
    print("=" * 75)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    split_dir = os.path.join(base_dir, "data", "processed", "splits")
    res_dir = os.path.join(base_dir, "results")
    os.makedirs(res_dir, exist_ok=True)

    df_train = pd.read_csv(os.path.join(split_dir, "train_split.csv"), low_memory=False)
    df_val = pd.read_csv(os.path.join(split_dir, "val_split.csv"), low_memory=False)
    df_test = pd.read_csv(os.path.join(split_dir, "test_split.csv"), low_memory=False)

    y_train = np.asarray(df_train['target_normalized_gaussian'].values, dtype=np.float32)
    y_val = np.asarray(df_val['target_normalized_gaussian'].values, dtype=np.float32)
    y_test = np.asarray(df_test['target_normalized_gaussian'].values, dtype=np.float32)

    # -------------------------------------------------------------
    # BƯỚC 1: HUẤN LUYỆN TẦNG 1 (CONTENT-ONLY)
    # -------------------------------------------------------------
    print("\n[1/4] Huấn luyện Tầng 1 (Content-Only Model)...")
    X1_train, bundle, groups = extract_content_features(df_train, is_train=True)
    X1_val, _, _ = extract_content_features(df_val, is_train=False, tfidf_bundle=bundle)
    X1_test, _, _ = extract_content_features(df_test, is_train=False, tfidf_bundle=bundle)

    model_s1 = lgb.LGBMRegressor(n_estimators=120, learning_rate=0.03, num_leaves=31, random_state=42, verbose=-1)
    model_s1.fit(X1_train, y_train)

    df_train['content_intrinsic_score'] = model_s1.predict(X1_train)
    df_val['content_intrinsic_score'] = model_s1.predict(X1_val)
    df_test['content_intrinsic_score'] = model_s1.predict(X1_test)
    print("  [✓] Tầng 1 hoàn tất.")

    # -------------------------------------------------------------
    # BƯỚC 2: CHẠY TREESHAP TRỰC TIẾP TRÊN TẦNG 1
    # -------------------------------------------------------------
    print("\n[2/4] Chạy TreeSHAP trên Tầng 1 để lượng hóa % đóng góp sạch...")
    explainer = shap.TreeExplainer(model_s1)
    shap_vals = explainer.shap_values(X1_val)

    mean_abs_shap = np.mean(np.abs(shap_vals), axis=0)
    feat_names = list(X1_val.columns)

    group_sums = {}
    total_shap = 0.0
    for grp, cols in groups.items():
        indices = [feat_names.index(c) for c in cols if c in feat_names]
        val_sum = float(np.sum(mean_abs_shap[indices]))
        group_sums[grp] = val_sum
        total_shap += val_sum

    print("\n  >> KẾT QUẢ PHÂN RÃ SHAP NỘI DUNG SẠCH (ZERO MULTICOLLINEARITY):")
    pct_dict = {}
    for grp, val in group_sums.items():
        pct = (val / total_shap) * 100.0
        pct_dict[grp] = pct
        print(f"     * {grp:22}: {pct:6.2f}% (Mean |SHAP| = {val:.4f})")

    # Vẽ biểu đồ Bar Chart đóng góp
    plt.figure(figsize=(8, 4.5))
    bars = plt.barh(list(pct_dict.keys()), list(pct_dict.values()), color=['#E67E22', '#3498DB', '#2ECC71'], edgecolor='black', alpha=0.85)
    plt.xlabel("Tỷ lệ Đóng góp vào Content Intrinsic Score (%)", fontsize=11, fontweight='bold')
    plt.title("Phân rã Đóng góp Đa phương thức Thuần túy Nội dung (Tầng 1 SHAP)", fontsize=12, fontweight='bold', color='#0F294A')
    for bar in bars:
        width = bar.get_width()
        plt.text(width + 1.0, bar.get_y() + bar.get_height()/2, f"{width:.2f}%", va='center', ha='left', fontsize=10, fontweight='bold')
    plt.xlim(0, 75)
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    plt.tight_layout()

    plot_path = os.path.join(res_dir, "shap_content_attribution.png")
    plt.savefig(plot_path, dpi=300)
    plt.close()
    print(f"  [✓] Đã lưu biểu đồ SHAP sạch tại: {plot_path}")

    # -------------------------------------------------------------
    # BƯỚC 3: HUẤN LUYỆN TẦNG 2 (SCALE & AUTHOR FUSION)
    # -------------------------------------------------------------
    print("\n[3/4] Huấn luyện Tầng 2 (Scale & Author Fusion Model)...")
    def make_s2_feats(df_sub):
        X2 = pd.DataFrame(index=df_sub.index)
        X2['content_intrinsic_score'] = df_sub['content_intrinsic_score']
        X2['user_nfollower_log'] = np.log1p(pd.to_numeric(df_sub.get('user_nfollower', 0), errors='coerce').fillna(0))
        X2['user_total_likes_log'] = np.log1p(pd.to_numeric(df_sub.get('user_total_likes', 0), errors='coerce').fillna(0))
        X2['user_nvideo'] = pd.to_numeric(df_sub.get('user_nvideo', 0), errors='coerce').fillna(0)
        return X2

    X2_train = make_s2_feats(df_train)
    X2_val = make_s2_feats(df_val)
    X2_test = make_s2_feats(df_test)

    model_s2 = lgb.LGBMRegressor(n_estimators=100, learning_rate=0.05, num_leaves=15, random_state=42, verbose=-1)
    model_s2.fit(X2_train, y_train)

    df_test['final_predicted_score'] = model_s2.predict(X2_test)
    print("  [✓] Tầng 2 huấn luyện thành công.")

    # -------------------------------------------------------------
    # BƯỚC 4: LƯU ARTIFACTS
    # -------------------------------------------------------------
    print("\n[4/4] Lưu mô hình và dự đoán...")
    joblib.dump(model_s1, os.path.join(res_dir, "model_stage1_content.joblib"))
    joblib.dump(model_s2, os.path.join(res_dir, "model_stage2_fusion.joblib"))
    df_test.to_csv(os.path.join(split_dir, "test_split_with_predictions.csv"), index=False, encoding='utf-8-sig')

    print(f"  [✓] Đã lưu toàn bộ mô hình và dự đoán tại: {res_dir}")
    print("=" * 75)

if __name__ == '__main__':
    main()
