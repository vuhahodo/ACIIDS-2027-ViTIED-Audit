---
permalink: aciids/paper-upgrade/review-package-for-argon/05-changes-since-first-draft
title: 05_changes_since_first_draft
type: note
---

# Concise Version History

Tài liệu này ghi lại quá trình hoàn thiện bài báo qua các phiên bản chính (tập trung vào nội dung khoa học, không đề cập danh xưng kỹ thuật nội bộ).

---

### 1. Bản thảo phạm vi ban đầu
- Phân tích trước đây dùng một tập con 7.046 bài; bản v4/v5 chuyển sang toàn bộ 9.114 bài trong hai tệp CSV ViTIED.

---

### 2. Bản thảo v2 (Đánh giá trên toàn bộ tập công khai ViTIED)
- **Mở rộng dữ liệu:** Phân tích toàn bộ 9.114 bài đăng và 384 creator từ cả hai tệp nguồn công khai của ViTIED.
- **Xác lập 4 câu hỏi nghiên cứu cốt lõi (RQ1–RQ4):**
  - **RQ1:** Tác động của đơn vị đánh giá (chia theo video so với chia theo creator).
  - **RQ2:** Tác động của việc mã hóa khuyết trường thời lượng (duration zero-coding).
  - **RQ3:** Đóng góp thực sự của văn bản (TF-IDF/SVD và E5 embedding) dưới kịch bản creator-disjoint.
  - **RQ4:** Độ nhạy khi chuyển sang mục tiêu tăng trưởng lượt xem giữa các lần cào (scrape-to-scrape growth).

---

### 3. Bản thảo v3 (Inference Audit & Robustness)
- **Đa dạng hóa mô hình:** Bổ sung mô hình LightGBM (500 cây, tham số kiểm soát cố định) để kiểm chứng tính độc lập với thuật toán CatBoost.
- **Báo cáo suy luận 4 chiều:** Thay thế việc chỉ báo cáo trung bình bootstrap bằng bảng đối chiếu đầy đủ: ước lượng gộp ban đầu, trung bình theo seed chia mẫu, trung bình bootstrap và khoảng tin cậy Bonferroni 97.5%.
- **Phân tích quần thể tác giả:** Kiểm tra độ nhạy khi giới hạn đánh giá trên các creator có tối thiểu 2, 5, hoặc 10 bài đăng.

---

### 4. Bản thảo v4 (Mathematical Formalization)
- **Toán học hóa chuẩn xác:**
  - Viết tường minh phương trình kỳ vọng giải tích đối chứng ngẫu nhiên (Eq. 5).
  - Bổ sung đồng nhất thức phân tách số gia thời lượng (Eq. 6).
  - Bổ sung công thức phân tách hiệp phương sai thứ bậc toàn cục giữa các tác giả và trong nội bộ tác giả (Eq. 2).
- **Đồng bộ hóa hoàn toàn:** Tự động hóa 100% số liệu trong bảng biểu và macro văn bản từ các tệp kết quả kiểm toán đã lưu.

---

### 5. Bản thảo v5 (Thu gọn bảng biểu và chuẩn hóa diễn đạt)
- **Thu gọn bảng quần thể đánh giá:** Chuyển bảng đánh giá theo ngưỡng bài đăng tối thiểu của creator (Table 11 cũ) thành câu tóm tắt trực tiếp trong văn bản; điểm số các tập A và B thay đổi dưới 0.002.
- **Loại bỏ các hàng trùng lặp:** Lược bỏ khối hàng kết quả chính trong bảng phân tích độ bền (Table 8) vốn đã được báo cáo trong Table 6.
- **Chuẩn hóa số lượng cấu hình thời lượng:** Thống nhất mô tả 7 cấu hình thời lượng trong Table 4 và 6 cấu hình được biểu diễn trong Fig. 1b (không vẽ cấu hình raw + photo-URL flag).
- **Làm rõ ký hiệu và diễn đạt:** Bổ sung ký hiệu số chia quần thể $n_c$, tường minh hóa công thức bootstrap $\Delta_j^* = R_c(\mathcal A_j^*) - R_b(\mathcal A_j^*)$, và trung lập hóa cách diễn đạt đối với bảng dữ liệu trước đây.