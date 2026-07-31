# Phân tích bài báo: Dự đoán khách hàng thẻ tín dụng rời bỏ bằng machine learning

> **Bài báo:** *Machine Learning to Develop Credit Card Customer Churn Prediction*  
> **Trọng tâm:** So sánh cách chuẩn bị biến đầu vào và các thuật toán dự đoán churn  
> **Dữ liệu:** 10.127 khách hàng thẻ tín dụng

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** vấn đề, dữ liệu, phương pháp, kết quả và ý nghĩa ứng dụng.
2. **Khoảng trống nghiên cứu:** khoảng trống bài báo hướng đến và đánh giá phản biện.
3. **Hướng cải thiện:** đề xuất về dữ liệu, mô hình, đánh giá và giá trị kinh doanh.

---

## Phần I. Tóm lược nghiên cứu

### 1. Bài báo giải quyết vấn đề gì?

Có thể hiểu chủ đề của bài báo là:

> **Ứng dụng máy học để dự đoán khách hàng ngừng sử dụng thẻ tín dụng.**

Trong bài này, **customer churn** nghĩa là khách hàng rời bỏ ngân hàng hoặc ngừng sử dụng dịch vụ thẻ tín dụng của ngân hàng.

Mục tiêu của nghiên cứu là xây dựng một hệ thống cảnh báo sớm:

> “Khách hàng nào có khả năng sắp rời bỏ ngân hàng?”

Khi phát hiện sớm, ngân hàng có thể liên hệ với khách hàng, cải thiện dịch vụ hoặc đưa ra ưu đãi phù hợp để giữ chân họ. 

---

### 2. Ví dụ minh họa

Giả sử ngân hàng có 10.000 khách hàng.

Trong số đó, một số người bắt đầu có các dấu hiệu như:

* giao dịch ít dần;
* số lần sử dụng thẻ giảm;
* ít tương tác với ngân hàng;
* giữ dư nợ thẻ ở một mức bất thường;
* ít sử dụng các sản phẩm của ngân hàng.

Máy học sẽ xem lại dữ liệu của những khách hàng đã rời đi trong quá khứ, từ đó học ra các dấu hiệu thường xuất hiện trước khi khách hàng rời bỏ.

Sau đó, khi có khách hàng mới mang những dấu hiệu tương tự, hệ thống sẽ cảnh báo:

> “Khách hàng này có nguy cơ rời bỏ cao.”

---

### 3. Dữ liệu nghiên cứu

Nghiên cứu sử dụng dữ liệu của **10.127 khách hàng**, trong đó có **1.627 khách hàng đã rời bỏ ngân hàng**.

Mỗi khách hàng có 19 thông tin đầu vào, chẳng hạn:

* tuổi;
* giới tính;
* tình trạng hôn nhân;
* mức thu nhập;
* loại thẻ;
* thời gian đã sử dụng dịch vụ ngân hàng;
* số tháng không hoạt động;
* số lần liên hệ với ngân hàng;
* hạn mức tín dụng;
* số tiền còn nợ trên thẻ;
* tổng số tiền giao dịch;
* tổng số lần giao dịch;
* mức thay đổi số lần giao dịch;
* tỷ lệ sử dụng hạn mức thẻ.

Kết quả cần dự đoán chỉ có hai trạng thái:

* **Churn:** khách hàng rời bỏ;
* **Non-churn:** khách hàng tiếp tục sử dụng. 

---

### 4. Ba phương án chuẩn bị dữ liệu

Nghiên cứu không chỉ thử nhiều thuật toán máy học mà còn thử **ba cách chuẩn bị dữ liệu khác nhau**.

#### 4.1. Dùng toàn bộ thông tin

Tất cả 19 thông tin của khách hàng đều được đưa vào mô hình.

Có thể hiểu giống như bác sĩ sử dụng toàn bộ kết quả xét nghiệm để đưa ra chẩn đoán.

Ưu điểm là không bỏ sót thông tin.

Nhược điểm là mô hình có thể phức tạp hơn và mất nhiều thời gian xử lý.

---

