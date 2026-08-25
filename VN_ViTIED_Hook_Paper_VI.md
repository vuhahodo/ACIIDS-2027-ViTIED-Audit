# Dự Báo Điểm Lan Truyền (Viral Score) TikTok Từ Nội Dung Video Ngắn Tiếng Việt: Nghiên Cứu Tập Trung Vào Hook Trên Bộ Dữ Liệu VN-ViTIED-Hook



<sup>1</sup> Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn, Đại học Đà Nẵng, Việt Nam



## Tóm tắt

Dự báo tiềm năng tương tác của video ngắn dựa trên nội dung công khai quan sát được là bài toán có giá trị đối với phân tích nhà sáng tạo, lập kế hoạch chiến dịch, và chiến lược nội dung. Bài báo này trình bày một framework có thể tái lập để dự báo Điểm Lan Truyền (Viral Score) TikTok, sử dụng bộ dữ liệu video ngắn tiếng Việt VN-ViTIED-Hook, được xây dựng từ bộ dữ liệu công khai ViTIED. Bộ dữ liệu được làm mới đến năm 2026 bằng cách loại bỏ các video không còn truy cập được nguồn gốc, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu tiên của mỗi video — "hook" — bao gồm bằng chứng về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Viral Score được định nghĩa là tỷ lệ tương tác có trọng số kết hợp lượt xem, lượt thích, bình luận, chia sẻ, và lưu, chuẩn hóa theo thời gian tồn tại của video.

Ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được thiết kế để tách bạch đóng góp dự báo của từng nguồn thông tin cấp nội dung: Bộ A gồm siêu dữ liệu video, thời điểm đăng, và đặc trưng âm thanh; Bộ B mở rộng Bộ A với biểu diễn TF-IDF/SVD của caption và hashtag; Bộ C mở rộng thêm 14 đặc trưng rule-based trích xuất từ 5 giây đầu video. Năm mô hình học máy — Random Forest, XGBoost, LightGBM, CatBoost, và Linear Regression — được đánh giá trên cả ba bộ đặc trưng (tổng cộng 15 cấu hình thử nghiệm) bằng kiểm định chéo phân tách theo creator (GroupKFold) nhằm tránh rò rỉ thông tin ở cấp độ creator.

Tập huấn luyện và tập kiểm định được phân tách TRIỆT ĐỂ theo creator (0% creator trùng lặp), thay vì phân tách theo video như thường thấy, để đo lường đúng khả năng dự báo cho creator hoàn toàn mới. Kết quả thực nghiệm trên tập kiểm định creator-disjoint (seed=42) cho thấy CatBoost kết hợp Bộ C (metadata+hook) đạt hiệu năng kiểm định tốt nhất, với hệ số tương quan Spearman 0,4633 (R²=0,217), vượt CatBoost kết hợp Bộ B (metadata+text, Spearman=0,4427, R²=0,172) — cả hai đều vượt trội so với Bộ A (Spearman=0,4161) trên thuật toán này. Một kiểm định độ nhạy đầy đủ trên cả 15 cấu hình, qua 5 lần chia creator khác nhau, xác nhận một thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C giữ đúng cho toàn bộ 5/5 mô hình khi so sánh Spearman kiểm định trung bình (ví dụ CatBoost: 0,4020→0,4088→0,4411), với Bộ C vượt Bộ B ở cả 5/5 mô hình (trung bình Bộ C=0,4411±0,0295 so với Bộ B=0,4088±0,0346 ở CatBoost). Phân tích SHAP theo nhóm cho cấu hình CatBoost + Bộ C xác định nhóm Hook (39,2%) là nhóm dự báo chi phối, sát sau là Kỹ thuật Video/Nội dung (35,7%), trong khi Thời điểm (12,6%) và Âm nhạc (12,5%) đóng góp phần nhỏ hơn. Dựa trên chú thích hook, nghiên cứu tiếp tục xây dựng một taxonomy hook-type theo nội dung tâm lý học gồm 7 nhóm — Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, và Social Proof — có cơ sở từ các lý thuyết chú ý và thuyết phục đã được kiểm chứng (ấn tượng đầu tiên ngầm định, negativity bias, curiosity gap, và các nguyên lý Scarcity/Social Proof của Cialdini), và phân tích loại hook nào tương ứng với Viral Score cao nhất trong từng ngành trong số 6 ngành nội dung của bộ dữ liệu (beauty, fashion, food, health, mom-and-baby, và tech-and-household). Curiosity Hook xếp hạng cao nhất ở 5/6 ngành (uplift +0,197 đến +0,435 so với trung bình ngành), và kiểm định Kruskal–Wallis xác nhận mối liên hệ có ý nghĩa thống kê ở 2/6 ngành (beauty, p=0,038; health, p=0,049), phản ánh phân bố dữ liệu nghiêng mạnh về Informational Hook (85,3% video).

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

Viral Score đóng vai trò biến mục tiêu học có giám sát. Nó được định nghĩa là tỷ lệ tương tác có trọng số kết hợp năm tín hiệu tương tác công khai quan sát được — lượt xem, lượt thích, bình luận, chia sẻ, và lưu — chuẩn hóa theo thời gian tồn tại của mỗi video tính bằng giờ, với trọng số nhằm phản ánh nỗ lực người dùng tăng dần gắn với từng loại hành động (view: 1,0; like: 3,0; comment: 5,0; share: 7,0; save: 4,0):

$$
VS_i = \ln\left(1 + \frac{\min\left(w_v \cdot \mathrm{view}_i + w_l \cdot \mathrm{like}_i + w_c \cdot \mathrm{comment}_i + w_s \cdot \mathrm{share}_i + w_{sv} \cdot \mathrm{save}_i,\ q_{99}\right)}{\max(\mathrm{existtime}_i,\ 1)}\right). \tag{1}
$$

Trong đó, q99 biểu thị giá trị percentile-99 của tử số tương tác có trọng số, ước lượng chỉ trên tập huấn luyện và áp dụng giống hệt cho tập kiểm định (Winsorization), giúp giới hạn ảnh hưởng của một số ít quan sát mega-viral cực đoan trong khi vẫn giữ nguyên toàn bộ mẫu huấn luyện. Phép biến đổi logarit tiếp tục giảm ảnh hưởng của độ lệch phải còn lại trong phân phối. Một kiểm định độ nhạy sử dụng hai bộ trọng số thay thế — trọng số đồng đều (1,1,1,1,1) và bộ trọng số thiên về share (1,2,3,10,3) — cho ra chênh lệch tương quan Spearman tối đa 0,004 giữa các bộ trọng số, cho thấy các phát hiện được báo cáo không nhạy cảm với lựa chọn trọng số cụ thể trong phạm vi này.

Trong quá trình xây dựng target, 2,5% bản ghi tập kiểm định (34/1.335 video) được phát hiện có giá trị thiếu thực sự (không phải bằng 0) ở số lượng share; các giá trị này được điền bằng trung vị của tập huấn luyện thay vì coi là 0, và được gắn cờ để kiểm toán ở các bước sau.

