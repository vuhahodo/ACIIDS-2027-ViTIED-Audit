# Phân tích bài báo: Khai thác dữ liệu cuộc gọi để dự đoán khách hàng rời bỏ

> **Bài báo:** *Leveraging Unstructured Call Log Data for Customer Churn Prediction*  
> **Trọng tâm:** Kết hợp dữ liệu tài khoản với nội dung cuộc gọi để dự đoán và giải thích churn  
> **Bối cảnh thực nghiệm:** Dữ liệu của một công ty dịch vụ tài chính tại Úc

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** vấn đề, dữ liệu, framework, kết quả và ý nghĩa ứng dụng.
2. **Khoảng trống nghiên cứu:** những hạn chế của nghiên cứu trước mà bài báo hướng đến giải quyết.
3. **Hướng cải thiện:** các đề xuất về dữ liệu đa phương thức, đánh giá theo thời gian và can thiệp thực tế.

---

## Phần I. Tóm lược nghiên cứu

### 1. Bài báo nói về điều gì?

Có thể hiểu chủ đề của bài báo là:

> **Sử dụng nội dung các cuộc gọi để dự đoán khách hàng nào có khả năng rời bỏ doanh nghiệp.**

Trong bài này, **customer churn** nghĩa là khách hàng ngừng sử dụng dịch vụ, đóng tài khoản hoặc chuyển sang một công ty khác.

Thông thường, doanh nghiệp dự đoán khách hàng rời đi dựa trên các thông tin có sẵn trong bảng dữ liệu như:

* Tuổi, giới tính;
* Số dư tài khoản;
* Thời gian sử dụng dịch vụ;
* Số lần giao dịch;
* Số lần gọi tổng đài;
* Thời lượng cuộc gọi.

Tuy nhiên, bài báo cho rằng doanh nghiệp đang bỏ qua một nguồn thông tin rất quan trọng:

> **Khách hàng thực sự đã nói gì trong các cuộc gọi với tổng đài.**

Đây được gọi là **dữ liệu phi cấu trúc**, vì nội dung hội thoại không nằm sẵn trong các cột và hàng rõ ràng như bảng Excel. 

---

### 2. Ví dụ minh họa

Giả sử có hai khách hàng đều:

* Có số dư 100 triệu đồng;
* Đã sử dụng dịch vụ 3 năm;
* Gọi tổng đài 4 lần trong tháng.

Nhìn vào dữ liệu thông thường, hai người này gần như giống nhau.

Nhưng nội dung cuộc gọi lại khác:

**Khách hàng A nói:**

> “Cảm ơn bạn, tôi chỉ muốn cập nhật địa chỉ.”

**Khách hàng B nói:**

> “Tôi rất thất vọng. Phí quá cao. Tôi đang cân nhắc chuyển tiền sang công ty khác.”

Nếu chỉ nhìn số lần gọi, hệ thống khó phân biệt hai khách hàng. Nhưng khi đọc nội dung, có thể thấy khách hàng B có nguy cơ rời đi cao hơn.

Đây chính là ý tưởng cốt lõi của bài báo:

> Không chỉ đếm số cuộc gọi, mà còn phải “lắng nghe” nội dung khách hàng nói.

---

### 3. Ba câu hỏi nghiên cứu

Các tác giả đặt ra ba câu hỏi chính:

1. Nội dung cuộc gọi có giúp dự đoán khách hàng rời bỏ tốt hơn không?
2. Có thể dùng những phương pháp nào để biến lời nói thành dữ liệu mà máy tính hiểu được?
3. Khách hàng có nguy cơ rời đi thường có đặc điểm gì, và doanh nghiệp nên giữ chân họ như thế nào? 

---

### 4. Dữ liệu được sử dụng

Nghiên cứu sử dụng dữ liệu thực tế từ một công ty dịch vụ tài chính tại Úc.

Bộ dữ liệu bao gồm:

* Khoảng **2 triệu cuộc gọi**;
* Hơn **200.000 khách hàng**;
* Nội dung cuộc gọi đã được chuyển từ giọng nói thành văn bản;
* Thông tin tài khoản, nhân khẩu học và hành vi tài chính của khách hàng.

Đây là điểm mạnh lớn của nghiên cứu vì dữ liệu có quy mô rất lớn và xuất phát từ hoạt động thực tế của doanh nghiệp. 

Các tác giả cũng loại bỏ tên riêng, số tài khoản và thông tin tài chính nhạy cảm để bảo vệ danh tính khách hàng.

---

### 5. Framework hoạt động như thế nào?

Có thể hình dung quy trình của bài báo như sau:

