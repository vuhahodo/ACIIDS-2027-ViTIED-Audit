# Dự Báo Điểm Lan Truyền (Viral Score) TikTok Từ Nội Dung Video Ngắn Tiếng Việt: Nghiên Cứu Tập Trung Vào Hook Trên Bộ Dữ Liệu VN-ViTIED-Hook



<sup>1</sup> Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn, Đại học Đà Nẵng, Việt Nam



## Tóm tắt

Dự báo tiềm năng tương tác của video ngắn dựa trên nội dung công khai quan sát được là bài toán có giá trị đối với phân tích nhà sáng tạo, lập kế hoạch chiến dịch, và chiến lược nội dung. Bài báo này trình bày một framework có thể tái lập để dự báo Điểm Lan Truyền (Viral Score) TikTok, sử dụng bộ dữ liệu video ngắn tiếng Việt VN-ViTIED-Hook, được xây dựng từ bộ dữ liệu công khai ViTIED. Bộ dữ liệu được làm mới đến năm 2026 bằng cách loại bỏ các video không còn truy cập được nguồn gốc, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu tiên của mỗi video — "hook" — bao gồm bằng chứng về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Viral Score được định nghĩa là tỷ lệ tương tác (like+comment+share+save chuẩn hóa theo lượt xem), cắt theo phân vị [0, 99] của tập huấn luyện rồi chuẩn hóa min-max về thang [0,100], theo cùng định nghĩa engagement rate của Lau et al.

Ba bộ đặc trưng lồng nhau theo một chuỗi bao hàm thực sự (A ⊂ B ⊂ C), không phụ thuộc creator, được thiết kế để tách bạch đóng góp dự báo của từng nguồn thông tin cấp nội dung: Bộ A gồm siêu dữ liệu video, thời điểm đăng, và đặc trưng âm thanh; Bộ B mở rộng Bộ A với biểu diễn TF-IDF/SVD của caption và hashtag; Bộ C mở rộng thêm Bộ B với 14 đặc trưng rule-based trích xuất từ 5 giây đầu video (hook), tức Bộ C kết hợp đồng thời cả ba nguồn tín hiệu — metadata, văn bản, và hook — trong cùng một mô hình. Năm mô hình học máy — Random Forest, XGBoost, LightGBM, CatBoost, và Linear Regression — được đánh giá trên cả ba bộ đặc trưng (tổng cộng 15 cấu hình thử nghiệm) bằng kiểm định chéo phân tách theo creator (GroupKFold) nhằm tránh rò rỉ thông tin ở cấp độ creator.

Tập huấn luyện và tập kiểm định được phân tách TRIỆT ĐỂ theo creator (0% creator trùng lặp), thay vì phân tách theo video như thường thấy, để đo lường đúng khả năng dự báo cho creator hoàn toàn mới. Cả 15 cấu hình thử nghiệm (5 mô hình × 3 bộ đặc trưng) được đánh giá bằng MỘT thí nghiệm duy nhất gộp kiểm định chéo GroupKFold trong nội bộ tập huấn luyện và đánh giá trên tập kiểm định qua 5 lần chia creator độc lập (seed 42/123/456/789/1010), báo cáo trung bình ± độ lệch chuẩn. **Cấu hình dẫn đầu là Random Forest + Bộ C** (metadata+text+hook, Spearman kiểm định trung bình 0,2255±0,0205), nhỉnh hơn không đáng kể CatBoost + Bộ B (metadata+text, 0,2214±0,0267) và CatBoost + Bộ C (0,2207±0,0193) — ba giá trị gần nhau, chênh lệch nhỏ hơn độ lệch chuẩn từng cấu hình. Thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C giữ đúng ở 4/5 mô hình khi so sánh Spearman kiểm định trung bình (ví dụ Random Forest: 0,1446→0,1997→0,2255), trong khi CatBoost là ngoại lệ duy nhất với một đảo chiều rất nhỏ giữa Bộ B và Bộ C (0,2214→0,2207, chênh lệch nằm trong biên độ nhiễu). Phân tích SHAP theo nhóm cho cấu hình Random Forest + Bộ C, trung bình qua cả 5 lần chia creator, xác định nhóm Văn bản (caption/hashtag, 56,0%±7,3%) là nhóm dự báo chi phối, vượt xa Hook (24,1%±6,6%) và Kỹ thuật Video/Nội dung (13,2%±1,7%), trong khi Thời điểm (4,3%±0,2%) và Âm nhạc (2,4%±0,6%) đóng góp phần nhỏ hơn đáng kể. Dựa trên chú thích hook, nghiên cứu tiếp tục xây dựng một taxonomy hook-type theo nội dung tâm lý học gồm 7 nhóm — Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, và Social Proof — có cơ sở từ các lý thuyết chú ý và thuyết phục đã được kiểm chứng (ấn tượng đầu tiên ngầm định, negativity bias, curiosity gap, và các nguyên lý Scarcity/Social Proof của Cialdini), và phân tích loại hook nào tương ứng với Viral Score cao nhất trong từng ngành trong số 6 ngành nội dung của bộ dữ liệu (beauty, fashion, food, health, mom-and-baby, và tech-and-household). Trên toàn bộ 7.046 video của bộ dữ liệu, Curiosity Hook chỉ còn xếp hạng cao nhất ở 2/6 ngành (beauty, tech-and-household; uplift +0,201 đến +1,065 so với trung bình ngành), 4/6 ngành còn lại Informational Hook dẫn đầu, và kiểm định Kruskal–Wallis KHÔNG xác nhận mối liên hệ có ý nghĩa thống kê ở bất kỳ ngành nào (p ≥ 0,10), phản ánh cả phân bố dữ liệu nghiêng mạnh về Informational Hook (85,3% video) lẫn độ nhạy thấp hơn của định nghĩa Viral Score này với khác biệt hook-type.

**Từ khóa:** dự báo tương tác TikTok; dự báo viral score; video ngắn tiếng Việt; phân tích hook; siêu dữ liệu video; SHAP; chiến lược nội dung theo ngành nghề.

## 1. Giới thiệu

Các nền tảng video ngắn đã trở thành kênh truyền thông chủ đạo cho giao tiếp trực tuyến, giải trí, và tiếp thị qua người ảnh hưởng, trong đó TikTok chiếm vị trí đặc biệt nổi bật nhờ cơ chế phân phối nội dung dựa trên thuật toán đề xuất. Nhà sáng tạo, agency, và thương hiệu ngày càng cần các ước lượng đáng tin cậy về tiềm năng tương tác của video dựa trên nội dung công khai quan sát được, đặc biệt ở giai đoạn đầu vòng đời video khi tín hiệu lịch sử creator có thể không có sẵn, không đáng tin cậy, hoặc — xét từ góc độ chiến lược nội dung — không mang tính hướng dẫn thực tế về việc thực sự cần thay đổi gì trong video. Hai nguồn tín hiệu dự báo rộng đã được xem xét trong các nghiên cứu trước: thông tin liên quan creator, như số follower và hiệu năng lịch sử, và thông tin cấp nội dung, như siêu dữ liệu video, caption, hashtag, và thành phần nghe-nhìn của chính video.

