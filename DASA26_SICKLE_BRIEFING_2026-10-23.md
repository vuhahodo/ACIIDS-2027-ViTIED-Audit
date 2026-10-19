---
title: DASA26_SICKLE_BRIEFING_2026-10-23
type: note
permalink: rivf-engagement-benchmark/dasa26-sickle-briefing-2026-10-23
---

# Báo cáo chuẩn bị trao đổi với thầy — DASA’26 và khả năng dùng SICKLE

**Ngày dự kiến báo cáo:** Thứ Sáu, 23/10/2026  
**Bài:** *Evaluating Deep Sequential Models and Temporal Priors for Satellite-Based Agricultural Decision Aid Systems* (DASA’26, accepted with major revisions)  
**Mục tiêu tài liệu:** làm rõ vấn đề nhãn, giá trị thực tế của SICKLE, kế hoạch sửa bài và các phân tích khả thi trước khi nộp bản sửa.

## 1. Kết luận điều hành

Bài hiện tại có một kết quả benchmark có giá trị: trong dữ liệu BreizhCrops, Standard Transformer đạt macro-F1 khoảng **0.906**, cao hơn CBA-PhenoNet khoảng **0.899**; các biến thể lịch mùa vụ không cho thấy cải thiện đã được phân giải thống kê sau hiệu chỉnh nhiều phép thử. Tuy nhiên, nhãn bốn giai đoạn của bài được tạo từ đường NDVI đã làm trơn và quy tắc giải mã, không phải quan sát độc lập tại đồng ruộng. Vì vậy, kết quả hiện chứng minh mô hình tái tạo tốt một quy trình tạo nhãn phenology, chứ chưa chứng minh mô hình phát hiện đúng giai đoạn sinh trưởng nông học.

SICKLE có thể cải thiện phần này bằng một **kiểm chứng tiêu chuẩn ngoài (external criterion check)**: dự đoán ngày gieo, cấy, thu hoạch được khảo sát từ chuỗi vệ tinh rồi so với nhãn sự kiện. Nhưng SICKLE không có nhãn segmentation bốn lớp giống bài hiện tại; hơn nữa ngày mùa vụ được nông hộ hồi tưởng trong khảo sát 2021–2022, và tác giả tự gọi nhãn là tín hiệu yếu/nhiễu. Do đó không nên tuyên bố SICKLE là ground truth hoàn hảo, cũng không nên gộp thẳng hai bộ dữ liệu thành một benchmark.

**Hướng nâng cấp đề xuất:** giữ bài DASA như benchmark tái tạo nhãn đường cong, nhưng đổi cách diễn giải thành *model benchmarking under algorithmically derived labels*; nếu quyền truy cập, schema và thời gian cho phép, thêm một phân tích độc lập, nhỏ, có giới hạn trên subset SICKLE để hỏi liệu các sự kiện mùa vụ dự báo từ ảnh có phù hợp với ngày khảo sát hay không. Đây là hướng xử lý trực tiếp reviewer 2 mà không phủ nhận giá trị của benchmark hiện tại.

## 2. Bài hiện ở đâu và cần thay đổi điều gì

### Những gì kết quả hiện tại nói được

- Dữ liệu chính là BreizhCrops, 2.655 season sau lọc chất lượng, 73 mốc thời gian cách nhau 5 ngày; chia theo thửa ruộng, test có 399 season.
- Bốn lớp (fallow, vegetative, reproductive, senescence) được tạo bằng cách làm trơn NDVI và quy tắc dựa trên SOS/POS/EOS. Đây là **nhãn thuật toán/pseudo-label**, không phải đo đạc độc lập ngoài thực địa.
- Với benchmark nhãn đó, Standard Transformer có macro-F1 `0.9060 ± 0.0089`; CBA-PhenoNet `0.8992 ± 0.0187`; Bi-LSTM `0.8357 ± 0.0082`. Cần diễn giải các độ lệch chuẩn là biến thiên theo seed huấn luyện trên một test split cố định, không phải CI cho tổng thể các thửa ruộng.
- Ablation calendar-prior chưa tìm thấy cải thiện có ý nghĩa sau Holm. Cách viết đúng là “không phân giải được lợi ích”, không phải “đã chứng minh các prior không có tác dụng”.
- Một số mốc EOS chỉ đánh giá được khi quy tắc tạo nhãn cho phép xác định; cần nêu denominator/eligibility cho từng milestone, tránh để người đọc hiểu metric tính trên toàn bộ test set.