```text
Thông tin tài khoản + Nội dung cuộc gọi
                    ↓
AI phân tích lời nói của khách hàng
                    ↓
Tính điểm nguy cơ rời bỏ
                    ↓
Giải thích lý do khách hàng có nguy cơ cao
                    ↓
Đề xuất cách giữ chân phù hợp
```

#### 5.1. Thu thập dữ liệu có cấu trúc

Hệ thống sử dụng các dữ liệu có cấu trúc như:

* Số dư tài khoản;
* Tuổi của tài khoản;
* Hoạt động rút và chuyển tiền;
* Thời gian kể từ lần giao dịch gần nhất;
* Số lần gọi tổng đài;
* Thông tin đầu tư.

Những dữ liệu này giống các cột trong bảng Excel.

#### 5.2. Phân tích nội dung cuộc gọi

Nội dung khách hàng nói được phân tích theo bốn nhóm.

##### Nhóm 1: Những từ quan trọng

Hệ thống xem khách hàng thường sử dụng những từ nào, chẳng hạn:

* “đóng tài khoản”;
* “chuyển tiền”;
* “thất vọng”;
* “phí”;
* “không hài lòng”.

Một từ xuất hiện nhiều nhưng quá phổ biến, như “xin chào”, sẽ được xem là ít quan trọng hơn.

Phương pháp này có tên kỹ thuật là **TF-IDF**, nhưng có thể hiểu đơn giản là:

> Tìm những từ đặc biệt và có ý nghĩa trong cuộc gọi.

##### Nhóm 2: Hiểu từ trong ngữ cảnh

Cùng một từ có thể mang ý nghĩa khác nhau tùy vào các từ đứng xung quanh.

Ví dụ:

* “Tôi không muốn đóng tài khoản”;
* “Tôi muốn đóng tài khoản”.

Nếu chỉ nhìn từ “đóng tài khoản”, hai câu có vẻ giống nhau. Vì vậy, hệ thống sử dụng phương pháp Word2Vec để xem mối liên hệ và ngữ cảnh giữa các từ.

##### Nhóm 3: Nhận diện chủ đề và cảm xúc

Hệ thống tìm xem khách hàng đang nói nhiều về:

* Tiền bạc;
* Gia đình;
* Công việc;
* Sự lo lắng;
* Sự tức giận;
* Sự thất vọng;
* Mức độ tự tin;
* Cách nói do dự hoặc không trôi chảy.

Bài báo sử dụng một bộ từ điển ngôn ngữ có tên **LIWC** để thực hiện việc này.

Điểm khác biệt là hệ thống không chỉ chia lời nói thành “tích cực” hoặc “tiêu cực”, mà cố gắng hiểu nhiều trạng thái tâm lý chi tiết hơn.

##### Nhóm 4: Ước lượng tính cách

Tác giả còn cố gắng suy ra năm nhóm tính cách Big Five từ cách khách hàng nói:

* **Cởi mở:** thích điều mới, sáng tạo;
* **Tận tâm:** có tổ chức, cẩn thận;
* **Hướng ngoại:** năng động, thích giao tiếp;
* **Dễ hợp tác:** thân thiện, tin tưởng người khác;
* **Nhạy cảm cảm xúc:** dễ căng thẳng hoặc có cảm xúc tiêu cực.

Mục đích không phải để “phán xét” khách hàng, mà để xem các kiểu giao tiếp và tính cách có liên quan đến quyết định rời bỏ dịch vụ hay không. 

---

### 6. Cách mô hình dự đoán

Thay vì sử dụng một mô hình duy nhất, nghiên cứu dùng nhiều mô hình khác nhau, bao gồm:

* Logistic Regression;
* Naive Bayes;
* Random Forest;
* XGBoost.

Sau đó, họ kết hợp kết quả của các mô hình lại. Cách làm này được gọi là **multi-stacking ensemble**.

Có thể hình dung như việc hỏi nhiều chuyên gia:

* Một chuyên gia xem thông tin tài khoản;
* Một chuyên gia xem từ khóa;
* Một chuyên gia xem ngữ cảnh;
* Một chuyên gia xem cảm xúc;
* Một chuyên gia xem tính cách.

Cuối cùng, một hệ thống tổng hợp ý kiến của tất cả để đưa ra điểm nguy cơ rời bỏ.

Kết quả đầu ra không chỉ là:

* “Rời bỏ”;
* “Không rời bỏ”.

Thay vào đó, hệ thống tạo ra một điểm xác suất, ví dụ:

* Khách hàng A: nguy cơ 15%;
* Khách hàng B: nguy cơ 67%;
* Khách hàng C: nguy cơ 91%.

Doanh nghiệp có thể ưu tiên liên hệ với nhóm có nguy cơ cao nhất.

---

