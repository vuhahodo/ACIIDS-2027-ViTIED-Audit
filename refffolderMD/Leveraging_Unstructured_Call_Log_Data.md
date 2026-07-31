# Leveraging Unstructured Call Log Data for Customer Churn Prediction
## (Tận dụng dữ liệu nhật ký cuộc gọi phi cấu trúc để dự đoán rời bỏ khách hàng)

**Nguồn:** Preprint submitted to Elsevier

**Từ khóa:** Customer Retention (Giữ chân khách hàng), Churn Prediction (Dự đoán rời bỏ), Personality Mining (Khai thác đặc điểm tính cách), Call Log Analysis (Phân tích nhật ký cuộc gọi), Interpretable Machine Learning (Học máy có thể diễn giải)

---

## Tóm tắt (Abstract)

Giữ chân khách hàng là yếu tố quan trọng trong ngành dịch vụ tài chính. Học máy đã được tích hợp vào phân tích dữ liệu khách hàng để dự đoán rủi ro rời bỏ (churn). Dù đạt được thành công, các phương pháp hiện có chủ yếu chỉ sử dụng dữ liệu có cấu trúc (structured data), ví dụ: nhân khẩu học và lịch sử tài khoản. Khai thác dữ liệu phi cấu trúc (unstructured data), ví dụ: tương tác của khách hàng, có thể tiết lộ nhiều thông tin chi tiết hơn nhưng chưa được tận dụng đầy đủ. Trong nghiên cứu này, nhóm tác giả đề xuất một mô hình dự đoán churn khách hàng sử dụng dữ liệu phi cấu trúc — chính là nội dung lời nói trong các cuộc gọi điện thoại. Nhóm đã thu thập bộ dữ liệu quy mô lớn từ trung tâm cuộc gọi với **hai triệu cuộc gọi từ hơn hai trăm nghìn khách hàng** và tiến hành thực nghiệm mở rộng. Kết quả cho thấy mô hình có thể dự đoán chính xác rủi ro churn của khách hàng và tạo ra những insight có ý nghĩa bằng học máy có thể diễn giải kết hợp với đặc điểm tính cách (personality traits) và phân khúc khách hàng. Nhóm tác giả cũng thảo luận cách những insight này có thể giúp nhà quản lý xây dựng chiến lược giữ chân khách hàng tùy chỉnh theo từng phân khúc.

---

## 1. Giới thiệu

Quản lý quan hệ khách hàng (CRM) luôn là chức năng kinh doanh cốt lõi của mọi công ty. Trong các thành phần của CRM, tăng cường sự gắn kết và lòng trung thành của khách hàng là một trong những nhiệm vụ khó khăn nhất. Mặc dù thu hút khách hàng mới và giữ chân khách hàng đều quan trọng, nghiên cứu trước đây [17] đã chỉ ra rằng việc thu hút một khách hàng mới thường tốn kém gấp **5 lần** so với giữ chân khách hàng hiện tại. Vì chi phí thu hút khách hàng cao, các doanh nghiệp đã thành lập thường tập trung nhiều hơn vào giữ chân khách hàng.

Trong bối cảnh giữ chân khách hàng, dự đoán rủi ro churn là nhiệm vụ quan trọng. Mỗi phần trăm cải thiện độ chính xác dự đoán churn có thể mang lại khoản tiết kiệm doanh thu đáng kể — điều này đặc biệt đúng với ngành dịch vụ tài chính, nơi mỗi khách hàng có thể đóng góp lợi nhuận lớn trong khi mức độ gắn kết và trung thành tương đối thấp [42].

Trong thời đại số này, các công ty đã dựa nhiều vào phân tích dữ liệu để dự báo churn. Tuy nhiên, sự thiếu minh bạch và khả năng diễn giải (interpretability) của các mô hình học máy đã hạn chế việc áp dụng rộng rãi và trở thành mối quan tâm ngày càng lớn [1, 42]. Trong nghiên cứu này, nhóm xây dựng một mô hình dự đoán ensemble tích hợp các kỹ thuật học máy có thể diễn giải để phân tích dữ liệu đa tầng (multi-stacking) cho dự báo churn và giữ chân khách hàng, áp dụng được cho cả ngành dịch vụ tài chính và các ngành khác.

Quyết định churn của khách hàng dịch vụ tài chính có thể liên quan đến nhiều yếu tố: nhân khẩu học, hành vi, trạng thái cảm xúc, v.v. Các đặc trưng (features) hiện có của mô hình dự đoán churn chủ yếu bắt nguồn từ dữ liệu nhân khẩu học (giới tính, tình trạng việc làm, trình độ học vấn...), dữ liệu giao dịch (quyết định đầu tư, mua bảo hiểm...), dữ liệu mạng xã hội (cố vấn tài chính, tài khoản chung...), và dữ liệu hành vi khác. Hầu hết các đặc trưng này là dữ liệu có cấu trúc dạng bảng, do dễ thu thập trực tiếp từ cơ sở dữ liệu thương mại. Tuy nhiên, qua phân tích tương quan thực nghiệm giữa các đặc trưng có cấu trúc này với churn, nhóm quan sát thấy hệ số tương quan khá thấp (xem Bảng 7), cho thấy chỉ dùng đặc trưng có cấu trúc sẽ không đảm bảo hiệu suất dự báo thỏa đáng. Điều này thúc đẩy nhóm xem xét các đặc trưng từ dữ liệu phi cấu trúc.

Quá trình nhận thức khi ra quyết định churn rất phức tạp và bị ảnh hưởng bởi nhiều chỉ báo. Ví dụ, trạng thái cảm xúc của khách hàng có liên hệ chặt chẽ với quyết định churn, được phản ánh qua nhiều yếu tố từ mức độ hài lòng với sản phẩm/dịch vụ đến cảm xúc và ý kiến cá nhân. Mặc dù dữ liệu giao tiếp cơ bản từ trung tâm dịch vụ khách hàng (như tần suất, thời lượng cuộc gọi) đã được tích hợp vào mô hình dự đoán churn trong ngành viễn thông [55], thông tin tương tác này vẫn được sử dụng hạn chế (chủ yếu dưới dạng đặc trưng có cấu trúc), chỉ cải thiện độ chính xác dự đoán ở mức nhỏ. Nội dung của giao tiếp — dữ liệu phi cấu trúc — vẫn chưa được khai thác đầy đủ để nắm bắt insight khách hàng chi tiết hơn.

Từ góc độ phương pháp luận, các nhà nghiên cứu đã khảo sát nhiều kỹ thuật feature engineering với nhiều cách trích xuất và xếp chồng (stacking) khác nhau. Tuy nhiên, sự cải thiện thêm về độ chính xác dự báo dường như bị giới hạn. Hơn nữa, các đặc trưng dạng bảng thường chỉ chiếm khoảng **20%** dữ liệu khách hàng có sẵn trong một tổ chức điển hình, trong khi **80%** còn lại là thông tin phi cấu trúc [46] — ví dụ: giao tiếp qua điện thoại, email, tin nhắn, và các kênh mạng xã hội.

Trong những năm gần đây, khai thác nội dung kết hợp với xử lý ngôn ngữ tự nhiên (NLP) trên dữ liệu phi cấu trúc đã đưa mô hình hóa dự đoán tiến xa hơn, cho kết quả rất hứa hẹn [48], ví dụ như khai thác ý kiến (opinion mining) và phân tích cảm xúc (sentiment analysis) [39]. Tuy nhiên, các trạng thái cảm xúc chi tiết hơn của khách hàng so với điểm số cảm xúc đơn thuần vẫn chưa được khai thác đầy đủ — đây là khoảng trống nghiên cứu và là động lực cho nghiên cứu này.

### Ba câu hỏi nghiên cứu:

1. Có bằng chứng nào cho thấy dữ liệu phi cấu trúc hữu ích cho dự đoán churn khách hàng không?
2. Những phương pháp và kỹ thuật nào phù hợp để tận dụng dữ liệu phi cấu trúc này cho mô hình dự đoán churn?
3. Hồ sơ và đặc điểm của khách hàng có rủi ro churn cao là gì, và làm thế nào để giữ chân họ?

