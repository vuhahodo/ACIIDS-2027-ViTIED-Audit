---
title: SOTA_DEFENSE_QA_CHEAT_SHEET
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-defense-qa-cheat-sheet
---

# BỘ CÂU HỎI & ĐÁP PHẢN BIỆN BẢO VỆ HỘI ĐỒNG NCKH (DEFENSE Q&A CHEAT SHEET)

**Đề tài:** Hệ thống Xếp hạng Tương tác Đa thành phần dưới Ràng buộc Creator Cold-Start trên TikTok  
**Dành cho:** Tác giả & Nhóm nghiên cứu khi báo cáo trước Hội đồng Nghiệm thu Cấp Trường / Bộ  

---

### ❓ CÂU HỎI 1 (ĐỐI SOÁT GIAO THỨC ĐÁNH GIÁ - PROTOCOL ALIGNMENT):
> **Hội đồng hỏi:** *"Tại sao trong bài báo ACIIDS nộp trước đó, chỉ số Pooled Spearman của Budget D là 0.4108, nhưng trong Bảng Thực nghiệm Ablation M0 ở đây lại ghi là 0.3456? Có phải kết quả bị tụt lùi không?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Hội đồng, kết quả không hề bị tụt lùi mà đây là do **sự đồng nhất tập đánh giá (Cohort Alignment)** để so sánh công bằng:*
  - *Trong bài báo ACIIDS, bảng Table 3 tính $\rho = 0.4108$ trên toàn bộ tập test (gồm 72 creator/seed, trong đó có cả các creator chỉ có đúng 1 video held-out).*
  - *Tuy nhiên, trong bài toán phân tích bóc tách (Ablation Study) nhằm so sánh ghép cặp 1-1 với thứ hạng nội bộ kênh ($\text{Within }\rho$), các creator chỉ có 1 video sẽ có độ lệch chuẩn bằng 0 (không thể tính hệ số tương quan). Do đó, giao thức kiểm định bắt buộc phải lọc trên tập con **241 test creators có từ 2 video trở lên**.*
  - *Cả 9 mô hình từ M0 đến M8 đều được đo đạc trên cùng một tập dữ liệu 241 creators này. Việc cố định tập mẫu cho phép chúng em thực hiện **Paired Contrast** và chứng minh mô hình M7 tăng $+0.0175$ về Pooled $\rho$ ($p = 0.046$) và $+0.0255$ về Within $\rho$ ($p < 0.001$) với ý nghĩa thống kê ở mức tin cậy 95%."*

---

### ❓ CÂU HỎI 2 (CHỐNG RÒ RỈ THÔNG TIN & THIẾT KẾ TRỌNG SỐ):
> **Hội đồng hỏi:** *"Bộ trọng số (0.50, 0.25, 0.25) của mô hình M7 có phải là do nhóm nhìn vào kết quả tập test rồi chọn mò (heuristic tuning) không? Và hàm chuẩn hóa phân vị $\pi(\cdot)$ có bị rò rỉ dữ liệu tập test không?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Thầy/Cô, hoàn toàn không có sự can thiệp mò mẫm hay rò rỉ dữ liệu (Test-set Snooping):*
  - ***Về bộ trọng số:** Chúng em suy dẫn trực tiếp từ **Phân rã phương sai ANOVA (ICC) ở Giai đoạn 0**:
    - Phương sai giữa các creator chiếm $\text{ICC}_{\text{between}} \approx 77\%$. Điều này đòi hỏi phần lớn trọng số phải dành để giữ khung thứ hạng toàn cục và ranh giới đuôi viral: $w_g + w_t = 0.50 + 0.25 = 0.75$ ($75\%$).
    - Phương sai nội bộ trong từng creator chiếm $\sigma_{\text{within}}^2 \approx 23\%$, chỉ ra rằng trọng số điều biến nội bộ phải nằm quanh $w_p = 0.25$ ($25\%$).
  - ***Về hàm chuẩn hóa $\pi(\cdot)$:** Trong mã nguồn hệ thống (`api.py`), $\pi(\cdot)$ được định nghĩa là **Hàm phân phối tích lũy thực nghiệm đóng băng trên tập huấn luyện (Frozen Training ECDF)**:
    $$\pi(z) = \hat{F}_{\text{train}}(z) = \frac{1}{N_{\text{train}}} \sum_{k=1}^{N_{\text{train}}} \mathbb{I}(z_k^{\text{train}} \le z)$$
    Hàm này được tính toán hoàn toàn độc lập với tập test, đảm bảo $0\%$ rò rỉ thông tin và cho phép suy luận (inference) cho từng video đơn lẻ trên API trong thời gian $< 5\text{ ms}$."*

