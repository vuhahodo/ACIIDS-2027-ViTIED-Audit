# Phân tích bài báo: Dự đoán khách hàng rời bỏ dịch vụ ngân hàng điện tử

> **Bài báo:** *Developing a Prediction Model for Customer Churn from Electronic Banking Services Using Data Mining*  
> **Tạp chí:** *Financial Innovation*  
> **Năm xuất bản:** 2016

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** vấn đề, dữ liệu, phương pháp, kết quả và ý nghĩa thực tiễn.
2. **Khoảng trống nghiên cứu:** khoảng trống bài báo giải quyết và những vấn đề vẫn còn lại.
3. **Hướng cải thiện:** các đề xuất để xây dựng mô hình phù hợp hơn với Mobile Banking hiện nay.

---

## Phần I. Tóm lược nghiên cứu

Phần này giải thích bài báo theo cách dễ hiểu cho người không có nền tảng kỹ thuật.

### 1. Bài báo giải quyết vấn đề gì?

Hãy tưởng tượng bạn là quản lý của một ngân hàng.

Bạn có 1 triệu khách hàng.

Mỗi ngày có hàng trăm người **ngừng sử dụng Mobile Banking hoặc Internet Banking**.

Vấn đề là:

> **Làm sao biết trước ai sắp bỏ đi để giữ họ lại?**

Đó chính là mục tiêu của bài báo. 

---

### 2. Ví dụ minh họa

Có hai khách hàng.

#### 2.1. Khách hàng A

* Dùng Mobile Banking mỗi ngày
* Chuyển khoản nhiều
* Mới giao dịch hôm qua

→ Khả năng rời bỏ ngân hàng rất thấp.

---

#### 2.2. Khách hàng B

* 6 tháng không mở app
* Không dùng Internet Banking
* Không dùng Mobile Banking
* Không dùng ATM

→ Rất có khả năng khách này sắp bỏ ngân hàng.

Ngân hàng muốn phát hiện **Khách B trước khi họ thật sự rời đi.**

---

### 3. Dữ liệu đầu vào

Họ không gọi điện hỏi từng người.

Họ dùng dữ liệu.

Ví dụ hệ thống đã lưu:

* tuổi
* giới tính
* học vấn
* nghề nghiệp
* số năm làm khách hàng
* số lần dùng ATM
* số lần dùng Mobile Banking
* số lần dùng Internet Banking
* số lần dùng Telephone Banking
* số lần dùng USSD
* có khiếu nại hay không

Toàn bộ dữ liệu này đều có sẵn trong database của ngân hàng. 

---

### 4. Cách mô hình học từ dữ liệu

AI sẽ nhìn vào hàng nghìn khách hàng.

Ví dụ:

Khách đã bỏ đi thường có đặc điểm:

```text
Ít dùng Mobile Banking

↓

Ít dùng Internet Banking

↓

Là khách hàng mới

↓

Ít giao dịch

↓

=> Có khả năng bỏ đi
```

Sau khi học xong, AI sẽ rút ra các quy luật tương tự.

---

### 5. Mô hình được sử dụng

Không dùng Deep Learning.

Không dùng Transformer.

Không dùng LLM.

Họ dùng:

> **Decision Tree (Cây quyết định)**

Đây là mô hình AI rất dễ hiểu.

Ví dụ:

```text
Có dùng Mobile Banking không?

        |
   +----+----+

 Có        Không

Giữ      Có dùng Internet Banking?

               |
          +----+----+

         Có      Không

      Giữ      Đã là khách hơn 6 năm?

                    |
               +----+----+

              Có       Không

            Giữ      Sắp rời bỏ
```

Đây chính là ý tưởng của Decision Tree. 

---

### 6. Lý do lựa chọn Decision Tree

Vì ngân hàng không chỉ muốn biết:

> "Khách này sẽ bỏ."

Mà còn muốn biết:

> **"Tại sao?"**

Decision Tree cho phép đọc các quy tắc dạng:

```text
Nếu

Mobile Banking rất ít

AND

Internet Banking rất ít

AND

Là khách mới

↓

Có nguy cơ rời bỏ.
```

