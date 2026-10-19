---
title: PAPER_RECONSTRUCTION_OUTLINE
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/paper-reconstruction-outline
---

# Evidence-Grounded Manuscript Reconstruction Outline (TASK_PAPER-01-R1)

**Document Version:** 1.1 (TASK_PAPER-01-R1 Correction - Post-Stage C0 Gate)  
**Generated (UTC):** `2026-09-30T05:44:46.827142+00:00`  
**Target Venue:** Peer-reviewed Conference / Workshop (e.g. RIVF / CSoNet AI-TECH Revised Submission)  
**Core Framing:** *Retrospective Engagement Velocity Prediction from Publication-Observable Content under Creator-Disjoint Evaluation*

---

## Title & Authorship Framing

- **Recommended Title:** *Predicting TikTok Engagement Velocity from Publication-Observable Content: A Controlled Information-Budget and Creator-Disjoint Evaluation*
- **Alternative Title:** *Beyond Creator Shortcuts: Evaluating Metadata, Lexical, and Early Hook Signals for Video Engagement Velocity on TikTok*
- **Key Rhetorical Shift:** Completely remove claims of 'real-time virality forecasting' and 'causal hook optimization'. Center the paper on rigorous methodology, cold-start generalizability to unseen creators, and controlled information budgets.

---

## Section-by-Section Structural Blueprint

### Abstract
- **Context:** Predicting short-form video popularity is critical for recommendation and creator tooling, but existing benchmarks frequently suffer from data leakage (scrape-time metrics, overlapping creator histories) and under-specified evaluation protocols.
- **Problem Statement:** In real-world cold-start scenarios, models must predict future engagement using strictly publication-observable content for completely unseen creators.
- **Methodology:** We formulate an auditable benchmark on 7,046 Vietnamese TikTok videos across 358 creators (source split: 5,819 training + 1,227 streaming raw rows), defining four frozen, publication-observable information budgets: Budget A (6 clean metadata features), Budget B (+20 seed-local text SVD components), Budget C (+14 first-5-second hook multimodal descriptors), and Budget D (comprehensive 40 features). We enforce strictly creator-disjoint evaluation across 5 repeated GroupShuffleSplit seeds (not 5-fold CV) with zero creator overlap.
- **Key Results:** Tree ensembles substantially outperform linear baselines. CatBoost achieves mean Spearman rank correlations across the 5 seeds of $\rho = 0.3644$ (Budget A), $0.3749$ (Budget B), $0.4102$ (Budget C), and $0.4201$ (Budget D). Incorporating multimodal hook descriptors yields a positive empirical uplift over text alone in CatBoost (Budget D vs B: mean $\Delta \rho = +0.0444$, 95% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p = 0.0536$), though this increment is non-significant after family-wise Holm multiplicity adjustment ($p_{adj} = 0.2144$).
- **Critical Insight:** We conduct an extensive chronological audit revealing that single-scrape datasets exhibit near-perfect collinearity between posting date and video maturity ($r = -0.9998$), demonstrating that clean temporal forecasting is structurally not feasible without prospective landmark tracking.

---

### 1. Introduction
- **1.1 Motivation:** The explosion of short-video platforms (TikTok, Reels, Shorts) and the algorithmic shift toward content-based discovery rather than social graphs.
- **1.2 The Methodological Gap:** Prior studies conflate scrape-time metadata (`music_nused`, cumulative follower counts) with publication-time predictors, evaluate on video-random splits with heavy creator overlap (overestimating performance by $>90\%$), and use arbitrary virality definitions.
- **1.3 Contributions (Four Crisp Bullets):**
  1. *Controlled Information Budgets:* Strict taxonomic quarantine distinguishing zero-second publication metadata (A), lexical signals (B), 5-second audiovisual hook descriptors (C), and quarantined scrape-time leakages.
  2. *Creator-Disjoint Evaluation:* Rigorous evaluation across 5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV; Seeds 42, 123, 456, 789, 1010) ensuring strictly zero creator leakage, isolating genuine content generalizability to unseen creators.
  3. *Inferential Rigor:* Full paired creator-cluster bootstrap confidence intervals and family-wise Holm corrections across all model-budget contrasts.
  4. *Confounding & Temporal Feasibility Audit:* Empirical proof that single-scrape datasets fundamentally confound observation window length with temporal drift, providing methodological guidance for future social media studies.

