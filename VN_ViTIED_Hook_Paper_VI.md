# Dự Báo Điểm Lan Truyền (Viral Score) TikTok Từ Nội Dung Video Ngắn Tiếng Việt: Nghiên Cứu Tập Trung Vào Hook Trên Bộ Dữ Liệu VN-ViTIED-Hook

**Trương Công Hoàng Thanh**<sup>1</sup>

<sup>1</sup> Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn, Đại học Đà Nẵng, Việt Nam

**Email:** thanhtch.22git@vku.udn.vn

## Tóm tắt

Dự báo tiềm năng tương tác của video ngắn dựa trên nội dung công khai quan sát được là bài toán có giá trị đối với phân tích nhà sáng tạo, lập kế hoạch chiến dịch, và chiến lược nội dung. Bài báo này trình bày một framework có thể tái lập để dự báo Điểm Lan Truyền (Viral Score) TikTok, sử dụng bộ dữ liệu video ngắn tiếng Việt VN-ViTIED-Hook, được xây dựng từ bộ dữ liệu công khai ViTIED. Bộ dữ liệu được làm mới đến năm 2026 bằng cách loại bỏ các video không còn truy cập được nguồn gốc, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu tiên của mỗi video — "hook" — bao gồm bằng chứng về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Viral Score được định nghĩa là tỷ lệ tương tác có trọng số kết hợp lượt xem, lượt thích, bình luận, chia sẻ, và lưu, chuẩn hóa theo thời gian tồn tại của video.

Ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được thiết kế để tách bạch đóng góp dự báo của từng nguồn thông tin cấp nội dung: Bộ A gồm siêu dữ liệu video, thời điểm đăng, và đặc trưng âm thanh; Bộ B mở rộng Bộ A với biểu diễn TF-IDF/SVD của caption và hashtag; Bộ C mở rộng thêm 14 đặc trưng rule-based trích xuất từ 5 giây đầu video. Năm mô hình học máy — Random Forest, XGBoost, LightGBM, CatBoost, và Linear Regression — được đánh giá trên cả ba bộ đặc trưng (tổng cộng 15 cấu hình thử nghiệm) bằng kiểm định chéo phân tách theo creator (GroupKFold) nhằm tránh rò rỉ thông tin ở cấp độ creator.

Kết quả thực nghiệm trên tập kiểm định cho thấy CatBoost kết hợp Bộ C đạt hiệu năng tốt nhất, với hệ số tương quan Spearman trên tập kiểm định là 0,5326 (R²=0,251), vượt trội nhất quán so với Bộ A trên cả năm thuật toán học máy. Phân tích SHAP theo nhóm xác định nhóm Kỹ thuật Video/Nội dung (36,9%) là nhóm dự báo chi phối, tiếp theo là Chủ đề (19,0%) và Hook (18,0%), trong khi Âm nhạc (15,7%) và Thời điểm (10,4%) đóng góp phần nhỏ hơn. Dựa trên chú thích hook, nghiên cứu tiếp tục xây dựng một taxonomy hook-type có cơ sở từ codebook về shot scale của Ling và cộng sự (WebSci 2022), và phân tích loại hook nào tương ứng với Viral Score cao nhất trong từng ngành trong số 6 ngành nội dung của bộ dữ liệu (beauty, fashion, food, health, mom-and-baby, và tech-and-household). Kiểm định Kruskal–Wallis xác nhận mối liên hệ có ý nghĩa thống kê giữa hook-type và Viral Score ở 4/6 ngành, trong đó tổ hợp cỡ cảnh close-up/medium kết hợp có lời thoại cho kết quả tốt nhất ở beauty, health, mom-and-baby, và food.

**Từ khóa:** dự báo tương tác TikTok; dự báo viral score; video ngắn tiếng Việt; phân tích hook; siêu dữ liệu video; SHAP; chiến lược nội dung theo ngành nghề.

## 1. Giới thiệu

Các nền tảng video ngắn đã trở thành kênh truyền thông chủ đạo cho giao tiếp trực tuyến, giải trí, và tiếp thị qua người ảnh hưởng, trong đó TikTok chiếm vị trí đặc biệt nổi bật nhờ cơ chế phân phối nội dung dựa trên thuật toán đề xuất. Nhà sáng tạo, agency, và thương hiệu ngày càng cần các ước lượng đáng tin cậy về tiềm năng tương tác của video dựa trên nội dung công khai quan sát được, đặc biệt ở giai đoạn đầu vòng đời video khi tín hiệu lịch sử creator có thể không có sẵn, không đáng tin cậy, hoặc — xét từ góc độ chiến lược nội dung — không mang tính hướng dẫn thực tế về việc thực sự cần thay đổi gì trong video. Hai nguồn tín hiệu dự báo rộng đã được xem xét trong các nghiên cứu trước: thông tin liên quan creator, như số follower và hiệu năng lịch sử, và thông tin cấp nội dung, như siêu dữ liệu video, caption, hashtag, và thành phần nghe-nhìn của chính video.

