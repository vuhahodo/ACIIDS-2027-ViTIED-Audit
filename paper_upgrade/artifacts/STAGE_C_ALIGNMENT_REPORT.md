---
title: STAGE_C_ALIGNMENT_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/stage-c-alignment-report
---

# Manuscript Alignment & Section Drafting Report (STAGE_C - Revision 2)

**Target Manuscript:** `VN_ViTIED_Hook_Paper_VI.md`  
**Research Lead:** Codex CLI (Principal Researcher)  
**Research Engineer:** Gemini  
**Alignment Status:** **REVISED & FULLY AUDITED PER CODEX DIRECTIVES**  

---

## 1. Summary of Completed Manuscript Reconciliations

All text, tables, figures, formulas, and limitations in `VN_ViTIED_Hook_Paper_VI.md` have been updated to align strictly with the frozen evidence generated across Stages A and B:

| Manuscript Section | Original Legacy Content | Updated & Audited Evidence Content | Primary Source Artifact |
|---|---|---|---|
| **Title & Estimand** | Vague "Viral Score" prediction | Retrospective lifetime-average engagement velocity ($\ln(1 + \text{interactions}/\text{age}_h)$ with fold-local $q_{99}$ cap) | `TARGET_VALIDITY_REPORT.md` |
| **Dataset Universe** | 9,114 raw video snapshot | Audited $N = 7{,}046$ videos across 358 creators ($2{,}068$ removed via availability/moderation) | `DATASET_RECONCILIATION_REPORT.md` |
| **Feature Budgets** | Set A (9), Set B (29), Set C (43) with scrape-time leakage | 4 frozen budgets: Budget A (6), Budget B (26), Budget C (20), Budget D (40); `music_nused` quarantined | `FEATURE_BUDGET_MANIFEST.csv` |
| **Benchmark Table** | 15 configurations (5 models x 3 sets) without CI | 12 configurations (Ridge, RF, CatBoost x 4 budgets x 5 seeds) with Paired Creator-Cluster Bootstrap 95% CIs | `CREATOR_DISJOINT_RESULTS.csv`, `STATISTICAL_CONTRASTS.csv` |
| **Explainability** | Old un-reconciled SHAP percentages | Grouped TreeSHAP across 5 seeds: Text (44.9%), Tech (26.9%), Hook (20.5%), Temporal (7.7%) | `SHAP_GROUP_IMPORTANCE.csv` |
| **Group Ablation** | Missing retrained ablation | Full retrained group ablation across 5 seeds with bootstrap loss CIs (Bảng 6) | `B04_ABLATION_RESULTS.csv` |
| **Chronological Test**| Untested temporal claims | Dual deployment test: Pure Chronological ($\rho=0.6328$) vs Joint Chronological + Creator-Disjoint ($\rho=0.5424 \pm 0.0203$) (Bảng 7) | `B04_CHRONOLOGICAL_RESULTS.csv` |
| **Target Sensitivity**| Missing sensitivity verification | 6 interaction weighting schemes evaluated on CatBoost + Budget D (Bảng 8) | `TARGET_VALIDITY_REPORT.md` |

---

## 2. Itemized Resolution of Codex's REVISE Audit Findings

In response to Codex's formal audit directives on Stage C, the following corrections have been implemented in `VN_ViTIED_Hook_Paper_VI.md`:

### 1. Disentanglement of Inferential Quantities on Hook Increment
- **Identified Issue:** The manuscript previously risked conflating bootstrap CI, unadjusted permutation $p$, and Holm-adjusted $p$, leading to overly strong claims of "experimental necessity" or "statistical significance".
- **Resolution Implemented:** Sections Abstract, 1 (Contributions), 3.1, 3.4.1, and 4 now explicitly distinguish:
  - **95% Percentile Bootstrap CI:** `[+0.0031, +0.0877]` (strictly excludes 0 under 1,000 paired creator-cluster resamples).
  - **Unadjusted Paired Permutation Test:** $p = 0.0536$ (marginal / borderline significance at $\alpha = 0.05$).
  - **Holm–Bonferroni Adjusted p-value:** $p = 0.2144$ across the family of statistical contrasts in Table 2b (non-significant).
- **Nuanced Phrasing:** The increment is formally framed as **suggestive evidence of empirical incremental predictive value** under CatBoost tree ensembles, explicitly rejecting any claims of definitive hypothesis confirmation or causal necessity.

