---
permalink: rivf-engagement-benchmark/paper-upgrade/aciids-execution-plan
title: ACIIDS_EXECUTION_PLAN
type: note
---

# Kế hoạch củng cố bài ACIIDS — hướng dẫn thực thi cho AI

Ngày lập: 2026-10-28. Trạng thái: kế hoạch đã được tác giả đồng ý về định hướng; các thí nghiệm bên dưới chưa được thực hiện trong lượt tạo tài liệu này.

## 1. Nhiệm vụ và tiêu chí thành công

Bạn là AI tiếp nhận công việc tại `D:\HocTap\NCKH_2026\RIVF`. Hãy đọc `AGENTS.md`, kiểm tra trạng thái thực tế của workspace và thực hiện kế hoạch này khi được người dùng giao tiếp tục.

Mục tiêu là tăng tính đúng đắn, khả năng kiểm chứng và sức thuyết phục của bài ACIIDS về kiểm toán xếp hạng mức tiếp cận TikTok. Không cam kết accept, không tối ưu lựa chọn phân tích để đạt ý nghĩa thống kê, không tạo kết quả hoặc diễn giải tích cực khi bằng chứng không hỗ trợ.

Định hướng đã thống nhất:

- Giữ bài kiểm toán độ tin cậy của benchmark, ưu tiên Track 02 — Trustworthy and Responsible AI, ở khía cạnh sai lệch đánh giá và độ vững.
- Dùng toàn bộ 9.114 bài của 384 người sáng tạo trong hai CSV công khai ViTIED cho benchmark chính. Không quay lại tập con được chọn theo thành công của chú giải AI.
- Không dùng 14 đặc trưng hook AI. Không mở rộng sang Transformer, GNN, causal AI, digital twins hoặc hệ gợi ý hook trong đợt này.
- Ưu tiên: kiểm chứng dữ liệu → thống nhất suy luận thống kê → xác minh thời lượng media → kiểm tra độ bền có chọn lọc → viết lại bài.
- Cập nhật **toàn văn Word tiếng Việt để cô đọc trước**, sau đó mới chốt bản tiếng Anh theo góp ý của tác giả/giảng viên.

Thành công nghĩa là: mỗi phát biểu chính truy được về kết quả đã kiểm tra; ước lượng điểm và khoảng tin cậy cùng đại lượng đích; giả định xử lý dữ liệu được công khai; kết quả âm hoặc chưa rõ vẫn được giữ; bản thảo và gói tái lập nhất quán.

## 2. Nguồn và trạng thái xuất phát

### Nguồn ưu tiên

1. Dữ liệu gốc, mã thực thi, cấu hình, dự đoán đã lưu và nhật ký kiểm chứng.
2. Bản thảo thực sự khớp với PDF nộp hiện tại.
3. Báo cáo kiểm chứng nội bộ có bằng chứng truy nguyên.
4. Hai tài liệu nhận xét của nhóm là đầu vào để kiểm tra, không phải sự thật mặc định.

### Đường dẫn cần đọc

- `paper_upgrade/aciids_lncs_draft/submission_v10.tex`: nguồn khớp PDF trong phiên kiểm tra gần nhất.
- `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`: PDF hiện tại khi lập kế hoạch, 15 trang.
- `paper_upgrade/ACIIDS_BAI_BAO_TIENG_VIET.docx`: toàn văn tiếng Việt đã tạo từ V10.
- `paper_upgrade/artifacts/aciids_vietnamese/`: nguồn dịch, script tạo Word và biên bản kiểm tra.
- `paper_upgrade/artifacts/vitied_public_source/training_data.csv`.
- `paper_upgrade/artifacts/vitied_public_source/streaming_data.csv`.
- `paper_upgrade/artifacts/standard_ab_v2/`: benchmark, dự đoán, embedding và kiểm chứng gốc.
- `paper_upgrade/artifacts/inference_audit/contrast_estimands.csv`.
- `paper_upgrade/artifacts/recording_audit_final/`.
- `paper_upgrade/artifacts/text_recording_controls/`.
- `paper_upgrade/artifacts/media_matched/s0_manifest.csv`, `s0_join_audit.csv`, `s0_cohort.json`, `SPEC_V3.md`.
- `paper_upgrade/artifacts/team_data_review/`: đối chiếu nguồn gốc dữ liệu và các kiểm tra độc lập.
- `D:\Change_C_to_D\Downloads\deep_peer_review.md`.
- `D:\Change_C_to_D\Downloads\30CachDongGop.docx`.