#### 4.2. Gộp các thông tin dạng nhóm

Một số thông tin như:

* giới tính;
* trình độ học vấn;
* tình trạng hôn nhân;
* mức thu nhập;
* loại thẻ;

được gộp lại để phân khách hàng thành một số nhóm tương đồng.

Ví dụ:

* nhóm khách hàng trẻ, thu nhập trung bình, dùng thẻ cơ bản;
* nhóm khách hàng lớn tuổi, thu nhập cao, dùng thẻ cao cấp.

Sau đó, thay vì đưa từng thông tin riêng biệt vào mô hình, hệ thống có thể sử dụng “nhóm khách hàng” như một thông tin tổng hợp.

Phương pháp này tạo ra **bốn nhóm khách hàng**, sau đó sử dụng K-nearest neighbors để xác định một khách hàng mới thuộc nhóm nào. 

---

#### 4.3. Chỉ giữ những thông tin quan trọng

Thay vì dùng tất cả dữ liệu, hệ thống tự chọn những yếu tố có liên quan nhiều nhất đến việc khách hàng rời bỏ.

Ví dụ, nếu tuổi và giới tính không giúp dự đoán nhiều, chúng có thể bị loại bỏ.

Mục đích là tạo ra mô hình:

* đơn giản hơn;
* nhanh hơn;
* ít dữ liệu đầu vào hơn.

Ba cách chuẩn bị dữ liệu được tóm tắt như sau:

| Phương án | Dữ liệu sử dụng                                |
| --------- | ---------------------------------------------- |
| Model 1   | Tất cả biến                                    |
| Model 2   | Các biến số liên tục và một biến nhóm tổng hợp |
| Model 3   | Chỉ các biến được đánh giá là quan trọng       |



---

### 5. Các thuật toán được so sánh

Ban đầu, nhóm nghiên cứu thử nhiều thuật toán. Sau đó họ tập trung báo cáo năm thuật toán có kết quả tốt nhất:

1. **Bayesian Network**
2. **C5 Tree**
3. **CHAID Tree**
4. **Classification and Regression Tree**
5. **Neural Network**

Với người không chuyên, có thể hiểu:

* các mô hình dạng **cây quyết định** giống như một chuỗi câu hỏi “nếu – thì”;
* mạng nơ-ron học các mối quan hệ phức tạp trong dữ liệu;
* Bayesian Network sử dụng xác suất để đánh giá nguy cơ khách hàng rời bỏ.

Trong số này, **C5 Tree** cho kết quả tốt nhất. 

---

### 6. Cách C5 Tree hoạt động

Có thể hình dung C5 Tree giống một cây câu hỏi:

```text
Số lần giao dịch có giảm mạnh không?
│
├── Có
│   └── Dư nợ quay vòng thấp hay cao?
│       ├── Thấp → Nguy cơ rời bỏ cao
│       └── Cao → Xem xét thêm yếu tố khác
│
└── Không
    └── Khách hàng vẫn giao dịch thường xuyên
        → Nguy cơ rời bỏ thấp
```

Đây chỉ là ví dụ minh họa, không phải đúng nguyên văn cây trong bài báo.

Điểm mạnh của mô hình cây là ngân hàng tương đối dễ hiểu vì sao hệ thống đưa ra một dự đoán.

---

### 7. Cách chia dữ liệu

Dữ liệu được chia thành ba phần:

* **70% để huấn luyện:** cho mô hình học;
* **15% để kiểm tra:** đánh giá trên dữ liệu chưa từng thấy;
* **15% để xác thực:** hỗ trợ kiểm tra và điều chỉnh mô hình.

Có thể so sánh như việc học và thi:

* dữ liệu huấn luyện là bài tập trên lớp;
* dữ liệu xác thực là bài kiểm tra thử;
* dữ liệu kiểm tra là kỳ thi cuối cùng. 

---

### 8. Kết quả chính

#### 8.1. Mô hình tốt nhất

Kết quả tốt nhất đến từ:

> **C5 Tree kết hợp với phương pháp gộp các thông tin phân loại thành nhóm — Model 2.**

