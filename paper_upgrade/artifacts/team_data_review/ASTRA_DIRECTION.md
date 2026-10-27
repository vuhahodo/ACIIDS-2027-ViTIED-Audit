---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/astra-direction
title: ASTRA_DIRECTION
type: note
---

# ASTRA_DIRECTION — 27/10/2026

Giữ v5 làm nền; chuyển v6 thành **benchmark kiểm toán estimand**. G11/G12 đã PASS trong phạm vi báo cáo; G13 chỉ PASS danh sách nội bộ. Kết quả G14/G16/G17/G18 chưa được kiểm: UNVERIFIED. Hạng B, hạn 31/10 và quy định trang chính thức: UNVERIFIED; giữ mốc nội bộ 30/10, 18:00 Bangkok.

**Đóng góp, ba câu.** Chúng tôi xây dựng giao thức kiểm toán xếp hạng hồi cứu trên toàn bộ ViTIED công khai, tách đơn vị đánh giá, trạng thái ghi nhận và biểu diễn văn bản. Giao thức kết hợp phân rã hiệp phương sai hạng với đối chứng duration, outcome và estimand, để giới hạn diễn giải của điểm gộp. Các kết quả đã kiểm cho thấy cải thiện pooled không đủ chứng minh cải thiện trong creator; các kiểm tra tiếp theo được báo trung thực kể cả null.

**I. Toán học và quyết định biên tập**

1. **Outcome — đưa vào bài; chứng minh ở phụ lục.** Với \(x_i=(V,L,C,S,F)\ge0\), \(w=(1,3,5,7,4)\), \(d_i=\max(T_i,1h)>0\):
\[
r_i(w)=\min(w^\top x_i,q_{99,\mathrm{train}}(w))/d_i,\qquad y_i=\log(1+r_i).
\]
Log tăng nghiêm ngặt nên giữ average-ranks và Spearman của **nhãn cố định**; không bảo đảm mô hình refit giữ dự đoán, hoặc NDCG giữ giá trị. Đổi trọng số đảo một cặp khi
\[
[r_i(w)-r_j(w)][r_i(w')-r_j(w')]<0.
\]
Kiểm thêm tạo/xóa ties. Cùng tuổi, cap có thể tạo ties; khác tuổi, cap có thể đảo thứ tự rate. Fit cap trên train ngăn dùng phân phối nhãn test, không tạo horizon chung. G18 là sensitivity của benchmark; đảo dấu contrast bác bỏ khẳng định ổn định theo outcome, còn CI chứa zero là chưa kết luận.

2. **Phân rã — đưa Eq.2 và thẻ vào bài; cận ở phụ lục.** Trên cùng tập appearances, average-ranks \(U,V\) có phương sai dương; moments trọng số theo số appearances:
\[
\rho=C_B+C_W,\quad
a=\frac{\mathrm{Var}(E[U|c])}{\mathrm{Var}(U)},\quad
b=\frac{\mathrm{Var}(E[V|c])}{\mathrm{Var}(V)}.
\]
Total covariance và Cauchy–Schwarz cho
\[
|C_B|\le\sqrt{ab},\qquad |C_W|\le\sqrt{(1-a)(1-b)}.
\]
Cross-terms bằng zero vì residual trong creator có tổng zero. Với hai mô hình trên cùng nhãn:
\[
|\Delta C_W|\le\sqrt{1-a}\{\sqrt{1-b_1}+\sqrt{1-b_0}\}=h.
\]
Nếu \(\Delta\rho>2h>0\), phần tăng giữa creator lớn hơn nửa mức tăng gộp. Đây là điều kiện đủ, có thể rất lỏng; **ICC của outcome thô không thay được \(a,b\)**. Kiểm identity/cận trên saved predictions và dữ liệu có ties; vi phạm báo lỗi implementation/giả định. Cận chưa tính trên ViTIED: UNVERIFIED; không gọi là định lý mới. \(C_W\) khác centered-rho và macro-rho.

Thẻ mỗi biểu diễn ghi population, outcome, pooled/seed-mean, \(\Delta C_B,\Delta C_W\), macro-rho, retrieval, CI, duration sensitivity; không gộp thành điểm thắng tổng hợp.

3. **Recording state — đưa vào bài.** Cùng \(X\), tập test, thuật toán và functional \(R\): \(D=X\), \(I=X+\text{zero-flag}\), \(F=I+\text{duration}\).
\[
R_F-R_D=(R_I-R_D)+(R_F-R_I).
\]
Đây là phép cộng-trừ theo thứ tự, không phân bổ nhân quả. “Flag chiếm ưu thế” cần increment flag dương và increment value nằm trong biên thực tiễn \([-\epsilon,\epsilon]\) chốt trước; CI chứa zero chưa đủ. Kiểm identity; value increment lớn bác bỏ diễn giải ấy. Thiếu joint predictions thì không suy CI tỷ trọng từ CI riêng. G17 kiểm transport; khi state cố định trong train, indicator không học được hiệu ứng chuyển state.