**Cảnh báo phiên bản:** `submission_lncs.tex` và script build mặc định từng trỏ vào bản cũ hơn V10. Không mặc định tên file này là bản mới nhất. Trước khi sửa, đối chiếu tiêu đề, nội dung, thời gian sửa và hash giữa nguồn và PDF. Nếu workspace có bản mới hơn, kiểm tra rồi ghi rõ baseline mới.

`D:\DataGoc` không tồn tại trong phiên kiểm tra trước. Chưa xác nhận vị trí đầy đủ của media hoặc tính đúng của số liệu media nêu trong phản biện. Không coi đường dẫn thiếu là bằng chứng rằng nhóm không có media ở nơi khác.

## 3. Những nhận xét đã được phân loại sơ bộ

| Nhận xét | Trạng thái và hành động |
|---|---|
| Bản 15 trang vượt giới hạn ACIIDS | Không đúng với CFP 2027 đã kiểm tra: full paper thông thường 12–15 trang gồm tài liệu tham khảo. Kiểm tra lại hướng dẫn trước nộp. |
| Hội nghị bắt buộc kiến trúc/thuật toán mới | Không có yêu cầu như vậy trong scope đã kiểm tra. Bài kiểm toán vẫn cần đóng góp khoa học rõ và bằng chứng đủ mạnh. |
| Tác giả J. M. Chen ở tài liệu [20] là bịa | Sai: Springer liệt kê Jacob M. Chen. Cập nhật bản tạp chí và thứ tự tác giả theo nguồn chính thức. |
| Gộp dự đoán qua split có thể gây khác biệt với trung bình từng split | Vấn đề có thật, ưu tiên Task 2. Không suy ra mọi lợi ích E5 đều giả. |
| Chuỗi Share chắc chắn nghĩa là 0 | Chưa xác minh. Cần bằng chứng scraper/DOM hoặc kiểm tra độ nhạy, không tự sửa toàn bộ thành 0. |
| Dùng UTC là lỗi | UTC hợp lệ. Cần kiểm tra tính nhất quán và cách diễn giải giờ địa phương. |
| E5 thấp hơn chứng minh overfitting | Chưa đủ bằng chứng cơ chế. Chỉ báo cáo so sánh và kiểm chứng phù hợp. |
| GroupShuffleSplit bỏ sót một số creator làm benchmark vô hiệu | Không tự động vô hiệu; cần mô tả độ bao phủ và thêm kiểm tra GroupKFold. |
| 3.621 video có thời lượng trung bình 55,7 giây; độ khớp 100% | Chưa được xác minh. Không đưa vào paper nếu chưa đo lại trên media đối sánh. Tương quan 0,9997 không đồng nghĩa khớp chính xác 100%. |
| Bổ sung các kỹ thuật trong 30CachDongGop sẽ bảo đảm accept | Không có căn cứ. Những mức tăng hiệu năng và bảo đảm nhân quả/quyền riêng tư trong tài liệu cần bằng chứng riêng. |

Nguồn chính thức đã kiểm tra:

- https://easychair.org/cfp/ACIIDS2027
- https://aciids.pwr.edu.pl/2027/scope.html
- https://link.springer.com/article/10.1007/s00362-024-01550-4

## 4. Quy tắc làm việc và lưu kết quả

