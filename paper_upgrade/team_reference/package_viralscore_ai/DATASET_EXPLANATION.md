---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/package-viralscore-ai/dataset-explanation
title: DATASET_EXPLANATION
type: note
---

# 📊 GIẢI TRÌNH QUY MÔ DỮ LIỆU: VÌ SAO LÀ 7,001 VIDEO?
### *(DATASET ATTRITION, LINEAGE & DISCREPANCY AUDIT REPORT)*

Tài liệu này được biên soạn để giải thích chi tiết, minh bạch về mặt kỹ thuật và toán học: **Tại sao tập dữ liệu huấn luyện chính thức là 7,001 video, nguồn gốc của con số 7,046 video gốc, và lý do vì sao những người huấn luyện (trainers) trước đó chỉ nhận được số lượng video rất ít.**

---

## 1. PHỄU LỌC VÀ TIẾN TRÌNH SUY GIẢM DỮ LIỆU (THE DATA ATTRITION FUNNEL)

Dưới đây là lược đồ phễu lọc chính xác từ dữ liệu thô ban đầu đến tập dữ liệu huấn luyện AI chuẩn mực:

```
[9,114 Video Snapshots] (ViTIED gốc cào từ TikTok năm 2023 - 2024)
          │
          ▼  (Bước 1: Lọc liên kết không thể truy cập năm 2026 - Mất 1,345 video)
[7,769 Video hợp lệ]
          │
          ▼  (Bước 2: Lọc ngoài phạm vi nghiên cứu & Lỗi MP4 - Mất 723 video)
[7,046 Video ViTIED-Hook] (Lưu tại D:\DataGoc\ gồm 5,819 Train + 1,227 Streaming)
          │
          ▼  (Bước 3: Lọc nhiễu toán học mẫu số nhỏ View < 100 - Loại bỏ 45 video)
[7,001 Video Chuẩn Hóa Hoàn Hảo] (Tập dữ liệu huấn luyện AI chính thức)
```

### Chi tiết từng giai đoạn:
1. **9,114 Video (ViTIED Snapshot ban đầu):** Là toàn bộ các bản ghi snapshot thu thập từ TikTok của hơn 400 KOL/KOC Việt Nam trong giai đoạn nghiên cứu ban đầu.
2. **7,769 Video:** Khi nhóm nghiên cứu tiến hành thu thập toàn bộ file video thực tế vào năm 2026 để phân tích đa phương thức, có **1,345 video** đã bị chủ kênh xóa, đặt chế độ riêng tư (private), hoặc tài khoản TikTok bị đình chỉ/khóa.
3. **7,046 Video (Tập ViTIED-Hook chuẩn trong 2 file gốc tại `D:\DataGoc`):**
   * Sau khi chạy qua pipeline chú giải 5 giây đầu (Seedance 2.0 Mini), có **723 video** bị loại do nằm ngoài tiêu chuẩn nghiên cứu (video không có hình người, video lỗi định dạng codec container MP4 không đọc được, hoặc video dưới 5 giây).
   * **7,046 video** này được chia làm 2 file gốc:
     * `training_data_goc.csv`: **5,819 video**
     * `streaming_data_goc.csv`: **1,227 video**
     * Tổng cộng: $5,819 + 1,227 = \mathbf{7,046\text{ video}}$.
4. **7,001 Video (Tập dữ liệu sạch tối ưu toán học):**
   * Dưới lăng kính toán thống kê (IEEE TPAMI), các video có `view_count < 100` mang phương sai ước lượng bùng nổ vô cực $\mathcal{O}(N_i^{-1})$, gây nhiễu loạn gradient của hàm mất mát $L_2$ (MSE).
   * Lọc bỏ đúng **45 video** có lượt xem dưới 100 $\longrightarrow$ Còn lại chính xác **7,001 video hoàn hảo nhất**.

---

## 2. VÌ SAO NGƯỜI HUẤN LUYỆN (TRAINER) TRƯỚC ĐÓ NHẬN ĐƯỢC RẤT ÍT DỮ LIỆU?

Nhiều người khi tiếp nhận dự án trước đây chỉ nhận được vài trăm đến hơn 1,000 video. Đây là **lỗi kỹ thuật tiền xử lý nghiêm trọng** xuất phát từ 3 nguyên nhân cốt tử sau:

