---
title: SOTA_PUBLICATION_AND_PRESENTATION_STRATEGY
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-publication-and-presentation-strategy
---

# CHIẾN LƯỢC CÔNG BỐ KHOA HỌC & KỊCH BẢN "10 PHÚT VÀNG" BẢO VỆ ĐỀ TÀI NCKH

**Đơn vị:** VKU / Nhóm Nghiên cứu Cold-Start Engagement Benchmark  
**Mục tiêu:** Tối ưu hóa điểm số Công bố Khoa học và Điểm Bảo vệ Thực nghiệm trước Hội đồng Nghiệm thu Cấp Trường / Bộ  

---

## PHẦN 1: CHIẾN LƯỢC TÁCH NHÁNH 3 BÀI BÁO TỪ 1 HỆ SINH THÁI (MULTI-PAPER STRATEGY)

Học tập bí quyết nhân bản công bố khoa học từ Đề tài Giải Nhất NCKH Sinh viên (Võ Đình Phú - VKU), hệ sinh thái nghiên cứu được tách bạch thành 3 công trình độc lập, không trùng lặp dữ liệu (Zero Self-Plagiarism):

```mermaid
graph TD
    A["Hệ sinh thái Nghiên cứu Tổng thể<br/>(VN-ViTIED-Hook 7,046 videos, 358 creators)"] --> B["Bài báo 1: Audit & Cold-Start Benchmark<br/>(Đã nộp ACIIDS / Springer LNCS)"]
    A --> C["Bài báo 2: Variance & Pairwise Calibration<br/>(Hội nghị RIVF / KSE / CITA)"]
    A --> D["Bài báo 3: TCR-Rank Tri-Component SOTA<br/>(PAKDD / ECIR / ESWA Q1)"]
```

### Bảng Phân nhiệm Chi tiết 3 Bài Báo:

| Thuộc tính | Bài báo 1 (Đã hoàn thiện & Nộp) | Bài báo 2 (Mở rộng Hội nghị Quốc tế/Quốc gia) | Bài báo 3 (Mục tiêu Đỉnh cao Q1 / Top-tier) |
|---|---|---|---|
| **Tên bài báo đề xuất** | *What Survives Creator Cold-Start? An Auditable Benchmark of TikTok Short-Video Engagement* | *Variance-Guided Pairwise Calibration for Within-Creator Short-Video Ranking under Cold-Start Constraints* | *TCR-Rank: Mitigating Tail Collapse and Within-Creator Blindness via Tri-Component ECDF Calibration* |
| **Định dạng & Nơi nộp** | Springer LNCS (ACIIDS 2027) | IEEE / Springer (RIVF / KSE / CITA) | ACM / Springer / Elsevier (PAKDD / ECIR / Expert Systems with Applications Q1) |
| **Phạm vi Trọng tâm** | Đo lường mức sụt giảm tương quan khi chuyển từ Video-Random sang Creator-Disjoint; kiểm toán 4 ngân sách thông tin A–D. | Phân rã phương sai ANOVA 1 nhân tố (ICC), phân tích sự tương phản giữa Lượt xem ($77.3\%$ Between) và Tỷ lệ tương tác ($53.9\%$ Within), chứng minh thất bại của Pure Pairwise (`M1`). | Giải mã quy luật Pareto Đuôi cực đoan (Gini $= 0.7727$), khung phương pháp TCR-Rank (`M7`) với `FrozenTrainingECDF`, Bảng Ablation 9 mô hình đầy đủ. |
| **Đóng góp Cốt lõi** | Auditable Benchmark & Negative Results Paper (chứng minh độ lạc quan giả $+45.1\%$ nếu trùng lặp creator). | Phương pháp luận hiệu chỉnh cặp theo phương sai và giá trị của 14 đặc trưng Hook 5 giây đầu. | Mô hình SOTA giải quyết đồng thời cả 4 chỉ số (Pooled, Within, NDCG@10%, Prec@10%) với kiểm định Bootstrap $p < 0.05$. |
| **Tài liệu Nguồn** | Chương 1 Luận văn & `submission_lncs.tex`. | Chương 2 & 3 Luận văn. | Chương 4 & 5 Luận văn & `main_tcr_rank.tex`. |

---

## PHẦN 2: KỊCH BẢN "10 PHÚT VÀNG" BẢO VỆ & DEMO TRƯỚC HỘI ĐỒNG

Thời lượng bảo vệ tiêu chuẩn: **10 phút thuyết trình + 5 phút hỏi đáp**. Phân bổ thời gian theo công thức **2 - 3 - 3 - 2** tạo ấn tượng mạnh mẽ:

```
[00:00 - 02:00]  Phần 1: Cú sốc Số liệu & Nghịch lý Xếp hạng
[02:00 - 05:00]  Phần 2: Giải mã Toán học bằng ANOVA ICC & Luật Pareto
[05:00 - 08:00]  Phần 3: Đột phá SOTA qua Bảng Ablation 9 Mô hình
[08:00 - 10:00]  Phần 4: Trình diễn Live Simulator (FastAPI + Streamlit)
```

### Chi tiết Lời thoại & Slide từng phút:

#### ⏱ Phút 01–02: Đặt Vấn Đề Bằng 2 Cú Sốc Số Liệu (The Hook)
- **Tiêu đề Slide:** *Khoảng Trống Nghiên Cứu: Sự Sụp Đổ Khi Creator Không Có Lịch Sử (Cold-Start).*
- **Lời thoại mở đầu:**
  > *"Kính thưa Quý Thầy/Cô trong Hội đồng, trong kỷ nguyên kinh tế sáng tạo số, mọi thuật toán đề xuất video ngắn hiện nay đều phụ thuộc vào lịch sử tương tác quá khứ của kênh. Khi một nhà sáng tạo mới gia nhập nền tảng (Creator Cold-Start), toàn bộ các mô hình học máy truyền thống đều rơi vào tình trạng **quá lạc quan giả tạo**.  
  > Thực nghiệm của chúng em trên 7.046 video TikTok Việt Nam chứng minh: Nếu cho phép trùng lặp tác giả (Video-Random), hệ số tương quan đạt tới **0.596**, nhưng khi chuyển sang điều kiện thực tế không trùng lặp tác giả (Creator-Disjoint), con số này sụp đổ ngay lập tức xuống **0.428** (thổi phồng ảo tới **45.1%**)!  
  > Tệ hơn nữa, nếu cố gắng dùng hàm mất mát so sánh cặp trong kênh để tìm video hay nhất của tác giả đó, khả năng bắt trúng video siêu viral toàn sàn (**NDCG@10%**) lập tức **lao dốc nghiêm trọng (-0.0506)**. Đây chính là **Nghịch lý Xếp hạng (Ranking Dilemma)** mà đề tài của chúng em đi sâu giải quyết."*

#### ⏱ Phút 03–05: Giải Mã Bản Chất Bằng Toán Học (ANOVA ICC & Luật Pareto)
- **Tiêu đề Slide:** *Chẩn Đoán Cấu Trúc: Tại Sao Mô Hình Truyền Thống Thất Bại?*
- **Hình ảnh trình chiếu:** Biểu đồ ICC ANOVA và Đường cong Lorenz / Gini từ Module 2 của Dashboard.
- **Lời thoại:**
  > *"Để không rơi vào việc 'chữa bệnh mù quáng', bước đầu tiên chúng em thực hiện phân rã phương sai ANOVA một nhân tố (ICC):  
  > 1. Đối với **Lượt xem**, có tới **77.3% phương sai nằm ở giữa các kênh** ($\text{ICC} = 0.7726$) — thương hiệu kênh chi phối độ phủ ban đầu.  
  > 2. Nhưng đối với **Tỷ lệ Tương tác ($R/V$)**, phương sai nội bộ video lại chiếm áp đảo tới **53.9%** ($\text{ICC} = 0.4611$)! Điều này khẳng định toán học rằng: **Chất lượng kịch bản 5 giây đầu mở màn (Hook) chính là yếu tố quyết định việc người xem có thả tim hay tương tác sâu hay không.**  
  > 3. Đặc biệt, kiểm toán phân phối đuôi chỉ ra: **52.5% kênh không có bất kỳ video nào lọt Top 10% viral** (Hệ số Gini $= 0.7727$). Khi thuật toán chỉ học so sánh nội bộ, nó bị **mù hoàn toàn về ngưỡng ranh giới viral toàn sàn**, vô tình đẩy video tầm thường của kênh 0-viral lên ngang hàng với video đỉnh cao."*

