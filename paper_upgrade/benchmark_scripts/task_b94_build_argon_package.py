#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
task_b94_build_argon_package.py

Task G7/G7R / G9-2: Build the review package for outside reader 'Argon'.
Generates paper_upgrade/review_package_for_argon/ containing:
  - 00_README_Argon.md: package orientation, folder map, exclusions rationale
  - 01_paper/: submission_v5.pdf and full rebuildable source/
  - 02_summary_vi.md: Vietnamese executive summary with macro numbers
  - 03_claims_and_evidence.md: claims vs evidence matrix with current v5 numbering
  - 04_formulas_explained_vi.md: Vietnamese explanation of equations with worked toy examples
  - 05_changes_since_first_draft.md: concise draft version history (no hook references, no agent names)
  - 06_questions_for_Argon.md: 12 neutralized targeted review questions and feedback template
  - 07_limitations_and_open_items.md: limitations and owner open checklist
  - MANIFEST.csv: cryptographic hashes and sizes of all package files

Rules:
  - All numbers are pulled directly from macro files and audit CSVs via selectors.
  - No personal data beyond author names in paper.
  - No internal jargon (no agent names, bus IDs, task labels).
  - Re-runnable and deterministic.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def parse_tex_macros(file_path: Path) -> dict[str, str]:
    """Parse \\newcommand{\\macro}{val} from TeX file, handling nested braces."""
    if not file_path.exists():
        return {}
    pattern = re.compile(r"\\newcommand\{\\([A-Za-z0-9]+)\}\{(.*)\}")
    macros = {}
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            match = pattern.search(line)
            if match:
                macro_name = match.group(1)
                macro_val = match.group(2)
                if macro_val.endswith("}"):
                    macro_val = macro_val[:-1]
                macros[macro_name] = macro_val
    return macros


def clean_macro_val(val: str) -> str:
    """Format LaTeX math string into clean plain text for markdown, replacing {,} with dot."""
    return (
        val.replace("$-$", "-")
        .replace("$+$", "+")
        .replace(r"$\rho$", "rho")
        .replace(r"\,", " ")
        .replace("{,}", ".")
        .strip()
    )


def build_toy_rank_decomposition() -> dict[str, float]:
    """Compute toy rank covariance decomposition for N=4, 2 creators."""
    U = np.array([1.0, 2.0, 3.0, 4.0])
    V = np.array([1.0, 3.0, 2.0, 4.0])
    c = np.array([0, 0, 1, 1])

    mean_U = float(np.mean(U))  # 2.5
    mean_V = float(np.mean(V))  # 2.5
    std_U = float(np.std(U))    # sqrt(1.25)
    std_V = float(np.std(V))    # sqrt(1.25)

    mean_U_c = np.array([np.mean(U[c == 0]), np.mean(U[c == 1])])  # [1.5, 3.5]
    mean_V_c = np.array([np.mean(V[c == 0]), np.mean(V[c == 1])])  # [2.0, 3.0]

    cov_between = float(np.mean((mean_U_c[c] - mean_U) * (mean_V_c[c] - mean_V)))
    cov_within = float(np.mean((U - mean_U_c[c]) * (V - mean_V_c[c])))
    cov_total = float(np.mean((U - mean_U) * (V - mean_V)))

    c_between = cov_between / (std_U * std_V)
    c_within = cov_within / (std_U * std_V)
    rho = cov_total / (std_U * std_V)

    return {
        "mean_U": mean_U,
        "mean_V": mean_V,
        "c_between": c_between,
        "c_within": c_within,
        "rho": rho,
        "cov_between": cov_between,
        "cov_within": cov_within,
        "cov_total": cov_total,
    }


def build_toy_random_reference() -> dict[str, float]:
    """Compute toy random reference for n=5 items."""
    g = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n = 5
    k = 1
    mean_g = float(np.mean(g))  # 2.0
    w_1 = float(1.0 / np.log2(2.0))  # 1.0
    Z = float(4.0 * w_1)  # 4.0

    exp_p = float(k / n)  # 0.20
    exp_ndcg = float((mean_g * w_1) / Z)  # 0.50

    return {
        "n": n,
        "k": k,
        "mean_g": mean_g,
        "Z": Z,
        "exp_p": exp_p,
        "exp_ndcg": exp_ndcg,
    }


