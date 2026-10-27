---
permalink: rivf-engagement-benchmark/paper-upgrade/insights-phat-trien-bai
title: INSIGHTS_PHAT_TRIEN_BAI
type: note
---

# Insight để phát triển bài ACIIDS (cập nhật 2026-10-27)

Dành cho: chủ dự án và Codex (khi quota reset, đọc file này rồi làm phần 6). Mọi con số lấy từ macro/CSV của bài v5; mục nào chưa xác minh được ghi UNVERIFIED. Không commit, không bịa khai báo của chủ dự án.

## 1. Trạng thái hiện tại
- Bản nộp đề xuất: `aciids_lncs_draft/submission_v5.pdf` (15 trang, sha256 `602337d2…`, Codex PASS về nội dung). Bản dự phòng: `submission_v4.pdf` (`045a6843…`, 15 trang). Gói gửi Argon: `review_package_for_argon/` (27 file, theo v5).
- Hạn ACIIDS 2027: 31/10/2026; giới hạn 12–15 trang gồm tài liệu tham khảo (Codex đã kiểm, chưa xác minh độc lập).
- Việc chỉ chủ dự án làm được: duyệt tác giả/thứ tự, đạo đức và điều khoản dữ liệu ViTIED, kế hoạch release, kiểm tra tương đồng, chọn file PDF upload (file `ACIIDS_FINAL_FOR_SUBMISSION.pdf` đã cũ), giờ chốt chính xác. Chủ dự án đã nói: không trích bài AICON (hai bài khác dataset/công thức), track không yêu cầu ẩn danh. Cả hai chưa được xác minh trong bài.

## 2. Đóng góp hiện tại (kiểm toán đo lường trên ViTIED công khai: 9.114 bài, 384 creator)
- RQ1 (đơn vị đánh giá): creator-disjoint CatBoost Spearman ρ A/B/B_E5 = 0,361 / 0,388 / 0,426. Post-random với B (TF-IDF/SVD) ρ = 0,572, khoảng cách +0,196, vẫn còn khi hoán vị hàng văn bản trong từng creator.
- RQ2 (duration): 51,6% bài (4.704) mã hóa duration bằng 0; chỉ cờ này đạt ρ = 0,316; flag−drop (bỏ duration và cờ) là A 0,281, B 0,166, B_E5 0,109 (trung bình bootstrap). Nghĩa là một phần tín hiệu là trạng thái ghi nhận lúc scrape.
- RQ3 (văn bản): B_E5 − B = +0,0408 (95% [+0,0080; +0,0737], Bonferroni 97,5% [+0,0031; +0,0780]); tập trung ở giữa creator (+0,0430 giữa, −0,0023 trong creator); B − A = +0,0296, khoảng tin cậy chứa 0. Chưa thấy lợi ích trong cùng một creator hay ở top decile (kết quả chính).
- RQ4: outcome tăng trưởng giữa các scrape (kết luận thăm dò).
- Công thức: estimand tách rõ (pooled, seed-mean, bootstrap mean, khoảng tin cậy bootstrap theo creator, Bonferroni), tham chiếu ngẫu nhiên cho P@k/NDCG@k (P@10% ≈ 0,100; NDCG@10% ≈ 0,508), đồng nhất thức duration, phân rã hiệp phương sai hạng giữa/trong creator, ICC 0,7556.

## 3. Điểm yếu reviewer sẽ nhắm
1. Đóng góp là audit, chưa có phương pháp mới (rủi ro "nhẹ").
2. Một corpus; chưa có dataset thứ hai.
3. Mô hình hạn chế (CatBoost, Ridge, một cấu hình LightGBM) và một bộ mã hóa văn bản mạnh (E5).
4. Chưa có tối ưu xếp hạng theo creator; kết quả "trong cùng creator" chưa dùng phương pháp phù hợp.
5. Không có ablation cùng số chiều: B dùng 20 chiều văn bản (10 caption + 10 hashtag SVD), B_E5 dùng 384 chiều, nên "E5 hơn" có thể là hiệu ứng số chiều.
6. Chưa kiểm soát tuổi bài; chưa có kiểm tra dịch chuyển trạng thái ghi nhận (cohort, duration bằng 0 so với dương).
7. Khoảng tin cậy mang tính thăm dò (dùng fit đã lưu, split được tái sử dụng).