### 7. Khả năng giải thích của mô hình

Một vấn đề của AI là đôi khi hệ thống chỉ đưa ra kết quả mà không nói rõ nguyên nhân.

Ví dụ:

> “Khách hàng này có nguy cơ rời bỏ 85%.”

Nhưng nhà quản lý cần biết:

> “Vì sao lại là 85%?”

Bài báo sử dụng phương pháp giải thích AI gọi là **SHAP-MRMR+**.

Hệ thống có thể đưa ra các lý do như:

* Số dư tài khoản đang giảm;
* Khách hàng rút tiền thường xuyên;
* Gọi tổng đài nhiều hơn bình thường;
* Thường dùng các từ thể hiện sự thất vọng;
* Có cách nói cho thấy mức độ tận tâm hoặc hợp tác thấp;
* Tài khoản mới và mức độ gắn bó chưa cao.

Điều quan trọng là hệ thống có thể giải thích ở ba cấp độ:

1. Cho toàn bộ khách hàng;
2. Cho từng nhóm khách hàng;
3. Cho từng khách hàng cụ thể. 

---

### 8. Kết quả chính

#### 8.1. Giá trị dự đoán của nội dung cuộc gọi

Kết quả cho thấy khi chỉ dùng thông tin tài khoản, mô hình dự đoán chưa tốt.

Khi bổ sung nội dung cuộc gọi, hiệu quả dự đoán được cải thiện rõ rệt.

Khi kết hợp cả hai loại dữ liệu, mô hình thường cho kết quả tốt nhất.

Đặc biệt, đối với nhóm khách hàng đầu tư, mức cải thiện của một số mô hình dao động khoảng **10,28% đến 23,34%**. Mô hình kết hợp XGBoost đạt AUC cao nhất là **0,8124** trên nhóm dữ liệu này.

#### 8.2. Diễn giải AUC = 0,8124

AUC đo khả năng hệ thống xếp khách hàng sắp rời đi cao hơn khách hàng vẫn ở lại.

AUC bằng:

* **0,5:** gần như đoán ngẫu nhiên;
* **0,7:** khá;
* **0,8:** tốt;
* **1,0:** hoàn hảo.

Do đó, **0,8124** cho thấy mô hình có khả năng phân biệt tương đối tốt, nhưng vẫn chưa hoàn hảo.

Một điểm đáng chú ý là các kỹ thuật đơn giản như phân tích từ khóa và nhóm từ ngôn ngữ đôi khi hoạt động tốt hơn những kỹ thuật phức tạp. Điều này cho thấy mô hình phức tạp hơn chưa chắc luôn hiệu quả hơn.

---

### 9. Đặc điểm của khách hàng có nguy cơ rời đi

Theo phân tích của nghiên cứu, nhóm khách hàng có nguy cơ rời đi cao thường:

* Có số dư thấp;
* Số dư đang giảm;
* Rút hoặc chuyển tiền ra ngoài;
* Gọi tổng đài thường xuyên hơn;
* Có thời gian gắn bó với công ty ngắn hơn;
* Có điểm thấp hơn ở một số đặc điểm như sự tận tâm và tính hợp tác.

Ngược lại, khách hàng có thời gian sử dụng dịch vụ lâu thường ít có khả năng rời đi hơn. 

Tuy nhiên, các đặc điểm tính cách ở đây chỉ là kết quả ước lượng từ ngôn ngữ. Không nên xem chúng là kết luận tâm lý chính xác về từng cá nhân.

---

### 10. Cách doanh nghiệp sử dụng kết quả

Mục tiêu cuối cùng không chỉ là dự đoán, mà là đưa ra hành động phù hợp.

Ví dụ:

#### 10.1. Khách hàng nhạy cảm về chi phí

Doanh nghiệp có thể:

* Giải thích rõ các loại phí;
* Đưa ra gói dịch vụ rẻ hơn;
* Miễn hoặc giảm phí tạm thời.

#### 10.2. Khách hàng đang rút tiền liên tục

Doanh nghiệp có thể:

* Chủ động liên hệ;
* Tìm hiểu nguyên nhân;
* Đề xuất sản phẩm phù hợp hơn;
* Cung cấp ưu đãi giữ chân.

#### 10.3. Khách hàng thích trải nghiệm mới

Có thể giới thiệu:

* Sản phẩm mới;
* Tính năng số mới;
* Kênh giao dịch tiện lợi hơn.

#### 10.4. Khách hàng ít phản hồi quảng cáo trực tiếp

Thay vì gọi điện bán hàng liên tục, doanh nghiệp có thể sử dụng:

* Chương trình ưu đãi;
* Nội dung hướng dẫn;
* Cải thiện dịch vụ thực tế;
* Thông điệp phù hợp với phong cách giao tiếp của họ.

