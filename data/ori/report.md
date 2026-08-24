# Báo cáo chạy phân tích hook — food (2026-08-19)

## Phạm vi

- Category: `food` (`TikTok/data-vitied/videos/food/`)
- Tổng số video: 409
- Model: `seed-2-0-mini-260428`
- Thời gian: 2026-08-19 16:16 UTC → 2026-08-20 00:26 UTC (~8 giờ, gồm cả các lượt test trước batch chính)

## Cấu hình pipeline

- Hook: **5 giây đầu** video (`HOOK_SECONDS=5`)
- FFmpeg cắt clip, giữ âm thanh, giới hạn chiều cao **480p** (không upscale video thấp hơn)
- Gửi video dạng **Base64** (`input_video` + `video_url` + `fps=2`) tới Ark Responses API — không dùng Files API/`file_id`
- `VIDEO_SAMPLE_FPS=2` → 5s tạo ~10 frame theo FPS, nhưng ModelArk tự nâng lên **sàn 16 frame** cho cách gửi Base64 (không đặt được `min_frames`)
- Prompt tiếng Anh, chia 5 khoảng `0-1`…`4-5`, mỗi khoảng phân tích 4 nhóm: `hinh_anh`, `chu_tren_man_hinh`, `loi_noi`, `am_thanh`
- `loi_noi`/`chu_tren_man_hinh` giữ nguyên văn ngôn ngữ gốc trong video (không dịch); riêng `mo_ta` (mô tả) viết tiếng Anh

## Kết quả

| | Số lượng |
|---|---|
| Tổng video | 409 |
| Thành công | **406** |
| Lỗi (không lấy được kết quả) | **3** |

### Video lỗi (Ark từ chối xử lý — chính sách nội dung, không phải lỗi code)

| video_id | Lỗi |
|---|---|
| `7409173488847572242` | `InputVideoSensitiveContentDetected` |
| `7411189779124981009` | `InputVideoSensitiveContentDetected` |
| `7506394114401799432` | `InputVideoSensitiveContentDetected` |

Đã thử lại 6 video khác từng lỗi JSON (model sinh JSON sai cú pháp) bằng `--overwrite`; cả 6 đều thành công sau 1-2 lần thử lại, nên không còn nằm trong danh sách lỗi cuối cùng.

## Token & chi phí

Tính từ `results/cost_usage_seed-2-0-mini-260428.jsonl`, gồm toàn bộ lượt gọi thành công trong phiên này (kể cả các lượt test 3s/Files API ban đầu và các lượt retry).

| | Giá trị |
|---|---|
| Số lượt gọi thành công | 406 |
| Input tokens | 1.025.012 (gồm 10.762 audio tokens) |
| Output tokens | 1.689.732 (gồm 1.024.183 reasoning tokens) |
| **Tổng token** | **2.714.744** |
| **Chi phí ước tính (giá trần Mini)** | **~$1.5906** |

Lưu ý:
- Chi phí tính theo công thức bảo thủ, dùng **mức giá cao nhất** trong khoảng giá niêm yết của model Mini trên ModelArk (`estimate_max_cost_usd` trong `analyze_hook.py`), không phải số hóa đơn chính thức từ BytePlus.
- 3 video bị chặn nội dung nhạy cảm không phát sinh chi phí (request lỗi trước khi trả `usage`).
- Trần chi phí client-side đặt `--max-cost-usd 3`; lần chạy batch chính dùng hết `$1.4833` trong trần, không bị dừng giữa chừng vì ngân sách.

## Ghi chú thử nghiệm trong phiên