Dự báo mức độ phổ biến của nội dung mạng xã hội đã được nghiên cứu rộng rãi trên nhiều nền tảng, với các công trình trước đây xem xét hình ảnh, video, và mô tả văn bản, ngày càng tích hợp thêm tín hiệu cấp creator như số follower và thống kê tương tác lịch sử bên cạnh đặc trưng nội dung [1–4]. Một quan sát lặp lại xuyên suốt tài liệu này là các chỉ số tương tác tuyệt đối — lượt xem, lượt thích, tỷ lệ tương tác — chịu ảnh hưởng mạnh bởi quy mô khán giả và độ phổ biến của creator, điều này có thể tạo ra so sánh và dự báo gây hiểu lầm giữa các creator có quy mô khác nhau [5]. Các nghiên cứu riêng về TikTok cũng phản ánh mối lo ngại này: một nghiên cứu đa phương thức quy mô lớn phân loại nhà ảnh hưởng TikTok theo bậc dựa trên số follower (từ Nano đến Mega) phát hiện rằng các đặc trưng cấp hồ sơ truyền thống nằm trong số các yếu tố có ảnh hưởng lớn nhất phân biệt bậc hiệu năng cao với bậc thấp hơn, cùng với các đặc trưng cấp nội dung video [4]. Một hướng khác, phân tích nội dung TikTok theo phương pháp hỗn hợp cho thấy, ngoài độ phổ biến của creator, cách quay video — cụ thể là cỡ cảnh (shot scale) và góc nhìn (point of view) — có liên hệ mang tính hệ thống với khả năng lan truyền [6]. Điều này thúc đẩy một câu hỏi nghiên cứu bổ sung mà bài báo này tập trung vào: độc lập với tín hiệu cấp creator, những đặc điểm cấp nội dung nào của video — cụ thể là những đặc điểm nào trong vài giây đầu tiên — có liên hệ mạnh nhất với tương tác cao, và câu trả lời có phụ thuộc vào ngành nội dung hay không?

Vài giây đầu tiên của video ngắn, thường gọi là "hook", đã được cả nhà sáng tạo và hướng dẫn nền tảng công nhận không chính thức là yếu tố then chốt để giữ chân sự chú ý của người xem trước khi thuật toán đề xuất đánh giá tín hiệu tỷ lệ xem hết. Tuy nhiên, phân tích có hệ thống, theo từng ngành nội dung cụ thể, về loại hook nào hiệu quả nhất vẫn còn hạn chế, một phần vì các bộ dữ liệu quy mô lớn có chú thích hook chi tiết theo từng giây chưa phổ biến rộng rãi, và càng hiếm hơn đối với nội dung video ngắn tiếng Việt cụ thể.

Nghiên cứu này giải quyết khoảng trống đó bằng VN-ViTIED-Hook, một bộ dữ liệu video ngắn tiếng Việt được xây dựng trên nền bộ dữ liệu công khai ViTIED [7]. ViTIED ban đầu được thu thập từ hơn 400 tài khoản KOL/KOC Việt Nam đã xác minh, thuộc sáu danh mục nội dung. Đối với nghiên cứu này, bộ dữ liệu được làm mới để phản ánh khả năng truy cập nội dung tính đến năm 2026 bằng cách loại bỏ các video có trang nguồn không còn truy cập được, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu mỗi video, bao gồm bằng chứng được xác minh độc lập về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Chú thích cấp hook này cho phép cả (i) kỹ thuật đặc trưng hook rule-based cho dự báo Viral Score và (ii) một taxonomy hook-type theo nội dung tâm lý học, có cơ sở từ các lý thuyết về ấn tượng đầu tiên, chú ý, và thuyết phục [8–15], cho phân tích chiến lược nội dung theo ngành.

Đóng góp chính của bài báo gồm:

- Giới thiệu VN-ViTIED-Hook, bộ dữ liệu TikTok tiếng Việt đã làm mới và lọc nội dung, được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu mỗi video.
- Xây dựng một framework có thể tái lập để dự báo Viral Score TikTok từ đặc trưng cấp nội dung, không phụ thuộc creator, bao gồm một pipeline trích xuất đặc trưng hook an toàn chống rò rỉ, chuẩn hóa các schema JSON chú thích không đồng nhất.
- Thực hiện so sánh có kiểm soát của năm mô hình học máy trên ba bộ đặc trưng lồng nhau, không phụ thuộc creator (tổng 15 cấu hình), được đánh giá trên một tập kiểm định phân tách TRIỆT ĐỂ theo creator (0% creator trùng lặp giữa huấn luyện và kiểm định) kết hợp kiểm định chéo phân tách theo creator (GroupKFold) trong nội bộ huấn luyện, phản ánh đúng kịch bản cold-start cho creator hoàn toàn mới, và diễn giải hành vi mô hình bằng SHAP theo nhóm.
- Xây dựng một taxonomy hook-type theo nội dung tâm lý học gồm 7 nhóm (Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, Social Proof), có cơ sở từ lý thuyết ấn tượng đầu tiên, curiosity gap, negativity bias, và các nguyên lý thuyết phục của Cialdini [8–15], và phân tích, cho từng ngành trong số 6 ngành nội dung của bộ dữ liệu, loại hook nào tương ứng với Viral Score mạnh nhất, cung cấp hướng dẫn chiến lược nội dung theo ngành có cơ sở kiểm định thống kê.

Phần còn lại của bài báo được tổ chức như sau. Mục 2 mô tả phương pháp luận đề xuất, bao gồm xây dựng bộ dữ liệu, định nghĩa Viral Score, kỹ thuật đặc trưng, và giao thức đánh giá. Mục 3 trình bày kết quả thực nghiệm, bao gồm so sánh đầy đủ 15 cấu hình mô hình, diễn giải bằng SHAP, và phân tích hook-type theo ngành. Cuối cùng, Mục 4 kết luận bài báo và thảo luận hướng nghiên cứu tương lai.

## 2. Phương pháp luận

### 2.1. Framework tổng thể

Framework đề xuất gồm sáu giai đoạn: (1) làm mới bộ dữ liệu và lọc nội dung, (2) chú thích hook, (3) xây dựng Viral Score, (4) kỹ thuật đặc trưng trên ba bộ đặc trưng lồng nhau, (5) huấn luyện mô hình và đánh giá phân tách theo creator, và (6) diễn giải mô hình bằng SHAP theo nhóm, tiếp theo là một phân tích hook-type theo ngành riêng, xây dựng trên chú thích hook từ giai đoạn 2.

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

Viral Score đóng vai trò biến mục tiêu học có giám sát, được tính theo đúng định nghĩa tỷ lệ tương tác chuẩn hóa theo lượt xem (normalized engagement rate) do Lau et al. đề xuất cho phân tích tương tác TikTok [22]. Tỷ lệ tương tác (Engagement Rate) của video $i$ kết hợp bốn tín hiệu tương tác công khai quan sát được — lượt thích, bình luận, chia sẻ, và lưu — chuẩn hóa theo lượt xem:

$$
ER_i = \frac{\mathrm{like}_i + \mathrm{comment}_i + \mathrm{share}_i + \mathrm{save}_i}{\max(\mathrm{view}_i,\ 1)} \times 100. \tag{1}
$$

$ER_i$ biểu thị số lượt tương tác công khai trung bình trên mỗi 100 lượt xem. Vì tỷ lệ tương tác trên mạng xã hội thường có phân phối lệch phải mạnh với một số ít quan sát cực đoan, biến mục tiêu được xử lý bằng cắt theo phân vị (Winsorization) thay vì loại bỏ outlier, nhằm giới hạn ảnh hưởng của các quan sát cực đoan trong khi vẫn giữ nguyên toàn bộ mẫu huấn luyện. Gọi $q_L$ và $q_U$ lần lượt là phân vị dưới và phân vị trên của phân phối $ER$ trên tập huấn luyện:

$$
q_L = \operatorname{Quantile}(ER_{\mathrm{train}},\ 0{,}00), \qquad q_U = \operatorname{Quantile}(ER_{\mathrm{train}},\ 0{,}99). \tag{2}
$$

$ER$ sau đó được cắt theo $[q_L, q_U]$ rồi chuẩn hóa min–max về thang $[0,100]$:

$$
\widetilde{ER}_i = \min\left(\max(ER_i,\ q_L),\ q_U\right), \qquad VS_i = 100 \times \frac{\widetilde{ER}_i - q_L}{q_U - q_L}. \tag{3}
$$

$q_L$ và $q_U$ được ước lượng CHỈ trên tập huấn luyện và áp dụng giống hệt cho tập kiểm định, tránh rò rỉ thông tin. Công thức tỷ lệ tương tác này không đưa lượt xem vào tử số (chỉ dùng làm mẫu số chuẩn hóa), không chuẩn hóa theo thời gian tồn tại video, và được scale về thang $[0,100]$ thay vì thang logarit không giới hạn — khác với một phiên bản trước của framework này, vốn dùng tổng tương tác có trọng số (bao gồm cả lượt xem) chuẩn hóa theo thời gian tồn tại video và biến đổi logarit.

Trong quá trình xây dựng target, 2,5% bản ghi tập kiểm định (34/1.335 video) được phát hiện có giá trị thiếu thực sự (không phải bằng 0) ở số lượng share; các giá trị này được điền bằng trung vị của tập huấn luyện thay vì coi là 0, và được gắn cờ để kiểm toán ở các bước sau.

### 2.3. Kỹ thuật đặc trưng

Ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được xây dựng, không có đặc trưng nào phái sinh trực tiếp từ các cột tương tác (view/like/share/save/comment) vốn cấu thành nên biến mục tiêu Viral Score:

- **Bộ A** (9 đặc trưng) là đường cơ sở siêu dữ liệu nội dung, gồm thời lượng video, thuộc tính âm thanh (số lượt sử dụng nhạc nền và tính nguyên bản), và thuộc tính thời gian (giờ đăng theo chu kỳ, ngày trong tuần, chỉ báo cuối tuần). Các đặc trưng caption/hashtag thô (số hashtag, có/không có caption, độ dài caption) và chủ đề nội dung one-hot theo ngành bị loại khỏi Bộ A theo thiết kế, nhằm giữ đường cơ sở này thuần túy ở mức siêu dữ liệu kỹ thuật + thời gian + âm nhạc, tách bạch với tín hiệu văn bản (được đưa vào riêng ở Bộ B) và tín hiệu chủ đề/ngành (chỉ dùng cho phân tích mô tả ở Mục 3.3, không đưa vào làm đặc trưng mô hình).
- **Bộ B** (29 đặc trưng) mở rộng Bộ A với 20 thành phần SVD giảm chiều từ HAI kênh TF-IDF TÁCH RIÊNG (từ vựng tối đa 500 từ mỗi kênh, tần suất tài liệu tối thiểu 3): 10 thành phần từ caption đã làm sạch (`caption_svd_0`..`9`) và 10 thành phần từ hashtag chuẩn hóa (`hashtag_svd_0`..`9`), thay vì gộp chung caption và hashtag thành một chuỗi văn bản duy nhất trước khi vector hóa như trong phiên bản trước của pipeline. Mỗi kênh có bộ vector hóa TF-IDF và phép chiếu SVD riêng, được khớp (fit) duy nhất trên phần huấn luyện của mỗi fold đánh giá và áp dụng sang phần giữ lại tương ứng, tránh rò rỉ từ vựng. Việc tách kênh cho phép phân biệt đóng góp dự báo của caption so với hashtag, thay vì chỉ có một tín hiệu văn bản gộp chung.
- **Bộ C** (43 đặc trưng) mở rộng thêm Bộ B — không phải Bộ A — với 14 đặc trưng rule-based trích xuất từ chú thích hook mô tả ở Mục 2.2, chi tiết bên dưới (9 metadata + 20 thành phần SVD văn bản của Bộ B + 14 đặc trưng hook, không lặp lại 9 cột metadata chung). Bộ C do đó là bộ đặc trưng duy nhất kết hợp đồng thời cả ba nguồn tín hiệu cấp nội dung — metadata, văn bản caption/hashtag, và hook — trong cùng một mô hình, cho phép trả lời trực tiếp câu hỏi liệu văn bản và hook có bổ sung thông tin cho nhau hay chỉ cạnh tranh: nếu Bộ C vượt Bộ B một cách nhất quán (Mục 3.1), hook mang giá trị dự báo tăng thêm ngoài riêng caption/hashtag.

#### Trích xuất đặc trưng Hook

Chú thích hook JSON có schema đặt tên trường không đồng nhất giữa các bản ghi — ví dụ, đối tượng audio xuất hiện dưới ít nhất bốn biến thể đặt tên khóa khác nhau (`has_music`/`music`, `has_sfx`/`sfx`, và các cặp tương tự), và đối tượng visual xuất hiện dưới hai biến thể cấu trúc khác nhau (`camera`/`shot_size` so với `camera_movement`/`shot_type`). Một lớp chuẩn hóa được xây dựng để ánh xạ mọi biến thể schema về một biểu diễn thống nhất trước khi trích đặc trưng, tránh mất dữ liệu âm thầm do lỗi truy xuất khóa.

Từ JSON đã chuẩn hóa, 12 đặc trưng nền tảng được trích bằng cách tổng hợp bằng chứng qua năm khoảng một giây: sự hiện diện của lời thoại, sự hiện diện của chữ trên màn hình, sự hiện diện của nhạc nền, hiệu ứng âm thanh, âm thanh môi trường, và giọng nói, số lần chuyển cảnh, số lần chuyển động camera, số đoạn thoại và đoạn chữ trên màn hình riêng biệt, và tổng số từ trong lời thoại đã phiên âm cùng số ký tự chữ trên màn hình. Hai đặc trưng phái sinh — tỷ lệ chuyển cảnh trên giây và số từ trung bình mỗi đoạn thoại — nâng tổng số đặc trưng hook lên 14, tất cả đều mô tả cách trình bày nội dung chứ không phải danh tính creator.

### 2.4. Mô hình và đánh giá

Năm mô hình học máy được đánh giá: Linear Regression, Random Forest, XGBoost, LightGBM, và CatBoost. Mỗi mô hình được huấn luyện trên cả ba bộ đặc trưng, tạo ra 15 cấu hình thử nghiệm. Ba thành phần bổ sung cho nhau được gộp thành MỘT giao thức đánh giá duy nhất, tránh phụ thuộc vào một lần chia creator hay một chỉ số đơn lẻ:

1. **Kiểm định chéo GroupKFold** (5 fold, phân nhóm theo tên người dùng creator) trên tập huấn luyện, đảm bảo toàn bộ video của một creator nằm trọn trong một fold duy nhất. Đây là một yêu cầu phương pháp luận chứ không phải một lựa chọn tùy ý: vì một creator có thể đóng góp nhiều video vào tập huấn luyện, một phép chia K-fold ngẫu nhiên xáo trộn thông thường có thể đặt video của cùng một creator vào cả phần huấn luyện và validation trong một fold, cho phép mô hình học một phần các mẫu hình phong cách đặc trưng riêng của creator thay vì tín hiệu nội dung khái quát hóa được thuần túy, làm chỉ số kiểm định chéo nội bộ bị thổi phồng. Riêng với Bộ B và Bộ C — hai bộ có thành phần văn bản TF-IDF/SVD — bộ vector hóa và phép chiếu SVD được khớp lại độc lập trong từng fold, chỉ dùng phần huấn luyện của fold đó, thay vì tái sử dụng một bộ vector hóa đã khớp trên toàn bộ tập huấn luyện.
2. **Đánh giá trên tập kiểm định**, trong đó mỗi mô hình được huấn luyện trên toàn bộ tập huấn luyện và đánh giá trên tập kiểm định giữ lại, báo cáo bằng tương quan Spearman, tương quan Pearson, R², và sai số tuyệt đối trung bình (MAE). Khoảng cách tổng quát hóa (Gap) được báo cáo là hiệu số giữa Spearman GroupKFold cross-validation và Spearman kiểm định.
3. **Lặp lại trên 5 lần chia creator độc lập** (seed 42, 123, 456, 789, 1010): với mỗi seed, toàn bộ quy trình ở trên — chia creator-disjoint 80/20 mới, xây dựng lại target, cả ba bộ đặc trưng, GroupKFold CV, và đánh giá trên tập kiểm định — được thực hiện lại từ đầu. Kết quả cuối cùng (Mục 3.1) báo cáo trung bình ± độ lệch chuẩn của cả GroupKFold CV lẫn Spearman kiểm định qua 5 lần chia, thay vì chỉ báo cáo một lần chia đơn lẻ có thể không đại diện cho xu hướng chung.

