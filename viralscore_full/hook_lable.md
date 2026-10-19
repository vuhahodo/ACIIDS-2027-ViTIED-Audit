---
title: hook_lable
type: note
permalink: rivf-engagement-benchmark/viralscore-full/hook-lable
---

# Plan: Phân cụm Archetype không giám sát cho Hook (kiểm tra chéo, không cần gán tay)

Tài liệu này lên kế hoạch triển khai ý tưởng ở mục 6 của `hook_type.md` (phân cụm archetype
không giám sát, tham khảo từ pipeline `src-8-paper`) thành code thật trong `viralscore_full/`.
Mục tiêu: tạo một **kiểm tra chéo độc lập, không cần từ khóa định trước và không cần gán tay**
cho taxonomy 7 nhóm rule-based hiện có (`07_hooktype_content_taxonomy.py`), không phải thay thế nó.

## 0. Điều kiện tiên quyết đã có sẵn trong dự án

- Tập train/test creator-disjoint đã dựng ở `08_full_creator_disjoint_pipeline.py` (5.711 video
  train / 1.335 video test, 0% creator trùng lặp) — script mới sẽ TÁI SỬ DỤNG cùng split này
  (cùng seed=42), không dựng split riêng, để mọi phân tích trong dự án nhất quán trên cùng một
  tập dữ liệu.
- Hàm trích văn bản hook (`extract_hook_text_and_visual`) đã có ở `07_hooktype_content_taxonomy.py`
  — tái sử dụng phần trích lời thoại + chữ trên màn hình (bỏ phần visual_desc/dominant_shot vì
  archetype không cần tín hiệu thị giác).
- Nhãn rule-based 7 nhóm đã có sẵn từ `07_hooktype_content_taxonomy.py` — dùng làm điểm đối chiếu
  (KHÔNG dùng làm ground truth, chỉ để đo mức độ tương đồng/khác biệt giữa hai phương pháp).
- `sentence-transformers` (v6.0.0) và `scikit-learn` (v1.9.0) đã sẵn có trong môi trường `py -3`.

## 1. Mục tiêu cụ thể

1. Phân cụm hook thành k nhóm archetype bằng KMeans trên sentence embedding, KHÔNG dùng từ khóa
   định trước, KHÔNG cần nhãn người.
2. Đặt tên mỗi cụm bằng quy tắc tất định dựa trên hồ sơ tu từ (rhetorical profile), tương tự
   `map_clusters_to_archetypes` trong tài liệu tham khảo, nhưng viết mới cho phù hợp dữ liệu và
   codebook từ khóa tiếng Việt đã có trong dự án (tái dùng `URGENCY_KW`, `EMOTIONAL_KW`,
   `CURIOSITY_KW` v.v. từ `07_hooktype_content_taxonomy.py` làm regex tính rate, thay vì viết lại
   từ đầu).
