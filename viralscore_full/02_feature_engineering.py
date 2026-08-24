"""
Bước 2: Feature Engineering
Feature Set A: metadata thuần (creator, video, music, thời gian đăng)
Feature Set B: Set A + tín hiệu văn bản (TF-IDF/SVD trên caption + hashtag)

Nguyên tắc chống rò rỉ dữ liệu (leakage-safe):
- Không dùng bất kỳ cột nào phái sinh trực tiếp từ vid_nview/like/share/save/comment
  (đây là input để tính target, dùng lại sẽ gây leakage tuyệt đối)
- TF-IDF/SVD chỉ fit trên tập train, transform sang streaming
- music_nused giữ nguyên giá trị snapshot tại thời điểm scrape (đã có sẵn trong data,
  không tổng hợp lại theo thời gian thực -> chấp nhận là đặc trưng tĩnh của bài nhạc)
"""
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
import re
import ast

RANDOM_STATE = 42

def parse_duration_to_sec(x):
    # vid_duration_sec already exists and is reliable; keep as fallback parser
    try:
        return float(x)
    except Exception:
        return np.nan

def safe_list_len(x):
    if pd.isna(x):
        return 0
    try:
        val = ast.literal_eval(x) if isinstance(x, str) and x.startswith('[') else x
        if isinstance(val, list):
            return len(val)
    except Exception:
        pass
    return len(str(x).split(',')) if str(x).strip() else 0

def build_feature_set_a(df):
    """Metadata-only features. Creator-history features (follower count, total likes,
    like/follower ratio) are deliberately EXCLUDED to ensure fair, creator-agnostic
    virality prediction based on content/posting characteristics only — not on
    account size, which would otherwise dominate the signal and bias the model
    toward large accounts regardless of content quality."""
    df = df.copy()
    feats = pd.DataFrame(index=df.index)

    # NOTE: Creator Influence features (user_nfollower, user_total_likes,
    # log_user_nfollower, log_user_total_likes, user_like_per_follower) removed
    # by design — see docstring above.

    # Video technical
    feats['vid_duration_sec'] = pd.to_numeric(df['vid_duration_sec'], errors='coerce')

    # Music signals
    feats['music_nused'] = pd.to_numeric(df['music_nused'], errors='coerce')
    feats['log_music_nused'] = np.log1p(feats['music_nused'])
    feats['music_originality'] = df['music_originality'].map({True: 1, False: 0, 'True': 1, 'False': 0}).fillna(0)

    # Timing
    feats['post_hour'] = pd.to_numeric(df['post_hour'], errors='coerce')
    day_map = {'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6}
    feats['post_day_num'] = df['post_day'].map(day_map)
    feats['is_weekend'] = feats['post_day_num'].isin([5,6]).astype(int)
    feats['post_hour_sin'] = np.sin(2*np.pi*feats['post_hour']/24)
    feats['post_hour_cos'] = np.cos(2*np.pi*feats['post_hour']/24)

    return feats

def _fit_transform_text_svd(text_train, text_stream, index_train, index_stream,
                             prefix, n_components, max_features=500, min_df=3):
    """Fit TF-IDF + TruncatedSVD on a single text channel (train only), transform stream.
    Returns (train_df, stream_df) with columns '{prefix}_svd_0..n'."""
    tfidf = TfidfVectorizer(max_features=max_features, min_df=min_df, token_pattern=r"[^\s,']+")
    tfidf_train = tfidf.fit_transform(text_train)
    tfidf_stream = tfidf.transform(text_stream)

    n_comp = min(n_components, tfidf_train.shape[1] - 1, tfidf_train.shape[0] - 1)
    svd = TruncatedSVD(n_components=n_comp, random_state=RANDOM_STATE)
    svd_train = svd.fit_transform(tfidf_train)
    svd_stream = svd.transform(tfidf_stream)

    cols = [f'{prefix}_svd_{i}' for i in range(n_comp)]
    train_df = pd.DataFrame(svd_train, columns=cols, index=index_train)
    stream_df = pd.DataFrame(svd_stream, columns=cols, index=index_stream)

    print(f"[{prefix}] TF-IDF vocab size: {len(tfidf.vocabulary_)}, SVD components: {n_comp}, "
          f"explained variance: {svd.explained_variance_ratio_.sum():.3f}")

    return train_df, stream_df

def build_feature_set_b(df_train, df_stream, feats_train_a, feats_stream_a, n_components=10):
    """Set A + TF-IDF/SVD text signals from caption and hashtags, fit as two SEPARATE
    channels (caption_svd_*, hashtag_svd_*) so their predictive contribution can be
    distinguished, matching the caption/hashtag grouping used in the paper's SHAP
    analysis. Each channel gets its own TF-IDF vocabulary and SVD, fit on train only.
    n_components is per channel (default 10+10=20, same total dimensionality as the
    previous single-channel version)."""
    caption_train = df_train['vid_desc_clean'].fillna('')
    caption_stream = df_stream['vid_desc_clean'].fillna('')
    hashtag_train = df_train['vid_hashtags_normalized'].fillna('')
    hashtag_stream = df_stream['vid_hashtags_normalized'].fillna('')

    caption_train_df, caption_stream_df = _fit_transform_text_svd(
        caption_train, caption_stream, feats_train_a.index, feats_stream_a.index,
        prefix='caption', n_components=n_components
    )
    hashtag_train_df, hashtag_stream_df = _fit_transform_text_svd(
        hashtag_train, hashtag_stream, feats_train_a.index, feats_stream_a.index,
        prefix='hashtag', n_components=n_components
    )

    feats_train_b = pd.concat([feats_train_a, caption_train_df, hashtag_train_df], axis=1)
    feats_stream_b = pd.concat([feats_stream_a, caption_stream_df, hashtag_stream_df], axis=1)

    return feats_train_b, feats_stream_b

if __name__ == '__main__':
    train = pd.read_csv('d:/NCKH/DEFI2/data/train_with_target.csv')
    stream = pd.read_csv('d:/NCKH/DEFI2/data/stream_with_target.csv')

    feats_train_a = build_feature_set_a(train)
    feats_stream_a = build_feature_set_a(stream)

    feats_train_b, feats_stream_b = build_feature_set_b(train, stream, feats_train_a, feats_stream_a)

    print("\nFeature Set A shape:", feats_train_a.shape)
    print("Feature Set B shape:", feats_train_b.shape)
    print("\nSet A columns:", list(feats_train_a.columns))

    feats_train_a.to_csv('d:/NCKH/DEFI2/data/feats_train_a.csv', index=False)
    feats_stream_a.to_csv('d:/NCKH/DEFI2/data/feats_stream_a.csv', index=False)
    feats_train_b.to_csv('d:/NCKH/DEFI2/data/feats_train_b.csv', index=False)
    feats_stream_b.to_csv('d:/NCKH/DEFI2/data/feats_stream_b.csv', index=False)
    print("\nSaved feature sets.")