Nói cách khác, hệ thống giúp doanh nghiệp chuyển từ:

> “Gửi cùng một ưu đãi cho tất cả khách hàng”

sang:

> “Đưa ra biện pháp giữ chân khác nhau cho từng nhóm khách hàng.”

---

### 11. Điểm mới của bài báo

Điểm nổi bật nhất của bài báo không nằm ở việc phát minh ra một thuật toán hoàn toàn mới.

Điểm mới nằm ở cách kết hợp:

* Dữ liệu tài khoản;
* Nội dung cuộc gọi;
* Phân tích ngôn ngữ;
* Ước lượng tính cách;
* Nhiều mô hình máy học;
* AI có khả năng giải thích;
* Phân nhóm khách hàng để xây dựng chiến lược giữ chân.

Nghiên cứu muốn chứng minh rằng những lời khách hàng nói với tổng đài không chỉ là dữ liệu để xử lý khiếu nại, mà còn có thể trở thành nguồn thông tin dự báo kinh doanh.

---

### 12. Hạn chế của bài báo

#### 12.1. Chất lượng bản chép lời chưa tốt

Do vấn đề quyền riêng tư, nhóm nghiên cứu không được trực tiếp sử dụng bản ghi âm gốc. Họ chỉ có bản văn bản được một đơn vị thứ ba chuyển từ giọng nói sang chữ.

Nếu bản chuyển lời sai, chẳng hạn:

* Nghe nhầm từ;
* Thiếu câu;
* Không nhận ra giọng địa phương;
* Không thể hiện đúng ngữ điệu;

thì AI cũng sẽ phân tích sai.

Tác giả thừa nhận chất lượng phiên âm hạn chế khiến các mô hình ngôn ngữ phức tạp hoạt động chưa hiệu quả. 

#### 12.2. Không sử dụng âm thanh gốc

Hệ thống phân tích nội dung chữ, nhưng chưa khai thác:

* Cao độ giọng nói;
* Tốc độ nói;
* Khoảng ngừng;
* Mức độ tức giận;
* Sự run giọng;
* Cách nhấn mạnh.

Đây có thể là những tín hiệu quan trọng về sự không hài lòng.

#### 12.3. Ước lượng tính cách có thể chưa chính xác

Mô hình tính cách được huấn luyện trên một bộ dữ liệu khác, sau đó áp dụng sang khách hàng của công ty tài chính.

Người nói trước camera trong bộ dữ liệu huấn luyện có thể rất khác với người gọi tổng đài để giải quyết vấn đề tài chính. Vì vậy, việc chuyển mô hình giữa hai bối cảnh có thể tạo ra sai số.

#### 12.4. Dữ liệu chỉ đến từ một công ty

Mặc dù dữ liệu lớn, nó chủ yếu đến từ một doanh nghiệp tài chính ở Úc.

Kết quả chưa chắc áp dụng nguyên vẹn cho:

* Ngân hàng Việt Nam;
* Công ty viễn thông;
* Thương mại điện tử;
* Bảo hiểm;
* Những ngôn ngữ khác tiếng Anh.

#### 12.5. Nguy cơ về quyền riêng tư và đạo đức

Phân tích lời nói và suy luận tính cách là vấn đề nhạy cảm.

Doanh nghiệp cần:

* Có cơ sở pháp lý rõ ràng;
* Thông báo mục đích sử dụng dữ liệu;
* Bảo vệ dữ liệu cá nhân;
* Tránh phân biệt đối xử;
* Không sử dụng “tính cách do AI dự đoán” như một sự thật tuyệt đối.

---

### 13. Kết luận phần tóm lược

Có thể tóm tắt toàn bộ bài báo bằng một câu:

> **Muốn biết khách hàng có sắp rời đi hay không, doanh nghiệp không chỉ nên nhìn vào tài khoản của họ, mà còn nên chú ý đến những gì họ đã nói.**

Bài báo chứng minh rằng việc kết hợp nội dung cuộc gọi với dữ liệu tài khoản có thể:

* Dự đoán nguy cơ rời bỏ tốt hơn;
* Giải thích nguyên nhân khách hàng có nguy cơ cao;
* Chia khách hàng thành các nhóm khác nhau;
* Hỗ trợ xây dựng chiến lược giữ chân cá nhân hóa.

Tuy nhiên, phần phân tích tính cách và nội dung lời nói cần được sử dụng thận trọng vì còn phụ thuộc vào chất lượng phiên âm, khả năng khái quát của mô hình và các vấn đề quyền riêng tư. Các tác giả kết luận rằng dữ liệu cuộc gọi có thể tạo ra những insight hữu ích và có khả năng mở rộng sang các lĩnh vực khác, nhưng nghiên cứu hiện mới tập trung vào dữ liệu cuộc gọi của ngành tài chính. 

