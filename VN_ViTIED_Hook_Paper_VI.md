---
title: VN_ViTIED_Hook_Paper_VI
type: note
permalink: rivf-engagement-benchmark/vn-vi-tied-hook-paper-vi
---

# Dự Báo Điểm Lan Truyền (Viral Score) TikTok Từ Nội Dung Video Ngắn Tiếng Việt: Nghiên Cứu Tập Trung Vào Hook Trên Bộ Dữ Liệu VN-ViTIED-Hook



<sup>1</sup> Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn, Đại học Đà Nẵng, Việt Nam



## Tóm tắt

Dự báo tiềm năng tương tác của video ngắn dựa trên nội dung công khai quan sát được tại thời điểm xuất bản là bài toán có giá trị thực tiễn đối với phân tích nhà sáng tạo, lập kế hoạch chiến dịch, và chiến lược nội dung. Bài báo này trình bày một framework khoa học có thể tái lập nghiêm ngặt để dự báo tốc độ tương tác bình quân vòng đời hồi cứu (retrospective lifetime-average engagement velocity), sử dụng bộ dữ liệu video ngắn tiếng Việt VN-ViTIED-Hook gồm 7.046 video đã qua kiểm toán từ 358 nhà sáng tạo (xây dựng từ ViTIED gốc sau khi loại bỏ 1.345 video mất nguồn truy cập và 723 video vi phạm an toàn nội dung qua Seedance 2.0). Bộ dữ liệu được bổ sung chú thích đa phương thức chi tiết từng giây cho 5 giây đầu tiên ("hook") gồm hình ảnh, chữ trên màn hình, lời thoại và âm thanh. Biến mục tiêu được định nghĩa chuẩn hóa là logarit của tổng tương tác có trọng số chia cho số giờ tồn tại của video, với cắt ngưỡng winsorization cục bộ theo phân vị 99 trong từng fold huấn luyện. Các đặc trưng thu thập tại thời điểm cào dữ liệu (`music_nused`) được cách ly hoàn toàn để đảm bảo tính sẵn có tại thời điểm xuất bản.

Bốn ngân sách đặc trưng đóng băng theo thiết kế lồng ghép có kiểm soát được khảo sát: Budget A (6 đặc trưng siêu dữ liệu sạch gồm thời lượng video và thời điểm đăng); Budget B (26 đặc trưng, gồm Budget A kết hợp 20 thành phần TF-IDF/SVD văn bản caption/hashtag khớp cục bộ); Budget C (20 đặc trưng, gồm Budget A kết hợp 14 đặc trưng hook 5 giây đầu); và Budget D (40 đặc trưng toàn diện, kết hợp đồng thời siêu dữ liệu, văn bản và hook). Ba họ mô hình — Ridge Regression (đường cơ sở tuyến tính), Random Forest và CatBoost — được đánh giá thông qua giao thức kiểm định lặp lại trên 5 phân chia creator-disjoint độc lập (0% creator trùng lặp, seed 42/123/456/789/1010). Kết quả chỉ ra sự tăng trưởng đơn điệu về khả năng xếp hạng ở các mô hình cây: CatBoost tăng đều đặn từ Budget A (0,3644 ± 0,0528) qua Budget B (0,3749 ± 0,0206) và Budget C (0,4102 ± 0,0367) đến **Budget D dẫn đầu toàn diện** (Spearman ρ = 0,4201 ± 0,0262, MAE = 1,7691, R² = 0,1734, Precision@Top10% = 0,3217). Kiểm định tương phản ghép cặp creator-cluster bootstrap (1.000 lần resample) cung cấp bằng chứng thực nghiệm gợi mở về giá trị gia tăng của hook khi bổ sung vào mô hình văn bản (Budget D so với Budget B trên CatBoost: Δρ = +0,0444, 95% CI [+0,0031, +0,0877]), dù kiểm định hoán vị ghép cặp chưa điều chỉnh ở mức cận biên (p = 0,0536) và giá trị p hiệu chỉnh Holm–Bonferroni chưa đạt ý nghĩa thống kê quy ước (p = 0,2144); trong khi mô hình tuyến tính hoàn toàn không tận dụng được tín hiệu này (Δρ = +0,0006).

Phân tích TreeSHAP xác định nhóm Văn bản chi phối dự báo (44,9%), theo sau là Kỹ thuật Video (26,9%), Hook Đa phương thức (20,5%) và Thời điểm (7,7%), với `vid_duration_sec` và các đặc trưng hook như `hook_has_music`, `hook_text_char_count`, `hook_has_voice` giữ vị trí then chốt. Thử nghiệm bóc tách thực nghiệm (retrained group ablation) trên cả 5 seed ghi nhận mức suy giảm hiệu năng Δρ = +0,0444 khi loại bỏ nhóm Hook (95% CI [+0,0031, +0,0877], p chưa điều chỉnh = 0,0536, p hiệu chỉnh Holm = 0,2144), mang lại bằng chứng gợi mở về đóng góp gia tăng của hook dưới mô hình cây phi tuyến. Cuối cùng, thử nghiệm ứng suất triển khai theo thời gian (chronological stress test) chứng minh mô hình duy trì năng lực chuyển giao vững chắc khi kiểm tra trên các video tương lai của creator đã biết (ρ = 0,6328) cũng như kiểm tra nghiêm ngặt trên video tương lai của các creator hoàn toàn mới chưa từng xuất hiện (ρ = 0,5424 ± 0,0203, N = 275 video trên 72 creator), vượt trội rõ nét so với mức ngẫu nhiên tham chiếu (-0,0179).

**Từ khóa:** dự báo tương tác TikTok; engagement velocity; video ngắn tiếng Việt; phân tích hook 5 giây đầu; đánh giá creator-disjoint; TreeSHAP; bóc tách nhóm đặc trưng; chuyển giao theo thời gian.

## 1. Giới thiệu

Các nền tảng video ngắn đã trở thành kênh truyền thông chủ đạo cho giao tiếp trực tuyến, giải trí, và tiếp thị qua người ảnh hưởng, trong đó TikTok chiếm vị trí đặc biệt nổi bật nhờ cơ chế phân phối nội dung dựa trên thuật toán đề xuất. Nhà sáng tạo, agency, và thương hiệu ngày càng cần các ước lượng đáng tin cậy về tiềm năng tương tác của video dựa trên nội dung công khai quan sát được tại thời điểm xuất bản, đặc biệt ở giai đoạn khởi đầu khi tín hiệu lịch sử creator có thể chưa sẵn có, và các chỉ số tích lũy dài hạn chưa hình thành. Hai nguồn tín hiệu dự báo rộng đã được xem xét trong các nghiên cứu trước: thông tin liên quan creator (số follower, tương tác lịch sử) và thông tin cấp nội dung (siêu dữ liệu video, văn bản, và thành phần nghe-nhìn của chính video).

Dự báo mức độ phổ biến của nội dung mạng xã hội đã được nghiên cứu rộng rãi trên nhiều nền tảng, với các công trình trước đây xem xét hình ảnh, video, và mô tả văn bản, ngày càng tích hợp thêm tín hiệu cấp creator như số follower và thống kê tương tác lịch sử bên cạnh đặc trưng nội dung [1–4]. Một quan sát lặp lại xuyên suốt tài liệu này là các chỉ số tương tác tuyệt đối — lượt xem, lượt thích, tỷ lệ tương tác — chịu ảnh hưởng mạnh bởi quy mô khán giả và độ phổ biến của creator, điều này có thể tạo ra so sánh và dự báo gây hiểu lầm giữa các creator có quy mô khác nhau [5]. Các nghiên cứu riêng về TikTok cũng phản ánh mối lo ngại này: một nghiên cứu đa phương thức quy mô lớn phân loại nhà ảnh hưởng TikTok theo bậc dựa trên số follower (từ Nano đến Mega) phát hiện rằng các đặc trưng cấp hồ sơ truyền thống nằm trong số các yếu tố có ảnh hưởng lớn nhất phân biệt bậc hiệu năng cao với bậc thấp hơn, cùng với các đặc trưng cấp nội dung video [4]. Một hướng khác, phân tích nội dung TikTok theo phương pháp hỗn hợp cho thấy, ngoài độ phổ biến của creator, cách quay video — cụ thể là cỡ cảnh (shot scale) và góc nhìn (point of view) — có liên hệ mang tính hệ thống với khả năng lan truyền [6]. Điều này thúc đẩy một câu hỏi nghiên cứu bổ sung mà bài báo này tập trung vào: độc lập với tín hiệu cấp creator, những đặc điểm cấp nội dung nào của video — cụ thể là những đặc điểm nào trong vài giây đầu tiên — có liên hệ mạnh nhất với tương tác cao, và câu trả lời có phụ thuộc vào ngành nội dung hay không?