Nhóm tác giả tận dụng các đặc trưng văn bản trích xuất từ nhật ký cuộc gọi khách hàng cùng với dữ liệu kinh doanh khác từ đối tác trong ngành — một công ty quản lý quỹ hưu trí (Superannuation) — để tăng cường mô hình dự đoán churn.

### Bốn đóng góp chính của nghiên cứu:

1. Theo hiểu biết của nhóm, đây là một trong những nỗ lực đầu tiên kết hợp khai thác văn bản phi cấu trúc với khai thác dữ liệu có cấu trúc và học máy có thể diễn giải cho dự đoán churn trong dịch vụ tài chính.
2. Chứng minh rằng việc tận dụng dữ liệu phi cấu trúc và học máy có thể diễn giải có thể nắm bắt phổ sở thích khách hàng toàn diện cho dự đoán churn. Mô hình đã được kiểm thử đầy đủ trên bộ dữ liệu thực tế quy mô lớn với hai triệu cuộc gọi từ hơn hai trăm nghìn khách hàng.
3. So sánh nhiều kỹ thuật khai thác văn bản để tìm phương pháp phù hợp, khám phá ba cách biểu diễn đặc trưng văn bản và đặc biệt là đặc điểm tính cách (personality traits).
4. Có thể là một trong những nghiên cứu đầu tiên sử dụng học máy có thể diễn giải trong dự đoán churn — cho phép đánh giá tầm quan trọng của đặc trưng không chỉ ở cấp độ toàn mẫu mà còn ở cấp độ phân khúc khách hàng và thậm chí từng khách hàng cá nhân.

### Cấu trúc bài báo:

- **Phần 1:** Giới thiệu chủ đề và bối cảnh hiện tại trong lĩnh vực dịch vụ tài chính, tập trung vào giữ chân khách hàng
- **Phần 2:** Tổng quan tài liệu về dự đoán churn khách hàng, tập trung vào các phương pháp khai thác văn bản gần đây
- **Phần 3:** Mô tả mô hình với chi tiết kỹ thuật về khai thác dữ liệu phi cấu trúc và thuật toán học máy có thể diễn giải
- **Phần 4:** Thực nghiệm mở rộng để đánh giá phương pháp đề xuất sử dụng bộ dữ liệu kinh doanh riêng tư, thảo luận insight kinh doanh
- **Phần 5:** Kết luận và định hướng nghiên cứu tương lai

---

## 2. Tổng quan tài liệu (Literature Review)

### 2.1. Dự báo churn khách hàng

Phân tích dữ liệu lớn (big data analytics) đóng vai trò quan trọng trong hệ thống thông tin kinh doanh [20], thu hút nhiều nỗ lực nghiên cứu từ cả học thuật lẫn công nghiệp, tập trung chủ yếu vào phân tích khách hàng bằng dữ liệu lớn [27]. Hệ thống hỗ trợ quyết định chiến lược cho giữ chân khách hàng là chìa khóa quan trọng nhất cho thành công kinh doanh.

Các phương pháp dự báo churn hiện có đã sử dụng nhiều thuật toán học máy để tăng độ chính xác dự đoán [5]. Hầu hết các mô hình này chỉ sử dụng dữ liệu có cấu trúc [51]. Một số đã đạt kết quả tốt với thuật toán dựa trên cây (tree-based) và phương pháp mạng nơ-ron gần đây [22].

Có nhiều nỗ lực [11] tích hợp dữ liệu trung tâm cuộc gọi khách hàng vào hệ thống hỗ trợ quyết định [55]. Tuy nhiên, các khung (framework) hiện đại nhất hiện nay chỉ tập trung sử dụng dữ liệu dạng bảng, ví dụ: tổng số cuộc gọi, thời lượng cuộc gọi [21]. Thực tiễn phổ biến này chủ yếu do chi phí cao để thu thập và lưu trữ dữ liệu phi cấu trúc (ví dụ: bản ghi văn bản của cuộc gọi, nội dung chat), cùng với các lo ngại về quyền riêng tư và đạo đức khách hàng.

Trong lĩnh vực dịch vụ tài chính, dự báo churn khách hàng đã được nghiên cứu rộng rãi bằng nhiều thuật toán học máy, đặc biệt trong ngành ngân hàng [4]. Một trong những thuật toán phổ biến và hiệu quả nhất là support vector machines, đặc biệt với dữ liệu mất cân bằng của khách hàng thẻ tín dụng [15]. Các thuật toán dựa trên cây tiên tiến hơn cũng đã được thử nghiệm trên dữ liệu khách hàng ngân hàng điện tử [25] với kết quả tích cực. Một phương pháp lai kết hợp k-Reverse-Nearest Neighborhood và One-Class Support Vector Machine (OCSVM) cũng đã được áp dụng [49].

Xét riêng ngành Superannuation (quỹ hưu trí), chiến lược giữ chân khách hàng thường được xây dựng bằng hệ thống hỗ trợ quyết định sử dụng phương pháp định tính (khảo sát khách hàng, nhóm tập trung). Gần đây, phân tích dữ liệu lớn và kỹ thuật feature engineering đã được áp dụng trong ngành này để giữ chân khách hàng [9], tuy kết quả không khác biệt đáng kể giữa các thuật toán được thử nghiệm — cho thấy các phương pháp này không thể cải thiện thêm chỉ từ góc độ thuật toán khi dùng cùng loại dữ liệu có cấu trúc. Nhóm tác giả lập luận rằng dữ liệu phi cấu trúc, vốn tiết lộ các khía cạnh khác của insight khách hàng, có thể được sử dụng để tăng độ chính xác dự đoán.

### 2.2. Phân tích văn bản lớn (Big text analytics)

Phân tích văn bản lớn đã được chứng minh hiệu quả trong nhiều trường hợp kinh doanh, đặc biệt trong việc đánh giá sự linh hoạt (agility) và gắn kết của khách hàng qua đánh giá trực tuyến [58]. Trong lĩnh vực dịch vụ tài chính, các nhà nghiên cứu đã thử nghiệm nhiều kỹ thuật cho phân tích cảm xúc dựa trên phản hồi khách hàng và bài đăng mạng xã hội [57]. Một mô hình lai kết hợp phân tích cảm xúc cấp độ khái niệm (concept-level sentiment) và phân tích khái niệm hình thức mờ (fuzzy formal concept analysis) đã được đề xuất để phân loại ý kiến từ khiếu nại của khách hàng [38].

Trong lĩnh vực giữ chân khách hàng, các nhà nghiên cứu đã xem xét cảm xúc dựa trên văn bản từ email khách hàng để tăng cường dự đoán churn và đạt kết quả tốt [12]. Nhóm tác giả tin rằng có thông tin từ vựng phong phú hơn được mang bởi các từ và cụm từ được khách hàng nói trực tiếp, thay vì chỉ phân loại nhị phân tích cực/tiêu cực đơn giản.

**Bảng 1 — Các phương pháp khai thác văn bản hiện có trong nghiên cứu khách hàng**

| Bài báo | Đặc trưng | Phương pháp |
|---|---|---|
| **Bài báo này** | Hồ sơ cơ bản, LIWC, TF-IDF, Word2Vec, Đặc điểm tính cách | Mô hình dự đoán ensemble đa tầng với XGBoost, Logistic Regression, Gaussian Naive Bayes, Random Forest. Học máy có thể diễn giải với SHAP-MRMR+. |
| [57] | Điểm cảm xúc, SentiStrength | Phân cụm K-Means |
| [58] | TF-IDF | Độ tương đồng từ khóa ngữ nghĩa dựa trên SVD |
| [39] | TF-IDF, Điểm cảm xúc (SenticNet3) | Phân tích khái niệm hình thức mờ và phân tích cảm xúc cấp độ khái niệm |
| [12] | LIWC (chỉ posemo và negemo) | Logistic Regression, SVM, Random Forest |
| [53] | LIWC, TF-IDF, Word2Vec | XGBoost |
| [7] | Big 5, Trao quyền (Empowerment) | Khảo sát định tính, Phân tích hồi quy đa biến |
| [3] | Big 5 | Khảo sát định tính, Phân tích thống kê |

### 2.3. Khai thác đặc điểm tính cách (Personality Mining)