Các siêu tham số của mô hình được giữ cố định xuyên suốt các thí nghiệm để đảm bảo so sánh công bằng giữa các bộ đặc trưng: CatBoost dùng `iterations=300, depth=6, learning_rate=0.05`; XGBoost và LightGBM dùng `n_estimators=300, max_depth=6, learning_rate=0.05`; Random Forest dùng `n_estimators=300, max_depth=12, min_samples_leaf=3`; Linear Regression dùng cấu hình mặc định của scikit-learn. Việc tối ưu siêu tham số riêng cho từng bộ đặc trưng có thể cải thiện thêm hiệu năng, nhưng nằm ngoài phạm vi của nghiên cứu này.

## 3. Kết quả thực nghiệm

### 3.1. So sánh mô hình

Để tránh phụ thuộc vào một lần chia creator đơn lẻ, GroupKFold CV và đánh giá trên tập kiểm định được gộp thành MỘT thí nghiệm duy nhất: quy trình chia creator-disjoint 80/20 (GroupShuffleSplit) được lặp lại trên 5 seed khác nhau (42, 123, 456, 789, 1010), mỗi lần xây dựng lại target, cả ba bộ đặc trưng, và đánh giá đầy đủ cả 15 cấu hình (5 mô hình × 3 bộ đặc trưng) bằng GroupKFold CV (5 fold) trong nội bộ tập huấn luyện VÀ đánh giá trên tập kiểm định giữ lại của chính lần chia đó; Bảng 2 báo cáo trung bình ± độ lệch chuẩn của cả hai chỉ số qua 5 lần chia, xếp hạng trong từng bộ đặc trưng theo Spearman kiểm định trung bình. **Cấu hình dẫn đầu toàn bảng là Random Forest + Bộ C** (Spearman kiểm định trung bình 0,2255±0,0205), nhỉnh hơn không đáng kể CatBoost + Bộ B (0,2214±0,0267) và CatBoost + Bộ C (0,2207±0,0193). Ba giá trị này gần nhau — chênh lệch tối đa chỉ 0,0048 — nhỏ hơn nhiều so với độ lệch chuẩn của từng cấu hình, nên không thể khẳng định một cấu hình đơn lẻ vượt trội có ý nghĩa thống kê. Đáng chú ý, dù có Spearman thấp hơn các cấu hình dẫn đầu, một số cấu hình Bộ A lại đạt R² cao hơn (ví dụ Linear Regression Bộ A: R²=0,003), cho thấy Spearman (đo thứ hạng) và R² (đo độ khớp giá trị) không luôn đồng biến với định nghĩa Viral Score dạng tỷ lệ phần trăm bị chặn trong [0,100] này.

**Bảng 2. So sánh đầy đủ 15 cấu hình mô hình (GroupKFold CV + đánh giá trên tập kiểm định), trung bình ± độ lệch chuẩn qua 5 lần chia creator (seed 42/123/456/789/1010), xếp hạng trong từng bộ đặc trưng theo Spearman kiểm định trung bình**

| Bộ đặc trưng | Hạng | Mô hình | GroupKFold CV Spearman TB | Spearman kiểm định TB ± std | Min | Max | Pearson kiểm định TB | R² TB | Gap TB | MAE TB |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bộ A | 1 | **CatBoost** | 0,1608 | **0,1803 ± 0,0544** | 0,0867 | 0,2228 | 0,1150 | −0,001 | −0,020 | 10,690 |
| Bộ A | 2 | Linear Regression | 0,1423 | 0,1606 ± 0,0389 | 0,1179 | 0,2043 | 0,1032 | 0,003 | −0,018 | 10,696 |
| Bộ A | 3 | Random Forest | 0,1387 | 0,1446 ± 0,0328 | 0,0862 | 0,1624 | 0,0894 | −0,042 | −0,006 | 10,936 |
| Bộ A | 4 | LightGBM | 0,1355 | 0,1405 ± 0,0444 | 0,0626 | 0,1744 | 0,0803 | −0,044 | −0,005 | 10,946 |
| Bộ A | 5 | XGBoost | 0,1298 | 0,1312 ± 0,0462 | 0,0527 | 0,1643 | 0,0695 | −0,075 | −0,001 | 11,074 |
| Bộ B | 1 | **CatBoost** | 0,1997 | **0,2214 ± 0,0267** | 0,1894 | 0,2505 | 0,1331 | −0,019 | −0,022 | 10,588 |
| Bộ B | 2 | Random Forest | 0,1881 | 0,1997 ± 0,0227 | 0,1671 | 0,2226 | 0,1176 | −0,042 | −0,012 | 10,875 |
| Bộ B | 3 | XGBoost | 0,1649 | 0,1983 ± 0,0317 | 0,1548 | 0,2414 | 0,1158 | −0,074 | −0,033 | 10,948 |
| Bộ B | 4 | LightGBM | 0,1652 | 0,1913 ± 0,0122 | 0,1756 | 0,2041 | 0,1111 | −0,073 | −0,026 | 10,899 |
| Bộ B | 5 | Linear Regression | 0,1425 | 0,1610 ± 0,0390 | 0,1182 | 0,2049 | 0,1033 | 0,003 | −0,018 | 10,695 |
| Bộ C | 1 | **Random Forest** | 0,2108 | **0,2255 ± 0,0205** | 0,1963 | 0,2455 | 0,1496 | −0,025 | −0,015 | 10,805 |
| Bộ C | 2 | CatBoost | 0,2169 | 0,2207 ± 0,0193 | 0,1967 | 0,2491 | 0,1381 | −0,018 | −0,004 | 10,574 |
| Bộ C | 3 | LightGBM | 0,1755 | 0,2065 ± 0,0110 | 0,1952 | 0,2204 | 0,1245 | −0,065 | −0,031 | 10,846 |
| Bộ C | 4 | XGBoost | 0,1863 | 0,2059 ± 0,0250 | 0,1841 | 0,2335 | 0,1262 | −0,076 | −0,020 | 10,970 |
| Bộ C | 5 | Linear Regression | 0,1747 | 0,1823 ± 0,0578 | 0,1189 | 0,2684 | 0,1292 | 0,009 | −0,008 | 10,670 |

![Model comparison across feature sets](viralscore_full/paper_figures/figure2_model_comparison.png)

*Hình 2. Spearman kiểm định trung bình ± std (thanh error bar) của 15 cấu hình mô hình, qua 5 lần chia creator, tương ứng Bảng 2.*

Xét thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C, phát hiện này **giữ đúng ở 4/5 mô hình** (Random Forest: 0,1446→0,1997→0,2255; XGBoost: 0,1312→0,1983→0,2059; LightGBM: 0,1405→0,1913→0,2065; Linear Regression: 0,1606→0,1610→0,1823). CatBoost là ngoại lệ duy nhất, với một đảo chiều rất nhỏ giữa Bộ B và Bộ C (0,2214→0,2207, chênh lệch −0,0007), nằm hoàn toàn trong biên độ nhiễu của độ lệch chuẩn CatBoost ở cả hai bộ (0,0267 và 0,0193) — thực chất là không có sự khác biệt có ý nghĩa giữa Bộ B và Bộ C đối với thuật toán này.