Người quản lý đọc là hiểu ngay.

---

### 7. Quy mô dữ liệu

Khoảng

**4383 khách hàng**

được lấy ngẫu nhiên từ cơ sở dữ liệu ngân hàng trong khoảng **2013–2015**. 

---

### 8. Vấn đề mất cân bằng dữ liệu

Trong 4383 người

chỉ có

**63 người**

thật sự bỏ đi.

Tức là

```text
4320 người ở lại

63 người rời đi
```

Hay:

```text
98.56%

vs

1.44%
```

Đây gọi là **mất cân bằng dữ liệu (imbalanced data)**.  

---

### 9. Quy trình tiền xử lý dữ liệu

Trước khi huấn luyện AI, họ:

* loại dữ liệu bất thường (outlier)
* điền giá trị còn thiếu
* cân bằng dữ liệu bằng bootstrap
* loại bỏ những biến không quan trọng

Ví dụ:

Họ phát hiện

**Nghề nghiệp**

không giúp dự đoán nhiều

↓

loại bỏ luôn. 

---

### 10. Những quy tắc mô hình học được

Sau khi học xong, cây quyết định tạo ra nhiều quy tắc.

Ví dụ một quy tắc được bài báo đưa ra là:

Nếu khách hàng:

* hầu như không dùng USSD
* mới sử dụng dịch vụ chưa lâu
* hầu như không dùng Internet Banking
* hầu như không dùng Mobile Banking
* hầu như không dùng Telephone Banking

→ rất dễ rời bỏ ngân hàng. 

---

### 11. Kết quả được báo cáo

Họ báo cáo:

* Accuracy ≈ **99.7%**
* Precision ≈ **91.8%**
* Recall ≈ **91.0%**
* AUC ≈ **0.929** 

Nghe có vẻ rất cao.

---

### 12. Lưu ý khi diễn giải kết quả

Nếu nhìn bằng góc độ Machine Learning hiện nay thì **99.7% Accuracy không có nghĩa mô hình gần như hoàn hảo**.

Vì dữ liệu cực kỳ mất cân bằng:

* 98.56% khách không rời bỏ
* chỉ 1.44% rời bỏ

Nếu một mô hình luôn dự đoán **"không rời bỏ"**, Accuracy cũng đã rất cao. Do đó, Precision, Recall và đặc biệt là AUC phản ánh khả năng phát hiện khách sắp rời bỏ tốt hơn Accuracy trong trường hợp này.

---

### 13. Ý nghĩa thực tiễn

Thay vì chờ khách hàng bỏ đi rồi mới biết,

ngân hàng có thể:

1. Chạy mô hình mỗi tuần.
2. AI đưa ra danh sách khách hàng có nguy cơ cao.
3. Nhân viên gọi điện chăm sóc hoặc gửi ưu đãi.
4. Giữ được nhiều khách hàng hơn.

Đó chính là giá trị kinh doanh của bài báo.

---

### 14. Tóm tắt bài báo

> Ngân hàng sử dụng dữ liệu lịch sử giao dịch điện tử (Mobile Banking, Internet Banking, ATM, USSD...), cùng thông tin khách hàng như tuổi, giới tính, học vấn và thời gian gắn bó để huấn luyện một mô hình **Decision Tree** dự đoán ai có nguy cơ ngừng sử dụng dịch vụ. Mục tiêu không chỉ là dự đoán chính xác mà còn tạo ra các quy tắc dễ hiểu để nhà quản lý biết **vì sao** khách hàng có nguy cơ rời bỏ và chủ động đưa ra các biện pháp giữ chân họ. 

---

## Phần II. Khoảng trống nghiên cứu

Khoảng trống nghiên cứu của bài báo được xem xét theo hai lớp: **khoảng trống mà tác giả muốn giải quyết vào năm 2016** và **những khoảng trống còn lại sau nghiên cứu**.

### A. Khoảng trống mà bài báo hướng đến giải quyết

#### 1. Thiếu nghiên cứu về churn trong ngân hàng điện tử

Trước nghiên cứu này, các mô hình dự đoán khách hàng rời bỏ đã được áp dụng khá nhiều trong:

* viễn thông;
* thẻ tín dụng;
* thương mại điện tử;
* quản lý nhân sự.

Tuy nhiên, việc dự đoán khách hàng ngừng sử dụng **các dịch vụ ngân hàng điện tử** như Internet Banking, Mobile Banking, Telephone Banking, ATM và USSD vẫn chưa được nghiên cứu nhiều.

Vì vậy, khoảng trống chính là:

> **Thiếu một mô hình dễ hiểu để dự đoán khách hàng rời bỏ dựa trên dữ liệu sử dụng nhiều kênh ngân hàng điện tử.**

Tác giả cũng khẳng định rằng việc sử dụng kỹ thuật khai phá dữ liệu để dự đoán churn trong bối cảnh ngân hàng điện tử còn tương đối mới; cách thu thập và lựa chọn đặc trưng cho bài toán này là một điểm mới của nghiên cứu. 

#### 2. Thiếu mô hình vừa dự đoán vừa giải thích được nguyên nhân

Một số nghiên cứu trước sử dụng những mô hình như:

* SVM;
* mạng nơ-ron;
* logistic regression;
* random forest.

Những mô hình này có thể dự đoán tốt, nhưng không phải mô hình nào cũng dễ giải thích cho quản lý ngân hàng.

Bài báo muốn lấp khoảng trống:

> Không chỉ xác định **ai có khả năng rời bỏ**, mà còn phải chỉ ra **những đặc điểm nào khiến họ rời bỏ**.

Vì thế, tác giả chọn Decision Tree do mô hình này tạo ra các quy tắc dạng “nếu–thì”, dễ hiểu đối với người quản lý và có thể xử lý cả biến số lẫn biến phân loại. 

#### 3. Thiếu nghiên cứu kết hợp nhiều nhóm yếu tố

Nghiên cứu trước thường tập trung vào một hoặc một vài nhóm dữ liệu. Bài báo cố gắng kết hợp:

* thông tin nhân khẩu học;
* mức độ sử dụng dịch vụ;
* thời gian gắn bó với ngân hàng;
* khiếu nại;
* số lượng và giá trị giao dịch qua nhiều kênh điện tử.

Khoảng trống ở đây là:

> **Chưa có nhiều nghiên cứu kết hợp đồng thời hành vi giao dịch đa kênh và thông tin khách hàng để tìm ra các nhóm khách hàng có nguy cơ churn.**

Tuy nhiên, do dữ liệu ngân hàng bị giới hạn, nghiên cứu thực tế chỉ phân tích ba nhóm lớn: sự không hài lòng, mức độ sử dụng dịch vụ và thông tin khách hàng. 

---

### B. Những khoảng trống vẫn còn lại

Đây là phần quan trọng nếu bạn muốn dùng bài báo này để xây dựng đề tài mới.

#### 1. Định nghĩa churn còn quá đơn giản

Bài báo xem một khách hàng là churn nếu họ:

> Không thực hiện bất kỳ giao dịch ngân hàng điện tử nào trong ít nhất hai năm.



Định nghĩa này có một số hạn chế:

* hai năm là khoảng thời gian rất dài;
* khách hàng có thể vẫn còn tài khoản nhưng ít giao dịch;
* không phân biệt khách hàng giảm sử dụng và khách hàng rời bỏ hoàn toàn;
* không phù hợp với Mobile Banking hiện nay, nơi hành vi có thể thay đổi theo tuần hoặc tháng.

Khoảng trống mới có thể là:

> Xây dựng định nghĩa churn linh hoạt hơn dựa trên mức giảm tần suất giao dịch, thời gian không hoạt động hoặc sự suy giảm tương tác.

#### 2. Dữ liệu chỉ đến từ một ngân hàng

Nghiên cứu sử dụng 4.383 khách hàng của một ngân hàng trong giai đoạn 2013–2015. 

Do đó:

* kết quả có thể chỉ phù hợp với ngân hàng đó;
* chưa biết mô hình có hoạt động tốt ở ngân hàng khác hay quốc gia khác không;
* hành vi khách hàng ngân hàng hiện nay đã thay đổi đáng kể.

