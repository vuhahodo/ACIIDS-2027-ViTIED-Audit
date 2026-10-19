---
title: SOTA_PHASE0_VARIANCE_AND_TAIL_DIAGNOSTIC
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/sota-diagnostics/sota-phase0-variance-and-tail-diagnostic
---

# SOTA Phase 0: Variance Decomposition & Tail Concentration Diagnostic

**Date:** 2026-10-19 14:36:10 UTC  
**Universe:** VN-ViTIED-Hook ($N=7,046$ videos, 358 creators, Duration Repaired).

---

## 1. Intraclass Correlation Coefficient (ICC) & Variance Decomposition

One-way random effects ANOVA decomposes total target variance into **Between-Creator variance ($\sigma_u^2$)** and **Within-Creator variance ($\sigma_e^2$)**:
$$\text{ICC} = \frac{\sigma_u^2}{\sigma_u^2 + \sigma_e^2}$$

| Target Definition | ICC | Between-Creator Var (%) | Within-Creator Var (%) | $\sigma_{between}$ | $\sigma_{within}$ |
|---|---:|---:|---:|---:|---:|
| **Primary Target (Velocity proxy)** | **0.7726** | **77.3%** | **22.7%** | 2.0706 | 1.1235 |
| **Log Views (Observed Reach)** | **0.7872** | **78.7%** | **21.3%** | 2.2259 | 1.1573 |
| **Interaction Rate (Interactions / Views)** | **0.4611** | **46.1%** | **53.9%** | 0.0249 | 0.0269 |

### Scientific Interpretation:
1. **Trần lý thuyết của Within-Creator:**
   - Với Primary Target, phần phương sai nội bộ trong cùng creator chiếm **22.7%**, trong khi danh tính creator chiếm **77.3%**.
   - Điều này xác nhận rằng: **Có đủ không gian phương sai nội bộ (within-creator variance)** để tối ưu hóa, nhưng tín hiệu toàn cục giữa các creator vẫn chi phối hơn một nửa.

---

## 2. Top-10% Viral Concentration (Pareto & Tail Structural Audit)

| Metric | Measured Value | Scientific Implication |
|---|---:|---|
| **Tổng số video Top 10%** | 705 / 7,046 | Nhóm video lan truyền cực đoan ($q_{0.90}$) |
| **Creator KHÔNG CÓ video Top 10% nào** | **188 / 358 (52.5%)** | Hơn một nửa số creator không bao giờ chạm tới nhóm viral |
| **Số Creator tạo ra 50% video Top 10%** | **28 / 358 (7.8%)** | Mức độ tập trung cực cao vào số ít creator hàng đầu |
| **Số Creator tạo ra 80% video Top 10%** | **68 / 358 (19.0%)** | Luật Pareto 80/20 rõ rệt |
| **Hệ số Gini phân phối Top 10%** | **0.7727** | Bất bình đẳng phân phối virality cực mạnh |

### Giải thích vì sao Pairwise Loss làm sụp đổ NDCG@Top-10%:
- Vì **52.5% creators không có video nào lọt Top 10%**, nên khi tối ưu hóa Pairwise chỉ trên các cặp trong cùng creator, gradient hoàn toàn **mù về ngưỡng ranh giới tuyệt đối để một video trở nên siêu viral toàn cục**!
- Đây là bằng chứng định lượng tuyệt đối chứng minh: **Bắt buộc phải có thành phần $\mathcal{L}_{tail}$ và $\mathcal{L}_{anchor}$ để neo giữ ranh giới Top 10%!**

---

## 3. Creator Sample Support & Within-Creator Spread ($\sigma_c$)

| Metric | Value |
|---|---:|
| Số Creator có $\ge 5$ video | 347 / 358 (96.9%) |
| Số Creator có $\ge 10$ video | 336 / 358 (93.9%) |
| Số Creator có $\ge 20$ video | 226 / 358 (63.1%) |
| Độ lệch chuẩn nội bộ creator trung bình ($\bar{\sigma}_c$) | 1.0812 |
| Trung vị độ phân tán nội bộ creator (median $\sigma_c$) | 0.9728 |

---

## 4. Kết luận thiết kế cho Giai đoạn 2 & 3:
1. **Thiết kế cổng thích ứng ($g_c$):** Chỉ kích hoạt thành phần $\mathcal{L}_{within}$ mạnh mẽ cho **336 creator có $n_c \ge 10$** và có độ biến động $\sigma_c$ đủ lớn.
2. **Khóa biên đuôi (Tail Anchor):** Ràng buộc $\mathcal{L}_{tail}$ phải tác động lên các cặp liên creator vắt qua ngưỡng phân vị 90 để bảo vệ NDCG@10%.