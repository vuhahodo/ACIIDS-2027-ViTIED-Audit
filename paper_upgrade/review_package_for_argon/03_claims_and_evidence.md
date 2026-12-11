---
permalink: aciids/paper-upgrade/review-package-for-argon/03-claims-and-evidence
title: 03_claims_and_evidence
type: note
---

# Claims and Evidence Matrix

Bảng dưới đây đối soát từng luận điểm nêu trong phần Tóm tắt (Abstract) và Kết luận (Conclusion) của bài báo với bằng chứng thực nghiệm cụ thể, mức độ hỗ trợ và các giới hạn đi kèm.

| Luận điểm trong bài báo | Vị trí văn bản | Bằng chứng thực nghiệm | Mức độ hỗ trợ | Giới hạn & Lưu ý chính (Caveats) |
|:---|:---|:---|:---|:---|
| **1. Hiệu năng CatBoost phân tách creator:** Đạt $\rho = 0.388$ với TF-IDF/SVD và $\rho = 0.426$ với E5 embedding. | Abstract, Sec. 5.3 | Table 7 (mức điểm), Table 6 (so sánh chính) | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Kết quả phụ thuộc vào thước đo tốc độ hồi cứu ($y_1$) và 5 seed chia mẫu ngoài. |
| **2. Khoảng cách lạc quan khi chia ngẫu nhiên:** Post-random đạt $\rho = 0.572$ (chênh lệch +0.196), giữ nguyên khi hoán vị text trong tác giả (+0.187). | Abstract, Sec. 5.1 | Table 3, Fig. 1a | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Tập kiểm tra của hai giao thức khác nhau; đây là so sánh mô tả giữa các giao thức, không phải ước lượng rò rỉ nhân quả. |
| **3. Tác động của cờ thời lượng bị mã hóa 0:** 51.6% bài đăng có duration bằng 0; cờ này đạt $\rho = 0.316$, độ chênh flag-minus-drop đạt 0.166 [0.116, 0.216]. | Abstract, Sec. 5.2 | Tables 4–5, Eq. 6 | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Trạng thái ghi nhận tại thời điểm cào dữ liệu không rõ nguyên nhân gốc; các bản cào khác cho thấy không phải video 0 giây. |
| **4. Tín hiệu văn bản đối với kết quả chính:** Mức tăng nhờ văn bản phụ thuộc biểu diễn và chưa giải quyết trong nội bộ creator hay ở top 10%. | Abstract, Sec. 5.3 | Table 9 (so sánh cặp centered/retrieval), Table 7 (mức điểm), Eq. 2 (phân tách thứ bậc) | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Áp dụng đối với kết quả chính ($y_1$); khoảng tin cậy bootstrap chứa số 0 (không có bằng chứng cải thiện không đồng nghĩa với chứng minh không có tác động). Phân tích khám phá mục tiêu tăng trưởng $\ge 24$h có ghi nhận số gia ở top-decile. |
| **5. Khuyến nghị minh bạch thực nghiệm:** Cần báo cáo rõ cách xử lý thời lượng, đơn vị chia tập đánh giá và chân trời đo lường cùng với bất kỳ tuyên bố tín hiệu nội dung nào. | Abstract, Conclusion | Toàn bộ các phân tích nhạy cảm trong bài | **Khuyến nghị chuẩn tắc** | Áp dụng cho các nghiên cứu đo lường mức độ tiếp cận video ngắn từ dữ liệu mạng xã hội. |