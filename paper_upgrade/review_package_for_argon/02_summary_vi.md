---
permalink: aciids/paper-upgrade/review-package-for-argon/02-summary-vi
title: 02_summary_vi
type: note
---

# Tóm Tắt Nghiên Cứu (Executive Summary)

**Tên bài báo:** *A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED*  
**Định dạng:** Springer LNCS (ACIIDS Conference)  

---

### 1. Vấn đề nghiên cứu (Research Problem)
Nghiên cứu dự đoán mức độ tương tác (engagement) của video ngắn trên TikTok thường báo cáo một chỉ số tổng hợp duy nhất. Tuy nhiên, điểm số này phụ thuộc mạnh mẽ vào ba yếu tố thường bị xem nhẹ:
1. **Đơn vị phân chia dữ liệu:** Việc phân chia ngẫu nhiên theo video (*post-random split*) cho phép video của cùng một nhà sáng tạo xuất hiện ở cả tập huấn luyện và kiểm tra, khiến mô hình học phong cách của tác giả thay vì chất lượng nội dung.
2. **Đặc tính kết quả đo:** Các chỉ số tích lũy (lượt xem, tương tác) quan sát tại các thời điểm cào khác nhau là các quan sát hồi cứu (*retrospective observations*), không phải kết quả tại một chân trời dự báo chung.
3. **Lỗi đo lường trong dữ liệu:** Một trường siêu dữ liệu có lỗi mã hóa ngầm (như thời lượng video bị ghi nhận là 0) có thể tạo ra tín hiệu dự báo giả tạo.

---

### 2. Dữ liệu nghiên cứu (Data)
Nghiên cứu sử dụng toàn bộ 9.114 bài đăng từ 384 nhà sáng tạo trong bộ dữ liệu công khai ViTIED, gồm tệp training (7.409 bài) và tệp streaming (1.705 bài). Trường thời lượng được mã hóa bằng 0 ở 4.704 bài đăng (51,6%).

---

### 3. Phương pháp trong 6 dòng (Method in 6 Lines)
1. **Giao thức chia mẫu:** Phân chia 5 seed chia mẫu `GroupShuffleSplit` outer seeds với 0.0% creator overlap giữa train (307 creators) và test (77 creators).
2. **Gói đặc trưng cố định:** Gói A (6/7 đặc trưng thời gian & thời lượng), Gói B (A + 20 chiều SVD văn bản caption/hashtag), Gói B_E5 (A + 384 chiều E5-small embedding).
3. **Xử lý thời lượng:** So sánh 5 chế độ: Raw, Flag (đánh dấu zero là missing và thêm cờ chỉ báo), Drop (bỏ hoàn toàn trường duration và cờ), Repair, Photo.
4. **Mô hình hóa:** Mô hình chuẩn CatBoost (500 cây, depth 6) và mô hình đối chứng tuyến tính Standardized Ridge; kiểm tra độ nhạy với LightGBM.
5. **Mục tiêu chính:** Tốc độ tương tác trung bình có trọng số cố định chi phối bởi lượt xem ($y_1$).
6. **Thống kê suy luận:** 2,000 lần rút mẫu creator-cluster bootstrap cho khoảng tin cậy 95% và Bonferroni 97.5%.

---

### 4. Năm kết quả định lượng cốt lõi (5 Core Results)
1. **Hiệu năng xếp hạng CatBoost (Pooled $\rho$):**
   - Gói A: **0.361** (SD 0.070)
   - Gói B (TF-IDF/SVD): **0.388** (SD 0.064)
   - Gói B_E5 (Pretrained E5): **0.426** (SD 0.089)
2. **Số gia tương đối nguyên bản và khoảng tin cậy (Primary Family):**
   - $B - A$: Số gia gộp ban đầu **+0.030**; khoảng tin cậy 95% **+0.029 [-0.018, +0.072]** và Bonferroni **[-0.026, +0.079]** đều *chứa số 0*.
   - $B_{\mathrm{E5}} - B$: Số gia gộp ban đầu **+0.041**; khoảng tin cậy 95% **+0.041 [+0.008, +0.074]** và Bonferroni **[+0.003, +0.078]** đều *loại trừ số 0*.
3. **Khoảng cách lạc quan do phân chia ngẫu nhiên (Evaluation Unit Gap):**
   Phân chia ngẫu nhiên post-random cho điểm cao hơn rõ rệt so với creator-grouped: Gói A chênh lệch **+0.009**, Gói B chênh lệch **+0.196**, Gói B_E5 chênh lệch **+0.083**. Khi hoán vị text giữa các video trong cùng tác giả, khoảng cách này vẫn không đổi (+0.187), cho thấy văn bản chủ yếu hoạt động như một chữ ký định danh tác giả.
4. **Ảnh hưởng chi phối của cờ thời lượng (Duration Flag-minus-Drop):**
   Loại bỏ trường thời lượng và cờ chỉ báo làm giảm $\rho$ trung bình bootstrap tới **0.281 [0.213, 0.347]** (Gói A), **0.166 [0.116, 0.216]** (Gói B), và **0.109 [0.067, 0.151]** (Gói B_E5). Riêng cờ chỉ báo số 0 đạt $\rho = 0.316$.
5. **Kỳ vọng đối chứng ngẫu nhiên và suy giảm ở nhóm dẫn đầu (Random Reference & Top Decile):**
   Kỳ vọng sắp xếp ngẫu nhiên đạt $P@10\% = 0.1003$ và $\mathrm{NDCG}@10\% = 0.5079$. Đối với kết quả chính, thêm văn bản không mang lại cải thiện có ý nghĩa thống kê trong nội bộ từng tác giả (centered $\rho \approx 0.11$) hay ở top 10% bài đăng tốt nhất.

---

### 5. Khẳng định trung thực của bài báo (Honest Claim in One Sentence)
> *Các kết quả là mối liên hệ hồi cứu trong một tập dữ liệu quan sát công khai. Phép hoán vị văn bản trong từng creator phù hợp với khả năng văn bản mang thông tin ở cấp creator, nhưng không chứng minh cơ chế đó; cờ thời lượng zero-coded là một tín hiệu dự báo trong các cấu hình metadata đã khảo sát. Kết quả không xác lập dự báo lan truyền sớm, tác động nhân quả của văn bản, hay khả năng khái quát sang nền tảng khác.*