### 2.3. Kỹ thuật đặc trưng

Ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được xây dựng, không có đặc trưng nào phái sinh trực tiếp từ các cột tương tác (view/like/share/save/comment) vốn cấu thành nên biến mục tiêu Viral Score:

- **Bộ A** (9 đặc trưng) là đường cơ sở siêu dữ liệu nội dung, gồm thời lượng video, thuộc tính âm thanh (số lượt sử dụng nhạc nền và tính nguyên bản), và thuộc tính thời gian (giờ đăng theo chu kỳ, ngày trong tuần, chỉ báo cuối tuần). Các đặc trưng caption/hashtag thô (số hashtag, có/không có caption, độ dài caption) và chủ đề nội dung one-hot theo ngành bị loại khỏi Bộ A theo thiết kế, nhằm giữ đường cơ sở này thuần túy ở mức siêu dữ liệu kỹ thuật + thời gian + âm nhạc, tách bạch với tín hiệu văn bản (được đưa vào riêng ở Bộ B) và tín hiệu chủ đề/ngành (chỉ dùng cho phân tích mô tả ở Mục 3.3, không đưa vào làm đặc trưng mô hình).
- **Bộ B** (29 đặc trưng) mở rộng Bộ A với 20 thành phần SVD giảm chiều từ HAI kênh TF-IDF TÁCH RIÊNG (từ vựng tối đa 500 từ mỗi kênh, tần suất tài liệu tối thiểu 3): 10 thành phần từ caption đã làm sạch (`caption_svd_0`..`9`) và 10 thành phần từ hashtag chuẩn hóa (`hashtag_svd_0`..`9`), thay vì gộp chung caption và hashtag thành một chuỗi văn bản duy nhất trước khi vector hóa như trong phiên bản trước của pipeline. Mỗi kênh có bộ vector hóa TF-IDF và phép chiếu SVD riêng, được khớp (fit) duy nhất trên phần train của mỗi fold đánh giá và áp dụng sang phần giữ lại tương ứng, tránh rò rỉ từ vựng. Việc tách kênh cho phép phân biệt đóng góp dự báo của caption so với hashtag, thay vì chỉ có một tín hiệu văn bản gộp chung.
- **Bộ C** (23 đặc trưng) mở rộng Bộ A với 14 đặc trưng rule-based trích xuất từ chú thích hook mô tả ở Mục 2.2, chi tiết bên dưới.

Để trả lời câu hỏi liệu văn bản (caption/hashtag) và hook có bổ sung thông tin cho nhau hay chỉ cạnh tranh, chúng tôi bổ sung một cấu hình thực nghiệm thứ tư nằm ngoài ba bộ lồng nhau chính: **Bộ D = Bộ B ∪ Bộ C** (43 đặc trưng: 9 metadata + 20 thành phần SVD văn bản + 14 đặc trưng hook, không lặp lại 9 cột metadata chung), đánh giá bằng đúng phương pháp luận GroupKFold CV + test-set như Bộ A/B/C, kết quả trình bày ở Mục 3.1.1.

#### Trích xuất đặc trưng Hook

Chú thích hook JSON có schema đặt tên trường không đồng nhất giữa các bản ghi — ví dụ, đối tượng audio xuất hiện dưới ít nhất bốn biến thể đặt tên khóa khác nhau (`has_music`/`music`, `has_sfx`/`sfx`, và các cặp tương tự), và đối tượng visual xuất hiện dưới hai biến thể cấu trúc khác nhau (`camera`/`shot_size` so với `camera_movement`/`shot_type`). Một lớp chuẩn hóa được xây dựng để ánh xạ mọi biến thể schema về một biểu diễn thống nhất trước khi trích đặc trưng, tránh mất dữ liệu âm thầm do lỗi truy xuất khóa.

Từ JSON đã chuẩn hóa, 12 đặc trưng nền tảng được trích bằng cách tổng hợp bằng chứng qua năm khoảng một giây: sự hiện diện của lời thoại, sự hiện diện của chữ trên màn hình, sự hiện diện của nhạc nền, hiệu ứng âm thanh, âm thanh môi trường, và giọng nói, số lần chuyển cảnh, số lần chuyển động camera, số đoạn thoại và đoạn chữ trên màn hình riêng biệt, và tổng số từ trong lời thoại đã phiên âm cùng số ký tự chữ trên màn hình. Hai đặc trưng phái sinh — tỷ lệ chuyển cảnh trên giây và số từ trung bình mỗi đoạn thoại — nâng tổng số đặc trưng hook lên 14, tất cả đều mô tả cách trình bày nội dung chứ không phải danh tính creator.

### 2.4. Mô hình và đánh giá

Năm mô hình học máy được đánh giá: Linear Regression, Random Forest, XGBoost, LightGBM, và CatBoost. Mỗi mô hình được huấn luyện trên cả ba bộ đặc trưng, tạo ra 15 cấu hình thử nghiệm. Hai giao thức đánh giá bổ sung cho nhau được sử dụng:

1. **Kiểm định chéo GroupKFold** (5 fold, phân nhóm theo tên người dùng creator) trên tập huấn luyện, đảm bảo toàn bộ video của một creator nằm trọn trong một fold duy nhất. Đây là một yêu cầu phương pháp luận chứ không phải một lựa chọn tùy ý: vì một creator có thể đóng góp nhiều video vào tập huấn luyện, một phép chia K-fold ngẫu nhiên xáo trộn thông thường có thể đặt video của cùng một creator vào cả phần train và validation trong một fold, cho phép mô hình học một phần các mẫu hình phong cách đặc trưng riêng của creator thay vì tín hiệu nội dung khái quát hóa được thuần túy, làm chỉ số kiểm định chéo nội bộ bị thổi phồng. Riêng với Bộ B, bộ vector hóa TF-IDF và phép chiếu SVD được khớp lại độc lập trong từng fold, chỉ dùng phần train của fold đó, thay vì tái sử dụng một bộ vector hóa đã khớp trên toàn bộ tập huấn luyện.
2. **Đánh giá trên tập kiểm định**, trong đó mỗi mô hình được huấn luyện trên toàn bộ tập huấn luyện và đánh giá trên tập kiểm định giữ lại, báo cáo bằng tương quan Spearman, tương quan Pearson, R², và sai số tuyệt đối trung bình (MAE). Khoảng cách tổng quát hóa (Gap) được báo cáo là hiệu số giữa Spearman GroupKFold cross-validation và Spearman kiểm định.

Các siêu tham số của mô hình được giữ cố định xuyên suốt các thí nghiệm để đảm bảo so sánh công bằng giữa các bộ đặc trưng: CatBoost dùng `iterations=300, depth=6, learning_rate=0.05`; XGBoost và LightGBM dùng `n_estimators=300, max_depth=6, learning_rate=0.05`; Random Forest dùng `n_estimators=300, max_depth=12, min_samples_leaf=3`; Linear Regression dùng cấu hình mặc định của scikit-learn. Việc tối ưu siêu tham số riêng cho từng bộ đặc trưng có thể cải thiện thêm hiệu năng, nhưng nằm ngoài phạm vi của nghiên cứu này.