Dự báo mức độ phổ biến của nội dung mạng xã hội đã được nghiên cứu rộng rãi trên nhiều nền tảng, với các công trình trước đây xem xét hình ảnh, video, và mô tả văn bản, ngày càng tích hợp thêm tín hiệu cấp creator như số follower và thống kê tương tác lịch sử bên cạnh đặc trưng nội dung [1–4]. Một quan sát lặp lại xuyên suốt tài liệu này là các chỉ số tương tác tuyệt đối — lượt xem, lượt thích, tỷ lệ tương tác — chịu ảnh hưởng mạnh bởi quy mô khán giả và độ phổ biến của creator, điều này có thể tạo ra so sánh và dự báo gây hiểu lầm giữa các creator có quy mô khác nhau [5]. Các nghiên cứu riêng về TikTok cũng phản ánh mối lo ngại này: một nghiên cứu đa phương thức quy mô lớn phân loại nhà ảnh hưởng TikTok theo bậc dựa trên số follower (từ Nano đến Mega) phát hiện rằng các đặc trưng cấp hồ sơ truyền thống nằm trong số các yếu tố có ảnh hưởng lớn nhất phân biệt bậc hiệu năng cao với bậc thấp hơn, cùng với các đặc trưng cấp nội dung video [4]. Một hướng khác, phân tích nội dung TikTok theo phương pháp hỗn hợp cho thấy, ngoài độ phổ biến của creator, cách quay video — cụ thể là cỡ cảnh (shot scale) và góc nhìn (point of view) — có liên hệ mang tính hệ thống với khả năng lan truyền [6]. Điều này thúc đẩy một câu hỏi nghiên cứu bổ sung mà bài báo này tập trung vào: độc lập với tín hiệu cấp creator, những đặc điểm cấp nội dung nào của video — cụ thể là những đặc điểm nào trong vài giây đầu tiên — có liên hệ mạnh nhất với tương tác cao, và câu trả lời có phụ thuộc vào ngành nội dung hay không?

Vài giây đầu tiên của video ngắn, thường gọi là "hook", đã được cả nhà sáng tạo và hướng dẫn nền tảng công nhận không chính thức là yếu tố then chốt để giữ chân sự chú ý của người xem trước khi thuật toán đề xuất đánh giá tín hiệu tỷ lệ xem hết. Tuy nhiên, phân tích có hệ thống, theo từng ngành nội dung cụ thể, về loại hook nào hiệu quả nhất vẫn còn hạn chế, một phần vì các bộ dữ liệu quy mô lớn có chú thích hook chi tiết theo từng giây chưa phổ biến rộng rãi, và càng hiếm hơn đối với nội dung video ngắn tiếng Việt cụ thể.

Nghiên cứu này giải quyết khoảng trống đó bằng VN-ViTIED-Hook, một bộ dữ liệu video ngắn tiếng Việt được xây dựng trên nền bộ dữ liệu công khai ViTIED [7]. ViTIED ban đầu được thu thập từ hơn 400 tài khoản KOL/KOC Việt Nam đã xác minh, thuộc sáu danh mục nội dung. Đối với nghiên cứu này, bộ dữ liệu được làm mới để phản ánh khả năng truy cập nội dung tính đến năm 2026 bằng cách loại bỏ các video có trang nguồn không còn truy cập được, lọc nội dung tiêu cực hoặc có hại bằng mô hình đa phương thức Seedance 2.0, và được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu mỗi video, bao gồm bằng chứng được xác minh độc lập về hình ảnh, chữ trên màn hình, lời thoại, và âm thanh. Chú thích cấp hook này cho phép cả (i) kỹ thuật đặc trưng hook rule-based cho dự báo Viral Score và (ii) một taxonomy hook-type, có cơ sở từ nghiên cứu trước đây về shot scale trong khả năng lan truyền TikTok [6], cho phân tích chiến lược nội dung theo ngành.

Đóng góp chính của bài báo gồm:

- Giới thiệu VN-ViTIED-Hook, bộ dữ liệu TikTok tiếng Việt đã làm mới và lọc nội dung, được bổ sung chú thích đa phương thức chi tiết theo từng giây cho 5 giây đầu mỗi video.
- Xây dựng một framework có thể tái lập để dự báo Viral Score TikTok từ đặc trưng cấp nội dung, không phụ thuộc creator, bao gồm một pipeline trích xuất đặc trưng hook an toàn chống rò rỉ, chuẩn hóa các schema JSON chú thích không đồng nhất.
- Thực hiện so sánh có kiểm soát của năm mô hình học máy trên ba bộ đặc trưng lồng nhau, không phụ thuộc creator (tổng 15 cấu hình), được đánh giá bằng kiểm định chéo phân tách theo creator (GroupKFold) nhằm tránh rò rỉ ở cấp creator, và diễn giải hành vi mô hình bằng SHAP theo nhóm.
- Xây dựng một taxonomy hook-type có cơ sở từ codebook về shot scale của Ling và cộng sự [6], và phân tích, cho từng ngành trong số 6 ngành nội dung của bộ dữ liệu, loại hook nào tương ứng với Viral Score mạnh nhất, cung cấp hướng dẫn chiến lược nội dung theo ngành có cơ sở kiểm định thống kê.

Phần còn lại của bài báo được tổ chức như sau. Mục 2 mô tả phương pháp luận đề xuất, bao gồm xây dựng bộ dữ liệu, định nghĩa Viral Score, kỹ thuật đặc trưng, và giao thức đánh giá. Mục 3 trình bày kết quả thực nghiệm, bao gồm so sánh đầy đủ 15 cấu hình mô hình, diễn giải bằng SHAP, và phân tích hook-type theo ngành. Cuối cùng, Mục 4 kết luận bài báo và thảo luận hướng nghiên cứu tương lai.

## 2. Phương pháp luận

### 2.1. Framework tổng thể

Framework đề xuất gồm sáu giai đoạn: (1) làm mới bộ dữ liệu và lọc nội dung, (2) chú thích hook, (3) xây dựng Viral Score, (4) kỹ thuật đặc trưng trên ba bộ đặc trưng lồng nhau, (5) huấn luyện mô hình và đánh giá phân tách theo creator, và (6) diễn giải mô hình bằng SHAP theo nhóm, tiếp theo là một phân tích hook-type theo ngành riêng, xây dựng trên chú thích hook từ giai đoạn 2.