---

### ❓ CÂU HỎI 3 (GIẢI THÍCH NGHỊCH LÝ XẾP HẠNG - RANKING DILEMMA):
> **Hội đồng hỏi:** *"Tại sao khi dùng hàm mất mát Pairwise Logit tối ưu trong kênh (mô hình M1) thì thứ hạng nội bộ tăng rất tốt (+0.0356) nhưng thứ hạng toàn cục lại sụp đổ (-0.1215) và chỉ số NDCG@10% lại lao dốc (-0.0506)?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Hội đồng, đây chính là **Nghịch lý Xếp hạng (Ranking Dilemma)** mà nhóm đã phát hiện và giải mã toán học nhờ **Kiểm toán Luật Pareto ở Giai đoạn 0**:*
  - *Số liệu kiểm toán trên 7.046 video TikTok chỉ ra rằng: **$52.5\%$ creators ($188/358$ kênh) không có bất kỳ video nào lọt Top 10% viral toàn quốc**. Trong khi đó, chỉ $7.8\%$ kênh ($28$ creator) lại nắm giữ tới $50\%$ toàn bộ video viral (Hệ số Gini $= 0.7727$).*
  - *Khi huấn luyện Pairwise Logit thuần túy trong kênh, gradient chỉ mang thông tin về thứ tự tương đối giữa các video của cùng một tác giả, hoàn toàn **mù về ngưỡng ranh giới tuyệt đối để một video trở nên viral toàn cục**.*
  - *Hậu quả là mô hình sẽ đẩy các video đứng đầu của một kênh có tương tác thấp lên ngang hàng với video của các kênh siêu viral, làm đảo lộn hoàn toàn biên Top 10% và phá vỡ cấu trúc toàn cục."*

---

### ❓ CÂU HỎI 4 (Ý NGHĨA KHOA HỌC CỦA 14 ĐẶC TRƯNG HOOK ĐẦU):
> **Hội đồng hỏi:** *"Nếu phương sai giữa các kênh chiếm tới 77.3% (thương hiệu kênh quyết định tất cả), vậy việc nhóm bỏ công trích xuất 14 đặc trưng kịch bản 5 giây đầu (Hook Descriptors) có ý nghĩa thực tế gì?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Thầy/Cô, đây là phát hiện cực kỳ đắt giá khi nhóm đối sánh giữa **Lượt xem** và **Tỷ lệ Tương tác (Interactions/Views)**:*
  - *Đúng là đối với Lượt xem (Reach), kênh quyết định tới $77.3\%$ ($\text{ICC} = 0.7726$) vì thuật toán TikTok ưu tiên phân phối cho kênh có tệp người theo dõi sẵn.*
  - *Tuy nhiên, đối với **Tỷ lệ Tương tác ($R/V$)**, phương sai nội bộ video lại chiếm áp đảo tới **$53.9\%$** ($\text{ICC} = 0.4611$).*
  - *Nói cách khác: **Thương hiệu kênh quyết định video có được nhìn thấy hay không, nhưng chất lượng 5 giây đầu (độ tò mò Curiosity Gap, nhịp chuyển cảnh Scene Cut, độ nét hình ảnh) mới quyết định người xem có bấm Thả tim, Bình luận hay Chia sẻ hay không**. 14 đặc trưng Hook chính là chìa khóa để điều biến $25\%$ trọng số nội bộ của mô hình M7."*

---

