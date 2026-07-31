# Investigating Customer Churn in Banking: A Machine Learning Approach and Visualization App for Data Science and Management

**Tác giả:** Pahul Preet Singh, Fahim Islam Anik, Rahul Senapati, Arnav Sinha, Nazmus Sakib, Eklas Hossain

**Nguồn:** Data Science and Management 7 (2024) 7–16
**DOI:** https://doi.org/10.1016/j.dsm.2023.09.002
**Nhận bài:** 16/01/2023 | **Sửa lại:** 12/09/2023 | **Chấp nhận:** 18/09/2023 | **Xuất bản online:** 28/09/2023

**Đơn vị công tác:**
- a. Institute for Artificial Intelligence and Data Science, University at Buffalo, The State University of New York, Hoa Kỳ
- b. Department of Mechanical Engineering, Khulna University of Engineering & Technology, Bangladesh
- c. Department of Information Technology, Kennesaw State University, Hoa Kỳ
- d. Department of Electrical and Computer Engineering, Boise State University, Hoa Kỳ

**Từ khóa:** Bank customer attrition, Churn prediction, Machine learning, XGBoost, Random forest

---

## Tóm tắt (Abstract)

Sự rời bỏ khách hàng (customer attrition) trong ngành ngân hàng xảy ra khi khách hàng ngừng sử dụng sản phẩm/dịch vụ của ngân hàng trong một thời gian và sau đó chấm dứt quan hệ với ngân hàng. Do đó, giữ chân khách hàng là yếu tố thiết yếu trong thị trường ngân hàng cạnh tranh khốc liệt hiện nay. Nghiên cứu này nhằm khảo sát dữ liệu ngân hàng và dự đoán những khách hàng có khả năng ngừng sử dụng dịch vụ. Nhóm tác giả sử dụng nhiều thuật toán học máy khác nhau để phân tích dữ liệu và so sánh dựa trên các chỉ số đánh giá. Ngoài ra, nhóm đã phát triển một ứng dụng trực quan hóa dữ liệu (Data Visualization RShiny app) phục vụ phân tích churn cho khoa học dữ liệu và quản trị.

---

## 1. Giới thiệu

Sự rời bỏ khách hàng (customer attrition/churn) là hiện tượng khách hàng chấm dứt quan hệ với một doanh nghiệp hoặc tổ chức. Trong lĩnh vực ngân hàng, đó là khi khách hàng đóng tài khoản hoặc ngừng sử dụng dịch vụ của một ngân hàng cụ thể. Việc hiểu và quản lý churn hiệu quả rất quan trọng để duy trì ổn định tài chính và bảo vệ uy tín ngân hàng, vì tổn thất doanh thu có thể xảy ra trên nhiều dịch vụ khác nhau.

Tỷ lệ churn cao thường phản ánh các vấn đề tiềm ẩn như trải nghiệm khách hàng kém, quy trình thiếu hiệu quả, hoặc thiếu sản phẩm/tính năng cạnh tranh. Việc theo dõi churn giúp ngân hàng hiểu rõ hơn về sở thích, nhu cầu và điểm đau (pain points) của khách hàng, từ đó xây dựng chiến lược khác biệt hóa và giữ chân khách hàng.

Ứng dụng Data Visualization RShiny — một web app phát triển bằng ngôn ngữ R — đóng vai trò quan trọng trong phân tích churn: cho phép người dùng tương tác với dữ liệu qua các biểu đồ/dashboard trực quan, giám sát theo thời gian thực, phân tích so sánh giữa các phân khúc khách hàng, mô hình hóa dự đoán, và hỗ trợ báo cáo/truyền thông. Quy trình làm việc của ứng dụng được trình bày trong Bảng 1.

Nghiên cứu trước đây đã thảo luận về hệ thống quản lý quan hệ khách hàng (CRM) và ba cách tiếp cận giữ chân khách hàng (De Caigny et al., 2020; de Lima Lemos và Silva, 2022; Rahman và Kumar, 2020), bao gồm đánh giá sau mua hàng, khảo sát định kỳ, và theo dõi sự hài lòng liên tục.

Nghiên cứu này mở rộng phạm vi của các hệ thống CRM nêu trên, tập trung chính vào việc xác định và dự đoán khả năng churn (Amuda và Adeyemo, 2019; Domingos et al., 2021; Ho et al., 2019). Kết quả có thể áp dụng thực tế để giúp ngân hàng xác định và ngăn ngừa việc khách hàng rời bỏ (Geiler et al., 2022; Machado và Karray, 2022).

