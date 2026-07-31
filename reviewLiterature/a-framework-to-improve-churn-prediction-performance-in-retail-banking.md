# Phân tích bài báo: Cải thiện hiệu suất dự đoán churn trong ngân hàng bán lẻ

> **Bài báo:** *A Framework to Improve Churn Prediction Performance in Retail Banking*  
> **Trọng tâm:** Cải thiện quy trình chuẩn bị dữ liệu trước khi huấn luyện mô hình dự đoán churn  
> **Bối cảnh thực nghiệm:** Dữ liệu khách hàng của một ngân hàng tại Brazil

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** vấn đề, framework, dữ liệu, kết quả và giá trị thực tiễn.
2. **Khoảng trống nghiên cứu:** những hạn chế của hướng nghiên cứu trước mà bài báo muốn giải quyết.
3. **Hướng cải thiện:** các đề xuất để nâng cao khả năng tổng quát hóa và giá trị kinh doanh.

---

## Phần I. Tóm lược nghiên cứu

Phần này giải thích bài báo theo cách dễ hiểu cho người không có nền tảng AI hoặc Data Science.

### 1. Ý tưởng chính của bài báo

> **Muốn dự đoán khách hàng nào sắp rời bỏ ngân hàng thì không chỉ cần mô hình AI tốt, mà quan trọng hơn là phải chuẩn bị dữ liệu thật tốt trước khi đưa vào AI.** 

Đó chính là thông điệp lớn nhất của bài báo.

---

### 2. Bài báo giải quyết vấn đề gì?

Hãy tưởng tượng một ngân hàng có:

* 3 triệu khách hàng
* nhưng chỉ khoảng **2%** khách hàng sắp rời đi (churn). 

Ví dụ:

| Khách hàng | Có rời đi không |
| ---------- | --------------- |
| A          | Không           |
| B          | Không           |
| C          | Không           |
| ...        | ...             |
| Z          | Có              |

Nếu AI học từ dữ liệu này, nó sẽ nghĩ:

> "Cứ đoán **Không rời đi** là đúng tới 98% rồi."

Nghe có vẻ chính xác.

Nhưng...

Nó **không tìm được đúng những người sắp bỏ đi**, mà đây mới là điều ngân hàng cần.

Đó gọi là **mất cân bằng dữ liệu (imbalanced data).** 

---

### 3. Điểm khác biệt của bài báo

Các nghiên cứu trước thường làm như sau:

```text
Dữ liệu
      ↓
AI
      ↓
Kết quả
```

Họ chỉ thay đổi:

* Random Forest
* XGBoost
* Neural Network
* Logistic Regression

để xem mô hình nào tốt hơn.

---

Bài báo này nói rằng:

> Khoan đã.

Có thể **AI không phải vấn đề.**

Có thể **dữ liệu chuẩn bị chưa tốt.**

Vì vậy họ tập trung vào bước:

```text
Dữ liệu
      ↓
Chuẩn bị dữ liệu thật kỹ
      ↓
AI
      ↓
Kết quả tốt hơn
```

Đây là đóng góp lớn nhất của nghiên cứu. 

---

### 4. Framework hoạt động như thế nào?

Có thể hình dung giống một dây chuyền.

```text
Dữ liệu gốc

↓

Bước 1
Tạo thêm đặc trưng mới

↓

Bước 2
Bổ sung khách hàng churn giả

↓

Bước 3
Loại bớt khách hàng bình thường dư thừa

↓

Bước 4
Tìm tham số AI tốt nhất

↓

Bước 5
Huấn luyện AI

↓

Bước 6
Đánh giá kết quả
```

Đó là toàn bộ framework của bài báo. 

---

#### 4.1. Tạo thêm thông tin (Feature Engineering)

Đây là phần quan trọng nhất.

Ban đầu dữ liệu chỉ có:

* tuổi
* giới tính
* thu nhập
* số dư

Nhưng như vậy chưa đủ.

Họ tạo thêm các thông tin mới như:

Ví dụ với một khách hàng:

* lần giao dịch gần nhất cách bao lâu?
* mỗi tháng giao dịch bao nhiêu lần?
* tiêu bao nhiêu tiền?
* dùng app ngân hàng nhiều không?
* có đầu tư không?
* có dùng thẻ tín dụng không?