### Những gì không nên tuyên bố

- Không gọi kết quả là xác nhận độ chính xác nông học, hỗ trợ quyết định nông nghiệp đã được kiểm chứng, hay thay thế quan sát thực địa.
- Không gọi các biến thể phức tạp là tốt hơn Transformer chuẩn; con số hiện tại cho kết quả ngược lại.
- Không xem 10 seed là 10 mẫu test độc lập. Seed phản ánh độ nhạy với khởi tạo/huấn luyện; bất định do lấy mẫu thửa ruộng cần được ước lượng riêng.

### Hướng đóng góp rõ hơn

1. Định lượng khoảng cách giữa baseline tabular/cục bộ và mô hình chuỗi trong điều kiện causal so với retrospective.
2. Cho thấy kiến trúc Transformer chuẩn đạt kết quả cao nhất trong số mô hình đã thử; các calendar-gated prior phức tạp không có lợi ích tăng thêm đã được phân giải.
3. Đưa ra audit về giới hạn của benchmark khi nhãn phenology được suy ra từ đường cong vệ tinh, đồng thời xác định một quy trình kiểm chứng sự kiện bằng nhãn khảo sát SICKLE nếu dữ liệu khả dụng.

Điểm mới nên là **đánh giá có điều kiện theo nguồn nhãn và ngân sách thông tin**, không phải tuyên bố một kiến trúc mới giải quyết xong phenology thực địa.

## 3. SICKLE giúp được gì — và không giúp được gì

SICKLE là bộ chuỗi ảnh Landsat-8, Sentinel-1, Sentinel-2 tại vùng Cauvery Delta, Tamil Nadu, Ấn Độ; dữ liệu ảnh từ 01/2018 đến 03/2021. Bộ dữ liệu có 2.370 mẫu mùa vụ thuộc 388 thửa và 21 loại cây trồng. Tuy nhiên, chỉ **351 mẫu lúa từ 145 thửa** có đủ các nhãn tham số mùa vụ như variety, growing season và yield; ngày sowing/transplanting/harvesting gắn với phần dữ liệu paddy có khảo sát. Khảo sát được tiến hành 06/2021–02/2022 và phụ thuộc vào khả năng nông hộ nhớ lại các vụ trước. Tác giả SICKLE cảnh báo nhãn khảo sát là noisy/weak signals và nói coi chúng là ground truth tuyệt đối là không hợp lý.

| Câu hỏi | SICKLE có hỗ trợ? | Diễn giải phù hợp |
|---|---|---|
| Nhãn segmentation bốn lớp từ NDVI của bài có đúng không? | Không trực tiếp | SICKLE không cung cấp cùng schema 4 lớp theo từng mốc 5 ngày. |
| Mốc sự kiện mùa vụ từ vệ tinh có gần ngày nông hộ báo cáo không? | Có thể, trên subset có event dates | Đánh giá sai số ngày sowing/transplanting/harvesting; gọi nhãn là field-survey reference/weak label. |
| Kết quả có lặp lại ngoài Pháp không? | Có thể một phần | Đây là replication theo vùng/cây/sensor khác, nhưng domain shift lớn; không gộp metric thành một con số chung. |
| Có thể kiểm tra trực tiếp mô hình BreizhCrops trên ảnh SICKLE? | Chưa xác minh và không nên giả định | Cần kiểm tra quyền tải, file cấu trúc, band, preprocessing và model input tương thích; nhiều khả năng phải huấn luyện/evaluate lại riêng. |