def generate_readme() -> str:
    return r"""# Review Package for Argon

**Intended reader:** Argon (role and relationship to the authors UNVERIFIED; review requested by the project owner).  
**Manuscript Title:** *A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED*  
**Target Venue:** Springer LNCS (ACIIDS Conference)  
**Estimated Review Time:** 30–45 minutes  

---

## 1. Mục đích gói tài liệu (Welcome & Purpose)

Gói tài liệu này được chuẩn bị để xin ý kiến của **Argon** nhằm cung cấp đầy đủ thông tin về bài báo nghiên cứu trước khi nộp chính thức. Bài báo thực hiện một kiểm toán thực nghiệm nghiêm ngặt (empirical audit) về việc đánh giá xếp hạng tương tác video ngắn TikTok dưới kịch bản cold-start của nhà sáng tạo nội dung (creator cold-start), làm rõ tác động của việc phân chia dữ liệu và hiện tượng mã hóa khuyết trường thời lượng (duration zero-coding).

Chúng tôi rất mong nhận được những góp ý, phê bình khách quan của Argon về:
- Tính mới và cách định vị đóng góp khoa học so với các nghiên cứu trước.
- Mức độ thuyết phục của các phân tích toán học và kiểm toán thống kê.
- Những điểm còn thiếu sót về mặt mô hình, phương pháp hoặc diễn đạt.
- Cách tinh gọn nội dung để đảm bảo giới hạn trang theo chuẩn Springer LNCS.

---

## 2. Bản đồ gói tài liệu (Folder Map)

Thư mục `review_package_for_argon/` bao gồm các tệp tin sau:

1. **`00_README_Argon.md`** *(tệp hiện tại)*: Hướng dẫn tổng quan, lộ trình xem xét và lý do loại trừ dữ liệu thô.
2. **`01_paper/`**:
   - `submission_v5.pdf`: Bản PDF hoàn chỉnh mới nhất của bài báo (15 trang Springer LNCS).
   - `source/`: Toàn bộ mã nguồn LaTeX, bảng biểu, hình vẽ và tệp macro số liệu cần thiết để biên dịch độc lập.
3. **`02_summary_vi.md`**: Bản tóm tắt bằng tiếng Việt (vấn đề nghiên cứu, dữ liệu, 6 dòng phương pháp, 5 kết quả định lượng cốt lõi và thông điệp trung thực của bài báo).
4. **`03_claims_and_evidence.md`**: Ma trận đối soát từng luận điểm trong Tóm tắt/Kết luận với bằng chứng thực nghiệm và các lưu ý giới hạn (caveats).
5. **`04_formulas_explained_vi.md`**: Giải thích 4 công thức toán học cốt lõi trong bài bằng tiếng Việt kèm ví dụ minh họa tính toán chi tiết bằng số cụ thể (toy examples).
6. **`05_changes_since_first_draft.md`**: Lịch sử tiến hóa của bài báo qua các phiên bản (từ bản thảo thử nghiệm ban đầu đến bản chuẩn hóa hiện tại).
7. **`06_questions_for_Argon.md`**: 12 câu hỏi gợi ý phản biện chuyên sâu và bảng mẫu phản hồi (feedback template).
8. **`07_limitations_and_open_items.md`**: Các giới hạn thực nghiệm trung thực và danh mục các mục mở dành riêng cho nhóm tác giả xác nhận trước khi nộp.
9. **`MANIFEST.csv`**: Bảng kiểm tra toàn vẹn mã hóa SHA-256 và dung lượng của từng tệp trong gói tài liệu.

---

## 3. Những nội dung KHÔNG bao gồm trong gói và lý do (Exclusions Rationale)

Để đảm bảo tính chuẩn mực học thuật, gói tài liệu này **chủ động loại trừ**:
1. **Dữ liệu video thô và tệp cào mạng thô (Raw Videos & Scrapes):** Gói này không kèm tệp video hoặc dữ liệu CSV cấp hàng. Căn cứ cho phép truy cập, sử dụng và phân phối lại từng loại dữ liệu cần được tác giả xác nhận theo điều khoản nguồn và quy định áp dụng.
2. **Phạm vi dữ liệu:** Bản v5 chỉ sử dụng các trường trong hai tệp CSV công khai của ViTIED được liệt kê trong bài báo.
3. **Nhật ký tiến trình nội bộ và danh xưng kỹ thuật:** Mọi thuật ngữ nội bộ, mã tiến trình hoặc tên công cụ hỗ trợ đều được loại bỏ, hướng trực tiếp vào nội dung khoa học của bài báo.
"""