Những thông tin này phản ánh **hành vi**, thường có giá trị dự đoán hơn thông tin cá nhân. Họ xây dựng các đặc trưng theo ý tưởng **RFM (Recency, Frequency, Monetary)** và mở rộng theo từng nhóm sản phẩm của ngân hàng.  

---

#### 4.2. Tạo thêm khách hàng churn (ADASYN)

Giả sử có:

```text
9800 khách ở lại

200 khách rời đi
```

AI gần như không học được mẫu của nhóm 200 người.

Vì vậy họ dùng **ADASYN**.

Thay vì sao chép 200 người này, ADASYN **tạo ra các khách hàng giả nhưng hợp lý**, đặc biệt ở những trường hợp khó phân biệt với nhóm ở lại. Điều này giúp AI học rõ ranh giới giữa hai nhóm hơn. 

---

#### 4.3. Bỏ bớt khách hàng ở lại (NEARMISS)

Sau khi thêm khách hàng churn giả,

vẫn còn quá nhiều khách hàng bình thường.

Ví dụ:

```text
9800 ở lại

220 churn
```

NEARMISS sẽ:

* loại bỏ những khách hàng ở lại quá giống nhau hoặc ít giá trị,
* giữ lại những trường hợp "khó" để AI học tốt hơn.

Kết quả là dữ liệu trở nên cân bằng hơn mà vẫn giữ được thông tin quan trọng. 

---

#### 4.4. Tối ưu tham số và huấn luyện mô hình

Sau khi dữ liệu đã được chuẩn bị kỹ, họ mới dùng AI.

Thử hai mô hình:

* XGBoost
* Elastic Net

Đồng thời tự động tìm bộ tham số tối ưu (Bayesian optimization) trước khi huấn luyện. 

---

### 5. Đóng góp cốt lõi

Họ không cố tạo AI mới.

Họ dùng những mô hình AI vốn đã rất phổ biến.

Điểm mới là:

> **Chuẩn bị dữ liệu thông minh hơn.**

Điều này giúp mô hình dự đoán tốt hơn đáng kể.

---

### 6. Quy mô dữ liệu

Nghiên cứu được kiểm chứng trên:

* hơn **3,28 triệu khách hàng**
* khoảng **170 triệu giao dịch**
* chỉ **2,25% khách hàng thực sự churn**.  

Đây là quy mô rất lớn nên kết quả có giá trị thực tiễn cao.

---

### 7. Kết quả chính

Framework đầy đủ gồm:

* Feature Engineering
* ADASYN
* NEARMISS
* XGBoost

đạt kết quả tốt nhất trong các cấu hình được so sánh, vượt các cách làm khác về nhiều chỉ số như PR-AUC, Accuracy, Recall và Specificity. 

---

### 8. Ý nghĩa đối với lãnh đạo doanh nghiệp

Có thể tóm tắt chỉ bằng một ví dụ:

> Một bác sĩ giỏi cũng khó chẩn đoán nếu hồ sơ bệnh án thiếu thông tin hoặc mất cân đối. Bài báo này không tạo ra "bác sĩ AI" mới, mà tập trung vào việc **chuẩn bị hồ sơ bệnh án tốt hơn** trước khi bác sĩ xem. Nhờ vậy, cùng một AI nhưng khả năng phát hiện khách hàng sắp rời bỏ ngân hàng được cải thiện rõ rệt.

Đó chính là giá trị cốt lõi của nghiên cứu này.

---

## Phần II. Khoảng trống nghiên cứu

Khoảng trống nghiên cứu của bài báo **không nằm ở việc phát minh một mô hình AI mới**, mà nằm ở **quy trình chuẩn bị dữ liệu (data preprocessing)** trước khi huấn luyện mô hình.

Trong phần *Introduction* và *Literature Review*, tác giả xây dựng khoảng trống nghiên cứu theo logic sau.

---

### 1. Các nghiên cứu trước tập trung vào mô hình AI

Các nghiên cứu trước chủ yếu trả lời câu hỏi:

> **Dùng Random Forest, SVM, XGBoost hay Neural Network thì mô hình nào tốt hơn?**

Nói cách khác, họ dành phần lớn công sức để cải thiện **classification model**.  

---

### 2. Ít nghiên cứu chú ý đến bước chuẩn bị dữ liệu

Theo tác giả,

trước khi AI học, dữ liệu phải trải qua rất nhiều bước:

* xử lý missing value
* tạo feature
* cân bằng dữ liệu
* chọn feature
* ...

Nhưng phần này lại thường bị xem nhẹ.

Tác giả viết rằng:

> phần lớn nghiên cứu dành rất ít hoặc hầu như không quan tâm đến **data preprocessing**, mặc dù nó ảnh hưởng trực tiếp đến khả năng học của mô hình.  

---

### 3. Dữ liệu churn có mức độ mất cân bằng rất cao

Trong ngân hàng,

chỉ khoảng

```text
2%
```

khách hàng rời đi.

Nếu không xử lý,

AI sẽ học rất kém.

Ví dụ

```text
980 khách ở lại

20 khách rời đi
```

AI rất dễ chỉ đoán

```text
Tất cả đều ở lại
```

và vẫn đạt accuracy cao.

Đây là vấn đề mà nhiều nghiên cứu chưa giải quyết đầy đủ. 

---

### 4. Các nghiên cứu trước chỉ xử lý từng phần

Đây là khoảng trống quan trọng nhất.

Theo Table 1,

có nghiên cứu dùng

* Feature Engineering

có nghiên cứu dùng

* Oversampling

có nghiên cứu dùng

* Undersampling

có nghiên cứu dùng

* Missing Value

Nhưng gần như **không có nghiên cứu nào kết hợp tất cả thành một framework hoàn chỉnh.** 

Ví dụ

| Paper   | Làm gì              |
| ------- | ------------------- |
| Paper A | Feature Engineering |
| Paper B | Oversampling        |
| Paper C | Undersampling       |
| Paper D | Feature Selection   |

Không ai nghiên cứu:

```text
Feature Engineering

↓

Oversampling

↓

Undersampling

↓

Training

↓

Evaluation
```

---

### 5. Chưa có framework hoàn chỉnh

Tác giả còn khẳng định:

> Theo hiểu biết của chúng tôi, đây là nghiên cứu đầu tiên đề xuất **một framework hoàn chỉnh** cho churn prediction, bao gồm chuỗi các bước preprocessing trước khi classification. 

Đây chính là novelty lớn nhất.

---

### 6. Chưa có sự kết hợp ADASYN và NEARMISS

Một điểm mới nữa là:

Các nghiên cứu cũ thường dùng

* Random Undersampling

hoặc

* SMOTE

Trong khi bài báo dùng

```text
ADASYN

↓

NEARMISS
```

và chứng minh hai thuật toán này bổ trợ nhau.

* ADASYN thêm các mẫu churn ở vùng khó học.
* NEARMISS loại bỏ các mẫu majority dư thừa.

Tác giả gọi đây là **synergy** giữa hai bước preprocessing.  

---

### 7. Chưa tạo feature dựa trên kiến thức nghiệp vụ ngân hàng

Một khoảng trống nữa là:

Các nghiên cứu thường dùng

* tuổi
* giới tính
* thu nhập
* số dư

Tác giả cho rằng điều đó chưa đủ.

Họ bổ sung

* RFM
* Recency theo từng sản phẩm
* Frequency theo từng sản phẩm
* Monetary theo từng sản phẩm

để phản ánh hành vi khách hàng tốt hơn.  

---

### 8. Tóm tắt khoảng trống nghiên cứu

Có thể viết theo phong cách của một bài báo khoa học như sau:

> **Existing customer churn prediction studies have primarily focused on developing and comparing classification models, while paying relatively limited attention to data preprocessing. Although techniques such as feature engineering, oversampling, or undersampling have been individually explored, there is a lack of a unified preprocessing framework that systematically combines domain-specific feature engineering with advanced class imbalance handling before model training. Consequently, the impact of comprehensive preprocessing on churn prediction performance remains underexplored, particularly in highly imbalanced banking datasets.**

---

### 9. Đối chiếu khoảng trống và giải pháp của bài báo

| Khoảng trống                                        | Giải pháp của bài báo                                                                                            |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Chỉ tập trung cải tiến mô hình AI                   | Tập trung cải tiến **data preprocessing**                                                                        |
| Dữ liệu churn rất mất cân bằng                      | Kết hợp **ADASYN + NEARMISS** để cân bằng dữ liệu                                                                |
| Feature còn đơn giản                                | Thiết kế **28 đặc trưng RFM và RFM theo từng nhóm sản phẩm**                                                     |
| Các kỹ thuật preprocessing được dùng rời rạc        | Xây dựng **framework gồm Feature Engineering → ADASYN → NEARMISS → Bayesian Optimization → XGBoost/Elastic Net** |
| Thiếu đánh giá toàn diện tác động của preprocessing | Thực nghiệm trên hơn **3,2 triệu khách hàng** để chứng minh lợi ích của toàn bộ quy trình                        |

