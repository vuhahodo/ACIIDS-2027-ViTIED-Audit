# Phân tích bài báo: Machine learning và ứng dụng trực quan trong dự đoán churn ngân hàng

> **Bài báo:** *Investigating Customer Churn in Banking: A Machine Learning Approach and Visualization App for Data Science and Management*  
> **Trọng tâm:** So sánh mô hình machine learning và xây dựng ứng dụng trực quan hỗ trợ phân tích churn  
> **Dữ liệu:** Bộ dữ liệu công khai gồm 10.000 khách hàng

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** vấn đề, dữ liệu, mô hình, kết quả và giá trị ứng dụng.
2. **Khoảng trống nghiên cứu:** đóng góp mà bài báo hướng đến và những vấn đề vẫn còn lại.
3. **Hướng cải thiện:** đề xuất về dữ liệu, phương pháp đánh giá và triển khai thực tế.

---

## Phần I. Tóm lược nghiên cứu

### 1. Bài báo muốn giải quyết vấn đề gì?

Bài báo **“Investigating Customer Churn in Banking”** nghiên cứu cách dùng máy học để dự đoán **khách hàng nào có khả năng rời bỏ ngân hàng**. 

**Customer churn** có thể hiểu đơn giản là khách hàng:

* đóng tài khoản;
* ngừng sử dụng sản phẩm, dịch vụ;
* hoặc chuyển sang ngân hàng khác.

Thay vì đợi đến lúc khách hàng rời đi, ngân hàng muốn phát hiện sớm các khách hàng có nguy cơ cao để chủ động chăm sóc, ưu đãi hoặc giải quyết vấn đề cho họ. 

Có thể hình dung hệ thống này giống như một **chuông cảnh báo sớm**:

> “Khách hàng A đang có dấu hiệu muốn rời ngân hàng. Hãy liên hệ với họ trước khi quá muộn.”

---

### 2. Dữ liệu được sử dụng

Bài báo sử dụng bộ dữ liệu công khai trên Kaggle gồm **10.000 khách hàng**. Mỗi khách hàng có các thông tin như:

* độ tuổi;
* giới tính;
* quốc gia;
* điểm tín dụng;
* số năm sử dụng ngân hàng;
* số dư tài khoản;
* số sản phẩm ngân hàng đang dùng;
* có thẻ tín dụng hay không;
* có hoạt động thường xuyên hay không;
* mức lương ước tính;
* đã rời ngân hàng hay chưa.

Cột quan trọng nhất là **Exited**:

* `0`: khách hàng chưa rời ngân hàng;
* `1`: khách hàng đã rời ngân hàng.

Những thông tin nhận dạng như mã khách hàng, số thứ tự và họ tên được loại bỏ vì không giúp ích cho việc dự đoán. 

#### 2.1. Ví dụ minh họa

Giả sử ngân hàng có khách hàng:

* 52 tuổi;
* không hoạt động thường xuyên;
* số dư cao;
* đang sử dụng ba sản phẩm;
* sống tại Đức.

Máy học sẽ xem các đặc điểm này và đưa ra kết quả như:

> “Khách hàng này có nguy cơ rời ngân hàng tương đối cao.”

---

### 3. Vấn đề mất cân bằng dữ liệu

Trong 10.000 khách hàng:

* khoảng **80% không rời ngân hàng**;
* chỉ khoảng **20% đã rời ngân hàng**.

Nói cách khác, cứ khoảng 5 khách hàng thì chỉ có 1 người rời đi. 

Điều này tạo ra vấn đề gọi là **mất cân bằng dữ liệu**.

Ví dụ, một mô hình luôn nói:

> “Không ai rời ngân hàng.”

thì nó vẫn đúng khoảng 80% trường hợp. Tuy nhiên, mô hình như vậy hoàn toàn vô dụng vì không phát hiện được người thực sự muốn rời đi.

Để xử lý, nhóm tác giả sử dụng **SMOTE**. Hiểu đơn giản, SMOTE tạo thêm các trường hợp mô phỏng giống nhóm khách hàng đã rời ngân hàng để mô hình có đủ ví dụ mà học. 

---

### 4. Các mô hình được so sánh

Bài báo so sánh bốn phương pháp:

#### 4.1. Logistic Regression

Đây là phương pháp tương đối đơn giản. Nó xem mỗi yếu tố làm xác suất rời ngân hàng tăng hay giảm như thế nào.

Ví dụ:

* không hoạt động thường xuyên → tăng nguy cơ;
* sử dụng hai sản phẩm → có thể giảm nguy cơ.

#### 4.2. Support Vector Machine (SVM)

Mô hình tìm một ranh giới để chia khách hàng thành hai nhóm:

* có khả năng rời;
* không có khả năng rời.

#### 4.3. Random Forest

Có thể hình dung Random Forest là một nhóm rất nhiều “cây quyết định”.

Mỗi cây đưa ra một ý kiến, chẳng hạn:

* khách hàng lớn tuổi không?
* có hoạt động thường xuyên không?
* đang dùng bao nhiêu sản phẩm?
* số dư có cao không?

Sau đó, các cây bỏ phiếu để đưa ra quyết định cuối cùng.

#### 4.4. XGBoost

XGBoost cũng sử dụng nhiều cây quyết định, nhưng các cây được xây dựng nối tiếp nhau. Cây sau cố gắng sửa những lỗi mà cây trước đã dự đoán sai.