3. So sánh (không phải kiểm chứng tuyệt đối) giữa nhãn archetype (data-driven) và nhãn rule-based
   7 nhóm (theory-driven) bằng bảng chéo (contingency table) + một chỉ số tương đồng
   (Normalized Mutual Information hoặc Cramér's V) — càng tương đồng cao càng củng cố tính hợp lệ
   của codebook rule-based mà không cần tập nhãn người.
4. Breakdown Viral Score trung bình theo (ngành × archetype), tương tự Bảng 4 của bài báo, làm
   thêm một góc nhìn kết quả — có thể đưa vào bài báo như một phân tích bổ sung (Phụ lục hoặc
   mục 3.3b) nếu kết quả có ý nghĩa, KHÔNG bắt buộc phải thay Bảng 4 hiện tại.

## 2. Phạm vi KHÔNG làm trong lần triển khai đầu (tránh phình to)

- Không phân cụm BERTopic riêng theo từng ngành (mục 2 trong tài liệu gốc `src-8-paper`) — đó là
  một cơ chế khác (chủ đề nội dung mở đầu, không phải archetype tu từ), không thuộc phạm vi kiểm
  tra chéo cho taxonomy 7 nhóm.
- Không làm `length_x_topic` interaction feature hay đưa archetype vào làm đặc trưng huấn luyện
  mô hình Viral Score (Bộ D/E gì đó) — đó là một hướng mở rộng feature engineering riêng, không
  phải mục tiêu "kiểm tra chéo hook-type" của plan này.
- Không chạy kiểm định Mann-Whitney tách theo ngành cho từng cờ nhị phân (mục 1 tài liệu gốc) —
  dự án đã có Kruskal-Wallis theo hook-type ở `07_hooktype_content_taxonomy.py`, đủ cho mục đích
  hiện tại.

## 3. Thiết kế script mới: `10_hook_archetype_clustering.py`

### 3.1 Input

- `data/training_data.csv`, `data/streaming_data.csv` — dùng lại đúng cách nạp + split creator-
  disjoint (seed=42) như `08_full_creator_disjoint_pipeline.py`, import các hàm dùng chung qua
  `importlib` (giống cách `09_no_topic_ablation.py` đã làm) thay vì copy-paste lại code build
  target/split.

### 3.2 Bước 1 — Trích văn bản archetype

```python
def build_archetype_text(hook_text):
    # hook_text da la (speech + on_screen_text) noi tu extract_hook_text_and_visual()
    # cua 07_hooktype_content_taxonomy.py, khong can viet lai ham trich
    return hook_text
```

Loại bỏ các video có `hook_text` rỗng sau khi trích (giống điều kiện `rationale_text.str.strip()`
khác rỗng trong tài liệu gốc) — video rỗng không đưa vào phân cụm, log số lượng bị loại.

### 3.3 Bước 2 — Sentence embedding

- Model: `paraphrase-multilingual-MiniLM-L12-v2` (đa ngôn ngữ, có tiếng Việt, kích thước nhỏ —
  phù hợp môi trường không có GPU mạnh).
- **Rủi ro cần kiểm tra trước khi code**: model cần tải về từ HuggingFace Hub lần đầu (~470MB) —
  cần xác nhận máy có kết nối mạng hoặc model đã có sẵn trong cache trước khi chạy toàn bộ script,
  tránh script treo giữa chừng vì lỗi mạng. Việc encode 5.711 câu (train) trên CPU dự kiến vài
  phút, chấp nhận được.

```python
from sentence_transformers import SentenceTransformer
embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
emb_train = embedder.encode(docs_train, show_progress_bar=True, batch_size=64)
emb_test = embedder.encode(docs_test, show_progress_bar=True, batch_size=64)
```

### 3.4 Bước 3 — KMeans toàn cục

- Khớp (`fit`) CHỈ trên `emb_train`, `predict` sang `emb_test` — không fit lại trên test (leakage-
  safe, đúng nguyên tắc đã dùng xuyên suốt dự án cho TF-IDF/SVD ở Bộ B).
- `k`: bắt đầu với k=4 (giống tài liệu tham khảo) để có thể so sánh trực tiếp cấu trúc 4-cụm, sau
  đó chạy thêm k=7 (khớp số lượng nhóm rule-based) như một biến thể để xem NMI/Cramér's V có tăng
  hay không khi số cụm khớp số nhóm lý thuyết.
- `random_state`: dùng lại `RANDOM_STATE=42` cho nhất quán với toàn dự án.

```python
from sklearn.cluster import KMeans
for k in (4, 7):
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    cluster_train = kmeans.fit_predict(emb_train)
    cluster_test = kmeans.predict(emb_test)
    ...  # dat ten cum + so sanh, xem Buoc 4-5
```

### 3.5 Bước 4 — Đặt tên cụm bằng hồ sơ tu từ

Tái sử dụng các danh sách từ khóa ĐÃ CÓ trong `07_hooktype_content_taxonomy.py`
(`URGENCY_KW`, `CTA_KW`, `CURIOSITY_KW`, `SOCIAL_PROOF_KW`, `EMOTIONAL_KW`) để tính rate khớp
từng cụm, thay vì định nghĩa regex mới trùng lặp:

```python
def cluster_profile(texts, cluster_ids, cid):
    sub = [strip_accents(t) for t, c in zip(texts, cluster_ids) if c == cid]
    n = len(sub)
    return {
        'question_rate': sum('?' in t for t in sub) / n,
        'urgency_rate': sum(contains_any(t, URGENCY_KW) for t in sub) / n,
        'emotional_rate': sum(contains_any(t, EMOTIONAL_KW) for t in sub) / n,
        'curiosity_rate': sum(contains_any(t, CURIOSITY_KW) for t in sub) / n,
        'avg_wordcount': sum(len(t.split()) for t in sub) / n,
        'n_docs': n,
    }
```

Quy tắc đặt tên: áp dụng TUẦN TỰ, loại trừ dần (giống tài liệu gốc), nhưng đổi nhãn cuối cùng cho
khớp ngôn ngữ taxonomy hiện có của dự án thay vì đặt tên mới không liên quan:

1. Cụm có `avg_wordcount` cao nhất, còn lại đủ 2 cụm trở lên → `narrative_long` (tương ứng ý
   niệm storytelling/kể chuyện dài, gần với Curiosity Hook biến thể Narrative Tease trong mục 3
   `hook_type.md`).
2. Trong các cụm còn lại, cụm có `emotional_rate` cao nhất → `emotional_dominant`.
3. Trong các cụm còn lại, cụm có `question_rate` hoặc `curiosity_rate` cao nhất → `curiosity_dominant`.
4. Cụm còn lại cuối cùng (ít cờ tu từ nhất) → `informational_dominant`.
5. Nếu k=7, mở rộng quy tắc để tách thêm `urgency_dominant`, `cta_dominant`
   (`sum(contains_any CTA_KW)` cao nhất trong các cụm còn lại), `social_proof_dominant` — CHỈ áp
   dụng khi k=7, ghi rõ trong output cụm nào không map được rõ ràng (rate thấp ở mọi tiêu chí) để
   tránh gán ép.

**Lưu ý minh bạch bắt buộc** (học từ hạn chế đã nêu ở `hook_type.md` mục 6.2): luôn in kèm giá trị
TUYỆT ĐỐI của từng rate bên cạnh tên cụm trong output, không chỉ in tên — tránh hiểu lầm tên cụm
phản ánh mức độ tuyệt đối cao, trong khi thực chất chỉ là cao TƯƠNG ĐỐI so với các cụm còn lại.

### 3.6 Bước 5 — So sánh với nhãn rule-based (không dùng làm ground truth)

- Ghép nhãn archetype (k=4 và k=7) với nhãn rule-based 7 nhóm đã có, trên CÙNG tập train.
- Bảng chéo (`pd.crosstab`) giữa hai hệ thống nhãn.
- Tính Normalized Mutual Information (`sklearn.metrics.normalized_mutual_info_score`) và/hoặc
  Cramér's V — báo cáo cả hai để không phụ thuộc một chỉ số duy nhất.
- **Diễn giải đúng đắn, cần ghi rõ trong output/báo cáo**: NMI/Cramér's V cao chỉ chứng minh HAI
  PHƯƠNG PHÁP TỰ ĐỘNG HỘI TỤ VỚI NHAU, KHÔNG chứng minh cả hai đều đúng theo nghĩa con người đánh
  giá (đã thống nhất ở lượt hội thoại trước — đây là bằng chứng yếu hơn tập nhãn vàng do người
  gán, nhưng không cần công sức gán tay).

### 3.7 Bước 6 — Breakdown theo ngành

```python
merged = train_t[['topic', 'viral_score']].copy()
merged['primary_topic'] = merged['topic'].apply(first_topic)
merged['archetype_k4'] = archetype_labels_k4
merged['archetype_k7'] = archetype_labels_k7
breakdown_k4 = merged.groupby(['primary_topic', 'archetype_k4'])['viral_score'] \
    .agg(['median', 'mean', 'count']).reset_index()
```

Áp dụng cùng ngưỡng `MIN_SAMPLES = 30` như `07_hooktype_content_taxonomy.py` để nhất quán khi so
sánh hai bảng kết quả (rule-based vs archetype).

### 3.8 Output

Lưu vào `viralscore_full/results/`, tiền tố `hook_archetype_`:

- `hook_archetype_cluster_profile_k4.csv`, `hook_archetype_cluster_profile_k7.csv` — hồ sơ tu từ
  + tên cụm + n_docs mỗi cụm.
- `hook_archetype_vs_ruleBased_crosstab_k4.csv`, `..._k7.csv` — bảng chéo.
- `hook_archetype_agreement_scores.csv` — NMI, Cramér's V cho k=4 và k=7.
- `hook_archetype_topic_breakdown_k4.csv`, `..._k7.csv` — Viral Score theo (ngành × archetype).

## 4. Tiêu chí "thành công" của kiểm tra chéo này

- KHÔNG kỳ vọng NMI/Cramér's V cao tuyệt đối (7 nhóm rule-based và 4-7 cụm KMeans không nhất
  thiết phải trùng khớp 1-1) — chỉ cần **cao hơn rõ rệt mức ngẫu nhiên** (baseline: permutation
  test hoặc so với NMI khi shuffle nhãn archetype ngẫu nhiên) để coi là bằng chứng củng cố.