![Overall workflow of the proposed framework](figures_md/figure1_workflow.png)

*Hình 1. Quy trình tổng thể của framework đề xuất.*

### 2.2. Bộ dữ liệu: VN-ViTIED-Hook

Nghiên cứu này xây dựng trên bộ dữ liệu công khai ViTIED [7], một corpus tương tác nhà ảnh hưởng TikTok tiếng Việt thu thập từ hơn 400 tài khoản KOL/KOC đã xác minh, thuộc sáu danh mục nội dung: beauty, fashion, food, health, mom-and-baby, và tech-and-household. Để xây dựng VN-ViTIED-Hook, ba giai đoạn xử lý bổ sung được áp dụng lên các snapshot ViTIED gốc:

1. **Làm mới khả năng truy cập.** Các video có trang nguồn không còn truy cập được tính đến năm 2026 bị loại bỏ, vì số liệu tương tác của nội dung đã bị xóa hoặc không thể truy cập không thể xác minh được so với nền tảng thực tế.
2. **Lọc an toàn nội dung.** Mô hình đa phương thức Seedance 2.0 được sử dụng để sàng lọc và loại bỏ các video chứa nội dung tiêu cực, có hại, hoặc không phù hợp khác, đảm bảo bộ dữ liệu phù hợp cho phân tích học thuật.
3. **Chú thích hook.** 5 giây đầu tiên của mỗi video còn lại được phân tích bởi một pipeline chú thích đa phương thức dựa trên LLM, sử dụng một prompt có cấu trúc đánh giá độc lập bốn phương thức — hình ảnh, chữ trên màn hình, lời thoại, và âm thanh — qua năm khoảng một giây (`0-1` đến `4-5`). Prompt chú thích áp đặt kỷ luật bằng chứng nghiêm ngặt: các phương thức được phân tích độc lập với nhau (ví dụ: không suy luận lời thoại từ chuyển động môi, và không suy luận âm thanh chỉ vì nguyên nhân hình ảnh khả dĩ của nó hiện diện), các trường không chắc chắn được để `null` thay vì đoán, và mỗi khoảng giây được chấm điểm theo một schema JSON cố định, đầy đủ, bao gồm chủ thể, vật thể, hành động, bối cảnh, cỡ cảnh, chuyển động camera, vị trí và nội dung chữ trên màn hình, lời thoại đã phiên âm kèm mức độ rõ ràng, và các mô tả âm thanh gồm sự hiện diện của giọng nói, nhạc, hiệu ứng âm thanh, và âm thanh môi trường.

**Bảng 1. Số lượng bản ghi cấp video trong VN-ViTIED-Hook sau xử lý**

| Tập dữ liệu | Số video | Số creator |
|---|---:|---:|
| Tập huấn luyện | 5.819 | 356 |
| Tập kiểm định | 1.227 | 324 |
| **Tổng** | **7.046** | **356 duy nhất** |

Trong số 324 creator ở tập kiểm định, 322 (99,4%) cũng xuất hiện trong tập huấn luyện, trong khi không có video cá nhân nào xuất hiện ở cả hai tập. Điều này phản ánh kịch bản "dự báo video mới của creator đã biết" thay vì kịch bản cold-start cho creator hoàn toàn mới, một phân biệt được thảo luận thêm ở Mục 4.

#### Xây dựng Viral Score

Viral Score đóng vai trò biến mục tiêu học có giám sát. Nó được định nghĩa là tỷ lệ tương tác có trọng số kết hợp năm tín hiệu tương tác công khai quan sát được — lượt xem, lượt thích, bình luận, chia sẻ, và lưu — chuẩn hóa theo thời gian tồn tại của mỗi video tính bằng giờ, với trọng số nhằm phản ánh nỗ lực người dùng tăng dần gắn với từng loại hành động (view: 1,0; like: 3,0; comment: 5,0; share: 7,0; save: 4,0):

$$
VS_i = \ln\left(1 + \frac{\min\left(w_v \cdot \mathrm{view}_i + w_l \cdot \mathrm{like}_i + w_c \cdot \mathrm{comment}_i + w_s \cdot \mathrm{share}_i + w_{sv} \cdot \mathrm{save}_i,\ q_{99}\right)}{\max(\mathrm{existtime}_i,\ 1)}\right). \tag{1}
$$

Trong đó, q99 biểu thị giá trị percentile-99 của tử số tương tác có trọng số, ước lượng chỉ trên tập huấn luyện và áp dụng giống hệt cho tập kiểm định (Winsorization), giúp giới hạn ảnh hưởng của một số ít quan sát mega-viral cực đoan trong khi vẫn giữ nguyên toàn bộ mẫu huấn luyện. Phép biến đổi logarit tiếp tục giảm ảnh hưởng của độ lệch phải còn lại trong phân phối. Một kiểm định độ nhạy sử dụng hai bộ trọng số thay thế — trọng số đồng đều (1,1,1,1,1) và bộ trọng số thiên về share (1,2,3,10,3) — cho ra chênh lệch tương quan Spearman tối đa 0,004 giữa các bộ trọng số, cho thấy các phát hiện được báo cáo không nhạy cảm với lựa chọn trọng số cụ thể trong phạm vi này.

Trong quá trình xây dựng target, 14,75% bản ghi tập kiểm định được phát hiện có giá trị thiếu thực sự (không phải bằng 0) ở số lượng share; các giá trị này được điền bằng trung vị của tập huấn luyện thay vì coi là 0, và được gắn cờ để kiểm toán ở các bước sau.