Bốn mô hình được huấn luyện và điều chỉnh bằng quy trình thử nhiều cấu hình để tìm ra cấu hình phù hợp. 

---

### 5. Những khách hàng nào dễ rời ngân hàng hơn?

Phân tích dữ liệu của bài báo cho thấy một số nhóm có tỷ lệ rời đi cao hơn.

#### 5.1. Khách hàng không hoạt động thường xuyên

Tỷ lệ rời ngân hàng:

* khách hàng không hoạt động: khoảng **27%**;
* khách hàng hoạt động: khoảng **14%**.

Như vậy, nhóm không hoạt động có nguy cơ rời đi gần gấp đôi. 

Đây là kết quả khá hợp lý: người ít đăng nhập, ít giao dịch hoặc ít sử dụng dịch vụ có thể không còn gắn bó với ngân hàng.

#### 5.2. Khách hàng lớn tuổi

Những khách hàng trên 40 tuổi trong dữ liệu có xu hướng rời ngân hàng nhiều hơn nhóm trẻ. 

Tuy nhiên, bài báo chỉ phát hiện mối liên hệ trong bộ dữ liệu, chưa chứng minh tuổi cao là nguyên nhân trực tiếp khiến khách hàng rời đi.

#### 5.3. Số lượng sản phẩm đang sử dụng

* Người sử dụng **hai sản phẩm** có xu hướng ở lại.
* Người sử dụng **ba sản phẩm** lại có nguy cơ rời đi cao hơn.

Điều này nghe có vẻ lạ. Có thể một số khách hàng sử dụng nhiều sản phẩm nhưng không hài lòng về phí, chất lượng hoặc cách quản lý. Tuy nhiên, đây mới là giả thuyết, không phải nguyên nhân đã được xác nhận. 

#### 5.4. Số dư tài khoản

Khách hàng có số dư trên khoảng **85.000 đơn vị tiền tệ** có xu hướng rời ngân hàng nhiều hơn.

Nhóm tác giả suy đoán rằng các khách hàng có nhiều tiền có thể nhận được ưu đãi hấp dẫn hơn từ ngân hàng khác. 

#### 5.5. Quốc gia và giới tính

Trong bộ dữ liệu này:

* khách hàng tại Đức có tỷ lệ rời đi cao hơn Pháp và Tây Ban Nha;
* khách hàng nữ có tỷ lệ rời đi cao hơn khách hàng nam.

Nhưng không nên hiểu rằng “người Đức” hoặc “phụ nữ” nói chung dễ rời ngân hàng hơn. Đây chỉ là đặc điểm của **bộ dữ liệu cụ thể** được sử dụng trong nghiên cứu, có thể còn chịu ảnh hưởng của sản phẩm, thị trường và chính sách từng khu vực. 

---

### 6. So sánh kết quả các mô hình

Kết quả sau khi cân bằng dữ liệu bằng SMOTE:

| Mô hình             | Độ chính xác | Khả năng phát hiện người rời đi |
| ------------------- | -----------: | ------------------------------: |
| Logistic Regression |        69,1% |                           71,4% |
| SVM                 |        71,9% |                           67,2% |
| Random Forest       |        78,3% |                           69,3% |
| XGBoost             |        83,9% |                           60,1% |



#### 6.1. Vì sao XGBoost chính xác nhất nhưng bài báo chọn Random Forest?

Đây là điểm quan trọng nhất.

**Accuracy – độ chính xác** cho biết mô hình dự đoán đúng tổng cộng bao nhiêu trường hợp.

**Sensitivity – khả năng phát hiện churn** cho biết trong số những khách hàng thực sự rời đi, mô hình tìm được bao nhiêu người.

Ví dụ có 100 khách hàng thực sự sắp rời:

* XGBoost phát hiện khoảng 60 người;
* Random Forest phát hiện khoảng 69 người;
* Logistic Regression phát hiện khoảng 71 người.

XGBoost có độ chính xác tổng thể cao nhất, nhưng bỏ sót nhiều khách hàng rời đi hơn. Logistic Regression phát hiện được nhiều người rời nhất nhưng dự đoán tổng thể kém chính xác hơn.

Do đó, nhóm tác giả chọn **Random Forest** vì nó tạo ra sự cân bằng tương đối tốt:

* độ chính xác: **78,3%**;
* khả năng phát hiện churn: **69,3%**.

Trong khi đó, XGBoost dẫn đầu về Accuracy, F1, AUC và Specificity. 

Nói đơn giản:

> XGBoost đạt điểm thi tổng thể cao nhất, nhưng Random Forest cân bằng tốt hơn giữa dự đoán đúng và tìm được khách hàng thật sự sắp rời đi.

---

### 7. Vai trò của ứng dụng trực quan

Ngoài việc thử nghiệm mô hình, nhóm tác giả còn phát triển một ứng dụng trực quan bằng Python và Plotly.

Ứng dụng có ba phần chính:

#### 7.1. Phân tích dữ liệu

Người dùng có thể xem:

* tỷ lệ khách hàng rời đi;
* sự khác biệt theo quốc gia, giới tính;
* phân bố độ tuổi, số dư và điểm tín dụng;
* biểu đồ so sánh các nhóm khách hàng.

