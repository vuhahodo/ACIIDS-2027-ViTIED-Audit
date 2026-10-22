---
title: ALGORITHMIC_NOVELTY_RESEARCH_2026-10-20
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/algorithmic-novelty-research-2026-10-20
---

# Nghiên cứu nâng cấp thuật toán xếp hạng creator cold-start (20-10-2026)

## Quyết định

Không đưa một thuật toán mới chưa được kiểm chứng vào bản ACIIDS 2027 đang chuẩn bị nộp. Bài hiện tại là **benchmark/audit**; thuật toán ba head chỉ là phân tích hậu nghiệm. Hướng có tiềm năng cho một bài phương pháp riêng là **measurement-aware, constrained creator-cold-start ranking**: cải thiện thứ hạng *trong cùng creator* mà không làm giảm đáng kể thứ hạng pooled, top-decile hay nhóm có duration lỗi. Đây là **giả thuyết nghiên cứu**, chưa phải đóng góp thuật toán đã xác lập hoặc SOTA.

## Bằng chứng từ các pilot hiện có

- ViTIED, mixture train-ECDF: M7 so với CatBoost Budget D sau duration repair có pooled Spearman `+0.0180`, CI `[-0.0004,+0.0362]`; creator-centered `+0.0227`, CI `[+0.0061,+0.0386]`; NDCG@Top-10% `+0.0050`, CI `[-0.0096,+0.0261]`. Trọng số `(0.50,0.25,0.25)` được chọn sau khi xem kết quả. Chỉ có within-creator point/interval thuận lợi, không có thắng đồng thời đã được xác nhận. Xem `ROUND9_BENCHMARK_AND_TCR_AUDIT.md`.
- ViTIED, dữ liệu/đo lường: 3,621/7,046 duration zero-coded; thay 919 giá trị từ scrape khác làm gain D--B giảm `+0.0466` xuống `+0.0285`. Tín hiệu descriptor có thể phụ thuộc cách mã hóa duration; chưa chứng minh cơ chế. Target chính gần như tương đương reach theo views/tuổi video (`rho=0.9989`), không phải retention. Xem `ROUND8_SOURCE_PANEL_AND_REPAIR.md` và `ROUND11_TARGET_CONSTRUCT_RESEARCH.md`.
- Tsinghua, pilot creator-pair residual: tại ngưỡng >=20 exposures, guarded residual trừ CatBoost regression `+0.0038`, CI `[-0.0080,+0.0166]`; validation chọn baseline cả năm seed. Ở ngưỡng >=10, residual kém baseline. Đây là cảnh báo rằng thêm pairwise head không tự động tăng chất lượng. Xem `ROUND10_CREATOR_COLDSTART_METHOD_AUDIT.md`.

## Kiểm tra tính mới so với prior art

- CatBoost đã cung cấp `PairLogit`, `YetiRank`, `LambdaMart`, `NDCG` và các loss theo group. Ba head hoặc ghép loss không tự nó mới: https://catboost.ai/docs/en/concepts/loss-functions-ranking .
- Cân bằng gradient/loss đa nhiệm đã có PCGrad (NeurIPS 2020), uncertainty weighting (CVPR 2018), và constrained multi-objective learning (FERERO, NeurIPS 2024). Không gọi các thành phần này là đóng góp mới: https://papers.neurips.cc/paper_files/paper/2020/hash/3fe78a8acf5fda99de95303940a2420c-Abstract.html ; https://openaccess.thecvf.com/content_cvpr_2018/html/Kendall_Multi-Task_Learning_Using_CVPR_2018_paper.html ; https://proceedings.neurips.cc/paper_files/paper/2024/hash/21a33eba893ca3890e395651b38810df-Abstract-Conference.html .
- Phần đáng nghiên cứu là **kết hợp có ràng buộc kiểm chứng được** giữa chất lượng xếp hạng theo creator, retrieval top-tail và độ tin cậy của metadata bị lỗi, trong chế độ chấm điểm từng video độc lập. Phải đối chiếu thêm prior art trước khi tuyên bố tính mới.

## Phương pháp ứng viên (chưa được xác nhận)