Trên tập kiểm tra, mô hình đạt:

* **Accuracy:** 96,7%;
* **Precision:** 91,9%;
* **Recall:** 89,1%;
* **F1-score:** 90,5%.



---

### 9. Diễn giải các chỉ số đánh giá

#### 9.1. Accuracy – 96,7%

Trong 100 khách hàng, mô hình dự đoán đúng trạng thái của khoảng 97 người.

Tuy nhiên, accuracy một mình chưa đủ vì số khách hàng không rời bỏ nhiều hơn đáng kể so với số khách hàng rời bỏ.

---

#### 9.2. Precision – 91,9%

Trong số những khách hàng được hệ thống cảnh báo là “có khả năng rời bỏ”, khoảng 92% thực sự thuộc nhóm rời bỏ.

Điều này giúp ngân hàng tránh lãng phí nguồn lực chăm sóc quá nhiều khách hàng không có nguy cơ.

---

#### 9.3. Recall – 89,1%

Trong số tất cả khách hàng thực sự rời bỏ, mô hình phát hiện được khoảng 89%.

Nói cách khác, mô hình vẫn có thể bỏ sót khoảng 11% khách hàng rời bỏ.

---

#### 9.4. F1-score – 90,5%

F1-score cân bằng giữa:

* cảnh báo có chính xác hay không;
* có phát hiện được phần lớn khách hàng rời bỏ hay không.

F1-score khoảng 90,5% cho thấy mô hình đạt kết quả khá tốt trên bộ dữ liệu này.

---

### 10. Các yếu tố quan trọng nhất

Ba yếu tố quan trọng nhất được tìm thấy là:

#### 10.1. Tổng số lần giao dịch

Đây là yếu tố quan trọng nhất.

Khi khách hàng bắt đầu sử dụng thẻ ít đi, đó có thể là dấu hiệu họ:

* chuyển sang thẻ của ngân hàng khác;
* không còn hài lòng;
* chuẩn bị ngừng sử dụng thẻ.

---

#### 10.2. Tổng dư nợ quay vòng trên thẻ

Đây là phần dư nợ mà khách hàng chưa thanh toán hết và tiếp tục chuyển sang kỳ sau.

Mức dư nợ này phản ánh cách khách hàng sử dụng thẻ và mức độ gắn bó tài chính với ngân hàng.

---

#### 10.3. Mức thay đổi số lần giao dịch

Không chỉ số lần giao dịch hiện tại quan trọng, mà việc nó **tăng hay giảm so với trước đây** cũng rất đáng chú ý.

Ví dụ:

* trước đây giao dịch 50 lần mỗi quý;
* gần đây chỉ còn 20 lần.

Sự sụt giảm này có thể là tín hiệu cảnh báo mạnh.

Bài báo xác định ba yếu tố trên là quan trọng nhất trong các phiên bản của mô hình C5 Tree. 

---

### 11. Một kết quả đáng chú ý

**Tổng số tiền giao dịch không phải yếu tố quan trọng nhất.**

Điều này có nghĩa là:

> Việc khách hàng giao dịch thường xuyên hay không có thể hữu ích hơn việc họ giao dịch tổng cộng bao nhiêu tiền.

Ví dụ:

* Khách hàng A thực hiện một giao dịch rất lớn nhưng hiếm khi dùng thẻ.
* Khách hàng B giao dịch thường xuyên với số tiền nhỏ.

Khách hàng B có thể thể hiện mức độ gắn bó với thẻ rõ hơn khách hàng A.

Vì vậy, nghiên cứu cho thấy ngân hàng nên quan sát **hành vi sử dụng thường xuyên và sự thay đổi hành vi**, thay vì chỉ nhìn tổng số tiền.

---

### 12. Ứng dụng thực tế

Ngân hàng có thể xây dựng một hệ thống như sau:

```text
Dữ liệu giao dịch của khách hàng
                ↓
Mô hình đánh giá nguy cơ rời bỏ
                ↓
Danh sách khách hàng rủi ro cao
                ↓
Nhân viên ngân hàng liên hệ
                ↓
Ưu đãi, hỗ trợ hoặc cải thiện dịch vụ
```