### ❓ CÂU HỎI 5 (KIỂM SOÁT LẠC QUAN & DATA LEAKAGE):
> **Hội đồng hỏi:** *"Làm sao nhóm dám khẳng định mô hình của mình không bị Overfitting hoặc rò rỉ dữ liệu (Data Leakage) từ tương lai?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Hội đồng, đề tài thiết lập 3 tầng bảo vệ nghiêm ngặt nhất hiện nay:*
  - ***Tầng 1 - Creator-Disjoint Splits:** Phân chia 5 seed outer với **0.0% creator overlap** giữa train (286 creators) và test (72 creators). Nhóm đã kiểm toán và chỉ ra rằng nếu chia ngẫu nhiên theo video (Video-Random), kết quả bị thổi phồng ảo $+45.1\%$ ($\rho = 0.596$ vs $\rho = 0.411$).*
  - ***Tầng 2 - Budget Quarantine:** Loại bỏ hoàn toàn các biến thống kê tại thời điểm cào (như số follower, số lượt dùng âm thanh `music_nused`, tổng likes tích lũy) vì các biến này phản ánh kết quả sau khi video đã viral.*
  - ***Tầng 3 - Creator-Cluster Bootstrap:** Chúng em không dùng Student-t test thông thường vì vi phạm giả định độc lập. Phép lấy mẫu lại cụm theo Creator (1,000 resamples) bảo toàn cấu trúc sai số nhóm, chứng minh mức tăng của M7 là thực chất với khoảng tin cậy 95% hoàn toàn dương."*

---

### ❓ CÂU HỎI 6 (TÍNH ỨNG DỤNG THỰC TIỄN & SẢN PHẨM):
> **Hội đồng hỏi:** *"Đề tài này có sản phẩm kỹ thuật cụ thể nào để chuyển giao hoặc ứng dụng thực tế ngoài các bảng số liệu trên giấy không?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Hội đồng, nhóm đã xây dựng trọn vẹn một **Hệ sinh thái ứng dụng hoàn chỉnh** gồm:*
  - ***1. Dịch vụ RESTful API Backend (`paper_upgrade/app/api.py`):** Viết trên nền tảng FastAPI chuẩn công nghiệp, cung cấp endpoint `/predict/score` tiếp nhận kịch bản mở đầu và trả về điểm số TCR-Rank, phân vị nội bộ kênh, xác suất viral và bảng phân rã đóng góp (Attribution) trong $< 5\text{ ms}$.*
  - ***2. Dashboard Giả lập Tương tác (`paper_upgrade/app/dashboard.py`):** Viết trên Streamlit, tích hợp Module Live Simulator cho phép người sáng tạo nội dung kéo thanh trượt điều chỉnh độ tò mò (Curiosity Gap) hoặc tần suất chuyển cảnh (Scene Cut) của 5 giây đầu để xem ngay dự báo tương tác trước khi bấm đăng bài.*
  - *Cả hai ứng dụng đều chạy thực tế 1-click qua file `run_api.bat` và `run_dashboard.bat`."*

---

### ❓ CÂU HỎI 7 (QUAN HỆ NHÂN QUẢ - CAUSAL VS. OBSERVATIONAL):
> **Hội đồng hỏi:** *"Nếu một nhà sáng tạo nội dung sửa kịch bản 5 giây đầu để điểm Hook tăng từ 0.5 lên 0.9, video đó có chắc chắn trở nên viral ngoài đời thực không?"*

* **🎯 Câu trả lời dứt khoát:**
  - *"Dạ thưa Thầy/Cô, nhóm nghiên cứu xin khẳng định rõ ràng về **Ranh giới Khoa học (Epistemological Boundary)**:*
  - *Mô hình của chúng em là mô hình **Xếp hạng Quan sát được (Observational Ranking)**, tức là dự báo vị thế tương đối của video dựa trên phân phối lịch sử của nền tảng dưới điều kiện Cold-Start.*
  - *Mô hình **không đưa ra kết luận nhân quả tuyệt đối (Causal Claim)**. Để khẳng định 100% việc thay đổi 5 giây đầu làm tăng lượt xem ngoài đời thực, cần phải tiến hành thử nghiệm can thiệp A/B Testing trực tiếp trên thuật toán phân phối của TikTok.*
  - *Đây là giới hạn khoa học được chúng em tuyên bố minh bạch ở Mục 6.2 của Báo cáo Tổng kết để đảm bảo tính liêm chính học thuật cao nhất."*