## 3. Kết quả thực nghiệm

### 3.1. So sánh mô hình

Bảng 2 trình bày đầy đủ 15 cấu hình thử nghiệm (5 mô hình × 3 bộ đặc trưng) trên tập kiểm định creator-disjoint, xếp hạng trong từng bộ đặc trưng theo tương quan Spearman kiểm định. CatBoost xếp hạng nhất trong cả ba bộ đặc trưng riêng lẻ, cho thấy đây là thuật toán ổn định nhất qua các mức độ phức tạp của bộ đặc trưng. Trên toàn bộ 15 cấu hình, CatBoost kết hợp Bộ C (metadata+hook) đạt hiệu năng kiểm định tổng thể tốt nhất, với tương quan Spearman 0,4633 (R²=0,217), theo sát là CatBoost kết hợp Bộ B (metadata+text, Spearman=0,4427, R²=0,172) và CatBoost kết hợp Bộ A (Spearman=0,4161, R²=0,175).

**Bảng 2. So sánh đầy đủ 15 cấu hình mô hình trên tập kiểm định creator-disjoint (đánh giá bằng GroupKFold trong nội bộ train), xếp hạng trong từng bộ đặc trưng theo Spearman kiểm định**

| Bộ đặc trưng | Hạng | Mô hình | GroupKFold CV Spearman | Spearman kiểm định | Pearson kiểm định | R² | Gap | MAE |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Bộ A | 1 | **CatBoost** | 0,4070 | **0,4161** | 0,4197 | 0,175 | −0,009 | 1,849 |
| Bộ A | 2 | LightGBM | 0,3911 | 0,3970 | 0,3957 | 0,152 | −0,006 | 1,864 |
| Bộ A | 3 | Random Forest | 0,3782 | 0,3767 | 0,3803 | 0,134 | 0,002 | 1,880 |
| Bộ A | 4 | XGBoost | 0,3685 | 0,3685 | 0,3699 | 0,121 | −0,0001 | 1,886 |
| Bộ A | 5 | Linear Regression | 0,3046 | 0,3539 | 0,2680 | 0,066 | −0,049 | 1,962 |
| Bộ B | 1 | **CatBoost** | 0,4083 | **0,4427** | 0,4272 | 0,172 | −0,034 | 1,834 |
| Bộ B | 2 | Random Forest | 0,3830 | 0,4405 | 0,4114 | 0,160 | −0,057 | 1,843 |
| Bộ B | 3 | XGBoost | 0,3612 | 0,4108 | 0,3827 | 0,123 | −0,050 | 1,882 |
| Bộ B | 4 | LightGBM | 0,3816 | 0,4073 | 0,3884 | 0,131 | −0,026 | 1,881 |
| Bộ B | 5 | Linear Regression | 0,3046 | 0,3541 | 0,2680 | 0,066 | −0,049 | 1,962 |
| Bộ C | 1 | **CatBoost** | 0,4355 | **0,4633** | 0,4665 | 0,217 | −0,028 | 1,786 |
| Bộ C | 2 | Random Forest | 0,4211 | 0,4430 | 0,4484 | 0,199 | −0,022 | 1,810 |
| Bộ C | 3 | XGBoost | 0,4046 | 0,4374 | 0,4360 | 0,184 | −0,033 | 1,813 |
| Bộ C | 4 | LightGBM | 0,4087 | 0,4314 | 0,4348 | 0,185 | −0,023 | 1,809 |
| Bộ C | 5 | Linear Regression | 0,3220 | 0,3670 | 0,2870 | 0,076 | −0,045 | 1,936 |

![Model comparison across feature sets](viralscore_full/paper_figures/figure2_model_comparison.png)

*Hình 2. Spearman kiểm định của 15 cấu hình mô hình trên tập kiểm định creator-disjoint, tương ứng Bảng 2 (trục ngang: 5 mô hình; mỗi mô hình 3 cột Bộ A/B/C).*

Ở lần chia creator được báo cáo (seed=42), Bộ C mang lại cải thiện Spearman kiểm định lớn nhất so với Bộ A trên cả bốn thuật toán cây (CatBoost: 0,4161→0,4633; Random Forest: 0,3767→0,4430; XGBoost: 0,3685→0,4374; LightGBM: 0,3970→0,4314). Bộ B cũng vượt Bộ A ở cả bốn thuật toán cây (CatBoost: 0,4161→0,4427; Random Forest: 0,3767→0,4405; XGBoost: 0,3685→0,4108; LightGBM: 0,3970→0,4073), dù với biên độ nhỏ hơn Bộ C ở lần chia này; Linear Regression là ngoại lệ duy nhất trong cả hai trường hợp, gần như không đổi hoặc nhỉnh hơn nhẹ so với Bộ A. Cả Bộ B và Bộ C đều nhất quán vượt Bộ A trên mọi thuật toán cây, xác nhận rằng bổ sung tín hiệu cấp nội dung ngoài metadata thuần túy (dù là văn bản hay hook) vẫn có giá trị dự báo thực sự, có thể khái quát hóa sang creator chưa từng quan sát — không chỉ là artefact của việc học phong cách creator quen thuộc.

Một điểm đáng chú ý khác là Gap (GroupKFold CV Spearman trừ Spearman kiểm định) mang dấu âm ở gần như mọi cấu hình của cả ba bộ đặc trưng (kiểm định vượt CV nội bộ), rõ rệt nhất ở Bộ B (−0,03 đến −0,06). Vì TF-IDF/SVD của Bộ B được refit riêng trong từng fold GroupKFold (Mục 2.4), CV của Bộ B ước lượng trên một vector hóa khớp với ít dữ liệu văn bản hơn (4/5 train), có thể khiến CV bi quan hơn so với mô hình cuối cùng được khớp trên toàn bộ 5.711 video train; đây là một khác biệt phương pháp luận giữa Bộ B và hai bộ còn lại cần lưu ý khi so sánh Gap giữa các bộ đặc trưng.

#### Độ nhạy theo lần chia creator

Vì kết quả ở Bảng 2 chỉ dựa trên một lần chia creator duy nhất (seed=42), chúng tôi lặp lại toàn bộ quy trình chia creator-disjoint 80/20 (GroupShuffleSplit) trên 5 seed khác nhau (42, 123, 456, 789, 1010), mỗi lần xây dựng lại target, cả ba bộ đặc trưng, và đánh giá đầy đủ cả 15 cấu hình (5 mô hình × 3 bộ đặc trưng, gồm cả GroupKFold CV nội bộ và đánh giá trên tập kiểm định) — mở rộng so với thí nghiệm sơ bộ ban đầu chỉ chạy CatBoost trên Bộ B/Bộ C.

**Bảng 3. Spearman kiểm định trung bình ± std của cả 15 cấu hình, qua 5 lần chia creator khác nhau (seed 42/123/456/789/1010), xếp hạng trong từng bộ đặc trưng theo Spearman kiểm định trung bình**

