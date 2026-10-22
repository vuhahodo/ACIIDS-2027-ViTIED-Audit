---
title: ROUND12_CATBOOST_FAILURE_AND_METHOD_HYPOTHESIS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round12-catboost-failure-and-method-hypothesis
---

# Round 12: Chẩn đoán lỗi CatBoost và giả thuyết sửa thuật toán

Ngày 20-10-2026. Đây là nghiên cứu thăm dò sau khi đã xem các outer test ViTIED, **không** là kiểm chứng độc lập hoặc kết quả SOTA. Không thay đổi bản nộp ACIIDS.

## 1. Bắt đầu từ mô hình mạnh nhất, không từ sơ đồ nhiều head

CatBoost Budget D là baseline pooled mạnh nhất của benchmark hiện tại (`rho ≈ 0.411` trên primary retrospective reach proxy). Nhưng các phép đo quan trọng không chuyển thành thắng lợi cùng chiều: creator-centered D--B còn bất định, P@/NDCG top 10% chưa cải thiện được chứng minh, và sửa 919 duration zero-coded làm pooled D--B giảm từ `+0.0466` xuống `+0.0285`. Hai nguồn yếu có thể khác nhau: (a) loss pointwise RMSE không tối ưu thứ hạng cặp trong creator; (b) metadata duration/descriptor provenance tạo shortcut. Không được tuyên bố một trong hai là nguyên nhân duy nhất.

Blueprint `SOTA_TOP1_THESIS_MASTER_BLUEPRINT.md` là tài liệu ý tưởng cũ, **không phải bằng chứng đã chứng minh SOTA**. Những kết quả M7 ban đầu dùng test-batch percentile và trọng số hậu nghiệm; Round 9 sửa ECDF train-only làm pooled/tail CI vượt 0. Tuyên bố API <5 ms và suy trọng số trực tiếp từ ICC cũng không được xác thực bởi benchmark.

## 2. Chẩn đoán mới từ dự đoán CatBoost đã lưu

Script tái lập `task_b63_catboost_pair_failure_audit.py` đọc `UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv` và cờ duration của 7,046 video. Mọi cặp nằm **trong cùng held-out creator và cùng outer seed**; cặp tie outcome/prediction được nửa điểm. Kết quả là macro trung bình trên creator-seed có ít nhất một cặp của loại đó, chỉ mang tính mô tả:

| Loại cặp | Creator-seed đủ điều kiện | Số cặp | Budget B pair acc. | Budget D pair acc. | D--B |
|---|---:|---:|---:|---:|---:|
| Tất cả | 355 | 69,326 | 0.5341 | 0.5319 | -0.0022 |
| Cả hai duration zero-coded | 250 | 30,678 | 0.5030 | 0.5124 | +0.0094 |
| Cả hai duration dương | 249 | 27,007 | 0.5250 | 0.5161 | -0.0089 |
| Khác trạng thái duration | 179 | 11,641 | 0.5888 | 0.5795 | -0.0093 |

Các creator lặp lại giữa seed, và số cặp trong mỗi creator không đều. Đây **không phải** bốn phép kiểm định độc lập. Bootstrap thăm dò 2,000 lần, lấy mẫu creator ID và giữ tất cả seed của creator đó, cho CI 95% của macro D--B lần lượt là: tất cả `[-0.0120,+0.0066]`, cả hai zero-coded `[-0.0179,+0.0402]`, cả hai duration dương `[-0.0313,+0.0103]`, và khác trạng thái `[-0.0226,+0.0043]`. Tất cả đều chứa 0; đây không phải các p-value đã hiệu chỉnh multiplicity. Kết quả gợi ý bổ sung descriptor chưa giải quyết được xếp hạng nội bộ một cách ổn định. Cặp cùng zero-coded gần mức may rủi ở B, chỉ lên khoảng 0.512 ở D; cặp khác trạng thái dễ hơn, nhưng D không làm tốt hơn B. Điều này không chứng minh descriptor proxy cho duration, vì status, creator, domain và độ chênh target đều có thể liên quan.

## 3. Phương pháp ứng viên: Creator-Balanced Residual CatBoost (tên tạm)