SICKLE có ưu thế là đi từ pseudo-label sang nhãn sự kiện thu thập bằng khảo sát, nhưng có giới hạn về cỡ mẫu, recall bias, crop (chủ yếu lúa), địa lý, lịch canh tác và hệ cảm biến. Do đó phù hợp hơn với **external criterion analysis** có tuyên bố giới hạn, không phải xác nhận tổng quát về mọi mùa vụ.

## 4. Phân tích SICKLE khả thi nếu được truy cập

### Câu hỏi và estimand

**Câu hỏi chính:** từ chuỗi vệ tinh quan sát trong mùa, mô hình ước lượng các ngày sowing/transplanting/harvesting gần ngày nông hộ báo cáo đến mức nào, và thứ hạng các mô hình (Transformer, Bi-LSTM, CNN, baseline tabular) có tương tự benchmark pseudo-label không?

Đây khác câu hỏi “mô hình có tái tạo được bốn lớp do thuật toán gán không”. Không nên tạo bốn lớp bằng cách biến ngày khảo sát thành dense labels trừ khi có quy tắc nông học độc lập, được xác định trước và có cơ sở.

### Giao thức tối thiểu

1. Xin/nhận dataset và tài liệu bổ sung; xác định mẫu nào có ba ngày sự kiện, đơn vị ngày (calendar date hay offset), cách mã hóa năm/mùa, sensor, missingness và license/điều kiện sử dụng.
2. Chỉ dùng subset paddy có nhãn ngày tương ứng. Báo cáo số mẫu và số **plot_id độc lập**, số mùa mỗi plot, phân bố theo năm/district/season; không dùng 2.370 làm mẫu số cho task event-date nếu chỉ 351 có nhãn.
3. Chia train/validation/test theo `plot_id`, giữ tất cả mùa của cùng plot trong cùng fold. Nếu đủ dữ liệu, chọn split theo thời gian/năm như sensitivity analysis; tuyệt đối tránh một plot xuất hiện ở train và test.
4. Ban đầu dùng một sensor (ưu tiên Sentinel-2 để gần NDVI/BreizhCrops), rồi chỉ thử fusion khi pipeline đầu đã chạy và số mẫu đủ. Đưa lịch quan sát thiếu/mây và cách xử lý vào báo cáo.
5. Dự đoán offset ngày trong cửa sổ mùa vụ bằng regression; báo cáo MAE/RMSE theo ngày, median absolute error và tỷ lệ dự đoán trong ngưỡng ±7/±15 ngày. So với baseline regional-season date và baseline NDVI rule nếu có thể tái tạo.
6. Phân biệt retrospective (toàn mùa) với causal/online (chỉ ảnh trước ngày dự đoán); không dùng ảnh tương lai trong tuyên bố dự báo sớm.
7. Báo cáo CI bootstrap theo plot, ghép cặp giữa các mô hình; seed lặp là biến thiên huấn luyện riêng. Với 145 plot trước khi lọc missingness, phân tích đa mô hình lớn dễ thiếu lực; ưu tiên ít mô hình, một target chính, protocol rõ.
8. Nếu ngày khảo sát chỉ nhớ gần đúng hoặc được thu thập nhiều tháng/năm sau vụ, kiểm tra độ nhạy với ±k ngày label noise, hoặc trình bày MAE như sai khác với báo cáo nông hộ, không phải sai số so với ngày thực tuyệt đối.

### Điều kiện dừng / go-no-go

Không bắt đầu sửa code lớn cho đến khi xác nhận: (a) Drive cho phép tải và điều kiện sử dụng; (b) có ngày sự kiện đầy đủ và file nối được với chuỗi ảnh; (c) số plot độc lập sau lọc còn đủ; (d) deadline major revision cho phép chạy/viết lại. Nếu không đạt, vẫn dùng SICKLE trong phần Related Work/Limitations/Future Work và hoàn thiện bản sửa hiện tại bằng phát biểu chính xác về pseudo-label.

## 5. Phương pháp từ bài RIVF có thể chuyển sang