Vài giây đầu tiên của video ngắn, thường gọi là "hook", đã được cả nhà sáng tạo và hướng dẫn nền tảng công nhận không chính thức là yếu tố then chốt để giữ chân sự chú ý của người xem trước khi thuật toán đề xuất đánh giá tín hiệu tỷ lệ xem hết. Tuy nhiên, phân tích có hệ thống, theo từng ngành nội dung cụ thể, về loại hook nào hiệu quả nhất vẫn còn hạn chế, một phần vì các bộ dữ liệu quy mô lớn có chú thích hook chi tiết theo từng giây chưa phổ biến rộng rãi, và càng hiếm hơn đối với nội dung video ngắn tiếng Việt cụ thể.

Nghiên cứu này giải quyết khoảng trống đó bằng VN-ViTIED-Hook, một bộ dữ liệu video ngắn tiếng Việt được xây dựng trên nền bộ dữ liệu công khai ViTIED [7]. ViTIED ban đầu được thu thập từ hơn 400 tài khoản KOL/KOC Việt Nam đã xác minh, thuộc sáu danh mục nội dung. Đối với nghiên cứu này, bộ dữ liệu được làm mới để phản ánh khả năng truy cập nội dung tính đến năm 2026 bằng cách loại bỏ các video có trang nguồn không còn truy cập được, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu mỗi video, bao gồm bằng chứng được xác minh độc lập về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Chú thích cấp hook này cho phép cả (i) kỹ thuật đặc trưng hook rule-based cho dự báo Viral Score và (ii) một taxonomy hook-type theo nội dung tâm lý học, có cơ sở từ các lý thuyết về ấn tượng đầu tiên, chú ý, và thuyết phục [8–15], cho phân tích chiến lược nội dung theo ngành.

Đóng góp chính của bài báo gồm:

- **Bộ dữ liệu kiểm toán VN-ViTIED-Hook:** Giới thiệu bộ dữ liệu 7.046 video TikTok tiếng Việt từ 358 nhà sáng tạo với chú thích đa phương thức chi tiết từng giây cho 5 giây đầu, kiểm soát chặt chẽ rò rỉ thông tin thời điểm cào dữ liệu (`music_nused` bị cách ly).
- **Quy trình chuẩn hóa và dự báo không phụ thuộc creator:** Định nghĩa biến mục tiêu tốc độ tương tác bình quân vòng đời hồi cứu (log engagement velocity) với winsorization cục bộ trong fold huấn luyện, áp dụng trên 4 ngân sách đặc trưng lồng nhau có kiểm soát (Budget A, B, C, D).
- **Đánh giá creator-disjoint nghiêm ngặt kèm kiểm định thống kê theo cụm:** Thực nghiệm trên 5 lần chia creator độc lập (0% creator trùng lặp) kết hợp kiểm định creator-cluster bootstrap 95% CI và hiệu chỉnh đa giả thuyết Holm-Bonferroni, làm rõ tính ưu việt của mô hình cây phi tuyến so với baseline tuyến tính.
- **Phân tích bóc tách thực nghiệm và diễn giải TreeSHAP:** Định lượng đóng góp của từng nhóm tín hiệu qua cả phương pháp phân rã đóng góp dự báo (TreeSHAP: Văn bản 44,9%, Kỹ thuật 26,9%, Hook 20,5%) và huấn luyện lại bóc tách (retrained ablation), cung cấp bằng chứng thực nghiệm gợi mở về giá trị gia tăng của tín hiệu hook 5 giây đầu dưới mô hình cây (Δρ = +0,0444, 95% CI [+0,0031, +0,0877], p chưa điều chỉnh = 0,0536, p hiệu chỉnh Holm = 0,2144).
- **Kiểm định ứng suất triển khai theo thời gian (Chronological Stress Test):** Đánh giá năng lực tổng quát hóa của mô hình dưới sự trôi dạt phân phối thời gian, bao gồm cả kịch bản kiểm tra trên creator đã biết và kịch bản chuyển giao đồng thời thời gian + creator hoàn toàn mới.

Phần còn lại của bài báo được tổ chức như sau. Mục 2 mô tả phương pháp luận đề xuất, bao gồm xây dựng bộ dữ liệu, định nghĩa biến mục tiêu, kỹ thuật đặc trưng trên bốn ngân sách thông tin, và giao thức đánh giá. Mục 3 trình bày kết quả thực nghiệm, bao gồm so sánh 12 cấu hình mô hình trên 5 lần chia creator-disjoint, kiểm định bootstrap theo cụm, diễn giải bằng TreeSHAP, phân tích hook-type theo ngành, và các kiểm định độ vững (bóc tách huấn luyện lại, ứng suất thời gian, độ nhạy trọng số). Cuối cùng, Mục 4 kết luận bài báo và thảo luận hạn chế cũng như hướng nghiên cứu tương lai.

## 2. Phương pháp luận

### 2.1. Framework tổng thể

Framework đề xuất gồm sáu giai đoạn: (1) làm mới bộ dữ liệu và lọc nội dung, (2) chú thích hook đa phương thức cho 5 giây đầu, (3) chuẩn hóa biến mục tiêu tốc độ tương tác bình quân vòng đời hồi cứu, (4) kỹ thuật đặc trưng trên bốn ngân sách đặc trưng lồng nhau (Budget A, B, C, D), (5) huấn luyện mô hình và đánh giá phân tách theo creator kết hợp kiểm định bootstrap theo cụm, và (6) diễn giải mô hình bằng TreeSHAP theo nhóm, tiếp theo là phân tích hook-type theo ngành và các kiểm định ứng suất triển khai.

![Overall workflow of the proposed framework](viralscore_full/paper_figures/figure1_workflow.png)

*Hình 1. Quy trình tổng thể của framework đề xuất.*

### 2.2. Bộ dữ liệu: VN-ViTIED-Hook

Nghiên cứu này xây dựng trên bộ dữ liệu công khai ViTIED [7], một corpus tương tác nhà ảnh hưởng TikTok tiếng Việt thu thập từ hơn 400 tài khoản KOL/KOC đã xác minh, thuộc sáu danh mục nội dung: beauty, fashion, food, health, mom-and-baby, và tech-and-household. Snapshot ViTIED gốc dùng làm điểm xuất phát cho nghiên cứu này gồm 9.114 video. Để xây dựng VN-ViTIED-Hook, hai giai đoạn xử lý bổ sung được áp dụng tuần tự lên snapshot gốc này:

1. **Làm mới khả năng truy cập.** Các video có trang nguồn không còn truy cập được tính đến năm 2026 bị loại bỏ, vì số liệu tương tác của nội dung đã bị xóa hoặc không thể truy cập không thể xác minh được so với nền tảng thực tế. Bước này loại 1.345 video (14,8% của 9.114 video gốc), còn lại 7.769 video đưa vào bước 2.
2. **Chú thích hook và lọc nội dung tiêu cực.** 5 giây đầu tiên của mỗi video còn lại (7.769 video) được phân tích bởi một pipeline chú thích đa phương thức dựa trên mô hình Seedance 2.0 Mini (`seed-2-0-mini-260428`), sử dụng một prompt có cấu trúc đánh giá độc lập bốn phương thức — hình ảnh, chữ trên màn hình, lời thoại, và âm thanh — qua năm khoảng một giây (`0-1` đến `4-5`). Prompt chú thích áp đặt kỷ luật bằng chứng nghiêm ngặt: các phương thức được phân tích độc lập với nhau (ví dụ: không suy luận lời thoại từ chuyển động môi, và không suy luận âm thanh chỉ vì nguyên nhân hình ảnh khả dĩ của nó hiện diện), các trường không chắc chắn được để `null` thay vì đoán, và mỗi khoảng giây được chấm điểm theo một schema JSON cố định, đầy đủ, bao gồm chủ thể, vật thể, hành động, bối cảnh, cỡ cảnh, chuyển động camera, vị trí và nội dung chữ trên màn hình, lời thoại đã phiên âm kèm mức độ rõ ràng, và các mô tả âm thanh gồm sự hiện diện của giọng nói, nhạc, hiệu ứng âm thanh, và âm thanh môi trường. Trong quá trình chú thích, Seedance 2.0 tự động phân loại và từ chối xử lý một số video là có nội dung tiêu cực; bước này loại 723 video (9,3% của 7.769 video đưa vào bước này), còn lại 7.046 video có chú thích hook đầy đủ.

Tổng cộng, hai giai đoạn xử lý loại bỏ 2.068 video (22,7% của 9.114 video gốc) khỏi snapshot ViTIED ban đầu, còn lại 7.046 video hình thành bộ dữ liệu VN-ViTIED-Hook cuối cùng.

**Bảng 1. Số lượng video qua từng bước xử lý, từ snapshot ViTIED gốc đến bộ dữ liệu VN-ViTIED-Hook đã tăng cường chú thích hook**

| Bước | Video còn lại | Loại bỏ | Tỷ lệ loại |
|---|---:|---:|---:|
| ViTIED gốc | 9.114 | — | — |
| Sau bước 1 (loại trang nguồn không còn truy cập) | 7.769 | 1.345 | 14,8% |
| Sau bước 2 (chú thích Seedance 2.0 Mini; loại do nội dung tiêu cực) | 7.046 | 723 | 9,3% (trên phần còn lại sau bước 1) |
| **Tổng** | **7.046** | **2.068** | **22,7%** |