### 2.3. Kỹ thuật đặc trưng

Ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được xây dựng, không có đặc trưng nào phái sinh trực tiếp từ các cột tương tác (view/like/share/save/comment) vốn cấu thành nên biến mục tiêu Viral Score:

- **Bộ A** (19 đặc trưng) là đường cơ sở siêu dữ liệu nội dung, gồm thuộc tính kỹ thuật video (thời lượng, số hashtag, có/không có caption và độ dài caption), thuộc tính âm thanh (số lượt sử dụng nhạc nền và tính nguyên bản), thuộc tính thời gian (giờ đăng theo chu kỳ, ngày trong tuần, chỉ báo cuối tuần), và chủ đề nội dung one-hot trên sáu ngành trong Bảng 1.
- **Bộ B** (39 đặc trưng) mở rộng Bộ A với 20 thành phần SVD giảm chiều từ biểu diễn TF-IDF (từ vựng 500 từ, tần suất tài liệu tối thiểu 3) của caption đã làm sạch và hashtag chuẩn hóa. Bộ vector hóa và phép chiếu SVD được khớp (fit) duy nhất trên phần train của mỗi fold đánh giá và áp dụng sang phần giữ lại tương ứng, tránh rò rỉ từ vựng.
- **Bộ C** (33 đặc trưng) mở rộng Bộ A với 14 đặc trưng rule-based trích xuất từ chú thích hook mô tả ở Mục 2.2, chi tiết bên dưới.

#### Trích xuất đặc trưng Hook

Chú thích hook JSON có schema đặt tên trường không đồng nhất giữa các bản ghi — ví dụ, đối tượng audio xuất hiện dưới ít nhất bốn biến thể đặt tên khóa khác nhau (`has_music`/`music`, `has_sfx`/`sfx`, và các cặp tương tự), và đối tượng visual xuất hiện dưới hai biến thể cấu trúc khác nhau (`camera`/`shot_size` so với `camera_movement`/`shot_type`). Một lớp chuẩn hóa được xây dựng để ánh xạ mọi biến thể schema về một biểu diễn thống nhất trước khi trích đặc trưng, tránh mất dữ liệu âm thầm do lỗi truy xuất khóa.

Từ JSON đã chuẩn hóa, 12 đặc trưng nền tảng được trích bằng cách tổng hợp bằng chứng qua năm khoảng một giây: sự hiện diện của lời thoại, sự hiện diện của chữ trên màn hình, sự hiện diện của nhạc nền, hiệu ứng âm thanh, âm thanh môi trường, và giọng nói, số lần chuyển cảnh, số lần chuyển động camera, số đoạn thoại và đoạn chữ trên màn hình riêng biệt, và tổng số từ trong lời thoại đã phiên âm cùng số ký tự chữ trên màn hình. Hai đặc trưng phái sinh — tỷ lệ chuyển cảnh trên giây và số từ trung bình mỗi đoạn thoại — nâng tổng số đặc trưng hook lên 14, tất cả đều mô tả cách trình bày nội dung chứ không phải danh tính creator.

### 2.4. Mô hình và đánh giá

Năm mô hình học máy được đánh giá: Linear Regression, Random Forest, XGBoost, LightGBM, và CatBoost. Mỗi mô hình được huấn luyện trên cả ba bộ đặc trưng, tạo ra 15 cấu hình thử nghiệm. Hai giao thức đánh giá bổ sung cho nhau được sử dụng:

1. **Kiểm định chéo GroupKFold** (5 fold, phân nhóm theo tên người dùng creator) trên tập huấn luyện, đảm bảo toàn bộ video của một creator nằm trọn trong một fold duy nhất. Đây là một yêu cầu phương pháp luận chứ không phải một lựa chọn tùy ý: vì một creator có thể đóng góp nhiều video vào tập huấn luyện, một phép chia K-fold ngẫu nhiên xáo trộn thông thường có thể đặt video của cùng một creator vào cả phần train và validation trong một fold, cho phép mô hình học một phần các mẫu hình phong cách đặc trưng riêng của creator thay vì tín hiệu nội dung khái quát hóa được thuần túy, làm chỉ số kiểm định chéo nội bộ bị thổi phồng. Riêng với Bộ B, bộ vector hóa TF-IDF và phép chiếu SVD được khớp lại độc lập trong từng fold, chỉ dùng phần train của fold đó, thay vì tái sử dụng một bộ vector hóa đã khớp trên toàn bộ tập huấn luyện.
2. **Đánh giá trên tập kiểm định**, trong đó mỗi mô hình được huấn luyện trên toàn bộ tập huấn luyện và đánh giá trên tập kiểm định giữ lại, báo cáo bằng tương quan Spearman, tương quan Pearson, R², và sai số tuyệt đối trung bình (MAE). Khoảng cách tổng quát hóa (Gap) được báo cáo là hiệu số giữa Spearman GroupKFold cross-validation và Spearman kiểm định.

## 3. Kết quả thực nghiệm

### 3.1. So sánh mô hình

Bảng 2 trình bày đầy đủ 15 cấu hình thử nghiệm (5 mô hình × 3 bộ đặc trưng), xếp hạng trong từng bộ đặc trưng theo tương quan Spearman kiểm định. CatBoost kết hợp Bộ C đạt hiệu năng kiểm định tổng thể tốt nhất, với tương quan Spearman 0,5326 (R²=0,251), tiếp theo là CatBoost kết hợp Bộ B (0,5197). CatBoost xếp hạng nhất trong từng bộ đặc trưng riêng lẻ trong cả ba bộ, cho thấy đây là thuật toán ổn định nhất qua các mức độ phức tạp của bộ đặc trưng trong nghiên cứu này.