- Giữ nguyên dữ liệu nguồn và các kết quả benchmark đã đóng băng; phân tích sửa đổi phải nằm trong thư mục mới.
- Không ghi đè thay đổi của người khác. Ghi `git status`, hash nguồn, cấu hình và thời gian bắt đầu.
- Tuân thủ AGENTS.md: dùng GitNexus để khám phá mã; chạy impact trước khi chỉnh hàm/lớp/phương thức, báo phạm vi ảnh hưởng; chạy detect_changes trước commit. Không tự commit hoặc gửi bài.
- Không gửi tin nhắn cho nhóm, email, upload hoặc submit bài khi chưa có chỉ dẫn tương ứng của người dùng.
- Không tự triển khai sub-agent; chỉ làm khi người dùng hoặc chỉ dẫn áp dụng yêu cầu.
- Tiền xử lý có học tham số phải chỉ dùng train: imputation, cap, TF–IDF, SVD/PCA, tuning. Không dùng test label để chọn cấu hình.
- Chốt trước contrast, metric, phạm vi dữ liệu, bootstrap, multiplicity và quy tắc xử lý giá trị không xác định; ghi thay đổi bằng amendment có lý do.
- Các phân tích mới là sửa đổi/hậu nghiệm trên cùng corpus, không phải xác nhận độc lập. Không đổi tên chúng thành tiền đăng ký.
- Sinh số liệu, bảng và hình từ output máy đọc được. Không sửa số bằng tay trong manuscript.
- Không bỏ kết quả vì CI chứa 0, không chọn seed hoặc cách tính vì cho kết quả đẹp.

Thư mục làm việc đề xuất: `paper_upgrade/artifacts/aciids_acceptance_revision/`.

Tạo các file quản lý ngay khi bắt đầu:

- `STATUS.md`: task, trạng thái, kết quả, việc tiếp theo, vướng mắc.
- `SPEC.md`: kế hoạch phân tích và điều kiện đã cố định.
- `CLAIM_LEDGER.csv`: claim, nguồn, kiểm tra, kết quả, câu chữ được phép.
- `SOURCE_MANIFEST.json`: đường dẫn, hash và vai trò của đầu vào.
- `AMENDMENTS.md`: thay đổi thiết kế sau khi bắt đầu.
- `DECISIONS.md`: lựa chọn và lý do, kể cả kết quả không thuận lợi.

## 5. Task 1 — Chốt dữ liệu và kiểm chứng phản biện

**Ước lượng:** nửa ngày. **Phụ thuộc:** không có.

### Thực hiện

1. Xác định nguồn paper thực sự khớp PDF; lưu snapshot/hash để có thể phục hồi.
2. Kiểm tra cách lấy ID từ URL và cột ID, trùng bài, số snapshot, lựa chọn latest snapshot và creator mapping. Đọc ID như chuỗi; không ép qua float.
3. Đếm giá trị share thô theo cohort và snapshot: 0, chuỗi Share, thiếu thực sự, số có hậu tố. Truy nguồn parser và scraper nếu có.
4. Kiểm tra timezone của timestamp gốc, cách parse, ngày thu thập và giờ/thứ đăng. Phân biệt full publication timestamp với đặc trưng lịch giờ/thứ.
5. Kiểm tra dự đoán từng nhánh có đủ creator ID, post ID, split, nhãn và prediction; liệt kê nhánh nào thiếu dự đoán hàng và cần refit.
6. Tìm media qua manifest và các thư mục đã biết. Xác minh file tồn tại, nguồn, full video hay clip cắt, khả năng đối sánh ID. Nếu không tìm được, báo đường dẫn đã kiểm tra và yêu cầu tác giả cung cấp vị trí; tiếp tục task độc lập.
7. Tìm metadata/cache E5. Chỉ phục hồi revision khi có bằng chứng gắn với lần tạo embedding, không lấy commit hiện tại để giả làm revision lịch sử.

### Đầu ra

- `task1/REVIEW_TRIAGE.md`: từng F1–F6, M1–M10 và lỗi biên tập có kết luận dựa trên bằng chứng.
- `task1/data_integrity.csv`, `share_tokens.csv`, `timezone_audit.csv`, `prediction_inventory.csv`, `media_inventory.csv`.

### Điều kiện hoàn thành

Quy mô dữ liệu và lineage được tái kiểm tra; phân biệt rõ lỗi đã xác nhận với giả thuyết. Nếu ID/nhãn/split sai, sửa nguyên nhân và tái tạo đầu ra bị ảnh hưởng trước khi tiếp tục diễn giải.

## 6. Task 2 — Thống nhất ước lượng và khoảng tin cậy

**Ước lượng:** nửa đến một ngày. **Phụ thuộc:** dự đoán và split hợp lệ từ Task 1.