**Thay đổi vào mô hình tốt nhất:** giữ CatBoost regressor toàn cục `g(x)` để bảo toàn thang điểm giữa creator. Học một correction `h(x)` bằng CatBoost ranking trên những cặp video cùng training creator mà `g` xếp sai; kết quả từng video `s(x)=g(x)+eta*h(x)`, với `eta` và regularization chọn bằng inner creator-disjoint validation. Đây là *residual correction* của CatBoost, không phải ghép ba dự đoán độc lập bằng trọng số hậu nghiệm.

Các chi tiết cần đóng băng trước khi chạy outer evaluation:

1. Tạo `g_OOF(x)` cho training creators bằng inner GroupKFold; mọi vectorizer, imputer, cap và mô hình trong mỗi OOF fold chỉ fit ở inner train creators. Dùng `g_OOF` làm baseline khi train correction để không học trên điểm in-sample quá lạc quan. Sau chọn hyperparameters, fit `g_full` trên outer train; test được chấm từng video bằng `g_full + eta*h`.
2. Cặp train nằm cùng creator; mỗi creator có tổng pair weight bằng nhau để creator nhiều bài không chi phối. Ưu tiên cặp mà `g_OOF` xếp sai và chênh target vượt ngưỡng học từ outer train; dùng cặp đúng như anchor để tránh chỉ sửa local mà phá global. So sánh rõ với việc lấy ngẫu nhiên mọi cặp.
3. Kiểm tra *same-status* và *mixed-status* duration pair riêng. Một nhánh ablation cân bằng ba loại cặp hoặc ưu tiên cặp same-status để tránh học mỗi sự khác biệt của cờ thiếu duration. Không dùng duration sửa từ scrape sau làm đầu vào test của claim publication-time.
4. Giữ correction có biên độ nhỏ/được regularize, và chỉ chấp nhận khi validation cải thiện primary pair metric mà pooled rho, NDCG/P@10% và cả hai duration strata không giảm quá ngưỡng predeclare. Nếu không, trả về `g`.

CatBoostRanker chính thức hỗ trợ `PairLogit`, `pairs_weight`, `group_id` và `baseline`; vì vậy một bản đầu có thể triển khai mà không sửa thư viện CatBoost. Nhưng **các thành phần này không tự tạo tính mới**. Nguồn: https://catboost.ai/docs/en/concepts/loss-functions-ranking và https://catboost.ai/docs/en/concepts/python-reference_catboostranker_fit .

## 4. Kiểm định cơ chế, thay vì chỉ khoe điểm

- **Objective check:** so `g` với `g+residual` và CatBoost PairLogit thuần, trên cùng rows/budget. Nếu chỉ pure ranker tăng within nhưng phá pooled, còn residual giữ pooled, đó là bằng chứng cho cơ chế neo thang điểm.
- **Missingness check:** so raw-zero và recovered-duration sensitivity; che giả duration ở positive-duration training rows; kiểm tra model có còn xếp hạng được *giữa video cùng trạng thái* hay không. Nếu lợi ích chỉ ở zero-coded hoặc biến mất khi duration được sửa, không nhận là cải thiện nội dung video.
- **Signal check:** cùng budget B vs D, permutation descriptor trong creator, và ablation cờ duration. Nếu B+residual đã bằng D+residual, novelty không đến từ descriptor.
- **Target check:** primary retrospective reach giữ nguyên; interactions/views và later view growth là sensitivity riêng, không chọn outcome theo kết quả thuận lợi.
- **Inference:** nested creator-disjoint selection; paired creator-cluster bootstrap dùng cùng creator qua repeated seeds; báo tất cả metric và chi phí. Outer test ViTIED đã bị xem nhiều lần nên chỉ là pilot, cần cohort creator mới/benchmark độc lập trước khi viết claim confirmatory hoặc SOTA.

## 5. Go/no-go

**Go:** sau validation không dùng outer test để chọn, residual CatBoost tăng macro within-creator pair accuracy trên creator mới, không làm pooled/tail suy giảm có ý nghĩa thực hành, và lợi ích không chỉ nằm ở cờ duration; thắng cả pairwise thuần lẫn global stacking/ECDF mixture.

**No-go:** gain chỉ ở một subgroup hậu nghiệm; mất khi sửa duration; hoặc confidence interval cho primary nằm qua 0 trên tập xác nhận mới. Khi đó giữ bài ACIIDS là audit tốt, không ép thành bài thuật toán.