Học máy (ML) đóng vai trò quan trọng trong việc theo dõi và dự đoán sự rời bỏ khách hàng thông qua việc theo dõi thay đổi hành vi. Nghiên cứu chỉ ra rằng chi phí thu hút khách hàng mới cao hơn đáng kể so với giữ chân khách hàng hiện tại. ML giúp doanh nghiệp nhận diện khách hàng có nguy cơ rời bỏ và hành động kịp thời để giữ chân họ.

### Đóng góp chính của nghiên cứu:

1. Trình bày một phương pháp tiền xử lý (preprocessing) toàn diện, hợp nhất dữ liệu đa dạng thành định dạng nhất quán.
2. Tiến hành khảo sát kỹ lưỡng nhiều thuật toán ML khác nhau nhằm mục đích cụ thể là dự đoán sự rời bỏ khách hàng ngân hàng.
3. Phát triển một ứng dụng cung cấp cho các bên liên quan (stakeholders) các trực quan hóa mở rộng, hỗ trợ ra quyết định.

Phần còn lại của bài báo gồm 4 phần: vật liệu và phân tích khám phá dữ liệu; lý thuyết và phương pháp tiếp cận; kết quả và thảo luận; và kết luận.

---

## 2. Vật liệu và phân tích khám phá dữ liệu (EDA)

### 2.1. Mô tả tập dữ liệu