Các thực hành sau giúp bài chặt hơn; không có nghĩa phải sao chép toàn bộ các bài test RIVF sang dataset nhỏ hơn.

- **Claim–evidence matrix:** với mỗi câu đóng góp, ghi rõ bảng/hình/artifact chứng minh và giới hạn của chứng cứ.
- **Định nghĩa estimand trước khi phân tích:** phân biệt segmentation pseudo-label, event-date agreement, causal/retrospective, và performance trung bình theo pixel/season/plot.
- **Group split đúng đơn vị:** chia theo `plot_id`; kiểm tra overlap bằng assertion và báo cáo số plot, không chỉ số season/pixel.
- **Ngăn rò rỉ:** mọi chuẩn hóa, imputation, SVD/feature selection và threshold tuning fit trong train fold; không dùng test để chọn mô hình hay cửa sổ mùa.
- **Suy luận ghép cặp phù hợp:** so sánh cùng plot/test cases giữa mô hình; bootstrap theo plot để phản ánh phụ thuộc nhiều season trong cùng thửa; hiệu chỉnh multiple comparisons cho family đã định nghĩa.
- **Tách nguồn bất định:** seed/model randomness khác sampling uncertainty của plot; báo cáo riêng thay vì dùng SD giữa seed như CI tổng quát.
- **Kỷ luật nhãn:** gọi nhãn NDVI-derived là algorithmic/pseudo-label; gọi SICKLE là farmer-survey reference/weak label; không đổi tên thành ground truth để làm kết quả nghe mạnh hơn.
- **Audit tái lập:** lưu code commit, config, seed, split IDs, model checkpoint selection rule, preprocessing, metric denominator và log; kiểm tra lỗi checkpoint reuse, shape/dropout, padding/masking, ranh giới mùa và event eligibility.
- **Báo cáo cân bằng:** macro-F1 đi cùng per-class precision/recall/support và confusion matrix; milestone dates đi cùng MAE ngày và phân bố lỗi. Nêu rõ Figure 5 đang cho thấy điều gì và vì sao có ý nghĩa.
- **Hạn chế và phạm vi ứng dụng:** nhấn mạnh thiếu xác nhận thực địa trong BreizhCrops, lệ thuộc vào thuật toán gán nhãn, domain geography/crop shift, retrospective ceiling và dữ liệu/nhãn nhiễu.

## 6. Phản hồi reviewer và việc sửa bản thảo

| Ý kiến reviewer | Phản hồi dự kiến |
|---|---|
| Abstract, limitations, conclusion cần sửa | Viết abstract theo câu hỏi–protocol–kết quả chính–giới hạn nhãn; thêm limitations rõ; kết luận không nói hệ thống đã được xác nhận ngoài đồng ruộng. |
| Figure 5 cần thảo luận | Bổ sung phân tích per-class/support, các nhầm lẫn chính và hệ quả do mất cân bằng; liên hệ với mục tiêu segmentation thay vì chỉ mô tả màu/ô. |
| Mô hình đánh giá quy trình tạo curve labels hơn là quan sát agronomy | Thừa nhận ngay ở abstract/method/discussion; đổi “ground-truth phenology” thành “curve-derived reference labels”; SICKLE event-date analysis nếu kịp và truy cập được. |
| CBA-PhenoNet không vượt Standard Transformer | Không quảng bá CBA là mô hình tốt nhất; kết luận ưu tiên baseline Transformer chuẩn vì đơn giản hơn và đạt điểm cao hơn trong benchmark này. |
| Related work mới | Thêm tài liệu gần với satellite phenology, temporal sequence modeling, event-date prediction và SICKLE; không chèn các đề xuất reviewer về IoT compression, flood mapping, Bahrain policy hay supply chain nếu không hỗ trợ lập luận trực tiếp. |