- Nếu NMI thấp gần mức ngẫu nhiên: đây KHÔNG có nghĩa codebook rule-based sai — có thể do hai
  phương pháp nắm bắt hai khía cạnh khác nhau của hook (archetype dựa toàn bộ ngữ nghĩa câu qua
  embedding, codebook dựa từ khóa tường minh cụ thể). Kết quả âm tính cũng đáng báo cáo trung
  thực, không nên loại bỏ khỏi bài nếu xảy ra.

## 5. Trình tự triển khai (checklist)

1. [x] Xác nhận `sentence-transformers` tải được model `paraphrase-multilingual-MiniLM-L12-v2`
   (chạy thử encode 1 câu, kiểm tra không lỗi mạng/cache).
2. [x] Viết `10_hook_archetype_clustering.py`, import dùng chung từ `07_...` và `08_...` qua
   `importlib` (không copy-paste logic build target/split/text-extraction).
3. [x] Chạy k=4, in cluster profile + tên cụm. (Sanity-check đọc ví dụ thủ công CHƯA làm — xem
   mục 7 bên dưới.)
4. [x] Chạy k=7, lặp lại.
5. [x] Tính NMI/Cramér's V + permutation baseline cho cả hai k.
6. [x] Breakdown theo ngành cho cả hai k, so sánh định tính với Bảng 4 hiện tại.
7. [ ] Viết tóm tắt kết quả (số liệu thật, không suy đoán) vào một mục mới trong
   `VN_ViTIED_Hook_Paper_VI.md` (Phụ lục hoặc mục con của 3.3) — CHƯA làm, chờ quyết định của
   người dùng có đưa vào bài chính thức hay không (xem mục 7 bên dưới).