**Bảng 2. So sánh đầy đủ 15 cấu hình mô hình (đánh giá bằng GroupKFold), xếp hạng trong từng bộ đặc trưng theo Spearman kiểm định**

| Bộ đặc trưng | Hạng | Mô hình | GroupKFold CV Spearman | Spearman kiểm định | Pearson kiểm định | R² | Gap | MAE |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Bộ A | 1 | CatBoost | 0,4913 | 0,4834 | 0,4805 | 0,188 | 0,008 | 1,703 |
| Bộ A | 2 | LightGBM | 0,4678 | 0,4531 | 0,4440 | 0,139 | 0,015 | 1,747 |
| Bộ A | 3 | XGBoost | 0,4569 | 0,4338 | 0,4300 | 0,126 | 0,023 | 1,770 |
| Bộ A | 4 | Random Forest | 0,4681 | 0,4209 | 0,4078 | 0,073 | 0,047 | 1,799 |
| Bộ A | 5 | Linear Regression | 0,4192 | 0,4150 | 0,3907 | 0,147 | 0,004 | 1,784 |
| Bộ B | 1 | CatBoost | 0,4869 | 0,5197 | 0,5243 | 0,182 | −0,033 | 1,706 |
| Bộ B | 2 | LightGBM | 0,4645 | 0,4773 | 0,4806 | 0,102 | −0,013 | 1,775 |
| Bộ B | 3 | Random Forest | 0,4696 | 0,4565 | 0,4321 | 0,063 | 0,013 | 1,816 |
| Bộ B | 4 | XGBoost | 0,4585 | 0,4299 | 0,4400 | 0,056 | 0,029 | 1,823 |
| Bộ B | 5 | Linear Regression | 0,4349 | 0,4281 | 0,4181 | 0,170 | 0,007 | 1,746 |
| Bộ C | 1 | CatBoost | 0,5084 | 0,5326 | 0,5343 | 0,251 | −0,024 | 1,637 |
| Bộ C | 2 | LightGBM | 0,4856 | 0,5093 | 0,5131 | 0,223 | −0,024 | 1,651 |
| Bộ C | 3 | XGBoost | 0,4808 | 0,5019 | 0,5092 | 0,217 | −0,021 | 1,665 |
| Bộ C | 4 | Random Forest | 0,4914 | 0,5007 | 0,5040 | 0,193 | −0,009 | 1,666 |
| Bộ C | 5 | Linear Regression | 0,4256 | 0,4527 | 0,4310 | 0,182 | −0,027 | 1,734 |

Một mẫu hình đáng chú ý là sự cải thiện hiệu năng xếp hạng kiểm định khi chuyển từ Bộ A sang Bộ C. Với 4 trong 5 thuật toán — CatBoost, LightGBM, Linear Regression, và Random Forest — Spearman kiểm định tuân theo thứ tự đơn điệu Bộ A nhỏ hơn Bộ B nhỏ hơn Bộ C. XGBoost là ngoại lệ duy nhất, khi Bộ B (0,4299) cho kết quả thấp hơn nhẹ so với Bộ A (0,4338); dù vậy Bộ C vẫn là cấu hình tốt nhất của XGBoost (0,5019). Trên cả năm thuật toán, mức cải thiện từ Bộ A sang Bộ C dao động từ khoảng 0,02 (Random Forest, 0,4209 lên 0,5007) đến 0,09 (CatBoost, 0,4834 lên 0,5326), cho thấy đặc trưng hook đóng góp một tín hiệu dự báo có thể đo lường được và tương đối nhất quán ngoài siêu dữ liệu thuần túy, dù đặc trưng văn bản trung gian ở Bộ B không cải thiện được mọi thuật toán riêng lẻ.

Trên cả năm thuật toán, các mô hình cây tổng hợp (Random Forest, XGBoost, LightGBM, CatBoost) vượt trội hơn Linear Regression trên Bộ A và Bộ C, khẳng định cấu trúc phi tuyến có ý nghĩa trong mối quan hệ giữa đặc trưng cấp nội dung và Viral Score. Khoảng cách tổng quát hóa nhìn chung nhỏ và, với phần lớn cấu hình Bộ B và Bộ C, mang giá trị âm — nghĩa là hiệu năng kiểm định vượt nhẹ hiệu năng GroupKFold cross-validation. Điều này nhất quán với thực tế rằng dù GroupKFold phân tách creator nghiêm ngặt trong các fold nội bộ của tập huấn luyện, 99,4% creator ở tập kiểm định đã được quan sát trong quá trình huấn luyện (Mục 2.2), mang lại cho đánh giá kiểm định một lợi thế nhẹ mà các fold nội bộ phân tách theo creator của GroupKFold không có.

### 3.2. Diễn giải mô hình bằng SHAP

SHAP theo nhóm được tính cho CatBoost huấn luyện trên Bộ C — cấu hình tốt nhất — trên tập kiểm định, tổng hợp đóng góp của từng đặc trưng riêng lẻ vào năm nhóm cấp nội dung: Kỹ thuật Video/Nội dung (thời lượng, số hashtag, độ dài caption, có/không có caption), Chủ đề (danh mục nội dung one-hot), Hook (14 đặc trưng phái sinh từ hook), Âm nhạc (sử dụng nhạc nền và tính nguyên bản), và Thời điểm (giờ đăng và ngày trong tuần).

**Bảng 3. SHAP theo nhóm cho cấu hình CatBoost + Bộ C**

