---
permalink: aciids/paper-upgrade/review-package-for-argon/07-limitations-and-open-items
title: 07_limitations_and_open_items
type: note
---

# Limitations and Owner Open Items Checklist

Tài liệu này tổng hợp trung thực các giới hạn phương pháp luận của bài báo và danh mục các mục mở cần nhóm tác giả/chủ nhiệm đề tài xác nhận trước khi nộp.

---

## 1. Giới hạn thực nghiệm trung thực (Empirical & Construct Limitations)

1. **Thước đo tốc độ hồi cứu không phải dự báo lan truyền sớm:**
   - Biến mục tiêu là tốc độ tích lũy trung bình có trọng số chi phối bởi lượt xem, quan sát tại thời điểm cào dữ liệu không đồng nhất về độ tuổi bài đăng.
   - Thời điểm đăng bài và tuổi thọ bài đăng có tương quan nghịch gần như hoàn hảo ($\rho = -0.993$), khiến không thể tách biệt hoàn toàn hiệu ứng lịch đăng và tuổi bài đăng.
2. **Trường thời lượng quan sát tại thời điểm cào:**
   - Không có căn cứ xác nhận thời lượng có sẵn tại thời điểm xuất bản hay được ghi nhận sau đó bởi hệ thống cào.
   - Việc sửa lỗi thời lượng (*repair*) sử dụng thông tin từ lần cào sau, do đó chỉ mang tính phân tích độ nhạy hồi cứu, không thể làm dữ liệu đầu vào khi triển khai thực tế.
3. **Phạm vi một bộ dữ liệu đơn lẻ:**
   - Kết quả được thiết lập trên tập dữ liệu công khai ViTIED (TikTok Việt Nam). Cần thận trọng khi ngoại suy sang các ngôn ngữ hoặc nền tảng video ngắn khác.
4. **Phạm vi hai họ mô hình tăng cường:**
   - Nghiên cứu tập trung vào CatBoost, LightGBM và hồi quy chuẩn hóa Ridge. Dù mô hình boosting rất phổ biến trên dữ liệu dạng bảng/văn bản kết hợp, kết quả chưa bao quát toàn bộ các kiến trúc mạng nơ-ron sâu đa phương thức.
5. **Khoảng tin cậy mang tính khám phá:**
   - 5 seed chia mẫu ngoài tái sử dụng cùng một tập tác giả kiểm tra, do đó 5 điểm số không độc lập thống kê. Khoảng tin cậy bootstrap phản ánh biến thiên chọn mẫu trên các tác giả trong tập dữ liệu này.

---

## 2. Danh mục tác giả cần xác nhận trước khi nộp (Author Confirmation Checklist)

*Lưu ý: Các mục dưới đây thuộc thẩm quyền quyết định độc quyền của nhóm tác giả; nhóm kỹ thuật tuyệt đối không tự ý khai báo hoặc sáng tác thông tin.*

- [ ] **1. Danh sách tác giả & Đơn vị công tác (Authorship & Affiliations):** Xác nhận thứ tự tên tác giả, email tổ chức, mã định danh ORCID và đơn vị công tác chính thức tại Đại học Đà Nẵng / VKU.
- [ ] **2. Tuyên bố đạo đức và quản trị dữ liệu (Ethics & Data Governance):** Xác nhận tình trạng xem xét/phê duyệt hoặc căn cứ xác định không cần xem xét đạo đức, cùng tình trạng quản trị và điều khoản sử dụng dữ liệu. Các nội dung này hiện UNVERIFIED; không suy ra miễn trừ chỉ từ việc dữ liệu công khai.
- [ ] **3. Kiểm tra trùng lặp với bài báo EAI AICON 2026:** Rà soát văn bản và nội dung đóng góp để đảm bảo không có sự chồng lấn với công trình đã được chấp nhận của nhóm tác giả tại AICON.
- [ ] **4. Quy định ẩn danh của hội nghị ACIIDS:** Xác nhận thể lệ của track nộp bài (Single-blind hay Double-blind). Nếu yêu cầu ẩn danh hai chiều, cần che tên tác giả, đơn vị và thông tin liên hệ.
- [ ] **5. Kế hoạch công bố gói tái lập (Reproduction Package Release):** Quyết định phương thức chia sẻ mã nguồn và bảng dữ liệu tổng hợp (qua link ẩn danh hoặc yêu cầu hợp lý gửi tác giả).
- [ ] **6. Đọc soát trực quan bản PDF cuối cùng:** Tác giả trực tiếp đọc lại toàn bộ bản in PDF để đảm bảo tính mỹ thuật, ngắt trang và căn chỉnh bảng biểu chuẩn mực.