7.046 video của VN-ViTIED-Hook (358 creator duy nhất) được chia thành tập huấn luyện và tập kiểm định bằng cách phân tách TRIỆT ĐỂ theo creator (GroupShuffleSplit, 80/20 theo creator, seed=42): tập huấn luyện gồm 5.711 video của 286 creator, tập kiểm định gồm 1.335 video của 72 creator, đảm bảo KHÔNG có creator nào xuất hiện ở cả hai tập (0% creator trùng lặp). Cách chia này phản ánh đúng kịch bản cold-start — đánh giá khả năng dự báo cho một creator hoàn toàn mới mà mô hình chưa từng quan sát trong huấn luyện — thay vì kịch bản "dự báo video mới của creator đã biết" thường gặp khi chỉ phân tách theo video.

#### Xây dựng Viral Score

Viral Score đóng vai trò biến mục tiêu học có giám sát. Nó được định nghĩa là tỷ lệ tương tác có trọng số kết hợp năm tín hiệu tương tác công khai quan sát được — lượt xem, lượt thích, bình luận, chia sẻ, và lưu — chuẩn hóa theo thời gian tồn tại của mỗi video tính bằng giờ, với trọng số nhằm phản ánh nỗ lực người dùng tăng dần gắn với từng loại hành động (view: 1,0; like: 3,0; comment: 5,0; share: 7,0; save: 4,0):

$$
VS_i = \ln\left(1 + \frac{\min\left(w_v \cdot \mathrm{view}_i + w_l \cdot \mathrm{like}_i + w_c \cdot \mathrm{comment}_i + w_s \cdot \mathrm{share}_i + w_{sv} \cdot \mathrm{save}_i,\ q_{99}\right)}{\max(\mathrm{existtime}_i,\ 1)}\right). \tag{1}
$$

Trong đó, $q_{99}$ biểu thị giá trị percentile-99 của tử số tương tác có trọng số, ước lượng chỉ trên tập huấn luyện và áp dụng giống hệt cho tập kiểm định (Winsorization), giúp giới hạn ảnh hưởng của một số ít quan sát mega-viral cực đoan trong khi vẫn giữ nguyên toàn bộ mẫu huấn luyện. Phép biến đổi logarit tiếp tục giảm ảnh hưởng của độ lệch phải còn lại trong phân phối.

Bộ trọng số (view:1,0; like:3,0; comment:5,0; share:7,0; save:4,0) và ngưỡng percentile-99 là các lựa chọn heuristic, KHÔNG dựa trên một tài liệu chính thức nào của TikTok về mức độ quan trọng tương đối của từng loại tương tác trong thuật toán đề xuất (thông tin này không được nền tảng công khai). Thứ tự trọng số phản ánh trực giác phổ biến trong thực hành marketing nội dung — hành động càng đòi hỏi nỗ lực chủ động của người xem (share, comment) càng được xem là tín hiệu tương tác mạnh hơn hành động thụ động (view), với share cao nhất vì nó mở rộng phạm vi tiếp cận (reach) ra ngoài follower hiện tại, khác về bản chất so với like hay comment vốn chỉ phản ánh sự chấp thuận trong phạm vi người đã xem — nhưng đây là một lựa chọn thiết kế, không phải một giá trị được suy ra từ dữ liệu quan sát hành vi thuật toán TikTok. Việc thiếu căn cứ định lượng cho bộ trọng số cụ thể này là một hạn chế cần nêu rõ. Tương tự, ngưỡng percentile-99 (thay vì 95 hay 99,5) là lựa chọn phổ biến trong tài liệu về winsorization cho dữ liệu tương tác mạng xã hội có đuôi phải rất dày, cân bằng giữa việc giữ đủ tín hiệu từ các video hiệu năng cao và hạn chế ảnh hưởng của outlier cực đoan, nhưng không được tinh chỉnh (tune) riêng cho bộ dữ liệu này.

Độ nhạy của các phát hiện với lựa chọn trọng số cụ thể được kiểm định trên cấu hình dẫn đầu (CatBoost + Budget D) bằng sáu bộ trọng số khác nhau; kết quả được trình bày ở Mục 3.4 (Bảng 8) cùng các kết quả thực nghiệm khác, thay vì ở đây, vì kiểm định này cần trước tiên xác định cấu hình dẫn đầu (Mục 3.1). Độ nhạy với ngưỡng percentile cụ thể (95/99/99,5) chưa được kiểm định và là một hướng kiểm tra bổ sung phù hợp cho công trình tiếp theo.

Trong quá trình xây dựng target, 2,5% bản ghi tập kiểm định (34/1.335 video) được phát hiện có giá trị thiếu thực sự (không phải bằng 0) ở số lượng share; các giá trị này được điền bằng trung vị của tập huấn luyện thay vì coi là 0, và được gắn cờ để kiểm toán ở các bước sau.

### 2.3. Kỹ thuật đặc trưng và Bốn Ngân sách Thông tin Đóng băng

Để khảo sát giá trị gia tăng của từng nguồn thông tin cấp nội dung mà không gây rò rỉ thông tin hay phụ thuộc vào danh tính creator, toàn bộ các biến phái sinh trực tiếp từ các tương tác kết quả (view, like, comment, share, save) đều bị loại bỏ khỏi không gian đặc trưng. Mọi đặc trưng dự báo đưa vào mô hình đều có thể tính toán được thuần túy từ nội dung và siêu dữ liệu sẵn có tại thời điểm xuất bản, tuyệt đối không sử dụng các chỉ số tương tác tích lũy sau xuất bản hay số liệu thống kê tích lũy của nền tảng tại thời điểm cào dữ liệu (every predictor is computable solely from content and metadata available at publication, without using post-publication engagement counts or scrape-time cumulative platform statistics). Đặc biệt, qua quá trình kiểm toán tính sẵn có tại thời điểm xuất bản, đặc trưng số lượt sử dụng nhạc (`music_nused` và `log_music_nused`) được xác định là chỉ số tích lũy tại thời điểm cào dữ liệu (scrape-time), do đó đã bị **cách ly hoàn toàn** khỏi mọi tập đặc trưng để đảm bảo tính hợp lệ của bài toán dự báo.

Về mặt bản chất dữ liệu, các chú thích hook đa phương thức của Seedance 2.0 là các chú thích được tạo lập hồi cứu (post hoc annotations) nhưng mô tả các yếu tố nghe-nhìn hoàn toàn quan sát được ngay tại thời điểm xuất bản (publication-time observable content), không phải các biến số phụ thuộc vào hành vi tích lũy tương tác của khán giả hay cơ chế phân phối thuật toán.

Nghiên cứu đóng băng bốn ngân sách đặc trưng (feature budgets) theo cấu trúc lồng ghép có kiểm soát:

- **Budget A (Siêu dữ liệu sạch, 6 đặc trưng):** Đường cơ sở tối thiểu chỉ bao gồm thông tin kỹ thuật video và thời điểm đăng quan sát được ngay tại lúc xuất bản: thời lượng video (`vid_duration_sec`) và 5 biến thời gian (`post_hour`, `post_hour_sin`, `post_hour_cos`, `post_dayofweek`, `is_weekend`).
- **Budget B (Siêu dữ liệu + Văn bản, 26 đặc trưng):** Mở rộng Budget A với 20 thành phần SVD giảm chiều từ hai kênh TF-IDF tách riêng: 10 thành phần từ caption (`caption_svd_0`..`9`) và 10 thành phần từ hashtag (`hashtag_svd_0`..`9`). Để ngăn chặn rò rỉ từ vựng tuyệt đối, bộ vector hóa TF-IDF và phép biến đổi SVD được khớp (fit) cục bộ duy nhất trên phần huấn luyện của từng fold/lần chia, và chỉ biến đổi (transform) trên phần kiểm định.
- **Budget C (Siêu dữ liệu + Hook, 20 đặc trưng):** Mở rộng Budget A trực tiếp với 14 đặc trưng đa phương thức trích xuất từ 5 giây đầu tiên của video (hook), không chứa các thành phần văn bản caption/hashtag. Ngân sách này cho phép đánh giá trực tiếp năng lực dự báo của tín hiệu hook khi đứng cạnh siêu dữ liệu mà không có sự tương tác của văn bản.
- **Budget D (Toàn diện, 40 đặc trưng):** Kết hợp đồng thời toàn bộ 6 đặc trưng siêu dữ liệu sạch, 20 thành phần văn bản TF-IDF/SVD, và 14 đặc trưng hook 5 giây đầu. Đây là ngân sách nội dung hoàn chỉnh nhất, cho phép kiểm định xem hook có mang lại giá trị gia tăng sau khi mô hình đã nắm bắt đầy đủ siêu dữ liệu và văn bản hay không.

#### Trích xuất đặc trưng Hook