| Nhóm đặc trưng | Đóng góp SHAP (%) |
|---|---:|
| Kỹ thuật Video/Nội dung | 36,9 |
| Chủ đề | 19,0 |
| Hook | 18,0 |
| Âm nhạc | 15,7 |
| Thời điểm | 10,4 |

Kỹ thuật Video/Nội dung chi phối SHAP theo nhóm, dẫn đầu riêng lẻ bởi thời lượng video và số hashtag. Chủ đề và Hook đóng góp tỷ trọng gần bằng nhau, lần lượt 19,0% và 18,0%, đưa các đặc trưng phái sinh từ hook trở thành một trong những nhóm tín hiệu cấp nội dung mang nhiều thông tin nhất được đánh giá — tương đương về độ lớn với chính phép phân loại 6 ngành nội dung. Trong số các đặc trưng hook riêng lẻ, tổng số ký tự chữ trên màn hình trong 5 giây đầu (hook_text_char_count) là đặc trưng hook có ảnh hưởng lớn nhất, xuất hiện trong top-15 đặc trưng có ảnh hưởng lớn nhất tính riêng lẻ trên toàn mô hình.

### 3.3. Phân tích Hook-Type theo ngành nội dung

#### Xây dựng taxonomy

Taxonomy hook-type dùng trong phân tích này có cơ sở từ codebook do Ling và cộng sự phát triển [6], nhóm nghiên cứu này đã gán nhãn thủ công 400 video TikTok và xác định thực nghiệm hai thuộc tính cấp sản xuất có liên hệ mang tính hệ thống với khả năng lan truyền: (F.2) **cỡ cảnh (shot scale)** — dựa theo định nghĩa loại shot trong tài liệu film studies [8,9], video được gán nhãn close-up, medium shot, hoặc long/wide shot, trong đó close-up và medium shot xuất hiện với tỷ lệ lớn hơn ở nhóm video viral so với long/wide shot; và (F.3) **góc nhìn (point of view)** — góc nhìn thứ nhất, thứ hai, hoặc thứ ba, trong đó góc nhìn thứ hai (nhân vật nói trực tiếp với người xem trước camera) xuất hiện ở 70% video viral trong mẫu của họ so với 60% ở video non-viral.

VN-ViTIED-Hook không có nhãn point-of-view gán thủ công có thể so sánh trực tiếp với Ling và cộng sự [6]. Do đó, nghiên cứu này xấp xỉ chiều point-of-view bằng sự hiện diện của lời thoại đã phiên âm trong hook (hook_has_speech) làm đại diện gần đúng cho cách trình bày trực diện, góc nhìn thứ hai — nhất quán với chính định nghĩa của Ling và cộng sự về góc nhìn thứ hai là "nhân vật nói với người xem trước camera". Đây là một xấp xỉ, KHÔNG phải nhãn point-of-view gán thủ công chính xác, và hạn chế này được nêu rõ như một giới hạn của phân tích. Chiều cỡ cảnh được trích xuất trực tiếp từ trường shot_size ghi nhận trong chú thích hook (Mục 2.2), chuẩn hóa về bốn nhóm (close, medium, wide, pov) và tổng hợp thành một cỡ cảnh chủ đạo duy nhất cho mỗi video qua năm khoảng một giây của nó; các video không xác định được một cỡ cảnh chủ đạo rõ ràng (1,1% tập huấn luyện, thường do cỡ cảnh thay đổi nhanh trong hook) bị loại khỏi riêng phân tích này, trong khi vẫn là một phần của đặc trưng hook dùng ở Mục 3.1–3.2.

Kết hợp hai chiều này tạo ra bốn loại hook: **close/medium + có lời thoại** (cỡ cảnh thuận lợi theo Ling và cộng sự, kết hợp cách trình bày trực diện dựa trên lời thoại), **close/medium + không lời thoại** (cỡ cảnh thuận lợi nhưng không có lời thoại), **wide/mixed + có lời thoại** (có lời thoại nhưng cỡ cảnh kém thuận lợi hơn), và **wide/mixed + không lời thoại** (không đạt cả hai yếu tố). Toàn bộ mã phân loại được cung cấp trong script đính kèm.

#### Kết quả theo ngành

Toàn bộ 5.819 video tập huấn luyện đều có nhãn ngành nội dung hợp lệ trên sáu ngành trong Bảng 1; không có video nào bị loại vì "unclassified". Trong số đó, 5.756 video (98,9%) xác định được một cỡ cảnh chủ đạo và được giữ lại cho phân tích này. Phân phối kết quả nghiêng mạnh về cỡ cảnh close/medium (97,9% video đã phân loại), nhất quán với mức độ phổ biến chung của khung hình close-up và medium trong video dọc dạng ngắn, và với phát hiện của Ling và cộng sự rằng khung hình close-up/medium phổ biến ở cả nội dung TikTok viral lẫn non-viral [6].

**Bảng 4. Loại hook hiệu quả nhất theo từng ngành nội dung (tập huấn luyện, tối thiểu 30 video mỗi ô hook-type/ngành)**

| Ngành | Loại hook tốt nhất | Viral Score trung bình (tốt nhất) | n | Viral Score trung bình toàn ngành | Uplift so với trung bình ngành |
|---|---|---:|---:|---:|---:|
| Food | Close/medium + có lời thoại | 3,087 | 162 | 2,802 | +0,285 |
| Beauty | Close/medium + có lời thoại | 4,940 | 1.043 | 4,715 | +0,224 |
| Mom-and-baby | Close/medium + có lời thoại | 4,333 | 610 | 4,109 | +0,224 |
| Health | Close/medium + có lời thoại | 4,601 | 828 | 4,459 | +0,142 |
| Tech-and-household | Close/medium + không lời thoại | 3,258 | 132 | 3,171 | +0,087 |
| Fashion | Close/medium + có lời thoại | 5,331 | 821 | 5,287 | +0,044 |