---

## Phần III. Hướng cải thiện nghiên cứu

Bài báo đã cho kết quả tốt, nhưng vẫn có thể cải thiện theo hai hướng: **các đề xuất của chính tác giả** và **những cải tiến sâu hơn về phương pháp nghiên cứu**.

### 1. Kiểm chứng trên nhiều ngân hàng hơn

Hạn chế lớn nhất là nghiên cứu chỉ dùng dữ liệu của **một ngân hàng tại Brazil**.

Điều này chưa bảo đảm framework sẽ hoạt động tốt với:

* ngân hàng khác;
* quốc gia khác;
* nhóm khách hàng khác;
* định nghĩa churn khác.

Ví dụ, khách hàng tại Việt Nam có hành vi dùng ngân hàng số, ví điện tử và chuyển khoản khác với khách hàng Brazil.

Vì vậy, nghiên cứu tiếp theo nên:

```text
Huấn luyện trên ngân hàng A
        ↓
Kiểm tra trên ngân hàng B hoặc quốc gia khác
```

Đây là cách kiểm tra **khả năng tổng quát hóa** của framework. Chính tác giả cũng thừa nhận việc chỉ sử dụng một bộ dữ liệu là hạn chế và đề xuất áp dụng framework cho các trường hợp khác. 

---

### 2. Chia dữ liệu theo thời gian thay vì chủ yếu dùng cross-validation

Bài báo đánh giá các cấu hình bằng cross-validation nhiều lần. Cách này hữu ích, nhưng chưa hoàn toàn giống tình huống triển khai thực tế. 

Trong thực tế, ngân hàng sẽ dùng:

```text
Dữ liệu quá khứ
        ↓
Dự đoán khách hàng sẽ churn trong tương lai
```

Vì vậy, cách đánh giá tốt hơn là:

* huấn luyện bằng dữ liệu năm 2018–2020;
* kiểm tra trên khách hàng của năm 2021;
* hoặc kiểm tra trên một giai đoạn hoàn toàn mới.

Điều này giúp phát hiện liệu mô hình có còn hoạt động khi hành vi khách hàng thay đổi theo thời gian hay không.

---

### 3. Tránh rò rỉ dữ liệu khi oversampling

ADASYN tạo thêm khách hàng churn giả. Tuy nhiên, quy trình phải bảo đảm:

> Chỉ tạo dữ liệu giả trong tập training, tuyệt đối không tạo trước khi chia training và testing.

Nếu tạo ADASYN trước khi chia dữ liệu, một khách hàng giả trong tập test có thể rất giống khách hàng trong tập train, làm kết quả cao hơn thực tế.

Quy trình an toàn nên là:

```text
Chia train/test trước
        ↓
Chỉ áp dụng ADASYN và NEARMISS trên train
        ↓
Giữ nguyên test thực tế
```

Bài báo mô tả nhiều cấu hình tiền xử lý và cross-validation, nhưng một phiên bản tiếp theo nên trình bày thật rõ toàn bộ preprocessing được thực hiện **bên trong từng fold** để loại trừ data leakage.

---

### 4. Không mặc định cân bằng dữ liệu thành 50–50

Trong dữ liệu thật:

* churn: 2,25%;
* không churn: 97,75%.

Sau ADASYN và NEARMISS, bài báo đưa dữ liệu huấn luyện về tỷ lệ **50–50**. 

Cân bằng hoàn toàn giúp mô hình học, nhưng cũng có một rủi ro:

> Mô hình có thể tưởng rằng xác suất churn ngoài thực tế là 50%, trong khi thực tế chỉ khoảng 2%.

Nghiên cứu tiếp theo nên thử nhiều tỷ lệ:

* 10% churn – 90% retained;
* 20% – 80%;
* 30% – 70%;
* 50% – 50%.

Sau đó chọn tỷ lệ mang lại hiệu quả kinh doanh tốt nhất, thay vì mặc định rằng 50–50 là tối ưu.

---

### 5. So sánh thêm các phương pháp xử lý mất cân bằng