| Bộ đặc trưng | Hạng | Mô hình | GroupKFold CV Spearman TB | Spearman kiểm định TB ± std | Min | Max | R² TB |
|---|---:|---|---:|---:|---:|---:|---:|
| Bộ A | 1 | **CatBoost** | 0,4096 | **0,4020 ± 0,0272** | 0,3724 | 0,4371 | 0,160 |
| Bộ A | 2 | LightGBM | 0,3941 | 0,3864 ± 0,0223 | 0,3557 | 0,4072 | 0,138 |
| Bộ A | 3 | Random Forest | 0,3781 | 0,3665 ± 0,0233 | 0,3393 | 0,3895 | 0,116 |
| Bộ A | 4 | XGBoost | 0,3711 | 0,3658 ± 0,0216 | 0,3437 | 0,3908 | 0,111 |
| Bộ A | 5 | Linear Regression | 0,3096 | 0,3091 ± 0,0525 | 0,2504 | 0,3692 | 0,071 |
| Bộ B | 1 | **CatBoost** | 0,4094 | **0,4088 ± 0,0346** | 0,3596 | 0,4427 | 0,162 |
| Bộ B | 2 | Random Forest | 0,3927 | 0,3990 ± 0,0316 | 0,3571 | 0,4405 | 0,149 |
| Bộ B | 3 | XGBoost | 0,3714 | 0,3934 ± 0,0261 | 0,3590 | 0,4253 | 0,132 |
| Bộ B | 4 | LightGBM | 0,3833 | 0,3908 ± 0,0258 | 0,3577 | 0,4246 | 0,134 |
| Bộ B | 5 | Linear Regression | 0,3096 | 0,3093 ± 0,0526 | 0,2504 | 0,3693 | 0,071 |
| Bộ C | 1 | **CatBoost** | 0,4398 | **0,4411 ± 0,0295** | 0,4112 | 0,4772 | 0,192 |
| Bộ C | 2 | Random Forest | 0,4256 | 0,4189 ± 0,0242 | 0,3859 | 0,4430 | 0,165 |
| Bộ C | 3 | LightGBM | 0,4178 | 0,4114 ± 0,0177 | 0,3851 | 0,4314 | 0,157 |
| Bộ C | 4 | XGBoost | 0,4113 | 0,4094 ± 0,0246 | 0,3720 | 0,4374 | 0,150 |
| Bộ C | 5 | Linear Regression | 0,3297 | 0,3102 ± 0,0599 | 0,2223 | 0,3670 | 0,075 |

![Seed sensitivity across all 15 configurations](viralscore_full/paper_figures/figure2b_seed_sensitivity_full.png)

*Hình 2b. Spearman kiểm định trung bình ± std (thanh error bar) của 15 cấu hình mô hình, qua 5 lần chia creator, tương ứng Bảng 3.*

CatBoost xếp hạng nhất trong cả ba bộ đặc trưng ở phiên bản 5-seed này, nhất quán với Bảng 2 (seed=42 đơn lẻ). Phát hiện quan trọng nhất của Bảng 3 là **thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C giữ đúng cho cả 5/5 mô hình** khi so sánh Spearman kiểm định trung bình trên 5 lần chia (CatBoost: 0,4020→0,4088→0,4411; Random Forest: 0,3665→0,3990→0,4189; XGBoost: 0,3658→0,3934→0,4094; LightGBM: 0,3864→0,3908→0,4114; Linear Regression: 0,3091→0,3093→0,3102, biên độ rất nhỏ nhưng vẫn cùng chiều). Đây là một kết luận mạnh hơn đáng kể so với Bảng 2 ở seed=42 đơn lẻ, nơi Bộ B từng vượt Bộ C với CatBoost tại một lần chia cụ thể trước khi pipeline Bộ B được sửa để tách caption/hashtag; khi trung bình hóa qua 5 lần chia creator độc lập, quan hệ Bộ A ≤ Bộ B ≤ Bộ C trở nên ổn định và nhất quán trên toàn bộ 5 thuật toán, không riêng CatBoost.

Bộ C vượt Bộ B ở cả 5/5 mô hình xét theo Spearman kiểm định trung bình (chênh lệch từ +0,0006 ở Linear Regression đến +0,0323 ở CatBoost), xác nhận tín hiệu hook (5 giây đầu video) mang giá trị dự báo tăng thêm so với riêng caption/hashtag, nhất quán với phát hiện SHAP ở Mục 3.2. Đáng lưu ý, giá trị nhỏ nhất của Bộ B qua 5 seed ở CatBoost (0,3596 ở seed=456) thấp hơn Spearman trung bình 5-seed của Bộ A cùng thuật toán (0,4020), cho thấy đặc trưng văn bản caption/hashtag KHÔNG đảm bảo vượt trội metadata thuần túy ở mọi lần chia creator; ngược lại, giá trị nhỏ nhất của Bộ C (0,4112) vẫn cao hơn mốc này ở cả 5 seed, cho thấy tín hiệu hook ổn định hơn — Bộ C cũng có độ lệch chuẩn CatBoost thấp hơn Bộ B (0,0295 so với 0,0346).

Linear Regression là ngoại lệ đáng chú ý duy nhất: dù vẫn tuân theo thứ tự đơn điệu Bộ A≤Bộ B≤Bộ C, chênh lệch giữa ba bộ gần như bằng không (0,3091 → 0,3093 → 0,3102, chênh lệch tối đa 0,0011 Spearman) và độ lệch chuẩn của nó lớn hơn hẳn bốn mô hình cây (0,0525–0,0599 so với 0,0177–0,0346), cho thấy mô hình tuyến tính không khai thác được thêm giá trị dự báo từ đặc trưng văn bản hay hook — nhất quán với quan sát tương tự ở Bảng 2.

#### 3.1.1. Bộ D (Bộ B ∪ Bộ C): văn bản và hook có bổ sung thông tin cho nhau không?

Bảng 2 và Bảng 3 so sánh Bộ B và Bộ C như hai nguồn tín hiệu cấp nội dung tách biệt, cạnh tranh nhau. Câu hỏi tự nhiên tiếp theo là liệu kết hợp cả hai — caption/hashtag VÀ hook trong cùng một mô hình — có mang lại hiệu năng cao hơn từng bộ riêng lẻ hay không, tức là liệu chúng có mang thông tin bổ sung (complementary) hay phần lớn trùng lặp (redundant). Chúng tôi đánh giá Bộ D bằng đúng phương pháp luận của Bộ A/B/C (Mục 2.4): GroupKFold CV 5 fold (TF-IDF/SVD của phần văn bản trong Bộ D được refit riêng mỗi fold, giống Bộ B) và đánh giá trên tập kiểm định, lặp lại trên cả 5 lần chia creator.

**Bảng 7. Spearman kiểm định của Bộ D (5 mô hình) tại lần chia được báo cáo (seed=42), xếp hạng theo Spearman kiểm định**