---

### 2. Dataset Construction & Information Budget Taxonomy
- **2.1 Cohort Extraction & Lineage:** Authoritative cohort of 7,046 videos across 358 unique creators from source raw files (5,819 `training_data.csv` + 1,227 `streaming_data.csv` rows). Exact deduplication audit results: 0 duplicate groups for exact `vid_id`, `vid_url`, `full_row`, and hook JSON (100% unique); normalized captions contain 36 duplicate groups (229 excess duplicate rows; 200 rows in 16 cross-creator groups); normalized hashtags contain 476 duplicate groups (1,501 excess duplicate rows; 599 rows in 173 cross-creator groups); caption-hashtag pairs contain 50 duplicate groups (296 excess rows; 223 rows in 9 cross-creator groups); `music_id` contains 518 duplicate groups (1,702 excess rows; 1,866 rows in 380 cross-creator groups; platform audio reuse); perceptual media fingerprints are `NOT_AVAILABLE` (explicit empirical limitation).
- **2.2 Target Formulation (Engagement Velocity):** Formulation of $y = \log(1 + \min(W, q_{99}) / \max(T_{exist}, 1.0))$ where $W = 1\cdot\text{views} + 3\cdot\text{likes} + 5\cdot\text{comments} + 7\cdot\text{shares} + 4\cdot\text{saves}$. Missing shares ($181$ rows in streaming, $0$ in training; $2.57\%$ pooled missingness) are imputed using train-only median ($16$). Weighted sum is winsorized at the train-only 99th percentile cap ($q_{99} \approx 6,788,146.22$; pooled descriptive p99 is $6,754,817.77$).
- **2.3 Prediction-Time Feature Availability Audit:**
  - *Budget A (Clean Metadata, 6 features):* `vid_duration_sec`, `post_hour`, `post_day_num`, `is_weekend`, `post_hour_sin`, `post_hour_cos`.
  - *Budget B (Metadata + Text, 26 features):* Budget A + 20 seed-local TF-IDF/SVD text components (10 caption SVD + 10 hashtag SVD) fit strictly on seed training partitions. `hashtag_count` retained diagnostic-only.
  - *Budget C (Metadata + Hook, 20 features):* Budget A + 14 multimodal hook descriptors extracted from the first 5 seconds (speech, voice, text overlay, music, ambient, cut count, cut rate, words/segment).
  - *Budget D (Comprehensive, 40 features):* Combination of Budget A (6) + Text SVD (20) + Hook (14).
  - *Quarantined Predictors:* Detailed rationale for excluding `music_nused`, `user_nfollower`, `user_total_likes`, and topic labels.

---

### 3. Experimental Protocol & Statistical Methodology
- **3.1 Evaluation Framework:** 5 repeated creator-disjoint GroupShuffleSplit seeds (Seeds 42, 123, 456, 789, 1010; 80/20 train/test creator split: 286 train creators, 72 test creators per seed, 0 creator overlap; not 5-fold CV).
- **3.2 Leakage-Safe Seed Preprocessing:** Imputation parameters (share median) and winsor caps fit strictly on seed training sets; text TF-IDF vectorizer and TruncatedSVD fit strictly on seed training partitions with zero test leakage.
- **3.3 Estimators:** Ridge Regression (linear baseline), Random Forest, and CatBoost (gradient boosting). Hyperparameters frozen.
- **3.4 Evaluation Metrics:** Primary: Spearman rank correlation ($\rho$); Secondary: Kendall's $\tau$, MAE, $R^2$, Precision@Top-10%, NDCG@Top-10%.
- **3.5 Statistical Inference:** Paired creator-cluster bootstrap (1,000 resamples) for effect sizes and Holm-Bonferroni correction for family-wise error control.

---