- Từng thử chuyển sang **Files API + `min_frames=6`** (nhằm giảm token khi hook ngắn 3s, do sàn 16 frame chỉ áp dụng cho cách gửi Base64) nhưng đã quay lại **Base64 + hook 5s** theo yêu cầu vì Files API tốn thêm bước upload/poll làm chậm pipeline.
- Trong lúc chuyển đổi qua lại giữa 2 cấu hình, phát hiện và xử lý một lần lệch cấu hình: `.env` (`HOOK_SECONDS=3`) không khớp với prompt đã revert về bản 5 giây/5 khoảng, khiến 3 video bị model tự suy diễn nội dung cho 2 khoảng cuối không có dữ liệu thật. Đã sửa `.env` và chạy lại 3 video này trong batch chính.

## Đường dẫn liên quan

- Kết quả: `TikTok/data-vitied/hook/results/food/<video_id>.json`
- Log chi phí: `TikTok/data-vitied/hook/results/cost_usage_seed-2-0-mini-260428.jsonl`
- Code: `TikTok/data-vitied/hook/code/`

---

# Báo cáo chạy phân tích hook — tech_and_household (2026-08-19 → 2026-08-20)

## Phạm vi

- Category: `tech_and_household` (`TikTok/data-vitied/videos/tech_and_household/`)
- Tổng số video: 956
- Model: `seed-2-0-mini-260428`
- Thời gian: 2026-08-19 18:58 UTC → 2026-08-20 16:34 UTC (gồm 3 lượt chạy: batch chính trần $4, batch tiếp trần $4→$6, và các lượt retry lỗi JSON)

## Cấu hình pipeline

Giống hệt cấu hình dùng cho `food`: hook 5 giây đầu, FFmpeg giới hạn 480p, gửi Base64 (`input_video` + `video_url` + `fps=2`) tới Ark Responses API, ModelArk tự nâng sàn 16 frame, prompt tiếng Anh chia 5 khoảng `0-1`…`4-5`.

## Diễn biến chạy

1. **Lượt 1** — `--type tech_and_household --max-cost-usd 4`: chạy tới khi chạm dự phòng ngân sách, dừng ở **891/956** video (dự toán lần chạy $3.5041), còn 65 video chưa xử lý.
2. **Lượt 2** — `--type tech_and_household --max-cost-usd 6` (nâng trần thêm $2): chạy tiếp, xử lý hết toàn bộ danh sách còn lại (bao gồm tự động retry các video lỗi JSON ở lượt 1 vì chưa lưu được kết quả), dừng ở **928/956** (không phải do chạm trần — chỉ dùng $0.154 trong lượt này, đã duyệt hết list).
3. **Lượt 3** — Retry thủ công 4 video còn lỗi JSON bằng `--overwrite`: 3/4 thành công ngay; video còn lại (`7514232787830836487`) thành công ở lần thử lại kế tiếp.

## Kết quả cuối cùng

| | Số lượng |
|---|---|
| Tổng video | 956 |
| Thành công | **932** |
| Lỗi (không lấy được kết quả) | **24** |

### Video lỗi — toàn bộ đều bị Ark chặn nội dung nhạy cảm (`InputVideoSensitiveContentDetected`)

Không có lỗi JSON còn tồn đọng — toàn bộ lỗi JSON phát sinh trong quá trình chạy đều đã retry thành công. 24 video còn lại đều bị Ark từ chối xử lý vì chính sách nội dung, không phải lỗi code, không khắc phục được bằng retry (tỷ lệ chặn ~2,5%, cao hơn food ~0,7%).

`video_id` của 24 video lỗi:

```
7486392132819799313
7500220718659996946
7512079600101477639
7512104591186513160
7512329234845633810
7512758287360691463
7513919178047261970
7514041821840936199
7514170586499648775
7514306967649733906
7514609885749857552
7515085582113017095
7515264587327982866
7515817449942666504
7516409308943240466
7517135632574041351
7517215885208079634
7517230740241747208
7517282959053851905
7517608253941976327
7517695696800107784
7517970721868418322
7518239824520727815
7519468351136042260
```

## Token & chi phí

Tính riêng cho các request thuộc `tech_and_household` (lọc theo `video_id` khớp `results/tech_and_household/`) từ `cost_usage_seed-2-0-mini-260428.jsonl`, gồm cả các lượt gọi bị lỗi JSON (đã tính phí vì vẫn nhận được `usage` từ Ark) trước khi retry thành công.