## 4. Insight rút ra (từ cuộc làm việc này)
- Pipeline của team (Gemini đọc video, hook, SHAP, hai tầng) có các điểm đã được Codex chỉ ra: tiền xử lý toàn cục (winsorize, rank-normalise outcome), lọc `views < 100` dựa vào outcome, fusion huấn luyện trên dự đoán trong mẫu, SHAP không chứng minh nhân quả, run log không còn, nhãn do AI chưa kiểm định. Kappa giữa hai AI chỉ đo nhất quán; muốn nói "đúng" cần người chấm mù, mẫu phân tầng, rubric chốt trước (transcript: kiểm WER).
- Dữ liệu transcript của team (7.046 bài, 358 creator, 5.588 transcript không rỗng, 1.458 rỗng; 81 bài cờ `has_transcript` sai; chất lượng CLEAN 4.143 / NEEDS_REVIEW 2.493 / LYRICS_NOISE_MASKED 410) cho phép hỏi "lời nói thật có thêm thông tin ngoài caption không". Tập khớp khác tập bị loại (y1 4,40 so với 4,16, d = +0,099; caption thiếu 5,86% so với 17,75%), nên mọi kết quả chỉ nói trên tập con. Nội dung dễ là dấu hiệu nhận dạng creator; chia theo creator không loại bỏ điều đó.
- Bài Gupta et al. (arXiv:2512.21402, preprint): descriptor do Gemini đọc video, K-Means K=10 riêng cho audio và visual, XGBoost, bộ đánh giá `E = Σ wᵢfᵢ` với wᵢ lấy từ SHAP; báo ρ = 0,71; không nói split có tách creator không; mục tiêu mô tả không nhất quán. Dùng làm baseline đại diện, nhưng không so số trực tiếp.
- Nguyên tắc phương pháp (từ bài của thầy và lời khuyên của chủ dự án): lấy pipeline đã công bố trên tạp chí uy tín, tìm một mắt xích hạn chế (chỉ giải được ngữ cảnh hẹp, trọng số không tối ưu cho mục tiêu cuối, kẹt nghiệm), thay hoặc lai bằng thành phần cổ điển nhẹ phù hợp hơn. Sinh viên có thể dùng kỹ thuật cổ điển nhẹ; điều quan trọng là giải quyết đúng vấn đề.
- Playbook (Đỗ Phúc Hảo, IEEE Transactions): ablation cùng tham số, kiểm soát confound, đa-seed, audit shortcut, "phòng thủ" trên nhiễu held-out, dataset thứ hai, reframe trung thực (negative + methodology cảnh báo + positive), verify độc lập đa chiều; hai đòn bẩy nâng bài từ "âm tính nghiêm cẩn" lên "nghiên cứu hoàn chỉnh" là defense trên held-out và dataset thứ hai.
- Bài học quy trình: mọi con số đưa vào bài phải truy về CSV; Gemini tự kiểm thường bỏ sót lỗi làm tròn (câu "tối đa 0,001" sai, giá trị thật 0,0016) nên cần Codex kiểm; tôi từng nhớ sai flag−drop của B (là 0,166, không phải 0,28; 0,281 là của A).

## 5. Hướng nghiên cứu đang chạy (xương sống + kiểm soát)
| Task | Nội dung | Trạng thái |
|---|---|---|
| G10 | Bảng transcript khớp, gate, thống kê chọn lọc | Xong, qua kiểm tra của Claude |
| G11 | A+M, B_E5+M trên 7.046 bài, hoán vị trong creator ×10, strata, bootstrap theo creator | Đang chạy |
| G12 | Baseline kiểu Gupta (text-only adaptation), 4 giao thức (post-random/creator-disjoint × fit toàn cục/train-only) | Xếp hàng, spec đã qua Codex |
| G14 | Part A: đầu xếp hạng tối ưu bằng DE/GA/PSO/random/TPE so với equal, ridge stacking, lambdarank. Part B: thay trọng số SHAP của bộ đánh giá bằng trọng số tìm kiếm | Xếp hàng |
| G16 | Kiểm soát cùng số chiều (E5-PCA20, E5-RP20, đường cong 10/50/100) | Xếp hàng |
| G17 | Dịch chuyển trạng thái ghi nhận (cohort initial→streaming; duration dương↔0) | Xếp hàng |
| G13 | Tìm tài liệu tạp chí/Scopus 4 chủ đề, không bịa DOI | Xếp hàng |
| G15 | Dựng v6 (thêm các mục mới, giữ giới hạn trang) | Chưa bắt đầu |
Nguyên tắc mới của chủ dự án: nghiên cứu thêm, không thu nhỏ phạm vi; những gì không vừa trang vào phụ lục / bản mở rộng / bài sau.