---

## Phần II. Khoảng trống nghiên cứu

### A. Khoảng trống mà bài báo hướng đến giải quyết

Khoảng trống chính là:

> **Các nghiên cứu trước chủ yếu dự đoán khách hàng rời bỏ bằng dữ liệu có cấu trúc, nhưng chưa khai thác đầy đủ nội dung thực tế mà khách hàng nói trong các cuộc gọi với tổng đài.**

Cụ thể có 4 khoảng trống:

#### 1. Các nghiên cứu trước chủ yếu dùng dữ liệu dạng bảng

Các mô hình trước thường sử dụng:

* Tuổi, giới tính;
* Số dư tài khoản;
* Lịch sử giao dịch;
* Số lần gọi;
* Thời lượng cuộc gọi.

Nhưng chúng thường không phân tích **nội dung hội thoại**. Một khách hàng gọi 5 lần vì cần hướng dẫn sẽ khác với khách hàng gọi 5 lần để phàn nàn, nhưng nếu chỉ nhìn số cuộc gọi thì hệ thống khó phân biệt. 

#### 2. Dữ liệu cuộc gọi mới chỉ được sử dụng ở mức đơn giản

Một số nghiên cứu trước có sử dụng dữ liệu từ tổng đài, nhưng chỉ biến nó thành các con số như:

* Tổng số cuộc gọi;
* Độ dài cuộc gọi;
* Thời điểm gọi gần nhất.

Phần lời nói chi tiết của khách hàng vẫn chưa được khai thác đầy đủ để hiểu cảm xúc, mối quan tâm và ý định rời bỏ. 

#### 3. Phân tích cảm xúc còn đơn giản

Các nghiên cứu phân tích văn bản trước đó thường chỉ chia nội dung thành:

* Tích cực;
* Tiêu cực.

Trong khi quyết định rời bỏ còn có thể liên quan đến nhiều yếu tố tinh tế hơn như:

* Tức giận;
* Lo lắng;
* Thất vọng;
* Sự tự tin;
* Chủ đề tiền bạc;
* Phong cách giao tiếp;
* Đặc điểm tính cách.

Bài báo cho rằng chỉ dùng điểm cảm xúc tích cực hoặc tiêu cực là chưa đủ để hiểu khách hàng. 

#### 4. Mô hình dự đoán chưa giải thích được kết quả

Nhiều mô hình trước có thể dự đoán ai sẽ rời đi, nhưng không nói rõ:

* Vì sao khách hàng đó có nguy cơ cao;
* Yếu tố nào quan trọng nhất;
* Mỗi nhóm khách hàng khác nhau như thế nào;
* Doanh nghiệp nên giữ chân từng nhóm bằng cách nào.

Do đó, bài báo bổ sung máy học có khả năng giải thích, nhằm phân tích ở cấp độ toàn bộ dữ liệu, từng nhóm và từng khách hàng. 

### B. Cách diễn đạt khoảng trống nghiên cứu

> Existing customer churn prediction studies have primarily relied on structured data, such as customer demographics, account information and transaction history. Although some studies have incorporated call-center information, they generally use only basic numerical variables such as call frequency and duration, while the actual spoken content remains underexplored. Furthermore, previous text-based approaches often focus on simple sentiment analysis and provide limited explanation of why individual customers are predicted to churn. Therefore, there is a need for an interpretable churn prediction framework that integrates structured customer information with unstructured call transcripts, linguistic characteristics and personality-related features.

Bản tiếng Việt:

> Các nghiên cứu dự đoán khách hàng rời bỏ trước đây chủ yếu dựa trên dữ liệu có cấu trúc, chẳng hạn như đặc điểm nhân khẩu học, thông tin tài khoản và lịch sử giao dịch. Mặc dù một số nghiên cứu đã sử dụng dữ liệu từ tổng đài, phần lớn chỉ khai thác các biến số cơ bản như tần suất và thời lượng cuộc gọi, trong khi nội dung thực tế của cuộc hội thoại vẫn chưa được nghiên cứu đầy đủ. Ngoài ra, các phương pháp phân tích văn bản trước đây thường chỉ tập trung vào cảm xúc tích cực hoặc tiêu cực và chưa giải thích rõ lý do từng khách hàng được dự đoán sẽ rời bỏ. Vì vậy, cần có một mô hình dự đoán có khả năng giải thích, kết hợp dữ liệu khách hàng có cấu trúc với bản ghi nội dung cuộc gọi, đặc điểm ngôn ngữ và tính cách của khách hàng.