Bài báo chủ yếu tập trung vào:

* ADASYN;
* NEARMISS;
* random undersampling.

Trong khi đó, có thể thử thêm:

* SMOTE;
* Borderline-SMOTE;
* SMOTE-Tomek;
* SMOTE-ENN;
* class weighting;
* focal loss;
* Balanced Random Forest;
* EasyEnsemble.

Đặc biệt, **class weighting** đáng thử vì không cần tạo khách hàng giả hoặc loại bỏ phần lớn khách hàng thật.

Tác giả cũng khuyến nghị nghiên cứu tiếp theo nên kiểm tra thêm các tổ hợp preprocessing khác, thay vì chỉ thay đổi mô hình phân loại. 

---

### 6. Thử nghiệm thêm nhiều mô hình

Bài báo chỉ thử hai mô hình:

* XGBoost;
* Elastic Net.

Tác giả thừa nhận đây là một hạn chế và đề xuất thử thêm neural network và support vector machine. 

Có thể mở rộng với:

* LightGBM;
* CatBoost;
* Random Forest;
* Balanced Random Forest;
* neural network;
* ensemble kết hợp nhiều mô hình.

Tuy nhiên, nên giữ đúng tinh thần của bài báo: không chỉ hỏi **“mô hình nào tốt nhất?”**, mà phải kiểm tra tương tác giữa:

```text
Cách tạo feature
×
Cách cân bằng dữ liệu
×
Mô hình
```

---

### 7. Bổ sung hành vi khách hàng tại các ngân hàng đối thủ

Hiện tại, mô hình chủ yếu nhìn thấy hành vi giữa khách hàng và ngân hàng đang nghiên cứu.

Ví dụ, ngân hàng thấy:

> Khách hàng này giảm giao dịch với chúng ta.

Nhưng không biết:

> Họ có chuyển sang dùng ngân hàng khác hay chỉ đơn giản là tiêu ít hơn?

Đây là một hạn chế được tác giả nêu trực tiếp. Dữ liệu về sự thay đổi **share of wallet** — tỷ trọng tiền và giao dịch mà khách hàng dành cho từng ngân hàng — có thể giúp dự đoán tốt hơn. 

Có thể bổ sung:

* số tài khoản tại ngân hàng khác;
* khoản vay tại tổ chức khác;
* dòng tiền chuyển sang ngân hàng đối thủ;
* tỷ lệ giao dịch của ngân hàng này so với tổng giao dịch;
* mức độ sử dụng ví điện tử hoặc FinTech.

---

### 8. Tạo feature theo xu hướng thay vì chỉ dùng giá trị tổng hợp

Bài báo sử dụng RFM và nhiều đặc trưng hành vi rất hữu ích. Tuy nhiên, có thể cải thiện bằng cách mô tả **xu hướng thay đổi**.

Ví dụ, hai khách hàng đều giao dịch 10 lần trong sáu tháng:

```text
Khách A: 1 → 1 → 2 → 2 → 2 → 2
Khách B: 4 → 3 → 2 → 1 → 0 → 0
```

Tổng số lần có thể giống nhau, nhưng khách B đang giảm tương tác rõ rệt và có nguy cơ churn cao hơn.

Nên thêm:

* tốc độ giảm số giao dịch;
* xu hướng giảm số dư;
* số tháng liên tiếp không hoạt động;
* mức thay đổi trong sử dụng ứng dụng;
* biến động chi tiêu;
* thay đổi so với chính hành vi bình thường của khách hàng.

Bài báo đã chứng minh các feature hành vi như thời gian từ lần dùng tín dụng hoặc kênh di động gần nhất có giá trị cao; do đó, mở rộng sang feature xu hướng là hướng phát triển hợp lý. 

---

### 9. Dự đoán sớm hơn và xác định thời điểm churn

Mô hình hiện tại chủ yếu trả lời:

> Khách hàng này sẽ churn hay không?

Nhưng ngân hàng còn cần biết:

> Khách hàng có khả năng churn khi nào?

Có thể chuyển thành:

* dự đoán churn trong 30 ngày;
* churn trong 60 ngày;
* churn trong 90 ngày;
* survival analysis hoặc time-to-event prediction.

Điều này thực tế hơn, bởi ngân hàng cần đủ thời gian để đưa ra ưu đãi giữ chân.

---

