---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/prompt-final-astra
title: PROMPT_FINAL_ASTRA
type: note
---

# PROMPT CUỐI (dùng cho GPT-6 Astra / Codex) — cấu trúc theo prompt.txt, nội dung đã sửa cho trung thực

Hãy đóng vai một Senior Area Chair / Principal Reviewer cho hội nghị ACIIDS 2027 (Intelligent Information and Database Systems, LNCS, 12–15 trang kể cả tài liệu tham khảo; hạn 31/10/2026, đóng băng 30/10/2026 18:00 giờ Bangkok; hạng B và hạn chót là lời chủ dự án, UNVERIFIED), đồng thời là người hướng dẫn nghiên cứu cho một nhóm sinh viên. Mục tiêu: chọn hướng mạnh nhất để bài được chấp nhận mà mọi khẳng định đều bảo vệ được.

## BỐI CẢNH DỮ LIỆU (đúng như repo, không thêm thắt)
- Kết quả chính dùng **ViTIED công khai**: 9.114 bài, 384 creator (2 file CSV: 7.409 + 1.705), chỉ metadata đăng bài, caption, hashtag. Không dùng mô tả hook do AI sinh.
- Phần mở rộng: tập con 7.046 bài / 358 creator khớp với dữ liệu team (transcript do pipeline Gemini-agent tạo, không phải WhisperX đã xác minh; 5.588 transcript không rỗng). Tập con bị chọn lọc (y1 trung bình 4,40 so với 4,16; caption thiếu 5,86% so với 17,75%).
- Kiểm tra người chấm: team báo đã kiểm tay 200 mẫu; có thiết kế quy trình (`DataSetViralScore-main/3_hook_verification/gemini_label.md`, `human_review_tool_v2`: mẫu phân tầng theo loại hook, 2 người chấm mù, Cohen's kappa, phân xử, kiểm từng modality chỉ trong 5 giây đầu); chưa có file kết quả `agreement_report.json`. Không được nêu kappa hay độ chính xác.
- Bản thảo đã kiểm: `paper_upgrade/aciids_lncs_draft/submission_v5.tex`. Kết quả chính: CatBoost creator-disjoint ρ A/B/B_E5 = 0,361/0,388/0,426; post-random cao hơn +0,196; 51,6% bài có duration mã hóa 0, riêng cờ này đạt ρ = 0,316; E5 − B = +0,0408 (95% [+0,008; +0,074]), gần hết đến từ giữa creator (+0,0430 giữa, −0,0023 trong creator).
- Kết quả mới (đã Codex PASS): G11 transcript A+M − A = +0,052, B_E5+M − B_E5 = +0,021 (pooled), nhưng Spearman trung bình trong creator thay đổi ±0,004 với khoảng tin cậy chứa 0; G12 baseline kiểu Gupta et al. (arXiv:2512.21402, preprint) 4 giao thức; G13 16 ứng viên tài liệu. Đang chạy: G18 (độ nhạy outcome), G16 (cùng số chiều), G17 (dịch chuyển trạng thái ghi nhận), G14 (đầu xếp hạng tối ưu bằng tìm kiếm).
- Đọc thêm: `paper_upgrade/INSIGHTS_PHAT_TRIEN_BAI.md`, `FINAL_PLAN_V6.md`, `artifacts/team_data_review/{FINAL_PLAN_REVIEW,DIRECTION_THINK,RESEARCH_TEAM_EXPERT_REVIEW}.md`, `team_reference/owner_materials/`.

## NHIỆM VỤ
Đề xuất cách tái cấu trúc bài để có **đóng góp phương pháp luận rõ ràng, có công thức kiểm chứng được, và giá trị ứng dụng có giới hạn**, làm được trong 3 ngày bằng thư viện sẵn có (catboost, lightgbm, xgboost, scikit-learn, scipy, optuna, networkx; không cài thêm, không mô hình nặng, không GPU), do Gemini thực thi và Codex kiểm.

## PHẦN I — TÁI CẤU TRÚC TOÁN HỌC & ĐÓNG GÓP LÝ THUYẾT
Với mỗi bài toán: phát biểu hình thức, giả định, điều cần chứng minh hoặc kiểm số, và điều gì sẽ bác bỏ nó. Không đưa con số chưa tính.
1. **Định nghĩa outcome và độ bền:** y = log1p(min(W, q99_train)/max(T, 1h)), W = V+3L+5C+7S+4F. Chứng minh/kiểm các tính chất cần thiết (ví dụ phép biến đổi đơn điệu bảo toàn Spearman; khi nào thay trọng số W làm đổi thứ hạng; vai trò của cap q99 fit trên train). Đề xuất cách trình bày G18 như một phân tích độ nhạy, không phải định nghĩa mới.
2. **Phân rã estimand:** ρ gộp = thành phần giữa creator + thành phần trong creator (Eq. 2 trong v5). Có thể nêu cận hay điều kiện nào (ví dụ khi ICC cao, mức tăng gộp chủ yếu đến từ phần giữa)? Đề xuất một "thẻ stress-test" cho mỗi biểu diễn.
3. **Chỉ báo trạng thái ghi nhận:** đồng nhất thức R_F − R_D = (R_I − R_D) + (R_F − R_I). Khi nào cờ duration bằng 0 chiếm ưu thế? G17 kiểm nó ra sao?
4. **Thay một mắt xích (nguyên tắc của chủ dự án):** lấy pipeline đã công bố (ưu tiên tạp chí; Gupta et al. chỉ là preprint), chỉ ra mắt xích chỉ hợp một ngữ cảnh hẹp (ví dụ trọng số bộ đánh giá lấy từ SHAP), thay bằng thành phần cổ điển nhẹ hoặc tìm kiếm (DE/GA/PSO) tối ưu trực tiếp mục tiêu xếp hạng theo creator. Nêu baseline công bằng, cách chống rò rỉ, và đánh giá thẳng xem đáng làm không.

## PHẦN II — CÂU HỎI NGHIÊN CỨU (kiểm được bằng dữ liệu đang có)
Đề xuất 3–4 RQ thay cho bộ RQ hiện tại nếu tốt hơn. Mỗi RQ: estimand, metric, comparator, kết quả nào đổi thông điệp của bài. Loại bỏ RQ cần nhân quả (ví dụ "thuật toán bóp hiển thị hay người xem mệt mỏi"), RQ về hook 5 giây đầu, và RQ dự báo sớm.

## PHẦN III — GIÁ TRỊ ỨNG DỤNG (có giới hạn)
Phân tích bài học thực tế cho ba nhóm: (A) người làm nghiên cứu/benchmark (chọn đơn vị đánh giá, báo cáo estimand, kiểm cờ thiếu dữ liệu); (B) đội dữ liệu thu thập TikTok (cách ghi duration, snapshot, tuổi bài); (C) người dùng mô hình chấm điểm (creator, nhãn hàng, agency): mô hình đang xếp đúng giữa creator chứ chưa xếp đúng trong một creator, nên không dùng để khuyên "nên làm video thế nào". Không đưa khuyến nghị kinh doanh, ngưỡng tốc độ nói hay vị trí chèn link vì dữ liệu không đo được.

## PHẦN IV — GIAO THỨC ĐÁNH GIÁ & BASELINE
- Creator-disjoint (GroupShuffleSplit theo creator, 5 seed 42/123/456/789/1010, test 20%); mọi biến đổi fit trên train; test không dùng cho lựa chọn nào.
- Metric: ρ gộp, ρ creator-centred, Spearman trung bình trong creator (creator ≥ 5 bài test, tập hợp lệ chung của hai mô hình), Kendall, pairwise accuracy, P@10%, NDCG@10% kèm tham chiếu ngẫu nhiên. Bootstrap 2.000 lần theo creator; mỗi họ đối chiếu chính có Bonferroni riêng; còn lại là thăm dò.
- Baseline có thật được: metadata GBDT, TF-IDF/SVD, E5, cờ duration riêng, ridge stacking, LightGBM lambdarank, pipeline kiểu Gupta (bản thích nghi văn bản). Baseline "lịch sử creator" không dùng được trong creator-disjoint (rò nhãn test); nêu rõ thay vì bịa số.

## PHẦN V — YÊU CẦU ĐẦU RA (CHỈ MỘT FILE)
Viết `paper_upgrade/artifacts/team_data_review/ASTRA_DIRECTION.md` (tiếng Việt, thuật ngữ tiếng Anh, tối đa 1.200 từ), gồm:
1. Câu đóng góp 3 câu, đúng cả khi mọi thí nghiệm đang chạy ra null.
2. Phần I: với từng bài toán, kết luận "đưa vào bài / phụ lục / bỏ" kèm lý do.
3. Tối đa 4 phân tích thêm hoặc sửa, xếp theo (giá trị với reviewer)/(chi phí 3 ngày), mỗi cái có estimand, metric, comparator, chống rò rỉ.
4. Bộ RQ đề xuất (Phần II) và bài học ứng dụng (Phần III) dạng gạch đầu dòng.
5. Ba lý do dễ bị từ chối nhất và cách giảm rẻ nhất có kiểm chứng.
6. Danh sách phải cắt khỏi bài.
Không sinh code, cây thư mục, bảng kết quả hay trích dẫn tự nghĩ. Mọi điều không chứng minh được từ repo ghi UNVERIFIED. Không tuyên bố nhân quả, "đột phá", "đầu tiên", "state of the art"; kết quả null báo là null.