| Hạng | Mô hình | GroupKFold CV Spearman | Spearman kiểm định | Pearson kiểm định | R² | Gap | MAE |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | **CatBoost** | 0,4289 | **0,4791** | 0,4696 | 0,214 | −0,050 | 1,790 |
| 2 | Random Forest | 0,4079 | 0,4618 | 0,4542 | 0,203 | −0,054 | 1,802 |
| 3 | XGBoost | 0,3976 | 0,4589 | 0,4440 | 0,185 | −0,061 | 1,812 |
| 4 | LightGBM | 0,4077 | 0,4456 | 0,4348 | 0,179 | −0,038 | 1,825 |
| 5 | Linear Regression | 0,3220 | 0,3671 | 0,2870 | 0,076 | −0,045 | 1,936 |

Đáng chú ý, CatBoost kết hợp Bộ D tại seed=42 đạt Spearman kiểm định 0,4791 — **cao nhất trong số toàn bộ cấu hình đơn-seed được báo cáo trong bài báo này**, vượt cả CatBoost+Bộ C (0,4633, Bảng 2). Tuy nhiên, kết quả này cần được đối chiếu với hiệu năng trung bình qua nhiều lần chia creator trước khi kết luận Bộ D vượt trội, vì Bảng 3 đã cho thấy hiệu năng đơn-seed có thể không đại diện cho xu hướng chung.

**Bảng 8. Spearman kiểm định trung bình ± std của Bộ D (5 mô hình), qua 5 lần chia creator, và so sánh CatBoost giữa Bộ B/Bộ C/Bộ D**

| Hạng trong Bộ D | Mô hình | GroupKFold CV TB | Spearman kiểm định TB ± std | Min | Max | R² TB |
|---:|---|---:|---:|---:|---:|---:|
| 1 | **CatBoost** | 0,4362 | **0,4354 ± 0,0302** | 0,4030 | 0,4791 | 0,189 |
| 2 | Random Forest | 0,4185 | 0,4249 ± 0,0251 | 0,4010 | 0,4618 | 0,180 |
| 3 | LightGBM | 0,4125 | 0,4078 ± 0,0332 | 0,3745 | 0,4456 | 0,158 |
| 4 | XGBoost | 0,4067 | 0,4061 ± 0,0423 | 0,3550 | 0,4589 | 0,150 |
| 5 | Linear Regression | 0,3297 | 0,3103 ± 0,0599 | 0,2222 | 0,3671 | 0,075 |

| Bộ đặc trưng (CatBoost) | Spearman kiểm định TB ± std | Min | Max |
|---|---:|---:|---:|
| Bộ B (metadata+text) | 0,4088 ± 0,0346 | 0,3596 | 0,4427 |
| Bộ C (metadata+hook) | **0,4411 ± 0,0295** | 0,4112 | 0,4772 |
| Bộ D (metadata+text+hook) | 0,4354 ± 0,0302 | 0,4030 | 0,4791 |

![SetD comparison](viralscore_full/paper_figures/figure2c_setD_comparison.png)

*Hình 2c. Spearman kiểm định TB±std của Bộ D so với Bộ A/B/C, qua 5 lần chia creator, tương ứng Bảng 8.*

Kết quả trung bình 5 seed cho một câu trả lời **không đơn giản** cho câu hỏi bổ sung/cạnh tranh: với CatBoost — mô hình mạnh nhất — Bộ D (0,4354±0,0302) **không vượt** Bộ C (0,4411±0,0295); chênh lệch (0,0057) nhỏ hơn nhiều so với độ lệch chuẩn của cả hai bộ, tức là không có ý nghĩa thực tế. Với Random Forest, Bộ D (0,4249±0,0251) nhỉnh hơn Bộ C (0,4189±0,0242) một chút, cũng trong biên độ nhiễu. Với XGBoost và LightGBM, Bộ D không vượt Bộ C. Nói cách khác, thêm 20 chiều SVD văn bản vào Bộ C **không mang lại cải thiện có hệ thống**, dù cũng không làm hại hiệu năng đáng kể (Bộ D vẫn vượt rõ Bộ B ở mọi mô hình cây: CatBoost 0,4354>0,4088; Random Forest 0,4249>0,3990; XGBoost 0,4061>0,3934; LightGBM 0,4078>0,3908).

Diễn giải hợp lý nhất là tín hiệu hook và tín hiệu văn bản caption/hashtag **phần lớn trùng lặp (redundant)** hơn là bổ sung (complementary) đối với việc dự báo Viral Score trên bộ dữ liệu này — cùng phản ánh chủ đề/phong cách nội dung của video từ hai góc quan sát khác nhau (chữ mô tả video so với 5 giây đầu thực tế của video), nên khi đã có hook, thêm văn bản chỉ đóng góp thông tin biên rất nhỏ, có thể bị nhiễu SVD lấn át ở một số lần chia (ví dụ Bộ D thấp hơn Bộ C ở 3/5 seed với CatBoost: 123, 456, 1010) trong khi vượt trội ở 2/5 seed còn lại (42, 789). Đây là câu trả lời trung thực cho câu hỏi bổ sung/cạnh tranh: **không có bằng chứng nhất quán rằng kết hợp hai nguồn tín hiệu cải thiện hiệu năng hơn dùng riêng Bộ C**, dù giá trị đơn-seed cao nhất toàn bài báo (0,4791) vẫn thuộc về Bộ D+CatBoost.

### 3.2. Diễn giải mô hình bằng SHAP

SHAP theo nhóm được tính cho CatBoost huấn luyện trên Bộ C — cấu hình có hook features, dùng để định lượng đóng góp riêng của nhóm Hook — trên tập kiểm định creator-disjoint, tổng hợp đóng góp của từng đặc trưng riêng lẻ vào bốn nhóm cấp nội dung: Kỹ thuật Video/Nội dung (thời lượng video), Hook (14 đặc trưng phái sinh từ hook), Âm nhạc (sử dụng nhạc nền và tính nguyên bản), và Thời điểm (giờ đăng và ngày trong tuần). Bộ đặc trưng dùng ở đây không còn caption/hashtag thô lẫn chủ đề nội dung one-hot (đã loại khỏi Bộ A theo thiết kế, Mục 2.3), nên SHAP theo nhóm phản ánh thuần túy đóng góp của kỹ thuật video, âm nhạc, thời điểm, và hook.

**Bảng 4. SHAP theo nhóm cho cấu hình CatBoost + Bộ C, trên tập kiểm định creator-disjoint**

| Nhóm đặc trưng | Đóng góp SHAP (%) |
|---|---:|
| Hook | 39,2 |
| Kỹ thuật Video/Nội dung | 35,7 |
| Thời điểm | 12,6 |
| Âm nhạc | 12,5 |

![Grouped SHAP importance](viralscore_full/paper_figures/figure3_shap_grouped.png)

*Hình 3. Tỷ trọng đóng góp SHAP theo nhóm cho cấu hình CatBoost + Bộ C, trên tập kiểm định creator-disjoint (biểu đồ pie của Bảng 4).*

