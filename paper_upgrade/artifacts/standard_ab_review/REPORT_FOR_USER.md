---
title: REPORT_FOR_USER
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab-review/report-for-user
---

# Báo cáo cho chủ dự án: benchmark ViTIED không dùng hook

## Mục tiêu, dữ liệu và phương pháp

Đánh giá lại liên hệ giữa đặc trưng video và tốc độ tương tác hồi cứu, sau khi loại 14 mô tả hook AI. Đây không phải nghiên cứu dự báo viral sớm hay tác động nhân quả.

Dữ liệu công khai gồm **7.409 video, 372 nhà sáng tạo**, mỗi video có 4 ảnh chụp. Tuổi video trung vị **543 giờ**. Thời lượng bằng 0 ở **3.807 video (51,4%)**: 100% của 312 URL ảnh và 49,2% của 7.097 URL video. Thời điểm đăng và tuổi tương quan Spearman **−0,992**. So với cohort cũ 7.046 video: giao nhau 5.819, cũ-riêng 1.227, mới-riêng 1.590.

So sánh A (metadata/thời lượng), B (A + TF-IDF/SVD caption/hashtag) và B_E5 (A + embedding E5). Mục tiêu chính là log tốc độ tương tác có chặn ngưỡng; tuổi tính theo thời gian scrape. CatBoost được đánh giá trên 5 lần chia theo nhà sáng tạo, train/test không trùng người. CI bootstrap theo cụm là thăm dò; không có p-value hay hiệu chỉnh đa kiểm định. Toàn bộ kết quả dưới đây không dùng hook.

## Kết quả

**E1 — Cách chia dữ liệu.** Mean rho video-ngẫu-nhiên / creator-disjoint:

| Ngân sách | Video ngẫu nhiên | Theo nhà sáng tạo | Chênh lệch |
|---|---:|---:|---:|
| A | 0,352 | 0,335 | +0,018 |
| B | 0,574 | 0,349 | +0,224 |
| B_E5 | 0,506 | 0,406 | +0,101 |

Đây là so sánh mô tả trên tập test khác nhau. Caption trùng chính xác chỉ chiếm 4,7% hàng test ở một fold ngẫu nhiên, nên chưa giải thích khoảng cách của B. Cơ chế vẫn **CHƯA XÁC MINH**; không nên gọi là mô hình khai thác danh tính nhà sáng tạo.

**E2 — Benchmark chính.** Với mục tiêu chính, flag thời lượng và ảnh chụp mới nhất, rho trung bình: A **0,3621**, B **0,3821**, B_E5 **0,4345**. Tái tính độc lập khớp cả 10 rho theo seed. B−A chênh lệch giữa hai trung bình là **+0,0200**; bootstrap tương phản ghép cặp là **+0,0349 [−0,0149; +0,0824]**—hai thống kê khác nhau. B_E5−B là **+0,0493 [+0,0181; +0,0826]**; B_E5−A là **+0,0842 [+0,0422; +0,1238]**. Ridge B−A là **+0,0784 [+0,0310; +0,1255]**. Mục tiêu log lượt xem cho bức tranh tương tự.

**E3 — Độ nhạy thời lượng.** Bỏ thời lượng và cờ thiếu làm rho giảm so với flag: A **0,290**, B **0,166**, B_E5 **0,101**; cả ba khoảng tin cậy đều không chứa 0. Tín hiệu thuộc về thời lượng hay việc dữ liệu bị thiếu chưa được tách. Cờ URL ảnh không giúp B: photo−raw **−0,0038 [−0,0107; +0,0025]**. Repair lấy thời lượng từ scrape khác, không phải thông tin có sẵn lúc đăng. Repair làm mất cờ ban đầu ở 888 video được sửa; kiểm tra A-only giữ cờ gốc cho rho **0,3611**, gần flag **0,3621**, so với repair **0,3178**. Điều này cho thấy cờ thiếu mang tín hiệu trong kiểm tra này.

**E4 — Trong cùng nhà sáng tạo và nhóm đầu.** Rho đã trừ trung bình theo nhà sáng tạo nằm trong **0,093–0,104** cho A/B/B_E5. Mọi CI tương phản của rho này, NDCG@10% và P@10% đều chứa 0. Kết luận đúng là **chưa có bằng chứng cải thiện**, không phải chứng minh không có tác dụng hay xác nhận “nút thắt” top-decile.

## Kết luận được phép và giới hạn

Sau khi bỏ hook, kết quả còn lại: điểm video-ngẫu-nhiên cao hơn creator-disjoint, đặc biệt với TF-IDF; E5 có liên hệ tăng thêm so với B trong benchmark; mã hóa thiếu thời lượng có tín hiệu; chưa thấy cải thiện rõ trong xếp hạng nội bộ hoặc top 10%; tuổi gần như trùng với thời điểm đăng. Có thể mô tả đây là **liên hệ xếp hạng hồi cứu trong mẫu**. Không được khẳng định tác động nhân quả của nội dung, dự báo viral sớm, hiệu quả top-decile, cơ chế rò rỉ danh tính, hay khả năng khái quát sang nền tảng/thời điểm khác. Không đưa các kết quả hook, C/D, permutation-hook hoặc mixture M7 cũ vào kết luận mới.

Tuổi phụ thuộc thời gian scrape, không phải chân trời quan sát cố định; E1 dùng các tập test khác nhau. Caption trùng chính xác không đo được câu gần giống. Cache E5 chỉ đối chiếu số lượng văn bản; nguồn gốc/thứ tự cache **CHƯA XÁC MINH**. P0 được lưu trong `audit.json`; E1–E4 đã đối chiếu với CSV tương ứng.

## Kế hoạch đến 31/10/2026

- **22–24/10:** sửa kết luận sai về ảnh, “danh tính”, và top-decile; ghi rõ B−A có hai thống kê; wall time cộng dồn chưa được ghi nhận.
- **25–27/10:** chạy CPU: (1) hoán vị văn bản trong cùng nhà sáng tạo và đo độ giống văn bản gần nhất; (2) so sánh thời lượng nhưng giữ cờ thiếu gốc; (3) lượt xem tăng trưởng ở chân trời cố định >=24 giờ và nhóm gần 48 giờ. Thêm baseline chỉ dùng cờ thiếu.
- **28–29/10:** kiểm tra CSV độc lập, cập nhật manuscript; giữ các kiểm tra mới là thăm dò, không điều chỉnh theo test.
- **30–31/10:** rà PDF và khóa kết luận theo số đã xác minh. Chủ dự án xác nhận các nội dung cần tác giả như quản trị dữ liệu, đạo đức và yêu cầu ẩn danh trước khi nộp.

**Nguồn đối chiếu:** `standard_ab/audit.json`, `e1_protocol.csv`, `e2_seed_metrics.csv`, `e2_contrasts.csv`, `e3_duration.csv`, `e4_within_tail.csv`; tái tính độc lập tại `standard_ab_review/REVIEW.md` và `t3_diagnostics.json`.
