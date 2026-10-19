# RIVF TikTok Viral Engagement Benchmark & LNCS Manuscript

## 1. Project Overview & Scope
- **Repository:** `D:\HocTap\NCKH_2026\RIVF`
- **Target Venue:** Springer LNCS (ACIIDS / RIVF conference format).
- **Manuscript Source:** `paper_upgrade/aciids_lncs_draft/main_lncs.tex`
- **Compiled PDF:** `paper_upgrade/TEAM_REVISION.pdf` (20 pages, Springer LNCS `llncs.cls`).
- **Core Framing:** Auditable benchmark & negative-results paper on retrospective engagement velocity under creator cold-start constraints. Not early virality forecasting; not causal claims.

## 2. Dataset & Information Budget Taxonomy
- **Dataset:** VN-ViTIED-Hook (7,046 videos, 358 creators; 286/72 train/test across 5 repeated GroupShuffleSplit seeds: 42, 123, 456, 789, 1010; exactly 0% creator overlap).
- **Four Frozen Budgets:**
  - Budget A (6 feats): Publication metadata (duration, post_hour, post_day, cyclic timing).
  - Budget B (26 feats): Budget A + 10 caption + 10 hashtag TF-IDF/SVD components (fit on train fold only).
  - Budget C (20 feats): Budget A + 14 machine-derived opening 5-second hook descriptors (Doubao-Seed 2.0 Mini).
  - Budget D (40 feats): Comprehensive (Budget B + 14 hook descriptors).
- **Strict Quarantine:** Scrape-time platform metrics (`music_nused`, follower counts, total likes) quarantined to prevent leakage.

## 3. Key Quantitative Findings & Target Formulations
- **Primary Target:**
  $y_i = \ln(1 + \min(W_i, q_{99})/\max(T_{\text{exist},i}, 1.0))$ with $W_i = \text{views} + 3\text{likes} + 5\text{comments} + 7\text{shares} + 4\text{saves}$.
  - Note: Empirically views-dominated composite ($\rho = 0.9996$ with unweighted sum due to raw view volume scale).
  - CatBoost Budget D vs B: $\Delta\rho = +0.0466$ (95% CI $[+0.0233, +0.0697]$, Holm $p_{\text{adj}} = 0.0036$).
  - Random Forest Budget D vs B: $\Delta\rho = +0.0378$ (95% CI $[+0.0124, +0.0628]$, Holm $p_{\text{adj}} = 0.0473$).
  - Standardized Ridge (5-fold inner creator-grouped alpha CV + StandardScaler): $\Delta\rho = -0.0008$ (Holm $p_{\text{adj}} = 1.0000$).
- **Top-Decile Divergence (NDCG@Top10%):**
  CatBoost NDCG falls from 0.7323 (Budget B) to 0.7091 (Budget D); Ridge falls from 0.7155 to 0.6974. Global ranking uplift does not transfer to top-tail retrieval.
- **PCA Target Sensitivity (Eq. 3):**
  $y_i^{\text{PCA}} = s_i - \ln(\max(T_{\text{exist},i}, 1.0))$ where $s_i$ is standardized outer-train PC1 score.
  - Correlation with primary target: Pearson $r = 0.8494$, Spearman $\rho = 0.8498$.
  - All 12 paired budget contrasts are statistically non-significant after Holm adjustment (CatBoost D-B $\Delta\rho = +0.0305$, Holm $p_{\text{adj}} = 0.2340$; RF D-B $\Delta\rho = +0.0240$, Holm $p_{\text{adj}} = 0.7754$; Ridge D-B $\Delta\rho = +0.0046$, Holm $p_{\text{adj}} = 1.0000$). Documented in Table 3 of the manuscript.

## 4. Key Reviewer Controls & Diagnostics
- **Permuted Hook Negative Control (50 evaluations: 5 seeds x 10 perms):**
  - Ridge noise delta: $-0.0051 \pm 0.0047$.
  - Random Forest noise delta: $+0.0004 \pm 0.0038$ (nearly 100% of RF gain $+0.0378$ is content signal).
  - CatBoost noise delta: $+0.0055 \pm 0.0064$ (aligned $+0.0466$, net content contrast $+0.0411$).
- **Age Predictability Audit (`AGE_PREDICTABILITY_AUDIT.csv`):**
  Regressing $\ln(T_{\text{exist}})$ from features yields $\rho = 0.0256$ (Budget A), $0.1152$ (Budget B), $0.1225$ (Budget D) for Ridge; CatBoost Budget D $\rho = 0.1775$ ($R^2 < 0.03$, increment $+0.011$ over text). Hook descriptors do not proxy for age.
- **Creator Overlap Optimism Diagnostic:**
  Video-random 5-fold CV yields CatBoost $\rho = 0.5963$ vs. creator-disjoint $\rho = 0.4108$ ($+0.1854$ absolute gap, $45.1\%$ relative optimism when creator overlap is permitted).

## 5. Build & Execution Pipeline
- **One-Click Build:** Run `cmd.exe /c "paper_upgrade\build_and_sync_pdf.bat"` (calls bundled Tectonic compiler, deterministic 2 passes, syncs to `paper_upgrade/TEAM_REVISION.pdf`).
- **CDP Bridge:** Port 9222 (`paper_upgrade/CDP_CONNECTION_STATUS.md`, `read_gemini_panel.mjs`, `send_gemini_task.mjs`).