Tập dữ liệu sử dụng trong nghiên cứu ([nguồn Kaggle](https://www.kaggle.com/code/kmalit/bank-customer-churn-prediction/data)) gồm **10.000 dòng** khách hàng. Dữ liệu bao gồm thông tin khách hàng như điểm tín dụng (credit score), tuổi, thời gian gắn bó (tenure), số dư tài khoản (balance), số lượng sản phẩm sử dụng (number of products), và lương ước tính (estimated salary). Dữ liệu bao gồm các biến nhị phân (0/1) và các biến phân loại nhiều lớp: quốc gia, giới tính, có/không có thẻ tín dụng, có phải thành viên tích cực hay không, và tình trạng churn.

Cột cuối cùng "**exited**" xác định trạng thái hiện tại của khách hàng — giá trị 1 nghĩa là khách hàng đã rời bỏ (churn). Các cột "RowNumbers", "CustomerID", và "Surname" đã được loại bỏ vì không liên quan đến phân tích.

**Bảng 2 — Ký hiệu và mô tả**

| Ký hiệu | Mô tả | Ký hiệu | Mô tả |
|---|---|---|---|
| CRM | Customer relationship management | ROC | Receiver operating characteristic curve |
| KYC | Know your customer | TP | True Positives |
| SVM | Support vector machine | FP | False Positives |
| XGBoost | eXtreme gradient boosting | TN | True Negatives |
| GLM | Generalized linear model | FN | False Negatives |
| CV | Cross-validation | Accuracy | (TP + TN)/(TP + TN + FP + FN) |
| AUC | Area under the ROC curve | Sensitivity | TP/(TP + FN) |
| Precision | True Positive/(True Positive + False Positive) | Specificity | TN/(TN + FP) |
| Recall | True Positive/(True Positive + False Negative) | | |
| SMOTE | Synthetic minority oversampling technique | | |

**Bảng 3 — Các biến, số giá trị null, và số giá trị duy nhất**

| Biến | Số null | Số giá trị duy nhất |
|---|---|---|
| RowNumber | 0 | 10.000 |
| CustomerID | 0 | 10.000 |
| Surname | 0 | 2.932 |
| CreditScore | 0 | 460 |
| Geography | 0 | 3 |
| Gender | 0 | 2 |
| Age | 0 | 70 |
| Tenure | 0 | 11 |
| Balance | 0 | 6.382 |
| NumOfProducts | 0 | 4 |
| HasCrCard | 0 | 2 |
| IsActiveMember | 0 | 2 |
| EstimatedSalary | 0 | 9.999 |
| Exited | 0 | 2 |

### 2.2. Phân tích tập dữ liệu

**(a) Phân bố churn khách hàng**
Biểu đồ tròn cho thấy 80% bản ghi là "không churn" và 20% là "churn" — cứ mỗi 5 khách hàng thì có 1 người churn. Tập dữ liệu bị mất cân bằng đáng kể (highly imbalanced).

**(b) Phân tích theo giới tính, thành viên tích cực, thẻ tín dụng, và quốc gia**
- Trong 4.543 khách hàng nữ, có 1.139 người churn (~25%)
- Trong 5.457 khách hàng nam, có 898 người churn (~16%)
- 1/5 tổng số khách hàng churn bất kể có sở hữu thẻ tín dụng hay không
- Khả năng churn của thành viên không tích cực gần gấp đôi thành viên tích cực (27% so với 14%)
- Đức có tỷ lệ churn cao nhất (40%), theo sau là Pháp (16%) và Tây Ban Nha (16%)

**(c) Phân tích theo số dư, số lượng sản phẩm, điểm tín dụng, và tenure**
- Khách hàng có số dư trên 85.000 có khả năng churn cao hơn (có thể do tài khoản cao cấp và lãi suất tiết kiệm hấp dẫn hơn ở ngân hàng khác)
- Khách hàng sở hữu 2 sản phẩm ngân hàng ít có khả năng rời bỏ hơn đáng kể
- Điểm tín dụng và tenure không ảnh hưởng nhiều đến tỷ lệ churn nói chung
- Tuy nhiên, khách hàng có lịch sử tín dụng kém (điểm tín dụng dưới 400) chắc chắn sẽ rời bỏ ngân hàng

**(d) Phân tích khác**
- Khách hàng lớn tuổi (trên 40) có khả năng churn cao hơn khách hàng trẻ (thể hiện qua box plot và bee-swarm plot)
- Ma trận tương quan cho thấy không có cặp biến nào tương quan mạnh (đảm bảo giả định không đa cộng tuyến), tương quan đáng chú ý duy nhất là giữa số lượng sản phẩm và số dư tài khoản

> **Ghi chú:** Các hình minh họa gốc (Fig. 2–8: biểu đồ tròn phân bố churn, histogram theo giới tính/thẻ tín dụng/thành viên/quốc gia, density plot, scatter plot, box plot, ma trận tương quan, sơ đồ random forest) có trong file PDF gốc nhưng không thể tái tạo dưới dạng văn bản trong file Markdown này.

---

## 3. Lý thuyết, phương pháp tiếp cận và phát triển

### 3.1. Các kỹ thuật ML

**Hồi quy Logistic (Logistic Regression)**

Đây là kỹ thuật phân loại cơ bản, quan trọng cho việc dự đoán churn. Phương trình đường cong logistic:

$$P = \frac{e^{a+bX}}{1 + e^{a+bX}} \quad (1)$$

Trong đó *e* là cơ số logarit tự nhiên (≈2,718), *a* và *b* là các tham số mô hình, *P* là xác suất. Khi *X* = 0, giá trị *a* xác định *P*; giá trị *b* quy định tốc độ thay đổi của xác suất khi *X* thay đổi một đơn vị.

**Random Forest**

Một tập con của dữ liệu gốc được lấy mẫu theo hàng và đặc trưng để tạo tập huấn luyện; sau đó một cây quyết định riêng lẻ được xây dựng cho từng tập con. Kết quả cuối cùng được xác định qua bỏ phiếu đa số (majority vote) từ các cây quyết định (xem Fig. 8 trong bản gốc). Ưu điểm của random forest là độ chính xác cao; thách thức là đảm bảo tính tổng quát hóa (generalizability) khi dự đoán dữ liệu chưa biết.

**Support Vector Machine (SVM)**

SVM cung cấp khoảng cách đến biên phân loại (distance to the border), và cần một số bước để chuyển đổi thành xác suất (Cervantes et al., 2020). Hiệu suất giữa các kỹ thuật có thể khác nhau tùy vấn đề cụ thể (Anton et al., 2019; Sothe et al., 2020).

**XGBoost (eXtreme Gradient Boosting)**

Thuật toán cây tăng cường gradient (gradient-boosted tree), một phương pháp học có giám sát dựa trên xấp xỉ hàm số bằng cách tối đa hóa các hàm mất mát và áp dụng các kỹ thuật chính quy hóa. Hàm mục tiêu cần tối thiểu hóa tại vòng lặp *t*:

$$\zeta^{(t)} = \sum_{i=1}^{n} l\left(y_i, \hat{y}_i^{(t-1)} + f_t(X_i)\right) + \Omega(f_t) \quad (2)$$

Trong đó $\zeta^{(t)}$ là vòng lặp thứ *t* của mô hình tổng hợp (ensemble); $n$ là số điểm dữ liệu; $l(y_i, \hat{y}_i^{(t-1)} + f_t(X_i))$ là hàm mất mát đo sự khác biệt giữa giá trị mục tiêu thực tế và giá trị dự đoán; $\Omega(f_t)$ là hình phạt chính quy hóa (regularization) áp dụng cho mô hình thứ *t* nhằm tránh overfitting.

### 3.2. Cách tiếp cận dự đoán churn

Bốn pipeline được xây dựng cho từng mô hình: logistic regression, random forest, SVM, và XGBoost, theo quy trình 2 bước:
1. Chuẩn hóa (normalize) các đặc trưng về cùng thang đo
2. Khởi tạo (instantiate) mô hình để fit dữ liệu

Sau đó cấu hình tham số grid search cho từng mô hình với 4 hàm grid-search CV. Kết quả với **logistic regression** (sử dụng hàm "glm"): độ chính xác (accuracy) 85%, độ nhạy (sensitivity) 38%, độ đặc hiệu (specificity) 97%, AUC 0,838.

**Xử lý mất cân bằng dữ liệu bằng SMOTE**

Do dữ liệu mất cân bằng lớn dẫn đến thiên lệch mô hình (bias), nhóm áp dụng kỹ thuật **SMOTE (Synthetic Minority Oversampling Technique)** — một phương pháp cải tiến để xử lý dữ liệu mất cân bằng trong bài toán phân loại, thực hiện tăng cường dữ liệu (data augmentation) bằng cách tạo các điểm dữ liệu tổng hợp dựa trên dữ liệu gốc. SMOTE được chọn thay vì undersampling vì undersampling có thể gây mất thông tin.

Ngoài ra, nhóm tạo thêm 3 biến mới để cải thiện hiệu suất mô hình:
- **TenureByAge**
- **BalanceSalaryRatio**
- **CreditScoreGivenAge**

Vì dữ liệu không chứa thông tin có thể truy ngược công khai về danh tính cá nhân, tính riêng tư (privacy) được đảm bảo.

### 3.3. Phát triển ứng dụng trực quan hóa và hỗ trợ ra quyết định

Ứng dụng được triển khai bằng **Plotly** (Van Der Donckt et al., 2022) và **Python**, gồm 3 tab chính:

1. **Data Analysis (Phân tích dữ liệu):** hiển thị thông tin biến phân loại (donut chart, bar chart) và biến số (density plot, scatter plot, box plot)
2. **Model Analysis (Phân tích mô hình):** hiển thị các chỉ số đánh giá (accuracy, sensitivity, specificity, AUC, F1 score), tỷ lệ chia train-test, và mức độ quan trọng của đặc trưng (feature importance) cho tất cả các mô hình
3. **Prediction (Dự đoán):** cho phép người dùng đặt giá trị cho các biến độc lập để có được dự đoán churn từ tất cả các mô hình

---

## 4. Kết quả và thảo luận

Các chỉ số đánh giá gồm accuracy, sensitivity, specificity, AUC, và F1 score (Sokolova et al., 2006). Vì mục tiêu chính là dự đoán churn, kết hợp giữa sensitivity và accuracy là lựa chọn hợp lý hơn so với việc coi trọng đều tất cả các chỉ số.

**Bảng 4 — Chỉ số đánh giá (chưa áp dụng SMOTE)**

| Chỉ số | Logistic Regression | SVM | Random Forest | XGBoost |
|---|---|---|---|---|
| Accuracy | 0,793 | 0,802 | 0,844 | 0,852 |
| Specificity | 0,961 | 0,987 | 0,977 | 0,963 |
| Sensitivity | 0,173 | 0,119 | 0,353 | 0,440 |
| AUC | 0,763 | 0,750 | 0,831 | 0,842 |
| F1 Score | 0,263 | 0,205 | 0,491 | 0,559 |

**Bảng 5 — Chỉ số đánh giá (đã áp dụng SMOTE)**

| Chỉ số | Logistic Regression | SVM | Random Forest | XGBoost |
|---|---|---|---|---|
| Accuracy | 0,691 | 0,719 | 0,783 | 0,839 |
| Specificity | 0,685 | 0,731 | 0,807 | 0,903 |
| Sensitivity | 0,714 | 0,672 | 0,693 | 0,601 |
| AUC | 0,767 | 0,765 | 0,831 | 0,847 |
| F1 Score | 0,497 | 0,505 | 0,577 | 0,613 |

**Nhận xét chính:**

- Trước SMOTE: sensitivity của tất cả các mô hình đều không đủ (dao động 17,3%–44%), do đó cần xử lý dữ liệu mất cân bằng.
- Sau SMOTE: **XGBoost** đạt accuracy tốt nhất (83,9%), theo sau là random forest (78,3%). Xu hướng tương tự với F1 score (XGBoost 0,613 vs random forest 0,577), specificity (XGBoost 90,3% vs random forest 80,7%), và AUC (XGBoost 0,847 vs random forest 0,831).
- **Sensitivity cao nhất** thuộc về logistic regression (71,4%), theo sau là random forest (69,3%).
- Vì sensitivity và accuracy là 2 chỉ số quan trọng nhất, nhóm nghiên cứu chọn **random forest** là mô hình tốt nhất do có hiệu suất tốt cân bằng ở cả 2 chỉ số, đồng thời random forest xử lý tốt tập dữ liệu lớn và ít nhạy cảm với outlier hơn hồi quy tuyến tính.

**Các phát hiện quan trọng từ phân tích khám phá dữ liệu:**

- Khả năng churn tăng 0,93 khi khách hàng là người Đức so với người Pháp/Tây Ban Nha
- Tỷ lệ churn (odds) giảm 0,5 khi khách hàng là nam so với nữ
- Khả năng rời bỏ giảm 1,5 nếu khách hàng sở hữu 2 sản phẩm ngân hàng
- Khả năng rời bỏ tăng 2,5 nếu khách hàng sở hữu 3 sản phẩm ngân hàng
- Khách hàng duy trì số dư trên 85.000 có khả năng churn cao hơn

**Tóm tắt kết quả mô hình tốt nhất:**
- **XGBoost:** accuracy tốt nhất — 83,9%
- **Logistic Regression:** sensitivity cao nhất — 71,4%
- **Random Forest:** hiệu suất tổng thể tốt nhất — accuracy 78,3%, sensitivity 69,3%

### Ứng dụng thực tiễn cho ngân hàng

- **Chiến lược giữ chân chủ động:** dùng ML để xác định khách hàng có nguy cơ churn cao, triển khai ưu đãi cá nhân hóa, truyền thông có mục tiêu
- **Cải thiện trải nghiệm khách hàng:** xác định các điểm đau gây bất mãn để cải thiện
- **Marketing và sản phẩm phù hợp:** tùy chỉnh chiến dịch marketing và sản phẩm dựa trên đặc điểm khách hàng có nguy cơ churn
- **Ra quyết định hiệu quả:** ứng dụng RShiny giúp các bên liên quan hiểu rõ xu hướng churn và hiệu quả của chiến lược giữ chân

Những phát hiện này cũng có thể áp dụng cho các ngành khác như bảo hiểm, viễn thông, dịch vụ thuê bao (subscription), và thương mại điện tử.

---

## 5. Kết luận

Nghiên cứu đã đóng góp vào việc dự đoán churn khách hàng ngân hàng với kết quả khả quan. Tuy nhiên, vẫn còn không gian để cải thiện:

- Do tính nhạy cảm của dữ liệu ngân hàng, việc tiếp cận tập dữ liệu lớn hơn còn hạn chế
- Dữ liệu chi tiết hơn (granular data) sẽ cải thiện độ chính xác dự đoán
- Các thuộc tính hiện tại thiên về hồ sơ khách hàng hơn là hành vi gần thời điểm churn (recency metrics) — nghiên cứu tương lai có thể khai thác các chỉ số này để nhận diện mẫu hành vi ngay trước khi churn
- Cơ hội cải tiến ứng dụng: tự động hóa quy trình huấn luyện mô hình, tích hợp thêm đặc trưng/dữ liệu mới, tạo vòng lặp phản hồi (feedback loop)
- Tích hợp thêm các thuật toán dự đoán khác để so sánh và quản lý churn tốt hơn, mở rộng triển khai ứng dụng như hệ thống quản lý churn tập trung cho nhiều doanh nghiệp
- Hướng nghiên cứu tiềm năng: phát triển mô hình dự đoán cục bộ hóa (localized) cho từng phân khúc khách hàng riêng biệt (ví dụ theo từng quốc gia) — giả thuyết là các mô hình riêng lẻ sẽ cho độ chính xác cao hơn và khả năng tổng quát hóa tốt hơn so với một mô hình duy nhất áp dụng cho tất cả

**Tuyên bố xung đột lợi ích:** Các tác giả tuyên bố không có xung đột lợi ích nào.

---

## Tài liệu tham khảo

*(Danh sách đầy đủ các tài liệu tham khảo được trích dẫn trong bài, xem chi tiết trong bản PDF gốc — bao gồm các công trình về SMOTE, XGBoost, Random Forest, dự đoán churn trong ngân hàng và các ngành liên quan của các tác giả như Chawla et al. (2002), Chen và Guestrin (2016), De Caigny et al. (2020), He và Garcia (2009), Lemmens và Gupta (2020), và nhiều tác giả khác.)*
