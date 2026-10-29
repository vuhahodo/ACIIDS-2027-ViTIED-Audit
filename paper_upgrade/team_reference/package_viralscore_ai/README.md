---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/package-viralscore-ai/readme
title: README
type: note
---

# 🚀 TikTok Viral Score AI: End-to-End Multimodal Prediction Pipeline

> **Khung huấn luyện AI dự đoán độ lan truyền (Viral Score) của video ngắn TikTok dựa trên Siêu dữ liệu & Đặc trưng Đa phương thức (Multimodal AI: WhisperX Transcript, Video Pacing, isAd, Sentiment, Transitions).**

Dự án này được thiết kế và đóng gói sẵn sàng để **bất kỳ ai (kể cả người chưa từng học AI/Machine Learning)** cũng có thể tự chạy thử nghiệm, tái lập kết quả thực nghiệm và lấy số liệu đưa vào các bài báo khoa học.

---

## 📌 1. Cấu Trúc Thư Mục

```text
TikTok_ViralScore_AI/
│
├── data/
│   ├── DATASET_EXPLANATION.md        # Giải trình chi tiết phễu lọc 7,046 -> 7,001 video
│   ├── raw/                          # 2 file dữ liệu thô gốc (5,819 Train + 1,227 Streaming)
│   └── processed/
│       ├── dataset_7046_full_unfiltered.parquet / .csv # Toàn bộ 7,046 video gốc đầy đủ
│       ├── dataset_with_breakout_labels.parquet / .csv # Tập 7,001 video chuẩn hóa Gauss & Breakout
│       ├── features_content_only.csv # 18 đặc trưng thuần nội dung (Visual, Audio, Script)
│       ├── features_full_fusion.csv  # 68 đặc trưng đa phương thức toàn diện
│       └── splits/                   # Chia Creator-Disjoint 70/15/15 (train, val, test)
│
├── src/
│   ├── 01_preprocess_and_label.py    # Bước 1: Bayesian Smoothing + INT Gauss + Relative Z-score
│   ├── 02_split_creator_disjoint.py  # Bước 2: Phân chia 70/15/15 chống rò rỉ tác giả 100%
│   ├── 03_two_stage_train_shap.py    # Bước 3: Huấn luyện 2 tầng + Chạy SHAP sạch
│   ├── 04_evaluate_and_benchmark.py  # Bước 4: Đánh giá xếp hạng (Spearman, Kendall, NDCG@5)
│   ├── dataset.py / features.py      # Module trích xuất và xử lý dữ liệu
│   └── models.py / metrics.py        # Module mô hình và đo lường
│
├── results/                          # Biểu đồ SHAP, trọng số mô hình và báo cáo JSON
├── run_pipeline.py                   # Master Runner chạy toàn bộ 4 bước chỉ trong 1 lệnh
├── run_pipeline.bat                  # File chạy 1-click trên Windows
├── requirements.txt                  # Thư viện phụ thuộc
├── .gitignore                        # Cấu hình bỏ qua file tạm khi đẩy GitHub
└── README.md                         # Hướng dẫn chi tiết sử dụng
```

---

## ⚡ 2. Cài Đặt Nhanh (Dành cho người mới bắt đầu)

### Bước 1: Mở Terminal / PowerShell và di chuyển vào thư mục:
```bash
cd TikTok_ViralScore_AI
```

### Bước 2: Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

*(Nếu dùng Windows, bạn chỉ cần **click đúp chuột vào file `run_pipeline.bat`**, hệ thống sẽ tự động cài đặt và chạy thử nghiệm).*

---

## 🎯 3. Hướng Dẫn Chạy Huấn Luyện AI (Chỉ với 1 dòng lệnh)

### Cách 1: Chạy mô hình mặc định (Khuyên dùng)
Chạy thuật toán **LightGBM** trên bộ đặc trưng đột phá **Multimodal AI (Set D)**:
```bash
python train.py
```

### Cách 2: Tùy biến Thuật toán & Bộ đặc trưng
Bạn có thể tự do lựa chọn mô hình và bộ feature muốn thử nghiệm:
```bash
# Chạy Random Forest với bộ đặc trưng Set C (Creator History):
python train.py --model random_forest --feature_set SetC

# Chạy CatBoost với bộ đặc trưng Multimodal AI (Set D):
python train.py --model catboost --feature_set SetD

# Chạy XGBoost với bộ đặc trưng cơ bản (Set A):
python train.py --model xgboost --feature_set SetA
```