#### 7.2. Phân tích mô hình

Ứng dụng hiển thị:

* độ chính xác;
* sensitivity;
* specificity;
* AUC;
* F1-score;
* những yếu tố quan trọng đối với dự đoán.

#### 7.3. Dự đoán một khách hàng cụ thể

Nhân viên nhập các thông tin như:

* tuổi;
* quốc gia;
* số dư;
* điểm tín dụng;
* số sản phẩm;
* tình trạng hoạt động.

Sau đó, hệ thống cho biết từng mô hình dự đoán khách hàng đó sẽ:

* **Churn** – rời ngân hàng;
* hoặc **Not Churn** – tiếp tục ở lại.

Các chức năng này được mô tả trong phần phát triển ứng dụng của bài báo. 

---

### 8. Cách ngân hàng sử dụng kết quả

Sau khi xác định khách hàng có nguy cơ cao, ngân hàng có thể:

* liên hệ để hỏi về trải nghiệm;
* cung cấp ưu đãi phù hợp;
* miễn hoặc giảm một số loại phí;
* đề xuất sản phẩm phù hợp hơn;
* bố trí nhân viên chăm sóc riêng;
* cải thiện những điểm khiến khách hàng không hài lòng.

Ví dụ:

> Hệ thống phát hiện một khách hàng có số dư cao, ít hoạt động và nguy cơ rời đi lớn. Ngân hàng có thể chủ động liên hệ, giới thiệu quyền lợi tài khoản cao cấp hoặc đề xuất mức lãi suất phù hợp hơn.

Mục tiêu không phải là gửi ưu đãi cho tất cả mọi người, mà là tập trung nguồn lực vào đúng nhóm có nguy cơ cao. 

---

### 9. Điểm mạnh của bài báo

Bài báo không chỉ xây dựng một mô hình mà thực hiện khá đầy đủ ba phần:

1. Làm sạch và phân tích dữ liệu khách hàng.
2. So sánh nhiều thuật toán khác nhau.
3. Xây dựng ứng dụng trực quan để người quản lý sử dụng kết quả.

Đây là điểm thực tế của nghiên cứu: kết quả không chỉ nằm trong bảng số liệu mà còn được chuyển thành một giao diện hỗ trợ quyết định. 

---

### 10. Những hạn chế cần lưu ý

Bài báo có giá trị minh họa tốt, nhưng chưa nên xem là một hệ thống sẵn sàng triển khai ngay tại ngân hàng thực tế.

#### 10.1. Dữ liệu chưa đại diện cho mọi ngân hàng

Bộ dữ liệu chỉ gồm 10.000 khách hàng và ba quốc gia. Kết quả có thể không áp dụng trực tiếp cho ngân hàng Việt Nam.

#### 10.2. Dữ liệu còn khá đơn giản

Nghiên cứu chủ yếu sử dụng thông tin hồ sơ và tài khoản. Trong thực tế, những tín hiệu hữu ích còn có thể gồm:

* tần suất đăng nhập ứng dụng;
* số lần giao dịch;
* giao dịch bị lỗi;
* khiếu nại;
* thời gian phản hồi của hỗ trợ;
* thay đổi số dư theo thời gian;
* mức độ sử dụng từng sản phẩm;
* lịch sử tương tác với ngân hàng.

#### 10.3. Chỉ cho thấy mối liên hệ, không chứng minh nguyên nhân

Ví dụ, nghiên cứu thấy khách hàng có số dư cao dễ rời hơn. Điều đó không có nghĩa số dư cao **gây ra** churn. Có thể còn nhiều yếu tố khác chưa xuất hiện trong dữ liệu.

#### 10.4. Cách chọn mô hình còn phụ thuộc mục tiêu kinh doanh

Bài báo chọn Random Forest vì cân bằng giữa Accuracy và Sensitivity. Tuy nhiên, trong ngân hàng thực tế, cần tính thêm:

* chi phí bỏ sót một khách hàng sắp rời;
* chi phí liên hệ nhầm một người không có ý định rời;
* giá trị kinh tế của từng khách hàng;
* lợi nhuận thực tế từ chiến dịch giữ chân.

Một khách hàng VIP bị bỏ sót có thể gây thiệt hại lớn hơn nhiều khách hàng thông thường. Vì vậy, mô hình tốt nhất về kỹ thuật chưa chắc là mô hình mang lại lợi nhuận cao nhất.

---

### 11. Kết luận phần tóm lược

Bài báo xây dựng một hệ thống có quy trình:

**Dữ liệu khách hàng → phân tích đặc điểm → huấn luyện 4 mô hình → dự đoán ai có nguy cơ rời đi → hiển thị trên ứng dụng → hỗ trợ ngân hàng giữ chân khách hàng.**

Kết quả chính:

* **XGBoost có độ chính xác tổng thể cao nhất: 83,9%.**
* **Logistic Regression phát hiện khách hàng rời đi tốt nhất: 71,4%.**
* **Random Forest được tác giả đánh giá là lựa chọn cân bằng nhất: Accuracy 78,3% và Sensitivity 69,3%.**
* Các yếu tố nổi bật gồm mức độ hoạt động, tuổi, quốc gia, giới tính, số sản phẩm và số dư tài khoản.
* Giá trị thực tế của hệ thống là giúp ngân hàng chủ động chăm sóc nhóm khách hàng có nguy cơ thay vì xử lý tất cả khách hàng giống nhau.

