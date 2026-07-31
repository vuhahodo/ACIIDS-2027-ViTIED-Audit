# Phân tích bài báo: Dự đoán khách hàng rời bỏ dịch vụ mobile banking tại Việt Nam

> **Bài báo:** *Building a proper churn prediction model for Vietnam's mobile banking service*  
> **Tên tiếng Việt:** Xây dựng mô hình dự đoán khách hàng rời bỏ dịch vụ ngân hàng di động tại Việt Nam  
> **Nguồn dữ liệu:** Khách hàng của Ngân hàng Quốc tế Việt Nam (VIB)

Tài liệu được trình bày theo ba phần:

1. **Tóm lược nghiên cứu:** mục tiêu, dữ liệu, phương pháp, kết quả và ý nghĩa thực tiễn.
2. **Khoảng trống nghiên cứu:** những vấn đề mà bài báo hướng đến giải quyết.
3. **Hướng cải thiện:** các đề xuất để nâng cao thiết kế nghiên cứu, mô hình và giá trị ứng dụng.

---

## Phần I. Tóm lược nghiên cứu

### 1. Bài báo muốn giải quyết vấn đề gì?

Bài báo muốn trả lời câu hỏi:

> **Khách hàng nào có khả năng sắp ngừng sử dụng dịch vụ mobile banking?**

Trong bài, **churn** nghĩa là khách hàng rời bỏ ngân hàng hoặc ngừng sử dụng dịch vụ ngân hàng.

Ví dụ, một khách hàng trước đây thường xuyên chuyển khoản, thanh toán hóa đơn và kiểm tra số dư, nhưng gần đây gần như không còn hoạt động. Ngân hàng muốn phát hiện sớm trường hợp này để có thể:

* gửi ưu đãi;
* gọi điện chăm sóc;
* hỗ trợ vấn đề khách hàng đang gặp;
* đề xuất dịch vụ phù hợp;
* giữ khách hàng trước khi họ thực sự rời đi.

Thay vì nhân viên kiểm tra thủ công từng người, nghiên cứu xây dựng một hệ thống tự động để phân khách hàng thành hai nhóm:

| Kết quả     | Ý nghĩa                      |
| ----------- | ---------------------------- |
| Churner     | Có nguy cơ rời bỏ            |
| Non-churner | Có khả năng tiếp tục sử dụng |

Mục tiêu của nghiên cứu là áp dụng các kỹ thuật khai phá dữ liệu và machine learning để dự đoán hai nhóm này. 

---

### 2. Có thể hiểu mô hình này như một nhân viên ngân hàng thông minh

Hãy tưởng tượng một nhân viên ngân hàng có kinh nghiệm quan sát rằng:

* khách hàng mới đăng ký nhưng ít sử dụng ứng dụng;
* số lần giao dịch mỗi tháng giảm;
* khách hàng chỉ dùng rất ít chức năng;
* thời gian sử dụng dịch vụ còn ngắn;

thì người này có thể có nguy cơ rời bỏ cao hơn.

Machine learning cũng làm việc tương tự, nhưng nó có thể kiểm tra hàng chục nghìn khách hàng cùng lúc. Máy tính xem lại dữ liệu trong quá khứ để học các dấu hiệu thường xuất hiện ở nhóm đã rời đi, sau đó áp dụng những dấu hiệu đó cho khách hàng hiện tại.

Điều quan trọng là mô hình chỉ đưa ra **khả năng hoặc cảnh báo**, không khẳng định chắc chắn rằng khách hàng sẽ rời bỏ.

---

### 3. Dữ liệu được sử dụng

Nghiên cứu sử dụng:

* **66.736 bản ghi** khách hàng;
* dữ liệu từ người sử dụng mobile banking của VIB;
* dữ liệu được thu thập trong năm 2019;
* khoảng **35,59%** được gắn nhãn là khách hàng rời bỏ;
* khoảng **64,41%** là khách hàng không rời bỏ. 

Có thể hình dung rằng cứ 100 khách hàng trong dữ liệu thì có khoảng:

* 36 người thuộc nhóm rời bỏ;
* 64 người thuộc nhóm tiếp tục sử dụng.

Tỷ lệ này tương đối quan trọng vì mô hình không chỉ học từ một nhóm rất nhỏ khách hàng rời bỏ.

---

### 4. Mô hình nhìn vào những thông tin nào?

Dữ liệu gồm nhiều nhóm thông tin.

#### 4.1. Thông tin cơ bản của khách hàng

* tuổi;
* giới tính;
* khách hàng có phải nhân viên VIB hay không;
* thời gian đã sử dụng e-banking.

#### 4.2. Hành vi trên ứng dụng

* số loại hoạt động đã thực hiện;
* số loại giao dịch;
* tổng số giao dịch;
* số giao dịch trung bình mỗi tháng;
* giá trị giao dịch trung bình, lớn nhất và nhỏ nhất.

#### 4.3. Sản phẩm tài chính

* số tài khoản thanh toán;
* số tiền gửi có kỳ hạn;
* số khoản vay;
* số thẻ tín dụng;
* số thẻ ghi nợ;
* số dư trong các loại tài khoản. 