Sau khi loại caption/hashtag thô và chủ đề one-hot khỏi Bộ A, Hook trở thành nhóm dự báo chi phối (39,2%), nhỉnh hơn Kỹ thuật Video/Nội dung (35,7%) — nhóm này giờ chỉ còn một đặc trưng duy nhất, thời lượng video (vid_duration_sec), vốn có mean |SHAP| cao nhất toàn mô hình. Thời điểm (12,6%) và Âm nhạc (12,5%) đóng góp gần bằng nhau, ở mức thấp hơn đáng kể. Trong số các đặc trưng hook riêng lẻ, số đoạn chữ trên màn hình (hook_n_text_segments), sự hiện diện của nhạc nền (hook_has_music), và giọng nói (hook_has_voice) trong 5 giây đầu là ba đặc trưng hook có ảnh hưởng lớn nhất, xếp lần lượt hạng 2, 3, và 4 toàn mô hình (chỉ sau vid_duration_sec); tổng số ký tự chữ trên màn hình (hook_text_char_count) xếp hạng 8. Việc Hook một mình vượt qua Kỹ thuật Video/Nội dung — nhóm trước đây được hỗ trợ bởi caption/hashtag — củng cố vai trò của 5 giây đầu video như một nguồn tín hiệu dự báo độc lập, mạnh mẽ, không phụ thuộc vào các thuộc tính metadata bề mặt.

### 3.3. Phân tích Hook-Type theo ngành nội dung

#### Xây dựng taxonomy

Taxonomy hook-type dùng trong phân tích này gồm 7 nhóm nội dung tâm lý học — **Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA**, và **Social Proof** — tổng hợp từ nhiều nguồn nghiên cứu độc lập về ấn tượng đầu tiên, giọng điệu ngôn ngữ, và chiến lược thuyết phục (bảng ánh xạ đầy đủ và cơ sở khoa học chi tiết từng nhóm được cung cấp trong tài liệu kỹ thuật hook_type.md đi kèm mã nguồn). Visual Salience Hook có cơ sở từ nghiên cứu ấn tượng đầu tiên ngầm định (implicit first impression) hình thành trong 10 giây đầu tiếp xúc hình ảnh [8], nhất quán với nghiên cứu kinh điển cho thấy ấn tượng thị giác đầu tiên có thể hình thành chỉ trong 50 mili-giây [9], và được củng cố bởi các nghiên cứu thực nghiệm về vai trò của yếu tố thị giác (màu sắc, độ sáng, mặt người, chữ trên thumbnail) trong việc thu hút tương tác trên YouTube [10,11]. Emotional Hook — gộp cả cực tính cảm xúc âm (tiêu cực, phóng đại, cảnh báo), vì negativity bias về bản chất là một dạng valence âm của phản ứng cảm xúc chứ không phải cơ chế tách biệt — có cơ sở từ lý thuyết negativity bias trong tâm lý học nhận thức [15]. Curiosity Hook — gộp cả kể chuyện/lời hứa kết quả, vì cả hai cùng vận hành theo curiosity gap theory [14] — tạo khoảng trống thông tin thôi thúc xem tiếp. Urgency Hook và Social Proof Hook có cơ sở từ hai nguyên lý thuyết phục độc lập, đã kiểm chứng rộng rãi của Cialdini: Scarcity và Social Proof [13]. Informational Hook và CTA Hook có cơ sở từ nghiên cứu thực chiến về chiến lược hook trên TikTok — lần lượt tương ứng với hook trực diện nêu ngay giá trị cốt lõi và hook kêu gọi hành động trực tiếp [12].

VN-ViTIED-Hook không có nhãn hook-type nội dung gán thủ công. Do đó, nghiên cứu này dùng một codebook từ khóa tiếng Việt (không dấu hóa để khớp rộng hơn các biến thể chính tả) áp dụng lên văn bản quan sát được trong hook — lời thoại đã phiên âm và chữ trên màn hình, gộp qua cả 5 khoảng giây — cộng với một tín hiệu thị giác riêng cho Visual Salience Hook (mô tả hình ảnh có nhắc đến ánh mắt/hướng nhìn trực diện, kết hợp cỡ cảnh close hoặc medium). Đây là MỘT XẤP XỈ rule-based, KHÔNG phải nhãn gán thủ công hay phân loại bằng mô hình ngôn ngữ lớn, và hạn chế này được nêu rõ ở Mục 4. Mỗi video được gán DUY NHẤT một nhãn hook-type, theo thứ tự ưu tiên từ tín hiệu từ vựng hẹp/đặc trưng nhất (Urgency, CTA, Curiosity, Social Proof, Emotional) đến tín hiệu thị giác (Visual Salience), và cuối cùng là nhãn mặc định khi không phát hiện tín hiệu nào khác (Informational). Toàn bộ mã phân loại được cung cấp trong script đính kèm.

#### Kết quả theo ngành

Trong số 5.711 video tập huấn luyện, 5.701 video (99,8%) có nhãn ngành nội dung hợp lệ và được đưa vào phân tích này (10 video "unknown" bị loại). Toàn bộ 5.701 video đều xác định được đúng một nhãn hook-type; không có video nào bị loại thêm (khác với taxonomy dựa trên cỡ cảnh trước đây, vì Informational Hook đóng vai trò nhãn mặc định thay vì để trống). Phân bố nghiêng mạnh về Informational Hook (4.865 video, 85,3%), tiếp theo là Curiosity Hook (626 video, 11,0%), Emotional Hook (107 video, 1,9%), Urgency Hook (53 video, 0,9%), Social Proof Hook (38 video, 0,7%), Visual Salience Hook (6 video, 0,1%), và CTA Hook (6 video, 0,1%). Vì năm trong bảy nhóm (CTA, Visual Salience, Social Proof, Urgency, và Emotional ở phần lớn ngành) có quá ít video để đạt ngưỡng tối thiểu 30 video/ô, phân tích "loại hook tốt nhất theo ngành" bên dưới chủ yếu so sánh Curiosity Hook với Informational Hook — hai nhóm duy nhất đạt ngưỡng mẫu ở mọi ngành.

![Hook-type distribution](viralscore_full/paper_figures/figure4_hooktype_distribution.png)

*Hình 4. Phân bố 7 nhóm hook-type nội dung trên tập train creator-disjoint (thang log do độ lệch mạnh về Informational Hook).*

**Bảng 5. Loại hook nội dung hiệu quả nhất theo từng ngành (tập huấn luyện creator-disjoint, tối thiểu 30 video mỗi ô hook-type/ngành)**

| Ngành | Loại hook tốt nhất | Viral Score trung bình (tốt nhất) | n | Viral Score trung bình toàn ngành | Uplift so với trung bình ngành |
|---|---|---:|---:|---:|---:|
| Beauty | Curiosity Hook | 4,941 | 161 | 4,506 | +0,435 |
| Health | Curiosity Hook | 4,475 | 112 | 4,166 | +0,310 |
| Fashion | Curiosity Hook | 5,476 | 146 | 5,225 | +0,251 |
| Tech-and-household | Curiosity Hook | 3,231 | 65 | 3,007 | +0,223 |
| Mom-and-baby | Curiosity Hook | 4,448 | 117 | 4,252 | +0,197 |
| Food | Informational Hook | 2,882 | 311 | 2,922 | −0,040 |