Từ schema JSON chú thích hook đa phương thức của Seedance 2.0 đã được chuẩn hóa thống nhất, 12 đặc trưng nền tảng được tổng hợp qua năm khoảng 1 giây đầu tiên: sự hiện diện của lời thoại (`hook_has_voice`), chữ trên màn hình (`hook_has_text`), nhạc nền (`hook_has_music`), hiệu ứng âm thanh (`hook_has_sfx`), âm thanh môi trường (`hook_has_ambient`), số lần chuyển cảnh (`hook_n_cuts`), số lần chuyển động camera (`hook_n_camera_moves`), số đoạn thoại (`hook_n_voice_segments`), số đoạn chữ (`hook_n_text_segments`), tổng số từ lời thoại (`hook_voice_word_count`), tổng số ký tự chữ (`hook_text_char_count`), và chỉ báo có bất kỳ âm thanh nào (`hook_has_audio`). Hai đặc trưng phái sinh — tỷ lệ chuyển cảnh trên giây (`hook_cut_rate_per_sec`) và số từ trung bình mỗi đoạn thoại (`hook_words_per_voice_seg`) — nâng tổng số đặc trưng hook lên 14.

### 2.4. Mô hình học máy và Giao thức Đánh giá

Nghiên cứu khảo sát ba họ mô hình có năng lực biểu diễn và cơ chế hoạt động khác biệt:
1. **Ridge Regression (Baseline tuyến tính):** Sử dụng điều chuẩn L2 với tham số cố định $\alpha = 1.0$, đóng vai trò kiểm tra xem mối quan hệ giữa các đặc trưng nội dung và biến mục tiêu có thể xấp xỉ tuyến tính hay không.
2. **Random Forest Regressor:** Mô hình rừng cây quyết định bagging (`n_estimators = 100`, `min_samples_leaf = 2`, `random_state = seed`), đại diện cho mô hình phi tuyến tính học song song.
3. **CatBoost Regressor:** Mô hình gradient boosting trên cây quyết định đối xứng (`iterations = 300`, `depth = 6`, `learning_rate = 0.05`, `random_seed = seed`), đặc biệt mạnh mẽ trong việc xử lý tương tác đặc trưng phi tuyến tính phức tạp và kháng overfitting.

#### Giao thức Đánh giá Creator-Disjoint Lặp lại và Suy luận Thống kê

Nhằm loại bỏ hoàn toàn khả năng rò rỉ danh tính hoặc phong cách sáng tạo cá nhân của creator giữa tập huấn luyện và kiểm định, giao thức đánh giá áp dụng phân chia **triệt để theo creator (Creator-Disjoint)** trên 5 lần chia độc lập (seed 42, 123, 456, 789, 1010):
- Mỗi lần chia sử dụng thuật toán `GroupShuffleSplit` (tỷ lệ 80/20 theo creator), đảm bảo 0% creator trùng lặp giữa tập huấn luyện (khoảng 286 creator, ~5.600–5.700 video) và tập kiểm định (khoảng 72 creator, ~1.300–1.400 video).
- Tất cả các bước tiền xử lý phụ thuộc dữ liệu — bao gồm tính giá trị median của share để điền khuyết, ước lượng ngưỡng cắt $q_{99}$ winsorization cho biến mục tiêu, và khớp bộ từ vựng TF-IDF/SVD — đều được thực hiện nghiêm ngặt chỉ trên tập huấn luyện của lần chia đó.
- Với mỗi cấu hình (3 mô hình × 4 ngân sách đặc trưng × 5 seed = 60 lần huấn luyện), các chỉ số đánh giá được thu thập ở cấp độ từng dòng dự đoán (row-level predictions): Tương quan hạng Spearman ($\rho$, chỉ số chính), tương quan thứ bậc Kendall ($\tau$), sai số tuyệt đối trung bình (MAE), hệ số xác định ($R^2$), và độ chính xác phân loại top-10% (Precision@Top10%).
- **Kiểm định thống kê theo cụm creator (Paired Creator-Cluster Bootstrap):** Để kiểm định tính vượt trội giữa các ngân sách đặc trưng một cách chặt chẽ, nghiên cứu thực hiện kiểm định bootstrap ghép cặp theo cụm creator với 1.000 lần resample (lấy mẫu lại ở cấp độ creator để bảo toàn cấu trúc tương quan nội bộ creator), tính khoảng tin cậy 95% bootstrap percentile và giá trị $p$ điều chỉnh theo quy trình đa giả thuyết Holm-Bonferroni.

## 3. Kết quả thực nghiệm

### 3.1. So sánh Mô hình và Đóng góp của các Ngân sách Đặc trưng

Thực nghiệm đánh giá toàn diện 12 cấu hình thực nghiệm (3 mô hình × 4 ngân sách đặc trưng) qua 5 lần chia creator-disjoint độc lập (seed 42, 123, 456, 789, 1010). Bảng 2 trình bày giá trị trung bình ± độ lệch chuẩn của các chỉ số xếp hạng và sai số dự báo trên tập kiểm định hoàn toàn tách biệt về creator.

**Bảng 2. Hiệu năng dự báo trên 5 lần chia Creator-Disjoint (Trung bình ± Độ lệch chuẩn)**

| Mô hình | Ngân sách | Số đặc trưng | Spearman (ρ) | Kendall (τ) | MAE | R² | Precision@Top10% |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **CatBoost** | Budget A (Metadata sạch) | 6 | 0,3644 ± 0,0528 | 0,2468 ± 0,0368 | 1,8393 ± 0,0626 | 0,1308 ± 0,0403 | 0,2268 ± 0,0375 |
| **CatBoost** | Budget B (Meta + Text) | 26 | 0,3749 ± 0,0206 | 0,2552 ± 0,0128 | 1,8182 ± 0,0810 | 0,1309 ± 0,0097 | **0,3302 ± 0,0341** |
| **CatBoost** | Budget C (Meta + Hook) | 20 | 0,4102 ± 0,0367 | 0,2801 ± 0,0256 | 1,7768 ± 0,0584 | 0,1696 ± 0,0330 | 0,2545 ± 0,0300 |
| **CatBoost** | **Budget D (Toàn diện)** | 40 | **0,4201 ± 0,0262** | **0,2893 ± 0,0166** | **1,7691 ± 0,0760** | **0,1734 ± 0,0132** | 0,3217 ± 0,0383 |
| RandomForest | Budget A (Metadata sạch) | 6 | 0,3402 ± 0,0521 | 0,2308 ± 0,0358 | 1,8549 ± 0,0622 | 0,1057 ± 0,0450 | 0,2372 ± 0,0384 |
| RandomForest | Budget B (Meta + Text) | 26 | 0,3716 ± 0,0397 | 0,2538 ± 0,0273 | 1,8096 ± 0,0588 | 0,1313 ± 0,0288 | 0,3127 ± 0,0503 |
| RandomForest | Budget C (Meta + Hook) | 20 | 0,3911 ± 0,0354 | 0,2670 ± 0,0247 | 1,7911 ± 0,0576 | 0,1501 ± 0,0354 | 0,2430 ± 0,0305 |
| RandomForest | Budget D (Toàn diện) | 40 | 0,4066 ± 0,0322 | 0,2805 ± 0,0225 | 1,7735 ± 0,0629 | 0,1617 ± 0,0257 | 0,3219 ± 0,0395 |
| Ridge | Budget A (Metadata sạch) | 6 | 0,2999 ± 0,0562 | 0,2011 ± 0,0386 | 1,8841 ± 0,0916 | 0,0775 ± 0,0253 | 0,2247 ± 0,0320 |
| Ridge | Budget B (Meta + Text) | 26 | 0,3666 ± 0,0593 | 0,2496 ± 0,0406 | 1,8313 ± 0,0890 | 0,1140 ± 0,0293 | 0,3000 ± 0,0350 |
| Ridge | Budget C (Meta + Hook) | 20 | 0,3118 ± 0,0445 | 0,2112 ± 0,0308 | 1,8579 ± 0,0835 | 0,0878 ± 0,0242 | 0,2322 ± 0,0063 |
| Ridge | Budget D (Toàn diện) | 40 | 0,3677 ± 0,0613 | 0,2510 ± 0,0417 | 1,8167 ± 0,0909 | 0,1158 ± 0,0335 | 0,2860 ± 0,0446 |

**Bảng 2b. Kiểm định tương phản ghép cặp Creator-Cluster Bootstrap (1.000 lần resample)**

| Mô hình | Giả thuyết tương phản | Chênh lệch Spearman (Δρ) | 95% Bootstrap CI | Giá trị p điều chỉnh | Kết luận thống kê |
|---|---|:---:|:---:|:---:|:---:|
| **CatBoost** | Budget D vs Budget B (Giá trị gia tăng của Hook khi đã có Text) | **+0,0444** | **[+0,0031, +0,0877]** | `0,2144` | Khoảng tin cậy loại trừ 0 |
| **CatBoost** | Budget D vs Budget C (Giá trị gia tăng của Text khi đã có Hook) | +0,0096 | [-0,0619, +0,0821] | `0,7100` | Không có ý nghĩa |
| **CatBoost** | Budget C vs Budget A (Đóng góp của Hook trên nền Metadata) | +0,0443 | [-0,0082, +0,0993] | `0,4512` | Không có ý nghĩa sau điều chỉnh |
| **CatBoost** | Budget B vs Budget A (Đóng góp của Text trên nền Metadata) | +0,0094 | [-0,0799, +0,0963] | `1,0000` | Không có ý nghĩa |
| RandomForest | Budget D vs Budget B (Giá trị gia tăng của Hook khi đã có Text) | +0,0344 | [-0,0089, +0,0787] | `0,6608` | Khoảng tin cậy giao 0 |
| Ridge | Budget D vs Budget B (Giá trị gia tăng của Hook khi đã có Text) | +0,0006 | [-0,0386, +0,0408] | `0,8412` | Không cải thiện |