### Đại lượng chính đề xuất

Với S lần chia, tính Spearman trong từng tập kiểm tra trước:

`Delta_mean = mean_s[rho(y_s, pred_candidate_s) - rho(y_s, pred_baseline_s)]`.

Giữ `Delta_concat`, tính sau khi nối các lần xuất hiện kiểm tra, làm kiểm tra độ nhạy. Không gọi hai đại lượng này bằng cùng một tên “pooled”. Phân biệt xếp hạng gộp trong một split với nối các split.

### Bootstrap

1. Lấy mẫu lại creator từ hợp các creator kiểm tra; dùng cùng bội số lấy mẫu của mỗi creator trong tất cả split và mọi phương án so sánh.
2. Trong từng split, giữ tất cả bài của các creator được lấy mẫu cùng bội số tương ứng; tính lại metric của hai mô hình trên cùng mẫu.
3. Tính chênh lệch trong từng split, rồi trung bình qua các split. Không bootstrap năm giá trị seed như năm quan sát độc lập.
4. Ghi trước cách xử lý mẫu không xác định: ít dữ liệu hoặc nhãn/dự đoán hằng. Không âm thầm bỏ split làm thay đổi trọng số; báo số lần không xác định và phương án xử lý.
5. Báo ước lượng trên dữ liệu gốc, CI và trung bình bootstrap riêng. Duy trì cấu trúc điều chỉnh cho hai tương phản chính B−A và E5−B; phân tích bổ sung có nhãn riêng.
6. Các CI từ dự đoán đã lưu có điều kiện trên mô hình đã fit; không bao gồm bất định do refit. Nêu rõ giới hạn này.

### Phạm vi

- CatBoost A/B/E5 cho biến đích chính; hai tương phản chính.
- Nhánh chỉ báo đơn so với chỉ báo + thời gian để kiểm tra bất nhất nổi bật.
- Các tương phản thời lượng và recording controls cần cho kết luận paper.
- Within-creator và top-decile nếu dùng CI để kết luận trong bản sửa.

### Kiểm chứng bắt buộc

- Trọng số bootstrap bằng 1 phải tái tạo chính xác hiệu trung bình seed đã lưu, trong sai số tính toán quy định.
- So sánh một mô hình với chính nó cho delta 0.
- Hoán đổi candidate/baseline đổi dấu delta trên cùng các mẫu.
- Không tách cùng một creator thành đơn vị lấy mẫu độc lập giữa các split.

### Đầu ra và nghiệm thu

- `task2/estimand_comparison.csv`, `bootstrap_draws.*`, `verification.md`, `conclusion_changes.md`.
- Mỗi CI phải có tên đại lượng và phạm vi tương ứng; báo claim giữ nguyên, suy yếu hoặc phải rút.
- Không kết luận E5 còn được hỗ trợ chỉ từ việc ước lượng điểm +0,038 gần +0,041; phải chờ CI mới.

## 7. Task 3 — Xác minh thời lượng trực tiếp từ media

**Ước lượng:** một đến hai ngày nếu media có sẵn; chưa gồm tải lại media. **Phụ thuộc:** manifest/ID hợp lệ.

### Đo lường

- Đọc thời lượng bằng công cụ media như ffprobe; lưu phiên bản công cụ, lệnh, mã lỗi, đường dẫn và hash file.
- Xác minh file là toàn bộ video đúng bài, không phải clip 5 giây, file chuyển mã bị cắt, bản ghép hoặc file trùng sai tên.
- Không lấy trường duration trong JSON do mô hình sinh làm ground truth thay cho đo file.
- Lập bảng gồm post ID, creator ID, cohort, thời lượng CSV theo snapshot, cờ số 0 gốc, thời lượng media, loại file, chất lượng đối sánh và lý do loại.
- Báo độ bao phủ và khác biệt giữa tập đối sánh được với toàn bộ 9.114 bài. Không suy rộng tỷ lệ trên tập media sang toàn corpus.
- Với CSV có thời lượng dương: báo sai số tuyệt đối, trung vị, phân vị và tỷ lệ trong ngưỡng sai số đã định trước; tương quan chỉ là chỉ số bổ sung.