Khai thác tính cách đã được các nhà tâm lý học nghiên cứu chủ yếu bằng phương pháp định tính [37]. Do chi phí thu thập và gán nhãn dữ liệu cao, các bộ dữ liệu tính cách tương đối nhỏ và chỉ chứa dữ liệu văn bản viết [32]. Các nghiên cứu hiện tại về khai thác tính cách chủ yếu tập trung vào trích xuất và thiết kế đặc trưng [43, 52], bao gồm cả phương pháp mạng nơ-ron sử dụng dữ liệu đa phương thức [54]. Phương pháp phổ biến nhất là Linguistic Inquiry and Word Count (LIWC) [36], Bag of Words, và các kỹ thuật phân tích cảm xúc văn bản khác.

Mặt khác, khai thác tính cách đã tiết lộ những insight ý nghĩa về hành vi khách hàng, sự hài lòng [33] và lòng trung thành trong các ngành tiêu dùng khác [26]. Các nhà nghiên cứu đã chứng minh nhiều đặc điểm tính cách có tương quan cao với sự trao quyền và hài lòng của khách hàng trong ngành bán lẻ [7]. Khách hàng dịch vụ tài chính có đặc điểm tương tự khách hàng bán lẻ, tuy nhiên còn ít nghiên cứu về giữ chân khách hàng trong lĩnh vực này sử dụng khai thác tính cách định lượng — chỉ có phương pháp khảo sát định tính được áp dụng cho khách hàng ngân hàng [3].

### 2.4. Học máy có thể diễn giải (Interpretable Machine Learning)

Trong những năm gần đây, học máy có thể diễn giải đã được đề xuất để vừa giải thích mô hình dự đoán vừa trích xuất insight kinh doanh. Đặc biệt, học ensemble dựa trên mô hình cộng tính tổng quát hóa (generalized additive models) đã được đề xuất để kết hợp mô hình dự đoán churn truyền thống với học máy có thể giải thích [13]. Mặt khác, giá trị Shapley Additive Explanations (SHAP) [30] đã được áp dụng cho các phương pháp dựa trên cây để giải thích cả hướng và độ lớn của các đặc trưng cho từng khách hàng riêng lẻ.

Nhận thấy khoảng trống nghiên cứu này, nhóm tác giả đề xuất một mô hình dự đoán churn toàn diện hơn, tận dụng cả dữ liệu lớn có cấu trúc và phi cấu trúc cùng với học máy có thể diễn giải.

---

## 3. Phương pháp luận (Methodology)

Phần đầu tiên của phương pháp tiếp cận phân tích cơ sở dữ liệu tích hợp gồm nhật ký cuộc gọi và dữ liệu hồ sơ khách hàng để xây dựng mô hình dự đoán churn. Giả thuyết đầu tiên là các mô hình dự đoán đa tầng (multi-stacking) sử dụng đặc trưng kết hợp có thể cải thiện độ chính xác dự đoán churn hơn so với chỉ dùng dữ liệu hồ sơ khách hàng cơ bản có cấu trúc.

Nhóm tích hợp nhiều kỹ thuật khai thác văn bản trên bộ dữ liệu nhật ký cuộc gọi khách hàng để trích xuất **4 tập đặc trưng khác nhau**:

1. **Term Importance** (Tầm quan trọng của từ)
2. **Phrase Embedding** (Nhúng cụm từ)
3. **Lexical Information** (Thông tin từ vựng)
4. **Personality Traits** (Đặc điểm tính cách)

Lý do sử dụng các phương pháp khai thác văn bản khác nhau là để nắm bắt insight về khách hàng ở nhiều mức độ chi tiết khác nhau, từ vector tần suất từ thô đến không gian ngữ nghĩa tiềm ẩn.

### 3.1. Khai thác dữ liệu phi cấu trúc

#### 3.1.1. Term Importance

Kỹ thuật phổ biến nhất để trích xuất đặc trưng Term Importance là mô hình Bag-of-Words. Tuy nhiên, mô hình uni-gram hoặc multi-gram trích xuất hàng trăm nghìn đặc trưng văn bản vì bộ dữ liệu có gần một triệu bản ghi cuộc gọi. Trong bối cảnh này, "term frequency-inverse document frequency" (**TF-IDF**) [44] là kỹ thuật phù hợp hơn vì có nhiều từ phổ biến ít mang ý nghĩa (ví dụ "hello" hoặc "the"). Nhóm trích xuất tổng cộng gần **10.000 đặc trưng TF-IDF**.

**Bảng 2 — Ví dụ đặc trưng TF-IDF**

| Call ID\Term | "close" | "transfer" | "hello" | "yes" | "no" | Churn |
|---|---|---|---|---|---|---|
| Call 1 | 1,63 | 0,24 | 0,07 | 0,20 | 0,73 | 1 |
| Call 2 | 0 | 2,19 | 0,07 | 0,27 | 0,15 | 1 |
| Call 3 | 1,63 | 0,97 | 0,07 | 0,40 | 0 | 0 |
| Call 4 | 0 | 0 | 0,07 | 0,27 | 0 | 0 |
| Call 5 | 0 | 0,49 | 0,07 | 0,20 | 0,15 | 0 |
| Call 6 | 0 | 0,24 | 0,07 | 0 | 0,15 | 0 |
| Call 7 | 0 | 0 | 0 | 0 | 0,15 | 0 |

#### 3.1.2. Phrase Embedding

Tùy theo ngữ cảnh, các thuật ngữ tiếng Anh tương tự khi kết hợp theo thứ tự khác nhau có thể được hiểu khác nhau. Chỉ coi Term Importance là đặc trưng đơn từ sẽ không đủ ý nghĩa cho phân tích khách hàng. Do đó, nhóm sử dụng phương pháp Phrase Embedding để phân tích bản ghi cuộc gọi dưới dạng câu có ngữ cảnh. Nhóm sử dụng thuật toán nhúng phổ biến **Word2Vec** [40] để trích xuất tổng cộng **50 đặc trưng nhúng từ (word embedding)**.

> Fig. 1 (bản gốc): Mô hình Word Embedding nắm bắt mối quan hệ giữa các thuật ngữ. Trong ví dụ minh họa, "call log 1" (màu xanh) là khách hàng đã churn, "call log 2" (màu đỏ) là khách hàng bình thường.

#### 3.1.3. Lexical Information

Một trong những nghiên cứu NLP phổ biến nhất là phân tích cảm xúc, phân loại văn bản theo chiều nhị phân tích cực/tiêu cực. Nhóm tin rằng có nhiều insight ý nghĩa hơn ở các chiều và chủ đề khác của ngôn ngữ. Để trích xuất thông tin này, nhóm sử dụng **Linguistic Inquiry and Word Count 2015 (LIWC)** để trích xuất các khái niệm tiềm ẩn và đặc trưng văn bản liên quan đến chủ đề. Từ điển LIWC 2015 chứa khoảng **6.400 thuật ngữ và cảm xúc**. Mỗi thuật ngữ có mục từ điển tương ứng xác định một hoặc nhiều danh mục.

Ví dụ, thuật ngữ "disappointed" (thất vọng) thuộc 5 danh mục khác nhau: "Verb" (Động từ), "Overall Affect" (Cảm xúc tổng thể), "Past Focus" (Trọng tâm quá khứ), "Negative Emotion" (Cảm xúc tiêu cực), và "Sad" (Buồn).

LIWC 2015 có tổng cộng **93 đặc trưng**, trong đó có 12 đặc trưng liên quan đến dấu câu (chỉ áp dụng cho văn bản viết, do đó bị loại bỏ trong trường hợp văn bản nói của nghiên cứu này).

**Phát hiện từ biểu đồ histogram (Fig. 2 bản gốc — Analytic, Authentic, Clout, Tone):** Phần lớn khách hàng không quá phân tích và chân thực (biểu đồ "Analytic" và "Authentic" lệch phải), nhưng rất tự tin và giàu cảm xúc (biểu đồ "Clout" và "Tone" lệch trái) trong giọng điệu nói chuyện với nhân viên tổng đài. Những đặc trưng này rất có ý nghĩa để phân biệt khách hàng và xác định đặc điểm tính cách cá nhân của họ.

#### 3.1.4. Personality Traits (Đặc điểm tính cách)

