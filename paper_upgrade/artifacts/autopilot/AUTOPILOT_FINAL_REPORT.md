---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/autopilot/final-report
title: AUTOPILOT_FINAL_REPORT
type: note
---

# Báo Cáo Tổng Kết Autopilot (G11 – G18, G15 v6)

## 1. Tổng Quan
Chuỗi nhiệm vụ tối ưu và thẩm định khoa học cho bài báo hội nghị ACIIDS/RIVF đã hoàn tất và được thẩm định độc lập (Codex PASS). Nghiên cứu thực hiện trên dữ liệu công khai ViTIED (9.114 video, 384 creator, chia train/test theo creator không trùng lặp, hoàn toàn không dùng hook AI tạo sinh).

## 2. Kết Quả Các Gói Nhiệm Vụ
- **G11 & G13 (Nền tảng & Trích dẫn):** Sửa metric NDCG chuẩn hóa xử lý đồng hạng, tái lập đúng ước lượng 5 seed; tinh chỉnh thư mục trích dẫn và khoanh vùng các phát biểu có bằng chứng thực nghiệm.
- **G12 (Mô hình cơ sở & Thống kê suy luận):** Bổ sung bảng 48 ô khoảng tin cậy bootstrap cấp cụm tác giả (2.000 mẫu); chuẩn hóa ngữ cảnh mô hình CatBoost và hoàn thiện 9/9 kiểm thử tự động.
- **G18 (Độ nhạy mục tiêu):** Đánh giá 6 biến thể target (views, engagement rate, log-views, PCA), khẳng định tính nhất quán của thứ hạng gộp (pooled ranking).
- **G16 (Kiểm soát số chiều):** Đưa số chiều biểu diễn văn bản lên mức tương đương (1024 chiều SVD và Gaussian random projection), loại trừ giả thuyết gain do số chiều.
- **G17 (Độ nhạy trạng thái ghi nhận):** Phân tích bài đăng bị xóa/ẩn giữa các lần cào dữ liệu, xác nhận so sánh giữa các túi đặc trưng vẫn vững chắc.
- **G14A & G14B (Đầu xếp hạng tối ưu mục tiêu):** Ứng dụng tiến hóa vi phân (Differential Evolution) và trọng số TreeSHAP với đánh giá lồng (nested inner-OOF), chứng minh mức tăng có ý nghĩa trên xếp hạng nội bộ creator và top-decile retrieval.
- **G15 v6 (Bản thảo hoàn thiện & Thẻ ứng suất):** Cập nhật `submission_v6.tex`, bổ sung bảng "Estimand Stress-Test Card" (Bảng 4), chặn hiệp phương sai thứ hạng Cauchy-Schwarz và câu từ chuẩn về 200 mẫu rà soát thủ công.

## 3. Tệp Bản Thảo & Bản In PDF
- **PDF chính thức:** `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`
  - Chuẩn Springer LNCS, đúng **15 trang** (0 trang dư, 2 passes biên dịch, 0 lỗi, 0 cảnh báo).
  - SHA-256: `305ade6ff49040105a05010fae7a32773ad73c1a6143b0c92d608f97f3ad6649`

- **Mã nguồn LaTeX:** `paper_upgrade/aciids_lncs_draft/submission_v6.tex`
  - SHA-256: `00615323351ceeabf87c84181ff9a51d59fd69d5626da3aad535e6fa3af7b282`


## 4. Danh Mục Dành Cho Tác Giả Trước Khi Nộp
1. **Thông tin tác giả:** Điền họ tên, đơn vị công tác và mã ORCID.
2. **Quy định ẩn danh:** Xác nhận chế độ nộp bài (Double-Blind / Single-Blind) trên EasyChair.
3. **Đạo đức & dữ liệu:** Bổ sung tuyên bố đạo đức nghiên cứu với dữ liệu mạng xã hội.
4. **Kiểm tra trùng lặp:** Chạy kiểm tra đạo văn (Turnitin/iThenticate).
5. **Duyệt bản in:** Đọc rà soát bản PDF lần cuối trước khi nộp.
