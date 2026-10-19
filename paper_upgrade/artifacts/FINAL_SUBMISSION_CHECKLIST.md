---
title: FINAL_SUBMISSION_CHECKLIST
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/final-submission-checklist
---

# Final Submission Readiness Checklist (Phase 6 Deliverable)

**Target Manuscript:** `paper_upgrade/aciids_lncs_draft/main_lncs.tex`  
**Compiled Document:** `paper_upgrade/aciids_lncs_draft/main_lncs.pdf`  
**Accepted Prose Specification:** `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md`  
**Authoritative Artifacts:** `paper_upgrade/artifacts/`  
**Auditor / Scientific Lead:** Lead Research Engineer & Scientific Editor  
**Date (UTC):** 2026-10-01  

---

## 1. Compliance Matrix

| Item # | Verification Check | Status | Evidence / Location in Manuscript & Artifacts |
|:---:|:---|:---:|:---|
| 1 | **Zero creator overlap** | **PASS** | Exactly 0.0% overlap across all 5 seeds ($N=7,046$, 358 creators; 286 train / 72 test per seed). Traced to `SPLIT_MANIFEST.csv` and `CREATOR_DISJOINT_RESULTS.csv`. |
| 2 | **No forbidden predictors** | **PASS** | `music_nused`, `log_music_nused`, `music_originality`, `user_nfollower`, `user_total_likes`, `vid_existtime_hrs`, and engagement metrics are strictly quarantined from all budgets (A–D). Traced to `FEATURE_AVAILABILITY_REPORT.csv`. |
| 3 | **No "Viral Score"** | **PASS** | Term is completely absent from manuscript and tables. Outcome is consistently designated "Retrospective Engagement Velocity" ($y$). |
| 4 | **No early-virality claim** | **PASS** | Manuscript explicitly disclaims early virality forecasting; states that single-scrape exposure accumulation measures retrospective lifetime velocity. |
| 5 | **No fixed-horizon claim** | **PASS** | Confirmed: video ages range from 30.8h to 22,403.6h (median 596.4h); fixed-horizon early forecasting is documented as requiring future longitudinal tracking. |
| 6 | **No unsupported bigram/SVD claim** | **PASS** | Text components are strictly 10 caption + 10 hashtag unigram SVD components (500 features, min_df=3) fitted exclusively on training rows. |
| 7 | **No cross-estimator SHAP comparison** | **PASS** | TreeSHAP is reported exclusively for CatBoost Budget D; explicit caveats prohibit cross-model comparisons and causal dominance claims. |
| 8 | **No causal hook claim** | **PASS** | Incremental hook gains are reported as descriptive, non-causal statistical associations; manuscript explicitly disclaims platform or behavioral causality. |
| 9 | **"Strictly nested" corrected** | **PASS** | Replaced with "four controlled information budgets" (or "partially nested") throughout title, abstract, methods, and captions. |
| 10 | **CI/p-value discrepancy audited** | **PASS** | Full audit completed in `INFERENCE_CONSISTENCY_AUDIT.md`. Recomputed via 10,000 creator-cluster bootstrap resamples and 10,000 sign-flip permutations under 12-test Holm control (`STATISTICAL_CONTRASTS_CORRECTED.csv`). |
| 11 | **All Table 1/2 numbers trace to authoritative artifacts** | **PASS** | Table 1 traces to `CREATOR_DISJOINT_RESULTS.csv`; Table 2 traces to `STATISTICAL_CONTRASTS_CORRECTED.csv`. |
| 12 | **Abstract numbers match tables** | **PASS** | Abstract reports CatBoost $\rho$ (0.3644, 0.3749, 0.4102, 0.4201), CatBoost D vs B $\Delta\rho = +0.0452$, CI $[+0.0216, +0.0688]$, $p_{\text{adj}} = 0.0048$, RF $\Delta\rho = +0.0350$, $p_{\text{adj}} = 0.0935$, Ridge $\Delta\rho = +0.0011$, $p_{\text{adj}} = 1.0000$, and exact 7/15 (46.7%) monotonicity count. |
| 13 | **Conclusion numbers match tables** | **PASS** | Conclusion summarizes CatBoost Budget D $\rho = 0.4201$, CatBoost D vs B $\Delta\rho = +0.0452$, $p_{\text{adj}} = 0.0048$, RF $p_{\text{adj}} = 0.0935$, Ridge $p_{\text{adj}} = 1.0000$, and collinearity $r = -0.9998$. |
| 14 | **Target sensitivity described as sensitivity, not validation** | **PASS** | Target audit across `PRIMARY`, `EQUAL_ALL`, and `ENGAGEMENT_ONLY` explicitly notes that descriptive stability does NOT establish construct validity and higher correlations do NOT select a "better" target. |
| 15 | **Contamination filtering not described as elimination** | **PASS** | Section 5.5 states that filtering 10.5% caption/hashtag collisions shifts test support without retraining models on content-cluster-disjoint partitions and does not rule out contamination. Perceptual near-duplicates remain unaudited. |
| 16 | **Chronological NOT_FEASIBLE result correctly interpreted** | **PASS** | Collinearity between post time and video maturity ($r = -0.9998$) structurally confounds temporal shifts with age-truncation shifts, rendering single-scrape chronological forecasting `NOT_FEASIBLE`. |
| 17 | **Every substantive citation checked** | **PASS** | All 15 references verified and literature claims calibrated in `FINAL_CLAIM_CITATION_AUDIT.md`. |
| 18 | **Limitations explicitly retained** | **PASS** | Section 7 retains all 7 comprehensive threats to validity (retrospective target rate, automated annotation quality, absence of perceptual fingerprints, contamination evaluation scope, target construct validity, missing exclusion provenance, platform specificity). |
| 19 | **Future work clearly separated from current evidence** | **PASS** | Section 7.1 outlines 5 future research directions (latent constructs, prospective longitudinal data, external validation, human annotation, raw deep multimodal representations) without running unverified experiments. |
| 20 | **Title accurately reflects actual inputs/methodology** | **PASS** | Title updated to `Auditable Information-Budget Benchmarking for Short-Video Engagement under Creator Cold-Start Constraints` (clean, accurate, avoids implying deep multimodal neural architectures). |
| 21 | **Figures/tables/captions use consistent terminology** | **PASS** | Captions and table labels consistently refer to "controlled information budgets", "retrospective engagement velocity", and descriptive feature attribution. |
| 22 | **No stale numbers from previous pipeline generations** | **PASS** | Zero unverified numbers from obsolete drafts remain. All statistics match Stage B/C frozen outputs. |
| 23 | **Zero overfull boxes > 10pt (Publication Typography)** | **PASS** | Tectonic build of `main_lncs.tex` produced **exactly 0 overfull boxes** (>10pt or overall) in `main_lncs.log`. |

---

## 2. Final Certification

Every mandatory item in Phase 1 through Phase 6 has been audited, cross-verified against machine-readable artifacts, and formally passed. The manuscript is certified as scientifically consistent, evidence-locked, and **submission-ready**.