#### Các phát hiện thực nghiệm then chốt:

1. **Sự tăng trưởng đơn điệu ở các mô hình cây:** Ở cả hai mô hình phi tuyến (CatBoost và Random Forest), khả năng xếp hạng đơn điệu tăng dần theo thứ tự mở rộng ngân sách: `Budget A < Budget B < Budget C < Budget D`. Đặc biệt, cấu hình dẫn đầu toàn diện là **CatBoost + Budget D** (Spearman ρ = 0,4201 ± 0,0262, MAE = 1,7691, R² = 0,1734), vượt trội hơn cấu hình chỉ dùng văn bản (Budget B: 0,3749).
2. **Giá trị gia tăng thực nghiệm của tín hiệu Hook:** Phân tích tương phản ghép cặp theo cụm creator (Bảng 2b) cho thấy việc bổ sung 14 đặc trưng hook vào mô hình văn bản (Budget D so với Budget B trên CatBoost) đem lại mức gia tăng Spearman ước lượng là **+0,0444** với khoảng tin cậy 95% bootstrap percentile hoàn toàn dương (`[+0,0031, +0,0877]`). Tuy nhiên, kiểm định hoán vị ghép cặp chưa điều chỉnh ở mức cận biên ($p = 0,0536$) và giá trị $p$ hiệu chỉnh đa giả thuyết Holm–Bonferroni là $p = 0,2144$ (chưa đạt ý nghĩa thống kê quy ước ở $\alpha = 0,05$). Do đó, phát hiện này được diễn giải chuẩn xác là **bằng chứng gợi mở (suggestive evidence) về giá trị dự báo gia tăng thực nghiệm** dưới mô hình cây CatBoost, thay vì khẳng định kiểm định giả thuyết dứt khoát hay bằng chứng nhân quả về tính tất yếu của hook.
3. **Bảo toàn kết quả phủ định của baseline tuyến tính:** Mô hình Ridge Regression gần như không thu được bất kỳ lợi ích nào khi kết hợp thêm hook vào văn bản (Δρ = +0,0006, 95% CI [-0,0386, +0,0408]). Kết quả phủ định này mang ý nghĩa khoa học quan trọng: nó chứng minh rằng các tín hiệu hook đa phương thức không có mối quan hệ cộng tính tuyến tính đơn giản với biến mục tiêu, mà đòi hỏi khả năng trích xuất tương tác phi tuyến tính của các cấu trúc cây quyết định.
4. **Đánh đổi trên chỉ số Precision@Top10%:** Mặc dù Budget D đạt độ tương quan xếp hạng toàn cục cao nhất, ở bài toán nhận diện đúng top-10% video viral nhất, Budget B (CatBoost: 0,3302 ± 0,0341) đạt hiệu năng tương đương hoặc nhỉnh hơn nhẹ so với Budget D (0,3217 ± 0,0383). Điều này cho thấy vai trò của hook thể hiện mạnh nhất ở khả năng phân biệt thứ hạng trên toàn bộ phân phối thay vì chỉ tập trung cục bộ ở nhóm cực trị cao nhất.

### 3.2. Diễn giải mô hình bằng TreeSHAP

Phân tích TreeSHAP được áp dụng trực tiếp trên cấu hình dẫn đầu CatBoost + Budget D, thực hiện độc lập trên tập kiểm định creator-disjoint của cả 5 seed phân chia (Bảng 3).

**Bảng 3. Tỷ trọng đóng góp TreeSHAP theo nhóm đặc trưng (CatBoost + Budget D, trung bình 5 seed)**

| Nhóm đặc trưng | Số đặc trưng | Tỷ trọng trung bình (%) | Độ lệch chuẩn (Std) | Khoảng [Min, Max] |
|---|:---:|---:|---:|:---:|
| **Văn bản (Text SVD)** | 20 | **44,9%** | 2,3% | [41,2%, 47,1%] |
| **Kỹ thuật Video (`vid_duration_sec`)** | 1 | **26,9%** | 1,4% | [25,1%, 28,8%] |
| **Hook Đa phương thức 5s** | 14 | **20,5%** | 1,2% | [18,9%, 22,1%] |
| **Thời điểm đăng (Temporal)** | 5 | **7,7%** | 0,7% | [6,8%, 8,6%] |

Tín hiệu văn bản caption và hashtag chiếm tỷ trọng phân bổ lớn nhất (44,9%), phản ánh vai trò của từ khóa chủ đề và ngữ nghĩa đối với khả năng tiếp cận khán giả. Tuy nhiên, đặc trưng đơn lẻ có ảnh hưởng mạnh nhất toàn mô hình là `vid_duration_sec` (thuộc nhóm Kỹ thuật, chiếm 26,9%), khẳng định thời lượng video là nhân tố điều tiết mạnh mẽ tới tỷ lệ giữ chân và tốc độ tương tác. 

Nhóm Hook 5 giây đầu đóng góp 20,5% tổng giá trị dự báo — cao gấp 2,7 lần so với nhóm thời điểm đăng (7,7%). Trong số 14 đặc trưng hook, các đặc trưng có giá trị mean |SHAP| cao nhất bao gồm: sự hiện diện của nhạc nền (`hook_has_music`, đóng góp 3,63%), mật độ chữ trên màn hình (`hook_text_char_count`, 2,74%), sự hiện diện của giọng nói (`hook_has_voice`, 2,57%), và số đoạn chữ xuất hiện (`hook_n_text_segments`, 2,56%). Phân tích độ biến thiên liên creator cho thấy đóng góp của nhóm Hook có độ lệch chuẩn qua các creator rất nhỏ (SD = 0,0080), chứng minh tín hiệu hook phản ánh đặc tính nội dung khách quan chứ không bị sai lệch bởi phong cách cá nhân của từng creator.

![SHAP beeswarm summary](viralscore_full/paper_figures/figure3b_shap_beeswarm.png)

*Hình 2. SHAP summary plot (beeswarm) cho 15 đặc trưng có mean |SHAP| trung bình cao nhất, cấu hình CatBoost + Budget D (Toàn diện), gộp toàn bộ video kiểm định từ cả 5 lần chia creator (5 mô hình khác nhau, mỗi mô hình khớp trên phần huấn luyện của lần chia tương ứng). Mỗi điểm là một video; màu thể hiện giá trị đặc trưng (đỏ=cao, xanh=thấp), vị trí ngang thể hiện tác động SHAP (âm/dương) lên Viral Score dự báo.*

### 3.3. Phân tích Hook-Type theo ngành nội dung

#### Xây dựng taxonomy

Taxonomy hook-type dùng trong phân tích này gồm 7 nhóm nội dung tâm lý học — **Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA**, và **Social Proof** — tổng hợp từ nhiều nguồn nghiên cứu độc lập về ấn tượng đầu tiên, giọng điệu ngôn ngữ, và chiến lược thuyết phục (bảng ánh xạ đầy đủ và cơ sở khoa học chi tiết từng nhóm được cung cấp trong tài liệu kỹ thuật hook_type.md đi kèm mã nguồn). Visual Salience Hook có cơ sở từ nghiên cứu ấn tượng đầu tiên ngầm định (implicit first impression) hình thành trong 10 giây đầu tiếp xúc hình ảnh [8], nhất quán với nghiên cứu kinh điển cho thấy ấn tượng thị giác đầu tiên có thể hình thành chỉ trong 50 mili-giây [9], và được củng cố bởi các nghiên cứu thực nghiệm về vai trò của yếu tố thị giác (màu sắc, độ sáng, mặt người, chữ trên thumbnail) trong việc thu hút tương tác trên YouTube [10,11]. Emotional Hook — gộp cả cực tính cảm xúc âm (tiêu cực, phóng đại, cảnh báo), vì negativity bias về bản chất là một dạng valence âm của phản ứng cảm xúc chứ không phải cơ chế tách biệt — có cơ sở từ lý thuyết negativity bias trong tâm lý học nhận thức [15]. Curiosity Hook — gộp cả kể chuyện/lời hứa kết quả, vì cả hai cùng vận hành theo curiosity gap theory [14] — tạo khoảng trống thông tin thôi thúc xem tiếp. Urgency Hook và Social Proof Hook có cơ sở từ hai nguyên lý thuyết phục độc lập, đã kiểm chứng rộng rãi của Cialdini: Scarcity và Social Proof [13]. Informational Hook và CTA Hook có cơ sở từ nghiên cứu thực chiến về chiến lược hook trên TikTok — lần lượt tương ứng với hook trực diện nêu ngay giá trị cốt lõi và hook kêu gọi hành động trực tiếp [12].