### 10. Đánh giá bằng chi phí kinh doanh, không chỉ bằng chỉ số AI

Bài báo sử dụng PR-AUC, accuracy, recall và specificity. Cấu hình đầy đủ với XGBoost đạt PR-AUC 0,9518 và tốt nhất trong các cấu hình thử nghiệm. 

Nhưng một mô hình tốt về kỹ thuật chưa chắc tốt về kinh doanh.

Ví dụ:

* liên hệ nhầm một khách hàng không churn tốn 20.000 đồng;
* bỏ sót một khách hàng churn gây mất 5 triệu đồng;
* ưu đãi giữ chân có chi phí;
* không phải mọi khách hàng churn đều có giá trị giống nhau.

Nên bổ sung:

$$
\text{Lợi nhuận giữ chân kỳ vọng}
= \text{Giá trị khách hàng có thể giữ lại}
- \text{Chi phí ưu đãi}
- \text{Chi phí liên hệ}
$$

Mô hình nên được đánh giá bằng:

* expected profit;
* uplift;
* cost per retained customer;
* customer lifetime value;
* top-k recall trong nhóm ngân hàng đủ khả năng liên hệ.

---

### 11. Phân biệt “có nguy cơ churn” và “có thể giữ chân”

Đây là điểm rất quan trọng trong triển khai.

Một người có nguy cơ churn cao chưa chắc sẽ thay đổi quyết định khi được gửi ưu đãi.

Ví dụ:

* khách A sẽ ở lại dù không nhận ưu đãi;
* khách B sẽ rời đi dù được ưu đãi;
* khách C chỉ ở lại khi nhận ưu đãi.

Ngân hàng nên tập trung vào **khách C**, không chỉ vào người có churn score cao.

Vì vậy, bước tiếp theo nên kết hợp:

* churn prediction;
* uplift modeling;
* thử nghiệm A/B đối với chương trình giữ chân.

---

### 12. Kiểm tra tính công bằng và khả năng giải thích

Bài báo có phân tích feature importance, nhưng có thể mở rộng bằng SHAP hoặc giải thích ở cấp độ từng khách hàng.

Ví dụ:

> Khách hàng A có nguy cơ churn cao vì ba tháng không dùng ứng dụng, giảm giao dịch tín dụng và số dư giảm liên tục.

Đồng thời cần kiểm tra mô hình có hoạt động bất công theo:

* giới tính;
* độ tuổi;
* vùng địa lý;
* thu nhập;
* trình độ học vấn.

Điều này đặc biệt quan trọng vì dữ liệu chứa nhiều đặc trưng nhân khẩu học.

---

### 13. Kiểm tra khả năng hoạt động sau khi triển khai

Hành vi khách hàng có thể thay đổi do:

* ứng dụng ngân hàng mới;
* đối thủ tung khuyến mãi;
* thay đổi lãi suất;
* suy thoái kinh tế;
* thay đổi chính sách ngân hàng.

Do đó cần đánh giá:

* data drift;
* performance drift;
* hiệu chỉnh lại xác suất;
* thời điểm cần huấn luyện lại mô hình.

Một thử nghiệm tốt hơn nên theo dõi hiệu suất qua nhiều tháng thay vì báo cáo một kết quả trung bình duy nhất.

---

### 14. Ba hướng cải thiện cần ưu tiên

Nếu chỉ chọn ba hướng mạnh nhất để phát triển thành nghiên cứu mới, tôi sẽ chọn:

1. **Đánh giá theo thời gian và trên ngân hàng khác**, nhằm chứng minh mô hình thực sự tổng quát hóa.

2. **So sánh ADASYN + NEARMISS với class weighting và các phương pháp cân bằng hiện đại**, đồng thời thử nhiều tỷ lệ thay vì mặc định 50–50.

3. **Chuyển từ churn prediction sang profit-aware hoặc uplift modeling**, để xác định khách hàng nào vừa có nguy cơ rời đi, vừa có khả năng được giữ lại.

Có thể hình thành đề tài mở rộng như sau:

> **An externally validated, cost-sensitive and time-aware framework for customer churn prediction in retail banking.**

Điểm mới của phiên bản này sẽ không chỉ là dự đoán chính xác hơn, mà còn chứng minh mô hình **hoạt động ổn định theo thời gian, áp dụng được cho ngân hàng khác và mang lại hiệu quả kinh doanh thực tế**.