---

## Phần III. Hướng cải thiện nghiên cứu

Từ bài báo này, có thể cải thiện theo các hướng sau:

### 1. Sử dụng âm thanh gốc thay vì chỉ dùng bản chép lời

Bài báo chỉ phân tích văn bản được chuyển từ cuộc gọi sang chữ. Trong khi đó, giọng nói còn chứa nhiều tín hiệu quan trọng như:

* Mức độ tức giận;
* Tốc độ nói;
* Âm lượng;
* Khoảng ngập ngừng;
* Sự căng thẳng;
* Ngữ điệu thất vọng.

Tác giả thừa nhận họ không được truy cập trực tiếp bản ghi âm vì lý do quyền riêng tư, đồng thời chất lượng phiên âm từ bên thứ ba không tốt, làm giảm hiệu quả của các mô hình ngôn ngữ phức tạp. 

**Cải thiện:** xây dựng mô hình đa phương thức kết hợp:

> Nội dung văn bản + giọng nói + đặc điểm cuộc gọi + dữ liệu tài khoản.

---

### 2. Dùng mô hình ngôn ngữ hiện đại và phù hợp với hội thoại

Bài báo chủ yếu sử dụng:

* TF-IDF;
* Word2Vec;
* LIWC;
* BERT kết hợp BiLSTM.

Tuy nhiên, bản phiên âm kém chất lượng khiến BERT không phát huy được hiệu quả. Các tác giả vì thế phải tập trung nhiều hơn vào phương pháp dựa trên từ khóa. 

Có thể cải thiện bằng cách:

* Dùng mô hình ngôn ngữ được huấn luyện cho hội thoại tổng đài;
* Fine-tune BERT hoặc các mô hình Transformer trên dữ liệu tài chính;
* Sử dụng sentence embedding thay vì biểu diễn từng từ;
* Dùng mô hình chịu lỗi tốt với bản phiên âm sai;
* Chuẩn hóa từ viết tắt, từ nói lặp và lỗi nhận dạng giọng nói.

Ví dụ, thay vì chỉ nhận biết từ “close”, mô hình mới cần phân biệt được:

* “I want to close my account.”
* “I do not want to close my account.”
* “What happens if I close my account?”
* “My previous account was closed.”

---

### 3. Phân tích toàn bộ diễn biến cuộc hội thoại

Bài báo chủ yếu tổng hợp nội dung cuộc gọi thành các đặc trưng chung. Cách này có thể làm mất trình tự của cuộc hội thoại.

Trong thực tế, một cuộc gọi có thể diễn biến như sau:

1. Khách hàng bắt đầu bình thường;
2. Nhân viên không giải quyết được vấn đề;
3. Khách hàng trở nên tức giận;
4. Khách hàng đề cập việc đóng tài khoản.

Thông tin quan trọng không chỉ nằm ở việc khách hàng sử dụng từ nào, mà còn nằm ở:

* Từ đó xuất hiện ở thời điểm nào;
* Cảm xúc thay đổi ra sao;
* Nhân viên đã phản hồi thế nào;
* Vấn đề có được giải quyết hay không.

**Cải thiện:** mô hình hóa cuộc gọi theo từng lượt hội thoại giữa:

> Khách hàng ↔ nhân viên tổng đài.

Như vậy, hệ thống có thể đánh giá cả chất lượng xử lý của nhân viên, thay vì chỉ đánh giá khách hàng.

---

### 4. Sử dụng lịch sử nhiều cuộc gọi theo thời gian

Một khách hàng có thể gọi tổng đài nhiều lần trước khi rời đi. Bài báo có quy mô dữ liệu lớn nhưng chưa khai thác sâu diễn biến hành vi theo chuỗi thời gian.

Ví dụ:

* Tháng 1: hỏi thông tin;
* Tháng 2: phàn nàn nhẹ;
* Tháng 3: gọi lại vì vấn đề chưa được giải quyết;
* Tháng 4: yêu cầu chuyển tiền;
* Tháng 5: đóng tài khoản.

Nếu chỉ xem từng cuộc gọi riêng lẻ, mô hình có thể bỏ lỡ xu hướng ngày càng bất mãn.

**Cải thiện:** xây dựng mô hình dự đoán theo thời gian, sử dụng:

* Số cuộc gọi gần đây;
* Khoảng cách giữa các cuộc gọi;
* Sự thay đổi cảm xúc;
* Chủ đề khiếu nại lặp lại;
* Sự thay đổi số dư và giao dịch;
* Thời gian từ cuộc gọi đến khi rời bỏ.

---

### 5. Xác định rõ thời điểm dự đoán