Tính cách là những đặc điểm con người được phân biệt và phản ánh qua mô hình nhận thức và hành vi. Khai thác tính cách là kỹ thuật khai thác dữ liệu tiên tiến nhằm tìm ra đặc điểm của một người qua cách họ nói và hành động. Nhóm sử dụng mô hình **Five-Factor Model of Personality (Big Five)** [19] cho nhiệm vụ khai thác tính cách.

**Bảng 3 — Năm đặc điểm tính cách Big Five**

| Đặc điểm | Xếp hạng cao | Xếp hạng thấp |
|---|---|---|
| **Extroversion (Hướng ngoại)** | Cởi mở, năng động, tìm kiếm sự phấn khích | Xa cách, trầm lặng, thích ở một mình |
| **Neuroticism (Bất ổn cảm xúc)** | Dễ căng thẳng, cảm xúc tiêu cực | Ổn định cảm xúc, hài lòng với bản thân |
| **Conscientiousness (Tận tâm)** | Ngăn nắp, đúng giờ, chăm chỉ | Tự phát, bất cẩn, hưởng thụ |
| **Agreeableness (Dễ chịu/Hòa đồng)** | Tin tưởng, đồng cảm, dễ nghe theo | Không hợp tác, không lắng nghe người khác |
| **Openness (Cởi mở với trải nghiệm)** | Sáng tạo, giàu trí tưởng tượng, tò mò | Thực tế, truyền thống, hoài nghi |

Lý do sử dụng đặc điểm tính cách trong dự đoán churn là vì khách hàng có tính cách khác nhau có thể đưa ra quyết định tài chính khác nhau. Nhóm sử dụng thuật toán random forest để huấn luyện mô hình dự đoán tính cách dựa trên dữ liệu huấn luyện thu thập được (bộ dữ liệu First Impression), sau đó chuyển giao mô hình để xác định đặc điểm Big Five của khách hàng dựa trên nhật ký cuộc gọi.

### 3.2. Mô hình Ensemble đa tầng (Multi-stacking) cho dự đoán Churn

Mô hình dự báo churn khách hàng tự động trích xuất tất cả các đặc trưng văn bản nêu trên, sau đó kết hợp với dữ liệu hồ sơ khách hàng từ các cơ sở dữ liệu kinh doanh khác nhau làm đầu vào cho mô hình dự đoán đa tầng.

Nhóm áp dụng phương pháp ensemble đa tầng (multi-stacking) để xây dựng mô hình dự đoán cuối cùng, bằng cách kết hợp (ensemble) các rủi ro churn dự đoán từ các mô hình xếp chồng đơn lẻ chỉ dùng một loại đặc trưng. Cách tiếp cận này giảm đáng kể thời gian huấn luyện mô hình so với việc kết hợp tuyến tính tất cả đặc trưng. Thời gian huấn luyện cần thiết trên bộ dữ liệu Pension và Investment giảm một nửa, từ khoảng 45 phút xuống 23 phút, trong khi tốc độ tính toán của 2 mô hình bộ dữ liệu lớn hơn nhanh hơn gần 3 lần (chỉ mất khoảng 31 phút thay vì 86 phút).

Rủi ro churn dự đoán được tính như sau:

$$\hat{Y} = f_7(Y) = f_7(Y_{CP} + Y_{Text}) = f_7(Y_{CP}) + f_6(Y_{PT} + Y_{LI} + Y_{PE} + Y_{TI}) \quad (1)$$

$$\iff \hat{Y} = f_7(f_5(X_5) + f_6(f_4(X_4) + f_3(X_3) + f_2(X_2) + f_1(X_1))) \quad (2)$$

Trong đó $Y_{CP}$, $Y_{TI}$, $Y_{PE}$, $Y_{LI}$, và $Y_{PT}$ lần lượt đại diện cho rủi ro churn dự đoán sử dụng từng tập đặc trưng đơn lẻ: Customer Profiles (Hồ sơ khách hàng), Term Importance, Phrase Embedding, Lexical Information, và Personality Traits. Cấu trúc mô hình có thể xem như mạng nhiều lớp, trong đó đầu ra của lớp trước được dùng làm đầu vào cho lớp tiếp theo.

**Kiến trúc mô hình (Fig. 3 bản gốc):** Dữ liệu cuộc gọi (2 triệu cuộc gọi) → phiên âm → trích xuất đặc trưng phi cấu trúc (Term Importance, Phrase Embedding, Lexical Information, Personality Traits) → **Lớp xếp chồng thứ nhất** ($f_1$–$f_4$) → **Lớp xếp chồng thứ hai** ($f_6$, cho ra $Y_{Text}$) → kết hợp với dữ liệu có cấu trúc (Customer Profiles Data: Non-employer Superannuation, Employer Superannuation, Pension, Investment → $f_5$ cho ra $Y_{CP}$) → **Lớp xếp chồng thứ ba** ($f_7$) → **Predicted Churn** (Churn dự đoán) → phân tích bằng học máy có thể diễn giải **SHAP-MRMR+**.

Nhóm chọn **4 thuật toán học có giám sát** để xây dựng mô hình dự báo churn: Naïve Bayes, Logistic Regression, Random Forest, và Extreme Gradient Boosting.

#### 3.2.1. Bộ phân loại Gaussian Naïve Bayes (NB)

Thuật toán học có giám sát này dựa trên định lý Bayes nổi tiếng, với giả định "ngây thơ" (naïve) rằng tất cả các cặp đặc trưng không tương quan với nhau. Gọi nhãn churn là $y$ và vector đặc trưng phụ thuộc là $x_1$ đến $x_n$:

$$P(y \mid x_1, ..., x_n) \propto Py\prod_{i=1}^{n} P(x_i \mid y) \quad (3)$$

$$\implies \hat{y} = \arg\max_y P(y)\prod_{i=1}^{n} P(x_i \mid y) \quad (4)$$

trong đó $P(x_i \mid y)$ có thể được ước lượng qua Maximum A Posteriori (MAP).

#### 3.2.2. Bộ phân loại Logistic Regression (LR)

Logistic Regression bắt nguồn từ phương pháp thống kê phân tích một hoặc nhiều biến không tương quan. Quyết định churn khách hàng được đánh giá như một biến nhị phân (churn hoặc không churn). Bằng cách triển khai chính quy hóa L2, thuật toán phạt L2 nhị phân tối ưu hóa hàm chi phí $J$:

$$J = \min_{w,c} \frac{1}{2}w^Tw + C\sum_{i=1}^{n}\log\left(\exp\left(-y_i(x_i^Tw+c)\right)+1\right) \quad (5)$$

trong đó $w$ đại diện cho trọng số, $c$ đại diện cho chi phí, $x_i$ và $y_i$ đại diện cho tập đặc trưng và nhãn churn của khách hàng $i$.

#### 3.2.3. Bộ phân loại Random Forest (RF)

Bộ phân loại Random Forest dựa trên một họ các bộ phân loại $h(x \mid \Theta_1), ..., h(x \mid \Theta_K)$ dựa trên cây phân loại với các tham số $\Theta_k$ được chọn ngẫu nhiên từ vector ngẫu nhiên $\Theta$. Đối với phân loại cuối cùng $f(x)$ kết hợp các bộ phân loại $\{h_k(x)\}$, mỗi cây bỏ phiếu cho lớp phổ biến nhất tại đầu vào $x$, và lớp có nhiều phiếu bầu nhất sẽ thắng.

#### 3.2.4. Bộ phân loại Extreme Gradient Boosting (XGB)

Thuật toán được giới thiệu bởi [8] năm 2014 như một phiên bản cải tiến của gradient boosting machine tham lam [18]. Định nghĩa cây $f(x)$:

$$f_t(x) = w_{q(x)}, \quad w \in \mathbb{R}^T, \quad q: \mathbb{R}^D \rightarrow \{1, 2, ..., T\} \quad (6)$$

trong đó $w$ đại diện cho vector điểm số trên các lá, $q$ là hàm gán dữ liệu cho lá tương ứng, và $T$ đại diện cho tổng số lá được định nghĩa. Định nghĩa gradient $g_i$ và Hessian (đạo hàm bậc hai) $h_i$:

$$g_i = \partial_{\hat{y}_i^{(t-1)}} l\left(y_i, \hat{y}_i^{(t-1)}\right) \quad (7)$$