Ví dụ, hệ thống phát hiện một khách hàng:

* giảm mạnh số lần giao dịch;
* nhiều tháng không hoạt động;
* giảm sử dụng các sản phẩm của ngân hàng.

Ngân hàng có thể:

* gọi điện hỏi nguyên nhân;
* miễn phí thường niên;
* đề xuất chương trình hoàn tiền;
* hỗ trợ xử lý vấn đề về dịch vụ;
* giới thiệu loại thẻ phù hợp hơn.

---

### 13. Đóng góp chính của bài báo

Bài báo mang lại ba kết luận chính:

1. **Máy học có thể dự đoán khách hàng thẻ tín dụng có khả năng rời bỏ.**

2. **C5 Tree là mô hình tốt nhất trong các mô hình được báo cáo.**

3. **Gộp các thông tin phân loại thành một nhóm tổng hợp giúp mô hình đạt kết quả tốt nhất.**

Ngoài ra, nghiên cứu cho thấy việc lựa chọn đúng thông tin đầu vào rất quan trọng. Dùng quá nhiều biến không phải lúc nào cũng tốt; nhưng chọn quá ít biến cũng có thể làm giảm hiệu quả.

---

### 14. Hạn chế cần lưu ý

Mặc dù kết quả trên 96% nghe rất cao, vẫn không nên hiểu rằng mô hình chắc chắn hoạt động tốt ở mọi ngân hàng.

Một số hạn chế có thể thấy:

* Nghiên cứu chỉ sử dụng một bộ dữ liệu khoảng 10.000 khách hàng.
* Bài báo chưa chứng minh mô hình hoạt động tốt với dữ liệu từ nhiều quốc gia hoặc nhiều ngân hàng khác nhau.
* Dữ liệu được chia ngẫu nhiên, chưa thể hiện rõ việc huấn luyện bằng dữ liệu cũ rồi dự đoán khách hàng ở một giai đoạn tương lai.
* Tỷ lệ khách hàng rời bỏ thấp hơn nhiều so với khách hàng ở lại, nên cần đặc biệt chú ý tới sự mất cân bằng dữ liệu.
* Bài báo dự đoán khách hàng có rời bỏ hay không, nhưng không giải thích đầy đủ nguyên nhân thực sự khiến họ rời bỏ.
* Accuracy cao trên bộ dữ liệu nghiên cứu không đồng nghĩa với việc triển khai thực tế sẽ đạt đúng mức đó.

---

### 15. Tóm tắt trong một câu

> Bài báo dùng dữ liệu hành vi sử dụng thẻ để huấn luyện nhiều mô hình máy học, và phát hiện rằng mô hình cây C5 có thể dự đoán khá tốt khách hàng sắp rời bỏ; trong đó sự giảm số lần giao dịch là tín hiệu quan trọng nhất.

### 16. Ví dụ tổng hợp

Một khách hàng có dữ liệu như sau:

| Dấu hiệu                        | Trạng thái |
| ------------------------------- | ---------- |
| Trước đây dùng thẻ thường xuyên | Có         |
| Gần đây số giao dịch giảm mạnh  | Có         |
| Nhiều tháng không hoạt động     | Có         |
| Ít sử dụng sản phẩm ngân hàng   | Có         |

Mô hình có thể đánh giá:

> **Nguy cơ rời bỏ cao — ngân hàng nên chủ động liên hệ.**

Điểm quan trọng nhất của bài báo không chỉ là “mô hình đạt accuracy cao”, mà là:

> **Dữ liệu hành vi giao dịch có thể giúp ngân hàng phát hiện sự rời bỏ trước khi khách hàng chính thức ngừng sử dụng dịch vụ.**

---

## Phần II. Khoảng trống nghiên cứu

### A. Khoảng trống mà bài báo hướng đến giải quyết

Khoảng trống chính mà nhóm tác giả xác định là:

> **Các nghiên cứu trước đã xây dựng nhiều mô hình dự đoán khách hàng rời bỏ ngân hàng, nhưng chưa tập trung đầy đủ vào khách hàng sử dụng thẻ tín dụng và chưa xem xét kỹ cách lựa chọn, rút gọn các biến đầu vào để cải thiện mô hình.**

Cụ thể, bài báo đề cập ba khoảng trống sau.

#### 1. Chưa tập trung nhiều vào khách hàng thẻ tín dụng

Các nghiên cứu trước thường dự đoán churn trong:

* ngân hàng nói chung;
* viễn thông;
* thương mại điện tử;
* dịch vụ trực tuyến.

Theo nhóm tác giả, số nghiên cứu tập trung riêng vào **khách hàng thẻ tín dụng** vẫn còn hạn chế. 

---

#### 2. Chưa nghiên cứu đầy đủ ảnh hưởng của cách chọn biến đầu vào

Một mô hình dự đoán cần nhiều thông tin về khách hàng, chẳng hạn tuổi, thu nhập, loại thẻ, số lần giao dịch và dư nợ.

Tuy nhiên, các nghiên cứu trước chưa trả lời rõ:

> Nên sử dụng toàn bộ thông tin, chỉ sử dụng những thông tin quan trọng, hay gộp một số thông tin lại để mô hình dự đoán tốt hơn?

Bài báo cho rằng nhiều mô hình trước đây chưa chú trọng đúng mức đến việc lựa chọn các biến quan trọng. Vì vậy, tác giả so sánh ba cách:

1. Dùng tất cả biến.
2. Gộp các biến phân loại thành một biến nhóm.
3. Chỉ giữ các biến quan trọng bằng phương pháp lựa chọn đặc trưng.



---

#### 3. Chưa kiểm tra việc gộp các biến phân loại

Một khách hàng có nhiều thông tin dạng nhóm như:

* giới tính;
* trình độ học vấn;
* tình trạng hôn nhân;
* thu nhập;
* loại thẻ.

Thay vì đưa từng biến vào mô hình, bài báo thử **gộp chúng thành một biến đại diện cho nhóm khách hàng** bằng phương pháp phân cụm hai bước.

Khoảng trống ở đây là các nghiên cứu trước chưa đánh giá rõ liệu việc gộp nhiều biến phân loại như vậy có giúp:

* giảm số lượng biến đầu vào;
* đơn giản hóa dữ liệu;
* cải thiện khả năng dự đoán churn hay không.

Bài báo xây dựng Model 2 để kiểm tra ý tưởng này. 

---

### B. Cách diễn đạt theo phong cách học thuật

Bạn có thể trình bày khoảng trống nghiên cứu như sau:

> Mặc dù nhiều nghiên cứu đã ứng dụng máy học để dự đoán khách hàng rời bỏ trong lĩnh vực ngân hàng, phần lớn chưa tập trung cụ thể vào khách hàng thẻ tín dụng và chưa đánh giá có hệ thống ảnh hưởng của các chiến lược lựa chọn biến đầu vào đối với hiệu quả dự đoán. Đặc biệt, tác động của việc gộp các biến phân loại thành một biến đại diện cho nhóm khách hàng chưa được nghiên cứu đầy đủ. Do đó, nghiên cứu này so sánh ba phương pháp chuẩn bị biến đầu vào và nhiều thuật toán máy học nhằm xác định mô hình cũng như các đặc trưng phù hợp nhất cho dự đoán khách hàng thẻ tín dụng rời bỏ.

### C. Cách diễn giải ngắn gọn

> **Nghiên cứu trước đã dự đoán churn, nhưng chưa làm rõ nên dùng và tổ chức thông tin khách hàng như thế nào để dự đoán khách hàng thẻ tín dụng rời bỏ tốt nhất.**

### D. Nhận xét phản biện

Khoảng trống mà bài báo đưa ra **không quá mới về mặt thuật toán**. Các mô hình như cây quyết định, mạng nơ-ron, KNN và lựa chọn đặc trưng đều đã tồn tại trước đó.

Điểm mới chủ yếu nằm ở:

* so sánh ba cách xử lý biến đầu vào;
* thử gộp các biến phân loại bằng phân cụm;
* xác định các yếu tố giao dịch quan trọng nhất;
* áp dụng vào bộ dữ liệu khách hàng thẻ tín dụng cụ thể.

Vì vậy, đây thiên về **khoảng trống ứng dụng và thiết kế dữ liệu**, chứ không phải khoảng trống về việc phát minh một thuật toán máy học mới.

---

## Phần III. Hướng cải thiện nghiên cứu

Có thể cải thiện bài báo theo tám hướng chính:

### 1. Xử lý mất cân bằng dữ liệu tốt hơn

Bộ dữ liệu có **10.127 khách hàng**, nhưng chỉ **1.627 người rời bỏ**, tức nhóm churn nhỏ hơn nhiều so với nhóm không churn. 

Vì vậy, accuracy cao có thể gây hiểu lầm. Mô hình chỉ cần dự đoán phần lớn khách hàng là “không rời bỏ” cũng đã có accuracy tương đối cao.

Nên cải thiện bằng cách:

* dùng class weight;
* thử SMOTE hoặc undersampling;
* báo cáo thêm ROC-AUC và đặc biệt là PR-AUC;
* so sánh hiệu quả riêng trên nhóm churn.

---

### 2. Chia dữ liệu theo thời gian thay vì chia ngẫu nhiên

Bài báo chia dữ liệu theo tỷ lệ 70%–15%–15% cho huấn luyện, xác thực và kiểm tra. 

Tuy nhiên, trong thực tế, ngân hàng dùng dữ liệu quá khứ để dự đoán tương lai. Vì vậy, nên chia:

* dữ liệu các tháng trước để huấn luyện;
* dữ liệu các tháng sau để kiểm tra.

Ví dụ:

> Huấn luyện bằng dữ liệu từ tháng 1 đến tháng 9, dự đoán churn trong tháng 10 đến tháng 12.

Cách này phản ánh triển khai thực tế tốt hơn và tránh việc dữ liệu tương lai vô tình xuất hiện trong tập huấn luyện.

---

### 3. Định nghĩa churn rõ ràng hơn

Bài báo xem khách hàng đã đổi ngân hàng hoặc ngừng dịch vụ là churn, nhưng chưa làm rõ:

* khách hàng phải không hoạt động bao lâu mới được tính là churn;
* ngừng dùng thẻ nhưng vẫn dùng tài khoản ngân hàng có phải churn không;
* churn được dự đoán trước bao nhiêu ngày hoặc bao nhiêu tháng;
* ngân hàng có đủ thời gian can thiệp hay không.

Một nghiên cứu cải tiến nên định nghĩa cụ thể:

> Dùng dữ liệu trong 6 tháng gần nhất để dự đoán khách hàng có ngừng sử dụng thẻ trong 3 tháng tiếp theo hay không.

Điều này làm bài toán rõ ràng và có giá trị thực tiễn hơn.

---

### 4. Thử các mô hình hiện đại và baseline mạnh hơn

Bài báo tập trung vào C5 Tree, Bayesian Network, CHAID, CR-Tree và Neural Network. C5 Tree cho kết quả tốt nhất trong các mô hình được báo cáo. 

Có thể cải thiện bằng cách so sánh thêm:

* Logistic Regression làm baseline dễ giải thích;
* Random Forest;
* XGBoost;
* LightGBM;
* CatBoost;
* ensemble hoặc stacking.

Đặc biệt, CatBoost phù hợp với dữ liệu ngân hàng có nhiều biến phân loại và có thể không cần gộp thủ công các biến đó thành một biến cluster.

---

### 5. Đánh giá ổn định hơn bằng cross-validation

Kết quả hiện tại phụ thuộc vào một lần chia dữ liệu.

Nên sử dụng:

* stratified k-fold cross-validation;
* repeated cross-validation;
* kiểm định thống kê giữa các mô hình;
* khoảng tin cậy cho F1, recall và AUC.

Ví dụ, thay vì chỉ nói C5 Tree đạt F1 = 0,905, nên báo cáo:

> F1 trung bình = 0,90 ± 0,02 qua 5 lần kiểm định.