Nói đơn giản, mô hình không đọc nội dung tin nhắn riêng tư của khách hàng. Nó chủ yếu quan sát **mức độ và cách khách hàng sử dụng dịch vụ ngân hàng**.

---

### 5. Yếu tố nào quan trọng nhất?

Kết quả của bài báo cho thấy **thời gian khách hàng sử dụng e-banking – Tenure** là đặc trưng có ảnh hưởng cao nhất đến việc phân loại khách hàng. 

Ngoài ra, phần kết luận cho rằng:

* dữ liệu về hành vi sử dụng ứng dụng có ảnh hưởng lớn nhất;
* thông tin nhân khẩu học có ảnh hưởng ở mức tương đối;
* thông tin về khoản vay và tiền gửi không đóng góp nhiều trong dữ liệu của nghiên cứu này. 

Thông điệp dễ hiểu là:

> **Cách khách hàng sử dụng ứng dụng có thể quan trọng hơn việc họ đang có bao nhiêu sản phẩm ngân hàng.**

Ví dụ, một khách hàng có tài khoản nhưng gần như không thực hiện giao dịch có thể đáng chú ý hơn một khách hàng có số dư thấp nhưng vẫn thường xuyên sử dụng ứng dụng.

Tuy nhiên, đây là kết quả trên bộ dữ liệu cụ thể của VIB năm 2019, không nên coi là quy luật đúng với mọi ngân hàng.

---

### 6. Ba phương pháp được so sánh

Nghiên cứu thử ba mô hình.

#### 6.1. K-Nearest Neighbors (KNN)

Có thể hiểu KNN theo cách:

> Muốn dự đoán một khách hàng mới, hãy tìm những khách hàng cũ giống người đó nhất và xem phần lớn họ có rời bỏ hay không.

Ví dụ, một khách hàng:

* mới sử dụng được ba tháng;
* chỉ giao dịch một lần mỗi tháng;
* dùng rất ít chức năng;

sẽ được so sánh với những khách hàng có hành vi gần giống như vậy.

Nếu phần lớn những người tương tự đã rời bỏ thì mô hình dự đoán người mới cũng có nguy cơ rời bỏ.

Nhược điểm là việc xác định “giống nhau” không đơn giản. Nếu chọn số lượng hàng xóm không phù hợp, mô hình có thể học quá sát dữ liệu cũ hoặc bỏ qua những khác biệt quan trọng. 

#### 6.2. Random Forest (Rừng ngẫu nhiên)

Random Forest giống như việc hỏi ý kiến của nhiều chuyên gia.

Mỗi “cây quyết định” xem xét một phần dữ liệu và đưa ra kết luận riêng. Cuối cùng, hệ thống tổng hợp ý kiến của nhiều cây để ra quyết định.

Ví dụ:

* cây thứ nhất quan tâm đến thời gian sử dụng;
* cây thứ hai quan tâm đến số lần giao dịch;
* cây thứ ba quan tâm đến số chức năng đã sử dụng;
* sau đó các cây bỏ phiếu khách hàng có rời bỏ hay không.

Một cây riêng lẻ có thể sai, nhưng việc tổng hợp nhiều cây thường ổn định hơn. Bài báo cũng so sánh cách này với việc người mua đọc nhiều đánh giá trước khi ra quyết định, thay vì chỉ tin một người. 

#### 6.3. Gradient Boosting

Gradient Boosting giống như một nhóm nhân viên làm việc nối tiếp nhau:

1. mô hình đầu tiên đưa ra dự đoán;
2. mô hình tiếp theo xem mô hình trước đã sai ở đâu;
3. nó tập trung sửa các lỗi đó;
4. các mô hình sau tiếp tục cải thiện những sai sót còn lại.

Khác với Random Forest, các mô hình trong Gradient Boosting không làm việc hoàn toàn độc lập. Mô hình sau học từ lỗi của mô hình trước. 

Đây là phương pháp đạt kết quả tốt nhất trong bài báo.

---

### 7. Quy trình thực hiện nghiên cứu

Quy trình có thể rút gọn thành năm bước:

#### Bước 1: Thu thập dữ liệu

Ngân hàng thu thập dữ liệu hoạt động của khách hàng và xác định ai đã rời bỏ.

#### Bước 2: Làm sạch dữ liệu

Các giá trị thiếu, trùng lặp hoặc sai định dạng cần được xử lý. Trong bộ dữ liệu này, tác giả cho biết không gặp vấn đề về dữ liệu bị thiếu. 

#### Bước 3: Chuyển dữ liệu thành dạng máy tính hiểu được

Ví dụ, giới tính, phương thức xác minh hoặc kênh đăng ký ban đầu là dữ liệu dạng chữ. Chúng cần được chuyển thành mã số để mô hình có thể xử lý. 

#### Bước 4: Chia dữ liệu

* 70% dữ liệu dùng để cho mô hình học;
* 30% còn lại dùng để kiểm tra mô hình.

Việc này giống như cho sinh viên học bằng một bộ bài tập, sau đó kiểm tra bằng một bộ câu hỏi khác mà sinh viên chưa nhìn thấy. 