$$h_i = \partial^2_{\hat{y}_i^{(t-1)}} l\left(y_i, \hat{y}_i^{(t-1)}\right) \quad (8)$$

trong đó $y_i$ đại diện cho nhãn churn và $\hat{y}_i^{(t-1)}$ đại diện cho churn dự đoán tại thời điểm $(t-1)$. Sử dụng chính quy hóa để cải thiện hiệu suất tổng quát hóa, hàm mục tiêu tại cây thứ $t$:

$$obj^{(t)} = \sum_{i=1}^{n}\left[g_iw_{q(x_i)} + \frac{1}{2}h_iw^2_{q(x_i)}\right] + \gamma T + \frac{1}{2}\lambda\sum_{j=1}^{T}w_j^2 + \alpha\sum_{j=1}^{T}|w_j| \quad (9)$$

trong đó $w_j$ đại diện cho trọng số gán cho lá thứ $j$, $\gamma = 0$, $\alpha = 0$ và $\lambda = 1$ là các tham số định trước cho hình phạt và chính quy hóa.

#### 3.2.5. Bidirectional Encoder Representations from Transformers (BERT)

Nhóm cũng xem xét phương pháp khai thác văn bản hiện đại khác sử dụng nhúng **BERT** [14] và mạng nơ-ron **Bidirectional Long Short-Term Memory (BiLSTM)** [45]. Với BERT, nhóm sử dụng mô hình BERT tiền huấn luyện [41] để mã hóa nhật ký cuộc gọi với kích thước nhúng chuẩn **768**, lớn hơn đáng kể so với kích thước nhúng 50 của mô hình Word2Vec.

**Bảng 4 — Mạng BiLSTM kết nối đầy đủ với mô hình nhúng BERT**

| Loại lớp | Hình dạng đầu ra | Tham số |
|---|---|---|
| BiLSTM Layer 1 | (None, 768, 128) | 33.792 |
| BiLSTM Layer 2 | (None, 64) | 41.216 |
| Dense Layer | (None, 1) | 65 |

Tổng số tham số: 75.073 | Tham số có thể huấn luyện: 75.073

### 3.3. Học máy có thể diễn giải cho CRM

#### 3.3.1. SHAP-MRMR+

SHAP [30] là mô hình thống nhất để diễn giải nhiều mô hình học máy, kết nối lý thuyết trò chơi với các giải thích cục bộ (local explanations). Cho một dự đoán $f(x)$ và $S \subseteq Z/\{i\}$ trong đó $Z$ là tập tất cả đặc trưng đầu vào và $M$ là số lượng đầu vào "có thể diễn giải", tính giá trị Shapley [31] như tổng có trọng số của tác động mỗi đặc trưng $i$ khi thêm vào mô hình.

Nhóm tác giả đề xuất một phiên bản SHAP cải tiến. **Minimum Redundancy Maximum Relevance (mRMR)** [35] được coi mạnh hơn phương pháp chọn đặc trưng tối đa liên quan (maximum relevance). Nó có thể chọn các đặc trưng cách xa nhau nhưng vẫn có tương quan "cao" với các biến phân loại. Kết hợp giá trị Shapley và giá trị mRMR dương để tính **SHAP-MRMR+**:

$$SHAP-MRMR_i(f,x) = \frac{1}{2}\left(\phi_i(f,x) + \sum_{i=1}^{N}\frac{|MRMR_i| + MRMR_i}{2N}\right) \quad (11)$$

trong đó $MRMR_k$ là giá trị mRMR đã tính. Trực giác của nhóm là các giá trị mRMR dương chỉ ra các đặc trưng quan trọng nhất trên toàn cục, mà tác động có thể bị giảm thiểu trong tính toán Shapley cục bộ. Bằng cách thêm các giá trị này vào giá trị SHAP, nhóm có thể làm nổi bật hơn các đặc trưng này để hỗ trợ quyết định quản lý cả toàn cục lẫn cục bộ cho từng khách hàng.

#### 3.3.2. Phân khúc khách hàng theo tính cách

Mô hình đề xuất tận dụng tính cách khách hàng dự đoán và rủi ro churn để xây dựng kế hoạch marketing có mục tiêu phù hợp. Đầu tiên, nhóm áp dụng kỹ thuật đa lọc (multi-filtering) để xác định khách hàng giá trị cao có khả năng rời bỏ cao nhất. Nhóm phân khúc cơ sở dữ liệu khách hàng thành **10 danh mục khác nhau** dựa trên việc họ có điểm số cao hay thấp ở mỗi đặc điểm Big Five.

Ví dụ, nếu khách hàng thuộc nhóm "High Openness" (Cởi mở cao), marketing qua email trực tiếp có thể là chiến lược tiết kiệm chi phí để giữ chân họ. Ngược lại, với khách hàng nhóm "Low Openness" (Cởi mở thấp), mô hình đề xuất các phương pháp khác như chiến dịch khuyến mãi để thu hút họ nhiều hơn.

**Quy trình (Fig. 4 bản gốc):** Mô hình Ensemble đa tầng cho dự đoán Churn và Học máy có thể diễn giải → tạo ra 3 luồng: (1) Giá trị SHAP-MRMR+ → Tác động đặc trưng hàng đầu → **Cấp độ cá nhân** (tác động đặc trưng của tính cách cá nhân); (2) Xác suất churn dự đoán → Xác suất churn cao nhất → **Cấp độ nhóm** (10 phân khúc theo tính cách Big Five cao/thấp); (3) Đặc điểm tính cách dự đoán → Điểm cao/thấp nhất cho mỗi đặc điểm → **Cấp độ nhóm** → tất cả hội tụ vào **Kế hoạch marketing có mục tiêu và Chiến lược giữ chân**.

---

## 4. Thực nghiệm và Kết quả

### 4.1. Bộ dữ liệu

**Bộ dữ liệu Nhật ký cuộc gọi khách hàng (CL):** Thu thập trực tiếp từ một công ty dịch vụ tài chính Úc. Công ty đã ghi lại hơn **3 triệu cuộc gọi khách hàng** đến đường dây nóng trong giai đoạn 04/2011 đến 04/2017. Công ty cũng thuê ngoài dịch vụ phiên âm văn bản từ cuộc gọi. Với mỗi cuộc gọi, hội thoại được tách thành 2 đoạn độc thoại của nhân viên tổng đài và khách hàng. Gần **2 triệu cuộc gọi** có thể được xác định bằng ID khách hàng duy nhất để ánh xạ lại vào cơ sở dữ liệu khách hàng hiện có.

Một số khách hàng gọi để chấm dứt dịch vụ và sử dụng các thuật ngữ liên quan như "close account" (đóng tài khoản) hoặc "terminate account" (chấm dứt tài khoản) — các cuộc gọi này được ghi trong vòng 14 ngày trước yêu cầu đóng tài khoản đã bị loại trừ để giảm thiên lệch dự đoán. Bộ dữ liệu CL cuối cùng cũng đã được xử lý để loại bỏ tên riêng tư, mã định danh tài khoản, và thông tin tài chính nhạy cảm nhằm đảm bảo tính ẩn danh cho khách hàng. Mỗi cuộc gọi trung bình chứa **314 từ**, trung vị là **240 từ**.

**Bộ dữ liệu First Impressions (FI):** Với đặc điểm tính cách, nhóm sử dụng bộ dữ liệu công khai "First Impression" [38] để huấn luyện mô hình dự đoán tính cách, sau đó chuyển giao học tập (transfer learning) sang bộ dữ liệu CL riêng tư. Bộ dữ liệu chứa 10.000 video người nói trực tiếp trước camera, thời lượng trung bình khoảng 15 giây, 43 từ mỗi clip trung bình. 435.984 từ (183.861 từ không phải stop-word) đã được phiên âm cho toàn bộ 10.000 clip.

**Bảng 5 — So sánh các bộ dữ liệu tính cách**

| Bộ dữ liệu | Kích thước mẫu | Mô tả |
|---|---|---|
| First Impression [38] | 10.000 | Văn bản nói độ dài khác nhau, nhiều chủ đề |
| Youtube [6] | 404 | Văn bản nói độ dài khác nhau, nhiều chủ đề |
| Personage [32] | 320 | Văn bản nói ngắn về chủ đề nhà hàng |
| myPersonality [28] | 154.000 | Văn bản viết ngắn, nhiều chủ đề (trạng thái Facebook) |
| Essays [37] | 2.468 | Văn bản viết dài, nhiều chủ đề |