Khoảng trống:

> Cần kiểm chứng mô hình trên nhiều ngân hàng, nhiều khu vực và các giai đoạn thời gian khác nhau.

#### 3. Dữ liệu rất mất cân bằng

Chỉ có:

* 63 khách hàng churn;
* 4.320 khách hàng không churn.

Tức churn chỉ chiếm 1,44%.  

Tác giả dùng bootstrap để xử lý, nhưng chưa so sánh với các phương pháp hiện đại như:

* SMOTE;
* class weighting;
* focal loss;
* balanced random forest;
* anomaly detection.

Khoảng trống:

> Cần nghiên cứu các kỹ thuật xử lý mất cân bằng tốt hơn và đánh giá mô hình bằng các chỉ số phù hợp hơn như PR-AUC, recall của nhóm churn và cost-sensitive metrics.

#### 4. Chỉ sử dụng Decision Tree

Bài báo chọn Decision Tree vì dễ giải thích, nhưng không thực hiện so sánh toàn diện với nhiều mô hình khác trên cùng dữ liệu.

Khoảng trống:

> Chưa biết Decision Tree có thực sự là mô hình tốt nhất hay chỉ là mô hình dễ giải thích nhất.

Một nghiên cứu mới có thể so sánh:

* Logistic Regression;
* Random Forest;
* XGBoost;
* LightGBM;
* CatBoost;
* neural network.

Sau đó dùng SHAP để giải thích các mô hình mạnh hơn.

#### 5. Chưa sử dụng dữ liệu theo thời gian

Bài báo chủ yếu tổng hợp số lượng và giá trị giao dịch thành các biến đầu vào. Nó chưa phân tích đầy đủ quá trình thay đổi hành vi, ví dụ:

* số giao dịch giảm dần trong ba tháng;
* khoảng cách giữa các lần đăng nhập tăng lên;
* số tiền giao dịch giảm liên tục;
* khách hàng chuyển dần từ Mobile Banking sang kênh khác.

Khoảng trống:

> Chưa khai thác xu hướng hành vi theo thời gian trước khi khách hàng churn.

Đây là một khoảng trống rất tốt cho đề tài hiện đại.

#### 6. Thiếu nhiều yếu tố quan trọng về trải nghiệm khách hàng

Biến “customer complaint” bằng 0 đối với toàn bộ khách hàng, nên thực tế biến này không cung cấp thông tin dự đoán. 

Nghiên cứu cũng chưa có:

* lỗi ứng dụng;
* thời gian phản hồi;
* số lần đăng nhập thất bại;
* mức độ hài lòng;
* chất lượng hỗ trợ;
* phí dịch vụ;
* ưu đãi;
* trải nghiệm giao diện;
* dữ liệu khảo sát;
* nội dung phản hồi của khách hàng.

Chính tác giả thừa nhận rằng họ chỉ có thể phân tích những yếu tố đã được ghi nhận trong cơ sở dữ liệu ngân hàng. 

Khoảng trống:

> Cần kết hợp dữ liệu giao dịch với dữ liệu trải nghiệm, phản hồi và mức độ hài lòng để hiểu đầy đủ nguyên nhân churn.

#### 7. Mô hình chưa dự đoán sớm

Mô hình phân biệt người churn và không churn, nhưng chưa làm rõ:

* dự đoán trước bao nhiêu ngày hoặc bao nhiêu tháng;
* thời điểm nào ngân hàng nên can thiệp;
* xác suất churn thay đổi như thế nào theo thời gian.

Khoảng trống:

> Xây dựng hệ thống cảnh báo sớm, chẳng hạn dự đoán khách hàng có nguy cơ churn trong 30, 60 hoặc 90 ngày tiếp theo.

#### 8. Chưa chứng minh việc giữ chân có thực sự hiệu quả

Bài báo đề xuất ngân hàng chăm sóc các khách hàng có đặc điểm gần giống nhóm churn, nhưng không kiểm tra:

* chương trình ưu đãi có làm giảm churn không;
* gọi điện chăm sóc có hiệu quả không;
* nên áp dụng biện pháp nào cho từng nhóm;
* chi phí giữ chân có thấp hơn giá trị khách hàng hay không.