Gọi `g(x)` là global CatBoost score, `r(x)` là pairwise score, `t(x)` là top-tail score. Thay trọng số cố định bằng một cổng `a(x), b(x)` học **chỉ trên out-of-fold predictions từ training creators**, dùng duy nhất tín hiệu có sẵn lúc suy luận: cờ duration zero-coded, metadata/text gốc, và độ bất đồng giữa ba head. Đầu ra từng video:

`s(x) = g_cal(x) + a(x)[r_cal(x)-g_cal(x)] + b(x)[t_cal(x)-g_cal(x)]`.

Ràng buộc `a,b >= 0`, `a+b <= c` với `c` nhỏ; ECDF/calibrator phải fit trên OOF training-creator predictions, không dùng train-in-sample hay test-batch distribution. Chọn `c` và độ phức tạp gate bằng creator-disjoint inner validation. Đặt mục tiêu tăng within-creator pair concordance; các ràng buộc validation đặt ngưỡng suy giảm tối đa cho pooled rho, P@Top-10%, và hiệu năng ở hai nhóm duration status. Các ngưỡng là **quy tắc chọn mô hình**, không phải bảo đảm toán học cho test. Nếu không đạt cả ràng buộc, trả về baseline CatBoost.

Để hỏi liệu gate chỉ học lỗi duration: (i) train-only tạo missingness giả trên positive-duration records; (ii) kiểm tra trên positive-duration held-out records sau khi che duration, so với không che; (iii) lặp trên repaired-duration sensitivity. Tuyệt đối không dùng duration lấy từ scrape tương lai làm feature ở test cho một claim publication-time inference.

## Benchmark bắt buộc trước khi gọi là nâng cấp

1. **Đóng băng target và information budget.** Với ViTIED, giữ target reach hồi cứu và Budget B/D như bài benchmark. Tương tác/views và later growth là nhiệm vụ riêng, không chọn lại target theo kết quả có lợi.
2. **Baselines công bằng:** CatBoost B/D, PairLogit, top-tail classifier, fixed train-ECDF M7, learned *global* stacking, missingness-indicator CatBoost, và một ranking loss mạnh (LambdaMart/YetiRank nếu khả thi). Tất cả dùng cùng rows, features, train/validation/test creators và tuning budget.
3. **Phép đo:** primary macro within-creator pair concordance hoặc creator-centered rho (chọn một trước); pooled rho, NDCG/P@Top-10%, và delta theo zero-/positive-duration là guardrails. Báo latency/complexity thật nếu nêu luận điểm triển khai.
4. **Chọn mô hình:** tất cả feature engineering, OOF stacking, calibrator và hyperparameters nằm trong outer training creators; inner validation creator-disjoint. Không dùng test creator ID, outcomes, percentile test-batch, hay repair từ future scrape để ra score.
5. **Suy luận:** paired creator-cluster bootstrap trên cùng creator qua các split; khoảng tin cậy cho mọi guardrail; điều chỉnh cho các phép thử/biến thể đã predeclare. Không diễn giải năm seed trùng creator như năm dataset độc lập.
6. **Xác nhận độc lập:** các outer test ViTIED hiện đã bị khám phá nhiều lần; một pilot mới trên chúng chỉ là exploratory. Để khẳng định thuật toán hơn baseline, cần cohort creator mới có nguồn video/descriptor được xác minh, hoặc một benchmark độc lập cùng loại thông tin và target. Tsinghua có target watch behavior khác và mapping media phức tạp, nên không phải replication 1:1.

## Go/no-go

- **Go sang bài phương pháp riêng** nếu model được chọn chỉ bằng inner validation, thắng CatBoost và global stacking trên primary within-creator metric ở creator holdout mới, đồng thời pooled/tail và hai nhóm duration không suy giảm quá ngưỡng định trước; kết quả còn qua được ablation bỏ gate, bỏ constraints, bỏ OOF calibration và missingness stress test.
- **No-go cho claim thuật toán/SOTA** nếu chỉ cải thiện một metric hậu nghiệm trên năm seed đã xem, hoặc chỉ thắng nhờ duration zero-coded, test-batch normalization, hay chọn target/tuning theo outer test. Khi đó báo negative result hoặc giữ đóng góp benchmark/audit.

GPU Kaggle chỉ đáng dùng sau khi protocol và dữ liệu xác nhận được chốt; CatBoost/stacking pilot ViTIED chạy CPU là đủ. Không thay đổi bản nộp ACIIDS chỉ vì blueprint này.