Bộ C vượt Bộ B ở 4/5 mô hình xét theo Spearman kiểm định trung bình (chênh lệch từ +0,0076 ở XGBoost đến +0,0258 ở Random Forest), với CatBoost là ngoại lệ (chênh lệch −0,0007, không đáng kể) đã nêu ở trên. Tín hiệu hook do đó vẫn mang giá trị dự báo tăng thêm nhất quán với 4/5 mô hình. Lấy Random Forest — mô hình dẫn đầu bảng — làm ví dụ minh họa: giá trị nhỏ nhất của Bộ B qua 5 seed (0,1671) và giá trị nhỏ nhất của Bộ C (0,1963) đều vượt Spearman trung bình 5-seed của Bộ A cùng thuật toán (0,1446), cho thấy cả hai bộ đặc trưng mở rộng đều mang lại cải thiện ổn định qua các lần chia creator.

Đáng chú ý, Linear Regression không phải ngoại lệ "phẳng": Bộ C (0,1823) vượt Bộ A (0,1606) tới +0,0217 Spearman trung bình — biên độ tương đương các mô hình cây — nhưng độ lệch chuẩn của nó (0,0578) cũng lớn nhất trong 5 mô hình, với giá trị nhỏ nhất/lớn nhất dao động rất rộng (0,1189–0,2684), cho thấy đây là mô hình có phương sai cao nhất giữa các lần chia creator trên định nghĩa Viral Score hiện tại.

Về Gap (GroupKFold CV Spearman trừ Spearman kiểm định, trung bình qua 5 seed), tất cả 15 cấu hình đều có Gap âm (kiểm định vượt CV nội bộ trung bình), dao động từ −0,001 (Bộ A, XGBoost) đến −0,033 (Bộ B, XGBoost), với biên độ tương đương nhau giữa ba bộ đặc trưng.

### 3.2. Diễn giải mô hình bằng SHAP

SHAP theo nhóm được tính cho Random Forest huấn luyện trên Bộ C — cấu hình dẫn đầu trong Bảng 2 (Mục 3.1), đồng thời hỗ trợ SHAP TreeExplainer trực tiếp, chính xác — lặp lại trên cả 5 lần chia creator dùng trong thí nghiệm ở Mục 3.1 (seed 42/123/456/789/1010), KHÔNG chỉ tính trên một lần chia đại diện. Với mỗi seed, SHAP theo nhóm được tính trên tập kiểm định creator-disjoint tương ứng của lần chia đó; Bảng 3 báo cáo trung bình ± độ lệch chuẩn của tỷ trọng đóng góp qua cả 5 lần chia, tổng hợp đóng góp của từng đặc trưng riêng lẻ vào năm nhóm cấp nội dung: Văn bản (caption/hashtag) (20 thành phần SVD kế thừa từ Bộ B), Kỹ thuật Video/Nội dung (thời lượng video), Hook (14 đặc trưng phái sinh từ hook), Thời điểm (giờ đăng và ngày trong tuần), và Âm nhạc (sử dụng nhạc nền và tính nguyên bản). Bộ đặc trưng dùng ở đây không còn caption/hashtag thô lẫn chủ đề nội dung one-hot (đã loại khỏi Bộ A theo thiết kế, Mục 2.3), nên SHAP theo nhóm phản ánh thuần túy đóng góp của văn bản đã vector hóa, kỹ thuật video, âm nhạc, thời điểm, và hook.

**Bảng 3. SHAP theo nhóm cho cấu hình Random Forest + Bộ C, trung bình ± độ lệch chuẩn qua 5 lần chia creator (seed 42/123/456/789/1010)**

| Nhóm đặc trưng | TB (%) | Std | Min | Max |
|---|---:|---:|---:|---:|
| Văn bản (caption/hashtag) | 56,0 | 7,3 | 49,2 | 66,1 |
| Hook | 24,1 | 6,6 | 17,1 | 31,5 |
| Kỹ thuật Video/Nội dung | 13,2 | 1,7 | 10,8 | 15,2 |
| Thời điểm | 4,3 | 0,2 | 3,9 | 4,5 |
| Âm nhạc | 2,4 | 0,6 | 1,7 | 3,3 |

![Grouped SHAP importance](viralscore_full/paper_figures/figure3_shap_grouped.png)

*Hình 3. Tỷ trọng đóng góp SHAP theo nhóm cho cấu hình Random Forest + Bộ C, trung bình qua 5 lần chia creator (biểu đồ pie của Bảng 3).*

Với Bộ C nay kết hợp cả văn bản lẫn hook trong cùng một mô hình, nhóm Văn bản (caption/hashtag) là nhóm dự báo chi phối (56,0%±7,3%), vượt xa Hook (24,1%±6,6%) và Kỹ thuật Video/Nội dung (13,2%±1,7% — nhóm này vẫn chỉ còn một đặc trưng duy nhất, `vid_duration_sec`, xếp hạng 1 tuyệt đối về mean |SHAP| ở CẢ 5/5 seed, tức là đặc trưng đơn lẻ quan trọng nhất toàn mô hình lại không thuộc nhóm Văn bản). Thời điểm (4,3%±0,2%) và Âm nhạc (2,4%±0,6%) đóng góp nhỏ hơn đáng kể. Thứ hạng của cả 5 nhóm — Văn bản > Hook > Kỹ thuật Video/Nội dung > Thời điểm > Âm nhạc — giữ NGUYÊN ở cả 5/5 lần chia creator, cho thấy đây là một mẫu hình ổn định chứ không phải hiện tượng đặc thù của một lần chia cụ thể, dù độ lệch chuẩn của Văn bản (7,3 điểm %) và Hook (6,6 điểm %) khá lớn — dao động từ 49,2% đến 66,1% với Văn bản, và từ 17,1% đến 31,5% với Hook tùy lần chia creator — phản ánh SHAP theo nhóm cho Random Forest nhạy với lần chia dữ liệu hơn so với kết quả ghi nhận trước đây với CatBoost.

Ở cấp độ đặc trưng đơn lẻ, xét mean |SHAP| trung bình qua cả 5 seed, đặc trưng quan trọng nhất toàn mô hình là `vid_duration_sec` (nhóm Kỹ thuật Video/Nội dung), theo sau là sự hiện diện của nhạc nền trong hook (`hook_has_music`, nhóm Hook). Trong số 10 đặc trưng có mean |SHAP| cao nhất, 6 đặc trưng thuộc nhóm Văn bản — toàn bộ đều là hashtag (`hashtag_svd_3, _7, _4, _9, _2, _0`), không có đặc trưng caption nào lọt top-10 dù `caption_svd_0` xếp hạng 9 — cho thấy với Random Forest, tín hiệu hashtag chiếm ưu thế rõ rệt hơn caption trong nhóm Văn bản. Chỉ 7/43 đặc trưng lọt top-15 mean |SHAP| ở CẢ 5/5 seed (`vid_duration_sec`, `hook_has_music`, và 5 đặc trưng thuộc Văn bản — `hashtag_svd_0, _2, _3, _7` và `caption_svd_0`), cho thấy sự chi phối của Văn bản và đóng góp của `vid_duration_sec`/`hook_has_music` không phải ngẫu nhiên theo seed, dù thứ hạng cụ thể của từng đặc trưng hashtag_svd dao động giữa các seed. So với việc dùng hook đơn thuần (không có văn bản), bổ sung caption/hashtag vào cùng mô hình làm giảm tỷ trọng đóng góp tương đối của Hook, nhưng Hook vẫn đóng góp gần gấp đôi Kỹ thuật Video/Nội dung và gấp 5-10 lần Âm nhạc/Thời điểm, khẳng định 5 giây đầu video mang giá trị dự báo bổ sung có ý nghĩa ngoài caption/hashtag và siêu dữ liệu kỹ thuật — nhất quán với việc Bộ C vượt Bộ B ở 4/5 mô hình tại Mục 3.1.