### Cách 3: Chạy TOÀN BỘ ma trận thực nghiệm cho bài báo
Lệnh này sẽ tự động chạy tất cả các mô hình trên tất cả các bộ đặc trưng và xuất ra **Bảng kết quả tổng hợp** chuẩn học thuật:
```bash
python train.py --model all --feature_set all
```

---

## 🔬 4. Ý Nghĩa Của 4 Bộ Đặc Trưng (Progressive Feature Sets)

Pipeline được xây dựng theo phương pháp nghiên cứu khoa học kiểm soát biến (Ablation Study):

* **Set A (Metadata Baseline - 9 features):**
  * Thời lượng video, giờ đăng, thứ đăng trong tuần, cờ cuối tuần, số hashtag, lượt theo dõi và tổng like của tác giả.
* **Set B (Text Representations - 29 features):**
  * Mở rộng từ Set A + Vector hóa văn bản tự động (TF-IDF & TruncatedSVD 20 chiều) từ Caption và Hashtags. Fit bên trong từng fold để chống rò rỉ dữ liệu.
* **Set C (Creator History & Profile - 38 features):**
  * Mở rộng từ Set B + Các chỉ số tỷ lệ tương tác lịch sử (Like/Follower, Video/Follower) và phân tầng quy mô tác giả (Sub-nano, Nano, Micro, Mid).
* **Set D (Deep Multimodal AI Content - 50+ features) [ĐỘT PHÁ]:**
  * Mở rộng từ Set C + Toàn bộ 27 đặc trưng AI sâu bóc tách từ video:
    * **Lời thoại bóc băng AI (WhisperX):** Tốc độ phát âm (`words_per_second`), cờ có tiếng nói người thật (`has_voice`).
    * **Hình ảnh & Dựng phim:** Nhịp độ video (`video_pacing`), cờ hiệu ứng chuyển cảnh (`has_visual_transition`).
    * **Âm thanh:** Cờ nhạc nền (`has_background_music`), bản chất âm thanh (`audio_nature`).
    * **Tín hiệu Thương mại:** Nhãn quảng cáo AI (`isAd`), số lượng gợi ý mua hàng (`num_commercial_cues`), tỷ lệ thời điểm chào hàng (`first_ad_cue_time_ratio`), cảm xúc video (`ad_sentiment`).

---

## 🛡️ 5. Giao Thức Đánh Giá Chống Rò Rỉ Tác Giả (Creator-Disjoint 5-Fold)

Điểm cải tiến cốt lõi giúp bài báo vượt qua vòng bình duyệt khắt khe:
* **100% không trùng lặp tác giả (Zero Creator Overlap):** Toàn bộ video của cùng một creator sẽ chỉ nằm ở tập Train hoặc tập Val trong từng Fold.
* Đảm bảo mô hình được đánh giá về khả năng **tổng quát hóa trên những nhà sáng tạo nội dung hoàn toàn mới (previously unseen creators)**, chứ không phải "học vẹt" tên tuổi của tác giả.
* Kết quả báo cáo theo dạng **Mean ± Standard Deviation** qua 5 Folds.

---

## 📊 6. Cách Đọc Kết Quả Đánh Giá

Kết quả sẽ được tự động hiển thị trên màn hình và lưu ra file `benchmark_results.csv`:

| Chỉ số | Tên đầy đủ | Ý nghĩa thực tiễn |
| :--- | :--- | :--- |
| **Spearman ($\rho$)** | Spearman Rank Correlation | Đo lường độ chuẩn xác về **thứ tự xếp hạng** video lan truyền (Chỉ số quan trọng nhất). |
| **Kendall ($\tau$)** | Kendall's Tau | Đo độ đồng thuận cặp đôi giữa nhãn thực và nhãn dự đoán. |
| **R²** | Coefficient of Determination | Đo mức độ giải thích phương sai của mô hình (tính trên thang điểm Viral Score [0, 100]). |
| **MAE** | Mean Absolute Error | Sai số điểm tuyệt đối trung bình so với Viral Score thực tế. |
| **Precision@10%** | Top-K Retrieval Precision | Tỷ lệ mô hình chọn trúng các video thực sự lọt vào Top 10% viral nhất của mạng xã hội. |

---