### Thực nghiệm ghép cặp

Trên cùng tập bài đối sánh và cùng creator split, so sánh bốn nhánh:

1. Thời lượng CSV + cờ số 0 gốc.
2. Thời lượng media, bỏ cờ số 0 gốc.
3. Thời lượng media + cờ số 0 gốc.
4. Bỏ cả thời lượng và cờ.

Giữ các đầu vào khác, nhãn và cấu hình như nhau giữa nhánh. Ưu tiên CatBoost A/B/E5, nhưng khóa phạm vi theo ngân sách sau kiểm tra độ bao phủ. Dùng cách suy luận Task 2. Không so sánh trực tiếp điểm trên tập con media với điểm toàn corpus rồi quy chênh lệch cho sửa thời lượng.

### Đầu ra và nghiệm thu

- `task3/media_duration_manifest.csv`, `coverage_and_selection.md`, `measurement_agreement.csv`, `arm_metrics.csv`, `paired_contrasts.csv`.
- Bảng chứng minh riêng: (a) số 0 có phải độ dài vật lý ở tập kiểm tra được; (b) giá trị thật và trạng thái ghi nhận đóng góp thế nào vào điểm mô hình.
- Không khẳng định nguyên nhân DOM/scraper nếu chưa có log hoặc bằng chứng cơ chế.
- Nếu media không đủ tin cậy, ghi rõ giới hạn và giữ Task 3 ở trạng thái không thực hiện được; không tạo số liệu thay thế.

## 8. Task 4 — Kiểm tra độ bền có chọn lọc

**Ước lượng:** một đến một ngày rưỡi, điều chỉnh sau khi biết số nhánh cần refit. Không cam kết runtime trước khi đo thử.

### 4A. Share và biến đích

- Nếu Share=0 được xác minh: sửa parser trong nhánh mới, định lượng thay đổi nhãn và refit các cấu hình chính bị ảnh hưởng.
- Nếu chưa xác minh: chạy giả định Share là thiếu và Share là 0 như độ nhạy. Giữ log lượt xem/giờ làm kiểm tra biến đích phụ đã có.
- Không âm thầm đổi biến đích chính chỉ vì kết quả phụ thuận lợi. Nếu tác giả chọn đơn giản hóa sang views/hour, ghi quyết định, tính lại toàn bộ claim liên quan và duy trì đối chiếu với đặc tả cũ.

### 4B. Múi giờ

- Dùng timestamp có timezone cho tính tuổi bài và khoảng thời gian.
- So sánh đặc trưng lịch theo UTC và Asia/Ho_Chi_Minh nếu cần refit; ghi timezone trong hình và mô tả dữ liệu.
- Phân biệt phạm vi toàn bộ snapshot với phạm vi latest snapshot. Không coi mọi khác biệt ngày là lỗi.

### 4C. Recording controls có/không tuổi bài

- Định nghĩa cùng nền controls, chỉ khác sự có mặt của log tuổi bài.
- Giữ rõ cohort, scrape day/hour và publication hour/weekday ở từng nhánh.
- So sánh phần tăng của cờ số 0 và phần tăng văn bản trên nền tương ứng bằng bootstrap ghép cặp.
- Đầu vào có tuổi bài chỉ là chẩn đoán hồi cứu. Không quảng bá thành mô hình triển khai tại thời điểm đăng.

### 4D. Độ bao phủ GroupKFold

- Kiểm tra khả năng tái sử dụng dự đoán GroupKFold hiện có; nếu thiếu thì chạy các cấu hình chính A/B/E5.
- Xác nhận mỗi creator được kiểm tra đúng một fold và không trùng train/test trong fold.
- Ưu tiên trung bình metric trong fold, theo định nghĩa đã khóa; không cho rằng GroupKFold tự giải quyết vấn đề so sánh thang dự đoán khi nối fold.
- Báo khác biệt training support/protocol; kết quả bổ trợ không phải mẫu xác nhận độc lập.

### 4E. Chỉ báo đơn và xếp hạng trong creator