Như vậy sẽ biết mô hình thực sự ổn định hay chỉ tốt trên một lần chia dữ liệu thuận lợi.

---

### 6. Tăng khả năng giải thích mô hình

Bài báo đã báo cáo mức độ quan trọng của biến và chỉ ra ba yếu tố nổi bật:

* tổng số lần giao dịch;
* tổng dư nợ quay vòng;
* mức thay đổi số lần giao dịch. 

Tuy nhiên, feature importance chỉ cho biết biến nào quan trọng, chưa cho biết:

* giá trị tăng hay giảm làm churn cao hơn;
* mức ngưỡng nào là nguy hiểm;
* vì sao một khách hàng cụ thể bị cảnh báo.

Nên bổ sung:

* SHAP;
* partial dependence plot;
* giải thích ở mức từng khách hàng;
* các quy tắc dễ hiểu cho nhân viên ngân hàng.

Ví dụ:

> Khách hàng A có nguy cơ churn cao vì số lần giao dịch giảm 45%, không hoạt động 3 tháng và số sản phẩm sử dụng giảm.

---

### 7. Đánh giá theo giá trị kinh doanh, không chỉ theo độ chính xác

Ngân hàng không chỉ cần dự đoán đúng mà còn cần biết:

> Liên hệ khách hàng nào sẽ mang lại lợi ích kinh tế cao nhất?

Nên bổ sung các chỉ số như:

* Precision@Top-K;
* Lift@Top-10%;
* Gain chart;
* chi phí chăm sóc mỗi khách hàng;
* giá trị khách hàng;
* lợi nhuận kỳ vọng;
* cost-sensitive learning.

Ví dụ, ngân hàng chỉ đủ nguồn lực gọi cho 500 khách hàng. Khi đó câu hỏi quan trọng là:

> Trong 500 người có điểm rủi ro cao nhất, mô hình phát hiện được bao nhiêu người thực sự sẽ churn?

Chỉ số này thực tế hơn accuracy tổng thể.

---

### 8. Kiểm chứng trên dữ liệu ngân hàng khác

Kết quả hiện chỉ được kiểm tra trên một bộ dữ liệu. Do đó chưa biết mô hình có hoạt động tốt với:

* ngân hàng khác;
* quốc gia khác;
* thời kỳ kinh tế khác;
* nhóm khách hàng khác;
* sản phẩm ngoài thẻ tín dụng hay không.

Nên thực hiện external validation:

* huấn luyện trên ngân hàng A;
* kiểm tra trên ngân hàng B;
* hoặc huấn luyện trên năm trước và kiểm tra trên năm sau.

Điều này giúp đánh giá khả năng tổng quát hóa.

### 9. Hướng cải thiện cần ưu tiên

Một nghiên cứu tiếp nối mạnh hơn có thể thiết kế như sau:

> Xây dựng mô hình dự đoán khách hàng thẻ tín dụng rời bỏ theo thời gian, xử lý mất cân bằng dữ liệu, so sánh các mô hình boosting hiện đại, sử dụng SHAP để giải thích dự đoán và đánh giá hiệu quả bằng các chỉ số kinh doanh như Lift@Top-K và lợi nhuận kỳ vọng.

### 10. Đề xuất khoảng trống nghiên cứu mới

> Mặc dù nghiên cứu trước đã đạt hiệu quả dự đoán cao, việc đánh giá chủ yếu dựa trên một bộ dữ liệu và cách chia dữ liệu cố định, chưa xem xét đầy đủ tính mất cân bằng lớp, yếu tố thời gian, khả năng tổng quát hóa và giá trị kinh doanh của dự đoán. Ngoài ra, nghiên cứu mới chỉ cung cấp mức độ quan trọng tổng thể của các biến, nhưng chưa giải thích nguyên nhân dự đoán ở cấp độ từng khách hàng. Vì vậy, nghiên cứu tiếp theo có thể phát triển một mô hình churn theo thời gian, có khả năng giải thích, được đánh giá bằng cả chỉ số kỹ thuật và hiệu quả giữ chân khách hàng.