Khoảng trống:

> Mô hình mới chỉ dự đoán, chưa chuyển sang bài toán lựa chọn biện pháp can thiệp và đánh giá tác động thực tế.

---

### C. Cách diễn đạt khoảng trống nghiên cứu

> Mặc dù các phương pháp khai phá dữ liệu đã được sử dụng rộng rãi để dự đoán khách hàng rời bỏ trong viễn thông, thẻ tín dụng và thương mại điện tử, các nghiên cứu tập trung riêng vào hành vi sử dụng nhiều kênh ngân hàng điện tử vẫn còn hạn chế. Các nghiên cứu trước cũng chưa đồng thời khai thác dữ liệu giao dịch đa kênh, thông tin nhân khẩu học và mức độ gắn bó để tạo ra các quy tắc dự đoán dễ hiểu cho nhà quản lý. Vì vậy, nghiên cứu này sử dụng Decision Tree để xác định các đặc điểm và nhóm khách hàng có nguy cơ ngừng sử dụng dịch vụ ngân hàng điện tử.

Nếu viết theo góc nhìn nghiên cứu hiện đại:

> Tuy nhiên, nghiên cứu vẫn bị giới hạn bởi dữ liệu từ một ngân hàng, số lượng khách hàng churn rất nhỏ, định nghĩa churn dựa trên hai năm không giao dịch, thiếu dữ liệu hành vi theo thời gian và chưa so sánh với các mô hình machine learning hiện đại. Đây là cơ sở để phát triển một mô hình churn cho Mobile Banking có khả năng cảnh báo sớm, xử lý dữ liệu mất cân bằng và giải thích nguyên nhân dự đoán.

---

## Phần III. Hướng cải thiện nghiên cứu

Có nhiều điểm có thể cải thiện để phát triển nghiên cứu thành một phiên bản mạnh hơn, thực tế hơn và phù hợp với Mobile Banking hiện nay.

### 1. Định nghĩa churn ngắn và thực tế hơn

Bài báo xem khách hàng là churn khi họ **không có giao dịch ngân hàng điện tử trong ít nhất hai năm**. 

Hai năm là quá dài để ngân hàng can thiệp. Khi phát hiện thì khách hàng có thể đã rời bỏ từ lâu.

Có thể cải thiện bằng cách dự đoán:

* khách hàng có ngừng hoạt động trong 30, 60 hoặc 90 ngày tới không;
* tần suất giao dịch có giảm mạnh không;
* khách hàng có chuyển từ hoạt động thường xuyên sang gần như không sử dụng không.

Như vậy, mô hình trở thành hệ thống **cảnh báo sớm**, thay vì chỉ xác nhận khách đã rời bỏ.

---

### 2. Sử dụng dữ liệu theo thời gian

Bài báo chủ yếu dùng tổng số và tổng giá trị giao dịch qua ATM, Internet Banking, Mobile Banking, Telephone Banking và USSD. 

Nhưng churn thường xảy ra theo một quá trình:

```text
Tháng 1: 20 giao dịch
Tháng 2: 12 giao dịch
Tháng 3: 5 giao dịch
Tháng 4: 1 giao dịch
Tháng 5: không giao dịch
```

Xu hướng giảm này quan trọng hơn một con số tổng.

Nghiên cứu mới nên bổ sung:

* số giao dịch trong 7, 30, 60 và 90 ngày gần nhất;
* số ngày từ giao dịch cuối cùng;
* mức giảm hoạt động so với tháng trước;
* xu hướng số tiền giao dịch;
* số tháng liên tiếp giảm sử dụng;
* sự thay đổi giữa các kênh giao dịch.

---

### 3. Bổ sung dữ liệu hành vi trên ứng dụng

Nghiên cứu chỉ sử dụng những gì có trong cơ sở dữ liệu ngân hàng và chính tác giả thừa nhận đây là một hạn chế. 

Đối với Mobile Banking hiện nay, có thể bổ sung:

* số lần mở ứng dụng;
* số ngày hoạt động mỗi tháng;
* thời gian của mỗi phiên sử dụng;
* số lần đăng nhập thất bại;
* giao dịch bị lỗi;
* ứng dụng bị treo;
* khách hàng bỏ dở giao dịch;
* tính năng thường sử dụng;
* thiết bị và phiên bản ứng dụng;
* phản hồi trên App Store hoặc Google Play.

Các dữ liệu này giúp phát hiện sự khó chịu của khách hàng trước khi họ rời bỏ.

---

### 4. Cải thiện dữ liệu về sự hài lòng

Bài báo muốn sử dụng khiếu nại để phản ánh sự không hài lòng, nhưng biến khiếu nại bằng 0 đối với toàn bộ khách hàng. 

Như vậy, biến này gần như không có giá trị dự đoán.

Nghiên cứu mới nên sử dụng:

* số lần liên hệ tổng đài;
* nội dung khiếu nại;
* thời gian xử lý yêu cầu;
* mức độ hài lòng sau hỗ trợ;
* điểm NPS;
* đánh giá ứng dụng;
* phản hồi bằng văn bản;
* sentiment của phản hồi khách hàng.

---

### 5. So sánh nhiều mô hình

Bài báo chỉ tập trung vào Decision Tree vì mô hình dễ giải thích. 

Tuy nhiên, chưa thể kết luận Decision Tree là mô hình dự đoán tốt nhất.

Nên so sánh:

* Logistic Regression;
* Decision Tree;
* Random Forest;
* XGBoost;
* LightGBM;
* CatBoost;
* neural network.

Sau đó có thể dùng SHAP để giải thích các mô hình mạnh hơn.

Một thiết kế hợp lý là:

> Dùng Decision Tree làm baseline dễ hiểu, sau đó so sánh với các mô hình ensemble hiện đại.

---

### 6. Xử lý mất cân bằng dữ liệu tốt hơn

Dữ liệu chỉ có 63 khách hàng churn trên tổng số 4.383 khách hàng. 

Bài báo dùng bootstrap, nhưng có thể thử thêm:

* class weighting;
* SMOTE;
* Borderline-SMOTE;
* ADASYN;
* Balanced Random Forest;
* EasyEnsemble;
* cost-sensitive learning.

Quan trọng hơn, các phương pháp này phải được áp dụng **chỉ trên tập huấn luyện**, không được áp dụng trước khi chia dữ liệu, vì có thể gây rò rỉ dữ liệu.

---

### 7. Không tập trung quá nhiều vào Accuracy

Bài báo báo cáo Accuracy 99,70%, Precision 91,81%, Recall 91,00% và AUC 0,929. 

Nhưng vì 98,56% khách hàng là non-churn, Accuracy có thể gây hiểu nhầm. 

Nên bổ sung:

* PR-AUC;
* F1-score của lớp churn;
* recall của lớp churn;
* precision@top-k;
* lift;
* gain chart;
* confusion matrix;
* calibration;
* chi phí của false negative và false positive.

Trong thực tế, ngân hàng thường chỉ có thể liên hệ một số lượng khách hàng giới hạn. Vì vậy, chỉ số như **Precision@Top 5% hoặc Recall@Top 10%** có ý nghĩa kinh doanh hơn Accuracy.

---

### 8. Chia dữ liệu theo thời gian

Bài báo sử dụng 10-fold cross-validation. 

Tuy nhiên, churn là bài toán có yếu tố thời gian. Chia ngẫu nhiên có thể khiến dữ liệu tương lai xuất hiện trong tập huấn luyện để dự đoán quá khứ.

Một cách tốt hơn:

```text
Train: dữ liệu năm 2023
Validation: đầu năm 2024
Test: cuối năm 2024
```

Đây là đánh giá sát với tình huống triển khai thực tế:

> Học từ quá khứ để dự đoán tương lai.

---

### 9. Kiểm chứng trên nhiều ngân hàng và nhiều thời kỳ

Bài báo chỉ sử dụng 4.383 khách hàng từ một ngân hàng trong giai đoạn 2013–2015. 

Điều này hạn chế khả năng khái quát.