![Best hook type per industry](viralscore_full/paper_figures/figure5_hooktype_best_per_topic.png)

*Hình 5. Uplift Viral Score của loại hook tốt nhất so với trung bình từng ngành, tương ứng Bảng 5.*

Kiểm định Kruskal–Wallis được thực hiện trong từng ngành có ít nhất hai nhóm hook-type đạt ngưỡng mẫu tối thiểu. Food chỉ có một nhóm (Informational Hook, n=311) đạt ngưỡng 30 video — nhóm lớn thứ hai ở food là Curiosity Hook với chỉ 25 video — nên bị loại khỏi kiểm định này. Trong 5 ngành còn lại, mối liên hệ có ý nghĩa thống kê (p<0,05) ở beauty (p=0,038) và health (p=0,049); không có ý nghĩa ở tech-and-household (p=0,404), fashion (p=0,168), và mom-and-baby (p=0,432), và sự không-có-ý-nghĩa này được báo cáo rõ ràng thay vì bị che khuất bởi thứ hạng trong Bảng 5.

**Bảng 6. Kiểm định Kruskal–Wallis cho liên hệ giữa hook-type nội dung và Viral Score, theo ngành**

| Ngành | Thống kê H | Giá trị p | Có ý nghĩa ở mức 0,05 |
|---|---:|---:|---|
| Beauty | 6,564 | 0,038 | Có |
| Health | 3,862 | 0,049 | Có |
| Tech-and-household | 0,696 | 0,404 | Không |
| Fashion | 1,903 | 0,168 | Không |
| Mom-and-baby | 1,679 | 0,432 | Không |
| Food | — | — | Không đủ nhóm để kiểm định |

Curiosity Hook xếp hạng cao nhất ở 5/6 ngành, nhất quán về hướng với curiosity gap theory [14] — mở một khoảng trống thông tin ở đầu video có xu hướng gắn với Viral Score cao hơn trung bình ngành trên phần lớn danh mục nội dung của bộ dữ liệu. Mối liên hệ này đạt ý nghĩa thống kê ở 2/6 ngành (beauty, health). Nguyên nhân khả dĩ khiến 4/6 ngành còn lại không đạt ý nghĩa là sự phân bố lệch mạnh về Informational Hook (85,3%): dù là nhóm lớn thứ hai, cỡ mẫu của Curiosity Hook ở từng ngành (65–161 video) vẫn nhỏ hơn nhiều so với các ô của taxonomy dựa trên cỡ cảnh trước đây (vốn chia dữ liệu thành các nhóm cân bằng hơn), làm giảm năng lực thống kê (statistical power) của kiểm định Kruskal–Wallis. Food là ngành duy nhất không đủ số nhóm hook-type đạt ngưỡng mẫu để kiểm định, và cũng là ngành duy nhất mà Informational Hook — chứ không phải Curiosity Hook — xếp hạng cao nhất, dù bản thân uplift ở đây âm nhẹ (−0,040), cho thấy hook-type nội dung ít mang tính phân biệt đối với ngành này trong dữ liệu hiện có. Sự khác biệt của food so với 5 ngành còn lại nhiều khả năng đến từ cỡ mẫu: đây là ngành nhỏ nhất trong bộ dữ liệu (311 video Informational Hook nhưng chỉ 25 video Curiosity Hook, dưới xa ngưỡng 30 để đưa vào so sánh), nên không thể loại trừ khả năng Curiosity Hook vẫn có lợi thế thực sự ở food nhưng chưa đủ dữ liệu để quan sát được; cũng không loại trừ khả năng food có đặc thù nội dung riêng (ví dụ thiên về hướng dẫn/công thức cụ thể) khiến hook thông tin trực diện phù hợp hơn. Không có đủ bằng chứng trong dữ liệu hiện có để phân định giữa hai khả năng này, và đây là một hạn chế cần nghiên cứu thêm với cỡ mẫu food lớn hơn.

Cần lưu ý rằng codebook từ khóa dùng ở đây có độ nhạy (recall) hạn chế: chỉ 14,7% video được gán vào một trong sáu nhóm hook-type "không mặc định". Phần lớn tín hiệu hook nội dung tinh tế hơn — cảm xúc ngầm định qua giọng điệu, biểu cảm khuôn mặt, hoặc urgency ngụ ý không dùng từ khóa tường minh — không được nắm bắt và bị gộp vào Informational Hook theo mặc định. Hạn chế này, cùng với năng lực thống kê hạn chế do phân bố lệch, được thảo luận thêm ở Mục 4.

## 4. Kết luận

Bài báo này trình bày một framework có thể tái lập để dự báo Viral Score TikTok từ một bộ dữ liệu video ngắn tiếng Việt đã được làm mới, lọc nội dung, và chú thích hook, VN-ViTIED-Hook, xây dựng trên nền bộ dữ liệu công khai ViTIED. Tập huấn luyện và tập kiểm định được phân tách TRIỆT ĐỂ theo creator (5.711 video/286 creator huấn luyện, 1.335 video/72 creator kiểm định, 0% creator trùng lặp), phản ánh đúng kịch bản cold-start cho creator hoàn toàn mới thay vì kịch bản "dự báo video mới của creator đã biết". Sử dụng ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được đánh giá bằng kiểm định chéo phân tách theo creator (GroupKFold) trên 15 cấu hình thử nghiệm, CatBoost kết hợp Bộ C (metadata+hook) đạt hiệu năng kiểm định tốt nhất trên tập creator-disjoint ở lần chia được báo cáo (Spearman = 0,4633, R²=0,217), vượt CatBoost kết hợp Bộ B (metadata+text, Spearman=0,4427, R²=0,172). Một kiểm định độ nhạy đầy đủ trên cả 15 cấu hình, lặp lại qua 5 lần chia creator khác nhau (không chỉ CatBoost như thí nghiệm sơ bộ ban đầu), xác nhận thứ tự đơn điệu Bộ A ≤ Bộ B ≤ Bộ C giữ đúng cho toàn bộ 5/5 mô hình khi so sánh Spearman kiểm định trung bình — kết luận mạnh hơn đáng kể so với chỉ dựa vào một lần chia đơn lẻ. Bộ C vượt Bộ B ở cả 5/5 mô hình (ở CatBoost: trung bình Bộ C=0,4411±0,0295 so với Bộ B=0,4088±0,0346), với Bộ C cũng cho thấy độ lệch chuẩn thấp hơn và giá trị nhỏ nhất qua các seed cao hơn mốc Bộ A, trong khi giá trị nhỏ nhất của Bộ B (0,3596 ở CatBoost) lại thấp hơn mốc Bộ A cùng thuật toán (0,4020) — gợi ý tín hiệu hook không chỉ mạnh hơn trung bình mà còn ổn định hơn giữa các lần chia creator so với đặc trưng văn bản caption/hashtag. Cả ba bộ đặc trưng đều tuân theo quan hệ đơn điệu này một cách nhất quán, xác nhận giá trị dự báo thực sự tăng dần của cả văn bản lẫn hook ngoài siêu dữ liệu cơ bản, không phụ thuộc vào lựa chọn seed cụ thể. Để kiểm tra liệu văn bản và hook có bổ sung thông tin cho nhau hay không, chúng tôi đánh giá thêm một cấu hình Bộ D = Bộ B ∪ Bộ C (Mục 3.1.1): kết quả trung bình 5 seed cho thấy Bộ D **không vượt** Bộ C một cách có ý nghĩa (CatBoost: 0,4354±0,0302 so với 0,4411±0,0295), dù đạt giá trị đơn-seed cao nhất toàn bài báo tại seed=42 (0,4791) — gợi ý tín hiệu hook và văn bản caption/hashtag phần lớn trùng lặp hơn là bổ sung cho nhau trên bộ dữ liệu này. Phân tích SHAP theo nhóm cho cấu hình CatBoost + Bộ C xác định Hook là nhóm dự báo chi phối (39,2%), nhỉnh hơn Kỹ thuật Video/Nội dung (35,7%, giờ chỉ còn thời lượng video), với Thời điểm (12,6%) và Âm nhạc (12,5%) đóng góp phần nhỏ hơn.

