---
permalink: aciids/paper-upgrade/review-package-for-argon/06-questions-for-argon
title: 06_questions_for_Argon
type: note
---

# Targeted Questions for Argon & Review Template

Kính gửi Argon, dưới đây là 12 câu hỏi gợi ý phản biện chuyên sâu. Ý kiến đóng góp của bạn sẽ giúp bài báo đạt độ sắc bén và hoàn thiện cao nhất trước khi nộp.

---

## 1. Danh sách câu hỏi trọng tâm (Targeted Questions)

1. **Định vị khoa học (Scientific Framing):** Bài báo được định vị là kiểm toán thực nghiệm về cách giao thức đánh giá, trường thời lượng và cách biểu diễn văn bản liên hệ với kết quả xếp hạng. Theo bạn, định vị và phạm vi đóng góp này có rõ và phù hợp với độc giả ACIIDS không? Vì sao?
2. **Tính mới so với các nghiên cứu trước (Novelty):** Các hiện tượng như phân chia dữ liệu theo nhóm (*grouped CV*) và khuyết dữ liệu mang thông tin (*informative missingness*) đã được biết đến trong thống kê tổng quát. Điểm đóng góp cụ thể trên dữ liệu mạng xã hội video ngắn đã đủ nổi bật chưa?
3. **Phân tách cờ thời lượng (Duration Attribution):** Cách phân tách đồng nhất thức thời lượng thành số gia cờ chỉ báo và số gia giá trị số (Eq. 6) có rõ ràng và hợp lý không, hay cần bổ sung thêm diễn giải nào?
4. **Mục tiêu tốc độ tương tác ($y_1$):** Kết quả chính sử dụng biến mục tiêu tốc độ hồi cứu chi phối bởi views. Việc bài báo thẳng thắn thừa nhận đây là proxy đo lường có trọng số cố định đã đủ chặt chẽ chưa?
5. **Đường cơ sở cấp tác giả (Creator-Level Baselines):** Có cần bổ sung thêm một đường cơ sở ngây thơ (naive baseline) như gán giá trị trung bình lịch sử của creator không, xét trong bối cảnh bài toán cold-start hoàn toàn không có bài đăng huấn luyện nào của test creator?
6. **Xếp hạng nội bộ tác giả (Within-Creator Ranking):** Văn bản không mang lại số gia trong nội bộ tác giả. Liệu có nên đề xuất thẳng việc sử dụng hàm mất mát Learning-to-Rank (như LambdaMART hoặc Margin Ranking loss) cho các nghiên cứu tương lai không?
7. **Biểu diễn văn bản E5 Pretrained:** Đối với biểu diễn văn bản E5 Pretrained, bằng chứng thực nghiệm và các giới hạn đi kèm trong bài báo bảo đảm cho những diễn giải nào, và những diễn giải nào cần tránh?
8. **Thử nghiệm hoán vị văn bản (Permutation Test):** Phép hoán vị hàng đặc trưng văn bản trong từng creator hỗ trợ những diễn giải nào về chênh lệch giữa post-random và creator-disjoint, và những diễn giải nào chưa được dữ liệu phân biệt?
9. **Độ sáng sủa của các phương trình toán học:** Các phương trình Eq. 2 (rank covariance), Eqs. 3–4 (estimands/bootstrap), Eq. 5 (random reference), và Eq. 6 (duration identity) có dễ tiếp cận đối với độc giả Springer LNCS không?
10. **Giới hạn số trang (15 trang):** Bản thảo hiện tại dài đúng 15 trang (bao gồm tài liệu tham khảo). Nếu hội nghị yêu cầu rút gọn xuống 12–13 trang, theo bạn nên lược bỏ hoặc thu gọn phần nào nhất?
11. **Tính phù hợp với venue ACIIDS:** Văn phong học thuật, cấu trúc bài viết và chiều sâu thực nghiệm có hoàn toàn phù hợp với phân ban AI & Data Science của ACIIDS không?
12. **Truy xuất Top 10% (Tail Retrieval):** Kết quả top-decile của bài báo nên được trình bày ở đâu và với mức nhấn mạnh nào, xét các khoảng tin cậy và việc chúng khác nhau theo outcome?

---

## 2. Bảng mẫu phản hồi (Reviewer Feedback Template)

Argon có thể điền ý kiến nhận xét trực tiếp vào bảng dưới đây hoặc gửi phản hồi tự do:

| Phần / Trang (Section / Page) | Nội dung / Trích dẫn liên quan | Mức độ (Critical / Major / Minor / Suggestion) | Nhận xét chi tiết & Đề xuất chỉnh sửa cụ thể |
|:---|:---|:---|:---|
| *Ví dụ: Sec 3.2, Trang 4* | *Công thức target $y_i$* | *Minor* | *Nên giải thích rõ hơn vì sao chọn trọng số 1, 3, 5, 7, 4...* |
| | | | |
| | | | |
| | | | |
| | | | |