#### Bước 5: So sánh các mô hình

Ba mô hình được đánh giá bằng nhiều chỉ số, không chỉ dựa trên một con số duy nhất.

---

### 8. Các chỉ số đánh giá có ý nghĩa gì?

#### 8.1. Accuracy – Độ chính xác tổng thể

Trong 100 khách hàng, mô hình dự đoán đúng bao nhiêu người.

Ví dụ, Accuracy 80% nghĩa là mô hình dự đoán đúng khoảng 80 trong 100 trường hợp.

Tuy nhiên, Accuracy chưa đủ để đánh giá một hệ thống churn. Nếu đa số khách hàng không rời bỏ, mô hình có thể đạt Accuracy khá cao chỉ bằng cách thường xuyên dự đoán “không rời bỏ”.

#### 8.2. Precision – Độ chính xác của cảnh báo

Trong số những khách hàng mà mô hình cảnh báo là sắp rời bỏ, có bao nhiêu người thực sự rời bỏ?

Ví dụ, Precision 74% nghĩa là trong 100 người được cảnh báo thì khoảng 74 người thực sự thuộc nhóm churn.

Precision cao giúp ngân hàng tránh lãng phí chi phí chăm sóc nhầm những khách hàng không có ý định rời đi.

#### 8.3. Recall – Khả năng tìm được khách hàng rời bỏ

Trong tất cả khách hàng thực sự rời bỏ, mô hình tìm được bao nhiêu người?

Ví dụ, Recall 66% nghĩa là trong 100 khách hàng thực sự rời bỏ, mô hình phát hiện được khoảng 66 người và bỏ sót khoảng 34 người.

Recall cao quan trọng khi ngân hàng muốn bỏ sót càng ít khách hàng có nguy cơ càng tốt.

#### 8.4. F1-score – Sự cân bằng giữa Precision và Recall

F1-score dùng để cân bằng hai mục tiêu:

* cảnh báo phải đủ chính xác;
* đồng thời không được bỏ sót quá nhiều người.

#### 8.5. ROC-AUC – Khả năng xếp hạng rủi ro

ROC-AUC cho biết mô hình có phân biệt tốt giữa người có nguy cơ rời bỏ và người không rời bỏ hay không.

Có thể hiểu gần đúng:

* 50%: gần giống đoán ngẫu nhiên;
* càng gần 100%: khả năng phân biệt càng tốt.

Các chỉ số Accuracy, Recall, Precision, F1 và ROC-AUC được tác giả dùng để so sánh ba mô hình. 

---

### 9. Kết quả chính

Trước khi tinh chỉnh, kết quả được báo cáo như sau:

| Mô hình           |   Accuracy |    ROC-AUC |   F1-score |     Recall |  Precision |
| ----------------- | ---------: | ---------: | ---------: | ---------: | ---------: |
| KNN               |     61,84% |     58,84% |     28,71% |     33,89% |     45,12% |
| Random Forest     |     77,07% |     82,66% |     64,75% |     59,22% |     71,41% |
| Gradient Boosting | **79,45%** | **86,13%** | **69,45%** | **65,66%** | **73,69%** |



#### 9.1. Diễn giải kết quả

**KNN hoạt động khá yếu.**

* Chỉ tìm được khoảng 34% khách hàng thực sự rời bỏ.
* ROC-AUC khoảng 59%, không cao hơn nhiều so với đoán ngẫu nhiên.

**Random Forest hoạt động tốt hơn rõ rệt.**

* Accuracy khoảng 77%.
* Precision khoảng 71%.
* Recall khoảng 59%.

**Gradient Boosting tốt nhất.**

* Accuracy gần 80%;
* ROC-AUC khoảng 86%;
* trong những người được cảnh báo là churn, khoảng 74% là dự đoán đúng;
* phát hiện được khoảng 66% tổng số người thực sự rời bỏ.

Sau khi điều chỉnh các tham số, Gradient Boosting đạt:

* **Accuracy: 79,71%**
* **ROC-AUC: 86,23%** 

Phần kết luận cũng báo cáo F1-score sau tinh chỉnh là khoảng 70,01%. 

---

### 10. Có phải mô hình đúng 86,23% không?

Không nên hiểu như vậy.

Con số **86,23% là ROC-AUC**, không phải tỷ lệ dự đoán đúng trực tiếp.

Tỷ lệ dự đoán đúng tổng thể là **79,71%**.

ROC-AUC 86,23% cho thấy mô hình có khả năng tương đối tốt trong việc xếp khách hàng có nguy cơ cao hơn khách hàng có nguy cơ thấp. Nhưng nó không có nghĩa là mọi dự đoán đều đúng 86,23%.

---

### 11. Ví dụ ứng dụng trong thực tế

Giả sử ngân hàng có 10.000 khách hàng mobile banking.

Mô hình có thể chấm cho mỗi khách hàng một mức rủi ro:

| Khách hàng | Nguy cơ rời bỏ |
| ---------- | -------------: |
| A          |            92% |
| B          |            81% |
| C          |            68% |
| D          |            20% |
| E          |             6% |