Dựa trên chú thích hook chi tiết, nghiên cứu tiếp tục xây dựng một taxonomy hook-type theo nội dung tâm lý học gồm 7 nhóm — Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, và Social Proof [8–15] — và phân tích, cho từng ngành trong số 6 ngành nội dung của bộ dữ liệu, loại hook nào tương ứng với Viral Score mạnh nhất. Curiosity Hook — loại hook mở một khoảng trống thông tin ở đầu video, có cơ sở từ curiosity gap theory [14] — xếp hạng cao nhất ở 5/6 ngành (uplift +0,197 đến +0,435 so với trung bình ngành), và mối liên hệ này đạt ý nghĩa thống kê ở 2/6 ngành (beauty, p=0,038; health, p=0,049); ở food, ngành duy nhất mà Informational Hook xếp hạng cao nhất, dữ liệu không đủ nhóm để kiểm định. Nguyên nhân chính khiến 4/6 ngành còn lại không đạt ý nghĩa là phân bố hook-type nghiêng mạnh về Informational Hook (85,3% video), làm giảm năng lực thống kê của các nhóm còn lại. Những phát hiện này gợi ý một tín hiệu định hướng nhất quán — hook mở khoảng trống thông tin có xu hướng gắn với Viral Score cao hơn trên phần lớn ngành nội dung — với bằng chứng thống kê ở 2/6 ngành khi ước lượng bằng một codebook từ khóa rule-based, một hạn chế được thảo luận thêm dưới đây.

Hướng nghiên cứu tương lai sẽ tìm hiểu thay thế codebook từ khóa rule-based dùng cho taxonomy hook-type nội dung bằng phân loại dựa trên mô hình ngôn ngữ lớn hoặc embedding ngữ nghĩa, nhằm nắm bắt tín hiệu cảm xúc/tò mò/urgency ngụ ý không dùng từ khóa tường minh và giảm tỷ lệ gán mặc định vào Informational Hook hiện ở mức 85,3%. Một thử nghiệm sơ bộ theo hướng này — phân cụm KMeans không giám sát trên sentence embedding đa ngôn ngữ của văn bản hook, không cần từ khóa định trước lẫn nhãn người — cho thấy mối liên hệ với taxonomy rule-based có ý nghĩa thống kê (Z-score 7,9–9,0 độ lệch chuẩn trên mức ngẫu nhiên) nhưng yếu về độ lớn thực tế (Cramér's V 0,06–0,07), một phần do embedding toàn câu bắt tín hiệu ngành nội dung mạnh hơn tín hiệu tu từ (Cramér's V với ngành đạt 0,20); riêng nhóm Emotional Hook cho thấy sự tương ứng rõ rệt hơn (tỷ lệ observed/expected 1,74 trong cụm cảm xúc do KMeans phát hiện). Kết quả này nhấn mạnh sự cần thiết của một tập nhãn người để đánh giá chính xác codebook, thay vì chỉ dựa vào kiểm tra chéo tự động; kiểm định độ tin cậy liên đánh giá viên (inter-rater reliability) giữa nhãn rule-based và nhãn gán thủ công trên một mẫu con vẫn là bước cần thiết tiếp theo; mở rộng sang gán nhãn đa nhãn (multi-label) thay vì một nhãn duy nhất mỗi video, vì một hook trên thực tế có thể đồng thời mang nhiều đặc điểm tâm lý học; tìm hiểu sâu hơn tại sao Bộ D (Bộ B ∪ Bộ C, Mục 3.1.1) không vượt Bộ C một cách có hệ thống dù caption/hashtag và hook về mặt trực giác mô tả hai khía cạnh khác nhau của video — có thể cần các kỹ thuật kết hợp đặc trưng tinh vi hơn (feature selection, attention có trọng số theo nguồn) thay vì nối trực tiếp (concatenation); và xem xét liệu các mẫu hình theo ngành được xác định ở đây có khái quát hóa được sang các corpus video ngắn không phải tiếng Việt hay không.

#### Tác động xã hội và cân nhắc đạo đức

Dù giai đoạn làm mới dữ liệu đã lọc bỏ nội dung tiêu cực hoặc có hại bằng Seedance 2.0 Mini (Mục 2.2), một framework dự báo Viral Score và xác định loại hook hiệu quả nhất theo ngành vẫn tiềm ẩn rủi ro bị sử dụng sai mục đích: tối ưu hóa hook chỉ để tối đa hóa lượt xem/tương tác ("câu view") mà không quan tâm đến chất lượng hay tính trung thực của nội dung, đặc biệt khi Curiosity Hook — loại hook xếp hạng cao nhất ở 5/6 ngành — vốn dễ bị lạm dụng thành nội dung giật tít gây hiểu lầm (clickbait) nếu tách rời khỏi giá trị thông tin thực sự mà nó hứa hẹn. Chúng tôi nhấn mạnh rằng các phát hiện của nghiên cứu này nên được sử dụng như một công cụ hỗ trợ nhà sáng tạo hiểu chiến lược mở đầu nội dung hiệu quả theo ngành, không phải một công thức tối ưu hóa engagement bất chấp chất lượng nội dung hay độ chính xác thông tin. Việc bộ dữ liệu chỉ giới hạn ở sáu ngành nội dung Việt Nam và một khung thời gian thu thập cụ thể cũng có nghĩa các khuyến nghị chiến lược ở Mục 3.3 không nên được khái quát hóa máy móc sang bối cảnh văn hóa, ngôn ngữ, hoặc nền tảng khác mà không kiểm chứng lại.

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