Kiểm tra nộp cuối: đúng IEEE two-column/template và page limit của DASA; không header/footer/page number nếu quy định; spell/grammar; tất cả references được trích và vice versa; captions/placement; tỷ lệ tài liệu 10 năm gần nhất; self-citations; acknowledgment chỉ nêu hỗ trợ có thật; plagiarism; author registration/copyright deadline. Không tự tạo ethics, dữ liệu, quyền sử dụng hay tuyên bố ẩn danh khi chưa có xác nhận.

## 7. Lịch làm việc đến thứ Sáu 23/10

**Thứ Hai 19/10:** báo cáo bản đồ vấn đề/đề xuất với thầy; hỏi deadline chính xác của major revision, trạng thái copyright/EDAS và quyền tải SICKLE. Thông tin công khai của nhóm SICKLE hướng người dùng điền form để xin dataset; chưa xác minh được thư mục Drive mà tác giả gửi có mở trực tiếp cho nhóm hay không.

**Thứ Ba 20/10:** mở tài liệu bổ sung SICKLE, kiểm tra schema và access; dựng bảng label availability theo plot/season, chưa huấn luyện mô hình.

**Thứ Tư 21/10:** go/no-go. Nếu dữ liệu dùng được: khóa split theo plot, chọn một event target và baseline, xác định retrospective vs causal. Nếu không: cập nhật abstract, limitations, conclusion và Figure 5 cho bản BreizhCrops.

**Thứ Năm 22/10:** chạy phân tích tối thiểu đã khóa; bootstrap theo plot và lưu artifact/config. Không mở rộng sang nhiều kiến trúc nếu thời gian/cỡ mẫu không hỗ trợ.

**Thứ Sáu 23/10:** trình bày kết quả, giới hạn, thay đổi bản thảo và câu hỏi cần quyết định; thống nhất hướng nộp revised manuscript.

**Ưu tiên theo tính khả thi:** (1) sửa cách gọi nhãn và claim; (2) sửa abstract/limitations/conclusion/Figure 5; (3) audit split, metric denominator, uncertainty; (4) xác minh SICKLE access và event labels; (5) chỉ chạy external analysis nếu đủ dữ liệu và thời gian.

## 8. Các câu hỏi cần thầy/tác giả xác nhận

1. Deadline chính xác cho revised manuscript là ngày nào? Thông báo nói 10 ngày cho copyright form, chưa xác định rõ mốc bản sửa trong phần được cung cấp.
2. Có thể tải và sử dụng SICKLE theo điều kiện dataset form/license không? Ai trong nhóm sẽ làm đầu mối xin quyền?
3. Nhóm có chấp nhận thu hẹp trọng tâm bài thành benchmark pseudo-label + một kiểm chứng external event-date giới hạn, hay chỉ làm benchmark và để external validation thành future work?
4. Có tài liệu/trao đổi với nhóm nông học hoặc metadata gốc của BreizhCrops giúp giải thích quy tắc SOS/POS/EOS và mức độ độc lập của nhãn không?
5. Cần xác nhận dữ liệu, ethics, acknowledgements, author order/registration và DASA final submission requirements trước các tuyên bố tương ứng.

## Nguồn đã kiểm tra

- SICKLE official repository and README: https://github.com/Depanshu-Sani/SICKLE — quy mô, sensors, task labels, survey window, subset 351 paddy samples, access instructions.
- Official SICKLE dataset access form: https://docs.google.com/forms/d/e/1FAIpQLSdq7Dcj5FF1VmlKozrQ7XNoq006iVKrUIMTK2jReBJDuO1N2g/viewform — request is required per repository; no form was submitted.
- SICKLE paper (WACV 2024), arXiv HTML: https://arxiv.org/html/2312.00069 — survey recall caveat, weak/noisy annotation warning, labels, temporal setup, plot-level split rationale, phenology regression task.
- SICKLE arXiv record: https://arxiv.org/abs/2312.00069.
- SICKLE project page: https://sites.google.com/iiitd.ac.in/sickle/.
- DASA’26 internal submitted paper: `DASA26_Submitted_Paper_INTERNAL_REFERENCE.pdf` in the project root; decision and review text supplied by the author in the conversation.