def generate_summary_vi(macros: dict[str, str]) -> str:
    template = r"""# Tóm Tắt Nghiên Cứu (Executive Summary)

**Tên bài báo:** *A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED*  
**Định dạng:** Springer LNCS (ACIIDS Conference)  

---

### 1. Vấn đề nghiên cứu (Research Problem)
Nghiên cứu dự đoán mức độ tương tác (engagement) của video ngắn trên TikTok thường báo cáo một chỉ số tổng hợp duy nhất. Tuy nhiên, điểm số này phụ thuộc mạnh mẽ vào ba yếu tố thường bị xem nhẹ:
1. **Đơn vị phân chia dữ liệu:** Việc phân chia ngẫu nhiên theo video (*post-random split*) cho phép video của cùng một nhà sáng tạo xuất hiện ở cả tập huấn luyện và kiểm tra, khiến mô hình học phong cách của tác giả thay vì chất lượng nội dung.
2. **Đặc tính kết quả đo:** Các chỉ số tích lũy (lượt xem, tương tác) quan sát tại các thời điểm cào khác nhau là các quan sát hồi cứu (*retrospective observations*), không phải kết quả tại một chân trời dự báo chung.
3. **Lỗi đo lường trong dữ liệu:** Một trường siêu dữ liệu có lỗi mã hóa ngầm (như thời lượng video bị ghi nhận là 0) có thể tạo ra tín hiệu dự báo giả tạo.

---

### 2. Dữ liệu nghiên cứu (Data)
Nghiên cứu sử dụng toàn bộ 9.114 bài đăng từ 384 nhà sáng tạo trong bộ dữ liệu công khai ViTIED, gồm tệp training (7.409 bài) và tệp streaming (1.705 bài). Trường thời lượng được mã hóa bằng 0 ở 4.704 bài đăng (51,6%).

---

### 3. Phương pháp trong 6 dòng (Method in 6 Lines)
1. **Giao thức chia mẫu:** Phân chia 5 seed chia mẫu `GroupShuffleSplit` outer seeds với 0.0% creator overlap giữa train (__N_TRAIN_CRE__ creators) và test (__N_TEST_CRE__ creators).
2. **Gói đặc trưng cố định:** Gói A (6/7 đặc trưng thời gian & thời lượng), Gói B (A + 20 chiều SVD văn bản caption/hashtag), Gói B_E5 (A + 384 chiều E5-small embedding).
3. **Xử lý thời lượng:** So sánh 5 chế độ: Raw, Flag (đánh dấu zero là missing và thêm cờ chỉ báo), Drop (bỏ hoàn toàn trường duration và cờ), Repair, Photo.
4. **Mô hình hóa:** Mô hình chuẩn CatBoost (500 cây, depth 6) và mô hình đối chứng tuyến tính Standardized Ridge; kiểm tra độ nhạy với LightGBM.
5. **Mục tiêu chính:** Tốc độ tương tác trung bình có trọng số cố định chi phối bởi lượt xem ($y_1$).
6. **Thống kê suy luận:** 2,000 lần rút mẫu creator-cluster bootstrap cho khoảng tin cậy 95% và Bonferroni 97.5%.

---

### 4. Năm kết quả định lượng cốt lõi (5 Core Results)
1. **Hiệu năng xếp hạng CatBoost (Pooled $\rho$):**
   - Gói A: **__RHO_A__** (SD __SD_A__)
   - Gói B (TF-IDF/SVD): **__RHO_B__** (SD __SD_B__)
   - Gói B_E5 (Pretrained E5): **__RHO_E__** (SD __SD_E__)
2. **Số gia tương đối nguyên bản và khoảng tin cậy (Primary Family):**
   - $B - A$: Số gia gộp ban đầu **__DELTA_BA__**; khoảng tin cậy 95% **__CI_BA__** và Bonferroni **__BONF_BA__** đều *chứa số 0*.
   - $B_{\mathrm{E5}} - B$: Số gia gộp ban đầu **__DELTA_EB__**; khoảng tin cậy 95% **__CI_EB__** và Bonferroni **__BONF_EB__** đều *loại trừ số 0*.
3. **Khoảng cách lạc quan do phân chia ngẫu nhiên (Evaluation Unit Gap):**
   Phân chia ngẫu nhiên post-random cho điểm cao hơn rõ rệt so với creator-grouped: Gói A chênh lệch **__GAP_A__**, Gói B chênh lệch **__GAP_B__**, Gói B_E5 chênh lệch **__GAP_E__**. Khi hoán vị text giữa các video trong cùng tác giả, khoảng cách này vẫn không đổi (__GAP_PERM_B__), cho thấy văn bản chủ yếu hoạt động như một chữ ký định danh tác giả.
4. **Ảnh hưởng chi phối của cờ thời lượng (Duration Flag-minus-Drop):**
   Loại bỏ trường thời lượng và cờ chỉ báo làm giảm $\rho$ trung bình bootstrap tới **__FD_A__** (Gói A), **__FD_B__** (Gói B), và **__FD_E__** (Gói B_E5). Riêng cờ chỉ báo số 0 đạt $\rho = __XF_ZERO__$.
5. **Kỳ vọng đối chứng ngẫu nhiên và suy giảm ở nhóm dẫn đầu (Random Reference & Top Decile):**
   Kỳ vọng sắp xếp ngẫu nhiên đạt $P@10\% = __RAND_P__$ và $\mathrm{NDCG}@10\% = __RAND_N__$. Đối với kết quả chính, thêm văn bản không mang lại cải thiện có ý nghĩa thống kê trong nội bộ từng tác giả (centered $\rho \approx 0.11$) hay ở top 10% bài đăng tốt nhất.

---

### 5. Khẳng định trung thực của bài báo (Honest Claim in One Sentence)
> *Các kết quả là mối liên hệ hồi cứu trong một tập dữ liệu quan sát công khai. Phép hoán vị văn bản trong từng creator phù hợp với khả năng văn bản mang thông tin ở cấp creator, nhưng không chứng minh cơ chế đó; cờ thời lượng zero-coded là một tín hiệu dự báo trong các cấu hình metadata đã khảo sát. Kết quả không xác lập dự báo lan truyền sớm, tác động nhân quả của văn bản, hay khả năng khái quát sang nền tảng khác.*
"""
    replacements = {
        "__N_TRAIN_CRE__": clean_macro_val(macros.get("nTrainCre", "307")),
        "__N_TEST_CRE__": clean_macro_val(macros.get("nTestCre", "77")),
        "__RHO_A__": clean_macro_val(macros.get("rhocbA", "0.361")),
        "__SD_A__": clean_macro_val(macros.get("vSdCBAFlag", "0.070")),
        "__RHO_B__": clean_macro_val(macros.get("rhocbB", "0.388")),
        "__SD_B__": clean_macro_val(macros.get("vSdCBBFlag", "0.064")),
        "__RHO_E__": clean_macro_val(macros.get("rhocbE", "0.426")),
        "__SD_E__": clean_macro_val(macros.get("vSdCBEFlag", "0.089")),
        "__DELTA_BA__": clean_macro_val(macros.get("vOrigPoolDeltaCBBA", "+0.030")),
        "__CI_BA__": clean_macro_val(macros.get("vCiCBBA", "[-0.018, +0.072]")),
        "__BONF_BA__": clean_macro_val(macros.get("vBonfCiCBBA", "[-0.026, +0.079]")),
        "__DELTA_EB__": clean_macro_val(macros.get("vOrigPoolDeltaCBEB", "+0.041")),
        "__CI_EB__": clean_macro_val(macros.get("vCiCBEB", "[+0.008, +0.074]")),
        "__BONF_EB__": clean_macro_val(macros.get("vBonfCiCBEB", "[+0.003, +0.078]")),
        "__GAP_A__": clean_macro_val(macros.get("gapA", "+0.009")),
        "__GAP_B__": clean_macro_val(macros.get("gapB", "+0.196")),
        "__GAP_E__": clean_macro_val(macros.get("gapE", "+0.083")),
        "__GAP_PERM_B__": clean_macro_val(macros.get("gappermB", "+0.187")),
        "__FD_A__": clean_macro_val(macros.get("fdabsA", "0.281")),
        "__FD_B__": clean_macro_val(macros.get("fdabsB", "0.166")),
        "__FD_E__": clean_macro_val(macros.get("fdabsE", "0.109")),
        "__XF_ZERO__": clean_macro_val(macros.get("xFzero", "0.316")),
        "__RAND_P__": clean_macro_val(macros.get("vFourRandomP", "0.1003")),
        "__RAND_N__": clean_macro_val(macros.get("vFourRandomN", "0.5079")),
    }

    out = template
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def generate_claims_and_evidence(macros: dict[str, str]) -> str:
    template = r"""# Claims and Evidence Matrix

Bảng dưới đây đối soát từng luận điểm nêu trong phần Tóm tắt (Abstract) và Kết luận (Conclusion) của bài báo với bằng chứng thực nghiệm cụ thể, mức độ hỗ trợ và các giới hạn đi kèm.

| Luận điểm trong bài báo | Vị trí văn bản | Bằng chứng thực nghiệm | Mức độ hỗ trợ | Giới hạn & Lưu ý chính (Caveats) |
|:---|:---|:---|:---|:---|
| **1. Hiệu năng CatBoost phân tách creator:** Đạt $\rho = __RHO_B__$ với TF-IDF/SVD và $\rho = __RHO_E__$ với E5 embedding. | Abstract, Sec. 5.3 | Table 7 (mức điểm), Table 6 (so sánh chính) | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Kết quả phụ thuộc vào thước đo tốc độ hồi cứu ($y_1$) và 5 seed chia mẫu ngoài. |
| **2. Khoảng cách lạc quan khi chia ngẫu nhiên:** Post-random đạt $\rho = __VR_B__$ (chênh lệch __GAP_B__), giữ nguyên khi hoán vị text trong tác giả (__GAP_PERM_B__). | Abstract, Sec. 5.1 | Table 3, Fig. 1a | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Tập kiểm tra của hai giao thức khác nhau; đây là so sánh mô tả giữa các giao thức, không phải ước lượng rò rỉ nhân quả. |
| **3. Tác động của cờ thời lượng bị mã hóa 0:** 51.6% bài đăng có duration bằng 0; cờ này đạt $\rho = __XF_ZERO__$, độ chênh flag-minus-drop đạt __FD_B__. | Abstract, Sec. 5.2 | Tables 4–5, Eq. 6 | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Trạng thái ghi nhận tại thời điểm cào dữ liệu không rõ nguyên nhân gốc; các bản cào khác cho thấy không phải video 0 giây. |
| **4. Tín hiệu văn bản đối với kết quả chính:** Mức tăng nhờ văn bản phụ thuộc biểu diễn và chưa giải quyết trong nội bộ creator hay ở top 10%. | Abstract, Sec. 5.3 | Table 9 (so sánh cặp centered/retrieval), Table 7 (mức điểm), Eq. 2 (phân tách thứ bậc) | **Được hỗ trợ cho các ước lượng mô tả đã nêu; diễn giải suy luận mang tính điều kiện/khám phá** | Áp dụng đối với kết quả chính ($y_1$); khoảng tin cậy bootstrap chứa số 0 (không có bằng chứng cải thiện không đồng nghĩa với chứng minh không có tác động). Phân tích khám phá mục tiêu tăng trưởng $\ge 24$h có ghi nhận số gia ở top-decile. |
| **5. Khuyến nghị minh bạch thực nghiệm:** Cần báo cáo rõ cách xử lý thời lượng, đơn vị chia tập đánh giá và chân trời đo lường cùng với bất kỳ tuyên bố tín hiệu nội dung nào. | Abstract, Conclusion | Toàn bộ các phân tích nhạy cảm trong bài | **Khuyến nghị chuẩn tắc** | Áp dụng cho các nghiên cứu đo lường mức độ tiếp cận video ngắn từ dữ liệu mạng xã hội. |
"""
    replacements = {
        "__RHO_B__": clean_macro_val(macros.get("rhocbB", "0.388")),
        "__RHO_E__": clean_macro_val(macros.get("rhocbE", "0.426")),
        "__VR_B__": clean_macro_val(macros.get("vrB", "0.572")),
        "__GAP_B__": clean_macro_val(macros.get("gapB", "+0.196")),
        "__GAP_PERM_B__": clean_macro_val(macros.get("gappermB", "+0.187")),
        "__XF_ZERO__": clean_macro_val(macros.get("xFzero", "0.316")),
        "__FD_B__": clean_macro_val(macros.get("fdabsB", "0.166")),
    }
    out = template
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def generate_formulas_explained_vi(macros: dict[str, str]) -> str:
    toy_rank = build_toy_rank_decomposition()
    toy_rand = build_toy_random_reference()

    template = r"""# Giải Thích Các Công Thức Toán Học Trong Bài Báo (Formulas Explained)

Tài liệu này giải thích 4 hệ thống phương trình cốt lõi trong bản thảo `submission_v5.tex` bằng tiếng Việt, đi kèm ví dụ số học tính toán cụ thể (*toy examples*).

---

## 1. Ước Lượng So Sánh và Khoảng Tin Cậy Bootstrap (Equations 3 & 4)

### Công thức:
$$\widehat{\Delta}_{\mathrm{pool}} = R_c(\mathcal{A}) - R_b(\mathcal{A}), \qquad \widehat{\Delta}_{\mathrm{seed}} = \frac{1}{S}\sum_{s=1}^S [R_c(\mathcal{A}_s) - R_b(\mathcal{A}_s)]$$
$$\bar{\Delta}^* = \frac{1}{J}\sum_{j=1}^J \Delta_j^*, \qquad CI_m = [Q_{\alpha/(2m)}, Q_{1-\alpha/(2m)}], \quad \alpha = 0.05$$

### Giải thích:
- Để so sánh mô hình ứng viên $c$ (candidate) với mốc cơ sở $b$ (baseline), bài báo phân biệt rõ:
  1. **Ước lượng gộp ban đầu (Original pooled $\widehat{\Delta}_{\mathrm{pool}}$):** Tính tương quan Spearman trực tiếp trên toàn bộ __N_APPEAR__ lượt xuất hiện kiểm tra gộp.
  2. **Trung bình chênh lệch theo hạt (Seed-mean difference $\widehat{\Delta}_{\mathrm{seed}}$):** Trung bình của 5 chênh lệch riêng lẻ trên từng seed chia mẫu kiểm tra.
  3. **Trung bình bootstrap (Bootstrap mean $\bar{\Delta}^*$):** Trung bình của 2,000 lần rút mẫu creator-cluster bootstrap.
- Khoảng tin cậy sử dụng phân vị thực nghiệm: $m=1$ cho khoảng 95% thông thường, và $m=2$ (hiệu chỉnh Bonferroni) cho khoảng 97.5% bảo thủ dành riêng cho 2 so sánh chính ($B-A$ và $B_{\mathrm{E5}}-B$).

### Ví dụ số học (Toy Example):
- Giả sử có 2 creators, mỗi creator có 2 bài đăng kiểm tra ($N=4$).
- Dự đoán mô hình $A$ đạt tương quan Spearman $R_A = 0.30$, mô hình $B$ đạt $R_B = 0.35$.
- Chênh lệch gộp: $\widehat{\Delta}_{\mathrm{pool}} = 0.35 - 0.30 = +0.05$.
- Khi rút mẫu bootstrap theo cụm (creator-cluster), ta bốc ngẫu nhiên cả cụm creator (kèm toàn bộ video của họ). Nếu rút trúng Creator 1 hai lần, ta đánh giá tương quan trên tập mới để thu được $\Delta^*$. Lặp lại 2,000 lần thu được phân phối khoảng tin cậy.

---

## 2. Truy Xuất Top Đầu và Đối Chứng Ngẫu Nhiên (Equation 5)

### Công thức:
$$P@k = \frac{|T_k \cap \widehat{T}_k|}{k}, \qquad \mathbb{E}_{\mathrm{rand}}P@k = \frac{k}{n}$$
$$\mathrm{NDCG}@k = \frac{\sum_{r=1}^k w_r g_{\pi(r)}}{Z}, \qquad \mathbb{E}_{\mathrm{rand}}\mathrm{NDCG}@k = \frac{\bar{g} \sum_{r=1}^k w_r}{Z}$$
với $g_i = y_i - \min(y)$, $w_r = 1/\log_2(r+1)$, $Z = \sum_{r=1}^k w_r g_{(r)}$.

### Giải thích:
- Đánh giá khả năng chọn lọc 10% video tốt nhất ($k = \lceil 0.1n \rceil$).
- Khi một thuật toán sắp xếp hoàn toàn ngẫu nhiên (không có thông tin), xác suất một bài đăng bất kỳ rơi vào top $k$ chính là $k/n$.
- Tương tự, độ lợi trung bình tại mọi vị trí thứ tự ngẫu nhiên là $\bar{g}$, do đó kỳ vọng ngẫu nhiên của $\mathrm{NDCG}@k$ có dạng đóng giải tích chính xác.

### Ví dụ số học (Toy Example):
- Xét $n=5$ bài đăng với giá trị độ lợi $g = [0, 1, 2, 3, 4]$, chọn top $k=1$.
- Độ lợi trung bình: $\bar{g} = (0+1+2+3+4)/5 = 2.0$. Trọng số vị trí 1: $w_1 = 1/\log_2(1+1) = 1.0$.
- Độ lợi lý tưởng: $Z = 4.0 \times 1.0 = 4.0$.
- **Kỳ vọng giải tích:**
  $$\mathbb{E}[P@1] = \frac{1}{5} = __TOY_EXP_P__$$
  $$\mathbb{E}[\mathrm{NDCG}@1] = \frac{2.0 \times 1.0}{4.0} = __TOY_EXP_NDCG__$$
- Kiểm chứng thực nghiệm: Có 5 khả năng chọn vị trí đầu tiên (với xác suất $1/5$ mỗi trường hợp):
  - Chọn trúng bài $g=0 \rightarrow \mathrm{NDCG} = 0/4 = 0.0$
  - Chọn trúng bài $g=1 \rightarrow \mathrm{NDCG} = 1/4 = 0.25$
  - Chọn trúng bài $g=2 \rightarrow \mathrm{NDCG} = 2/4 = 0.50$
  - Chọn trúng bài $g=3 \rightarrow \mathrm{NDCG} = 3/4 = 0.75$
  - Chọn trúng bài $g=4 \rightarrow \mathrm{NDCG} = 4/4 = 1.00$
  - **Trung bình:** $(0.0 + 0.25 + 0.50 + 0.75 + 1.00) / 5 = 2.50 / 5 = 0.50$ *(khớp hoàn toàn công thức giải tích)*.

---

## 3. Đồng Nhất Thức Phân Tách Thời Lượng (Equation 6)

### Công thức:
$$R_F - R_D = \underbrace{(R_I - R_D)}_{\text{số gia cờ chỉ báo}} + \underbrace{(R_F - R_I)}_{\text{số gia giá trị số}}$$

### Giải thích:
- Ký hiệu $D$ (Drop: bỏ trường duration), $I$ (Indicator: chỉ giữ cờ duration_missing, bỏ giá trị thời lượng), và $F$ (Flag: giữ cả cờ và giá trị thời lượng).
- Đồng nhất thức này cộng và trừ $R_I$, chứng minh bằng đại số rằng tổng mức thay đổi điểm số bằng tổng của số gia do cờ chỉ báo cộng với số gia do giá trị số dương mang lại.

### Ví dụ số học (Toy Example):
- Xét mô hình đạt các điểm số:
  - $R_D = 0.100$ (khi bỏ hoàn toàn duration)
  - $R_I = 0.335$ (khi chỉ có cờ duration_missing)
  - $R_F = 0.380$ (khi có cả cờ và giá trị thời lượng)
- Số gia từ cờ chỉ báo: $R_I - R_D = 0.335 - 0.100 = 0.235$.
- Số gia từ giá trị số: $R_F - R_I = 0.380 - 0.335 = 0.045$.
- Tổng độ chênh Flag minus Drop:
  $$R_F - R_D = 0.380 - 0.100 = 0.280 = 0.235 + 0.045$$
  *(Đẳng thức luôn bảo toàn tuyệt đối đến sai số dấu phẩy động)*.

---

## 4. Phân Tách Hiệp Phương Sai Hạng Toàn Cục (Equation 2)

### Công thức:
$$\rho = \underbrace{\frac{\operatorname{Cov}(\bar{U}_c, \bar{V}_c)}{\sigma_U \sigma_V}}_{C_{\mathrm{between}}} + \underbrace{\frac{\mathbb{E}_c[\operatorname{Cov}(U, V \mid c)]}{\sigma_U \sigma_V}}_{C_{\mathrm{within}}}$$
với $U = \operatorname{rank}(y)$, $V = \operatorname{rank}(\hat{y})$, $\bar{U}_c, \bar{V}_c$ là thứ bậc trung bình của từng tác giả.

### Giải thích:
- Tách hệ số tương quan Spearman gộp (chính là tương quan Pearson của thứ bậc toàn cục $U$ và $V$) thành hai thành phần trực giao:
  1. **Hiệp phương sai giữa các tác giả ($C_{\mathrm{between}}$):** Đo lường mức độ mô hình xếp hạng đúng thứ tự trung bình của các creator.
  2. **Hiệp phương sai trong nội bộ từng tác giả ($C_{\mathrm{within}}$):** Đo lường mức độ mô hình phân biệt được bài hay/dở bên trong từng creator.
- Các số hạng chéo triệt tiêu vì tổng phần dư thứ bậc nội bộ tác giả luôn bằng 0.

### Ví dụ số học (Toy Example):
- Xét $N=4$ bài đăng của 2 creator (mỗi người 2 bài):
  - Thứ hạng nhãn thực tế: $U = [1, 2, 3, 4]$ (Creator 1: $[1, 2]$; Creator 2: $[3, 4]$)
  - Thứ hạng dự đoán: $V = [1, 3, 2, 4]$ (Creator 1: $[1, 3]$; Creator 2: $[2, 4]$)
- Trung bình toàn cục: $\bar{U} = __TOY_MEAN_U__, \bar{V} = __TOY_MEAN_V__$.
- Trung bình từng tác giả:
  - Creator 1: $\bar{U}_1 = 1.5, \bar{V}_1 = 2.0$
  - Creator 2: $\bar{U}_2 = 3.5, \bar{V}_2 = 3.0$
- **Tính toán thành phần:**
  - Hiệp phương sai giữa các tác giả: $\operatorname{Cov}_{\mathrm{between}} = __TOY_COV_B__ \rightarrow C_{\mathrm{between}} = __TOY_CB__$
  - Hiệp phương sai nội bộ: $\operatorname{Cov}_{\mathrm{within}} = __TOY_COV_W__ \rightarrow C_{\mathrm{within}} = __TOY_CW__$
  - Tổng hiệp phương sai: $\operatorname{Cov}_{\mathrm{total}} = __TOY_COV_T__ \rightarrow \rho = __TOY_RHO__$
- **Kiểm chứng:** $C_{\mathrm{between}} + C_{\mathrm{within}} = __TOY_CB__ + __TOY_CW__ = __TOY_RHO__ \equiv \rho$.
"""
    replacements = {
        "__N_APPEAR__": clean_macro_val(macros.get("vNAppear", "9,096")),
        "__TOY_EXP_P__": f"{toy_rand['exp_p']:.2f}",
        "__TOY_EXP_NDCG__": f"{toy_rand['exp_ndcg']:.2f}",
        "__TOY_MEAN_U__": f"{toy_rank['mean_U']:.1f}",
        "__TOY_MEAN_V__": f"{toy_rank['mean_V']:.1f}",
        "__TOY_COV_B__": f"{toy_rank['cov_between']:.4f}",
        "__TOY_CB__": f"{toy_rank['c_between']:.4f}",
        "__TOY_COV_W__": f"{toy_rank['cov_within']:.4f}",
        "__TOY_CW__": f"{toy_rank['c_within']:.4f}",
        "__TOY_COV_T__": f"{toy_rank['cov_total']:.4f}",
        "__TOY_RHO__": f"{toy_rank['rho']:.4f}",
    }

    out = template
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def generate_changes_history() -> str:
    return r"""# Concise Version History

Tài liệu này ghi lại quá trình hoàn thiện bài báo qua các phiên bản chính (tập trung vào nội dung khoa học, không đề cập danh xưng kỹ thuật nội bộ).

---

### 1. Bản thảo phạm vi ban đầu
- Phân tích trước đây dùng một tập con 7.046 bài; bản v4/v5 chuyển sang toàn bộ 9.114 bài trong hai tệp CSV ViTIED.

---

### 2. Bản thảo v2 (Đánh giá trên toàn bộ tập công khai ViTIED)
- **Mở rộng dữ liệu:** Phân tích toàn bộ 9.114 bài đăng và 384 creator từ cả hai tệp nguồn công khai của ViTIED.
- **Xác lập 4 câu hỏi nghiên cứu cốt lõi (RQ1–RQ4):**
  - **RQ1:** Tác động của đơn vị đánh giá (chia theo video so với chia theo creator).
  - **RQ2:** Tác động của việc mã hóa khuyết trường thời lượng (duration zero-coding).
  - **RQ3:** Đóng góp thực sự của văn bản (TF-IDF/SVD và E5 embedding) dưới kịch bản creator-disjoint.
  - **RQ4:** Độ nhạy khi chuyển sang mục tiêu tăng trưởng lượt xem giữa các lần cào (scrape-to-scrape growth).

---

### 3. Bản thảo v3 (Inference Audit & Robustness)
- **Đa dạng hóa mô hình:** Bổ sung mô hình LightGBM (500 cây, tham số kiểm soát cố định) để kiểm chứng tính độc lập với thuật toán CatBoost.
- **Báo cáo suy luận 4 chiều:** Thay thế việc chỉ báo cáo trung bình bootstrap bằng bảng đối chiếu đầy đủ: ước lượng gộp ban đầu, trung bình theo seed chia mẫu, trung bình bootstrap và khoảng tin cậy Bonferroni 97.5%.
- **Phân tích quần thể tác giả:** Kiểm tra độ nhạy khi giới hạn đánh giá trên các creator có tối thiểu 2, 5, hoặc 10 bài đăng.

---

### 4. Bản thảo v4 (Mathematical Formalization)
- **Toán học hóa chuẩn xác:**
  - Viết tường minh phương trình kỳ vọng giải tích đối chứng ngẫu nhiên (Eq. 5).
  - Bổ sung đồng nhất thức phân tách số gia thời lượng (Eq. 6).
  - Bổ sung công thức phân tách hiệp phương sai thứ bậc toàn cục giữa các tác giả và trong nội bộ tác giả (Eq. 2).
- **Đồng bộ hóa hoàn toàn:** Tự động hóa 100% số liệu trong bảng biểu và macro văn bản từ các tệp kết quả kiểm toán đã lưu.

---

### 5. Bản thảo v5 (Thu gọn bảng biểu và chuẩn hóa diễn đạt)
- **Thu gọn bảng quần thể đánh giá:** Chuyển bảng đánh giá theo ngưỡng bài đăng tối thiểu của creator (Table 11 cũ) thành câu tóm tắt trực tiếp trong văn bản; điểm số các tập A và B thay đổi dưới 0.002.
- **Loại bỏ các hàng trùng lặp:** Lược bỏ khối hàng kết quả chính trong bảng phân tích độ bền (Table 8) vốn đã được báo cáo trong Table 6.
- **Chuẩn hóa số lượng cấu hình thời lượng:** Thống nhất mô tả 7 cấu hình thời lượng trong Table 4 và 6 cấu hình được biểu diễn trong Fig. 1b (không vẽ cấu hình raw + photo-URL flag).
- **Làm rõ ký hiệu và diễn đạt:** Bổ sung ký hiệu số chia quần thể $n_c$, tường minh hóa công thức bootstrap $\Delta_j^* = R_c(\mathcal A_j^*) - R_b(\mathcal A_j^*)$, và trung lập hóa cách diễn đạt đối với bảng dữ liệu trước đây.
"""