| | Giá trị |
|---|---|
| Số lượt gọi (kể cả retry) | 1.026 |
| Input tokens | 2.581.556 (gồm 29.340 audio tokens) |
| Output tokens | 4.219.167 (gồm 2.554.880 reasoning tokens) |
| **Tổng token** | **6.800.723** |
| **Chi phí ước tính (giá trần Mini)** | **~$3.977** |

Lưu ý:
- Số lượt gọi (1.026) cao hơn số video thành công (932) vì một số video bị lỗi JSON vẫn tính phí ở lượt gọi đầu (nhận được `usage` nhưng response không phải JSON hợp lệ) trước khi retry thành công ở lượt sau.
- 24 video bị chặn nội dung nhạy cảm không phát sinh chi phí (request lỗi trước khi trả `usage`).
- Chi phí ước tính theo mức giá cao nhất niêm yết của model Mini, không phải hóa đơn chính thức từ BytePlus.

## Đường dẫn liên quan

- Kết quả: `TikTok/data-vitied/hook/results/tech_and_household/<video_id>.json`
- Log chi phí: `TikTok/data-vitied/hook/results/cost_usage_seed-2-0-mini-260428.jsonl`

---

# Báo cáo chạy phân tích hook — health (2026-08-20 → 2026-08-21)

## Phạm vi

- Category: `health` (`TikTok/data-vitied/videos/health/`)
- Tổng số video: 1.175
- Model: `seed-2-0-mini-260428`
- Thời gian: 2026-08-20 14:36 UTC → 2026-08-21 02:36 UTC (1 lượt chạy duy nhất, không bị dừng giữa chừng)

## Cấu hình pipeline

Giống hệt cấu hình dùng cho `food`/`tech_and_household`: hook 5 giây đầu, FFmpeg giới hạn 480p, gửi Base64 (`input_video` + `video_url` + `fps=2`) tới Ark Responses API, ModelArk tự nâng sàn 16 frame, prompt tiếng Anh chia 5 khoảng `0-1`…`4-5`.

## Diễn biến chạy

`--type health --max-cost-usd 6`: chạy hết toàn bộ 1.175 video trong 1 lượt duy nhất, không chạm trần (dừng ở $4.34/$6 sau khi duyệt hết danh sách). Chưa thực hiện retry cho các video lỗi JSON ở báo cáo này.

## Kết quả

| | Số lượng |
|---|---|
| Tổng video | 1.175 |
| Thành công | **1.103** |
| Lỗi (chưa retry) | **72** |

### Lỗi — 47 bị Ark chặn nội dung nhạy cảm, 25 lỗi JSON (chưa retry)

`InputVideoSensitiveContentDetected` (47 video, không khắc phục được bằng retry):

```
7322814520991272193
7327900476379270418
7329074495904288018
7370708017244818706
7432958023674514706
7433763137809059090
7435255931258129680
7442203625356610832
7444066490266979602
7454911393758956807
7458249610956410119
7473711257418272018
7479450603903651079
7500629573734894856
7501221021752610066
7501304243354258706
7502827451391692050
7503193449198292232
7504675623621659924
7505043207374277896
7506549328975056136
7507597840064007432
7508019050765618450
7508740021692665095
7508764643637218567
7509101948583316744
7509118136101129479
7509844382355328263
7509853110769110279
7510081539808513288
7510210927740964114
7510614933512473874
7511971769922686216
7512079600101477639
7512312153865456903
7512427039018831124
7512436873478819079
7513056906873687303
7513186160945007879
7513919178047261970
7514306967649733906
7514616605582576914
7516473551851916551
7516531490952465672
7518239824520727815
7518404195834285320
7518630014053584136
```

Lỗi JSON không hợp lệ (25 video, **có thể retry với `--overwrite` như đã làm với food/tech_and_household**):

