---
permalink: aciids/paper-upgrade/review-package-for-argon/04-formulas-explained-vi
title: 04_formulas_explained_vi
type: note
---

# Giải Thích Các Công Thức Toán Học Trong Bài Báo (Formulas Explained)

Tài liệu này giải thích 4 hệ thống phương trình cốt lõi trong bản thảo `submission_v5.tex` bằng tiếng Việt, đi kèm ví dụ số học tính toán cụ thể (*toy examples*).

---

## 1. Ước Lượng So Sánh và Khoảng Tin Cậy Bootstrap (Equations 3 & 4)

### Công thức:
$$\widehat{\Delta}_{\mathrm{pool}} = R_c(\mathcal{A}) - R_b(\mathcal{A}), \qquad \widehat{\Delta}_{\mathrm{seed}} = \frac{1}{S}\sum_{s=1}^S [R_c(\mathcal{A}_s) - R_b(\mathcal{A}_s)]$$
$$\bar{\Delta}^* = \frac{1}{J}\sum_{j=1}^J \Delta_j^*, \qquad CI_m = [Q_{\alpha/(2m)}, Q_{1-\alpha/(2m)}], \quad \alpha = 0.05$$

### Giải thích:
- Để so sánh mô hình ứng viên $c$ (candidate) với mốc cơ sở $b$ (baseline), bài báo phân biệt rõ:
  1. **Ước lượng gộp ban đầu (Original pooled $\widehat{\Delta}_{\mathrm{pool}}$):** Tính tương quan Spearman trực tiếp trên toàn bộ 9.096 lượt xuất hiện kiểm tra gộp.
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
  $$\mathbb{E}[P@1] = \frac{1}{5} = 0.20$$
  $$\mathbb{E}[\mathrm{NDCG}@1] = \frac{2.0 \times 1.0}{4.0} = 0.50$$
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
- Trung bình toàn cục: $\bar{U} = 2.5, \bar{V} = 2.5$.
- Trung bình từng tác giả:
  - Creator 1: $\bar{U}_1 = 1.5, \bar{V}_1 = 2.0$
  - Creator 2: $\bar{U}_2 = 3.5, \bar{V}_2 = 3.0$
- **Tính toán thành phần:**
  - Hiệp phương sai giữa các tác giả: $\operatorname{Cov}_{\mathrm{between}} = 0.5000 \rightarrow C_{\mathrm{between}} = 0.4000$
  - Hiệp phương sai nội bộ: $\operatorname{Cov}_{\mathrm{within}} = 0.5000 \rightarrow C_{\mathrm{within}} = 0.4000$
  - Tổng hiệp phương sai: $\operatorname{Cov}_{\mathrm{total}} = 1.0000 \rightarrow \rho = 0.8000$
- **Kiểm chứng:** $C_{\mathrm{between}} + C_{\mathrm{within}} = 0.4000 + 0.4000 = 0.8000 \equiv \rho$.