![SHAP beeswarm summary](viralscore_full/paper_figures/figure3b_shap_beeswarm.png)

*Hình 4. SHAP summary plot (beeswarm) cho 15 đặc trưng có mean |SHAP| trung bình cao nhất, cấu hình Random Forest + Bộ C, gộp toàn bộ video kiểm định từ cả 5 lần chia creator (5 mô hình khác nhau, mỗi mô hình khớp trên phần huấn luyện của lần chia tương ứng). Mỗi điểm là một video; màu thể hiện giá trị đặc trưng (đỏ=cao, xanh=thấp), vị trí ngang thể hiện tác động SHAP (âm/dương) lên Viral Score dự báo.*

### 3.3. Phân tích Hook-Type theo ngành nội dung

#### Xây dựng taxonomy

Taxonomy hook-type dùng trong phân tích này gồm 7 nhóm nội dung tâm lý học — **Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA**, và **Social Proof** — tổng hợp từ nhiều nguồn nghiên cứu độc lập về ấn tượng đầu tiên, giọng điệu ngôn ngữ, và chiến lược thuyết phục (bảng ánh xạ đầy đủ và cơ sở khoa học chi tiết từng nhóm được cung cấp trong tài liệu kỹ thuật hook_type.md đi kèm mã nguồn). Visual Salience Hook có cơ sở từ nghiên cứu ấn tượng đầu tiên ngầm định (implicit first impression) hình thành trong 10 giây đầu tiếp xúc hình ảnh [8], nhất quán với nghiên cứu kinh điển cho thấy ấn tượng thị giác đầu tiên có thể hình thành chỉ trong 50 mili-giây [9], và được củng cố bởi các nghiên cứu thực nghiệm về vai trò của yếu tố thị giác (màu sắc, độ sáng, mặt người, chữ trên thumbnail) trong việc thu hút tương tác trên YouTube [10,11]. Emotional Hook — gộp cả cực tính cảm xúc âm (tiêu cực, phóng đại, cảnh báo), vì negativity bias về bản chất là một dạng valence âm của phản ứng cảm xúc chứ không phải cơ chế tách biệt — có cơ sở từ lý thuyết negativity bias trong tâm lý học nhận thức [15]. Curiosity Hook — gộp cả kể chuyện/lời hứa kết quả, vì cả hai cùng vận hành theo curiosity gap theory [14] — tạo khoảng trống thông tin thôi thúc xem tiếp. Urgency Hook và Social Proof Hook có cơ sở từ hai nguyên lý thuyết phục độc lập, đã kiểm chứng rộng rãi của Cialdini: Scarcity và Social Proof [13]. Informational Hook và CTA Hook có cơ sở từ nghiên cứu thực chiến về chiến lược hook trên TikTok — lần lượt tương ứng với hook trực diện nêu ngay giá trị cốt lõi và hook kêu gọi hành động trực tiếp [12].

VN-ViTIED-Hook không có nhãn hook-type nội dung gán thủ công. Do đó, nghiên cứu này dùng một codebook từ khóa tiếng Việt (không dấu hóa để khớp rộng hơn các biến thể chính tả) áp dụng lên văn bản quan sát được trong hook — lời thoại đã phiên âm và chữ trên màn hình, gộp qua cả 5 khoảng giây — cộng với một tín hiệu thị giác riêng cho Visual Salience Hook (mô tả hình ảnh có nhắc đến ánh mắt/hướng nhìn trực diện, kết hợp cỡ cảnh close hoặc medium). Đây là MỘT XẤP XỈ rule-based, KHÔNG phải nhãn gán thủ công hay phân loại bằng mô hình ngôn ngữ lớn, và hạn chế này được nêu rõ ở Mục 4. Mỗi video được gán DUY NHẤT một nhãn hook-type, theo thứ tự ưu tiên từ tín hiệu từ vựng hẹp/đặc trưng nhất (Urgency, CTA, Curiosity, Social Proof, Emotional) đến tín hiệu thị giác (Visual Salience), và cuối cùng là nhãn mặc định khi không phát hiện tín hiệu nào khác (Informational). Toàn bộ mã phân loại được cung cấp trong script đính kèm.

#### Kết quả theo ngành

Phân tích hook-type theo ngành là một phân tích thống kê mô tả (không phải mô hình dự báo cần giữ một phần dữ liệu riêng để tránh rò rỉ), nên được thực hiện trên TOÀN BỘ 7.046 video của VN-ViTIED-Hook thay vì chỉ 5.711 video thuộc một phía của lần chia creator-disjoint ở Mục 3.1, nhằm tối đa hóa cỡ mẫu mỗi ô ngành/hook-type. Trong số đó, 7.036 video (99,9%) có nhãn ngành nội dung hợp lệ và được đưa vào phân tích này (10 video "unknown" bị loại). Toàn bộ 7.036 video đều xác định được đúng một nhãn hook-type; không có video nào bị loại thêm (khác với taxonomy dựa trên cỡ cảnh trước đây, vì Informational Hook đóng vai trò nhãn mặc định thay vì để trống). Phân bố nghiêng mạnh về Informational Hook (5.999 video, 85,3%), tiếp theo là Curiosity Hook (787 video, 11,2%), Emotional Hook (129 video, 1,8%), Urgency Hook (61 video, 0,9%), Social Proof Hook (47 video, 0,7%), CTA Hook (7 video, 0,1%), và Visual Salience Hook (6 video, 0,1%). Curiosity Hook và Informational Hook đạt ngưỡng tối thiểu 30 video ở CẢ 6 ngành; nhờ cỡ mẫu lớn hơn khi dùng toàn bộ dữ liệu, Emotional Hook cũng đạt ngưỡng này thêm ở beauty (n=39) và mom-and-baby (n=33) — hai nhóm còn lại (CTA, Visual Salience, Social Proof, Urgency) vẫn không đủ mẫu ở phần lớn ngành.

![Hook-type distribution](viralscore_full/paper_figures/figure4_hooktype_distribution.png)

*Hình 5. Phân bố 7 nhóm hook-type nội dung trên toàn bộ VN-ViTIED-Hook (thang log do độ lệch mạnh về Informational Hook).*

**Bảng 4. Loại hook nội dung hiệu quả nhất theo từng ngành (toàn bộ VN-ViTIED-Hook, tối thiểu 30 video mỗi ô hook-type/ngành)**

| Ngành | Loại hook tốt nhất | Viral Score trung bình (tốt nhất) | n | Viral Score trung bình toàn ngành | Uplift so với trung bình ngành |
|---|---|---:|---:|---:|---:|
| Beauty | Curiosity Hook | 19,602 | 224 | 18,537 | +1,065 |
| Mom-and-baby | Informational Hook | 13,447 | 737 | 13,128 | +0,319 |
| Health | Informational Hook | 15,184 | 897 | 14,972 | +0,213 |
| Tech-and-household | Curiosity Hook | 15,119 | 81 | 14,918 | +0,201 |
| Fashion | Informational Hook | 18,363 | 1.540 | 18,289 | +0,074 |
| Food | Informational Hook | 20,763 | 332 | 21,176 | −0,413 |

![Best hook type per industry](viralscore_full/paper_figures/figure5_hooktype_best_per_topic.png)

*Hình 6. Uplift Viral Score của loại hook tốt nhất so với trung bình từng ngành, tương ứng Bảng 4.*