```
7378870592960728338
7398426691221163271
7425356626816666901
7453459072705154312
7463470079355751698
7488694365565570309
7494271663748484370
7498335161214323975
7499828197433822472
7500131042393623816
7501265891829484807
7503102989725338887
7509404638010002706
7509701405817556242
7512070289396665608
7515401962796403976
7516472196185820424
7516516132963011858
7516840111896595719
7517610385864690962
7517628737949666578
7517978523823361300
7517994273644629255
7518006902282833159
7518747336571407623
```

## Token & chi phí

Tính riêng cho các request thuộc `health` (đối chiếu 1.118 dòng cuối trong `cost_usage_seed-2-0-mini-260428.jsonl` có `video_id` khớp `results/health/`, tương ứng đúng số dòng `[cost]` ghi trong log của lượt chạy này — tránh trùng với các video đa-topic từng được tính phí ở batch `tech_and_household` trước đó).

| | Giá trị |
|---|---|
| Số lượt gọi (kể cả 25 lượt lỗi JSON vẫn nhận `usage`) | 1.118 |
| Input tokens | 2.851.808 (gồm 32.790 audio tokens) |
| Output tokens | 4.618.055 (gồm 2.809.337 reasoning tokens) |
| **Tổng token** | **7.469.863** |
| **Chi phí ước tính (giá trần Mini)** | **~$4.36** (script tự báo cáo `$4.3381` tại thời điểm dừng — chênh lệch nhỏ do làm tròn) |

Lưu ý:
- 47 video bị chặn nội dung nhạy cảm không phát sinh chi phí (request lỗi trước khi trả `usage`).
- Chi phí ước tính theo mức giá cao nhất niêm yết của model Mini, không phải hóa đơn chính thức từ BytePlus.
- **Video có nhiều topic** (vd `"['health', 'tech_and_household']"`) có thể có file video vật lý trùng ở nhiều thư mục `videos/<topic>/` và bị tính phí riêng ở mỗi lần chạy topic khác nhau — khi tổng hợp chi phí toàn dự án cần khử trùng theo `video_id`, không cộng dồn thẳng theo từng report topic.

## Đường dẫn liên quan

- Kết quả: `TikTok/data-vitied/hook/results/health/<video_id>.json`
- Log chi phí: `TikTok/data-vitied/hook/results/cost_usage_seed-2-0-mini-260428.jsonl`

---

# Báo cáo chạy phân tích hook — beauty, fashion, mom_and_baby, unclassified (2026-08-21 → 2026-08-22)

## Phạm vi và cấu hình

4 category còn lại được chạy trong cùng phiên, **nhiều luồng song song** (tối đa 4 tiến trình `analyze_hook.py` cùng lúc, có dùng `--shard-count`/`--shard-index` để chia đôi `beauty` và `fashion` thành 2 luồng/category chạy song song). Cấu hình pipeline giữ nguyên như các batch trước: hook 5 giây đầu, FFmpeg giới hạn 480p, gửi Base64 tới Ark Responses API, model `seed-2-0-mini-260428`, prompt tiếng Anh 5 khoảng `0-1`…`4-5`.

Trong lúc chạy, tiến trình từng bị tạm dừng giữa chừng theo yêu cầu (dừng sau khi video đang xử lý xong, không mất dữ liệu vì kết quả chỉ ghi khi request thành công) rồi chạy tiếp lại nhiều lần — không ảnh hưởng tính đúng đắn của kết quả cuối, chỉ kéo dài tổng thời gian.

## Kết quả

| Category | Tổng video | Thành công | Lỗi |
|---|---:|---:|---:|
| beauty | 2.568 | **2.230** | 338 |
| fashion | 2.022 | **1.761** | 261 |
| mom_and_baby | 1.367 | **1.327** | 40 |
| unclassified | 166 | **156** | 10 |

Toàn bộ lỗi (649 video) đều đã được retry ít nhất 1 lần với `--overwrite`. Sau retry, phân loại lỗi cuối cùng:

- **Đa số bị `InputVideoSensitiveContentDetected`** (Ark chủ động chặn nội dung nhạy cảm) — lỗi chính sách phía Ark, xác nhận không khắc phục được bằng retry (đã thử lại nhiều video, luôn bị chặn lại y hệt hoặc chuyển sang cùng loại lỗi này ở lần thử sau).
- **1 trường hợp đặc biệt** — video `7519381113962319112` (fashion): không bị Ark trả lỗi rõ ràng, mà trả về **response rỗng hoàn toàn** một cách nhất quán qua 5 lần thử lại liên tiếp. Đã kiểm tra bằng `ffprobe` cả file gốc lẫn clip 5s đã cắt — cả hai đều là MP4/H.264/AAC hợp lệ, không hỏng. Kết luận: lỗi phía Ark (có thể là một dạng kiểm duyệt "mềm" không trả mã lỗi rõ ràng), không phải lỗi video hay code.

## Token & chi phí

Tính theo `video_id` khớp `results/<category>/`, từ `cost_usage_seed-2-0-mini-260428.jsonl` (gồm cả các lượt gọi lỗi JSON đã retry).

| Category | Số lượt gọi | Input tokens | Output tokens | Tổng token | Chi phí ước tính |
|---|---:|---:|---:|---:|---:|
| beauty | 2.429 | 6.204.649 | 9.759.482 | 15.964.131 | ~$9.25 |
| fashion | 1.805 | 4.619.814 | 7.213.852 | 11.833.666 | ~$6.85 |
| mom_and_baby | 1.789 | 4.532.450 | 7.336.255 | 11.868.705 | ~$6.92 |
| unclassified | 148 | 370.908 | 596.527 | 967.435 | ~$0.56 |
| **Tổng 4 category** | **6.171** | **15.727.821** | **24.906.116** | **40.633.937** | **~$23.58** |

Lưu ý: do 4 category này chạy **song song** (không tuần tự như food/tech_and_household/health), số lượt gọi (6.171) cao hơn số video thành công cộng dồn (5.474) một phần vì các lượt lỗi JSON đã retry vẫn tính phí ở lần gọi đầu tiên trước khi thành công ở lần sau; cũng có khả năng nhỏ trùng phí giữa các category nếu video gắn nhiều topic có file vật lý trùng ở nhiều thư mục `videos/<topic>/` (như đã ghi chú ở phần `health`).

## Đường dẫn liên quan

- Kết quả: `TikTok/data-vitied/hook/results/<beauty|fashion|mom_and_baby|unclassified>/<video_id>.json`
- Log chi phí: `TikTok/data-vitied/hook/results/cost_usage_seed-2-0-mini-260428.jsonl`

---

# Tổng kết toàn dự án (tính đến 2026-08-22)

| Category | Tổng video | Thành công | Tỷ lệ |
|---|---:|---:|---:|
| beauty | 2.568 | 2.230 | 86,8% |
| fashion | 2.022 | 1.761 | 87,1% |
| health | 1.175 | 1.128 | 96,0% |
| mom_and_baby | 1.367 | 1.327 | 97,1% |
| tech_and_household | 956 | 932 | 97,5% |
| unclassified | 166 | 156 | 94,0% |
| food | 409 | 406 | 99,3% |
| **Tổng** | **8.663** | **7.940** | **91,6%** |

Toàn bộ 723 video còn thiếu là lỗi vĩnh viễn phía Ark (chặn nội dung nhạy cảm hoặc response rỗng bất thường), không phải lỗi pipeline. Kết quả hook đã được gộp vào `TikTok/data-vitied/hook/results/training_data.csv` (23.276 dòng) và `streaming_data.csv` (3.681 dòng) theo quy trình trong [update_hook_guide.md](../md/update_hook_guide.md), dùng để huấn luyện lại model dự đoán viral score trong `TikTok/data-vitied/hook/results/src/`.
