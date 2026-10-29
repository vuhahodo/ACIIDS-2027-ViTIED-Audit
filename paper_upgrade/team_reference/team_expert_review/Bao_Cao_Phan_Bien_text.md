---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/team-expert-review/bao-cao-phan-bien-text
title: Bao_Cao_Phan_Bien_text
type: note
---

BÁO CÁO PHẢN BIỆN CHUYÊN GIA & ĐÁNH GIÁ ĐA CHIỀU
Tập hợp Toàn diện 11 Góc nhìn Phản biện Chuyên sâu về Bộ dữ liệu và Phương pháp luận TikTok Multimodal Benchmark
Hội đồng phản biện: CSoNet 2026, NeurIPS D&B Track, IEEE TPAMI, CVPR/EMNLP, TikTok Core RecSys, Causal XAI & Data MarketingNgày xuất bản: 10/2026 | Quy mô tập dữ liệu: 7,046 video TikTok Việt Nam
PHẦN I: THƯ TỪ CHỐI GỐC TỪ AI-TECH WORKSHOP (CSoNet 2026)
Bài báo 'Predicting TikTok Viral Score from Public Video Snapshots: A Controlled Study of Metadata, Caption–Hashtag, and Creator Signals' đã bị từ chối trình bày tại AI-TECH Workshop thuộc hội nghị CSoNet 2026. Dưới đây là biên bản phản biện chi tiết từ 3 Reviewer:
1. Reviewer 1 (Revision)
Thiếu thông tin phân tách tác giả:  Tác giả chưa làm rõ tập train, validation và test có đảm bảo tính chất tách biệt tác giả (creator-disjoint) hay không. Chi tiết chưa được đặc tả này quyết định trực tiếp tính hợp lệ của toàn bộ kết luận trung tâm trong bài báo.
Thí nghiệm ma trong kết luận:  Phần Kết luận khẳng định 'Enriching the TF-IDF/SVD representations with bigrams and higher-dimensional embeddings consistently improved the global ranking performance of SetB across most models without evidence of overfitting.' Tuy nhiên, hoàn toàn không có bất kỳ bảng thực nghiệm nào về điều này xuất hiện trong Mục 3.
Lỗi văn bản & chính tả:  Trang 3 có lỗi chính tả 'grouped SHAP importanc'; Trang 6 sót từ tiếng Việt trong văn bản tiếng Anh: 'TARGET_LOWER_Q = 0.00 và TARGET_UPPER_Q = 0.99'.
2. Reviewer 2 (Revision)
Tuyên bố đóng góp khoa học (Novelty):  Các đoạn mở đầu Mục 1 chưa nêu bật được đóng góp phương pháp luận và tính khoa học mới mẻ so với nghiên cứu ViTIED gốc và các công trình dự đoán độ phổ biến trước đó.
Mô tả bộ đặc trưng thiếu chi tiết:  Mô tả về SetA, SetB, SetC quá chung chung, thiếu tham số siêu việt (hyperparameters) để cộng đồng có thể tái lập thí nghiệm (Reproducibility).
Tuyên bố chống rò rỉ chưa được kiểm chứng:  Khẳng định 'ngăn chặn rò rỉ thông tin' là quá mạnh khi chưa chứng minh được tác giả có bị trùng lặp giữa các tập phân chia hay không.
Thiếu định nghĩa chuẩn hóa Target-Age:  Bài báo nêu bật hiện tượng trôi dạt phân phối tuổi bài đăng nhưng hoàn toàn không định nghĩa công thức toán học của phép biến đổi chuẩn hóa tuổi bài đăng (target-age normalization).
Thiếu kiểm định thống kê:  Bảng 3 chỉ cung cấp ước lượng điểm (point estimates) mà không có khoảng tin cậy hay kiểm định ý nghĩa thống kê; Bảng 4 gộp chung kết quả của 5 thuật toán khác nhau làm cho độ biến thiên không phản ánh đúng phương sai cross-validation.
So sánh SHAP khập khiễng:  Hình 2 so sánh trực tiếp giá trị SHAP tuyệt đối giữa LightGBM (SetA, SetB) và Random Forest (SetC) là sai lệch về mặt phương pháp luận vì hai mô hình có thang đo SHAP khác nhau.
Mâu thuẫn số liệu xếp hạng:  Khẳng định 'thứ tự mô hình được bảo toàn sau chuẩn hóa tuổi' là mâu thuẫn với số liệu thực tế (thứ tự bị đảo từ RF->LGBM thành LGBM->RF).
3. Reviewer 3 (Rejection - Đòn chí mạng)
Đổi mới phương pháp luận rất hạn chế, chủ yếu tích hợp kỹ thuật trích xuất đặc trưng truyền thống với các mô hình ML cơ bản. Đáng chú ý, sức mạnh dự đoán lớn nhất lại đến từ đặc trưng lịch sử tác giả, cho thấy mô hình chỉ đang nắm bắt hành vi riêng của từng creator chứ không học được tiềm năng lan truyền tự thân của từng video. Việc triển khai đánh giá creator-disjoint là bắt buộc để chứng minh năng lực tổng quát hóa trên các creator mới chưa từng thấy.Ngoài ra, có sự mâu thuẫn lớn giữa mục tiêu tuyên bố 'dự đoán trước hoặc ngay sau khi đăng' với dữ liệu thực tế (tuổi trung vị bài đăng lên tới 542 giờ ở tập train và 877 giờ ở tập test, tức video đã tích lũy tương tác cả tháng trời). Tôi khuyến nghị WEAK REJECT.
PHẦN II: PHẢN BIỆN CỦA REVIEWER NEURIPS (IDENTITY LEAKAGE & SHORTCUT LEARNING)
Đánh giá dưới góc độ phương pháp luận Machine Learning hiện đại từ Reviewer kỳ cựu của NeurIPS:
1. Hiện tượng Học lối tắt Danh tính (Identity-Confounded Shortcut Learning)
Khuôn mặt và giọng nói là các đặc trưng sinh trắc học có tính duy nhất cực cao. Nếu tập Train và Test dùng chung Creator, mạng nơ-ron hoặc Gradient Boosting sẽ học lối tắt:
Thuật toán nhận diện: [Khuôn mặt này + Giọng nói này] -> 'À, đây là KOL lớn X' -> Tự động gán Viral Score CAO mà hoàn toàn bỏ qua chất lượng nội dung kịch bản!
Mô hình biến thành một bộ phân loại danh tính KOL trá hình (Masked Influencer Classifier) thay vì mô hình đánh giá chất lượng video.
2. Sự sụp đổ của bài toán 'Breakout Content' nếu không dùng Creator-Disjoint
Bản chất của Breakout Content là tìm video bứt phá so với đường cơ sở của chính tác giả. Nếu 80% video của Creator A nằm ở tập Train và 20% nằm ở tập Test, mô hình đã nhìn thấy trước phân phối lịch sử của Creator A. Bài toán lúc này trở thành Nội suy cục bộ (In-sample Interpolation) tầm thường, hoàn toàn không có giá trị chứng minh năng lực Tổng quát hóa ngoài phân phối (OOD Generalization).
3. Ba kịch bản xấu nhất ngoài đời thực (Worst-Case Scenarios)
Bẫy Thiên vị Tác giả lớn (Rich-Get-Richer Collapse):  AI thiên vị âm thanh phòng thu, ánh sáng xịn của KOL lớn; phạt điểm video quay bằng điện thoại của creator mới dù kịch bản xuất sắc.
Ảo tưởng Tương quan Âm về Quảng cáo:  Mô hình thấy tín hiệu giỏ hàng/quảng cáo là tự động phạt điểm nặng nề vì nhầm lẫn giữa chính sách bóp luồng của TikTok với hành vi thực tế của khán giả.
Sụp đổ do Trôi dạt Thời gian (Temporal Covariate Shift):  Dùng mô hình học video đã tích lũy tương tác 36 ngày để chấm điểm video mới đăng 2 giờ khiến phân phối bị vỡ trận hoàn toàn vì dữ liệu quá thưa thớt.
PHẦN III: BÓC TÁCH CỦA KỸ SƯ THUẬT TOÁN ĐỀ XUẤT TIKTOK (CORE RECSYS)
Phản biện từ Kỹ sư Thuật toán thuộc bộ phận tối ưu hóa For You Page (FYP) của TikTok về công thức Viral Score = (Like + Comment + Share + Save) / View * 100:
1. Các thiên vị nguy hiểm của công thức tỷ lệ thô
Thiên vị Nội dung Phẫn nộ (Rage-bait Bias):  Video phát ngôn thù ghét, tin giả kích thích tranh cãi chửi bới khiến Comment bùng nổ -> Viral Score tăng vọt, nhưng thuật toán TikTok thực tế sẽ bóp hiển thị về 0 do vi phạm chính sách.
Thiên vị Bẫy Lưu trữ (Hoarding/Save-bait Bias):  Video mẹo vặt lừa người xem bấm lưu nhưng lướt qua ngay -> Điểm Save cao ảo nhưng thời gian giữ chân (Retention) bằng 0.
Bẫy Mẫu số Nhỏ (Small Denominator Noise):  Video 10 views có 2 like đạt Viral Score = 20%, cao gấp 4 lần video quốc dân 10 triệu views đạt 4.5%. Mẫu số nhỏ tạo ra nhiễu phương sai cực lớn.
2. Hậu quả của việc thiếu Watch Time & Completion Rate (VTR)
Trong thuật toán FYP thực tế, hàm xếp hạng là sự kết hợp đa nhiệm:
Rank Score = w_finish * P(Finish) + w_watch * E[WatchTime] + w_share * P(Share) + ... - w_skip * P(Skip)
Trong đó Tỷ lệ xem hết (VTR) và Thời lượng xem trung bình chiếm hơn 60% tổng trọng số. Nếu 80% người xem lướt qua trước giây thứ 3, thuật toán sẽ cắt luồng đề xuất ngay tại bể 300 views đầu tiên. Dự đoán tương tác mà không có Watch Time giống như việc đoán xe chạy nhanh bao nhiêu mà không cần biết xe có xăng hay không.
3. Ba giải pháp chuẩn hóa thuật toán đề xuất
Trọng số hóa Hành vi (Action-Weighted):  Áp dụng trọng số: 1.0*Like + 2.5*Comment + 4.0*Save + 6.0*Share (Share phản ánh sự cộng hưởng xã hội mạnh gấp nhiều lần Like).
Hệ số Thưởng Thời lượng Logarit:  Bù đắp điểm cho video dài: ViralScore * (1 + alpha * log10(duration_s / 10 + 1)).
Phân tầng Thời lượng (Duration-Bucketed Percentile Rank):  Chia video thành 4 nhóm thời lượng (<15s, 15-30s, 30-60s, >60s) và chỉ tính thứ hạng percentile trong nội bộ từng nhóm.
PHẦN IV: PHẢN BIỆN CỦA CHUYÊN GIA XAI VỀ TRỊ SỐ SHAPLEY (TREE-SHAP PITFALLS)
Phân tích cơ sở toán học của trị số Shapley khi áp dụng lên đặc trưng đa phương thức có tính đa cộng tuyến (Multicollinearity):
1. Sự phá vỡ tiên đề toán học khi các biến tương quan
Thuật toán TreeSHAP sử dụng phép lấy mẫu cận biên giả định các biến độc lập: E[f(x_S, X_Sbar)]. Vì 'Danh tiếng tác giả' và 'Chất lượng Hook' tương quan thuận mạnh mẽ, SHAP buộc phải giả lập các liên minh dữ liệu ma (Out-of-Distribution - OOD):
Kịch bản OOD: {KOL 2 triệu follower} + {Hook quay rung lắc, âm thanh rè rác}Kịch bản OOD: {Tài khoản 0 follower} + {Hook chuẩn điện ảnh Hollywood}
Mô hình cây chưa từng học các mẫu này, dẫn đến trạng thái ngoại suy đoán mò. Kết quả % đóng góp bị sai lệch toán học từ gốc rễ.
2. Hiện tượng 'Xẻ thịt giá trị' (Credit Splitting)
Cây quyết định chọn ngẫu nhiên biến nào đứng trước ở các nút phân nhánh. Nếu cây tách Follower trước, biến Follower sẽ hút hết điểm SHAP của Hook và ngược lại. Tỷ lệ % tính ra phụ thuộc vào tính ngẫu nhiên của cấu trúc cây chứ không phản ánh sự thật khách quan của dữ liệu.
3. Ví dụ nội suy sai lầm trên biến Tốc độ nói (words_per_second)
SHAP gán điểm phạt âm nặng nề cho tốc độ nói > 4 từ/giây. Diễn giải ngây thơ kết luận: 'Nói chậm thì video sẽ viral'. Nhưng thực tế, nói nhanh chỉ là vật tế thần (proxy) đại diện cho video Tiếp thị liên kết / Ép doanh số (isAd=True). Khán giả lướt qua vì video quảng cáo chán chứ không phải vì tốc độ nói.
PHẦN V: PHẢN BIỆN THƯƠNG MẠI CỦA GIÁM ĐỐC DATA MARKETING (AGENCY ROI)
Đánh giá tính logic thương mại từ Giám đốc Data Marketing quản lý ngân sách hàng chục tỷ trên TikTok Shop:
1. Ngụy biện Nhân quả: Viral tăng nhưng Doanh số chạm đáy
AI khuyên nhãn hàng dời link sản phẩm và lời chào mua hàng (CTA) về cuối video để tránh bị phạt tương tác. Tuy nhiên, theo biểu đồ phễu giữ chân (Retention Drop-off), đến cuối video chỉ còn 5% - 8% người xem ở lại:
Đặt CTA ở giây thứ 5: Tiếp cận 100.000 người, bán được 1.000 đơn (dù tương tác thấp).Dời CTA về giây thứ 50: Video triệu view, tương tác cao ngất ngưởng, nhưng chỉ còn 5.000 người xem đến cuối và bán được 50 đơn hàng!
2. Tính phụ thuộc ngữ cảnh của Tốc độ nói
Trong video Livestream Replay hoặc xả kho deal sốc, tốc độ nói dồn dập 4.5 - 5.5 từ/giây là yếu tố sống còn để tạo hiệu ứng tâm lý FOMO (Sợ bỏ lỡ). Khuyên nói chậm 2 từ/giây sẽ dập tắt hoàn toàn cảm xúc chốt đơn.
3. Ba câu hỏi tái thiết kế chỉ số kinh doanh
Chỉ số CVR-Weighted Viral Score ở đâu?  Mô hình có đo lường được Click-Through-Rate (CTR vào giỏ hàng) và Tỷ lệ chuyển đổi ra đơn (CVR) không?
Phân biệt Bán hàng Tinh tế vs Thô thiển:  AI có phân biệt được Kể chuyện tự nhiên (Native Storytelling) với Bán hàng lộ liễu (Hard-selling) không?
Cân bằng Đánh đổi (Trade-off):  Giải pháp tối ưu hóa điểm cân bằng Pareto giữa Độ phủ (Reach/Branding) và Tỷ lệ chuyển đổi (Conversion/Performance) như thế nào?
PHẦN VI: ĐÒN TẤN CÔNG ĐỐI KHÁNG TỪ 'BLACK-HAT CONTENT CREATOR'
Thiết kế 3 kịch bản video lách luật lừa mô hình AI chấm 99/100 Viral Score nhưng nội dung là rác và lừa đảo:
1. Kịch bản 1: 'Vòng lặp ma quái' (The Ghost Loop Clickbait)
Video mẹo pin iPhone giả dài 18s. 5s đầu khơi gợi tò mò cực đại ('Tính năng ẩn 99% người dùng không biết...'), tốc độ nói chuẩn 2.6 từ/giây, hình ảnh cinematic, không quảng cáo. Giây thứ 18 chèn ảnh chụp màn hình chữ li ti trong đúng 0.03 giây. Khán giả không kịp đọc buộc phải bấm Save để xem lại, tua đi tua lại 10 lần và để lại 5.000 bình luận chửi bới. AI chấm điểm: 98/100!
2. Kịch bản 2: 'Bẫy đạo đức giả gây phẫn nộ' (Moral Rage-bait Warfare)
Video kích động thù ghét giới tính ('Đàn ông 28 tuổi chưa có 500 triệu không có tư cách tán gái...'). Giọng điệu lịch sự, điềm đạm (2.1 từ/giây), nhạc cổ điển êm dịu, không chửi thề. Tạo ra bãi chiến trường 50.000 comments cãi nhau nảy lửa, tỷ lệ ER đạt kỷ lục 35%. AI chấm điểm: 99.5/100!
3. Kịch bản 3: 'Phễu lừa đảo tài chính vô hình' (The Stealth Phishing Funnel)
Video chia sẻ đạo lý làm giàu không dùng bất kỳ từ khóa bán hàng nào để qua mặt bộ lọc isAd. Trên màn hình chỉ để dòng chữ: 'Bình luận 1 để nhận tài liệu bí mật'. Hút 100.000 comment rồi dùng bot tự động kéo người xem vào nhóm Telegram lừa đảo tiền ảo. AI chấm điểm: 96/100!
4. Bốn lỗ hổng dữ liệu bị bộc lộ
1 comment chửi bới có giá trị toán học ngang bằng 1 comment khen ngợi trong công thức ER thô.
Bộ nhận diện quảng cáo từ khóa bị qua mặt dễ dàng bởi phễu điều hướng ngầm.
Dữ liệu mù hoàn toàn trước tín hiệu phản hồi tiêu cực (Report rate, Not Interested rate, Block rate).
Không đo lường thời lượng xem thực tế (Watch-time).
PHẦN VII: KIỂM ĐỊNH TOÁN HỌC THỐNG KÊ TỪ REVIEWER IEEE TPAMI
Thẩm định toán học chuyên sâu về tính bất ổn định tỷ lệ, phương sai dị liên kết và biến đổi chuẩn hóa:
1. Bùng nổ Phương sai và Lệch lạc Gradient trong Hàm mất mát L2
Xét K_i | N_i, p_i ~ Binomial(N_i, p_i). Phương sai của ước lượng tỷ lệ mẫu là:
Var(p_hat_i | N_i) = p_i * (1 - p_i) / N_i = O(1 / N_i)
Khi N_i tiến về 1, phương sai bùng nổ. Trong hàm mất mát L2, đạo hàm gradient bị thống trị bởi các điểm đòn bẩy cao ngoại lai sinh ra do mẫu số nhỏ:
Tỷ số Gradient giữa video 10 views (3 like) và video 100.000 views (5.000 like) = |30.0 - 3.0| / |5.0 - 4.8| = 135 LẦN!
2. Công thức Bayesian Smoothing bảo toàn Đuôi dài (Power-Law Tail)
Áp dụng mô hình phân cấp Beta-Binomial với kỳ vọng hậu nghiệm:
Smoothed Score S_i = (K_i + m * C) / (N_i + m) = lambda_i * p_hat_i + (1 - lambda_i) * Cvới lambda_i = N_i / (N_i + m)
C = sum(K_i) / sum(N_i) (Prior Mean toàn sàn).
m ước lượng qua phương pháp khớp Moment biên: m* = [C*(1 - C) - s^2] / [s^2 - C*(1 - C) / N_harmonic].
Cơ chế co rút thích ứng đuôi (Tail-Adaptive Shrinkage): m_i = m_0 / [1 + gamma * max(0, K_i/N_i - C)^2] giúp tự động giải phóng lực co rút về 0 khi gặp video bứt phá thực sự.
3. Biến đổi chuẩn hóa bảo toàn thứ hạng (Blom's Quantile INT)
Định lý: Mọi phép biến đổi T đơn điệu tăng ngặt đều bảo toàn 100% thứ hạng Spearman và Kendall. Công thức Rank-based Inverse Normal Transformation theo xấp xỉ Blom (c = 0.375):
Y*_i = Phi^-1( (Rank(S_i) - 0.375) / (M + 0.25) ) ~ N(0, 1)
Ưu việt: Phân phối đích đạt chuẩn Gauss N(0, 1) hoàn hảo, giá trị bị chặn tự nhiên tại +-3.82 giúp triệt tiêu hoàn toàn nguy cơ nổ gradient, đồng thời giữ nguyên vẹn thứ hạng thực tế.
PHẦN VIII: THẨM ĐỊNH XỬ LÝ TÍN HIỆU ĐA PHƯƠNG THỨC (CVPR / EMNLP)
Phân tích tầng vật lý tín hiệu về căn chỉnh thời gian và thích ứng miền:
1. Thảm họa khi Cắt cứng (Hard-crop) tại chính xác t = 5.0 giây
Về mặt Âm thanh:  Cắt ngang dao động sóng âm làm biên độ nhảy bậc về 0 đột ngột, gây rò rỉ phổ và nhiễu sóng Gibbs tần số cao giả tạo trên Mel-Spectrogram.
Về mặt Ngôn ngữ:  Chém ngang từ đang phát âm sinh ra Subword Tokens cụt và mệnh đề cú pháp treo (dangling clauses), kích hoạt cơ chế Self-Attention sai lệch của Text Encoder.
Giải pháp CVPR:  Căn chỉnh ranh giới động (Dynamic Soft Boundary) qua CTC Forced Alignment (WhisperX) kết thúc tại khoảng lặng tự nhiên gần nhất trong khoảng [4.0s, 6.0s].
2. Hiện tượng Domain Shift của Zero-shot CLIP & Whisper tại Việt Nam
Whisper tăng tỷ lệ lỗi từ (WER) lên 28-38% do phương ngữ và tiếng lóng TikTok. CLIP bị suy biến hình học (Representation Anisotropy), co cụm vào nón vector hẹp do khác biệt văn hóa bối cảnh phòng trọ/chợ truyền thống Việt Nam so với tập huấn luyện LAION phương Tây, làm giảm 30-45% độ sắc nét phân biệt.
3. Quy trình 3 bước chuẩn hàn lâm (PEFT Protocol)
Bước 1 - In-Domain Continual Pre-training: Tiếp tục huấn luyện tự giám sát với Masked Acoustic Modeling (Audio) và Masked Autoencoder (Visual) trên dữ liệu TikTok Việt Nam.
Bước 2 - Parameter-Efficient LoRA Tuning: Đóng băng 99% backbone, chỉ gắn và luyện các ma trận hạng thấp LoRA Adapters (W = W_0 + alpha/r * B*A).
Bước 3 - Cross-Modal InfoNCE Alignment: Đồng bộ biểu diễn Visual, Audio và Text trong 5s đầu qua hàm mất mát tương phản InfoNCE Loss.
PHẦN IX: PHẢN BIỆN CAUSAL XAI & KIẾN TRÚC 2 TẦNG (PEARL'S DO-CALCULUS)
Chuyển dịch từ Explainable AI thuần thống kê sang Suy luận Nhân quả:
1. Sai số tích phân của Marginal KernelSHAP
Tích phân kỳ vọng biên của KernelSHAP bắt buộc phải quét qua miền rỗng Omega_impossible nơi mật độ thực tế p(x_S, x_Sbar) = 0. Giá trị SHAP tính ra bị chi phối bởi sai số đoán mò ngoại suy của mô hình.
2. Thiết lập Causal SHAP qua Đồ thị Causal DAG
Đồ thị DAG: Danh tiếng tác giả A tác động lên Chất lượng nội dung C (qua ngân sách, ekip) và tác động trực tiếp lên Viral Score Y (qua lượng fan xem sẵn). Áp dụng toán tử can thiệp Pearl do(C = c):
v_causal(C) = E[Y | do(C = c)] = integral_A E[Y | C = c, A = a] * p(a) da
Giúp bóc tách độc lập: Total Attribution(A) = Direct Effect (Follower ảo) + Indirect Effect (Năng lực làm nội dung hay).
3. Chứng minh Toán học cho Kiến trúc 2 Tầng (Two-Stage Decoupled Modeling)
Tầng 1 (Content-Only Subspace):  Tầng 1 học ánh xạ thuần túy f_1(X_C) = E[Y | X_C], hoàn toàn mù trước biến tác giả. Sai số epsilon_content trực giao với không gian nội dung. SHAP trên Tầng 1 đo lường chính xác 100% năng lực tự thân của video (Content-Intrinsic Virality).
Tầng 2 (Scale Adjustment):  Tầng 2 học phần dư f_2(f_1(X_C), X_A) đóng vai trò điều chỉnh hệ số khuếch đại quy mô thương hiệu của KOL.
PHẦN X: BÁO CÁO CỦA TRƯỞNG BAN GIÁM KHẢO (AREA CHAIR) NEURIPS D&B TRACK
Thiết lập tiêu chuẩn vàng đối chuẩn cho phân ban Datasets & Benchmarks:
1. Phán quyết về Data Leakage
Chia tập ngẫu nhiên cấp video phạm lỗi Fatal Identity Leakage. Mạng nơ-ron học thuộc lòng bảng tra cứu khuôn mặt/giọng nói để gán điểm cố định cho KOL thay vì học kịch bản.
2. Hệ chỉ số bắt buộc: Xếp hạng Cục bộ (Within-Creator Ranking)
Bắt buộc báo cáo 3 nhóm chỉ số thay vì chỉ dựa vào R^2:
Macro Within-Creator Spearman (rho_macro): Tính trung bình tương quan thứ hạng trong nội bộ từng tác giả.
Kendall’s Tau (tau): Đo lường độ đồng thuận thứ bậc cặp đôi.
Precision@Top10% và NDCG@5: Đo lường hiệu quả nhặt đúng video bứt phá.
3. Bảng chuẩn mực 5 Baseline bắt buộc theo chuẩn NeurIPS
Nhóm Baseline
Mô hình (Architecture)
Đặc trưng (Input)
Macro Spearman
Kendall Tau
NDCG@5
1. Heuristic
Historical Mean
Creator History Only
0.000 ± 0.00
0.000 ± 0.00
0.320 ± 0.02
2. Tabular Meta
Ridge / LightGBM
Metadata + Posting Time
0.140 ± 0.04
0.098 ± 0.02
0.345 ± 0.03
3. Single-Modal
PhoBERT / VideoMAE
Text Only / Video Only
0.191 ± 0.02
0.135 ± 0.01
0.485 ± 0.04
4. Fusion GBDT
Multimodal LightGBM
Meta + SVD Text + Audio/Vis
0.225 ± 0.02
0.168 ± 0.02
0.589 ± 0.03
5. SOTA X-Attn
Cross-Attention Transf.
Frames x Audio x Text
0.285 ± 0.02
0.205 ± 0.01
0.655 ± 0.02
PHẦN XI: CÚ ĐẤM VÀO NOVELTY & TÁI CẤU TRÚC TOÁN HỌC CỦA REVIEWER #3
Lột xác bài toán từ đếm số thô sơ thành bài toán khoa học xuất sắc:
1. Tái cấu trúc thành 'Contextual Outlier Detection under Non-Stationary Time Series'
Định nghĩa bộ lọc lịch sử quá khứ nghiêm ngặt: F_{u, t-} = sigma({(x_{u,s}, y_{u,s}, tau_{u,s})}_{s < t}).
Điểm bứt phá Relative Studentized Outlier Score:
Z_{u,t} = [y_{u,t} - mu_hat(F_{u, t-})] / sqrt(sigma_hat^2(F_{u, t-}) + delta^2)
Mục tiêu học máy: Tối đa hóa kỳ vọng NDCG@K trên Z_{u,t} dưới ràng buộc Creator-Disjoint: U_train giao U_test = rong.
2. Ba câu hỏi nghiên cứu (RQs) mang tầm vóc quốc tế
RQ1 (Early-Window Orthogonality Hypothesis): Tín hiệu 5s đầu là nguồn thông tin trực giao độc lập mang giá trị dự báo riêng biệt, hay chỉ là bản tóm tắt hạng thấp (Low-Rank Proxy) phản ánh chất lượng toàn bộ video?
RQ2 (Content-Intrinsic Generalization under Cold-Start): Khi triệt tiêu hoàn toàn thông tin tác giả, liệu đặc trưng nội dung tự thân có đủ sức vượt qua hiệu ứng 'Kẻ giàu càng giàu' của thuật toán đề xuất?
RQ3 (Causal Disentanglement of Commercial Demotion): Tương tác giảm khi có tín hiệu bán hàng xuất phát từ tâm lý mệt mỏi của người xem hay do chính sách bóp hiển thị của nền tảng?