---

## Phần II. Khoảng trống nghiên cứu

### A. Khoảng trống mà bài báo hướng đến giải quyết

Bài báo xác định khoảng trống nghiên cứu như sau:

> Các nghiên cứu trước đã dùng machine learning để dự đoán khách hàng rời bỏ ngân hàng, nhưng **chưa so sánh đầy đủ nhiều thuật toán trên cùng một quy trình**, đồng thời **chưa trình bày rõ cách chuyển kết quả mô hình thành một ứng dụng trực quan hỗ trợ người quản lý ra quyết định**. 

Có thể chia khoảng trống này thành ba phần.

#### 1. Thiếu sự so sánh toàn diện giữa các mô hình

Nhiều nghiên cứu trước chỉ tập trung vào một hoặc một vài thuật toán. Vì vậy, ngân hàng khó biết mô hình nào phù hợp nhất khi phải cân bằng giữa:

* dự đoán đúng tổng thể;
* phát hiện được khách hàng thật sự sắp rời đi;
* hạn chế cảnh báo nhầm;
* khả năng xử lý nhiều biến dữ liệu.

Bài báo cố gắng lấp khoảng trống này bằng cách so sánh bốn mô hình:

* Logistic Regression;
* SVM;
* Random Forest;
* XGBoost.

Các mô hình được đánh giá bằng nhiều chỉ số như Accuracy, Sensitivity, Specificity, AUC và F1-score thay vì chỉ nhìn vào một chỉ số duy nhất. 

#### 2. Thiếu quy trình xử lý dữ liệu churn hoàn chỉnh

Dữ liệu churn thường bị mất cân bằng: số khách hàng rời đi ít hơn nhiều so với số khách hàng ở lại. Trong bộ dữ liệu của bài báo, tỷ lệ này là khoảng 20% churn và 80% không churn.

Nếu không xử lý, mô hình có thể đạt Accuracy cao nhưng vẫn bỏ sót phần lớn khách hàng sắp rời đi. Bài báo vì thế xây dựng quy trình gồm:

**làm sạch dữ liệu → loại bỏ biến không cần thiết → tạo đặc trưng mới → cân bằng dữ liệu bằng SMOTE → huấn luyện và so sánh mô hình.**

Đây được tác giả xem là một đóng góp vì nghiên cứu không chỉ thử thuật toán mà còn trình bày một quy trình tiền xử lý tương đối đầy đủ. 

#### 3. Thiếu công cụ trực quan để đưa mô hình vào sử dụng

Nhiều nghiên cứu chỉ dừng ở bảng kết quả kỹ thuật, nên người quản lý ngân hàng khó sử dụng.

Bài báo bổ sung một ứng dụng trực quan để:

* phân tích đặc điểm khách hàng;
* so sánh hiệu suất các mô hình;
* xem yếu tố quan trọng;
* nhập thông tin một khách hàng;
* nhận dự đoán churn từ từng mô hình.

Khoảng trống ở đây là sự thiếu kết nối giữa **nghiên cứu machine learning** và **công cụ hỗ trợ quyết định cho người không chuyên kỹ thuật**. 

---

### B. Cách diễn đạt khoảng trống nghiên cứu

> Mặc dù nhiều nghiên cứu trước đã áp dụng các thuật toán machine learning để dự đoán khách hàng rời bỏ trong lĩnh vực ngân hàng, phần lớn các nghiên cứu chưa thực hiện sự so sánh toàn diện giữa nhiều mô hình trong cùng một quy trình xử lý dữ liệu, đặc biệt khi dữ liệu churn bị mất cân bằng. Bên cạnh đó, việc chuyển đổi kết quả dự đoán thành một công cụ trực quan, dễ sử dụng nhằm hỗ trợ nhà quản lý phân tích khách hàng và đưa ra quyết định giữ chân vẫn chưa được thể hiện đầy đủ. Do đó, nghiên cứu này so sánh nhiều thuật toán machine learning, xử lý mất cân bằng dữ liệu và phát triển một ứng dụng trực quan phục vụ phân tích và dự đoán churn.

---

### C. Đánh giá mức độ đóng góp

Xét dưới góc độ phản biện khoa học, khoảng trống của bài này tương đối thiên về **ứng dụng và triển khai**, chưa phải một khoảng trống học thuật mới sâu sắc.

Bài báo chủ yếu:

* dùng bộ dữ liệu Kaggle đã phổ biến;
* thử các mô hình machine learning truyền thống;
* dùng SMOTE;
* so sánh chỉ số;
* xây dựng dashboard.

Các kỹ thuật này đều đã tồn tại. Điểm mới chủ yếu là **kết hợp chúng thành một quy trình và ứng dụng hoàn chỉnh**, chứ không đề xuất thuật toán hoặc phương pháp dự đoán mới.

### D. Những khoảng trống vẫn chưa được giải quyết

#### 1. Dữ liệu không phản ánh hành vi ngân hàng số theo thời gian

Bộ dữ liệu chủ yếu gồm thông tin tĩnh như tuổi, giới tính, số dư và số sản phẩm. Nó thiếu các tín hiệu hành vi quan trọng như:

* tần suất đăng nhập ứng dụng;
* số lượng giao dịch gần đây;
* mức giảm hoạt động theo thời gian;
* lỗi giao dịch;
* khiếu nại;
* chất lượng hỗ trợ;
* sự thay đổi số dư;
* thời điểm sử dụng sản phẩm gần nhất.

Do đó, nghiên cứu chưa thật sự dự đoán churn dựa trên **hành trình và sự thay đổi hành vi của khách hàng**.

#### 2. Chưa kiểm tra mô hình trên dữ liệu ngân hàng thực tế khác

Mô hình được đánh giá trên một bộ dữ liệu duy nhất. Bài báo chưa chứng minh rằng mô hình vẫn hoạt động tốt khi:

* áp dụng ở ngân hàng khác;
* áp dụng tại quốc gia khác;
* dữ liệu thay đổi theo thời gian;
* hành vi khách hàng thay đổi.

#### 3. Chưa tối ưu theo lợi ích kinh doanh

Bài báo chọn Random Forest dựa trên sự cân bằng giữa Accuracy và Sensitivity. Tuy nhiên, mô hình churn trong thực tế cần trả lời:

> Giữ chân khách hàng này có mang lại lợi nhuận không?

Nghiên cứu chưa tính đến:

* giá trị vòng đời khách hàng;
* chi phí gửi ưu đãi;
* chi phí liên hệ khách hàng;
* xác suất khách hàng chấp nhận ưu đãi;
* lợi nhuận thu được nếu giữ chân thành công.

#### 4. Chưa giải thích nguyên nhân churn

Mô hình phát hiện nhóm khách hàng có nguy cơ cao nhưng chưa xác định rõ:

* vì sao họ muốn rời đi;
* hành động nào nên được áp dụng;
* ưu đãi nào phù hợp với từng khách hàng.

Vì vậy, mô hình chủ yếu trả lời **“ai có thể rời đi?”**, nhưng chưa trả lời tốt **“vì sao?”** và **“nên làm gì?”**.

#### 5. Chưa có đánh giá theo thời gian thực

Bài báo đề cập khả năng giám sát thời gian thực của ứng dụng, nhưng phần thử nghiệm chủ yếu dựa trên dữ liệu tĩnh. Chưa có bằng chứng rằng hệ thống được triển khai với dòng dữ liệu thực tế và dự đoán khách hàng trước khi họ rời đi.

---

### E. Tổng kết khoảng trống nghiên cứu

**Khoảng trống mà tác giả tuyên bố:**

> Thiếu một nghiên cứu vừa so sánh nhiều mô hình machine learning, vừa xử lý dữ liệu churn mất cân bằng, vừa cung cấp ứng dụng trực quan hỗ trợ ngân hàng ra quyết định.

**Khoảng trống lớn hơn mà bài báo vẫn để lại:**

> Chưa sử dụng dữ liệu hành vi ngân hàng số theo thời gian, chưa kiểm chứng trên nhiều ngân hàng, chưa tối ưu theo lợi nhuận kinh doanh và chưa giải thích rõ nguyên nhân cũng như hành động giữ chân phù hợp cho từng khách hàng.

---

## Phần III. Hướng cải thiện nghiên cứu

### A. Cải thiện phương pháp và giá trị ứng dụng

Từ bài báo này, có thể cải thiện theo các hướng chính sau để nghiên cứu mạnh hơn và gần với thực tế ngân hàng hơn.

#### 1. Dùng dữ liệu hành vi thực tế thay vì chủ yếu là dữ liệu tĩnh

Bài báo hiện dùng các biến như tuổi, giới tính, quốc gia, số dư, điểm tín dụng, số sản phẩm và trạng thái hoạt động. Đây phần lớn là thông tin hồ sơ hoặc ảnh chụp tại một thời điểm. 

Có thể bổ sung:

* số lần đăng nhập ứng dụng trong 7, 30 và 90 ngày;
* số giao dịch gần đây;
* mức giảm tần suất sử dụng;
* số lần giao dịch thất bại;
* khiếu nại và lịch sử hỗ trợ;
* thay đổi số dư theo thời gian;
* thời gian kể từ giao dịch gần nhất;
* mức độ sử dụng từng sản phẩm.

Điều này quan trọng vì churn thường không xảy ra đột ngột. Khách hàng thường giảm dần mức độ sử dụng trước khi rời đi.

#### 2. Chuyển từ dữ liệu tĩnh sang dự đoán theo thời gian

Nghiên cứu hiện xem churn như một bài toán phân loại đơn giản:

> Khách hàng đã rời hay chưa?

Một nghiên cứu tốt hơn nên xác định rõ:

> Khách hàng có rời ngân hàng trong 30, 60 hoặc 90 ngày tới hay không?

Khi đó cần bảo đảm mọi thông tin đầu vào đều có trước thời điểm dự đoán. Cách này giúp tránh việc mô hình vô tình sử dụng dữ liệu xuất hiện sau khi khách hàng đã có dấu hiệu rời đi.

Ngoài ra, nên chia dữ liệu theo thời gian:

* huấn luyện trên giai đoạn cũ;
* kiểm tra trên giai đoạn mới.

Cách chia này thực tế hơn việc chia ngẫu nhiên vì hành vi khách hàng và chính sách ngân hàng có thể thay đổi theo thời gian.

#### 3. Xử lý mất cân bằng dữ liệu cẩn thận hơn