8. [x] Cập nhật `hook_type.md` mục 6.3 với kết quả thật.

## 6. Kết quả thật (đã chạy, 2026) và diễn giải

Chạy trên tập train creator-disjoint (5.711 video, loại 374 video hook_text rỗng, còn 5.337 video
đưa vào phân cụm), model `paraphrase-multilingual-MiniLM-L12-v2`, k=4 và k=7, so với nhãn rule-based
7 nhóm trên CÙNG 5.337 video:

| k | NMI thực tế | NMI baseline ngẫu nhiên (100 lần permutation) | Z-score so với baseline | Cramér's V |
|---:|---:|---:|---:|---:|
| 4 | 0,0072 | 0,0019 ± 0,0006 | **+8,99 std** | 0,0667 |
| 7 | 0,0091 | 0,0031 ± 0,0008 | **+7,91 std** | 0,0610 |

**Diễn giải trung thực, đúng như đã cam kết ở mục 4 — không thổi phồng:**

- Cả hai chỉ số Z-score đều RẤT cao (>7 độ lệch chuẩn trên mức ngẫu nhiên), nghĩa là mối liên hệ
  giữa hai hệ thống nhãn **không phải ngẫu nhiên** — về mặt thống kê, hai phương pháp độc lập (từ
  khóa tường minh vs. embedding ngữ nghĩa toàn câu) THỰC SỰ hội tụ ở một mức độ nào đó.
