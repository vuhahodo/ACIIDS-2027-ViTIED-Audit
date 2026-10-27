---
permalink: rivf-engagement-benchmark/paper-upgrade/final-plan-v6
title: FINAL_PLAN_V6
type: note
---

# Kế hoạch chốt: nâng v5 thành v6 cho ACIIDS (2026-10-27)

Chốt bởi Claude (điều phối) sau khi Codex duyệt (xem `artifacts/team_data_review/FINAL_PLAN_REVIEW.md`, `RESEARCH_TEAM_EXPERT_REVIEW.md`, `SPEC_REVIEW_G12_G14.md`). Gemini làm, Codex kiểm một lượt cho mỗi task, Claude điều phối và tự kiểm mọi con số trong văn bản. Giờ đóng băng: 30/10 18:00 (giờ Bangkok); hạn 31/10 và múi giờ chính thức: UNVERIFIED, chủ dự án xác nhận.

## Nguyên tắc
- Giữ nguyên v5 làm bản gốc đã kiểm; thêm kết quả mới vào bản sao v6; mọi thay đổi lần lượt qua Codex.
- Chỉ dữ liệu công khai ViTIED hook-free cho kết quả chính; phần transcript của team là mở rộng thăm dò, gắn nhãn tập con.
- Không thu nhỏ phạm vi, nhưng chỉ đưa vào bài những gì đã hoàn tất và đã kiểm. Việc chưa xong chuyển thành hướng tương lai, không đưa vào phụ lục kết quả.
- Mọi kết quả thăm dò; kết quả null được báo như null. Không trích tài liệu phản biện của team.

## Thứ tự và ngân sách (trần kế hoạch, không phải thời gian đo)
| Ngày | Task | Nội dung | Trần |
|---|---|---|---|
| 27/10 | G11 | Mở rộng transcript (đang chạy) + macro within-creator | 6h |
| 27/10 | G13 | Tìm tài liệu tạp chí/Scopus; Claude+Codex xác minh nguồn; trước khi khóa pipeline tham chiếu cho G14B | 3h |
| 27/10 | G12 | Baseline kiểu Gupta (text-only adaptation), 4 giao thức | 6h |
| 28/10 | G14A | Đầu xếp hạng tối ưu bằng tìm kiếm (DE/GA/PSO/random/TPE) vs equal, ridge stacking, lambdarank; H1, H2 | 10h |
| 28/10 | G14B | Thay trọng số SHAP của bộ đánh giá bằng trọng số tìm kiếm trên đặc trưng cụm của G12; H3 | 6h |
| 29/10 | G16 | Kiểm soát cùng số chiều (E5-PCA20, E5-RP20, 10/50/100) | 4h |
| 29/10 | G17 | Dịch chuyển trạng thái ghi nhận (cohort; duration dương↔0) | 4h |
| 29/10 | G18 | Độ nhạy định nghĩa outcome (W0-W4, rank-normal) | 5h |
| 29–30/10 | G15 | Dựng v6, rebuild, 15 trang, Claude tự kiểm số, Codex kiểm cuối | 12h |
Gemini làm tuần tự. Claude chuẩn bị cấu trúc G15 song song. Hết giờ: bỏ trước đường cong tối ưu mở rộng, rồi các refit theo nhóm chất lượng transcript; giữ so sánh chính đã đóng băng hoặc đánh dấu task chưa hoàn tất.

## Họ kiểm định chính (mỗi task một họ riêng, thăm dò, không phải kiểm soát toàn nghiên cứu)
v5/G18-W0: B−A, B_E5−B (97,5%) · G11: A+M−A, B_E5+M−B_E5 (97,5%) · G12: 4 đối chiếu y1 pooled (98,75%) · G14A: H1, H2 (97,5%) · G14B: H3 (97,5%) · G16: 2 đối chiếu pooled (97,5%). Macro within-creator: cùng họ đối chiếu với họ chính của task đó, chỉ trên tập creator hợp lệ chung của hai mô hình. Mọi thứ khác thăm dò, không hiệu chỉnh.

## Cấu trúc v6 (15 trang gồm tài liệu tham khảo)
- Thân bài: audit, estimand, đối chứng G16/G17/G18 gọn; một bảng G14 gồm cả kết quả null. G11 là mục mở rộng gắn nhãn tập con.
- Phụ lục/bản mở rộng nếu hội nghị cho phép: ma trận giao thức G12, đường cong tối ưu, strata, độ nhạy đầy đủ.
- Nội bộ: bảng tài liệu phản biện của team, câu chuyện nguồn gốc dữ liệu chưa xác minh, các lần chạy hỏng.

Câu đóng góp (đúng cả khi null): "We audit how evaluation unit, duration recording and text representation affect retrospective reach ranking on public ViTIED. We distinguish pooled, within-creator and retrieval estimands and evaluate prespecified representation, recording-state and outcome sensitivities. We evaluate an objective-aligned lightweight weighting alternative against conventional heads under creator-disjoint evaluation." Nếu H1–H3 null: nêu "No improvement over the prespecified comparators was established"; bỏ mọi tuyên bố hiệu quả, vượt trội, bền vững.

## Việc chỉ chủ dự án làm
Duyệt tác giả/thứ tự, đạo đức và điều khoản dữ liệu ViTIED, kế hoạch release dữ liệu, kiểm tra tương đồng, chọn file PDF upload, xác nhận giờ chốt chính xác, phê duyệt dùng phần mở rộng transcript của team trong bài.