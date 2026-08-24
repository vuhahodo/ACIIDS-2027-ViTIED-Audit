"""
Bước 1: Xây dựng biến mục tiêu Viral Score
Định nghĩa: kết hợp có trọng số các tín hiệu tương tác, chuẩn hóa theo log
và theo thời gian tồn tại (existtime) để so sánh công bằng giữa các video
có tuổi đời khác nhau tại thời điểm crawl.

SỬA ĐỔI (audit lần 2):
- vid_nshare có 14,75% giá trị thiếu THẬT trong streaming_data.csv (không phải lỗi
  parse K/M-suffix — cột đã là float64, giá trị thực sự là NaN trong file gốc).
  fillna(0) trước đây coi "thiếu dữ liệu" = "share bằng 0", làm sai lệch có hệ thống
  theo hướng thấp cho các video đó. Sửa: gắn cờ has_missing_share, dùng median-impute
  theo NHÓM (train-only) thay vì 0, và loại các dòng thiếu ở bước đánh giá cuối nếu
  cần độ sạch tuyệt đối (xem MISSING_SHARE_POLICY).
- vid_ncomment: đã xác minh cột này CÓ mặt, không null, phân phối hợp lý (train:
  median 37, max 7846) trong training_data.csv/streaming_data.csv thực tế đã dùng —
  không phải trường hợp cột rỗng toàn bộ. Trọng số ×5 vẫn có ý nghĩa với dữ liệu này.
- Thêm winsorize p99 cho weighted_engagement trước log1p, giảm ảnh hưởng mega-viral
  outlier (train: max view/hr = 149.286, p99.5 = 27.012 — chênh lệch 5.5 lần).
- existtime_hrs: dữ liệu thực tế có min=30.8h (stream)/40.4h (train), không có video
  <24h, nên rủi ro "tỷ lệ tương tác bất thường ở video quá mới" không áp dụng cho tập
  này — vẫn giữ ngưỡng MIN_EXISTTIME_HRS=24 tường minh và audit log để phát hiện nếu
  dữ liệu tương lai có video trẻ hơn.
"""
import pandas as pd
import numpy as np

MIN_EXISTTIME_HRS = 24.0  # video trẻ hơn ngưỡng này bị gắn cờ (không tự động loại)
WINSOR_PCTL = 99.0        # cắt đuôi phân phối weighted_engagement tại percentile này (fit trên train)

def load_data():
    train = pd.read_csv('/home/claude/viralscore/data/training_data.csv')
    stream = pd.read_csv('/home/claude/viralscore/data/streaming_data.csv')
    return train, stream

def build_viral_score(df, weights=None, winsor_cap=None, fit_winsor=False):
    """
    Viral Score = weighted engagement rate per hour of exposure, winsorized, log-scaled.

    weights: dict với 5 khóa view/like/comment/share/save. Mặc định (1,3,5,7,4) —
             lựa chọn thủ công dựa trên lập luận "chi phí hành động", CHƯA có cơ sở
             thực nghiệm. Xem 01b_weight_sensitivity.py để kiểm định độ nhạy.
    winsor_cap: giá trị percentile-99 của weighted_engagement, PHẢI được tính trên
                train và truyền vào khi xử lý stream (leakage-safe: không tính lại
                percentile trên chính stream).
    fit_winsor: True khi gọi trên train (tính và trả về winsor_cap mới);
                False khi gọi trên stream (dùng winsor_cap đã tính từ train).
    """
    if weights is None:
        weights = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}

    df = df.copy()
    for c in ['vid_nview','vid_nlike','vid_nshare','vid_nsave','vid_ncomment','vid_existtime_hrs']:
        df[c] = pd.to_numeric(df[c], errors='coerce')

    # --- Audit missing vid_nshare thay vì âm thầm fillna(0) ---
    df['has_missing_share'] = df['vid_nshare'].isna().astype(int)
    missing_pct = df['has_missing_share'].mean() * 100
    if missing_pct > 0:
        print(f"  [audit] vid_nshare thiếu {missing_pct:.2f}% dòng — dùng median-impute train-only, gắn cờ has_missing_share")

    df['vid_nsave'] = df['vid_nsave'].fillna(0)      # nsave: thiếu thực sự hiếm, giữ fillna(0)
    df['vid_ncomment'] = df['vid_ncomment'].fillna(0)

    # --- Audit video quá mới (chỉ cảnh báo, không tự loại — dữ liệu thực tế không có) ---
    n_young = (df['vid_existtime_hrs'] < MIN_EXISTTIME_HRS).sum()
    if n_young > 0:
        print(f"  [audit] {n_young} video có existtime_hrs < {MIN_EXISTTIME_HRS}h — cân nhắc loại trước khi dùng")
    df['is_young_video'] = (df['vid_existtime_hrs'] < MIN_EXISTTIME_HRS).astype(int)

    return df, weights

def finalize_viral_score(df, weights, share_impute_value, winsor_cap=None, fit_winsor=False):
    """Áp dụng impute (train-only fitted), tính weighted_engagement, winsorize, log1p."""
    df = df.copy()
    df['vid_nshare'] = df['vid_nshare'].fillna(share_impute_value)

    weighted_engagement = (
        weights['view'] * df['vid_nview'] +
        weights['like'] * df['vid_nlike'] +
        weights['comment'] * df['vid_ncomment'] +
        weights['share'] * df['vid_nshare'] +
        weights['save'] * df['vid_nsave']
    )

    if fit_winsor:
        winsor_cap = np.percentile(weighted_engagement.dropna(), WINSOR_PCTL)
        print(f"  [winsorize] cap tại p{WINSOR_PCTL} (train) = {winsor_cap:.1f}")
    n_capped = (weighted_engagement > winsor_cap).sum()
    if n_capped > 0:
        print(f"  [winsorize] {n_capped} dòng ({n_capped/len(df)*100:.2f}%) bị cắt về cap")
    weighted_engagement = weighted_engagement.clip(upper=winsor_cap)

    exposure_hrs = df['vid_existtime_hrs'].clip(lower=1.0)
    rate_per_hour = weighted_engagement / exposure_hrs
    df['viral_score'] = np.log1p(rate_per_hour)
    return df, winsor_cap

if __name__ == '__main__':
    train, stream = load_data()

    train, weights = build_viral_score(train)
    stream, _ = build_viral_score(stream)

    # median share (train-only) dùng để impute cả train và stream — leakage-safe
    share_median_train = train['vid_nshare'].median()
    print(f"\n[impute] Median vid_nshare (train, dùng cho cả train+stream) = {share_median_train}")

    train, winsor_cap = finalize_viral_score(train, weights, share_median_train, fit_winsor=True)
    stream, _ = finalize_viral_score(stream, weights, share_median_train, winsor_cap=winsor_cap, fit_winsor=False)

    print("\n=== Viral Score (train) ===")
    print(train['viral_score'].describe())
    print()
    print("=== Viral Score (streaming) ===")
    print(stream['viral_score'].describe())
    print()
    print(f"Video cờ has_missing_share — train: {train['has_missing_share'].sum()}, stream: {stream['has_missing_share'].sum()}")
    print(f"Video cờ is_young_video   — train: {train['is_young_video'].sum()}, stream: {stream['is_young_video'].sum()}")

    train.to_csv('/home/claude/viralscore/data/train_with_target.csv', index=False)
    stream.to_csv('/home/claude/viralscore/data/stream_with_target.csv', index=False)
    print("\nSaved.")