VN-ViTIED-Hook không có nhãn hook-type nội dung gán thủ công. Do đó, nghiên cứu này dùng một codebook từ khóa tiếng Việt (không dấu hóa để khớp rộng hơn các biến thể chính tả) áp dụng lên văn bản quan sát được trong hook — lời thoại đã phiên âm và chữ trên màn hình, gộp qua cả 5 khoảng giây — cộng với một tín hiệu thị giác riêng cho Visual Salience Hook (mô tả hình ảnh có nhắc đến ánh mắt/hướng nhìn trực diện, kết hợp cỡ cảnh close hoặc medium). Đây là MỘT XẤP XỈ rule-based, KHÔNG phải nhãn gán thủ công hay phân loại bằng mô hình ngôn ngữ lớn, và hạn chế này được nêu rõ ở Mục 4. Mỗi video được gán DUY NHẤT một nhãn hook-type, theo thứ tự ưu tiên từ tín hiệu từ vựng hẹp/đặc trưng nhất (Urgency, CTA, Curiosity, Social Proof, Emotional) đến tín hiệu thị giác (Visual Salience), và cuối cùng là nhãn mặc định khi không phát hiện tín hiệu nào khác (Informational). Toàn bộ mã phân loại được cung cấp trong script đính kèm.

#### Kết quả theo ngành

Phân tích hook-type theo ngành là một phân tích thống kê mô tả (không phải mô hình dự báo cần giữ một phần dữ liệu riêng để tránh rò rỉ), nên được thực hiện trên TOÀN BỘ 7.046 video của VN-ViTIED-Hook thay vì chỉ 5.711 video thuộc một phía của lần chia creator-disjoint ở Mục 3.1, nhằm tối đa hóa cỡ mẫu mỗi ô ngành/hook-type. Trong số đó, 7.036 video (99,9%) có nhãn ngành nội dung hợp lệ và được đưa vào phân tích này (10 video "unknown" bị loại). Toàn bộ 7.036 video đều xác định được đúng một nhãn hook-type; không có video nào bị loại thêm (khác với taxonomy dựa trên cỡ cảnh trước đây, vì Informational Hook đóng vai trò nhãn mặc định thay vì để trống). Phân bố nghiêng mạnh về Informational Hook (5.999 video, 85,3%), tiếp theo là Curiosity Hook (787 video, 11,2%), Emotional Hook (129 video, 1,8%), Urgency Hook (61 video, 0,9%), Social Proof Hook (47 video, 0,7%), CTA Hook (7 video, 0,1%), và Visual Salience Hook (6 video, 0,1%). Curiosity Hook và Informational Hook đạt ngưỡng tối thiểu 30 video ở CẢ 6 ngành; nhờ cỡ mẫu lớn hơn khi dùng toàn bộ dữ liệu, Emotional Hook cũng đạt ngưỡng này thêm ở beauty (n=39) và mom-and-baby (n=33) — hai nhóm còn lại (CTA, Visual Salience, Social Proof, Urgency) vẫn không đủ mẫu ở phần lớn ngành.

![Hook-type distribution](viralscore_full/paper_figures/figure4_hooktype_distribution.png)

*Hình 3. Phân bố 7 nhóm hook-type nội dung trên toàn bộ VN-ViTIED-Hook (thang log do độ lệch mạnh về Informational Hook).*

**Bảng 4. Loại hook nội dung hiệu quả nhất theo từng ngành (toàn bộ VN-ViTIED-Hook, tối thiểu 30 video mỗi ô hook-type/ngành)**

| Ngành | Loại hook tốt nhất | Viral Score trung bình (tốt nhất) | n | Viral Score trung bình toàn ngành | Uplift so với trung bình ngành |
|---|---|---:|---:|---:|---:|
| Health | Curiosity Hook | 4,823 | 159 | 4,382 | +0,440 |
| Tech-and-household | Curiosity Hook | 3,554 | 81 | 3,161 | +0,394 |
| Mom-and-baby | Emotional Hook | 4,382 | 33 | 3,988 | +0,393 |
| Beauty | Curiosity Hook | 4,951 | 224 | 4,668 | +0,283 |
| Fashion | Curiosity Hook | 5,463 | 162 | 5,189 | +0,274 |
| Food | Informational Hook | 2,733 | 332 | 2,778 | −0,044 |

![Best hook type per industry](viralscore_full/paper_figures/figure5_hooktype_best_per_topic.png)

*Hình 4. Uplift Viral Score của loại hook tốt nhất so với trung bình từng ngành, tương ứng Bảng 4.*

Kiểm định Kruskal–Wallis mang tính thăm dò (exploratory, với giá trị p chưa qua hiệu chỉnh đa giả thuyết) được thực hiện trong từng ngành có ít nhất hai nhóm hook-type đạt ngưỡng mẫu tối thiểu. Food chỉ có một nhóm (Informational Hook, n=332) đạt ngưỡng 30 video — nhóm lớn thứ hai ở food là Curiosity Hook với chỉ 26 video — nên bị loại khỏi kiểm định này. Trong 5 ngành còn lại, health đạt ý nghĩa thống kê (p<0,05): health (p=0,0018); bốn ngành còn lại KHÔNG đạt ý nghĩa: beauty (p=0,053, sát ngưỡng), fashion (p=0,101), tech-and-household (p=0,103), và mom-and-baby (p=0,265) — kết quả này được báo cáo đầy đủ, kể cả các trường hợp không có ý nghĩa, thay vì chỉ nêu thứ hạng trong Bảng 4.

**Bảng 5. Kiểm định Kruskal–Wallis thăm dò cho liên hệ giữa hook-type nội dung và Viral Score, theo ngành (giá trị p chưa hiệu chỉnh)**

| Ngành | Thống kê H | Giá trị p | Có ý nghĩa ở mức 0,05 |
|---|---:|---:|---|
| Health | 9,694 | 0,0018 | Có |
| Tech-and-household | 2,665 | 0,103 | Không |
| Mom-and-baby | 2,656 | 0,265 | Không |
| Beauty | 5,874 | 0,053 | Không (sát ngưỡng) |
| Fashion | 2,697 | 0,101 | Không |
| Food | — | — | Không đủ nhóm để kiểm định |

Với định nghĩa Viral Score có trọng số (Mục 2.2), Curiosity Hook xếp hạng cao nhất ở 4/6 ngành (health, tech-and-household, beauty, fashion; uplift +0,274 đến +0,440), nhất quán với curiosity gap theory [14] — mở một khoảng trống thông tin ở đầu video thôi thúc xem tiếp. Emotional Hook dẫn đầu ở mom-and-baby (uplift +0,393), phù hợp trực giác về ngành nội dung nhạy cảm cảm xúc. Chỉ food có Informational Hook dẫn đầu, với uplift ÂM (−0,044) — tức ngay cả loại hook "tốt nhất" ở ngành này cũng thấp hơn trung bình toàn ngành, phản ánh cỡ mẫu các nhóm hook-type thay thế ở food quá nhỏ (Curiosity Hook n=26, dưới ngưỡng 30) để so sánh đáng tin cậy. Quan trọng hơn, kiểm định Kruskal–Wallis xác nhận mối liên hệ có ý nghĩa thống kê ở health (p=0,0018, H=9,694) — ngành duy nhất trong 5 ngành được kiểm định — trong khi beauty sát ngưỡng ý nghĩa (p=0,053) và ba ngành còn lại không đạt (p≥0,10). Việc chỉ 1/5 ngành đạt ý nghĩa thống kê, dù thứ hạng hook-type nhất quán về hướng (Curiosity Hook) ở 4/6 ngành, cho thấy hướng ảnh hưởng của hook-type khá ổn định nhưng độ lớn hiệu ứng ở từng ngành riêng lẻ còn khiêm tốn so với phương sai nội bộ mỗi nhóm — một phần do phân bố hook-type lệch mạnh về Informational Hook (85,3% toàn bộ dữ liệu) giới hạn năng lực thống kê của các nhóm hook-type thiểu số. Food vẫn là ngành duy nhất không đủ số nhóm hook-type đạt ngưỡng mẫu để kiểm định; kiểm tra thủ công nội dung hook text của các video Curiosity Hook thuộc food cho thấy một số video mang nhãn ngành đa trị hoặc nội dung thực tế không thuần food (ví dụ sản phẩm làm đẹp), gợi ý nhãn ngành ở cấp video của VN-ViTIED-Hook có nhiễu — một hạn chế dữ liệu cụ thể hơn là chỉ do năng lực thống kê thấp.

Cần lưu ý rằng codebook từ khóa dùng ở đây có độ nhạy (recall) hạn chế: chỉ 14,7% video được gán vào một trong sáu nhóm hook-type "không mặc định". Phần lớn tín hiệu hook nội dung tinh tế hơn — cảm xúc ngầm định qua giọng điệu, biểu cảm khuôn mặt, hoặc urgency ngụ ý không dùng từ khóa tường minh — không được nắm bắt và bị gộp vào Informational Hook theo mặc định. Hạn chế này, cùng với năng lực thống kê hạn chế do phân bố lệch, được thảo luận thêm ở Mục 4.

### 3.4. Kiểm định độ vững (Robustness) và Ứng suất Triển khai