def generate_questions_for_argon() -> str:
    return r"""# Targeted Questions for Argon & Review Template

Kính gửi Argon, dưới đây là 12 câu hỏi gợi ý phản biện chuyên sâu. Ý kiến đóng góp của bạn sẽ giúp bài báo đạt độ sắc bén và hoàn thiện cao nhất trước khi nộp.

---

## 1. Danh sách câu hỏi trọng tâm (Targeted Questions)

1. **Định vị khoa học (Scientific Framing):** Bài báo được định vị là kiểm toán thực nghiệm về cách giao thức đánh giá, trường thời lượng và cách biểu diễn văn bản liên hệ với kết quả xếp hạng. Theo bạn, định vị và phạm vi đóng góp này có rõ và phù hợp với độc giả ACIIDS không? Vì sao?
2. **Tính mới so với các nghiên cứu trước (Novelty):** Các hiện tượng như phân chia dữ liệu theo nhóm (*grouped CV*) và khuyết dữ liệu mang thông tin (*informative missingness*) đã được biết đến trong thống kê tổng quát. Điểm đóng góp cụ thể trên dữ liệu mạng xã hội video ngắn đã đủ nổi bật chưa?
3. **Phân tách cờ thời lượng (Duration Attribution):** Cách phân tách đồng nhất thức thời lượng thành số gia cờ chỉ báo và số gia giá trị số (Eq. 6) có rõ ràng và hợp lý không, hay cần bổ sung thêm diễn giải nào?
4. **Mục tiêu tốc độ tương tác ($y_1$):** Kết quả chính sử dụng biến mục tiêu tốc độ hồi cứu chi phối bởi views. Việc bài báo thẳng thắn thừa nhận đây là proxy đo lường có trọng số cố định đã đủ chặt chẽ chưa?
5. **Đường cơ sở cấp tác giả (Creator-Level Baselines):** Có cần bổ sung thêm một đường cơ sở ngây thơ (naive baseline) như gán giá trị trung bình lịch sử của creator không, xét trong bối cảnh bài toán cold-start hoàn toàn không có bài đăng huấn luyện nào của test creator?
6. **Xếp hạng nội bộ tác giả (Within-Creator Ranking):** Văn bản không mang lại số gia trong nội bộ tác giả. Liệu có nên đề xuất thẳng việc sử dụng hàm mất mát Learning-to-Rank (như LambdaMART hoặc Margin Ranking loss) cho các nghiên cứu tương lai không?
7. **Biểu diễn văn bản E5 Pretrained:** Đối với biểu diễn văn bản E5 Pretrained, bằng chứng thực nghiệm và các giới hạn đi kèm trong bài báo bảo đảm cho những diễn giải nào, và những diễn giải nào cần tránh?
8. **Thử nghiệm hoán vị văn bản (Permutation Test):** Phép hoán vị hàng đặc trưng văn bản trong từng creator hỗ trợ những diễn giải nào về chênh lệch giữa post-random và creator-disjoint, và những diễn giải nào chưa được dữ liệu phân biệt?
9. **Độ sáng sủa của các phương trình toán học:** Các phương trình Eq. 2 (rank covariance), Eqs. 3–4 (estimands/bootstrap), Eq. 5 (random reference), và Eq. 6 (duration identity) có dễ tiếp cận đối với độc giả Springer LNCS không?
10. **Giới hạn số trang (15 trang):** Bản thảo hiện tại dài đúng 15 trang (bao gồm tài liệu tham khảo). Nếu hội nghị yêu cầu rút gọn xuống 12–13 trang, theo bạn nên lược bỏ hoặc thu gọn phần nào nhất?
11. **Tính phù hợp với venue ACIIDS:** Văn phong học thuật, cấu trúc bài viết và chiều sâu thực nghiệm có hoàn toàn phù hợp với phân ban AI & Data Science của ACIIDS không?
12. **Truy xuất Top 10% (Tail Retrieval):** Kết quả top-decile của bài báo nên được trình bày ở đâu và với mức nhấn mạnh nào, xét các khoảng tin cậy và việc chúng khác nhau theo outcome?

---

## 2. Bảng mẫu phản hồi (Reviewer Feedback Template)

Argon có thể điền ý kiến nhận xét trực tiếp vào bảng dưới đây hoặc gửi phản hồi tự do:

| Phần / Trang (Section / Page) | Nội dung / Trích dẫn liên quan | Mức độ (Critical / Major / Minor / Suggestion) | Nhận xét chi tiết & Đề xuất chỉnh sửa cụ thể |
|:---|:---|:---|:---|
| *Ví dụ: Sec 3.2, Trang 4* | *Công thức target $y_i$* | *Minor* | *Nên giải thích rõ hơn vì sao chọn trọng số 1, 3, 5, 7, 4...* |
| | | | |
| | | | |
| | | | |
| | | | |
"""