Kiểm định Kruskal–Wallis được thực hiện trong từng ngành để đánh giá liệu hook-type có liên hệ có ý nghĩa thống kê với Viral Score hay không. Mối liên hệ có ý nghĩa thống kê (p<0,05) ở 4/6 ngành — mom-and-baby (p=2,21×10⁻¹⁰), beauty (p=6,81×10⁻⁶), health (p=5,65×10⁻⁵), và food (p=2,55×10⁻³) — nhưng không ở tech-and-household (p=0,604) hay fashion (p=0,234), và sự không-có-ý-nghĩa này được báo cáo rõ ràng thay vì bị che khuất bởi thứ hạng trong Bảng 4.

**Bảng 5. Kiểm định Kruskal–Wallis cho liên hệ giữa hook-type và Viral Score, theo ngành**

| Ngành | Thống kê H | Giá trị p | Có ý nghĩa ở mức 0,05 |
|---|---:|---:|---|
| Mom-and-baby | 40,268 | 2,21×10⁻¹⁰ | Có |
| Beauty | 20,247 | 6,81×10⁻⁶ | Có |
| Health | 16,216 | 5,65×10⁻⁵ | Có |
| Food | 9,106 | 2,55×10⁻³ | Có |
| Tech-and-household | 0,268 | 0,604 | Không |
| Fashion | 1,418 | 0,234 | Không |

Tổ hợp cỡ cảnh close-up hoặc medium với cách trình bày có lời thoại (narrated) là loại hook xếp hạng cao nhất ở 5/6 ngành, và mối liên hệ này có ý nghĩa thống kê ở 4 trong số đó: beauty, health, mom-and-baby, và food. Điều này nhất quán về hướng với cả hai thuộc tính mà Ling và cộng sự [6] xác định là thuận lợi cho khả năng lan truyền — cỡ cảnh close/medium và (theo cách xấp xỉ ở đây) trình bày trực diện với người xem — giờ được quan sát trong một bộ dữ liệu tiếng Việt, phân đoạn theo ngành, thay vì bộ dữ liệu đa hashtag, đa ngôn ngữ ban đầu được nghiên cứu. Tech-and-household là ngành duy nhất mà loại hook không lời thoại xếp hạng tốt nhất, dù mối liên hệ không có ý nghĩa thống kê ở ngành này, nên thứ hạng này không nên được diễn giải quá mức. Fashion cho thấy mức uplift nhỏ nhất và cũng không có ý nghĩa thống kê, gợi ý rằng hook-type có thể ít quan trọng hơn đối với ngành này so với các yếu tố cấp nội dung khác không được nắm bắt trong taxonomy này.

### 3.4. Độ nhạy Cold-Start: Holdout Phân Tách Triệt Để Theo Creator

Như đã nêu ở Mục 2.2, 99,4% creator trong tập kiểm định của đánh giá chính cũng xuất hiện trong tập huấn luyện, nghĩa là các giá trị Spearman kiểm định báo cáo ở Bảng 2 đo lường khả năng dự báo một video mới từ một creator ĐÃ được quan sát, chứ không phải hiệu năng trên creator hoàn toàn chưa từng gặp. Để định lượng mức độ chồng lấp này làm phóng đại kết quả báo cáo, chúng tôi xây dựng một holdout phân tách triệt để theo creator: gộp tập huấn luyện và tập kiểm định lại rồi chia lại ở cấp creator (80% trong số 358 creator duy nhất cho huấn luyện, 20% cho kiểm định, dùng GroupShuffleSplit), đảm bảo KHÔNG có creator nào trùng giữa hai phía. Việc chia này được lặp lại trên 5 lần chia creator ngẫu nhiên khác nhau (seed 42-46) để tránh rút ra kết luận từ một lần chia đơn lẻ có thể mang tính may rủi, và được đánh giá bằng cùng Bộ đặc trưng C và các cấu hình mô hình như ở Bảng 2.

**Bảng 6. Spearman kiểm định theo thiết lập gốc (creator chồng lấp) so với holdout cold-start phân tách triệt để theo creator (Bộ C, trung bình trên 5 lần chia creator)**

| Mô hình | Thiết lập gốc (creator chồng lấp) | Cold-start (phân tách creator), trung bình ± std | Mức giảm tuyệt đối | Mức giảm tương đối |
|---|---:|---:|---:|---:|
| CatBoost | 0,5326 | 0,4895 ± 0,0209 | 0,0431 | 8,1% |
| LightGBM | 0,5093 | 0,4615 ± 0,0330 | 0,0478 | 9,4% |
| XGBoost | 0,5019 | 0,4624 ± 0,0303 | 0,0395 | 7,9% |
| Random Forest | 0,5009 | 0,4771 ± 0,0359 | 0,0238 | 4,7% |
| Linear Regression | 0,3722 | 0,3999 ± 0,0593 | -0,0277 | -7,4% |

Với CatBoost, cấu hình hiệu năng tốt nhất, Spearman kiểm định giảm từ 0,5326 xuống 0,4895 (giảm tương đối 8,1%) khi creator được phân tách triệt để giữa huấn luyện và kiểm định. Ba mô hình tree-ensemble còn lại cho mức giảm tương đối tương tự (4,7-9,4%), trong khi Linear Regression, do bản chất không phải tree/ensemble, biến động nhiều hơn và trong mẫu này thậm chí hơi được lợi dưới thiết lập phân tách thay vì bị phạt. Độ lệch chuẩn vừa phải nhưng nhất quán giữa các lần chia creator (0,02-0,06 Spearman) cũng cho thấy một lần chia creator ngẫu nhiên đơn lẻ có thể tự nó làm dịch chuyển ước lượng một lượng đáng kể, càng củng cố giá trị của việc lặp lại phép chia thay vì chỉ báo cáo một holdout.