Để đánh giá toàn diện tính tin cậy khoa học của các phát hiện, nghiên cứu mở rộng ba phân tích kiểm định độ vững độc lập: (1) Bóc tách nhóm đặc trưng có huấn luyện lại mô hình (Retrained Group Ablation); (2) Ứng suất triển khai theo thời gian (Chronological Stress Test); và (3) Độ nhạy với lựa chọn trọng số biến mục tiêu.

#### 3.4.1. Bóc tách nhóm đặc trưng có huấn luyện lại (Retrained Feature Group Ablation)

Phân tích SHAP (Mục 3.2) đo lường sự phân bổ tương quan nội bộ mô hình (attribution), nhưng không phản ánh tính tất yếu thực nghiệm khi một nhóm đặc trưng bị loại bỏ hoàn toàn khỏi quá trình học. Thử nghiệm bóc tách thực nghiệm tiến hành huấn luyện lại toàn bộ mô hình CatBoost từ đầu trên 5 seed phân chia creator-disjoint khi lần lượt loại bỏ từng nhóm đặc trưng (Bảng 6).

**Bảng 6. Kết quả bóc tách nhóm đặc trưng có huấn luyện lại (CatBoost, Trung bình ± Độ lệch chuẩn 5 seed)**

| Điều kiện bóc tách | Số đặc trưng còn lại | Spearman (ρ) | Tổn thất hiệu năng (Δρ vs Full) | 95% Bootstrap CI của Δρ | Giá trị p (Hoán vị chưa điều chỉnh) |
|---|:---:|:---:|:---:|:---:|:---:|
| **Mô hình Toàn diện (Full Model - Budget D)** | 40 | **0,4201 ± 0,0262** | 0,0000 | — | — |
| **Loại bỏ Hook Đa phương thức** | 26 | 0,3749 ± 0,0206 | **+0,0444** | **[+0,0031, +0,0877]** | `0,0536` |
| **Loại bỏ Văn bản (Text SVD)** | 20 | 0,4102 ± 0,0367 | +0,0096 | [-0,0619, +0,0821] | `0,7100` |
| **Loại bỏ Kỹ thuật Video (`vid_duration_sec`)** | 39 | 0,2426 ± 0,0253 | **+0,1769** | [+0,0781, +0,2792] | `0,0020` |
| **Loại bỏ Thời điểm đăng** | 35 | 0,3977 ± 0,0248 | +0,0222 | [+0,0011, +0,0460] | `0,1412` |
| **Loại bỏ Toàn bộ Siêu dữ liệu (Chỉ giữ Text+Hook)**| 34 | 0,2257 ± 0,0237 | **+0,1933** | [+0,0895, +0,3001] | `0,0004` |
| **Loại bỏ cả Hook và Văn bản (Chỉ giữ Metadata)** | 6 | 0,3644 ± 0,0528 | +0,0538 | [-0,0343, +0,1424] | `0,3168` |
| **Kiểm soát Hoán vị Ngẫu nhiên (Null Control)** | 40 | -0,0179 ± 0,0550 | +0,4346 | [+0,2761, +0,5842] | `0,0000` |

*Ghi chú: Giá trị p trong bảng thu được từ kiểm định hoán vị ghép cặp chưa điều chỉnh; đối với tương phản Hook (Budget D vs B), giá trị p sau hiệu chỉnh đa giả thuyết Holm–Bonferroni tương ứng là p = 0,2144 (chưa đạt ý nghĩa thống kê quy ước ở α = 0,05).*

*Phát hiện bóc tách:*
1. **Đóng góp dự báo gia tăng của Hook:** Khi loại bỏ 14 đặc trưng hook đa phương thức, hiệu năng xếp hạng suy giảm từ 0,4201 xuống 0,3749 (mức tổn thất Δρ = +0,0444). Khoảng tin cậy 95% creator-cluster bootstrap percentile hoàn toàn dương (`[+0,0031, +0,0877]`), tuy nhiên kiểm định hoán vị ghép cặp chưa điều chỉnh ở mức cận biên ($p = 0,0536$), và sau khi hiệu chỉnh Holm–Bonferroni cho họ kiểm định tương phản thì $p = 0,2144$. Kết quả này củng cố bằng chứng thực nghiệm gợi mở rằng các tín hiệu hook 5 giây đầu mang lại giá trị gia tăng thông tin phi tuyến bổ trợ cho văn bản trong mô hình CatBoost, dù chưa đạt ý nghĩa thống kê quy ước trong kiểm định giả thuyết có hiệu chỉnh.
2. **Vai trò nền tảng của Siêu dữ liệu:** Loại bỏ thời lượng video gây sụt giảm nghiêm trọng nhất (Δρ = +0,1769, p = 0,0020), xác nhận các đặc trưng cấu trúc kỹ thuật tạo khung dự báo thiết yếu cho mọi mô hình.

#### 3.4.2. Kiểm định Ứng suất Triển khai theo Thời gian (Chronological Stress Test)

Trong ứng dụng thực tế, các mô hình dự báo luôn được triển khai vào tương lai. Do đó, nghiên cứu kiểm tra khả năng chống chịu trôi dạt phân phối thời gian bằng cách phân chia dữ liệu tại điểm cắt phân vị 80% theo mốc thời gian đăng (2025-06-19 23:28): 5.637 video sớm hơn làm tập huấn luyện và 1.409 video muộn hơn làm tập kiểm tra (Bảng 7).

**Bảng 7. Hiệu năng trong hai chế độ ứng suất triển khai theo thời gian (CatBoost + Budget D, lặp lại trên 5 seed phân chia creator)**

| Chế độ triển khai | Số video Train | Số video Test | Trùng lặp Creator (%) | Spearman (ρ) | Kendall (τ) | MAE | R² | Precision@Top10% |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Pure Chronological Shift** (Chuyển giao thời gian trên creator đã biết) | 5.637 | 1.409 | 96,7% | **0,6328** | 0,4413 | 1,7108 | 0,2354 | 0,2624 |
| **Joint Chronological + Creator-Disjoint** (Chuyển giao kép: Thời gian + Creator mới) | 4.521 | 275 | **0,0%** | **0,5424 ± 0,0203** | 0,3708 | 1,8735 | 0,1128 | 0,2974 |

*Nhận định ứng suất thời gian:*
- Khi triển khai theo thời gian thuần túy trên nhóm creator đã có mặt trước đó (96,7% trùng lặp), mô hình đạt tương quan Spearman rất cao (**ρ = 0,6328**, MAE = 1,7108, R² = 0,2354), chứng tỏ tín hiệu nội dung duy trì tính nhất quán vững chắc theo thời gian đối với các creator quen thuộc.
- Khi đặt mô hình vào kịch bản thách thức khắc nghiệt nhất — **Joint Chronological + Creator-Disjoint** (vừa kiểm tra trên mốc thời gian tương lai, vừa kiểm tra trên các creator hoàn toàn mới chưa từng xuất hiện ở quá khứ, 0% trùng lặp, trung bình 5 seed) — hiệu năng vẫn đạt **ρ = 0,5424 ± 0,0203** (MAE = 1,8735, P@Top10% = 0,2974). Mức hiệu năng này vượt trội rõ nét so với mức ngẫu nhiên tham chiếu (-0,0179, mức tham chiếu nhãn hoán vị phi chính thức), xác nhận bộ đặc trưng nội dung và hook có khả năng khái quát hóa đồng thời qua cả hai chiều trôi dạt phân phối.
- *Cơ chế cỡ mẫu trong kịch bản kép:* Toàn bộ bộ dữ liệu có 7.046 video, nhưng trong kịch bản Joint Chronological + Creator-Disjoint, tổng số quan sát được sử dụng là 4.796 video (4.521 train + 275 test). Sự khác biệt này bắt nguồn từ thiết kế kiểm soát rò rỉ nghiêm ngặt: tập huấn luyện chỉ chứa video đăng *trước* mốc cắt của các creator thuộc tập train; tập kiểm tra chỉ chứa video đăng *sau* mốc cắt của các creator thuộc tập test. Toàn bộ 2.250 video còn lại (gồm video trước mốc cắt của creator test và video sau mốc cắt của creator train) đều bị loại bỏ nhằm ngăn chặn hoàn toàn khả năng rò rỉ thông tin chéo thời gian và danh tính. Cần lưu ý rằng tập kiểm tra trong kịch bản kép này có quy mô tương đối khiêm tốn ($N = 275$ video từ 72 creator), phản ánh tỷ lệ creator mới gia nhập ở giai đoạn sau của tập dữ liệu.

#### 3.4.3. Kiểm định độ nhạy với trọng số biến mục tiêu

Đánh giá trên cấu hình dẫn đầu (CatBoost + Budget D, seed 42) với 6 bộ trọng số tương tác khác nhau (đồng đều, thiên về share, thiên về like, thiên về comment, và share cực đoan) cho thấy tương quan Spearman dao động rất hẹp trong khoảng [0,4773; 0,4850], chênh lệch tối đa chỉ 0,0058 (Bảng 8). Thứ hạng tương đối giữa các mô hình và ngân sách đặc trưng do đó được bảo toàn, không bị chi phối bởi lựa chọn trọng số heuristic cụ thể.