Kiểm định Kruskal–Wallis được thực hiện trong từng ngành có ít nhất hai nhóm hook-type đạt ngưỡng mẫu tối thiểu. Food chỉ có một nhóm (Informational Hook, n=332) đạt ngưỡng 30 video — nhóm lớn thứ hai ở food là Curiosity Hook với chỉ 26 video — nên bị loại khỏi kiểm định này. Trong 5 ngành còn lại, KHÔNG ngành nào đạt ý nghĩa thống kê (p<0,05): beauty (p=0,176), tech-and-household (p=0,116), fashion (p=0,101), health (p=0,153), và mom-and-baby (p=0,936), và sự không-có-ý-nghĩa này được báo cáo rõ ràng thay vì bị che khuất bởi thứ hạng trong Bảng 4.

**Bảng 5. Kiểm định Kruskal–Wallis cho liên hệ giữa hook-type nội dung và Viral Score, theo ngành**

| Ngành | Thống kê H | Giá trị p | Có ý nghĩa ở mức 0,05 |
|---|---:|---:|---|
| Beauty | 3,478 | 0,176 | Không |
| Tech-and-household | 2,473 | 0,116 | Không |
| Fashion | 2,683 | 0,101 | Không |
| Health | 2,039 | 0,153 | Không |
| Mom-and-baby | 0,132 | 0,936 | Không |
| Food | — | — | Không đủ nhóm để kiểm định |

Với định nghĩa Viral Score dạng tỷ lệ tương tác chuẩn hóa theo lượt xem này, Curiosity Hook chỉ còn xếp hạng cao nhất ở 2/6 ngành (beauty, tech-and-household), nhất quán về hướng với curiosity gap theory [14] — mở một khoảng trống thông tin ở đầu video — nhưng KHÔNG còn là mẫu hình chi phối như trước; 4/6 ngành còn lại (mom-and-baby, health, fashion, food) Informational Hook xếp hạng cao nhất, với uplift nhỏ (+0,074 đến +0,319) ngoại trừ food (uplift âm, −0,413). Quan trọng hơn, kiểm định Kruskal–Wallis KHÔNG xác nhận mối liên hệ có ý nghĩa thống kê ở bất kỳ ngành nào trong 5 ngành được kiểm định (p ≥ 0,10 ở mọi ngành, Bảng 5). Có hai nguyên nhân khả dĩ, không loại trừ lẫn nhau. Thứ nhất, thang đo Viral Score dạng tỷ lệ phần trăm bị chặn trong [0,100] qua cắt phân vị và chuẩn hóa min-max (Mục 2.2) nén mạnh phần đuôi phải của phân phối so với thang không giới hạn, khiến chênh lệch Viral Score trung bình giữa các nhóm hook-type trở nên nhỏ hơn tương đối so với phương sai nội bộ mỗi nhóm — làm giảm trực tiếp thống kê H của Kruskal–Wallis dù thứ hạng tương đối giữa các nhóm có thể vẫn tương tự. Thứ hai, phân bố lệch mạnh về Informational Hook (85,3%) tiếp tục giới hạn năng lực thống kê (statistical power) của các nhóm còn lại. Food vẫn là ngành duy nhất không đủ số nhóm hook-type đạt ngưỡng mẫu để kiểm định, và cũng là ngành duy nhất mà uplift của Informational Hook âm rõ rệt (−0,413); kiểm tra thủ công nội dung hook text của các video Curiosity Hook thuộc food cho thấy một số video mang nhãn ngành đa trị hoặc nội dung thực tế không thuần food (ví dụ sản phẩm làm đẹp), gợi ý nhãn ngành ở cấp video của VN-ViTIED-Hook có nhiễu — một hạn chế dữ liệu cụ thể hơn là chỉ do năng lực thống kê thấp. Sự đảo chiều thứ hạng so với định nghĩa Viral Score trước đây (nơi Curiosity Hook dẫn đầu ở phần lớn ngành và 1-2 ngành đạt ý nghĩa thống kê) cho thấy phát hiện "Curiosity Hook vượt trội" phần nào phụ thuộc vào cách định nghĩa và scale hóa biến mục tiêu, không phải một mẫu hình hoàn toàn ổn định qua các công thức Viral Score khác nhau — một hạn chế quan trọng cần nêu rõ thay vì diễn giải quá mức kết quả trên một định nghĩa target cụ thể.

Cần lưu ý rằng codebook từ khóa dùng ở đây có độ nhạy (recall) hạn chế: chỉ 14,7% video được gán vào một trong sáu nhóm hook-type "không mặc định". Phần lớn tín hiệu hook nội dung tinh tế hơn — cảm xúc ngầm định qua giọng điệu, biểu cảm khuôn mặt, hoặc urgency ngụ ý không dùng từ khóa tường minh — không được nắm bắt và bị gộp vào Informational Hook theo mặc định. Hạn chế này, cùng với năng lực thống kê hạn chế do phân bố lệch, được thảo luận thêm ở Mục 4.

## 4. Kết luận

Bài báo này trình bày một framework có thể tái lập để dự báo Viral Score TikTok từ một bộ dữ liệu video ngắn tiếng Việt đã được làm mới, lọc nội dung, và chú thích hook, VN-ViTIED-Hook, xây dựng trên nền bộ dữ liệu công khai ViTIED. Tập huấn luyện và tập kiểm định được phân tách TRIỆT ĐỂ theo creator (5.711 video/286 creator huấn luyện, 1.335 video/72 creator kiểm định, 0% creator trùng lặp trên lần chia seed=42 dùng để xây dựng bộ dữ liệu), phản ánh đúng kịch bản cold-start cho creator hoàn toàn mới thay vì kịch bản "dự báo video mới của creator đã biết". Viral Score được định nghĩa lại theo tỷ lệ tương tác chuẩn hóa theo lượt xem của Lau et al. [22] — cắt phân vị [0,99] của tập huấn luyện rồi chuẩn hóa min–max về thang [0,100] — thay cho công thức tổng tương tác có trọng số, chuẩn hóa theo thời gian tồn tại và biến đổi logarit dùng ở phiên bản trước. Sử dụng ba bộ đặc trưng lồng nhau theo một chuỗi bao hàm thực sự (Bộ A ⊂ Bộ B ⊂ Bộ C), không phụ thuộc creator, 15 cấu hình thử nghiệm (5 mô hình × 3 bộ đặc trưng) được đánh giá bằng MỘT thí nghiệm duy nhất gộp cả kiểm định chéo GroupKFold lẫn 5 lần chia creator độc lập (seed 42/123/456/789/1010), báo cáo trung bình ± độ lệch chuẩn thay vì một lần chia đơn lẻ. **Cấu hình dẫn đầu là Random Forest + Bộ C** (metadata+text+hook, Spearman kiểm định trung bình 0,2255±0,0205), nhỉnh hơn không đáng kể CatBoost + Bộ B (0,2214±0,0267) và CatBoost + Bộ C (0,2207±0,0193) — ba giá trị gần nhau, chênh lệch nhỏ hơn độ lệch chuẩn từng cấu hình, nên không thể khẳng định một cấu hình vượt trội có ý nghĩa thống kê. Thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C giữ đúng ở 4/5 mô hình khi so sánh Spearman kiểm định trung bình, với CatBoost là ngoại lệ duy nhất (một đảo chiều rất nhỏ giữa Bộ B và Bộ C, 0,2214→0,2207, nằm trong biên độ nhiễu). Bộ C vẫn vượt Bộ B ở 4/5 mô hình (chênh lệch +0,0076 đến +0,0258, ngoại trừ CatBoost), cho thấy hook tiếp tục mang giá trị dự báo tăng thêm có ý nghĩa ngay cả khi đã có caption/hashtag trong cùng mô hình. Phân tích SHAP theo nhóm cho cấu hình Random Forest + Bộ C, trung bình qua cả 5 lần chia creator, xác định Văn bản (caption/hashtag) là nhóm dự báo chi phối (56,0%±7,3%), vượt xa Hook (24,1%±6,6%) và Kỹ thuật Video/Nội dung (13,2%±1,7%, chỉ còn thời lượng video), với Thời điểm (4,3%±0,2%) và Âm nhạc (2,4%±0,6%) đóng góp phần nhỏ hơn đáng kể; thứ hạng cả 5 nhóm giữ nguyên ở 5/5 lần chia. Đáng chú ý, đặc trưng đơn lẻ quan trọng nhất toàn mô hình lại là `vid_duration_sec` (nhóm Kỹ thuật Video/Nội dung), không thuộc nhóm Văn bản chiếm ưu thế; Hook vẫn đóng góp gần gấp đôi Kỹ thuật Video/Nội dung, khẳng định giá trị dự báo bổ sung của 5 giây đầu video ngoài văn bản và siêu dữ liệu kỹ thuật.