Bài báo dùng SMOTE vì dữ liệu có khoảng 20% khách hàng churn và 80% không churn. 

SMOTE tạo thêm các khách hàng churn tổng hợp. Tuy nhiên, cần cải thiện quy trình:

* chỉ áp dụng SMOTE trên tập huấn luyện;
* không áp dụng trước khi chia train-test;
* so sánh với class weighting;
* thử undersampling có kiểm soát;
* thử Balanced Random Forest;
* đánh giá mô hình trên dữ liệu kiểm tra nguyên bản, không cân bằng nhân tạo.

Nếu SMOTE được dùng trước khi chia dữ liệu, thông tin từ tập kiểm tra có thể rò rỉ vào tập huấn luyện, làm kết quả cao hơn thực tế.

#### 4. Đánh giá bằng chỉ số phù hợp hơn với churn

Bài báo sử dụng Accuracy, Sensitivity, Specificity, AUC và F1-score. 

Các chỉ số này hữu ích, nhưng với dữ liệu mất cân bằng nên bổ sung:

* **Precision-Recall AUC**: phù hợp hơn ROC-AUC khi nhóm churn ít;
* **Precision**: trong số người được cảnh báo, bao nhiêu người thực sự churn;
* **Recall**: phát hiện được bao nhiêu khách hàng churn;
* **Top-k recall hoặc lift**: trong 5% hoặc 10% khách hàng rủi ro cao nhất, tìm được bao nhiêu churn;
* **Calibration**: xác suất 70% có thực sự tương ứng với khoảng 70% churn không;
* **Confusion matrix theo từng ngưỡng**.

Thay vì chọn mô hình chỉ từ Accuracy và Sensitivity, nên chọn ngưỡng dự đoán dựa trên năng lực chăm sóc thực tế của ngân hàng.

Ví dụ, nếu ngân hàng chỉ có thể liên hệ 1.000 khách hàng mỗi tháng, cần đánh giá chất lượng của 1.000 người có điểm rủi ro cao nhất.

#### 5. Tối ưu theo lợi nhuận thay vì chỉ theo độ chính xác

Bài báo chọn Random Forest vì cân bằng tương đối tốt giữa Accuracy 78,3% và Sensitivity 69,3%, trong khi XGBoost có Accuracy cao hơn nhưng Sensitivity thấp hơn. 

Tuy nhiên, trong thực tế, câu hỏi quan trọng hơn là:

> Mô hình nào giúp ngân hàng kiếm thêm hoặc tránh mất nhiều tiền nhất?

Nên bổ sung:

* giá trị vòng đời của khách hàng;
* lợi nhuận dự kiến nếu giữ chân thành công;
* chi phí gọi điện hoặc gửi ưu đãi;
* chi phí cảnh báo nhầm;
* xác suất khách hàng phản hồi chiến dịch;
* mức ưu đãi cần cung cấp.

Ví dụ, hai khách hàng đều có nguy cơ churn 70%, nhưng:

* khách hàng A mang lại lợi nhuận 1 triệu đồng/năm;
* khách hàng B mang lại 50 triệu đồng/năm.

Ngân hàng không nên ưu tiên hai người giống nhau.

Một phiên bản tốt hơn có thể xây dựng:

$$
\text{Giá trị kỳ vọng}
= P(\text{churn})
\times P(\text{giữ chân thành công})
\times \text{Giá trị khách hàng}
- \text{Chi phí can thiệp}
$$

#### 6. Giải thích mô hình rõ hơn

Bài báo có hiển thị feature importance trong ứng dụng, nhưng mức giải thích vẫn còn giới hạn. 

Có thể dùng SHAP để trả lời ở cấp từng khách hàng:

> Khách hàng này có nguy cơ rời đi vì:
>
> * 60 ngày không hoạt động;
> * số dư giảm mạnh;
> * chỉ còn sử dụng một sản phẩm;
> * vừa phát sinh nhiều giao dịch lỗi.

Điều này hữu ích hơn một dự đoán đơn thuần “churn” hoặc “not churn”, vì nhân viên ngân hàng cần biết lý do để chọn biện pháp phù hợp.

Cũng cần phân biệt:

* yếu tố có liên hệ với churn;
* nguyên nhân thực sự gây churn.

Ví dụ, bài báo thấy khách hàng Đức có tỷ lệ churn cao hơn, nhưng không nên trực tiếp dùng quốc tịch làm cơ sở chăm sóc. Có thể nguyên nhân thật sự là chất lượng dịch vụ, phí hoặc sản phẩm tại thị trường đó. 

#### 7. Thử thêm mô hình và baseline

Bài báo so sánh Logistic Regression, SVM, Random Forest và XGBoost. 

Có thể bổ sung:

* LightGBM;
* CatBoost;
* Explainable Boosting Machine;
* neural network nếu dữ liệu đủ lớn;
* survival analysis;
* time-to-event models.

Tuy nhiên, không nhất thiết mô hình phức tạp hơn sẽ tốt hơn. Nên có baseline đơn giản như:

* dự đoán tất cả là không churn;
* luật nghiệp vụ;
* Logistic Regression không SMOTE;
* mô hình chỉ dùng hành vi gần đây.

Điều này giúp chứng minh mô hình mới thực sự tạo ra cải thiện.

#### 8. Kiểm chứng trên nhiều ngân hàng và nhiều thời kỳ