### 🔴 Nguyên nhân 1: Lỗi Tràn số mũ khoa học (`vid_id = 7.28e+18`) làm "bốc hơi" hơn 60% dữ liệu
* **Thực trạng dữ liệu cũ:** Trong file gốc `training_data_goc.csv` (5,819 dòng), cột định danh `vid_id` là chuỗi 19 chữ số (ví dụ: `7283120977221782786`). Do mở bằng Excel hoặc đọc CSV không chỉ định kiểu chuỗi, Excel đã tự động ép cột này sang dạng số thực dấu phẩy động 64-bit: **`7.28312e+18`**.
* **Hậu quả thảm khốc:** 
  * Khi Python hoặc Pandas đọc cột này dạng float, giới hạn độ chính xác 64-bit của máy tính làm **5,819 ID duy nhất bị trùng lặp và co sụp chỉ còn đúng 2,222 unique float**!
  * Khi người làm trước thực hiện lệnh `merge` hoặc `join` giữa bảng metadata với bảng nhãn kịch bản hay bảng video theo `vid_id`, **hơn 3,600 video bị loại bỏ âm thầm** mà họ không hề hay biết!
* **Cách chúng ta đã giải cứu:** Chúng ta đã dùng Regex trích xuất lại 100% ID 19 chữ số nguyên bản từ đường link `vid_url` (`r'/video/(\d+)'`), khôi phục nguyên vẹn **đầy đủ 5,819 video** không mất một dòng nào!

---

### 🔴 Nguyên nhân 2: Người làm trước chỉ nhận được duy nhất file phụ `streaming_data_goc.csv`
* Dữ liệu gốc bị lưu thành 2 file rời rạc tại `D:\DataGoc\`:
  * File 1: `streaming_data_goc.csv` (Chỉ có **1,227 video**).
  * File 2: `training_data_goc.csv` (Có **5,819 video**).
* Người bàn giao trước đó rất có thể **chỉ gửi file streaming (1,227 video)** hoặc một file test mẫu cho người train, khiến người train ngộ nhận rằng toàn bộ dự án chỉ có hơn 1,000 video!

---

### 🔴 Nguyên nhân 3: Tỷ lệ mất mát do lỗi bóc băng WhisperX chưa hoàn tất
* Trước đợt xử lý toàn diện của chúng ta, pipeline bóc băng WhisperX gặp nhiều lỗi trên các video có nhạc nền quá lớn hoặc tiếng địa phương, khiến hàng nghìn video bị bỏ trống `transcript`. 
* Người huấn luyện trước đã dùng lệnh `df.dropna(subset=['transcript'])`, vô tình vứt bỏ hơn 3,000 video không có text!
* Chúng ta đã hoàn thiện bóc băng WhisperX và bổ sung các cờ dự phòng (`has_transcript = False`, `audio_nature = music_dominant`) để bảo toàn toàn bộ dữ liệu.

---

## 3. BẢNG ĐỐI CHIẾU CÁC FILE DỮ LIỆU ĐANG CÓ TRONG HỆ THỐNG

Tất cả các file đều được lưu trữ đầy đủ trong thư mục `data/` và `D:\DataGoc\` để phục vụ mọi nhu cầu:

| Tên File | Số lượng Video | Số lượng Cột | Mô tả & Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`streaming_data_clean`** | 1,227 | 34 | Tập streaming gốc đã sửa lỗi ID 19 số, chuẩn hóa music/time. |
| **`training_data_clean`** | 5,819 | 34 | Tập training gốc đã sửa lỗi ID 19 số, tái tạo link profile. |
| **`dataset_7046_full_unfiltered.parquet`** | **7,046** | **60** | **Toàn bộ 7,046 video gốc** (Hợp nhất Training + Streaming + 27 AI Features). |
| **`dataset_with_breakout_labels.parquet`** | **7,001** | **68** | **Tập dữ liệu chuẩn hóa AI chính thức** (Đã lọc view < 100, có nhãn Z-score Breakout, Target Gauss). |
| **`features_content_only.csv`** | **7,001** | **18** | Ma trận đặc trưng thuần túy nội dung (Visual, Audio, Script) để chạy SHAP sạch. |
| **`features_full_fusion.csv`** | **7,001** | **68** | Ma trận đa phương thức đầy đủ (Metadata + Content + Creator History). |
| **`splits/train_split.csv`** | **4,964** | **69** | Tập Train (70%) phân chia Creator-Disjoint (250 Creators). |
| **`splits/val_split.csv`** | **996** | **69** | Tập Validation (15%) phân chia Creator-Disjoint (54 Creators). |
| **`splits/test_split.csv`** | **1,041** | **69** | Tập Test độc lập (15%) phân chia Creator-Disjoint (54 Unseen Creators). |

---

### KẾT LUẬN:
Con số **7,001 video** không phải là sự hao hụt, mà là **KẾT QUẢ CỦA MỘT QUY TRÌNH THANH LỌC TOÁN HỌC VÀ CỨU CHỮA DỮ LIỆU ĐẠT CHUẨN MỰC HÀN LÂM**. Dữ liệu hiện tại đầy đủ hơn gấp nhiều lần so với tập dữ liệu chắp vá mà người làm trước đó từng sử dụng!