Kết quả này xác nhận rằng kết quả nổi bật ở Bảng 2 đo lường một bài toán dễ hơn phần nào so với dự báo cold-start hoàn toàn, dù mức suy giảm là vừa phải (dưới 10% tương đối cho mọi mô hình tree-ensemble) chứ không nghiêm trọng, và CatBoost kết hợp Bộ C vẫn là mô hình mạnh nhất dưới cả hai chế độ đánh giá. Chúng tôi báo cáo đây là một hạn chế tường minh, đã định lượng, thay vì chỉ là một lưu ý định tính, và khuyến nghị dùng Bảng 6 — chứ không chỉ Bảng 2 — khi ước lượng hiệu năng kỳ vọng trên nội dung từ các creator mà mô hình chưa từng quan sát trước đó.

## 4. Kết luận

Bài báo này trình bày một framework có thể tái lập để dự báo Viral Score TikTok từ một bộ dữ liệu video ngắn tiếng Việt đã được làm mới, lọc nội dung, và chú thích hook, VN-ViTIED-Hook, xây dựng trên nền bộ dữ liệu công khai ViTIED. Sử dụng ba bộ đặc trưng lồng nhau, không phụ thuộc creator, được đánh giá bằng kiểm định chéo phân tách theo creator (GroupKFold) trên 15 cấu hình thử nghiệm, CatBoost kết hợp bộ đặc trưng nội dung đầy đủ cộng hook (Bộ C) đạt hiệu năng kiểm định tốt nhất (Spearman = 0,5326), xếp hạng nhất trong từng bộ trong số ba bộ đặc trưng và thể hiện mẫu hình cải thiện đơn điệu Bộ A nhỏ hơn Bộ B nhỏ hơn Bộ C ở 4/5 thuật toán được đánh giá. Vì 99,4% creator trong tập kiểm định đã được quan sát trong huấn luyện, chúng tôi định lượng thêm hiệu năng dưới một holdout cold-start phân tách triệt để theo creator (Mục 3.4): Spearman kiểm định của CatBoost giảm 8,1% (từ 0,5326 xuống 0,4895) khi loại bỏ hoàn toàn chồng lấp creator — mức suy giảm vừa phải nhưng không thể bỏ qua, nên được dùng thay vì chỉ dùng con số nổi bật khi ước lượng hiệu năng kỳ vọng trên creator hoàn toàn mới. Phân tích SHAP theo nhóm xác định Kỹ thuật Video/Nội dung là nhóm dự báo chi phối (36,9%), với Chủ đề và Hook đóng góp tỷ trọng gần bằng nhau, đáng kể (lần lượt 19,0% và 18,0%).

Dựa trên chú thích hook chi tiết, nghiên cứu tiếp tục xây dựng một taxonomy hook-type có cơ sở từ codebook về cỡ cảnh và góc nhìn của Ling và cộng sự [6], và phân tích, cho từng ngành trong số 6 ngành nội dung của bộ dữ liệu, loại hook nào tương ứng với Viral Score mạnh nhất. Tổ hợp cỡ cảnh close/medium và cách trình bày có lời thoại — hai thuộc tính mà Ling và cộng sự phát hiện là thuận lợi cho khả năng lan truyền trong một mẫu TikTok tổng quát — là loại hook xếp hạng cao nhất và có ý nghĩa thống kê ở beauty, health, mom-and-baby, và food, trong khi không cho thấy liên hệ có ý nghĩa ở fashion và tech-and-household. Những phát hiện này gợi ý rằng chiến lược trình bày hook không tối ưu một cách phổ quát trên mọi danh mục nội dung, và hướng dẫn theo ngành cụ thể có thể mang tính hành động thực tế hơn cho nhà sáng tạo so với một khuyến nghị chung cho toàn nền tảng.

Hướng nghiên cứu tương lai sẽ tìm hiểu mã hóa ngữ nghĩa đầy đủ nội dung mô tả hook bằng ngôn ngữ tự nhiên thay vì chỉ đếm rule-based, thay thế đại diện point-of-view dựa trên lời thoại bằng nhãn point-of-view được xác minh thủ công hoặc tự động nhất quán với codebook gốc của Ling và cộng sự, mở rộng taxonomy thành tổ hợp đầy đủ giữa cỡ cảnh, góc nhìn, và sự hiện diện của chữ theo codebook gốc đầy đủ, thu hẹp khoảng cách cold-start được xác định ở Mục 3.4 (ví dụ qua pretraining không phụ thuộc creator hoặc meta-learning), và xem xét liệu các mẫu hình theo ngành được xác định ở đây có khái quát hóa được sang các corpus video ngắn không phải tiếng Việt hay không.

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
8. Arijon, D. (1991). Grammar of the Film Language. Silman-James Press.
9. Tsingalis, I., Vretos, N., Nikolaidis, N., & Pitas, I. (2012). SVM-based shot type classification of movie content. In Proceedings of the 2012 Mediterranean Electrotechnical Conference (MELECON).
10. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In Advances in Neural Information Processing Systems 30.
11. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785-794).
12. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In Advances in Neural Information Processing Systems 30.
13. Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. In Advances in Neural Information Processing Systems 31.
14. Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32.
15. Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. Journal of the American Statistical Association, 47(260), 583-621.