Ngân hàng có thể ưu tiên chăm sóc A, B và C trước.

Các hành động có thể gồm:

* hỏi khách hàng có gặp lỗi ứng dụng không;
* hỗ trợ mở khóa hoặc xác minh tài khoản;
* cung cấp miễn phí giao dịch;
* giới thiệu tính năng phù hợp;
* gửi ưu đãi cá nhân hóa.

Mục đích thực tế không chỉ là dự đoán mà còn là:

> **Biến dự đoán thành hành động giữ chân khách hàng.**

Tác giả đề xuất ngân hàng sử dụng mô hình định kỳ, chẳng hạn dự báo theo quý, để xây dựng kế hoạch chăm sóc riêng cho từng nhóm khách hàng. 

---

### 12. Điểm mạnh của bài báo

#### 12.1. Dữ liệu thực tế tại Việt Nam

Nghiên cứu sử dụng dữ liệu thật từ một ngân hàng Việt Nam, thay vì chỉ sử dụng bộ dữ liệu mẫu quốc tế. Vì vậy, bài có giá trị tham khảo cho bối cảnh mobile banking tại Việt Nam.

#### 12.2. Quy mô dữ liệu khá lớn

Hơn 66.000 bản ghi là quy mô đủ lớn để thực hiện một thử nghiệm machine learning cơ bản.

#### 12.3. So sánh nhiều phương pháp

Bài không kết luận dựa trên một mô hình duy nhất mà so sánh KNN, Random Forest và Gradient Boosting.

#### 12.4. Không chỉ sử dụng Accuracy

Tác giả còn sử dụng Precision, Recall, F1-score và ROC-AUC. Điều này phù hợp hơn với bài toán churn, nơi việc phát hiện đúng khách hàng rời bỏ quan trọng hơn chỉ nhìn vào độ chính xác tổng thể.

#### 12.5. Có khả năng chuyển thành quy tắc dễ đọc

Bài sử dụng cây quyết định để tạo các quy tắc dạng “Nếu – Thì”, giúp nhà quản lý hiểu được vì sao một khách hàng bị xếp vào nhóm churn. 

---

### 13. Những hạn chế cần lưu ý

#### 13.1. Dữ liệu chỉ đến từ một ngân hàng và một năm

Dữ liệu đến từ VIB trong năm 2019. Vì vậy, chưa thể chắc chắn rằng mô hình sẽ hoạt động tương tự với:

* ngân hàng khác;
* khách hàng ở giai đoạn hiện nay;
* các ứng dụng ngân hàng có thiết kế khác;
* hành vi phát sinh sau đại dịch;
* các dịch vụ ngân hàng số mới.

Nói cách khác, mô hình tốt trên VIB năm 2019 chưa chắc tốt trên toàn bộ ngành ngân hàng Việt Nam.

#### 13.2. Chia dữ liệu ngẫu nhiên thay vì theo thời gian

Bài chia ngẫu nhiên 70% để huấn luyện và 30% để kiểm tra. 

Trong thực tế, mục tiêu là dùng dữ liệu quá khứ để dự đoán tương lai. Do đó, cách kiểm tra chặt chẽ hơn sẽ là:

* huấn luyện bằng khách hàng hoặc dữ liệu ở giai đoạn đầu;
* kiểm tra bằng dữ liệu ở giai đoạn sau.

Việc chia ngẫu nhiên có thể làm bài toán dễ hơn so với triển khai thật, đặc biệt nếu các bản ghi ở tập huấn luyện và kiểm tra có đặc điểm thời gian gần nhau.

#### 13.3. Chưa mô tả thật rõ định nghĩa “rời bỏ mobile banking”

Bài nói nhãn churn thể hiện khách hàng rời bỏ, nhưng để triển khai thực tế cần định nghĩa rất cụ thể:

* không đăng nhập trong bao lâu được xem là churn?
* không giao dịch nhưng vẫn kiểm tra số dư có phải churn không?
* đóng toàn bộ tài khoản hay chỉ ngừng dùng ứng dụng?
* khách hàng quay lại sau vài tháng được tính như thế nào?

Nếu nhãn churn không rõ, mô hình có thể dự đoán một khái niệm không hoàn toàn phù hợp với mục tiêu kinh doanh.

#### 13.4. Khả năng phát hiện churn vẫn chưa hoàn hảo

Recall của Gradient Boosting khoảng 65,66%. Điều này nghĩa là mô hình vẫn có thể bỏ sót khoảng một phần ba số khách hàng thực sự rời bỏ. 

Do đó, ngân hàng không nên coi mô hình là công cụ quyết định tuyệt đối. Nó nên được dùng như một hệ thống ưu tiên hoặc cảnh báo sớm.

#### 13.5. Chưa đánh giá hiệu quả kinh doanh

Bài đánh giá khả năng dự đoán nhưng chưa trả lời đầy đủ các câu hỏi:

* sau khi liên hệ khách hàng, ngân hàng giữ được bao nhiêu người?
* chi phí ưu đãi là bao nhiêu?
* lợi nhuận giữ lại được là bao nhiêu?
* cảnh báo sai gây lãng phí bao nhiêu?
* nhóm khách hàng nào đáng ưu tiên nhất?