4. **Thay mắt xích — phụ lục, có điều kiện.** Gupta §3.6 dùng evaluator \(E=w^\top f\); ý nghĩa importance/SHAP không đủ chứng minh trọng số tối ưu ranking. Thử \(w^*=\arg\max_{w\in\mathcal W}J_{\mathrm{inner}}(w^\top f)\), với \(J\) là centered-rho hoặc NDCG@10%, domain đã khóa trong G14. So cùng features, split, preprocessing với SHAP adaptation, equal weights, Ridge, XGBoost direct, random search; LambdaRank là comparator riêng. SHAP không “sai” vì khác mục tiêu. Ưu tiên journal về sau; chưa có pipeline journal được kiểm đủ để thay ngay: UNVERIFIED. G14 chỉ đáng giữ nếu nesting đúng; CI không hỗ trợ gain thì bác bỏ tuyên bố ưu thế, không đổi hypothesis để cứu kết quả.

**II. Bốn việc, theo giá trị/chi phí**

1. **G18 + thẻ:** estimand là contrast B−A/E5−B theo outcome; pooled và macro; W0 comparator. Reproduce W0, cap/transform chỉ train; thêm kiểm identity/cận từ predictions, không refit cho phần toán.
2. **G16:** contrast E5-PCA20−B và E5−PCA20; pooled/macro; cùng metadata. PCA train-only, RP seed khóa; cùng chiều không đồng nghĩa cùng capacity.
3. **G17:** contrast flag−drop và shift-cost trên cùng test posts; pooled/macro/retrieval. Creator disjoint, báo attrition/support; baseline in-distribution dùng complement creators. Không gọi external validation.
4. **G14:** selected-head−comparator trên mục tiêu đã khóa; comparator chọn bằng held-out inner scores. Mọi head, ECDF, tuning phải nested trong fold chọn comparator; test không chọn optimizer/restart. Giữ ngân sách fitness công bằng. Không mở thêm GA/PSO sweep ngoài kế hoạch.

Gemini thực thi CPU/thư viện sẵn có; Codex kiểm. Ngày 27–28 ưu tiên ba việc đầu; ngày 29 chốt phần đã kiểm; ngày 30 dành prose/PDF. Thí nghiệm chưa xong ghi unfinished.

**III. RQ và ứng dụng**

- RQ1: protocol gap và phân rã pooled có khớp macro/retrieval không? So post-random/creator-disjoint; within gain được hỗ trợ sẽ đổi thông điệp giới hạn.
- RQ2: flag−drop/value increment giữ được qua G17 không? So cùng population; đảo dấu giới hạn transport.
- RQ3: E5−B giữ được khi cùng chiều và đổi outcome không? G16/G18; mất gain thu hẹp kết luận biểu diễn.
- RQ4, chỉ nếu G14 hoàn tất: head theo mục tiêu cải thiện centered/retrieval hơn comparator không? Null báo null; gain không chứng minh causal content.

- **Nhà nghiên cứu:** công bố estimand/population; 80/20 GroupShuffleSplit, năm seed 42/123/456/789/1010. G12 70/15/15 là audit riêng.
- **Đội dữ liệu:** lưu duration gốc, missing-reason, snapshot, tuổi bài, lịch sửa; không gán nghĩa “video ngắn” cho zero.
- **Người dùng:** pooled association chưa chứng minh chọn video tốt hơn trong một creator; không dùng để khuyên sáng tạo nội dung.

Macro dùng creator ≥5 bài test, tập hợp lệ chung. Báo centered-rho, Kendall, pairwise, P/NDCG và random references với cùng tie rules. Bootstrap 2.000 theo creator xuyên seed; Bonferroni từng họ, không toàn nghiên cứu. Baseline lịch sử creator không khả dụng; không lấy nhãn test.

**IV. Ba rủi ro từ chối và phần phải cắt**

- Đóng góp mỏng: nhấn giao thức tái lập/thẻ kiểm toán; không bán identity thành phát minh.
- Một corpus, outcome hồi cứu: G17/G18 và giới hạn population; không hứa tổng quát hóa.
- Provenance yếu: truy CSV, giữ G11 subset riêng. Có prompt thiết kế kiểm người; team báo 200 mẫu nhưng thực thi/kết quả UNVERIFIED, không có agreement_report được tìm thấy. Không suy WER/kappa/transcript accuracy từ kiểm hook 5 giây.

Cắt hook features, causal/early-virality claims, lời khuyên kinh doanh, SHAP-as-causality, so số Gupta, “mọi prior work leakage”, optimizer catalogue, và kết quả chưa kiểm. Chuyển chứng minh/sensitivities dài sang bản mở rộng nếu venue cho phép; giữ bài chính quanh ba RQ đầu, RQ4 tùy hoàn tất.

Căn cứ nội bộ: submission_v5.tex; FINAL_PLAN_V6.md; FINAL_PLAN_REVIEW.md; DIRECTION_THINK.md; RESEARCH_TEAM_EXPERT_REVIEW.md; VERIFY_G11/G12/G13; specs G14/G16/G17/G18; owner_materials và gemini_label.md.