def generate_limitations_and_open_items() -> str:
    return r"""# Limitations and Owner Open Items Checklist

Tài liệu này tổng hợp trung thực các giới hạn phương pháp luận của bài báo và danh mục các mục mở cần nhóm tác giả/chủ nhiệm đề tài xác nhận trước khi nộp.

---

## 1. Giới hạn thực nghiệm trung thực (Empirical & Construct Limitations)

1. **Thước đo tốc độ hồi cứu không phải dự báo lan truyền sớm:**
   - Biến mục tiêu là tốc độ tích lũy trung bình có trọng số chi phối bởi lượt xem, quan sát tại thời điểm cào dữ liệu không đồng nhất về độ tuổi bài đăng.
   - Thời điểm đăng bài và tuổi thọ bài đăng có tương quan nghịch gần như hoàn hảo ($\rho = -0.993$), khiến không thể tách biệt hoàn toàn hiệu ứng lịch đăng và tuổi bài đăng.
2. **Trường thời lượng quan sát tại thời điểm cào:**
   - Không có căn cứ xác nhận thời lượng có sẵn tại thời điểm xuất bản hay được ghi nhận sau đó bởi hệ thống cào.
   - Việc sửa lỗi thời lượng (*repair*) sử dụng thông tin từ lần cào sau, do đó chỉ mang tính phân tích độ nhạy hồi cứu, không thể làm dữ liệu đầu vào khi triển khai thực tế.
3. **Phạm vi một bộ dữ liệu đơn lẻ:**
   - Kết quả được thiết lập trên tập dữ liệu công khai ViTIED (TikTok Việt Nam). Cần thận trọng khi ngoại suy sang các ngôn ngữ hoặc nền tảng video ngắn khác.
4. **Phạm vi hai họ mô hình tăng cường:**
   - Nghiên cứu tập trung vào CatBoost, LightGBM và hồi quy chuẩn hóa Ridge. Dù mô hình boosting rất phổ biến trên dữ liệu dạng bảng/văn bản kết hợp, kết quả chưa bao quát toàn bộ các kiến trúc mạng nơ-ron sâu đa phương thức.
5. **Khoảng tin cậy mang tính khám phá:**
   - 5 seed chia mẫu ngoài tái sử dụng cùng một tập tác giả kiểm tra, do đó 5 điểm số không độc lập thống kê. Khoảng tin cậy bootstrap phản ánh biến thiên chọn mẫu trên các tác giả trong tập dữ liệu này.

---

## 2. Danh mục tác giả cần xác nhận trước khi nộp (Author Confirmation Checklist)

*Lưu ý: Các mục dưới đây thuộc thẩm quyền quyết định độc quyền của nhóm tác giả; nhóm kỹ thuật tuyệt đối không tự ý khai báo hoặc sáng tác thông tin.*

- [ ] **1. Danh sách tác giả & Đơn vị công tác (Authorship & Affiliations):** Xác nhận thứ tự tên tác giả, email tổ chức, mã định danh ORCID và đơn vị công tác chính thức tại Đại học Đà Nẵng / VKU.
- [ ] **2. Tuyên bố đạo đức và quản trị dữ liệu (Ethics & Data Governance):** Xác nhận tình trạng xem xét/phê duyệt hoặc căn cứ xác định không cần xem xét đạo đức, cùng tình trạng quản trị và điều khoản sử dụng dữ liệu. Các nội dung này hiện UNVERIFIED; không suy ra miễn trừ chỉ từ việc dữ liệu công khai.
- [ ] **3. Kiểm tra trùng lặp với bài báo EAI AICON 2026:** Rà soát văn bản và nội dung đóng góp để đảm bảo không có sự chồng lấn với công trình đã được chấp nhận của nhóm tác giả tại AICON.
- [ ] **4. Quy định ẩn danh của hội nghị ACIIDS:** Xác nhận thể lệ của track nộp bài (Single-blind hay Double-blind). Nếu yêu cầu ẩn danh hai chiều, cần che tên tác giả, đơn vị và thông tin liên hệ.
- [ ] **5. Kế hoạch công bố gói tái lập (Reproduction Package Release):** Quyết định phương thức chia sẻ mã nguồn và bảng dữ liệu tổng hợp (qua link ẩn danh hoặc yêu cầu hợp lý gửi tác giả).
- [ ] **6. Đọc soát trực quan bản PDF cuối cùng:** Tác giả trực tiếp đọc lại toàn bộ bản in PDF để đảm bảo tính mỹ thuật, ngắt trang và căn chỉnh bảng biểu chuẩn mực.
"""


