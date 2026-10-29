#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
features.py
-----------
Module trích xuất và biến đổi các bộ đặc trưng theo thiết kế nghiên cứu:
- Set A: Video Metadata & Posting Time (Baseline)
- Set B: Set A + TF-IDF/SVD Caption & Hashtag Text
- Set C: Set B + Creator Profile & History Signals
- Set D: Set C + Multimodal AI Features (WhisperX Transcript, Pacing, isAd, Transitions, Audio, Sentiment)
"""

import sys
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

class FeatureExtractor:
    def __init__(self, feature_set: str = "SetD", n_svd_components: int = 10):
        self.feature_set = feature_set
        self.n_svd_components = n_svd_components
        self.fitted = False

        # Transformers (fit solely on training data per-fold to prevent leakage)
        self.caption_tfidf = None
        self.caption_svd = None
        self.hashtag_tfidf = None
        self.hashtag_svd = None
        self.medians = {}

    def _prepare_metadata_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trích xuất 9 đặc trưng Metadata cơ bản (Set A)."""
        feats = pd.DataFrame(index=df.index)

        feats['duration_sec'] = pd.to_numeric(df.get('vid_duration_sec', 0), errors='coerce').fillna(0)
        feats['post_hour'] = pd.to_numeric(df.get('post_hour', 12), errors='coerce').fillna(12)
        feats['post_day_int'] = pd.to_numeric(df.get('post_day_int', 0), errors='coerce').fillna(0)
        feats['is_weekend'] = feats['post_day_int'].isin([5, 6]).astype(int)
        
        feats['music_nused_log'] = np.log1p(pd.to_numeric(df.get('music_nused', 0), errors='coerce').fillna(0))
        feats['music_originality'] = pd.to_numeric(df.get('music_originality', 0), errors='coerce').fillna(0).astype(int)
        feats['hashtag_count'] = pd.to_numeric(df.get('hashtag_count', 0), errors='coerce').fillna(0)

        feats['user_nfollower_log'] = np.log1p(pd.to_numeric(df.get('user_nfollower', 0), errors='coerce').fillna(0))
        feats['user_total_likes_log'] = np.log1p(pd.to_numeric(df.get('user_total_likes', 0), errors='coerce').fillna(0))
        feats['user_nvideo'] = pd.to_numeric(df.get('user_nvideo', 0), errors='coerce').fillna(0)

        return feats

    def _prepare_creator_history_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trích xuất các đặc trưng mở rộng về Creator Profile & Engagement Ratios (Set C)."""
        feats = pd.DataFrame(index=df.index)
        followers = pd.to_numeric(df.get('user_nfollower', 1), errors='coerce').fillna(1)
        likes = pd.to_numeric(df.get('user_total_likes', 0), errors='coerce').fillna(0)
        videos = pd.to_numeric(df.get('user_nvideo', 1), errors='coerce').fillna(1)

        feats['like_per_follower'] = likes / np.maximum(followers, 1.0)
        feats['like_per_video'] = likes / np.maximum(videos, 1.0)
        feats['video_per_follower'] = videos / np.maximum(followers, 1.0)
        
        # Creator size tier
        feats['is_sub_nano'] = (followers < 1000).astype(int)
        feats['is_nano'] = ((followers >= 1000) & (followers < 10000)).astype(int)
        feats['is_micro'] = ((followers >= 10000) & (followers < 50000)).astype(int)
        feats['is_mid'] = (followers >= 50000).astype(int)

        return feats

    def _prepare_multimodal_ai_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trích xuất 27 Đặc trưng Multimodal AI sâu (Set D)."""
        feats = pd.DataFrame(index=df.index)

        # 1. Kích thước & Tốc độ phát âm
        feats['ai_duration_s'] = pd.to_numeric(df.get('duration_s', 0.0), errors='coerce').fillna(0.0)
        feats['words_per_second'] = pd.to_numeric(df.get('words_per_second', 0.0), errors='coerce').fillna(0.0)

        # 2. Cờ âm thanh và lời thoại (WhisperX)
        feats['has_transcript'] = df.get('has_transcript', False).astype(int)
        feats['has_voice'] = df.get('has_voice', False).astype(int)
        feats['has_background_music'] = df.get('has_background_music', False).astype(int)
        feats['has_visual_transition'] = df.get('has_visual_transition', False).astype(int)

        # 3. Nhận diện Quảng cáo AI (Ad & Commercial Cues)
        feats['is_ad'] = df.get('isAd', False).fillna(False).astype(int)
        feats['num_commercial_cues'] = pd.to_numeric(df.get('num_commercial_cues', 0), errors='coerce').fillna(0)
        feats['first_ad_cue_time_ratio'] = pd.to_numeric(df.get('first_ad_cue_time_ratio', -1.0), errors='coerce').fillna(-1.0)

        # 4. Nhịp độ video (One-hot encoding)
        pacing = df.get('video_pacing', 'medium').astype(str)
        feats['pacing_slow'] = (pacing == 'slow_static').astype(int)
        feats['pacing_medium'] = (pacing == 'medium').astype(int)
        feats['pacing_fast'] = (pacing == 'fast_cut').astype(int)

        # 5. Sắc thái cảm xúc (Sentiment)
        sentiment = df.get('ad_sentiment', 'none').astype(str)
        feats['sentiment_promotional'] = (sentiment == 'promotional').astype(int)
        feats['sentiment_neutral'] = (sentiment == 'neutral_review').astype(int)
        feats['sentiment_negative'] = (sentiment == 'negative_warning').astype(int)
        feats['sentiment_none'] = (sentiment == 'none').astype(int)

        # 6. Bản chất âm thanh (Audio nature)
        audio = df.get('audio_nature', 'speech_clear').astype(str)
        feats['audio_speech_clear'] = (audio == 'speech_clear').astype(int)
        feats['audio_music_dominant'] = (audio == 'music_dominant').astype(int)
        feats['audio_mixed'] = (audio.str.contains('mix|ambient', case=False)).astype(int)

        return feats

    def fit_transform(self, df_train: pd.DataFrame) -> np.ndarray:
        """Học các bộ chuyển đổi (SVD, TF-IDF) từ tập huấn luyện và biến đổi."""
        self.fitted = True
        X_parts = []

        # 1. Base Set A
        df_a = self._prepare_metadata_features(df_train)
        X_parts.append(df_a)

        # 2. Text Features (Set B, C, D)
        if self.feature_set in ["SetB", "SetC", "SetD"]:
            try:
                from sklearn.feature_extraction.text import TfidfVectorizer
                from sklearn.decomposition import TruncatedSVD

                # Caption SVD
                captions = df_train.get('vid_caption', '').fillna('').astype(str).values
                self.caption_tfidf = TfidfVectorizer(max_features=1000, ngram_range=(1, 2))
                self.caption_svd = TruncatedSVD(n_components=self.n_svd_components, random_state=42)

                cap_tfidf = self.caption_tfidf.fit_transform(captions)
                cap_svd = self.caption_svd.fit_transform(cap_tfidf)
                df_cap_svd = pd.DataFrame(cap_svd, index=df_train.index, columns=[f"cap_svd_{i}" for i in range(self.n_svd_components)])
                X_parts.append(df_cap_svd)

                # Hashtag SVD
                hashtags = df_train.get('vid_hashtags_normalized', '').fillna('').astype(str).values
                self.hashtag_tfidf = TfidfVectorizer(max_features=500)
                self.hashtag_svd = TruncatedSVD(n_components=self.n_svd_components, random_state=42)

                tag_tfidf = self.hashtag_tfidf.fit_transform(hashtags)
                tag_svd = self.hashtag_svd.fit_transform(tag_tfidf)
                df_tag_svd = pd.DataFrame(tag_svd, index=df_train.index, columns=[f"tag_svd_{i}" for i in range(self.n_svd_components)])
                X_parts.append(df_tag_svd)
            except ImportError:
                print("[!] Cảnh báo: scikit-learn chưa được cài đặt. Bỏ qua TF-IDF/SVD.")

        # 3. Creator Profile & History (Set C, D)
        if self.feature_set in ["SetC", "SetD"]:
            df_c = self._prepare_creator_history_features(df_train)
            X_parts.append(df_c)

        # 4. Multimodal AI Content (Set D)
        if self.feature_set == "SetD":
            df_d = self._prepare_multimodal_ai_features(df_train)
            X_parts.append(df_d)

        X = pd.concat(X_parts, axis=1)
        # Lưu median để fillna trong tập test
        self.medians = X.median(numeric_only=True).to_dict()
        return X.fillna(self.medians).values

    def transform(self, df_val: pd.DataFrame) -> np.ndarray:
        """Áp dụng các bộ chuyển đổi đã học lên tập kiểm thử (validation)."""
        if not self.fitted:
            raise RuntimeError("Cần gọi fit_transform trước khi gọi transform!")

        X_parts = []

        # 1. Base Set A
        df_a = self._prepare_metadata_features(df_val)
        X_parts.append(df_a)

        # 2. Text Features
        if self.feature_set in ["SetB", "SetC", "SetD"] and self.caption_tfidf is not None:
            captions = df_val.get('vid_caption', '').fillna('').astype(str).values
            cap_tfidf = self.caption_tfidf.transform(captions)
            cap_svd = self.caption_svd.transform(cap_tfidf)
            df_cap_svd = pd.DataFrame(cap_svd, index=df_val.index, columns=[f"cap_svd_{i}" for i in range(self.n_svd_components)])
            X_parts.append(df_cap_svd)

            hashtags = df_val.get('vid_hashtags_normalized', '').fillna('').astype(str).values
            tag_tfidf = self.hashtag_tfidf.transform(hashtags)
            tag_svd = self.hashtag_svd.transform(tag_tfidf)
            df_tag_svd = pd.DataFrame(tag_svd, index=df_val.index, columns=[f"tag_svd_{i}" for i in range(self.n_svd_components)])
            X_parts.append(df_tag_svd)

        # 3. Creator Profile
        if self.feature_set in ["SetC", "SetD"]:
            df_c = self._prepare_creator_history_features(df_val)
            X_parts.append(df_c)

        # 4. Multimodal AI Content
        if self.feature_set == "SetD":
            df_d = self._prepare_multimodal_ai_features(df_val)
            X_parts.append(df_d)

        X = pd.concat(X_parts, axis=1)
        return X.fillna(self.medians).values