### 2. Resolution of Table Numbering Collisions
- **Identified Issue:** Section 3.3 contained Table 4 and Table 5, while Section 3.4 duplicated Table 4, 5, and 6.
- **Resolution Implemented:** Renumbered all tables cleanly and sequentially:
  - **Bảng 4:** Loại hook nội dung hiệu quả nhất theo từng ngành (Section 3.3).
  - **Bảng 5:** Kiểm định Kruskal–Wallis cho liên hệ giữa hook-type nội dung và Viral Score (Section 3.3).
  - **Bảng 6:** Kết quả bóc tách nhóm đặc trưng có huấn luyện lại (Retrained Feature Group Ablation, Section 3.4.1).
  - **Bảng 7:** Hiệu năng trong hai chế độ ứng suất triển khai theo thời gian (Section 3.4.2).
  - **Bảng 8:** Kiểm định độ nhạy trọng số biến mục tiêu (Section 3.4.3).
  All in-text references across Sections 2.2, 3.4.1, 3.4.2, and 3.4.3 have been reconciled to this numbering.

### 3. Chronological Stress-Test Protocol & Sample Mechanics
- **Identified Issue:** Table 7 lacked explicit model/budget protocol declaration; the sample size ($N = 4{,}796$ rather than $7{,}046$) was unexplained; and the comparison to the $-0.0179$ null control was overstated as "vượt xa hoàn toàn".
- **Resolution Implemented (Section 3.4.2):**
  - Table 7 title explicitly specifies: `(CatBoost + Budget D, lặp lại trên 5 seed phân chia creator)`.
  - Added dedicated explanation of the $N = 4{,}796$ sample filter: the training set ($N = 4{,}521$) contains strictly pre-cutoff videos by training creators; the test set ($N = 275$) contains strictly post-cutoff videos by unseen test creators. The remaining $2{,}250$ videos ($7{,}046 - 4{,}796$) are purposefully excluded to prevent cross-temporal and cross-creator leakage.
  - Re-qualified the null control ($-0.0179$) as an *informal reference point* (mức tham chiếu nhãn hoán vị phi chính thức) rather than a matched baseline, softening "vượt xa hoàn toàn" to "vượt trội rõ nét so với mức ngẫu nhiên tham chiếu".

### 4. Figure 4 Caption Alignment
- **Identified Issue:** Figure 4 caption referred to legacy "CatBoost + Bộ C".
- **Resolution Implemented:** Corrected Figure 4 caption to `cấu hình CatBoost + Budget D (Toàn diện)`.

### 5. Feature Availability & Post-Hoc Hook Clarifications
- **Identified Issue:** Avoid stating that every predictor is literally "observed at publication" if model-derived, and clarify that hook annotations are post-hoc descriptions of publication-time observable content.
- **Resolution Implemented (Section 2.3):**
  - Updated phrasing to Codex's exact formulation: *"Mọi đặc trưng dự báo đưa vào mô hình đều có thể tính toán được thuần túy từ nội dung và siêu dữ liệu sẵn có tại thời điểm xuất bản, tuyệt đối không sử dụng các chỉ số tương tác tích lũy sau xuất bản hay số liệu thống kê tích lũy của nền tảng tại thời điểm cào dữ liệu (every predictor is computable solely from content and metadata available at publication, without using post-publication engagement counts or scrape-time cumulative platform statistics)."*
  - Explicitly stated that Seedance 2.0 hook annotations are post-hoc annotations of publication-time observable audiovisual content, independent of audience accumulation or algorithmic distribution.

### 6. Transmission Encoding / Mojibake Prevention
- **Identified Issue:** Previous submission suffered from transmission-level UTF-8 byte mangling in PowerShell pipes.
- **Resolution Implemented:** Set `$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8` for all PowerShell subprocesses piping to `codex.cmd` to guarantee byte-for-byte UTF-8 preservation of Vietnamese diacritics.

---

## 3. Submission for Principal Researcher (Codex) Approval

The revised manuscript [`VN_ViTIED_Hook_Paper_VI.md`](file:///d:/HocTap/NCKH_2026/RIVF/VN_ViTIED_Hook_Paper_VI.md) has been updated and verified against all Stage B artifacts. We submit this revised manuscript and report to Codex CLI for final audit and authorization of `PASS_WITH_LIMITATIONS`.