Bộ dữ liệu chỉ có 10.000 khách hàng và ba quốc gia. 

Nghiên cứu nên được kiểm tra trên:

* một ngân hàng khác;
* một giai đoạn khác;
* thị trường Việt Nam;
* khách hàng mobile banking;
* các phân khúc khách hàng khác nhau.

Cũng nên báo cáo riêng kết quả theo:

* tuổi;
* giới tính;
* khu vực;
* khách hàng mới và lâu năm;
* khách hàng có giá trị cao và thấp.

Điều này giúp phát hiện mô hình có hoạt động kém hoặc tạo thiên lệch với một nhóm nào đó không.

#### 9. Đánh giá tác động thực tế bằng thử nghiệm chiến dịch

Bước cuối cùng không nên chỉ là kiểm tra dự đoán trên dữ liệu lịch sử.

Có thể thực hiện thử nghiệm:

* nhóm A được ngân hàng can thiệp theo đề xuất của mô hình;
* nhóm B hoạt động theo quy trình hiện tại;
* so sánh tỷ lệ churn sau 1–3 tháng.

Khi đó mới trả lời được:

> Mô hình có thực sự giúp giảm churn hay chỉ dự đoán đúng người sẽ rời?

Đây là khác biệt giữa một mô hình dự đoán tốt và một hệ thống tạo ra giá trị kinh doanh.

### B. Đề xuất nghiên cứu kế thừa

Một đề tài kế thừa mạnh từ bài này có thể là:

> Xây dựng mô hình dự đoán churn khách hàng mobile banking bằng dữ liệu hành vi theo thời gian, kết hợp giải thích mô hình và tối ưu chiến lược giữ chân theo giá trị kinh tế của khách hàng.

Quy trình đề xuất:

**Dữ liệu hồ sơ + lịch sử giao dịch + hành vi ứng dụng → tạo đặc trưng theo thời gian → chia tập theo thời gian → so sánh LightGBM, XGBoost, CatBoost và Logistic Regression → giải thích bằng SHAP → đánh giá Top-k và lợi nhuận giữ chân.**

Điểm cải tiến quan trọng nhất không phải chỉ thêm nhiều thuật toán, mà là chuyển từ:

> “Dự đoán ai đã churn trong một bộ dữ liệu Kaggle”

sang:

> “Dự đoán trước ai sẽ churn, tại thời điểm nào, vì lý do gì và nên ưu tiên giữ chân ai.”

### C. Lộ trình cải thiện chi tiết

Từ bài này, có thể cải thiện mạnh nhất ở các điểm sau:

#### 1. Dùng dữ liệu thực tế và dữ liệu theo thời gian

Bài báo dùng bộ dữ liệu Kaggle gồm 10.000 khách hàng, chủ yếu là dữ liệu tĩnh như tuổi, giới tính, số dư, điểm tín dụng và số sản phẩm. 

Nên bổ sung:

* số lần đăng nhập mobile banking;
* số giao dịch trong 7, 30, 90 ngày;
* số ngày từ lần giao dịch gần nhất;
* xu hướng giảm số dư;
* số giao dịch thất bại;
* lịch sử khiếu nại;
* mức độ sử dụng từng dịch vụ.

Như vậy mô hình không chỉ nhìn “khách hàng là ai” mà còn biết “hành vi của họ đang thay đổi như thế nào”.

#### 2. Xác định churn rõ ràng hơn

Bài báo dùng biến `Exited` để biểu thị khách hàng đã rời ngân hàng hay chưa. Tuy nhiên, trong thực tế cần định nghĩa cụ thể:

* không đăng nhập 90 ngày có phải churn không;
* đóng tài khoản mới được xem là churn;
* ngừng dùng mobile banking nhưng vẫn giữ tài khoản có phải churn không;
* dự đoán churn trong 30, 60 hay 90 ngày tới.

Định nghĩa target rõ sẽ giúp mô hình có ý nghĩa thực tế hơn.

#### 3. Chia dữ liệu theo thời gian

Thay vì chia ngẫu nhiên train và test, nên:

* huấn luyện bằng dữ liệu các tháng trước;
* kiểm tra bằng dữ liệu các tháng sau.

Điều này mô phỏng đúng tình huống ngân hàng dùng dữ liệu quá khứ để dự đoán tương lai và hạn chế rò rỉ dữ liệu.

#### 4. Xử lý mất cân bằng tốt hơn

Dữ liệu có khoảng 80% khách hàng không churn và 20% churn. 

Bài báo dùng SMOTE để tạo thêm mẫu churn. Có thể cải thiện bằng cách so sánh:

* SMOTE;
* class weight;
* undersampling;
* Balanced Random Forest;
* SMOTE kết hợp Tomek Links;
* focal loss.

Quan trọng nhất là chỉ áp dụng SMOTE trên tập huấn luyện, không áp dụng lên tập kiểm tra.

#### 5. Thử thêm các mô hình hiện đại

Bài báo so sánh Logistic Regression, SVM, Random Forest và XGBoost. 

Có thể thử thêm:

* LightGBM;
* CatBoost;
* Explainable Boosting Machine;
* neural network;
* survival analysis.

Đặc biệt, survival analysis có thể dự đoán không chỉ khách hàng có churn hay không mà còn ước lượng **khi nào họ có thể churn**.