Có thể cải thiện bằng cách:

* thử nghiệm trên nhiều ngân hàng;
* so sánh khách hàng thành thị và nông thôn;
* so sánh nhóm tuổi;
* kiểm tra trên các giai đoạn kinh tế khác nhau;
* đánh giá riêng khách hàng mới và khách hàng lâu năm;
* kiểm tra mô hình ở Việt Nam.

---

### 10. Phân biệt nhiều mức độ churn

Bài báo chia khách hàng thành hai nhóm:

* churn;
* non-churn.

Trong thực tế có thể có nhiều trạng thái:

1. Hoạt động bình thường.
2. Hoạt động giảm.
3. Gần như không hoạt động.
4. Ngừng sử dụng Mobile Banking nhưng vẫn dùng ATM.
5. Ngừng toàn bộ dịch vụ ngân hàng điện tử.
6. Đóng tài khoản.

Một mô hình nhiều mức sẽ phản ánh hành vi thực tế tốt hơn mô hình nhị phân.

---

### 11. Tách churn của ứng dụng và churn của ngân hàng

Khách hàng ngừng dùng Mobile Banking không nhất thiết đã rời khỏi ngân hàng.

Họ có thể:

* chuyển sang ATM;
* giao dịch tại quầy;
* dùng Internet Banking;
* giữ tài khoản nhưng không dùng ứng dụng.

Nghiên cứu mới cần phân biệt:

* **channel churn**: bỏ một kênh;
* **digital churn**: bỏ các kênh số;
* **product churn**: bỏ một sản phẩm;
* **bank churn**: rời ngân hàng hoàn toàn.

Đây là cải tiến rất quan trọng về mặt định nghĩa bài toán.

---

### 12. Chuyển từ dự đoán sang hành động

Bài báo đề xuất cung cấp tiện ích, nâng cao chất lượng dịch vụ và đáp ứng nhu cầu của nhóm có nguy cơ churn. 

Nhưng chưa kiểm chứng biện pháp nào thực sự hiệu quả.

Có thể cải thiện bằng cách kết hợp:

* churn prediction;
* customer lifetime value;
* uplift modeling;
* A/B testing;
* recommender cho chiến dịch giữ chân.

Ví dụ:

```text
Khách A có nguy cơ churn cao
nhưng ưu đãi không làm thay đổi hành vi
→ không nên tốn chi phí.

Khách B có nguy cơ churn trung bình
nhưng rất nhạy với miễn phí chuyển khoản
→ nên ưu tiên chăm sóc.
```

Đây là bước từ **“ai sẽ rời bỏ?”** sang **“ai có thể được giữ lại?”**

---

### 13. Ba hướng cải thiện cần ưu tiên

Nếu chỉ chọn ba hướng mạnh nhất để phát triển đề tài mới, nên chọn:

#### 13.1. Dự đoán sớm theo thời gian

Dự đoán churn trong 30–90 ngày bằng dữ liệu strict-past.

#### 13.2. So sánh mô hình hiện đại và giải thích bằng SHAP

So sánh Logistic Regression, Random Forest, XGBoost, LightGBM và CatBoost.

#### 13.3. Kết hợp hành vi giao dịch với trải nghiệm ứng dụng

Bổ sung đăng nhập, lỗi giao dịch, mức giảm sử dụng, phản hồi và lịch sử hỗ trợ.

---

### 14. Đề xuất hướng phát triển thành đề tài mới

> **Developing an Explainable Early Churn Prediction Model for Mobile Banking Using Temporal Customer Behavior**

Tạm dịch:

> **Xây dựng mô hình có khả năng giải thích để cảnh báo sớm khách hàng rời bỏ dịch vụ Mobile Banking dựa trên hành vi theo thời gian**

Điểm mới có thể là:

* định nghĩa churn trong 30–90 ngày;
* tạo đặc trưng hành vi theo cửa sổ thời gian;
* xử lý mất cân bằng;
* so sánh nhiều mô hình;
* giải thích bằng SHAP;
* đánh giá theo thời gian;
* đo hiệu quả kinh doanh bằng Precision@Top-k và lift.