**Bộ dữ liệu Hồ sơ khách hàng (CP):** Tổng cộng 4 cơ sở dữ liệu hồ sơ khách hàng khác nhau từ công ty dịch vụ tài chính Úc:
- **Employer Superannuation:** khách hàng tổ chức là người sử dụng lao động của các tài khoản nhân viên khác (133 đặc trưng)
- **Non-employer Superannuation:** khách hàng cá nhân mở tài khoản không qua giới thiệu từ người sử dụng lao động (106 đặc trưng)
- **Pension:** khách hàng superannuation cá nhân đã đến tuổi nghỉ hưu hoặc chọn nghỉ hưu sớm (106 đặc trưng)
- **Investment:** có nhiều đặc trưng liên quan đến quyết định đầu tư hơn (106 đặc trưng)

**Bảng 6 — Thống kê các bộ dữ liệu đã hợp nhất**

| Bộ dữ liệu | Số đặc trưng | Tổng số | Churn | Tỷ lệ Churn (%) |
|---|---|---|---|---|
| Non-employer Super | 106 | 49.996 | 2.067 | 4,13% |
| Employer Super | 133 | 36.608 | 1.959 | 5,35% |
| Pension | 106 | 28.046 | 582 | 2,08% |
| Investment | 106 | 23.422 | 2.098 | 8,96% |

**Bảng 7 — Phân tích tương quan giữa đặc trưng cơ bản và nhãn churn khách hàng**

| Pearson's r | | Kendall's tau | | Spearman's rho | |
|---|---|---|---|---|---|
| Đặc trưng | Điểm | Đặc trưng | Điểm | Đặc trưng | Điểm |
| Outflow recency | 0,0654 | Outflow recency | 0,0609 | Account balance | -0,0851 |
| Call recency | 0,0481 | Account Balance | -0,0695 | Outflow recency | 0,0649 |
| Account growth | 0,0471 | Outflow frequency | -0,0579 | Outflow frequency | -0,0607 |
| Number of options | -0,0436 | Outflow amount | -0,0552 | Outflow amount | -0,0590 |
| Saving plan N | 0,0430 | Outflow ratio | -0,0517 | Outflow Ratio | -0,0552 |

Các đặc trưng cơ bản đều có hệ số tương quan rất thấp (từ -0,085 đến 0,065), trong khi đặc trưng tương quan có ý nghĩa nên có điểm cao hơn 0,5 hoặc thấp hơn -0,5. Điều này càng củng cố niềm tin rằng việc kết hợp đặc trưng văn bản sẽ giúp cải thiện độ chính xác dự đoán.

### 4.2. Baseline và chỉ số đánh giá

Nhóm xây dựng 4 mô hình baseline sử dụng chỉ đặc trưng cơ bản của 4 bộ dữ liệu khách hàng khác nhau. Vì công ty đặc biệt quan tâm đến việc xác định khách hàng có rủi ro churn cao nhất (nhắm mục tiêu 30% khách hàng rủi ro cao nhất), nhóm xây dựng mô hình để dự đoán rủi ro churn thay vì phân loại nhị phân. Các thí nghiệm chạy với **10-fold cross-validation**, sử dụng chỉ số **Area-Under-the-Curve (AUC)**:

$$AUC = \frac{1}{N_1N_0}\sum_{i=1}^{N_1}\sum_{j=1}^{N_0}\mathbf{1}(p_i>p_j) \quad (12)$$

trong đó $N_1$ là tổng số khách hàng churn (nhãn thật là 1), $N_0$ là tổng số khách hàng không churn (nhãn thật là 0), $p_i$ và $p_j$ là điểm xác suất mô hình gán cho mỗi nhãn tương ứng.

### 4.3. Kết quả dự đoán Churn

Thí nghiệm sơ bộ kiểm tra tương quan giữa kích thước nhúng từ (word embedding size) và điểm AUC cho thấy độ chính xác dự đoán không cải thiện đáng kể khi tăng kích thước trên 50 — do đó nhóm chỉ dùng 50 đặc trưng Word2Vec.

Thử nghiệm các đặc trưng văn bản riêng lẻ (thuật toán XGB) trên bộ dữ liệu Investment:

- **TI (Term Importance):** AUC = 0,6878
- **PE (Phrase Embedding):** AUC = 0,6370
- **LI (Lexical Information):** AUC = 0,6618
- **PT (Personality Traits):** AUC = 0,6063

Mô hình với TI và LI vượt trội hơn các mô hình khác, cho thấy kỹ thuật khai thác văn bản đơn giản hơn có thể mang lại kết quả đủ tốt. Với PT, mô hình đạt kết quả tương đương chỉ với 5 đặc trưng — cho thấy tính cách là chỉ báo tốt để đánh giá rủi ro churn khách hàng.

Khi xếp chồng tất cả các phương pháp lại với nhau, mô hình dự đoán churn cuối cùng đạt điểm AUC **0,8124**.

**Bảng 8 — Kết quả AUC về độ chính xác dự đoán của các mô hình**

| Models | Non-employer Super (Basic/Text/Stacked/Increment) | Employer Super (Basic/Text/Stacked/Increment) |
|---|---|---|
| XGB | 0,7261 / 0,7229 / 0,7818 / 5,56% | 0,7980 / 0,7562 / 0,8378 / 3,98% |
| RF | 0,7056 / 0,7323 / 0,7572 / 5,16% | 0,7746 / 0,7465 / 0,7930 / 1,84% |
| LR | 0,6024 / 0,7226 / 0,7329 / 13,05% | 0,6508 / 0,7572 / 0,7699 / 11,91% |
| NB | 0,6094 / 0,6451 / 0,6526 / 4,32% | 0,6756 / 0,6402 / 0,6756 / 0% |

| Models | Pension (Basic/Text/Stacked/Increment) | Investment (Basic/Text/Stacked/Increment) |
|---|---|---|
| XGB | 0,7843 / 0,7245 / 0,8220 / 3,77% | 0,6847 / 0,7803 / 0,8124 / 12,77% |
| RF | 0,6932 / 0,7518 / 0,7723 / 7,91% | 0,6514 / 0,7512 / 0,7720 / 12,06% |
| LR | 0,6567 / 0,7143 / 0,7336 / 7,69% | 0,5468 / 0,7796 / 0,7802 / 23,34% |
| NB | 0,6500 / 0,6893 / 0,6985 / 4,85% | 0,5508 / 0,6469 / 0,6536 / 10,28% |

**Nhận xét chính:**

- Mô hình đề xuất hiệu quả trên cả 4 bộ dữ liệu với các đặc trưng khác nhau
- Đặc biệt với dữ liệu Investment, độ chính xác dự đoán cải thiện đáng kể, AUC tăng trung bình từ 10,28% đến 23,34%
- Do cạnh tranh cao trong ngành dịch vụ tài chính, khách hàng "Investment" thường có mức độ gắn bó hoặc trung thành thấp hơn và churn sang công ty khác để có lợi ích tài chính cao hơn — Bảng 6 xác nhận khách hàng Investment có khả năng churn cao nhất
- Việc chỉ dùng dữ liệu có cấu trúc cho hiệu suất dự đoán không tốt, nhưng dùng các đặc trưng văn bản hoặc kết hợp cả 2 loại đạt hiệu suất tốt hơn nhiều
- **Logistic Regression** là thuật toán có mức cải thiện AUC tốt nhất — tăng đáng kể lên đến **23,34%** cho bộ dữ liệu Investment
- **XGB** đạt điểm AUC tốt nhất tổng thể: **0,8124**

Nhóm cũng xây dựng và so sánh các mô hình với BERT và BiLSTM:

**Bảng 9 — So sánh phương pháp đề xuất với BERT embedding và BiLSTM (bộ dữ liệu Investment)**