## 6. Việc cho Codex khi quota reset (nghiên cứu, không chỉ kiểm tra)
Quy tắc: đọc là chính; không sửa bản thảo; mọi nguồn phải xác minh (không bịa DOI); ghi kết quả vào `artifacts/team_data_review/RESEARCH_*.md`.
1. **Tài liệu (G13 kiểm chứng):** xác minh các ứng viên Gemini tìm; tìm thêm 2–3 pipeline tạp chí về dự đoán độ phổ biến video ngắn có mắt xích hạn chế rõ ràng và chỉ ra mắt xích nào thay được bằng thành phần cổ điển nhẹ. Đánh giá xem ACIIDS có đón nhận bài có phần trí tuệ tính toán/tiến hóa không (dựa trên lời kêu gọi bài, các bài ACIIDS gần đây).
2. **Công thức mới có thể chứng minh được:** (a) độ đo "lift so với tham chiếu ngẫu nhiên" cho NDCG@k/P@k; (b) độ đo xếp hạng đã khử creator và phân rã giữa/trong creator có khoảng tin cậy; (c) ràng buộc hoặc cận cho phân rã Spearman theo creator; (d) điều kiện để chỉ báo duration bằng 0 chiếm ưu thế (đồng nhất thức R_F−R_D); (e) phương sai bootstrap theo cụm creator so với bootstrap theo bài. Nêu cái nào đáng đưa vào bài và cái nào không đủ cơ sở.
3. **Thiết kế thuật toán tìm kiếm:** soát G14 (Part A và B) cho rò rỉ, ngân sách công bằng, họ kiểm định; đề xuất cách tăng sức mạnh mà vẫn tuân thủ estimand hiện có. So sánh DE/GA/PSO/CMA-ES về chi phí và độ ổn định cho bài toán trọng số hạng.
4. **Dataset thứ hai:** liệt kê các dataset công khai cùng loại (có duration, caption, lượt xem theo thời gian) có thể tái lập phát hiện duration/creator-disjoint; xác minh giấy phép và khả năng truy cập; không dùng dataset của team.
5. **Kiểm định nhãn AI (nếu làm bài sau):** thiết kế mẫu người chấm mù (cỡ mẫu, rubric, kappa người–AI, WER cho transcript, khoảng tin cậy theo creator) và ước lượng công sức.
6. **Định vị:** soạn 3 câu định vị đóng góp (audit + công thức + thành phần thay thế) phù hợp ACIIDS, nêu rủi ro overclaim.

## 7. Quy tắc cứng
Không dùng `hook` (14 descriptor ban đầu, cột `hook`, `hook_*`, `precomputed_hook_features.csv`); chỉ dữ liệu công khai ViTIED, trừ phần mở rộng transcript có gắn nhãn thăm dò. Không dùng nhãn phân loại AI của team trong kết quả chính. Không git commit/push. Không bịa khai báo tác giả, đạo đức, release, trùng lặp. Kết quả thăm dò ghi là thăm dò; kết quả null được báo như null.

## 8. Đường dẫn chính
- Bản thảo: `paper_upgrade/aciids_lncs_draft/submission_v5.tex`; changelog `artifacts/v5_changes/CHANGELOG_V5.md`.
- Báo cáo Codex: `artifacts/team_data_review/` (TEAM_DATA_REVIEW, VERIFY_V5, VERIFY_ARGON, SPEC_REVIEW_G12_G14).
- Spec task: `artifacts/agent_bus/gemini_task_G10…G17*.md`.
- Dữ liệu transcript khớp: `artifacts/matched_transcripts/`.
- Bài tham khảo: `baseline (1).pdf` (Gupta et al.), `cach_viet_paper.pdf` (playbook), `explain.md` (pipeline team).