Một mô hình có Accuracy cao chưa chắc mang lại lợi nhuận cao nếu chi phí can thiệp quá lớn.

#### 13.6. Một số mô tả kỹ thuật trong bài chưa thật chính xác

Phần giải thích ma trận nhầm lẫn trong bài có dấu hiệu gán nhầm ý nghĩa của False Positive, True Negative và False Negative. Vì vậy, người đọc nên dựa vào định nghĩa chuẩn của các chỉ số thay vì sao chép nguyên văn phần mô tả đó. 

Ngoài ra, bài có một số con số không hoàn toàn nhất quán giữa phần văn bản, bảng và biểu đồ. Ví dụ, kết quả ROC-AUC của Gradient Boosting được báo cáo là khoảng 86%, nhưng một nhãn trong hình lại xuất hiện giá trị khác. Kết luận tổng thể của bài vẫn xác định Gradient Boosting là mô hình tốt nhất, nhưng việc trình bày số liệu cần được kiểm tra cẩn thận.

---

### 14. Ý nghĩa quan trọng nhất của nghiên cứu

Thông điệp chính không phải là “Gradient Boosting luôn là mô hình tốt nhất”.

Thông điệp thực sự là:

> Ngân hàng có thể sử dụng dữ liệu hành vi trên ứng dụng để phát hiện sớm những khách hàng có nguy cơ rời bỏ, từ đó ưu tiên chăm sóc họ trước khi quá muộn.

Nghiên cứu cũng cho thấy hành vi thực tế của khách hàng trên mobile banking có thể mang nhiều thông tin hơn một số dữ liệu tài chính truyền thống.

---

### 15. Kết luận phần tóm lược

Có thể tóm tắt toàn bộ bài báo trong một câu:

> **Bài báo sử dụng lịch sử sử dụng mobile banking của hơn 66.000 khách hàng VIB để huấn luyện máy tính nhận diện người có nguy cơ rời bỏ; trong ba phương pháp được thử nghiệm, Gradient Boosting đạt kết quả tốt nhất với Accuracy khoảng 79,7% và ROC-AUC khoảng 86,2%.**

Tuy nhiên, đây mới là một nghiên cứu thử nghiệm. Trước khi áp dụng thực tế, ngân hàng cần kiểm tra mô hình trên dữ liệu mới, đánh giá theo thời gian, xác định rõ churn và đo hiệu quả giữ chân khách hàng, thay vì chỉ nhìn vào độ chính xác kỹ thuật.

---

## Phần II. Khoảng trống nghiên cứu

Khoảng trống nghiên cứu chính của bài báo nằm ở các điểm sau:

### 1. Thiếu nghiên cứu trong bối cảnh mobile banking Việt Nam

Phần lớn các nghiên cứu trước được thực hiện trên dữ liệu ngân hàng hoặc viễn thông tại các quốc gia khác như Mỹ, Ấn Độ và Trung Quốc. Trong khi đó, hành vi sử dụng ngân hàng số của khách hàng Việt Nam có thể khác về mức độ tiếp cận công nghệ, thói quen giao dịch và đặc điểm thị trường.

Vì vậy, bài báo hướng đến việc kiểm chứng khả năng dự đoán churn bằng dữ liệu thực tế của khách hàng mobile banking tại Việt Nam. 

### 2. Chưa có sự thống nhất về mô hình tốt nhất

Các nghiên cứu trước đưa ra kết quả khác nhau:

* một số nghiên cứu cho rằng Decision Tree tốt nhất;
* một số nghiên cứu chọn Random Forest;
* một số khác cho rằng ANN, Naïve Bayes hoặc AdaBoost hiệu quả hơn.

Điều này cho thấy không có một thuật toán luôn tốt nhất cho mọi bộ dữ liệu. Hiệu quả mô hình phụ thuộc vào đặc điểm khách hàng, biến đầu vào và tỷ lệ churn trong từng trường hợp.

Bài báo vì thế so sánh trực tiếp ba thuật toán KNN, Random Forest và Gradient Boosting trên cùng một bộ dữ liệu của VIB.

### 3. Nhiều nghiên cứu trước tập trung vào Accuracy

Một số công trình trước chủ yếu đánh giá mô hình bằng độ chính xác tổng thể. Tuy nhiên, trong bài toán churn, Accuracy cao chưa chắc có nghĩa là mô hình phát hiện tốt khách hàng sắp rời bỏ.

Ví dụ, mô hình có thể dự đoán phần lớn khách hàng là “không rời bỏ” và vẫn đạt Accuracy tương đối cao, nhưng lại bỏ sót nhiều khách hàng thực sự rời đi.

Bài báo khắc phục điểm này bằng cách sử dụng thêm:

* Precision;
* Recall;
* F1-score;
* ROC-AUC.

Các chỉ số này giúp đánh giá đầy đủ hơn khả năng phát hiện churn.  

### 4. Thiếu sự kết hợp giữa khả năng dự đoán và khả năng giải thích