| Model | Thuật toán | Multi-Stacking | Đặc trưng | Điểm AUC |
|---|---|---|---|---|
| (1) | XGB | Không | TI | 0,6878 |
| (2) | XGB | Không | PE | 0,6370 |
| (3) | XGB | Không | BERT | 0,6341 |
| (4) | BiLSTM | Không | PE | 0,6330 |
| (5) | BiLSTM | Không | BERT | 0,6537 |
| (6) | XGB | Có | CP + TI, PE, LI, PT | **0,8124** |
| (7) | XGB | Có | CP + BERT | 0,7420 |
| (8) | XGB | Có | CP + BERT, TI, PE, LI, PT | 0,7980 |

Kết quả cho thấy các mô hình dùng BERT **không vượt trội hơn** mô hình đề xuất — mô hình đa tầng (kết hợp CP + TI, PE, LI, PT) là giải pháp phù hợp và tối ưu cho bối cảnh nghiên cứu.

### 4.4. Diễn giải kết quả học máy

So sánh SHAP-MRMR+ với giá trị SHAP gốc cho toàn bộ khách hàng có nhãn churn để đánh giá tầm quan trọng đặc trưng ở cấp độ toàn cục. Giá trị SHAP chuẩn của "WC_liwc" (word count) phân tán ở 4 điểm cực cao — đây là các trường hợp biên (edge case) nơi cuộc gọi dài hơn nhiều và số lượng từ trong bản ghi cao hơn, có thể gây thiên lệch khi diễn giải mô hình. SHAP-MRMR+ hạ thấp xếp hạng của loại đặc trưng này, do đó tốt hơn phương pháp SHAP gốc trong việc diễn giải mô hình.

SHAP-MRMR+ cho trọng số cao hơn cho các đặc trưng quan trọng toàn cục như "account balance" (số dư tài khoản) và "outflow recency" (thời gian gần nhất rút tiền) từ tập đặc trưng hồ sơ khách hàng cơ bản. SHAP-MRMR+ hạ thấp xếp hạng các đặc trưng văn bản ít ý nghĩa hơn như word count ("WC_liwc") và loại nó khỏi top 10.

Theo kết quả SHAP-MRMR+, **7 trong 10 đặc trưng có tác động lớn nhất là đặc trưng văn bản** từ tập LIWC và TF-IDF — cho thấy thông tin văn bản rất hữu ích cho mô hình dự đoán churn.

**Phân tích theo phân khúc (Fig. 9 bản gốc — force plot):**

- **Khách hàng có số dư tài khoản cao (top 10%):** đặc trưng tác động lớn nhất là "form" và "credited" từ tập TF-IDF — rủi ro churn của nhà đầu tư "giàu hơn" không phụ thuộc nhiều vào "outflow recency" và "account balance" (đặc trưng ít tác động, màu xanh), nhưng có thể quan tâm nhiều hơn đến quy trình đầu tư và thường hỏi nhiều hơn về "form" và "credited"
- **Khách hàng có số dư tài khoản thấp (bottom 10%):** rủi ro churn vẫn dự đoán được qua "account balance" và các đặc trưng văn bản liên quan như "close" (từ TF-IDF) và "money" (từ LIWC)

Với việc tăng độ chính xác dự đoán churn, công ty có thể tiềm năng tiết kiệm khoảng **5 triệu đô la** doanh thu hàng năm chỉ bằng cách nhắm mục tiêu vào top 10% khách hàng có rủi ro churn cao nhất.

**Bảng 10 — Rủi ro churn dự đoán (%) cho khách hàng có xếp hạng tính cách top và bottom 10%**

| Phân khúc | Bottom 10% | Top 10% |
|---|---|---|
| Openness | 7,91 | 7,22 |
| Conscientiousness | 8,94 | 6,61 |
| Extroversion | 7,91 | 7,34 |
| Agreeableness | 9,36 | 7,67 |
| Neuroticism | 8,22 | 7,16 |

Khách hàng "Investment" với "Conscientiousness" (Tận tâm), "Agreeableness" (Dễ chịu) và "Neuroticism" (Bất ổn cảm xúc) thấp có khả năng rời bỏ công ty cao hơn — phù hợp với nghiên cứu trước đây về đặc điểm tính cách khách hàng bán lẻ [7].

**Phân tích cấp độ cá nhân (Fig. 10 bản gốc — force plot cho khách hàng A và B):**
- Khách hàng A: "Conscientiousness", "Agreeableness", và "Neuroticism" là các yếu tố dự đoán có tác động lớn
- Khách hàng B: chỉ riêng "Neuroticism" đã là yếu tố dự đoán đủ mạnh

Những khách hàng có tính cách đặc biệt như vậy khó giữ chân hơn khi dùng cùng chiến lược với các phân khúc khách hàng khác.

### 4.5. Phân tích độ vững chắc (Robustness Analysis)

#### 4.5.1. Kiểm tra học mất cân bằng (Imbalance learning test)

Bộ dữ liệu Investment trọng tâm bị mất cân bằng với số khách hàng churn chiếm khoảng **10%** tổng số. Nhóm sử dụng dữ liệu thô làm đầu vào và định nghĩa trọng số lớp tương ứng trong thuật toán XGBoost. So sánh với các phương pháp xử lý dữ liệu mất cân bằng phổ biến khác (SMOTE, SMOTEENN, SMOTETomek, SVM-SMOTE, Borderline-SMOTE [29]):

**Bảng 11 — Đánh giá mô hình dự đoán dùng dữ liệu thô và dữ liệu biến đổi SMOTE**

| Phương pháp | AUC | F1 Score |
|---|---|---|
| Raw Data (Dữ liệu thô) | 0,7464 | 0,7421 |
| SMOTE | 0,6919 | 0,7032 |
| SVMSMOTE | 0,6840 | 0,7087 |
| BorderlineSMOTE | 0,7006 | 0,7156 |
| SMOTEENN | 0,7074 | 0,8249 |
| SMOTETomek | 0,6951 | 0,7204 |

Dữ liệu thô kết hợp trọng số lớp đạt điểm AUC cao hơn. Vì XGBoost đã tự gán trọng số khác nhau để xử lý mất cân bằng lớp, việc dùng phương pháp SMOTE để tạo dữ liệu tổng hợp có thể tiêm nhiễu vào thuật toán. Tuy nhiên, mô hình dùng SMOTE có thể đạt kết quả tốt hơn ở các chỉ số khác như F1 score (ví dụ SMOTEENN cho F1 score cao hơn dữ liệu thô).

#### 4.5.2. Kiểm định ý nghĩa thống kê

Nhóm thực hiện kiểm định t theo cặp (pair-wise t-test) so sánh hiệu suất mô hình dùng XGBoost với 3 thuật toán khác. Kết quả cho thấy mô hình của nhóm tốt hơn có ý nghĩa thống kê ở mức tin cậy **95%**.

**Bảng 12 — Kiểm định t theo cặp về hiệu suất mô hình (giá trị p trong ngoặc)**

| Chỉ số | Gaussian Naive Bayes | Logistic Regression | Random Forest |
|---|---|---|---|
| AUC | 16,3748 (<0,00001) | 14,6460 (<0,00001) | 7,2400 (0,00003) |
| Accuracy | 102,1689 (<0,00001) | 96,5782 (0,00209) | 78,2965 (0,00091) |
| Precision | 7,8210 (0,00189) | 10,0824 (0,00040) | 4,1975 (0,00344) |
| Recall | 15,0128 (<0,00001) | 8,1163 (0,00026) | 4,8814 (<0,00001) |
| F1 | 5,1293 (<0,00001) | 5,0790 (0,00025) | 4,9702 (<0,00001) |

Nhóm cũng kiểm định ý nghĩa thống kê của cả 5 đặc điểm tính cách bằng **one-way ANOVA** [16] và **Tukey's HSD** [50] với giả thuyết vô hiệu $H_0$: các đặc điểm tính cách không khác biệt về mặt thống kê.

**Bảng 13 — Kiểm định One-way ANOVA về sự khác biệt thống kê của các đặc điểm tính cách**

| Nguồn | Tổng bình phương | Bậc tự do | Thống kê F | Giá trị p |
|---|---|---|---|---|
| C(treatments) | 110,4435 | 4,0 | 345.808,8245 | <0,00001 |
| Residual | 9,3502 | 117.105,0 | | |