- Chốt cùng tập creator/bài đủ điều kiện giữa chỉ báo đơn và A/B/E5, xử lý dự đoán hằng và ties minh bạch.
- Tính tương phản ghép cặp, số creator bị loại và độ bao phủ. Không kết luận thắng từ riêng 0,129 so với 0,106.
- Không gán nguyên nhân overfitting khi chưa có kiểm tra phù hợp.

### Đầu ra

Mỗi nhánh có đặc tả, dự đoán hoặc đường dẫn dự đoán, bảng metric, CI, chi phí chạy và kết luận được phép. Có `task4/ROBUSTNESS_SUMMARY.md` tổng hợp mức giữ vững/thay đổi/chưa rõ của từng claim.

## 9. Mốc quyết định sau khoảng hai ngày

Sau Task 1–2 và kiểm kê media của Task 3, cập nhật `DECISIONS.md`:

- Các claim chính có còn được hỗ trợ bởi CI đúng đại lượng không?
- Có đủ media đúng bài, toàn thời lượng, để tạo kiểm chứng độc lập về phép đo không?
- Có lỗi ID/nhãn/thời gian buộc tái tạo benchmark không?
- Chi phí thực tế của những refit còn lại là bao nhiêu?

Nếu cần thay đổi trọng tâm, thay biến đích chính, đưa dữ liệu mới vào benchmark chính hoặc không thể hoàn thành trước hạn, trình tác giả quyết định bằng các lựa chọn cụ thể. Trong khi chờ, tiếp tục những việc độc lập đã được giao. Không tự chọn phương án vì nó làm p-value/CI thuận lợi hơn.

## 10. Task 5 — Viết lại bài và cập nhật Word tiếng Việt

**Ước lượng:** ba phần tư đến một ngày sau khi có kết quả chính.

### Câu chuyện nghiên cứu

“Điểm xếp hạng trên dữ liệu mạng xã hội thu thập tự động phản ánh đồng thời thông tin bài đăng, khác biệt giữa người sáng tạo và trạng thái ghi nhận dữ liệu. Nghiên cứu xây dựng và kiểm chứng quy trình phân biệt các nguồn tín hiệu này.”

### Ba đóng góp phải gắn với đầu ra

1. Quy trình đánh giá tái lập: đơn vị khái quát hóa, đại lượng đánh giá, lấy mẫu bất định.
2. Kiểm toán phép đo: giá trị thời lượng và trạng thái ghi nhận; thêm xác minh media nếu hoàn thành hợp lệ.
3. Bằng chứng phân biệt xếp hạng gộp, trong creator và nhóm đầu, kèm kiểm tra độ nhạy.

Không gọi quy trình là chuẩn đã được cộng đồng công nhận. Không tạo tính mới chỉ bằng đặt tên framework. Nếu lợi ích E5 mất hỗ trợ, viết lại đóng góp theo kết quả đó.

### Biên tập

- Đưa số liệu chính đã xác minh vào abstract; tránh nhồi mọi phân tích phụ.
- Thêm sơ đồ quy trình kiểm toán, có đầu vào, kiểm tra, đối chứng và đầu ra.
- Gộp các RQ phụ hợp lý; vẫn ghi tính hậu nghiệm tại Methods, không che lịch sử thiết kế.
- Bổ sung đủ cặp điểm sau hoán vị để người đọc kiểm tra phép trừ.
- Rút các hạn chế lặp lại nhưng giữ những giới hạn ảnh hưởng kết luận.
- Sửa tài liệu tham khảo từ nguồn gốc, không làm theo cáo buộc chưa kiểm tra.
- Giữ kết luận hồi cứu; không tuyên bố nhân quả, early virality, SOTA hay validation của E5 nếu chưa có bằng chứng.

### Đầu ra

- Bản nguồn sửa đổi có phiên bản mới, không ghi đè baseline V10.
- Toàn văn tiếng Việt `.docx`, đủ bảng/hình/công thức/tài liệu tham khảo, để cô đọc và góp ý.
- `MANUSCRIPT_CHANGELOG.md` và `CLAIM_LEDGER.csv` cập nhật.
- PDF preview để kiểm tra bảng bị cắt, công thức, dấu tiếng Việt, tham chiếu và số liệu.

## 11. Task 6 — Chốt tiếng Anh và gói nộp

