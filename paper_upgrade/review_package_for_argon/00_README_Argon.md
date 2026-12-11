---
permalink: aciids/paper-upgrade/review-package-for-argon/00-readme-argon
title: 00_README_Argon
type: note
---

# Review Package for Argon

**Intended reader:** Argon (role and relationship to the authors UNVERIFIED; review requested by the project owner).  
**Manuscript Title:** *A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED*  
**Target Venue:** Springer LNCS (ACIIDS Conference)  
**Estimated Review Time:** 30–45 minutes  

---

## 1. Mục đích gói tài liệu (Welcome & Purpose)

Gói tài liệu này được chuẩn bị để xin ý kiến của **Argon** nhằm cung cấp đầy đủ thông tin về bài báo nghiên cứu trước khi nộp chính thức. Bài báo thực hiện một kiểm toán thực nghiệm nghiêm ngặt (empirical audit) về việc đánh giá xếp hạng tương tác video ngắn TikTok dưới kịch bản cold-start của nhà sáng tạo nội dung (creator cold-start), làm rõ tác động của việc phân chia dữ liệu và hiện tượng mã hóa khuyết trường thời lượng (duration zero-coding).

Chúng tôi rất mong nhận được những góp ý, phê bình khách quan của Argon về:
- Tính mới và cách định vị đóng góp khoa học so với các nghiên cứu trước.
- Mức độ thuyết phục của các phân tích toán học và kiểm toán thống kê.
- Những điểm còn thiếu sót về mặt mô hình, phương pháp hoặc diễn đạt.
- Cách tinh gọn nội dung để đảm bảo giới hạn trang theo chuẩn Springer LNCS.

---

## 2. Bản đồ gói tài liệu (Folder Map)

Thư mục `review_package_for_argon/` bao gồm các tệp tin sau:

1. **`00_README_Argon.md`** *(tệp hiện tại)*: Hướng dẫn tổng quan, lộ trình xem xét và lý do loại trừ dữ liệu thô.
2. **`01_paper/`**:
   - `submission_v5.pdf`: Bản PDF hoàn chỉnh mới nhất của bài báo (15 trang Springer LNCS).
   - `source/`: Toàn bộ mã nguồn LaTeX, bảng biểu, hình vẽ và tệp macro số liệu cần thiết để biên dịch độc lập.
3. **`02_summary_vi.md`**: Bản tóm tắt bằng tiếng Việt (vấn đề nghiên cứu, dữ liệu, 6 dòng phương pháp, 5 kết quả định lượng cốt lõi và thông điệp trung thực của bài báo).
4. **`03_claims_and_evidence.md`**: Ma trận đối soát từng luận điểm trong Tóm tắt/Kết luận với bằng chứng thực nghiệm và các lưu ý giới hạn (caveats).
5. **`04_formulas_explained_vi.md`**: Giải thích 4 công thức toán học cốt lõi trong bài bằng tiếng Việt kèm ví dụ minh họa tính toán chi tiết bằng số cụ thể (toy examples).
6. **`05_changes_since_first_draft.md`**: Lịch sử tiến hóa của bài báo qua các phiên bản (từ bản thảo thử nghiệm ban đầu đến bản chuẩn hóa hiện tại).
7. **`06_questions_for_Argon.md`**: 12 câu hỏi gợi ý phản biện chuyên sâu và bảng mẫu phản hồi (feedback template).
8. **`07_limitations_and_open_items.md`**: Các giới hạn thực nghiệm trung thực và danh mục các mục mở dành riêng cho nhóm tác giả xác nhận trước khi nộp.
9. **`MANIFEST.csv`**: Bảng kiểm tra toàn vẹn mã hóa SHA-256 và dung lượng của từng tệp trong gói tài liệu.

---

## 3. Những nội dung KHÔNG bao gồm trong gói và lý do (Exclusions Rationale)

Để đảm bảo tính chuẩn mực học thuật, gói tài liệu này **chủ động loại trừ**:
1. **Dữ liệu video thô và tệp cào mạng thô (Raw Videos & Scrapes):** Gói này không kèm tệp video hoặc dữ liệu CSV cấp hàng. Căn cứ cho phép truy cập, sử dụng và phân phối lại từng loại dữ liệu cần được tác giả xác nhận theo điều khoản nguồn và quy định áp dụng.
2. **Phạm vi dữ liệu:** Bản v5 chỉ sử dụng các trường trong hai tệp CSV công khai của ViTIED được liệt kê trong bài báo.
3. **Nhật ký tiến trình nội bộ và danh xưng kỹ thuật:** Mọi thuật ngữ nội bộ, mã tiến trình hoặc tên công cụ hỗ trợ đều được loại bỏ, hướng trực tiếp vào nội dung khoa học của bài báo.