Một mô hình có kết quả tốt nhưng quá khó hiểu sẽ khó được nhà quản lý ngân hàng sử dụng. Các nhà quản lý không chỉ cần biết khách hàng nào có nguy cơ rời bỏ mà còn cần biết:

> Vì sao khách hàng đó được dự đoán là churn?

Bài báo không chỉ so sánh mô hình mà còn:

* phân tích mức độ quan trọng của các đặc trưng;
* sử dụng cây quyết định để tạo ra các quy tắc dạng “Nếu – Thì”;
* chuyển kết quả kỹ thuật thành thông tin dễ hiểu cho nhà quản lý.  

### 5. Chưa làm rõ vai trò của hành vi sử dụng ứng dụng

Nhiều nghiên cứu churn sử dụng thông tin nhân khẩu học hoặc sản phẩm tài chính. Tuy nhiên, chưa rõ nhóm dữ liệu nào có ảnh hưởng lớn nhất đối với khách hàng mobile banking tại Việt Nam.

Bài báo xem xét đồng thời:

* thông tin nhân khẩu học;
* thời gian sử dụng dịch vụ;
* tài khoản, tiền gửi, khoản vay và thẻ;
* số lượng và tần suất giao dịch;
* mức độ hoạt động trên ứng dụng.

Kết quả cho thấy hành vi sử dụng ứng dụng có ảnh hưởng lớn hơn nhiều biến tài chính truyền thống. 

### 6. Cách diễn đạt khoảng trống nghiên cứu

Có thể diễn đạt khoảng trống nghiên cứu bằng tiếng Anh như sau:

> Although previous studies have applied various statistical and machine learning techniques to customer churn prediction, several gaps remain. First, limited research has examined churn prediction specifically in the context of mobile banking in Vietnam using real customer data. Second, previous studies have reported inconsistent findings regarding the most effective classification algorithm. Third, many studies have relied primarily on overall accuracy without sufficiently considering precision, recall, F1-score, and ROC-AUC, which are important for evaluating churn detection. Finally, there remains a need to combine predictive performance with interpretable information that can help banking managers understand the factors associated with customer departure. Therefore, this study compares KNN, Random Forest, and Gradient Boosting using Vietnamese mobile banking data and evaluates both model performance and feature-level explanations.

### 7. Lưu ý về đóng góp của bài báo

Khoảng trống của bài này chủ yếu là **khoảng trống về bối cảnh, thực nghiệm và ứng dụng**, không phải khoảng trống về thuật toán mới.

Bài báo không đề xuất một thuật toán machine learning hoàn toàn mới. Đóng góp chính là:

> áp dụng và so sánh các mô hình hiện có trên dữ liệu mobile banking thực tế tại Việt Nam, sau đó chọn mô hình phù hợp và cung cấp các quy tắc hỗ trợ quản lý.

---

## Phần III. Hướng cải thiện nghiên cứu

Bài báo có thể được cải thiện ở cả **thiết kế nghiên cứu, mô hình kỹ thuật và giá trị ứng dụng thực tế**.

### 1. Định nghĩa churn rõ ràng hơn

Bài báo chưa trình bày thật cụ thể khi nào một khách hàng được xem là đã rời bỏ mobile banking.

Cần xác định rõ, chẳng hạn:

* không đăng nhập trong 90 ngày;
* không phát sinh giao dịch trong 4 tháng;
* hủy đăng ký mobile banking;
* đóng toàn bộ tài khoản;
* hay chuyển sang trạng thái không hoạt động.

Đây là điểm rất quan trọng vì mô hình học trực tiếp từ nhãn churn. Nếu nhãn chưa rõ hoặc chưa phản ánh đúng hành vi rời bỏ, kết quả dự đoán dù cao cũng khó áp dụng.

### 2. Chia dữ liệu theo thời gian thay vì ngẫu nhiên

Nghiên cứu chia ngẫu nhiên dữ liệu theo tỷ lệ 70% huấn luyện và 30% kiểm tra. 

Cách đánh giá thực tế hơn là:

* dùng dữ liệu từ các tháng đầu để huấn luyện;
* dự đoán khách hàng rời bỏ trong các tháng sau.

Ví dụ:

* huấn luyện: tháng 1–9;
* kiểm tra: tháng 10–12.

Điều này mô phỏng đúng tình huống ngân hàng dùng quá khứ để dự đoán tương lai, đồng thời giảm nguy cơ mô hình vô tình tiếp cận thông tin tương lai.

### 3. Tránh rò rỉ dữ liệu

Cần kiểm tra liệu các biến đầu vào có chứa thông tin chỉ xuất hiện sau khi khách hàng đã rời bỏ hay không.

Ví dụ, nếu tổng số giao dịch hoặc số dư được tính sau thời điểm khách hàng churn, mô hình có thể dự đoán tốt vì đã nhìn thấy hậu quả của churn, chứ không thực sự cảnh báo trước.

Một thiết kế tốt hơn nên quy định:

* **cửa sổ quan sát:** dữ liệu hành vi trong 3 tháng trước;
* **thời điểm dự đoán:** ngày cuối cửa sổ quan sát;
* **cửa sổ kết quả:** khách hàng có churn trong 1–3 tháng tiếp theo hay không.

