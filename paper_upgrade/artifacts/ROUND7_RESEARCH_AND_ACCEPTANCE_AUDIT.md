---
title: ROUND7_RESEARCH_AND_ACCEPTANCE_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round7-research-and-acceptance-audit
---

# Round 7: nghiên cứu đối chiếu và quyết định trước khi nộp ACIIDS

Ngày kiểm tra: 2026-10-19. Bản thảo chính: `paper_upgrade/aciids_lncs_draft/main_lncs.tex`. Đây là đánh giá khả năng bảo vệ luận điểm, không phải bảo đảm được nhận bài.

## Kết luận ngắn

Luận điểm có thể bảo vệ là: **giao thức creator-disjoint và cấu trúc dữ liệu làm thay đổi cách diễn giải tín hiệu nội dung trong xếp hạng tương tác hồi cứu**. Không thể kết luận descriptor mở đầu *gây ra* tương tác, hay tỷ lệ chính xác của gain đến từ creator. Một lần thu số đếm không tạo được nhãn dự báo ở cùng mốc sau đăng. Không nên đổi sang video-random split để tăng điểm số.

Target chính là `log(1 + min(views + 3 likes + 5 comments + 7 shares + 4 saves, q99_train) / max(age_hours, 1))`. Các hệ số 1/3/5/7/4 do tác giả chọn, không phải trọng số do TikTok hay nghiên cứu độc lập hiệu chuẩn. Views chi phối tổng, và phép chia tuổi giả định tốc độ tích lũy bình quân có ý nghĩa. Nên gọi nó là **author-defined, views-dominated retrospective proxy** và trình bày `log1p(views)` như outcome reach dễ hiểu hơn. Outcome `(likes+comments+shares+saves)/views` là tương tác có điều kiện trên số lượt xem; nó không đo satisfaction, retention, hay causal effect. Không có phép biến đổi một snapshot nào chứng minh được target chuẩn hơn dựa trên hành vi người xem.

## Nghiên cứu liên quan và dùng được gì