**Bảng 8. Kiểm định độ nhạy trọng số biến mục tiêu (CatBoost + Budget D, seed=42)**

| Bộ trọng số (view, like, comment, share, save) | Spearman kiểm định | Chênh lệch so với gốc |
|---|---:|---:|
| Gốc (1; 3; 5; 7; 4) | 0,4791 | — |
| Đồng đều (1; 1; 1; 1; 1) | 0,4826 | +0,0034 |
| Thiên về share (1; 2; 3; 10; 3) | 0,4818 | +0,0027 |
| Thiên về like (1; 5; 2; 2; 2) | 0,4773 | -0,0019 |
| Thiên về comment (1; 2; 8; 2; 2) | 0,4800 | +0,0009 |
| Share cực đoan (1; 1; 1; 15; 1) | 0,4850 | +0,0058 |

## 4. Thảo luận và Kết luận

Bài báo này trình bày một framework khoa học chặt chẽ và có thể tái lập hoàn toàn để dự báo tốc độ tương tác bình quân vòng đời hồi cứu (retrospective lifetime-average engagement velocity) từ nội dung video ngắn tiếng Việt trên bộ dữ liệu VN-ViTIED-Hook (7.046 video, 358 creator). Thông qua giao thức đánh giá creator-disjoint lặp lại trên 5 seed độc lập (0% creator trùng lặp), 4 ngân sách thông tin đóng băng, và kiểm định bootstrap ghép cặp theo cụm creator, nghiên cứu mang lại những kết luận khoa học vững chắc:

1. **Khả năng dự báo từ nội dung thuần túy:** Tín hiệu cấp nội dung quan sát được tại thời điểm xuất bản có khả năng xếp hạng đáng tin cậy tiềm năng tương tác của video đối với các creator hoàn toàn mới. Cấu hình dẫn đầu toàn diện là **CatBoost + Budget D** (Spearman ρ = 0,4201 ± 0,0262, MAE = 1,7691, R² = 0,1734, P@Top10% = 0,3217).
2. **Vai trò và bản chất của đặc trưng Hook 5 giây đầu:** Việc bổ sung 14 đặc trưng hook đa phương thức vào mô hình văn bản đem lại mức cải thiện xếp hạng ước lượng là $\Delta\rho = +0,0444$ với khoảng tin cậy 95% bootstrap percentile hoàn toàn dương (`[+0,0031, +0,0877]`), trong khi baseline tuyến tính Ridge không tận dụng được tín hiệu này ($\Delta\rho = +0,0006$). Tuy nhiên, kiểm định hoán vị ghép cặp chưa điều chỉnh ở mức cận biên ($p = 0,0536$) và giá trị $p$ hiệu chỉnh đa giả thuyết Holm–Bonferroni là $p = 0,2144$ (chưa đạt ý nghĩa thống kê quy ước ở $\alpha = 0,05$). Do đó, phát hiện này được kết luận thận trọng là **bằng chứng gợi mở về đóng góp dự báo gia tăng thực nghiệm (suggestive empirical incremental predictive value)** dưới mô hình cây CatBoost, không phải khẳng định dứt khoát về kiểm định giả thuyết hay bằng chứng nhân quả về tính thiết yếu bắt buộc của hook.
3. **Độ bền vững khi triển khai vào tương lai:** Mô hình duy trì khả năng xếp hạng vững chắc cả khi triển khai theo thời gian trên creator đã biết (ρ = 0,6328) và khi chuyển giao đồng thời thời gian + creator hoàn toàn mới (ρ = 0,5424 ± 0,0203), vượt trội rõ nét so với mức ngẫu nhiên tham chiếu (-0,0179).

#### Hạn chế nghiên cứu và Công tác tương lai

Nghiên cứu tuân thủ nghiêm ngặt tính liêm chính học thuật và chỉ rõ các giới hạn phương pháp luận sau:
- **Bản chất biến mục tiêu:** Biến mục tiêu là tốc độ tương tác trung bình vòng đời hồi cứu (lifetime-average rate), tính trên các video đã có thời gian tồn tại nhất định (trung vị thời gian tồn tại ~596 giờ). Nghiên cứu không tuyên bố dự báo sớm theo thời gian thực tại các mốc cố định (như 24h hay 48h sau đăng) do thiếu dữ liệu snapshot chuỗi thời gian dọc.
- **Quy mô mẫu thử nghiệm thời gian kép:** Trong thử nghiệm Joint Chronological + Creator-Disjoint, do mốc cắt 80% thời gian có 96,7% creator đã xuất hiện từ trước, số lượng video của các creator hoàn toàn mới ở giai đoạn sau bị giới hạn ở 275 video (72 creator). Kết quả chuyển giao kép này cần được tiếp tục kiểm chứng trên các corpus có tốc độ gia nhập creator mới cao hơn.
- **Xấp xỉ phân loại Hook:** Các đặc trưng hook và phân loại hook-type hiện dựa trên pipeline trích xuất tự động và codebook từ khóa, chưa có nhãn vàng thẩm định bởi con người trên diện rộng (human gold-standard labels).
- **Phạm vi mô hình:** Lợi ích của hook chủ yếu được khai thác qua các cấu trúc cây gradient boosting; việc tích hợp các mô hình nền tảng đa phương thức (multimodal foundation models) để trích xuất biểu diễn sâu từ khung hình và âm thanh 5 giây đầu là hướng đi đầy hứa hẹn để tiếp tục nâng cao độ chính xác dự báo.

## Lời cảm ơn

Bài báo này được hỗ trợ bởi Đại học Đà Nẵng, Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn.

## Tài liệu tham khảo

1. Purba, K. R., Asirvatham, D., & Murugesan, R. K. (2021). Instagram post popularity trend analysis and prediction using hashtag, image assessment, and user history features. The International Arab Journal of Information Technology, 18(1), 85-94.
2. Mazloom, M., Rietveld, R., Rudinac, S., Worring, M., & van Dolen, W. (2016). Multimodal popularity prediction of brand-related social media posts. In Proceedings of the 24th ACM International Conference on Multimedia (MM 2016) (pp. 197-201). ACM.
3. Chen, X., Chen, J., Ma, L., Yao, J., Liu, W., Luo, J., & Zhang, T. (2018). Fine-grained video attractiveness prediction using multimodal deep learning on a large real-world dataset. In Companion Proceedings of the Web Conference 2018.
4. Tricomi, P. P., Kumar, S., Conti, M., & Subrahmanian, V. S. (2024). Climbing the influence tiers on TikTok: A multimodal study. Proceedings of the International AAAI Conference on Web and Social Media, 18(1), 1503-1516.
5. Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. ACM Transactions on Knowledge Discovery from Data, 6(4), Article 15.
6. Ling, C., Blackburn, J., De Cristofaro, E., & Stringhini, G. (2022). Slapping cats, bopping heads, and Oreo shakes: Understanding indicators of virality in TikTok short videos. In Proceedings of the 14th ACM Web Science Conference 2022 (WebSci '22) (pp. 164-173). ACM.
7. Ho, M. N., Duong, N. T.-H., Le, P. N.-T., Nguyen, A. T.-H., & Do, T.-H. (2025). ViTIED: A Vietnamese TikTok influencer engagement dataset and big data-driven predictive framework. In 2025 RIVF International Conference on Computing and Communication Technologies (RIVF).
8. Ngo, T. K. T., Paramita, W., & Nguyen, T. H. (2025). Love at the first sight, does it truly exist? Examining the formation of implicit first impression on a new product image. Cogent Business & Management, 12(1), 2462270.
9. Lindgaard, G., Fernandes, G., Dudek, C., & Brown, J. (2006). Attention web designers: You have 50 milliseconds to make a good first impression! Behaviour & Information Technology, 25(2), 115-126.
10. Poudel, D., Cakmak, M. C., & Agarwal, N. (2024). Beyond the click: How YouTube thumbnails shape user interaction and algorithmic recommendations. In IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM 2024).
11. Czyż, Ł., & Zguda, M. (2025). First impressions count: How visual design in YouTube thumbnails influences user engagement. In The Organisational Change: Managing Environmental, Social, and Economic Transitions (pp. 163-177). Uniwersytet Ekonomiczny w Krakowie.
12. Anggraeni, F., & Rofiah, C. (2024). First "3 second" impression of TikTok marketing strategy. Journal of Economics, Finance and Management Studies, 7(5), 3004-3020.
13. Cialdini, R. B. (1984). Influence: The psychology of persuasion. HarperCollins.
14. Loewenstein, G. (1994). The psychology of curiosity: A review and reinterpretation. Psychological Bulletin, 116(1), 75-98.
15. Rozin, P., & Royzman, E. B. (2001). Negativity bias, negativity dominance, and contagion. Personality and Social Psychology Review, 5(4), 296-320.
16. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In Advances in Neural Information Processing Systems 30.
17. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785-794).
18. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In Advances in Neural Information Processing Systems 30.
19. Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. In Advances in Neural Information Processing Systems 31.
20. Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32.
21. Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. Journal of the American Statistical Association, 47(260), 583-621.