**Ước lượng:** nửa đến một ngày, không gồm thời gian chờ góp ý của cô.

- Trước khi có góp ý, có thể chuẩn bị bản tiếng Anh đồng bộ và kiểm tra kỹ thuật; chưa coi là bản tác giả đã chốt.
- Sau góp ý: đồng bộ nội dung hai ngôn ngữ; không để bản Word và PDF kể hai câu chuyện khác nhau.
- Xác minh quy định hội nghị hiện hành về số trang, deadline, track và ẩn danh từ website chính thức. Các thông tin này có thể thay đổi.
- Xác nhận thông tin tác giả, đạo đức/quản trị dữ liệu và mức trùng với công trình khác qua tác giả; không tự viết xác nhận thay họ.
- Kiểm tra mọi số liệu trong abstract, bảng, hình và kết luận với CSV đã sinh.
- Kiểm tra build đúng nguồn phiên bản mới; không chạy script mặc định trỏ nhầm `submission_lncs.tex` cũ.
- Gói tái lập phải phân biệt kiểm chứng dự đoán đã lưu với refit từ đầu; nêu rõ dữ liệu/cache không được kèm và giới hạn revision.
- Không gửi hoặc upload bài; bàn giao bản cụ thể để tác giả quyết định nộp.

### Đầu ra cuối

- Paper tiếng Việt `.docx` đã cập nhật.
- Nguồn tiếng Anh và PDF LNCS khớp nhau.
- Gói tái lập kèm manifest/hash và hướng dẫn.
- `FINAL_HANDOFF.md`: thay đổi, kết quả chính, kiểm tra đã chạy, giới hạn còn lại và quyết định cần tác giả xác nhận.

## 12. Thời gian và cách báo tiến độ

Ước lượng ban đầu: **4–6 ngày làm việc tập trung**, có thể xen kẽ viết/kiểm tra khi mô hình đang chạy. Đây không phải cam kết; thời gian thực phụ thuộc media, lỗi dữ liệu và tốc độ máy. Không tính tải lại hàng nghìn video hoặc thời gian chờ tác giả/giảng viên.

Sau kiểm kê, đo runtime một cấu hình đại diện rồi ước lượng tổng theo số fit; báo riêng thời gian xử lý, thời gian chờ máy và thời gian chờ thông tin. Không dùng giả định “hai seed chỉ mất 30 giây” từ phản biện làm ngân sách.

Mỗi lần bàn giao phải ghi:

1. Đã thực hiện gì và bằng chứng nằm ở đâu.
2. Claim nào được củng cố, thay đổi hoặc chưa rõ.
3. Việc tiếp theo, thời gian ước lượng cập nhật và dữ liệu còn thiếu.

## 13. Checklist hoàn tất

- [ ] Đã xác định baseline nguồn/PDF và giữ bản đóng băng.
- [ ] Đã kiểm tra ID, share, timezone, split và lineage dự đoán.
- [ ] Đã tính CI đúng đại lượng trung bình chênh lệch từng split.
- [ ] Đã kiểm tra ví dụ chỉ báo đơn và sự khác biệt khi nối split.
- [ ] Đã hoàn thành xác minh media hoặc ghi rõ lý do không thể thực hiện.
- [ ] Đã chạy các độ nhạy cần thiết, không chọn lọc kết quả thuận lợi.
- [ ] Đã phân biệt phân tích chính, hậu nghiệm và các họ điều chỉnh.
- [ ] Đã cập nhật toàn văn Word tiếng Việt cho cô.
- [ ] Đã kiểm tra nguồn tham khảo và nội dung góp ý sai.
- [ ] Đã đồng bộ bản tiếng Anh theo quyết định tác giả.
- [ ] Đã kiểm tra trực quan PDF/Word và đối chiếu số liệu.
- [ ] Đã bàn giao gói tái lập, giới hạn và việc cần tác giả xác nhận.

**Nguyên tắc cuối:** nâng khả năng được chấp nhận bằng thiết kế đối chứng, bằng chứng kiểm chứng được và cách trình bày rõ. Không làm mất các giới hạn thực chất, không thay kết quả chưa rõ bằng khẳng định chắc chắn.