#### 6. Không nên chọn mô hình chỉ bằng Accuracy

XGBoost có Accuracy cao nhất, khoảng 83,9%, trong khi Random Forest được chọn vì cân bằng hơn giữa Accuracy và Sensitivity. 

Nên bổ sung các chỉ số:

* Precision;
* Recall;
* PR-AUC;
* F1-score;
* Recall@Top 5%;
* Recall@Top 10%;
* Lift;
* NDCG;
* calibration.

Ví dụ, ngân hàng chỉ đủ nhân sự liên hệ 10% khách hàng thì quan trọng nhất là:

> Trong 10% khách hàng được mô hình xếp rủi ro cao nhất, có bao nhiêu người thực sự churn?

#### 7. Tối ưu theo lợi nhuận kinh doanh

Không phải khách hàng churn nào cũng có giá trị giống nhau.

Nên kết hợp:

* xác suất churn;
* giá trị vòng đời khách hàng;
* chi phí ưu đãi;
* chi phí liên hệ;
* khả năng giữ chân thành công.

Có thể ưu tiên theo công thức:

$$
\text{Giá trị kỳ vọng}
= P(\text{churn})
\times P(\text{giữ chân thành công})
\times \text{Giá trị khách hàng}
- \text{Chi phí can thiệp}
$$

Như vậy, hệ thống không chỉ dự đoán ai sẽ rời mà còn xác định ai đáng ưu tiên giữ chân.

#### 8. Giải thích dự đoán cho từng khách hàng

Bài báo có hiển thị feature importance, nhưng vẫn chủ yếu giải thích ở mức toàn bộ mô hình. 

Có thể dùng SHAP để hiển thị:

> Khách hàng A có nguy cơ churn cao vì:
>
> * 60 ngày không hoạt động;
> * số dư giảm 40%;
> * chỉ sử dụng một sản phẩm;
> * có ba lần giao dịch thất bại gần đây.

Điều này giúp nhân viên ngân hàng biết nên hành động như thế nào.

#### 9. Phân biệt tương quan và nguyên nhân

Bài báo cho thấy khách hàng Đức, khách hàng nữ hoặc khách hàng có số dư cao có tỷ lệ churn lớn hơn. 

Tuy nhiên, những đặc điểm này không nhất thiết là nguyên nhân trực tiếp. Nguyên nhân thật có thể là:

* chất lượng dịch vụ tại từng khu vực;
* mức phí;
* sản phẩm không phù hợp;
* trải nghiệm ứng dụng;
* chương trình cạnh tranh của ngân hàng khác.

Nên bổ sung khảo sát, dữ liệu phản hồi hoặc phân tích nguyên nhân để tránh đưa ra kết luận sai.

#### 10. Kiểm chứng trên nhiều bộ dữ liệu

Bài báo chỉ thử nghiệm trên một bộ dữ liệu. Nên kiểm tra thêm:

* dữ liệu ngân hàng khác;
* dữ liệu Việt Nam;
* dữ liệu mobile banking;
* các giai đoạn khác nhau;
* từng nhóm khách hàng riêng.

Điều này giúp đánh giá mô hình có thực sự tổng quát hay chỉ hoạt động tốt trên một bộ dữ liệu cụ thể.

#### 11. Đánh giá công bằng của mô hình

Vì mô hình dùng giới tính, tuổi và quốc gia, cần kiểm tra xem mô hình có thiên lệch không.

Nên so sánh:

* Recall giữa nam và nữ;
* tỷ lệ cảnh báo sai theo độ tuổi;
* độ chính xác giữa các khu vực;
* tác động khi loại bỏ các biến nhạy cảm.

Mục tiêu là tránh việc một nhóm khách hàng bị đánh dấu rủi ro cao chỉ vì đặc điểm nhân khẩu học.

#### 12. Thử nghiệm hiệu quả giữ chân trong thực tế

Dự đoán đúng chưa có nghĩa là giảm churn thành công.

Nên tiến hành A/B testing:

* nhóm 1 nhận ưu đãi hoặc chăm sóc dựa trên mô hình;
* nhóm 2 dùng quy trình thông thường;
* so sánh tỷ lệ churn và lợi nhuận sau vài tháng.

Đây là bước quan trọng để chứng minh mô hình tạo ra giá trị kinh doanh thật.

### D. Hướng cải tiến cần ưu tiên

Một nghiên cứu kế thừa tốt có thể tập trung vào:

> **Dự đoán churn khách hàng mobile banking tại Việt Nam bằng dữ liệu hành vi theo thời gian, kết hợp mô hình giải thích được và tối ưu chiến lược giữ chân theo giá trị khách hàng.**

Quy trình đề xuất:

**Dữ liệu hồ sơ + hành vi giao dịch + hành vi ứng dụng → tạo đặc trưng theo thời gian → chia dữ liệu theo thời gian → LightGBM/XGBoost/CatBoost → giải thích bằng SHAP → đánh giá Top-k và lợi nhuận giữ chân.**

Điểm cải thiện cốt lõi là chuyển từ:

> “Dự đoán khách hàng nào đã churn trong dữ liệu Kaggle”

sang:

> “Dự đoán trước khách hàng nào sẽ churn, khi nào họ có thể rời, vì sao và ngân hàng nên ưu tiên giữ chân ai.”