### 4. Empirical Results & Findings
- **4.1 Main Predictive Benchmark (Table 2, Figure 2):**
  - Linear models stall around $\rho \approx 0.30 - 0.37$ (Ridge Budget A mean $\rho = 0.2999$, Budget B $0.3666$, Budget C $0.3118$, Budget D $0.3677$) and cannot exploit complex multimodal hook features.
  - Gradient boosted trees (CatBoost) achieve highest overall ranking performance across all budgets: Budget A mean $\rho = 0.3644$ (std: $0.0528$), Budget B mean $\rho = 0.3749$ (std: $0.0206$), Budget C mean $\rho = 0.4102$ (std: $0.0367$), and Budget D mean $\rho = 0.4201$ (std: $0.0262$).
  - Random Forest achieves intermediate performance: Budget A mean $\rho = 0.3402$ (std: $0.0521$), Budget B mean $\rho = 0.3716$ (std: $0.0397$), Budget C mean $\rho = 0.3911$ (std: $0.0354$), and Budget D mean $\rho = 0.4066$ (std: $0.0322$).
- **4.2 Statistical Contrasts & Hypothesis Testing (Table 3):**
  - *Value of Text over Metadata:* Consistent positive gain across models (Ridge: $+0.0648$, RF: $+0.0300$, CatBoost: $+0.0094$).
  - *Incremental Value of Hook (Budget D vs B):* CatBoost shows suggestive gain (mean $\Delta \rho = +0.0444$, 95% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p=0.0536$, Holm $p_{adj}=0.2144$). However, with unadjusted $p=0.0536$ and Holm $p_{adj}=0.2144$, we explicitly state that hook uplift is suggestive but not statistically confirmatory.
  - *Honest Reporting of Negative/Tail Results:* Ridge gains nothing from hook (mean $\Delta \rho = +0.0006$, 95% CI $[-0.0386, +0.0408]$, unadjusted $p=0.8412$). Hook features do not consistently improve Precision@Top-10% over text alone (e.g. CatBoost Seed 42 Budget B P@Top10% = 0.2985 vs Budget D = 0.2836).
- **4.3 Explainability & Feature Group Attribution (Table 4, Figure 3):**
  - SHAP attribution reveals Text SVD as primary driver ($43.5\%$), followed by Metadata Technical ($21.5\%$), Hook Multimodal ($19.0\%$), and Metadata Temporal ($16.0\%$).
  - High speech word count and camera transitions in the first 5 seconds exhibit highest individual hook attribution.

---

### 5. Chronological Stress-Test & Confounding Audit
- **5.1 The Confounding Mechanism:** Demonstrating that single-scrape posting date is near-perfectly collinear with observed age ($r = -0.9998$).
- **5.2 Evaluation of Candidate Cutoffs (Table 5, Figure 4):**
  - June 1, 2025 provides primary descriptive support ($N=1,820$ test videos, 92 unseen creators, 7.03% top-5 concentration, Gini=0.1231, 0 creator overlap).
  - Test video lifetimes drop from months to days (median 225.8h in test), inducing an unavoidable observation-maturity shift.
- **5.3 Classification Decision:** Classifying clean chronological forecasting as `NOT_FEASIBLE` in single-scrape data; establishing prospective landmark requirements for future benchmarks.

---

### 6. Threats to Validity & Limitations
- **6.1 Observation Horizon:** Lack of multi-snapshot longitudinal tracking.
- **6.2 Automated Annotation Reliability:** Hook features derived from automated Seedance 2.0 without human gold-standard validation.
- **6.3 Lexical Specificity:** SVD components capture broad vocabulary patterns but omit deep contextual semantics.
- **6.4 Platform & Cultural Generalizability:** Data restricted to Vietnamese TikTok content across five dominant commercial domains.
- **6.5 Perceptual Video Fingerprints:** Media fingerprints are NOT_AVAILABLE; near-duplicate video/audio matching cannot be performed.

---

### 7. Conclusion & Future Directions
- Summary of findings: Content-based features provide genuine ranking power for unseen creators, but hook gains are modest and linear models fail to leverage them.
- Recommendations for platform researchers: Avoid scrape-time shortcuts, enforce creator disjointness, and control for observation-age confounding.