#### ⏱ Phút 06–08: Chứng Minh Sự Tiến Hóa Qua Bảng Ablation 9 Mô Hình
- **Tiêu đề Slide:** *Phương Pháp TCR-Rank & Bảng Phân Tích Bóc Tách (Ablation Matrix).*
- **Hình ảnh trình chiếu:** Bảng Ablation 9 cấu hình (khoanh đỏ M0, M3, M4 và M7).
- **Lời thoại:**
  > *"Nhận diện rõ bản chất bù trừ, chúng em không dùng một hàm mất mát đơn lẻ mà xây dựng **Hệ thống Xếp hạng Đa thành phần Tri-Component (TCR-Rank)** kết hợp 3 nhánh qua phép chuẩn hóa phân vị đóng băng trên tập huấn luyện (`FrozenTrainingECDF`):  
  > Nhìn vào Bảng Thực nghiệm 9 cấu hình được đo đạc qua 5 seed outer với 1.000 lần lấy mẫu cụm Creator Bootstrap:  
  > - Nhánh **M3 (Base + Pair)** chỉ kéo được thứ hạng nội bộ ($+0.0230, p < 0.001$) nhưng bất lực trước video viral ($+0.0036$).  
  > - Nhánh **M4 (Base + Tail)** chỉ kéo được độ chính xác viral ($+0.0170$) nhưng thứ hạng nội bộ dậm chân tại chỗ ($+0.0005$).  
  > - Và đỉnh cao là mô hình **M7 (Tri-Component Balanced)** với bộ trọng số $(0.50, 0.25, 0.25)$ được suy dẫn trực tiếp từ cấu trúc phương sai ANOVA (77% vs 23%). M7 đạt đột phá đồng thời trên **cả 4 chỉ số**: Tăng Pooled $\rho$ **+0.0175 ($p = 0.046$)**, tăng Within $\rho$ **+0.0255 ($p < 0.001$)**, bảo vệ tuyệt đối NDCG@10% ($+0.0083$) và Precision@10% ($+0.0159$). Đây là lần đầu tiên bài toán giải quyết dứt điểm điểm nghẽn Within-Creator!"*

#### ⏱ Phút 09–10: Trình Diễn Hệ Sinh Thái Trực Tiếp (Live Demo)
- **Thao tác:** Chuyển sang màn hình Streamlit (`http://localhost:8501`).
- **Lời thoại:**
  > *"Kính thưa Hội đồng, đề tài không dừng lại ở nghiên cứu lý thuyết mà đã đóng gói hoàn chỉnh thành hệ sinh thái công nghệ:  
  > - Một dịch vụ **FastAPI Backend** chạy ngầm cung cấp endpoint chuẩn hóa JSON.  
  > - Và đây là giao diện **Interactive Live Simulator** dành cho người sáng tạo nội dung.  
  > Giả sử một creator chuẩn bị đăng một video 25 giây vào lúc 19h tối. Khi em kéo thanh trượt điều chỉnh độ tò mò (Curiosity Gap) từ 0.3 lên 0.9 và tăng độ nét hình ảnh 5s đầu lên 0.85, hệ thống lập tức tính toán qua `FrozenTrainingECDF` trong **dưới 5 mili-giây**: Điểm xếp hạng tổng thể tăng vọt lên phân vị 74, thứ vị nội bộ kênh lọt vào nhóm dẫn đầu (76th percentile) và xác suất lọt Top 10% viral toàn sàn tăng từ 12% lên **83.4%**! Kèm theo đó là bảng phân rã đóng góp minh bạch của từng thành phần.  
  > Em xin trân trọng cảm ơn Quý Thầy/Cô và kính mời Hội đồng đặt câu hỏi!"*

---

## PHẦN 3: CHECKLIST RÀ SOÁT HỒ SƠ HÀNH CHÍNH & KỸ THUẬT CUỐI CÙNG

Trước khi đóng bìa cứng nộp Phòng Khoa học Công nghệ và Phòng Đào tạo:

- [x] **Biểu mẫu "Thông tin kết quả nghiên cứu" (Mục 6):** Điền chính xác đóng góp về *Kinh tế số, Sáng tạo nội dung số đa phương thức và Tiếp thị truyền thông (Digital Creator Economy)*.
- [x] **Đồng bộ Ký hiệu Toán học 100%:**
  - Hàm phân phối tích lũy thực nghiệm đóng băng: $\pi(z) = \hat{F}_{\text{train}}(z) = \frac{1}{N_{\text{train}}}\sum_{k=1}^{N_{\text{train}}} \mathbb{I}(z_k^{\text{train}} \le z)$.
  - Trọng số suy dẫn từ ICC: $(w_g, w_p, w_t) = (0.50, 0.25, 0.25)$.
- [x] **Minh chứng Khoa học trong Phụ lục:**
  - Trang bìa và trang thông tin bài báo ACIIDS (PDF 14 trang).
  - Bảng kết quả chạy Bootstrap 1.000 draws và mã nguồn GitHub commit `8045b54`.
- [x] **Phương án Dự phòng Trình diễn (Offline Fallback):**
  - Đã chuẩn bị sẵn script chạy 1-click: `run_api.bat` và `run_dashboard.bat`.
  - Có file video backup (45s thao tác trên Streamlit) nhúng sẵn trong slide đề phòng trục trặc kết nối mạng hội trường.