- Nhưng giá trị TUYỆT ĐỐI của NMI (0,007–0,009) và Cramér's V (~0,06–0,07) đều rất thấp theo quy
  ước thống kê thông thường (Cramér's V < 0,1 thường được xem là "negligible association"). Nói
  cách khác: **mối liên hệ có thật nhưng rất yếu về độ lớn thực tế**.
- Nhìn vào bảng chéo (`hook_archetype_vs_ruleBased_crosstab_k4.csv`), phần lớn khối lượng video ở
  MỌI archetype đều là "Informational Hook" theo rule-based (vì rule-based tự thân đã nghiêng 85%
  về Informational) — hai hệ thống không tách biệt tốt các nhóm hiếm (Curiosity, Emotional...) theo
  cùng một cách. Ví dụ ở k=4: nhóm archetype `curiosity_dominant` (do KMeans phát hiện) có 211 video
  trùng với "Curiosity Hook" (rule-based) nhưng cũng có tới 1.389 video trùng với "Informational
  Hook" — nghĩa là KMeans không tách rời hai nhóm này theo cùng ranh giới với rule-based.
- **Kết luận cho mục đích "kiểm tra chéo" ban đầu**: kết quả này KHÔNG củng cố mạnh cho taxonomy
  rule-based theo nghĩa "hai phương pháp đồng ý với nhau", nhưng CŨNG KHÔNG bác bỏ nó — vì hai
  phương pháp đang đo hai khía cạnh khác nhau của hook (archetype dựa toàn bộ ngữ nghĩa/độ dài câu,
  rule-based dựa từ khóa tường minh hẹp cho từng lý thuyết tâm lý học cụ thể). Đây là một **kết quả
  âm tính có ý nghĩa** (không phải kết quả lỗi) — đúng như đã lường trước ở mục 4, "kết quả âm tính
  cũng đáng báo cáo trung thực, không nên loại bỏ khỏi bài nếu xảy ra".
- Riêng bảng breakdown theo ngành (k=4, k=7) cho một quan sát định tính đáng chú ý: `emotional_dominant`
  KHÔNG nhất quán tốt/xấu qua các ngành (cao nhất ở health/mom_and_baby, thấp nhất ở tech_and_household
  — dưới cả informational_dominant), khác với phát hiện "Curiosity Hook tốt nhất 5/6 ngành" của rule-
  based taxonomy ở Bảng 4 chính thức — một bằng chứng thêm cho thấy archetype không giám sát KHÔNG
  tái tạo lại đúng cấu trúc phát hiện của taxonomy lý thuyết.

**Khuyến nghị**: KHÔNG đưa bảng NMI/breakdown archetype này vào bài báo chính (`VN_ViTIED_Hook_Paper_VI.md`)
như một "bằng chứng củng cố" cho taxonomy 7 nhóm, vì số liệu thật không ủng hộ điều đó rõ ràng. Có thể
đưa vào như một phụ lục/ghi chú hạn chế trung thực (nếu muốn), nói rõ: đã thử kiểm tra chéo không cần
gán tay, kết quả cho thấy liên hệ có ý nghĩa thống kê nhưng yếu về độ lớn — cùng chiều với khuyến nghị
ở Hướng nghiên cứu tương lai rằng vẫn cần tập nhãn người thật để đánh giá chính xác codebook.

## 7. Phân tích sâu hơn: vì sao NMI thấp, và tín hiệu nào vẫn thật

Ba phân tích bổ sung (chạy sau khi có kết quả ở mục 6), đào sâu hơn con số NMI/Cramér's V bề mặt:

### 7.1 Nguyên nhân gốc: cụm KMeans bắt tín hiệu NGÀNH HÀNG mạnh hơn tín hiệu tu từ

So sánh Cramér's V giữa archetype (k=4) với hai biến khác nhau, trên cùng 5.337 video:

| So sánh | Cramér's V |
|---|---:|
| Archetype (k=4) vs **rule-based hook-type** (mục 6) | 0,067 |
| Archetype (k=4) vs **ngành nội dung (topic)** | **0,201** |

**Gấp 3 lần mạnh hơn.** Bằng chứng cụ thể từ bảng breakdown theo ngành (`hook_archetype_topic_breakdown_k4.csv`, so với tỷ lệ nền toàn tập: beauty 28,1%, fashion 24,6%, food 5,8%, health 15,5%, mom_and_baby 14,8%, tech_and_household 11,1%):

- Cụm `emotional_dominant`: 39,1% beauty (dư thừa so với nền 28,1%) và **0% food** (hoàn toàn vắng bóng).
- Cụm `narrative_long`: 23,0% tech_and_household (gấp đôi nền 11,1%).
- Cụm `informational_dominant`: 34,3% fashion (dư thừa so với nền 24,6%).

**Diễn giải kỹ thuật**: sentence embedding của toàn câu hook (lời thoại + on-screen text) mã hóa đồng thời hai trục — **nói về cái gì** (từ vựng đặc thù ngành: skincare vs. nấu ăn vs. đồ gia dụng) và **cách nói** (tu từ: câu hỏi, cảm xúc, khẩn cấp...). Vì trục "nói về cái gì" biến thiên lớn hơn nhiều trong dữ liệu, KMeans trên embedding thô ưu tiên tách theo trục đó, không phải trục tâm lý học mà codebook rule-based nhắm tới. Đây là nguyên nhân kỹ thuật cụ thể của NMI thấp ở mục 6, không chỉ là nhận định định tính "hai phương pháp đo hai thứ khác nhau".

### 7.2 Tín hiệu thật, cụ thể vẫn tồn tại: Emotional Hook

Tính tỷ lệ observed/expected (độ dư thừa so với độc lập ngẫu nhiên) trên bảng chéo k=4 (`hook_archetype_vs_ruleBased_crosstab_k4.csv`):

| Nhãn rule-based | curiosity_dominant | emotional_dominant | informational_dominant | narrative_long |
|---|---:|---:|---:|---:|
| **Emotional Hook** | 0,87 | **1,74** | 0,56 | 0,87 |
| Curiosity Hook | 1,08 | 1,17 | 0,61 | 1,04 |
| Social Proof Hook | 1,01 | 1,59 | 0,14 | 1,09 |

**Emotional Hook (rule-based) dư thừa 1,74 lần trong cụm `emotional_dominant` (KMeans)** — correspondence rõ ràng nhất, hợp lý nhất trong toàn bộ ma trận. Hai phương pháp hoàn toàn độc lập (từ khóa cảm xúc tiếng Việt vs. embedding ngữ nghĩa) đồng ý cụ thể ở loại hook cảm xúc, dù NMI tổng thể thấp — một điểm dữ liệu củng cố thật cho riêng nhóm Emotional Hook trong taxonomy, không nên bỏ qua chỉ vì NMI gộp thấp.

Thêm một mẫu hình nhất quán: MỌI nhãn rule-based không phải Informational Hook đều có tỷ lệ 0,51–0,61 (thiếu hụt) trong cụm `informational_dominant` — cụm này thực sự "trung tính về tu từ" theo cả hai phương pháp, dù ranh giới từng video không khớp nhau.

### 7.3 Hàm ý cho lần triển khai tiếp theo (nếu làm lại)

Kết luận ở mục 6 ("hai phương pháp đo hai khía cạnh khác nhau") vẫn đúng, nhưng giờ có thể nói cụ thể hơn: đó là vì **archetype hiện tại lẫn tín hiệu ngành vào tín hiệu tu từ**. Hướng cải thiện khả thi cho một lần triển khai sau (KHÔNG nằm trong phạm vi lần này — xem mục 2):

- Trừ centroid embedding riêng của từng ngành (topic) khỏi embedding từng video trước khi phân cụm, để cô lập trục tu từ khỏi trục nội dung.
- Hoặc chỉ embedding phần câu MANG TÍNH TU TỪ (câu hỏi mở đầu, câu cảm thán) tách riêng khỏi phần mô tả sản phẩm/chủ đề, thay vì embedding toàn bộ hook_text gộp chung.
- Không nên kết luận "archetype clustering không có giá trị" từ kết quả này — chỉ nên kết luận "cách embedding hiện tại (toàn câu, không kiểm soát ngành) không phù hợp để cô lập tín hiệu tu từ".

## 8. Rủi ro đã biết

- Cỡ mẫu mỗi cụm × mỗi ngành có thể nhỏ ở một số ô (giống hạn chế đã nêu ở `hook_type.md` mục 6
  với `food` chỉ 78 video streaming trong nguồn tham khảo) — cần áp `MIN_SAMPLES` như đã làm ở
  taxonomy rule-based, và báo cáo trung thực ô nào không đủ mẫu thay vì ẩn đi.
- k=4 hoặc k=7 đều là lựa chọn tùy ý (không tối ưu bằng silhouette score/elbow method trong lần
  triển khai đầu) — nêu rõ đây là giới hạn phương pháp luận nếu đưa vào bài báo chính thức.
- Đặt tên cụm ở bước 3.5 vẫn có yếu tố chủ quan trong THỨ TỰ áp quy tắc (loại trừ dần) — nhất
  quán với hạn chế đã thừa nhận ở tài liệu tham khảo gốc, cần nêu rõ trong báo cáo, không che giấu.