Dựa trên chú thích hook chi tiết, nghiên cứu tiếp tục xây dựng một taxonomy hook-type theo nội dung tâm lý học gồm 7 nhóm — Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, và Social Proof [8–15] — và phân tích, trên toàn bộ 7.046 video của VN-ViTIED-Hook, cho từng ngành trong số 6 ngành nội dung của bộ dữ liệu, loại hook nào tương ứng với Viral Score mạnh nhất. Với định nghĩa Viral Score mới, Curiosity Hook — loại hook mở một khoảng trống thông tin ở đầu video, có cơ sở từ curiosity gap theory [14] — chỉ còn xếp hạng cao nhất ở 2/6 ngành (beauty, uplift +1,065; tech-and-household, uplift +0,201); Informational Hook xếp hạng cao nhất ở 4/6 ngành còn lại. Quan trọng hơn, kiểm định Kruskal–Wallis KHÔNG xác nhận mối liên hệ có ý nghĩa thống kê ở bất kỳ ngành nào trong 5 ngành được kiểm định (p ≥ 0,10). Sự thay đổi này có thể đến từ việc thang Viral Score mới bị chặn trong [0,100] qua cắt phân vị và chuẩn hóa min-max, nén mạnh phần đuôi phải của phân phối và làm giảm chênh lệch tương đối giữa các nhóm hook-type, cộng với phân bố hook-type vốn đã nghiêng mạnh về Informational Hook (85,3% video) làm giảm năng lực thống kê. Phát hiện này cho thấy mối liên hệ "Curiosity Hook vượt trội" quan sát được với định nghĩa Viral Score trước đây phần nào phụ thuộc vào cách định nghĩa và scale hóa Viral Score, không phải một mẫu hình hoàn toàn ổn định qua các công thức target khác nhau — một hạn chế quan trọng được thảo luận thêm dưới đây.

Hướng nghiên cứu tương lai sẽ tìm hiểu thay thế codebook từ khóa rule-based dùng cho taxonomy hook-type nội dung bằng phân loại dựa trên mô hình ngôn ngữ lớn hoặc embedding ngữ nghĩa, nhằm nắm bắt tín hiệu cảm xúc/tò mò/urgency ngụ ý không dùng từ khóa tường minh và giảm tỷ lệ gán mặc định vào Informational Hook hiện ở mức 85,3%. Một thử nghiệm sơ bộ theo hướng này — phân cụm KMeans không giám sát trên sentence embedding đa ngôn ngữ của văn bản hook, không cần từ khóa định trước lẫn nhãn người — cho thấy mối liên hệ với taxonomy rule-based có ý nghĩa thống kê (Z-score 7,9–9,0 độ lệch chuẩn trên mức ngẫu nhiên) nhưng yếu về độ lớn thực tế (Cramér's V 0,06–0,07), một phần do embedding toàn câu bắt tín hiệu ngành nội dung mạnh hơn tín hiệu tu từ (Cramér's V với ngành đạt 0,20); riêng nhóm Emotional Hook cho thấy sự tương ứng rõ rệt hơn (tỷ lệ observed/expected 1,74 trong cụm cảm xúc do KMeans phát hiện). Kết quả này nhấn mạnh sự cần thiết của một tập nhãn người để đánh giá chính xác codebook, thay vì chỉ dựa vào kiểm tra chéo tự động; kiểm định độ tin cậy liên đánh giá viên (inter-rater reliability) giữa nhãn rule-based và nhãn gán thủ công trên một mẫu con vẫn là bước cần thiết tiếp theo; kiểm tra chéo nhãn ngành ở cấp video (thay vì chỉ dùng nhãn ngành gốc của ViTIED) để giảm nhiễu như phát hiện ở food; mở rộng sang gán nhãn đa nhãn (multi-label) thay vì một nhãn duy nhất mỗi video, vì một hook trên thực tế có thể đồng thời mang nhiều đặc điểm tâm lý học; tìm hiểu các kỹ thuật kết hợp đặc trưng tinh vi hơn giữa văn bản và hook trong Bộ C (feature selection, attention có trọng số theo nguồn) thay vì nối trực tiếp (concatenation); đối chiếu có hệ thống các phát hiện chính (thứ tự Bộ A/B/C, nhóm SHAP chi phối, loại hook tốt nhất theo ngành) qua nhiều công thức Viral Score khác nhau, thay vì chỉ báo cáo trên một định nghĩa target cụ thể, để phân biệt phát hiện ổn định với artefact của cách scale hóa target; và xem xét liệu các mẫu hình theo ngành được xác định ở đây có khái quát hóa được sang các corpus video ngắn không phải tiếng Việt hay không.

#### Tác động xã hội và cân nhắc đạo đức

Dù giai đoạn làm mới dữ liệu đã lọc bỏ nội dung tiêu cực hoặc có hại bằng Seedance 2.0 Mini (Mục 2.2), một framework dự báo Viral Score và xác định loại hook hiệu quả nhất theo ngành vẫn tiềm ẩn rủi ro bị sử dụng sai mục đích: tối ưu hóa hook chỉ để tối đa hóa lượt xem/tương tác ("câu view") mà không quan tâm đến chất lượng hay tính trung thực của nội dung, đặc biệt khi Curiosity Hook — loại hook vẫn xếp hạng cao nhất ở một số ngành (beauty, tech-and-household) — vốn dễ bị lạm dụng thành nội dung giật tít gây hiểu lầm (clickbait) nếu tách rời khỏi giá trị thông tin thực sự mà nó hứa hẹn. Chúng tôi nhấn mạnh rằng các phát hiện của nghiên cứu này nên được sử dụng như một công cụ hỗ trợ nhà sáng tạo hiểu chiến lược mở đầu nội dung hiệu quả theo ngành, không phải một công thức tối ưu hóa engagement bất chấp chất lượng nội dung hay độ chính xác thông tin — đặc biệt khi kết quả Mục 3.3 cho thấy các khuyến nghị này có thể nhạy cảm với cách định nghĩa biến mục tiêu. Việc bộ dữ liệu chỉ giới hạn ở sáu ngành nội dung Việt Nam và một khung thời gian thu thập cụ thể cũng có nghĩa các khuyến nghị chiến lược ở Mục 3.3 không nên được khái quát hóa máy móc sang bối cảnh văn hóa, ngôn ngữ, hoặc nền tảng khác mà không kiểm chứng lại.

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
22. Lau, N., Srinakarin, K., Aalfs, H., Zhao, X., & Palermo, T. M. (2025). TikTok and teen mental health: An analysis of user-generated content and engagement. Journal of Pediatric Psychology, 50, 63-75.