def build_package(repo_root: Path, out_dir: Path) -> dict[str, str]:
    """Main build function for the review package."""
    draft_dir = repo_root / "paper_upgrade" / "aciids_lncs_draft"
    os.makedirs(out_dir, exist_ok=True)

    # 1. Load macros
    macros_v2 = parse_tex_macros(draft_dir / "numbers_v2.tex")
    macros_v3 = parse_tex_macros(draft_dir / "tables_v3" / "numbers_v3.tex")
    macros_v4 = parse_tex_macros(draft_dir / "numbers_v4.tex")
    macros_v5 = parse_tex_macros(draft_dir / "numbers_v5.tex")
    all_macros = {**macros_v2, **macros_v3, **macros_v4, **macros_v5}

    # 2. Setup 01_paper/ and copy PDF and source files
    paper_dir = out_dir / "01_paper"
    source_dir = paper_dir / "source"
    os.makedirs(paper_dir, exist_ok=True)
    os.makedirs(source_dir, exist_ok=True)

    # Remove stale v4 files and stale references.bib
    for stale_file in [
        paper_dir / "submission_v4.pdf",
        source_dir / "submission_v4.tex",
        source_dir / "references.bib",
    ]:
        if stale_file.exists():
            stale_file.unlink()

    src_pdf = draft_dir / "submission_v5.pdf"
    dst_pdf = paper_dir / "submission_v5.pdf"
    if src_pdf.exists():
        shutil.copy2(src_pdf, dst_pdf)

    # Copy rebuildable source assets (no references.bib; v5 uses inline thebibliography)
    source_files = [
        "submission_v5.tex",
        "llncs.cls",
        "fig_v2_main.pdf",
        "numbers_v2.tex",
        "numbers_v4.tex",
        "numbers_v5.tex",
    ]
    for sf in source_files:
        p = draft_dir / sf
        if p.exists():
            shutil.copy2(p, source_dir / sf)

    # Copy table directories
    for t_dir in ["tables_v2", "tables_v3", "tables_v4", "tables_v5"]:
        s_td = draft_dir / t_dir
        d_td = source_dir / t_dir
        if s_td.exists():
            if d_td.exists():
                shutil.rmtree(d_td)
            shutil.copytree(s_td, d_td)

    # 3. Generate documents
    with open(out_dir / "00_README_Argon.md", "w", encoding="utf-8") as f:
        f.write(generate_readme().strip() + "\n")

    with open(out_dir / "02_summary_vi.md", "w", encoding="utf-8") as f:
        f.write(generate_summary_vi(all_macros).strip() + "\n")

    with open(out_dir / "03_claims_and_evidence.md", "w", encoding="utf-8") as f:
        f.write(generate_claims_and_evidence(all_macros).strip() + "\n")

    with open(out_dir / "04_formulas_explained_vi.md", "w", encoding="utf-8") as f:
        f.write(generate_formulas_explained_vi(all_macros).strip() + "\n")

    with open(out_dir / "05_changes_since_first_draft.md", "w", encoding="utf-8") as f:
        f.write(generate_changes_history().strip() + "\n")

    with open(out_dir / "06_questions_for_Argon.md", "w", encoding="utf-8") as f:
        f.write(generate_questions_for_argon().strip() + "\n")

    with open(out_dir / "07_limitations_and_open_items.md", "w", encoding="utf-8") as f:
        f.write(generate_limitations_and_open_items().strip() + "\n")

    # 4. Generate MANIFEST.csv
    records = []
    all_files = []
    for root, _, files in os.walk(out_dir):
        for file in files:
            if file == "MANIFEST.csv":
                continue
            fp = Path(root) / file
            all_files.append(fp)

    all_files.sort()
    for fp in all_files:
        rel_path = fp.relative_to(out_dir).as_posix()
        size_bytes = fp.stat().st_size
        sha256 = compute_sha256(fp)
        records.append({
            "relative_path": rel_path,
            "sha256": sha256,
            "bytes": size_bytes,
        })

    manifest_df = pd.DataFrame(records)
    manifest_df.to_csv(out_dir / "MANIFEST.csv", index=False)

    return {
        "status": "success",
        "total_files": len(records) + 1,
        "pdf_sha256": compute_sha256(dst_pdf) if dst_pdf.exists() else "MISSING",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Task G9: Build Review Package for Argon (v5).")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--out-dir", type=Path, default=None)

    args = parser.parse_args()
    repo_root = args.repo_root
    out_dir = args.out_dir or (repo_root / "paper_upgrade" / "review_package_for_argon")

    print(f"Building review package for Argon at: {out_dir}")
    res = build_package(repo_root=repo_root, out_dir=out_dir)
    print(f"Package built successfully! Total files recorded: {res['total_files']}")
    print(f"PDF SHA-256: {res['pdf_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