**Bảng 14 — Kiểm định Tukey's HSD về sự khác biệt thống kê giữa các cặp đặc điểm tính cách** (tất cả đều có ý nghĩa thống kê, "reject H0" = True cho tất cả các cặp)

Kết quả kiểm định có ý nghĩa thống kê ($p < 0,05$) ở mức tin cậy 95%. Có thể bác bỏ $H_0$ và kết luận rằng tất cả các đặc điểm tính cách dự đoán đều khác biệt về mặt thống kê.

#### 4.5.3. Điều chỉnh siêu tham số (Hyper-parameters tuning)

**Bảng 15 — Kết quả AUC với các thiết lập siêu tham số khác nhau**

| Siêu tham số | Các thiết lập thử nghiệm | AUC 1 | AUC 2 | AUC 3 | Thiết lập cuối cùng |
|---|---|---|---|---|---|
| min_child_weight | [1, 5, 10] | 0,7312 | 0,7293 | 0,7257 | 1 |
| gamma | [0,5, 1, 2] | 0,7299 | 0,7291 | 0,7211 | 0,5 |
| subsample | [0,6, 0,8, 1] | 0,7263 | 0,7290 | 0,7312 | 1 |
| colsample_bytree | [0,6, 0,8, 1] | 0,7313 | 0,7307 | 0,7312 | 0,6 |
| max_depth | [3, 4, 5] | 0,7312 | 0,7361 | 0,7362 | 5 |
| reg_alpha | [0,001, 0,01, 0,1] | 0,7301 | 0,7302 | 0,7288 | 0,01 |

Điểm AUC không dao động nhiều dưới các thiết lập siêu tham số khác nhau, cho thấy mô hình khá vững chắc (robust).

### 4.6. Thảo luận

Kết quả thực nghiệm đã chứng minh giả thuyết rằng dữ liệu phi cấu trúc hữu ích cho dự báo churn khách hàng. Sử dụng đặc trưng văn bản đã cải thiện đáng kể độ chính xác dự đoán (đo bằng AUC). Dữ liệu văn bản cũng có ý nghĩa để trích xuất tính cách và đặc điểm khách hàng cho phân tích sâu hơn.

**Hạn chế của nghiên cứu:** Do quyền riêng tư khách hàng, nhóm không có quyền truy cập trực tiếp vào các cuộc gọi đã ghi âm. Chất lượng kém của dịch vụ phiên âm văn bản từ bên thứ ba đã làm cho việc trích xuất đặc trưng bằng mô hình nhúng tiên tiến kém hiệu quả. Do đó, nhóm tập trung vào các phương pháp dựa trên thuật ngữ (term-based) nhiều hơn.

**Đặc điểm khách hàng rủi ro churn cao:**
- Thường có số dư tài khoản thấp với thay đổi số dư âm (thường xuyên rút tiền)
- Khách hàng có rủi ro churn thấp hơn thường có thời gian gắn bó tài khoản (tenure) cao hơn (khách hàng lâu năm, ít có khả năng churn)
- Khách hàng rủi ro churn cao thường gọi điện thường xuyên hơn và có "Conscientiousness", "Agreeableness" và "Neuroticism" thấp hơn

### Chiến lược marketing đề xuất

Dựa trên các phát hiện, nhóm đề xuất chiến lược marketing có mục tiêu nhắm vào khách hàng rủi ro churn cao, đặc biệt dựa trên hồ sơ tính cách cá nhân, chia làm 2 loại:

**Marketing trực tiếp (Direct Marketing)**

Chi phí thấp hơn nên được dùng thường xuyên hơn. Tuy nhiên, khách hàng rủi ro churn cao thường có xếp hạng "Agreeableness" thấp, nên có thể ít phản hồi với marketing trực tiếp (telemarketing, quảng cáo thương mại). Tuy nhiên, nghiên cứu cho thấy khách hàng trung thành với thương hiệu có đặc điểm tính cách tương tự họ [56] — có thể cá nhân hóa chiến dịch phù hợp với sở thích tính cách của họ (ví dụ hình ảnh người trông bình tĩnh, tự tin, yêu bản thân).

Những khách hàng này là người suy nghĩ độc lập và không thích nghe lời khuyên — nên trình bày nhiều lựa chọn đầu tư nhất có thể (ví dụ: cổ phiếu công nghệ mới nổi rủi ro cao thay vì trái phiếu chính phủ nhàm chán). Vì tự hài lòng và ưa hưởng thụ, họ cũng có thể phản hồi tốt với chương trình khách hàng thân thiết dựa trên phần thưởng (ví dụ: giảm phí đặc biệt cho khoản đầu tư vào ngày sinh nhật).

**Marketing gián tiếp (Indirect Marketing)**

Thường tốn kém hơn nhưng hiệu quả hơn với người tiêu dùng có "Conscientiousness", "Agreeableness" và "Neuroticism" thấp. Nghiên cứu cho thấy người tiêu dùng có xu hướng nghe theo khuyến nghị từ người có cùng tính cách hơn là người có tính cách đối lập [2]. Nhóm đề xuất công ty xác định khách hàng lâu năm có hồ sơ tính cách tương tự và mời họ trở thành đại sứ thương hiệu, với chương trình khuyến khích để lan tỏa thông tin đến bạn bè, gia đình có tính cách tương tự.

Ngoài ra, marketing gián tiếp qua mạng xã hội là một trong những phương pháp tiết kiệm chi phí nhất gần đây. Biết được đặc điểm tính cách khách hàng qua khai thác văn bản từ bài đăng mạng xã hội sẽ là lợi thế lớn cho dịch vụ khách hàng (ví dụ: nhân viên marketing có mức "Neuroticism" thấp tương tự sẽ trả lời cuộc gọi từ khách hàng có đặc điểm này).

---

## 5. Kết luận

Trong phạm vi bài báo này, nhóm đã áp dụng một chiến lược khác biệt khi sử dụng thông tin phi cấu trúc từ nhật ký cuộc gọi khách hàng để xây dựng mô hình dự đoán churn ensemble đa tầng và phân khúc khách hàng bằng phương pháp học máy có thể diễn giải dựa trên hồ sơ và tính cách của họ.

Nhìn chung, kết quả thực nghiệm cho thấy dữ liệu phi cấu trúc (ví dụ: nhật ký cuộc gọi khách hàng) có thể tạo ra insight ý nghĩa, và học máy có thể diễn giải nên được sử dụng trong mọi loại hệ thống thông tin khách hàng. Công ty Superannuation có thể tiết kiệm hàng triệu đô la lợi nhuận nhờ xác định sớm khách hàng rủi ro churn cao và cá nhân hóa chiến lược marketing để đạt tỷ lệ giữ chân khách hàng cao.

Đây là một trong những nghiên cứu tiên phong trong ngành dịch vụ tài chính tại Úc kết hợp cả dữ liệu có cấu trúc và phi cấu trúc để giải quyết vấn đề giữ chân khách hàng. Các thực nghiệm chứng minh rằng thông tin phi cấu trúc chứa những insight hữu ích có thể nâng cao độ chính xác dự báo rủi ro churn trên nhiều bộ dữ liệu khách hàng khác nhau. Điều này không chỉ giúp công ty thiết kế kế hoạch marketing có mục tiêu tốt hơn cho chiến lược giữ chân khách hàng và tiết kiệm hàng triệu đô la lợi nhuận, mà còn thiết lập khung nền tảng cho việc sử dụng các loại dữ liệu khác nhau và học máy có thể diễn giải trong các hệ thống thông tin và tình báo kinh doanh khác. Bốn bộ dữ liệu với hồ sơ khách hàng khác biệt chứng minh phương pháp đề xuất có thể hoạt động với nhiều loại khách hàng khác nhau, và phương pháp có thể tổng quát hóa cho các ngành khác.

---

## Tài liệu tham khảo

*(Danh sách đầy đủ 58 tài liệu tham khảo được trích dẫn trong bài, xem chi tiết trong bản PDF gốc — bao gồm các công trình nền tảng về SHAP (Lundberg và Lee, 2017), XGBoost (Chen và Guestrin, 2016), BERT (Devlin et al., 2018), LIWC (Pennebaker et al., 2001), mô hình Big Five (Goldberg, 1990), và nhiều nghiên cứu liên quan khác về dự đoán churn, khai thác văn bản, và khai thác tính cách.)*