Ví dụ:

> Dùng hành vi từ tháng 1 đến tháng 3 để dự đoán khách hàng có rời bỏ trong tháng 4 hay không.

### 4. Đánh giá trên dữ liệu mới hoặc ngân hàng khác

Dữ liệu chỉ đến từ VIB trong năm 2019. 

Để chứng minh mô hình có khả năng khái quát, nghiên cứu nên kiểm tra thêm trên:

* dữ liệu VIB của năm khác;
* dữ liệu từ ngân hàng khác;
* khách hàng ở các khu vực khác nhau;
* các giai đoạn trước và sau khi ứng dụng được cập nhật.

Nếu mô hình chỉ tốt trên một tập dữ liệu cụ thể, chưa thể khẳng định đó là mô hình phù hợp cho mobile banking Việt Nam nói chung.

### 5. Bổ sung các mô hình baseline hiện đại hơn

Bài chỉ so sánh KNN, Random Forest và Gradient Boosting. Có thể bổ sung:

* Logistic Regression làm baseline đơn giản;
* Decision Tree;
* XGBoost;
* LightGBM;
* CatBoost;
* Neural Network.

Logistic Regression đặc biệt cần thiết vì nó dễ hiểu và giúp trả lời câu hỏi:

> Các mô hình phức tạp có thực sự tốt hơn một mô hình đơn giản hay không?

Ngoài ra, nghiên cứu nên sử dụng cùng một quy trình tinh chỉnh tham số cho tất cả mô hình. Bài hiện tập trung tuning Gradient Boosting sau khi mô hình này đã đạt kết quả tốt nhất, điều này có thể khiến phép so sánh chưa hoàn toàn công bằng. 

### 6. Sử dụng cross-validation

Kết quả của một lần chia train/test có thể phụ thuộc vào cách chia ngẫu nhiên.

Nghiên cứu nên sử dụng:

* k-fold cross-validation;
* stratified cross-validation;
* hoặc time-series cross-validation nếu dữ liệu có yếu tố thời gian.

Sau đó báo cáo:

* kết quả trung bình;
* độ lệch chuẩn;
* khoảng tin cậy.

Ví dụ:

> ROC-AUC = 0,862 ± 0,012

Con số này đáng tin cậy hơn việc chỉ báo cáo kết quả từ một lần chạy.

### 7. Đánh giá mất cân bằng dữ liệu kỹ hơn

Tỷ lệ churn trong dữ liệu khoảng 35,59%, nên chưa phải mất cân bằng cực mạnh, nhưng vẫn cần xem xét. 

Có thể thử:

* class weight;
* under-sampling;
* over-sampling;
* SMOTE;
* điều chỉnh ngưỡng dự đoán.

Quan trọng hơn, không nên mặc định sử dụng ngưỡng 0,5. Ngân hàng có thể chọn ngưỡng dựa trên chi phí kinh doanh.

Ví dụ:

* ngưỡng thấp giúp tìm được nhiều churner hơn nhưng cảnh báo sai nhiều hơn;
* ngưỡng cao giảm cảnh báo sai nhưng bỏ sót thêm khách hàng.

### 8. Bổ sung PR-AUC và calibration

ROC-AUC hữu ích, nhưng chưa đủ.

Có thể bổ sung:

#### 8.1. PR-AUC

Đánh giá tốt hơn khả năng nhận diện lớp churn, đặc biệt khi hai lớp không cân bằng.

#### 8.2. Calibration

Kiểm tra xác suất dự đoán có đáng tin cậy không.

Ví dụ, trong 100 khách hàng được dự báo có nguy cơ churn 80%, lý tưởng là khoảng 80 người thực sự churn.

Điều này rất quan trọng nếu ngân hàng dùng xác suất để ưu tiên ngân sách chăm sóc.

### 9. Phân tích theo chi phí kinh doanh

Không phải mọi lỗi dự đoán đều có hậu quả như nhau.

* **False negative:** bỏ sót khách hàng thực sự rời bỏ.
* **False positive:** tốn chi phí chăm sóc khách hàng vốn không định rời bỏ.

Nghiên cứu nên xây dựng hàm chi phí, ví dụ:

$$
\text{Lợi ích ròng}
= \text{Giá trị khách hàng được giữ lại}
- \text{Chi phí can thiệp}
- \text{Chi phí cảnh báo sai}
$$

Sau đó chọn mô hình và ngưỡng dự đoán tạo ra lợi ích kinh doanh lớn nhất, thay vì chỉ chọn Accuracy hoặc ROC-AUC cao nhất.

### 10. Bổ sung dữ liệu hành vi theo thời gian

Bài chủ yếu sử dụng các biến tổng hợp như:

* tổng số giao dịch;
* số giao dịch trung bình;
* số loại hoạt động;
* số dư trung bình, lớn nhất và nhỏ nhất. 

Có thể tạo thêm các biến thể hiện xu hướng:

* số giao dịch giảm bao nhiêu trong ba tháng gần nhất;
* số ngày kể từ lần đăng nhập cuối;
* số ngày kể từ giao dịch cuối;
* tần suất đăng nhập;
* tỷ lệ giao dịch thất bại;
* số lần gặp lỗi;
* mức giảm số dư;
* thay đổi số lượng chức năng sử dụng;
* tần suất liên hệ tổng đài;
* khiếu nại gần đây;
* phản hồi về ứng dụng.

Trong bài toán churn, sự **thay đổi hành vi** thường có ý nghĩa hơn tổng giá trị tích lũy.

Ví dụ, khách hàng giảm từ 20 xuống 2 giao dịch mỗi tháng có thể đáng chú ý hơn khách hàng duy trì ổn định 2 giao dịch mỗi tháng.

### 11. Tăng khả năng giải thích mô hình

Bài có sử dụng feature importance và cây quyết định để tạo quy tắc, đây là điểm tốt.  

Tuy nhiên, có thể cải thiện bằng:

* SHAP;
* permutation importance;
* partial dependence plots;
* giải thích cho từng khách hàng.

Ví dụ, thay vì chỉ nói khách hàng A có nguy cơ churn 82%, hệ thống có thể giải thích:

> Nguy cơ cao chủ yếu vì số giao dịch giảm 70%, không đăng nhập 45 ngày và chỉ còn sử dụng một chức năng.

Giải thích cá nhân hóa như vậy hữu ích hơn cho nhân viên chăm sóc khách hàng.

### 12. Đánh giá tính công bằng

Nghiên cứu nên kiểm tra mô hình có hoạt động khác nhau giữa các nhóm hay không, chẳng hạn:

* nam và nữ;
* nhóm tuổi;
* khách hàng mới và lâu năm;
* khu vực địa lý;
* nhóm thu nhập hoặc giá trị tài khoản.

Nếu mô hình bỏ sót churner nhiều hơn ở một nhóm nhất định, ngân hàng cần điều chỉnh trước khi triển khai.

### 13. Kiểm tra độ ổn định theo thời gian

Hành vi mobile banking có thể thay đổi do:

* ứng dụng cập nhật;
* chính sách phí thay đổi;
* chiến dịch marketing;
* xuất hiện ngân hàng số mới;
* thay đổi kinh tế;
* thay đổi hành vi sau dịch.

Do đó, cần theo dõi:

* data drift;
* performance drift;
* tỷ lệ churn theo thời gian;
* thay đổi mức độ quan trọng của đặc trưng.

Mô hình nên được đánh giá thường xuyên, không nên mặc định rằng “càng học lâu thì càng chính xác”. Dữ liệu mới có thể thay đổi quy luật cũ, nên tái huấn luyện phải đi kèm kiểm định rõ ràng.

### 14. Thử nghiệm can thiệp thực tế

Dự đoán đúng chưa chắc giữ được khách hàng.

Bước tiếp theo nên là A/B testing:

* Nhóm A: khách hàng nguy cơ cao được chăm sóc đặc biệt.
* Nhóm B: khách hàng nguy cơ cao không nhận can thiệp hoặc nhận cách chăm sóc hiện tại.

Sau đó so sánh:

* tỷ lệ churn;
* tỷ lệ phản hồi;
* chi phí giữ chân;
* doanh thu giữ lại;
* lợi nhuận ròng.

Thử nghiệm này cho biết mô hình có thực sự tạo ra giá trị hay chỉ dự đoán tốt trên dữ liệu.

### 15. Sửa các vấn đề trình bày và tính nhất quán

Bài có một số lỗi cần chỉnh:

* phần giải thích TP, FP, TN và FN bị mô tả sai;
* một số giá trị ROC-AUC không nhất quán giữa hình, bảng và phần văn bản;
* có chỗ nói ba mô hình nhưng lại đề cập bốn mô hình;
* một số quy tắc cây quyết định khó hiểu hoặc lặp điều kiện;
* cách diễn giải “ROC gần góc trái trên nghĩa là mô hình hoạt động hoàn hảo” là quá mạnh.

Các lỗi này không nhất thiết làm thay đổi kết luận chính, nhưng làm giảm độ tin cậy và khả năng tái lập nghiên cứu.

### 16. Các hướng cải thiện cần ưu tiên

Nếu phát triển thành một nghiên cứu mới, nên ưu tiên ba cải tiến:

1. **Xây dựng nhãn churn theo cửa sổ thời gian rõ ràng và ngăn rò rỉ dữ liệu.**
2. **Huấn luyện trên dữ liệu quá khứ, kiểm tra trên giai đoạn tương lai và trên ngân hàng khác.**
3. **Đánh giá theo chi phí giữ chân và thử nghiệm can thiệp thực tế, thay vì chỉ dựa vào Accuracy và ROC-AUC.**

Có thể viết thành hướng nghiên cứu tiếp theo như sau:

> Future research should adopt a time-aware churn definition and construct predictor variables using only information available before the prediction date. The models should be evaluated through chronological and external validation to examine their robustness across different periods and banking institutions. In addition, future studies should incorporate dynamic customer-behavior features, model calibration, cost-sensitive evaluation, and explainable AI techniques. Finally, controlled retention experiments are required to determine whether model-based interventions can effectively reduce customer churn and generate measurable business value.