| Nghiên cứu / nguồn gốc | Cách dùng phù hợp cho bài này | Không giải quyết được |
|---|---|---|
| Li et al., ECCV 2024, [SnapUGC](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/7122_ECCV_2024_paper.php): 90.000 video, normalized average watch percentage và engagement continuation rate | Dẫn chứng một target retention sát với giả thuyết mở đầu video; chỉ chạy replication nếu xác minh creator ID, media access, license, và protocol | Không suy ra watch time/ECR từ likes/views TikTok hiện có |
| Ung & Do, RIVF 2025, [benchmark mỹ phẩm TikTok Việt Nam](https://github.com/UngHoangLong/A-Two-Tiered-Vietnamese-Benchmark-Dataset-for-TikTok-Engagement-Prediction-in-the-Cosmetics-Sector): 22.751 post, 82 KOL, post-level và KOL-level | Đối chiếu target interactions/views, cách cấu trúc creator và chuỗi tháng; bộ này có code/data theo repo | Không tự kiểm chứng 14 descriptor của bài này; 82 KOL và URL video không bảo đảm media sẵn tải hoặc đủ điều kiện replication |
| Haimovich et al., PVLDB 2022, [popularity over arbitrary horizons](https://www.vldb.org/pvldb/vol15/p841-karamshuk.pdf) | Làm rõ dự báo tương lai cần thời điểm dự báo và số đếm ở horizon sau đó; hỗ trợ đổi framing sang hồi cứu | Không biến snapshot hiện tại thành fixed-horizon label |
| Grzenkowicz & Wildfeuer, Digital Scholarship in the Humanities 2025, [TikTok multimodal annotation](https://academic.oup.com/dsh/article/40/4/1143/8168928) | Tham khảo codebook, hai người gán nhãn và Cohen κ cho category phù hợp | Không thể mượn κ của họ để chứng minh nhãn Doubao trong bộ dữ liệu này chính xác |
| Adobe SmartEdit, ICME 2025, [editing-driven engagement](https://research.adobe.com/publication/smartedit-editing-driven-engagement-prediction-and-enhancement-of-short-videos/) | Gợi ý nhóm cue dựng video cần định nghĩa rõ khi annotate | Không thay được nhãn người hoặc hiệu chuẩn target trên video của mình |
| [scikit-learn GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) | Có thể thêm GroupKFold làm kiểm tra độ ổn định: mỗi creator vào test đúng một fold | Không tăng số creator độc lập khi lặp seed |

## Kiểm toán dữ liệu và kết quả mới

- Hai CSV gốc có 7.046 video duy nhất từ 358 creator, một dòng/video; không thấy media `.mp4` trong workspace. Cột `hook` chứa JSON đầu ra máy cho cả 7.046 dòng, nhưng chưa xác minh được prompt đầy đủ, tham số API, model version cụ thể, hay video gốc có truy cập được. Không tuyên bố có archive prompt/raw media cho đến khi kiểm toán nguồn.
- Trường duration có **3.621 giá trị 0 giây** và **3.425 giá trị dương**. Không có giá trị dương dưới 5 giây. Do đó diễn giải trước đây rằng 51,4% video thật sự ngắn dưới 5 giây là sai; đây là lỗi/provenance chưa rõ của metadata. Tập zero-coded có 270 creator, tập dương có 261 creator. Phân tích duration chỉ có thể gọi là kiểm tra theo *mã hóa trường*, không phải theo độ dài video thực.
- CatBoost D–B là `+0.1021` (CI creator-bootstrap `[+0.049,+0.150]`) trong nhóm duration=0, `+0.0203` (`[-0.013,+0.051]`) trong nhóm dương. Đây là phân tích hậu nghiệm, không nhận diện nguyên nhân của chênh lệch. Cần truy nguồn trường duration trước khi xem duration là phát hiện khoa học.
- Với dự đoán đã lưu, paired bootstrap lấy **cùng 241 creator** cho hai outcome, 2.000 resample: D–B trên log views `+0.04261` (CI `[+0.01808,+0.06663]`); D–B trên interactions/views `+0.00763` (`[-0.02715,+0.04465]`); chênh lệch hai gain `+0.03498` (`[-0.00939,+0.08020]`). Artifact: `ROUND7_BETWEEN_TARGET_GAIN_BOOTSTRAP.csv`; script: `../benchmark_scripts/task_b26_between_target_contrast.py`. Vì CI cuối qua 0, **chưa chứng minh gain về reach lớn hơn gain về phản ứng có điều kiện trên view**. Hai outcome cũng có thang đo/ý nghĩa khác nhau.
- Target chính, target age-residualized và hai target phụ không tạo thành cùng một phép kiểm định khẳng định. Phân tích target phụ nằm ngoài family 12 và 36; không được đưa p-value riêng lẻ thành tuyên bố confirmatory.

## Có cần chia lại tập không?

**Giữ creator-disjoint làm giao thức chính.** Năm GroupShuffleSplit hiện dùng train 286 creator/test 72 creator và không chồng creator trong từng split. Kiểm tra video-random vs GroupKFold cùng K cho CatBoost D cho `ρ=0.5963` vs `0.4278` là một *cross-protocol diagnostic*; không được gọi khoảng cách ấy là ước lượng nhân quả của leakage. Có thể thêm GroupKFold 5-fold làm sensitivity vì nó cho mỗi creator vào test một lần. Thêm 20 seed GroupShuffleSplit chỉ giảm phụ thuộc vào lựa chọn seed; test creators vẫn lặp lại, không làm n độc lập từ 358 tăng lên. Một chronological split trên một snapshot sẽ đổi cấu trúc tuổi và cohort, nên không tự khử age confound. Split theo campaign/domain chỉ có nghĩa nếu có nhãn và đủ nhóm, với estimand mới công bố rõ.

Nếu muốn target *dự báo* đáng tin: lấy nhiều snapshot cho cùng video tại mốc sau đăng chuẩn (ví dụ 24 h, 72 h, 7 d), định nghĩa `log1p(views_72h - views_24h)` khi feature cutoff là 24 h, hoặc `log1p(views_72h)` nếu dự báo tại lúc đăng. Cần cùng quy tắc censoring/deletion và kiểm toán video mất dấu. Một re-scrape hiện tại chỉ cho tăng trưởng từ lần scrape cũ đến nay với khoảng thời gian không đều và survivorship; không thể gán nhãn 24 h hồi tố. Nếu tác giả có log crawl nhiều lần của ViTIED, kiểm tra log đó trước khi thu mới; quyền truy cập chưa xác minh.

## Việc làm theo thứ tự ưu tiên trước hạn 31/10/2026

1. **Sửa câu chuyện và target:** Giữ chủ đề creator-disjoint audit, nói thẳng composite là proxy tự định nghĩa, bổ sung log views và interactions/views như sensitivity. Không chuyển một kết quả exploratory thành headline confirmatory. Bản thảo đã được sửa theo hướng này.
2. **Điều tra duration=0:** truy raw record/source schema, kiểm tra liệu 0 là missing/parse failure hay clip độ dài thật, ghi lại coverage. Nếu chưa xác minh, không dùng ablation `0.1745` để kết luận duration là tín hiệu độ dài thực.
3. **Kiểm chứng descriptor trên media gốc:** chọn khoảng 200–300 video, phân tầng theo duration status, creator, giá trị descriptor và outcome; hai người gán nhãn độc lập, có codebook và video không hiện outcome. Cờ nhị phân: báo tỷ lệ phổ biến, precision/recall/F1 so với consensus và Cohen κ giữa người; category hiếm cần thêm positive oversampling và không chỉ báo κ. Số lần chuyển cảnh: MAE và ICC/weighted agreement theo đơn vị đếm. Báo tỷ lệ URL/video không mở được. Có thể bổ sung VAD/Whisper cho speech, PySceneDetect cho cut, OCR cho on-screen text, nhưng chúng là phép đo thứ hai chứ không phải gold standard. Việc này cần quyền truy cập media và thời gian của người gán nhãn; hiện chưa thể hoàn thành chỉ bằng CSV.
4. **Rút paper:** ACIIDS 2027 [ghi 12–15 trang, tối đa 25 trang tính cả tài liệu tham khảo](https://aciids.pwr.edu.pl/2027/submit.html). PDF hiện 25 trang sau khi rút ba bảng phụ, sát trần tuyệt đối; nên làm bản nộp 12–15 trang, chuyển các audit phụ và bảng chi tiết sang supplementary/repo nếu luật nộp cho phép. Trang 25 hiện vẫn có thể phát sinh phí trang thêm; không bảo đảm đủ điều kiện chỉ vì ≤25.
5. **Chốt nguồn dữ liệu và đạo đức:** xác minh collection rights, việc ẩn danh creator, quyền chia sẻ JSON/URL/media, prompt và model settings, cùng yêu cầu ẩn tên tác giả ở vòng review. Không tự điền IRB hay giấy phép chưa có bằng chứng.

## Giới hạn không thể sửa bằng phân tích trên CSV hiện tại

- Không có watch time, retention, impressions hoặc exposure denominator, nên không đo viewer satisfaction hoặc “hook giữ chân”.
- Không có nhiều snapshot đồng nhất theo video, nên không xác nhận early virality/fixed-horizon forecasting hoặc tách age khỏi lịch sử phân phối hoàn toàn.
- Không có xác minh độc lập 14 nhãn máy; chỉ có JSON sinh nhãn trong CSV. Không thể suy ra độ chính xác nhãn từ gain dự báo.
- Các kết quả pooled, within-creator, permutation và domain control không xác định tỷ lệ phần trăm gain do creator composition; chỉ cho các phép kiểm tra tương thích với diễn giải ấy.

## Trạng thái bản thảo

Manuscript đã thêm nghiên cứu liên quan trực tiếp, sửa tuyên bố provenance prompt, đưa kết quả so sánh target vào abstract/results/discussion/limitations/conclusion, rút ba bảng phụ và bỏ `clearpage`. PDF đã build lại **25 trang**. Bản TeX đầy đủ trước khi rút bảng được giữ ở `main_lncs_full_before_compaction_2026-10-19.tex` để tra cứu. Chưa làm human validation, truy provenance duration, tạo snapshot mới, hay rút còn 12–15 trang. Không có thay đổi nào chứng minh bài chắc chắn được accept.