Một vấn đề quan trọng là cần bảo đảm mọi dữ liệu đầu vào đều tồn tại **trước thời điểm dự đoán**.

Bài báo có loại bỏ các cuộc gọi trong vòng 14 ngày gần thời điểm khách hàng yêu cầu đóng tài khoản để giảm thiên lệch. Tuy nhiên, vẫn cần đánh giá chặt chẽ hơn nguy cơ rò rỉ dữ liệu.

Ví dụ, nếu cuộc gọi đã chứa câu:

> “Tôi muốn đóng tài khoản ngay hôm nay”

thì đây không còn là dự đoán sớm, mà gần như là phát hiện một quyết định đã xảy ra.

**Cải thiện:** thiết kế các mốc dự đoán rõ ràng:

* Dự đoán khách hàng sẽ rời đi trong 30 ngày;
* Trong 60 ngày;
* Trong 90 ngày;
* Chỉ sử dụng dữ liệu có trước mốc dự đoán.

Hướng này giúp mô hình sát với triển khai thực tế hơn.

---

### 6. Đánh giá trên dữ liệu tương lai thay vì chỉ chia ngẫu nhiên

Bài báo sử dụng kiểm định chéo 10 phần. Cách này hữu ích để so sánh mô hình, nhưng có thể chưa phản ánh đầy đủ môi trường thực tế, nơi mô hình được huấn luyện bằng dữ liệu cũ và dự đoán khách hàng trong tương lai.

**Cải thiện:** chia dữ liệu theo thời gian:

* Huấn luyện bằng dữ liệu giai đoạn 2011–2015;
* Kiểm định bằng dữ liệu năm 2016;
* Kiểm tra cuối cùng bằng dữ liệu năm 2017.

Cách đánh giá này cho biết mô hình có còn hiệu quả khi:

* Hành vi khách hàng thay đổi;
* Sản phẩm thay đổi;
* Chính sách phí thay đổi;
* Cách nhân viên tổng đài giao tiếp thay đổi.

---

### 7. Kiểm tra khả năng áp dụng sang doanh nghiệp và quốc gia khác

Dữ liệu trong nghiên cứu đến từ một công ty dịch vụ tài chính tại Úc. Vì vậy, chưa thể khẳng định kết quả sẽ áp dụng tốt cho:

* Ngân hàng thương mại;
* Công ty bảo hiểm;
* Viễn thông;
* Thương mại điện tử;
* Khách hàng Việt Nam;
* Các ngôn ngữ ngoài tiếng Anh.

Mặc dù tác giả cho rằng phương pháp có khả năng mở rộng sang các ngành khác, điều này vẫn cần được kiểm chứng bằng dữ liệu bên ngoài. 

**Cải thiện:** thực hiện external validation trên:

* Nhiều công ty;
* Nhiều quốc gia;
* Nhiều loại sản phẩm;
* Nhiều ngôn ngữ;
* Nhiều giai đoạn thời gian.

---

### 8. Cải thiện việc suy luận tính cách

Bài báo dự đoán Big Five từ nội dung cuộc gọi bằng mô hình được huấn luyện trên bộ dữ liệu First Impression. Bộ dữ liệu này gồm những người nói trước camera, không phải khách hàng đang gọi tổng đài để giải quyết vấn đề tài chính.

Hai bối cảnh này rất khác nhau:

* Nói trước camera thường có sự chuẩn bị;
* Gọi tổng đài thường ngắn, căng thẳng và có mục tiêu cụ thể;
* Cách nói trong một cuộc gọi không nhất thiết phản ánh tính cách ổn định.

Do đó, mô hình có thể nhầm giữa:

* Trạng thái tức thời;
* Phong cách giao tiếp;
* Tính cách lâu dài.

**Cải thiện:**

* Thu thập nhãn tính cách trực tiếp từ một phần khách hàng;
* Đánh giá độ chính xác của mô hình tính cách trên dữ liệu tổng đài;
* Thay “personality traits” bằng các đặc điểm an toàn hơn như “communication style”;
* Báo cáo độ bất định của kết quả;
* Không xem tính cách dự đoán là sự thật tuyệt đối.

---

### 9. Đánh giá công bằng và quyền riêng tư

Việc suy luận cảm xúc và tính cách từ cuộc gọi có thể tạo ra rủi ro đạo đức.

Mô hình có thể hoạt động khác nhau giữa:

* Nam và nữ;
* Người trẻ và người lớn tuổi;
* Người bản địa và người có giọng nước ngoài;
* Các nhóm văn hóa;
* Người có khuyết tật về lời nói.

**Cải thiện:** cần kiểm tra:

* Sai số theo từng nhóm khách hàng;
* Khả năng thiên lệch do giọng nói hoặc cách dùng ngôn ngữ;
* Mức độ cần thiết của từng dữ liệu nhạy cảm;
* Khả năng ẩn danh;
* Quyền phản đối việc phân tích tự động;
* Thời hạn lưu trữ cuộc gọi.

Đặc biệt, không nên đưa ra ưu đãi hoặc chất lượng dịch vụ thấp hơn chỉ vì AI suy luận một người có tính cách nào đó.

---

### 10. Dùng chỉ số đánh giá sát với hoạt động kinh doanh hơn

Bài báo chủ yếu sử dụng AUC. AUC cho biết mô hình có khả năng xếp khách hàng rời bỏ cao hơn khách hàng không rời bỏ hay không.

Tuy nhiên, doanh nghiệp thường chỉ đủ nguồn lực để tiếp cận một nhóm nhỏ, chẳng hạn top 5%, 10% hoặc 30% khách hàng có nguy cơ cao.

Vì vậy, nên bổ sung:

* Precision@Top-K;
* Recall@Top-K;
* Lift;
* Gain chart;
* PR-AUC;
* Chi phí trên mỗi khách hàng được giữ lại;
* Lợi nhuận kỳ vọng;
* Số khách hàng cần liên hệ để giữ được một người.

Ví dụ, một mô hình AUC cao chưa chắc tạo ra lợi nhuận nếu top khách hàng được chọn không thực sự có khả năng rời đi hoặc chi phí giữ chân quá lớn.

---

### 11. Kiểm tra liệu chiến lược giữ chân có thực sự hiệu quả

Bài báo dự đoán khách hàng có nguy cơ cao và đề xuất chiến lược marketing theo nhóm tính cách. Tuy nhiên, mô hình dự đoán không chứng minh được rằng chiến lược đó thực sự làm khách hàng ở lại.

Hai câu hỏi khác nhau:

* **Prediction:** Ai có khả năng rời đi?
* **Causal intervention:** Ai sẽ thay đổi quyết định nếu được nhận ưu đãi?

Một khách hàng có nguy cơ rất cao có thể vẫn rời đi dù được giảm phí. Ngược lại, một khách hàng nguy cơ trung bình có thể dễ được giữ lại hơn.

**Cải thiện:** thực hiện:

* A/B testing;
* Uplift modeling;
* Causal inference;
* Thử nghiệm các loại ưu đãi;
* So sánh nhóm được can thiệp và nhóm đối chứng.

Đây là bước quan trọng để chuyển từ “dự đoán tốt” sang “giữ chân hiệu quả”.

---

### 12. So sánh với các mô hình đơn giản hơn

Bài báo dùng hệ thống multi-stacking khá phức tạp. Tuy nhiên, cần kiểm tra xem mức cải thiện có đủ lớn để bù lại:

* Chi phí xử lý;
* Chi phí bảo trì;
* Độ phức tạp triển khai;
* Khó khăn khi giải thích;
* Rủi ro lỗi dữ liệu.

Nghiên cứu cũng nhận thấy một số kỹ thuật văn bản đơn giản như Term Importance và Lexical Information hoạt động tốt, trong khi mô hình phức tạp chưa chắc vượt trội rõ ràng.

**Cải thiện:** thực hiện ablation study, lần lượt bỏ từng nhóm dữ liệu:

* Chỉ dữ liệu tài khoản;
* Thêm từ khóa;
* Thêm ngữ cảnh;
* Thêm cảm xúc;
* Thêm tính cách;
* Thêm âm thanh;
* Thêm lịch sử theo thời gian.

Qua đó xác định chính xác phần nào thực sự tạo ra giá trị.

---

### 13. Hướng cải thiện cần ưu tiên

Nếu phát triển một nghiên cứu mới từ bài này, hướng mạnh nhất sẽ là:

> **Xây dựng mô hình dự đoán churn đa phương thức và theo thời gian, kết hợp dữ liệu tài khoản, nội dung hội thoại, đặc điểm giọng nói và lịch sử nhiều cuộc gọi; đánh giá bằng tập kiểm tra theo thời gian và thử nghiệm thực tế các chiến lược giữ chân.**

Có thể xây dựng thành ba tầng:

1. **Dự đoán:** Khách hàng nào có nguy cơ rời đi?
2. **Giải thích:** Điều gì khiến khách hàng có nguy cơ cao?
3. **Can thiệp:** Biện pháp nào có khả năng giữ được khách hàng đó?

Đây là bước tiến rõ ràng so với bài báo, vì nghiên cứu gốc chủ yếu tập trung vào hai tầng đầu, còn hiệu quả thực tế của chiến lược giữ chân chưa được kiểm chứng trực tiếp.
