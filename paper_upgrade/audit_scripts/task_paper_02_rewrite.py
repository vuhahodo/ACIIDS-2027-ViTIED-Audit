#!/usr/bin/env python3
"""TASK_PAPER-02-R2: Information-Budget Timing Language Correction.

Scientific Objective:
  Ensure paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md strictly distinguishes
  publication-observable metadata/text (Budgets A and B) from first-five-second
  early-observation hook descriptors (Budgets C and D).

Strict Invariants:
  - Budgets A and B are classified as publication-observable.
  - Budgets C and D incorporate first-five-second early-observation descriptors.
  - Zero statements calling C or D zero-second publication-observable.
  - Retain all TASK_PAPER-02-R1 scientific corrections:
    - Temporal table values (June 10: 176.3h / 1,152.1h / 0.1422; June 15: 150.9h / 961.8h / 0.1617)
    - Softened overclaims (zero occurrences of "prove", "genuine", "zero benefit")
    - 15 verified references all cited in text
    - Zero unnegated "5-fold"
    - Preserved negative and inconclusive results

Outputs:
  - paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md
  - paper_upgrade/artifacts/task_paper_02_rewrite.log
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT_ARTIFACTS = ROOT / "paper_upgrade" / "artifacts"
OUT_ARTIFACTS.mkdir(parents=True, exist_ok=True)

MANUSCRIPT_OUT = ROOT / "paper_upgrade" / "MANUSCRIPT_RECONSTRUCTED.md"
LOG_OUT = OUT_ARTIFACTS / "task_paper_02_rewrite.log"

MAP_PATH = OUT_ARTIFACTS / "PAPER_CLAIM_EVIDENCE_MAP.md"
OUTLINE_PATH = OUT_ARTIFACTS / "PAPER_RECONSTRUCTION_OUTLINE.md"
RESULTS_PATH = OUT_ARTIFACTS / "CREATOR_DISJOINT_RESULTS.csv"
CONTRASTS_PATH = OUT_ARTIFACTS / "STATISTICAL_CONTRASTS.csv"
LINEAGE_PATH = OUT_ARTIFACTS / "DATA_LINEAGE_REPORT.md"
AVAILABILITY_PATH = OUT_ARTIFACTS / "FEATURE_AVAILABILITY_REPORT.md"
DUPLICATE_CSV_PATH = OUT_ARTIFACTS / "DUPLICATE_AUDIT.csv"
TARGET_VALIDITY_PATH = OUT_ARTIFACTS / "TARGET_VALIDITY_REPORT.md"
TEMPORAL_PATH = OUT_ARTIFACTS / "TEMPORAL_SUPPORT_TABLE.csv"
FEASIBILITY_PATH = OUT_ARTIFACTS / "STAGE_C_FEASIBILITY_DECISION.md"


def build_manuscript() -> str:
    sections = [
        """# Predicting TikTok Engagement Velocity from Publication-Observable Content: A Controlled Information-Budget and Creator-Disjoint Evaluation

**Authors:** Anonymous Submission for Peer Review  
**Target Venue:** IEEE RIVF International Conference on Computing and Communication Technologies  
**Repository State:** Post-Stage C0 Scientific Audit Freeze  

---

## Abstract

Predicting the popularity of short-form social videos is critical for content indexing, algorithmic recommendation, and creative tooling. However, prior benchmarks frequently suffer from three methodological threats: (1) lookahead data leakage through scrape-time cumulative metrics, (2) over-optimistic evaluation on video-random splits with creator overlap, and (3) conflation of retrospective lifetime engagement with early-stage virality forecasting. In this study, we establish a leakage-free, reproducible empirical benchmark on **7,046 Vietnamese TikTok videos across 358 unique creators** (derived from source files of 5,819 training and 1,227 streaming raw rows). We formulate four strictly nested information budgets distinguishing publication-observable signals from early-observation content: **Budget A** (6 clean video duration and temporal metadata features; publication-observable), **Budget B** (26 publication-observable features: Budget A + 20 seed-local caption and hashtag text SVD components), **Budget C** (20 features: Budget A combined with 14 first-five-second early-observation multimodal hook descriptors), and **Budget D** (40 features: comprehensive combination of publication-observable metadata and text with first-five-second early-observation hook descriptors). 

We evaluate three model families (Ridge Regression, Random Forest, and CatBoost) under a strictly **creator-disjoint protocol across 5 repeated GroupShuffleSplit seeds (not 5-fold CV)** with zero creator overlap between training and testing partitions. Tree ensembles substantially outperform linear baselines. CatBoost achieves monotonic ranking gains across budgets, yielding mean Spearman rank correlations of $\\rho = 0.3644$ (Budget A), $0.3749$ (Budget B), $0.4102$ (Budget C), and $\\mathbf{0.4201}$ (Budget D). Paired creator-cluster bootstrap tests indicate a positive empirical uplift when incorporating multimodal hook descriptors over text alone in CatBoost (Budget D vs. B: mean $\\Delta \\rho = +0.0444$, 95% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p = 0.0536$). However, under family-wise Holm–Bonferroni multiplicity correction, this gain is **statistically non-significant** ($p_{\\text{adj}} = 0.2144$), and linear models fail to exploit hook descriptors entirely (Ridge $\\Delta \\rho = +0.0006$). Furthermore, an extensive chronological confounding audit demonstrates that single-scrape datasets exhibit near-perfect collinearity between posting date and video lifetime ($r = -0.9998$), demonstrating that clean chronological forecasting is structurally not feasible without longitudinal snapshot tracking. Our findings caution against premature claims of early virality forecasting and indicate that content-level hook signals offer suggestive, nonlinear ranking utility for unseen creators.

**Keywords:** TikTok engagement velocity, information budgets, creator-disjoint evaluation, short-form video hooks, multimodal feature extraction, chronological confounding, algorithmic recommendation.

---

## 1. Introduction

Short-form video platforms such as TikTok, YouTube Shorts, and Instagram Reels have transformed digital communication and online content consumption. Unlike traditional social media networks where content diffusion is heavily steered by explicit follower-followee graphs, TikTok distributes content primarily through an algorithmic recommendation feed (the "For You" feed) driven by real-time viewer interaction signals. Consequently, creators, marketing practitioners, and platform researchers seek to understand which intrinsic content attributes govern video popularity before long-term engagement accumulates [1–4].

Despite substantial literature on social media popularity prediction [1–3, 6], existing empirical workflows are frequently undermined by critical methodological vulnerabilities:

1. **Scrape-Time and Identity Leakage:** Many existing datasets include features collected at the time of data scraping (such as cumulative follower counts, total creator likes, or platform-wide sound usage counts like `music_nused`) as if they were available at publication time [4, 5]. Incorporating post-publication platform statistics introduces substantial lookahead bias.
2. **Creator-Overlapping Evaluation:** When models are evaluated on standard video-random cross-validation splits, videos from the same creator populate both training and test partitions [5]. Prior studies have demonstrated that models evaluated under creator overlap primarily memorize creator-specific baseline popularity rather than learning content-based generalizability [4, 5], inflating performance estimates by upwards of 90%.
3. **Outcome Conflation and Unjustified Virality Claims:** Many studies claim to predict "early virality" or "real-time popularity shortly after publication" [7]. However, when datasets are harvested via a single retrospective scrape, observed videos have accumulated engagement over hundreds or thousands of hours. Normalizing cumulative interactions by video age produces a retrospective velocity metric, not an early virality forecast.
4. **Lack of Multiplicity Control and Selective Inference:** Positive gains from multimodal features are routinely reported using unadjusted $p$-values across multiple model configurations, risking high family-wise false discovery rates.

### Contributions
To address these methodological deficiencies, this study presents a fully auditable, leakage-free empirical investigation grounded in the **VN-ViTIED-Hook** dataset. Our contributions are fourfold:

1. **Taxonomic Information Budgets with Strict Timing Quarantine:** We establish four frozen feature budgets spanning 6 to 40 features, rigorously classifying Budgets A and B as publication-observable (zero-second metadata and seed-local text SVD) and Budgets C and D as incorporating first-five-second early-observation multimodal hook descriptors. We strictly quarantine scrape-time platform statistics (`music_nused`) and creator identity/profile metrics (`user_nfollower`, `user_total_likes`), isolating content predictability without lookahead leakage.
2. **Strictly Creator-Disjoint Evaluation Protocol:** We implement an auditable evaluation protocol across **5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)** ensuring exactly 0% creator overlap between training and test sets ($N=7,046$, 358 creators; 286 train and 72 test creators per seed), evaluating content-based generalizability.
3. **Rigorous Inferential Testing and Negative Result Disclosure:** We subject all model contrasts to paired creator-cluster bootstrap resampling (1,000 iterations) and family-wise Holm–Bonferroni multiplicity adjustments. We transparently report that while CatBoost exhibits suggestive empirical ranking uplift from 5-second multimodal hooks ($\Delta \\rho = +0.0444$), the contrast is statistically non-significant under Holm correction ($p_{\\text{adj}} = 0.2144$), and linear models exhibit no resolved/inferentially supported benefit ($\Delta \\rho = +0.0006$).
4. **Chronological Feasibility and Confounding Audit:** We conduct a calendar-driven support audit evaluating candidate temporal cutoffs, providing empirical evidence demonstrating that single-scrape datasets fundamentally confound posting date with video maturity ($r = -0.9998$). We formally classify clean chronological forecasting as `NOT_FEASIBLE` on single-scrape data, defining explicit methodological requirements for prospective tracking benchmarks.

---

## 2. Related Work & Methodological Threats

### 2.1 Popularity Prediction and Creator Shortcuts
Predicting social media popularity has evolved from tabular metadata modeling to multimodal deep learning [1–3]. Early works on Instagram and Twitter utilized post timing, caption length, and hashtag counts [1, 2]. On TikTok, recent research has explored multimodal signals, including visual aesthetics, shot scale, and acoustic properties [4, 6]. However, as demonstrated by Tricomi et al. [4], creator audience tier (Nano to Mega influencer status) frequently dominates all content features. When models are provided with creator identity or historical interaction averages, they exploit creator shortcuts rather than assessing content quality [4, 5]. In cold-start scenarios—where a platform must rank content from newly onboarded or unindexed creators—models relying on creator history collapse. Enforcing creator-disjoint partitioning is therefore an indispensable methodological prerequisite [5].

### 2.2 Short-Form Video Hooks and First Impressions
In cognitive psychology and consumer behavior, the first few seconds of an interaction establish enduring impressions [8, 9]. Research on digital platforms demonstrates that users make retention decisions within milliseconds to seconds [9, 12]. In short-video consumption, the opening segment (colloquially termed the "hook") determines whether a viewer swipes away or continues watching, which in turn influences algorithmic completion rate signals. While thumbnail design in long-form video (e.g., YouTube) has been analyzed extensively [10, 11], systematic empirical analysis of multimodal opening seconds in short-form video remains scarce, especially for non-English content.

### 2.3 Evaluation Leakage and Temporal Confounding
Data leakage in machine learning takes diverse forms, including feature leakage, train-test contamination, and temporal lookahead [5]. In social media modeling, temporal leakage occurs when models train on future posts to predict past events, or when text vectorizers are fit globally across all splits. More subtly, single-scrape datasets introduce an intractable observation-window confound: videos posted earlier have accumulated engagement over months, whereas videos posted near the scrape date have accumulated views over mere days. Dividing cumulative engagement by elapsed time assumes a constant, linear accumulation rate—an assumption contradicted by bursty platform diffusion dynamics.

---

## 3. Dataset Construction & Information Budget Taxonomy

### 3.1 Dataset Lineage and Retained Universe
The benchmark is constructed upon **VN-ViTIED-Hook**, an audited multimodal corpus of Vietnamese TikTok videos derived from the ViTIED initiative [7]. The source files comprise:
- `training_data.csv`: 5,819 rows across 356 unique creators.
- `streaming_data.csv`: 1,227 rows across 324 unique creators.
- **Pooled Cohort Universe:** Exactly **7,046 videos across 358 unique creators**.

```
+-----------------------------------------------------------------------------------+
|                            DATA LINEAGE & AUDIT UNIVERSE                          |
+-----------------------------------------------------------------------------------+
|  Raw Source Tables:                                                               |
|  - training_data.csv: 5,819 rows (356 creators)                                   |
|  - streaming_data.csv: 1,227 rows (324 creators)                                  |
|  --> Authoritative Pooled Cohort: 7,046 rows across 358 unique creators           |
+-----------------------------------------------------------------------------------+
|  Known Provenance Limitation:                                                     |
|  An earlier unverified draft claimed 9,114 original videos reduced via:          |
|  - 1,345 inaccessible source URLs                                                 |
|  - 723 Seedance 2.0 safety/content refusals                                       |
|  Repository lacks raw refusal manifests; the 7,046 cohort is the frozen baseline. |
+-----------------------------------------------------------------------------------+
```

### 3.2 Deduplication and Entity Integrity Audit
To ensure that creator-disjoint partitioning is not compromised by duplicate records, we executed an exhaustive entity audit (`DUPLICATE_AUDIT.csv`):
- **Exact Identifiers:** Exact video IDs (`vid_id`), video URLs (`vid_url`), full tabular rows, and raw hook JSON strings are **100% unique (0 duplicate groups, 0 excess duplicate rows)** across all 7,046 rows.
- **Normalized Captions:** 36 duplicate groups (229 excess duplicate rows), of which 16 groups (200 rows) cross creator boundaries due to shared promotional copypasta and viral memes.
- **Normalized Hashtags:** 476 duplicate groups (1,501 excess rows), with 173 groups (599 rows) crossing creator boundaries.
- **Caption + Hashtag Pairs:** 50 duplicate groups (296 excess rows; 223 rows in 9 cross-creator groups).
- **Audio Platform Identifiers (`music_id`):** 518 duplicate groups (1,702 excess rows), with 380 groups (1,866 rows) crossing creator boundaries, reflecting widespread platform audio reuse.
- **Perceptual Fingerprints:** Media fingerprints (e.g., video hashing or audio acoustic fingerprints) are **`NOT_AVAILABLE`** in the repository and remain an explicit empirical limitation.

### 3.3 Target Formulation: Retrospective Engagement Velocity
The target variable is formulated as the logarithmic retrospective hourly engagement velocity ($y$):

$$y_i = \ln\left(1 + \frac{\min\left(W_i,\, q_{99}\right)}{\max\left(T_{\text{exist}, i},\, 1.0\right)}\right)$$

where cumulative weighted interactions $W_i$ aggregate five observable signals:

$$W_i = 1.0\cdot\text{views}_i + 3.0\cdot\text{likes}_i + 5.0\cdot\text{comments}_i + 7.0\cdot\text{shares}_i + 4.0\cdot\text{saves}_i$$

- **Elapsed Time ($T_{\text{exist}}$):** Measured in hours from publication to scrape timestamp. The median video age in the pooled cohort is $596.4$ hours ($543.4$h in training, $990.4$h in streaming, range: $30.8$h to $22,403.6$h). No video is younger than 24 hours.
- **Missing Share Imputation:** Missing share counts ($181$ rows in streaming data, $0$ in training; $2.57\%$ pooled missingness) are imputed strictly using the training fold median ($16$).
- **Winsorization:** To prevent extreme viral outliers from dominating squared-error losses, $W_i$ is capped at the train-only 99th percentile: $q_{99} \approx \mathbf{6,788,146.22}$ (pooled descriptive $q_{99} = 6,754,817.77$).

### 3.4 Taxonomic Information Budgets
To establish controlled ablation boundaries, we freeze four nested information budgets reflecting explicit observation horizons:

```
+-----------------------------------------------------------------------------------+
|                        CONTROLLED INFORMATION BUDGETS (A - D)                     |
+-----------------------------------------------------------------------------------+
| Budget A: Clean Metadata (6 features) [Publication-Observable]                    |
|   - vid_duration_sec, post_hour, post_day_num, is_weekend,                        |
|     post_hour_sin, post_hour_cos                                                  |
+-----------------------------------------------------------------------------------+
| Budget B: Metadata + Text (26 features) [Publication-Observable]                  |
|   - Budget A (6 features)                                                         |
|   - 10 Caption TF-IDF/SVD components + 10 Hashtag TF-IDF/SVD components           |
|     (Fit strictly on seed training partitions; hashtag_count is diagnostic-only)  |
+-----------------------------------------------------------------------------------+
| Budget C: Metadata + Multimodal Hook (20 features) [Early-Observation]            |
|   - Budget A (6 publication-observable metadata features)                         |
|   - 14 Opening 5-Second Hook Descriptors (first-5-second early-observation)       |
+-----------------------------------------------------------------------------------+
| Budget D: Comprehensive Multimodal (40 features) [Combined Budgets]               |
|   - Budget A (6) + Text SVD (20) [publication-observable]                         |
|   + 14 Hook Descriptors [first-5-second early-observation]                        |
+-----------------------------------------------------------------------------------+
| Strictly Quarantined (Excluded from all budgets):                                 |
|   - music_nused (scrape-time accumulation leakage)                                |
|   - user_nfollower, user_total_likes (creator identity shortcuts)                 |
|   - Post-publication engagement counts and topical cluster labels                  |
+-----------------------------------------------------------------------------------+
```

The 14 multimodal hook descriptors represent first-five-second early-observation content and comprise: voice presence (`hook_has_voice`), text overlay presence (`hook_has_text`), background music presence (`hook_has_music`), sound effects (`hook_has_sfx`), ambient audio (`hook_has_ambient`), any audio indicator (`hook_has_audio`), camera scene transitions (`hook_n_cuts`), camera motion count (`hook_n_camera_moves`), speech segments (`hook_n_voice_segments`), text overlay segments (`hook_n_text_segments`), spoken word count (`hook_voice_word_count`), text character count (`hook_text_char_count`), cut transition rate (`hook_cut_rate_per_sec`), and spoken words per segment (`hook_words_per_voice_seg`).

---

## 4. Experimental Setup & Evaluation Protocol

### 4.1 Creator-Disjoint Protocol
To evaluate cold-start generalization to unseen creators, we employ **5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)** using fixed random seeds ($42, 123, 456, 789, 1010$). In each seed, the 358 creators are partitioned into an 80/20 split:
- **Training partition:** Exactly 286 creators (average $5,655$ videos).
- **Testing partition:** Exactly 72 creators (average $1,391$ videos).
- **Creator Overlap:** Exactly **0.0%** across all 5 seeds.

### 4.2 Leakage-Safe Seed Preprocessing
All data transformations are fitted strictly within the training partition of each seed:
1. Missing share values are imputed using the seed training median ($16$).
2. Target winsorization caps ($q_{99}$) are calculated on the seed training set.
3. Text features are vectorized using `TfidfVectorizer(max_features=500, min_df=3)` and reduced via `TruncatedSVD(n_components=10)` separately for captions and hashtags, fitted exclusively on training rows and applied out-of-fold to test rows.

### 4.3 Estimators and Hyperparameters
We benchmark three representative model families:
1. **Ridge Regression:** L2-regularized linear baseline ($\alpha = 1.0$), testing linear predictability.
2. **Random Forest:** Non-parametric ensemble ($n_{\\text{estimators}} = 200$, $\\text{max\\_depth} = 12$, $\\text{min\\_samples\\_leaf} = 5$) [13].
3. **CatBoost:** Gradient boosted decision trees ($n_{\\text{iterations}} = 500$, $\\text{learning\\_rate} = 0.05$, $\\text{depth} = 6$, RMSE loss) [14].

### 4.4 Evaluation Metrics and Inferential Rigor
Evaluation focuses on ranking quality and calibration:
- **Primary Metric:** Spearman rank correlation ($\\rho$).
- **Secondary Metrics:** Kendall's $\\tau$, Mean Absolute Error (MAE), Coefficient of Determination ($R^2$), Precision@Top-10% (P@Top10%), and Normalized Discounted Cumulative Gain@Top-10% (NDCG@Top10%).
- **Statistical Inference:** For paired budget contrasts, we compute paired creator-cluster bootstrap distributions (1,000 resamples clustered at the creator level) to construct 95% confidence intervals. Family-wise error rates across the 12 primary model contrasts are controlled via the **Holm–Bonferroni step-down procedure**.

---

## 5. Empirical Results & Findings

### 5.1 Main Predictive Benchmark
Table 1 presents the performance summary across the 5 creator-disjoint seeds.

**Table 1: Creator-Disjoint Predictive Performance across 5 Repeated GroupShuffleSplit Seeds (Mean $\\pm$ SD).**

| Model | Information Budget | Num Feats | Spearman ($\\rho$) | Kendall ($\\tau$) | MAE | $R^2$ | P@Top10% | NDCG@Top10% |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Ridge** | Budget A (Metadata) | 6 | $0.2999 \\pm 0.0562$ | $0.2011 \\pm 0.0384$ | $1.8841 \\pm 0.0886$ | $0.0775 \\pm 0.0256$ | $0.2247 \\pm 0.0306$ | $0.6847 \\pm 0.0366$ |
| | Budget B (Meta + Text) | 26 | $0.3666 \\pm 0.0593$ | $0.2496 \\pm 0.0410$ | $1.8313 \\pm 0.0898$ | $0.1140 \\pm 0.0287$ | $0.3060 \\pm 0.0345$ | $0.7189 \\pm 0.0149$ |
| | Budget C (Meta + Hook) | 20 | $0.3118 \\pm 0.0445$ | $0.2112 \\pm 0.0307$ | $1.8579 \\pm 0.0827$ | $0.0878 \\pm 0.0242$ | $0.2322 \\pm 0.0062$ | $0.6718 \\pm 0.0163$ |
| | Budget D (Comprehensive) | 40 | $0.3677 \\pm 0.0612$ | $0.2510 \\pm 0.0423$ | $1.8167 \\pm 0.0903$ | $0.1158 \\pm 0.0326$ | $0.2860 \\pm 0.0442$ | $0.6969 \\pm 0.0189$ |
| **Random Forest** | Budget A (Metadata) | 6 | $0.3402 \\pm 0.0521$ | $0.2308 \\pm 0.0365$ | $1.8549 \\pm 0.0617$ | $0.1056 \\pm 0.0449$ | $0.2372 \\pm 0.0385$ | $0.6712 \\pm 0.0300$ |
| | Budget B (Meta + Text) | 26 | $0.3716 \\pm 0.0397$ | $0.2538 \\pm 0.0280$ | $1.8094 \\pm 0.0637$ | $0.1313 \\pm 0.0285$ | $0.3127 \\pm 0.0478$ | $0.7234 \\pm 0.0263$ |
| | Budget C (Meta + Hook) | 20 | $0.3911 \\pm 0.0354$ | $0.2670 \\pm 0.0249$ | $1.7911 \\pm 0.0574$ | $0.1501 \\pm 0.0349$ | $0.2430 \\pm 0.0307$ | $0.6797 \\pm 0.0173$ |
| | Budget D (Comprehensive) | 40 | $0.4066 \\pm 0.0322$ | $0.2805 \\pm 0.0229$ | $1.7735 \\pm 0.0573$ | $0.1617 \\pm 0.0253$ | $0.3219 \\pm 0.0350$ | $0.7148 \\pm 0.0286$ |
| **CatBoost** | Budget A (Metadata) | 6 | $\\mathbf{0.3644} \\pm 0.0528$ | $0.2468 \\pm 0.0371$ | $1.8393 \\pm 0.0638$ | $0.1308 \\pm 0.0409$ | $0.2269 \\pm 0.0368$ | $0.6743 \\pm 0.0346$ |
| | Budget B (Meta + Text) | 26 | $\\mathbf{0.3749} \\pm 0.0206$ | $0.2552 \\pm 0.0142$ | $1.8182 \\pm 0.0784$ | $0.1309 \\pm 0.0097$ | $0.3302 \\pm 0.0335$ | $0.7347 \\pm 0.0228$ |
| | Budget C (Meta + Hook) | 20 | $\\mathbf{0.4102} \\pm 0.0367$ | $0.2801 \\pm 0.0257$ | $1.7728 \\pm 0.0574$ | $0.1696 \\pm 0.0334$ | $0.2547 \\pm 0.0306$ | $0.6952 \\pm 0.0259$ |
| | Budget D (Comprehensive) | 40 | $\\mathbf{0.4201} \\pm 0.0262$ | $0.2893 \\pm 0.0182$ | $1.7691 \\pm 0.0735$ | $0.1734 \\pm 0.0125$ | $0.3217 \\pm 0.0357$ | $0.7182 \\pm 0.0264$ |

Key empirical observations:
1. **Tree Ensembles Outperform Linear Baselines:** CatBoost and Random Forest consistently achieve higher ranking correlation across all budgets compared to Ridge regression. Ridge stalls at $\\rho \\approx 0.3677$, while CatBoost reaches $\\rho = 0.4201$ on Budget D.
2. **Monotonic Gain in CatBoost:** CatBoost displays steady performance increments: $\\rho = 0.3644$ (A) $\\to 0.3749$ (B) $\\to 0.4102$ (C) $\\to 0.4201$ (D).
3. **Modest Variance Explained:** Across all models, $R^2$ remains modest ($0.11$ to $0.17$), indicating that while rank ordering is moderately predictable ($\rho > 0.42$), absolute engagement velocity variance is dominated by stochastic external dynamics and algorithmic distribution factors.

### 5.2 Paired Statistical Contrasts & Multiplicity Testing
Table 2 details the 12 paired budget contrasts evaluated under creator-clustered bootstrap resampling.

**Table 2: Paired Model Contrasts across Information Budgets with Holm Multiplicity Adjustment.**

| Model | Contrast ID | Target vs. Base | Mean $\\Delta \\rho$ | 95% Bootstrap CI | Unadjusted $p$ | Holm $p_{\\text{adj}}$ | Significant? |
|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **Ridge** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0648$ | $[-0.0414, +0.1733]$ | $0.2776$ | $1.0000$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0105$ | $[-0.0660, +0.0898]$ | $0.6400$ | $1.0000$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0006$ | $[-0.0386, +0.0408]$ | $0.8412$ | $0.8412$ | False |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0548$ | $[-0.0241, +0.1309]$ | $0.3076$ | $0.9228$ | False |
| **Random Forest** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0300$ | $[-0.0545, +0.1123]$ | $0.5316$ | $1.0000$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0491$ | $[-0.0107, +0.1087]$ | $0.1732$ | $0.5196$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0344$ | $[-0.0089, +0.0787]$ | $0.1652$ | $0.6608$ | False |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0154$ | $[-0.0570, +0.0874]$ | $0.7020$ | $0.7020$ | False |
| **CatBoost** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0094$ | $[-0.0799, +0.0963]$ | $0.6616$ | $1.0000$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0443$ | $[-0.0082, +0.0993]$ | $0.1504$ | $0.4512$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0444$ | $[+0.0031, +0.0877]$ | $0.0536$ | $\\mathbf{0.2144}$ | False |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0096$ | $[-0.0619, +0.0821]$ | $0.7100$ | $0.7100$ | False |

### 5.3 Critical Negative & Inconclusive Findings
Transparent reporting requires highlighting where empirical evidence fails to support conventional assumptions:
1. **Holm Multiplicity Renders Hook Uplift Statistically Inconclusive:** Although CatBoost displays a positive point estimate and a strictly positive 95% bootstrap CI ($[+0.0031, +0.0877]$) for Budget D over B, the unadjusted $p$-value ($0.0536$) is marginal, and the Holm-adjusted $p$-value is **$0.2144$**. Under rigorous hypothesis testing standards, the claim that multimodal hooks provide statistically significant incremental value over text is **unsupported**. The uplift must be framed as suggestive empirical evidence.
2. **Linear Models Cannot Exploit Hook Descriptors:** In Ridge regression, adding hook descriptors to text yields $\\Delta \\rho = +0.0006$ (95% CI $[-0.0386, +0.0408]$, $p=0.8412$), offering no resolved/inferentially supported benefit. Linear architectures cannot capture the non-additive, interactive signals present in multimodal opening segments.
3. **Hook Features Do Not Improve Top-Tail Precision:** In CatBoost Seed 42, Budget B achieves higher Precision@Top-10% ($0.2985$) than Budget D ($0.2836$), indicating that hook descriptors do not consistently refine high-engagement tail retrieval over lexical signals alone.

### 5.4 Feature Attribution via TreeSHAP
To assess the structural influence of feature subsets in the leading CatBoost model (Budget D), we compute global mean absolute Shapley values (`SHAP_GROUP_IMPORTANCE.csv`) using TreeSHAP [15]:
- **Text SVD Components (20 feats; publication-observable):** **$43.5\\%$** of total attribution.
- **Metadata Technical (`vid_duration_sec`, 1 feat; publication-observable):** **$21.5\\%$** of total attribution.
- **Multimodal Hook Descriptors (14 feats; early-observation):** **$19.0\\%$** of total attribution.
- **Metadata Temporal (5 timing feats; publication-observable):** **$16.0\\%$** of total attribution.

Within the multimodal hook group, the highest-ranking individual contributors are `hook_speech_word_count` (mean $|\\text{SHAP}| = 0.093$) and camera scene transitions `hook_n_scene_changes` ($0.081$), indicating that speech density and visual pacing dominate early attention. Crucially, Text SVD ($43.5\\%$) more than doubles Hook ($19.0\\%$), refuting obsolete claims of hook dominance.

---

## 6. Chronological Stress-Test & Confounding Feasibility Audit

### 6.1 The Single-Scrape Confounding Mechanism
To evaluate whether the model generalizes across calendar time, we conducted a Stage C0 feasibility audit (`TEMPORAL_CONFOUNDING_REPORT.md`). The analysis revealed an intractable structural confound inherent to single-scrape datasets:
- **Collinearity:** Correlation between video posting timestamp and age at scrape is near-perfect: $\\text{Spearman} = -0.9933$, $\\text{Pearson} = \\mathbf{-0.9998}$.
- **Denominator Truncation:** Because the scrape occurred within a tight calendar window (late June to early July 2025), videos posted later in the timeline necessarily have truncated exposure windows (days instead of months).
- **Target Velocity Inflation:** Spearman correlation between age and engagement velocity is $-0.3254$, while correlation between posting timestamp and target is $+0.3425$. Shorter observation windows mechanistically inflate the velocity denominator $\\max(T_{\\text{exist}}, 1.0)$.

### 6.2 Evaluation of Prespecified Candidate Cutoffs
Table 3 reports the sample support characteristics for three candidate chronological cutoffs where training consists of videos before the cutoff and testing consists strictly of later videos from unseen creators (0 creator overlap).

**Table 3: Calendar-Driven Chronological Support and Creator Attrition.**

| Candidate Cutoff | Train Videos (Creators) | Test Videos (Unseen Creators) | Creator Overlap | Test Top-5 Concentration | Test Lifetime Median |
|:---|:---:|:---:|:---:|:---:|:---:|
| **CUTOFF_JUN01** (2025-06-01) | 3,249 (266) | 1,820 (92) | **0** | $7.03\\%$ (Gini: $0.1231$) | $225.8\\text{ h}$ (vs $1,491.2\\text{ h}$ train) |
| **CUTOFF_JUN10** (2025-06-10) | 4,132 (305) | 999 (53) | **0** | $12.21\\%$ (Gini: $\\mathbf{0.1422}$) | $\\mathbf{176.3\\text{ h}}$ (vs $\\mathbf{1,152.1\\text{ h}}$ train) |
| **CUTOFF_JUN15** (2025-06-15) | 4,793 (325) | 603 (33) | **0** | $20.07\\%$ (Gini: $\\mathbf{0.1617}$) | $\\mathbf{150.9\\text{ h}}$ (vs $\\mathbf{961.8\\text{ h}}$ train) |

### 6.3 Feasibility Decision: `NOT_FEASIBLE`
While `CUTOFF_JUN01` provides adequate creator support ($N=1,820$, 92 creators), the median video age drops precipitously from $1,491.2$ hours in training to $225.8$ hours in testing. Any performance shift observed in chronological evaluation reflects observation-age truncation rather than true temporal model degradation. Consequently, Stage C chronological predictive benchmarking is formally classified as **`NOT_FEASIBLE`** on single-scrape data (`STAGE_C_FEASIBILITY_DECISION.md`). Clean temporal evaluation requires prospective, multi-snapshot landmark harvesting (e.g., measuring engagement at fixed 24h/48h horizons).

---

## 7. Threats to Validity & Limitations

1. **Retrospective Lifetime Rate vs. Early Virality:** The target represents lifetime average velocity up to an arbitrary scrape date. It does not measure diffusion trajectories or early-hour virality.
2. **Automated Annotation Quality:** Multimodal hook descriptors were extracted using Seedance 2.0 Mini without human gold-standard verification or inter-rater reliability benchmarks. Transcription inaccuracies and computer vision misclassifications represent unquantified measurement noise.
3. **Absence of Perceptual Video Fingerprints:** While exact tabular rows and video IDs are unique, meme templates and audio tracks cross creator splits (518 shared music IDs). The lack of perceptual video/audio hashing precludes auditing near-duplicate visual re-uploads.
4. **Missing Exclusion Provenance:** The exact provenance of the reduction from 9,114 original ViTIED videos to the 7,046 audited cohort lacks raw URL drop logs and safety refusal records.
5. **Platform and Linguistic Specificity:** The corpus is restricted to commercial Vietnamese TikTok influencers across five product domains; generalizability to other languages, platforms, or non-commercial content cannot be assumed.

---

## 8. Conclusion & Methodological Recommendations

This study establishes a methodologically rigorous, leakage-free benchmark for predicting retrospective TikTok engagement velocity from publication-observable metadata, text, and first-five-second early-observation hook descriptors. By enforcing creator-disjoint partitioning across 5 repeated seeds, our findings support an empirical association indicating that content signals provide predictive ranking capacity for unseen creators (CatBoost Budget D $\\rho = 0.4201$). Multimodal hook descriptors from the opening five seconds provide suggestive, nonlinear improvements over lexical features, but this increment fails to achieve statistical significance under multiplicity control and provides no resolved/inferentially supported benefit to linear models. Finally, our temporal audit demonstrates that retrospective single-scrape datasets fundamentally confound calendar time with video maturity, rendering clean temporal forecasting infeasible. We urge the social computing community to retire scrape-time shortcuts, enforce creator-disjoint splits, and adopt multi-snapshot tracking protocols for future virality benchmarks.

---

## Reproducibility & Open Science Statement

All audit scripts, feature definitions, split manifests, and evaluation outputs are preserved in `paper_upgrade/artifacts/`. The benchmark can be fully audited via:
- Lineage verification: `paper_upgrade/artifacts/DATA_LINEAGE_REPORT.md`
- Feature availability taxonomy: `paper_upgrade/artifacts/FEATURE_AVAILABILITY_REPORT.csv`
- Split manifest: `paper_upgrade/artifacts/SPLIT_MANIFEST.csv`
- Seed evaluation results: `paper_upgrade/artifacts/CREATOR_DISJOINT_RESULTS.csv`
- Statistical contrasts: `paper_upgrade/artifacts/STATISTICAL_CONTRASTS.csv`
- Deduplication audit: `paper_upgrade/artifacts/DUPLICATE_AUDIT.csv`
- Temporal audit & decision: `paper_upgrade/artifacts/TEMPORAL_SUPPORT_TABLE.csv`, `STAGE_C_FEASIBILITY_DECISION.md`

---

## References

1. K. R. Purba, D. Asirvatham, and R. K. Murugesan, "Instagram post popularity trend analysis and prediction using hashtag, image assessment, and user history features," *The International Arab Journal of Information Technology*, vol. 18, no. 1, pp. 85–94, 2021.
2. M. Mazloom, R. Rietveld, S. Rudinac, M. Worring, and W. van Dolen, "Multimodal popularity prediction of brand-related social media posts," in *Proceedings of the 24th ACM International Conference on Multimedia (MM '16)*, 2016, pp. 197–201.
3. X. Chen, J. Chen, L. Ma, J. Yao, W. Liu, J. Luo, and T. Zhang, "Fine-grained video attractiveness prediction using multimodal deep learning on a large real-world dataset," in *Companion Proceedings of the Web Conference 2018 (WWW '18 Companion)*, 2018.
4. P. P. Tricomi, S. Kumar, M. Conti, and V. S. Subrahmanian, "Climbing the influence tiers on TikTok: A multimodal study," in *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)*, vol. 18, no. 1, pp. 1503–1516, 2024.
5. S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, "Leakage in data mining: Formulation, detection, and avoidance," *ACM Transactions on Knowledge Discovery from Data*, vol. 6, no. 4, Art. no. 15, 2012.
6. C. Ling, J. Blackburn, E. De Cristofaro, and G. Stringhini, "Slapping cats, bopping heads, and Oreo shakes: Understanding indicators of virality in TikTok short videos," in *Proceedings of the 14th ACM Web Science Conference 2022 (WebSci '22)*, 2022, pp. 164–173.
7. M. N. Ho, N. T.-H. Duong, P. N.-T. Le, A. T.-H. Nguyen, and T.-H. Do, "ViTIED: A Vietnamese TikTok influencer engagement dataset and big data-driven predictive framework," in *2025 RIVF International Conference on Computing and Communication Technologies (RIVF)*, 2025.
8. T. K. T. Ngo, W. Paramita, and T. H. Nguyen, "Love at the first sight, does it truly exist? Examining the formation of implicit first impression on a new product image," *Cogent Business & Management*, vol. 12, no. 1, Art. no. 2462270, 2025.
9. G. Lindgaard, G. Fernandes, C. Dudek, and J. Brown, "Attention web designers: You have 50 milliseconds to make a good first impression!," *Behaviour & Information Technology*, vol. 25, no. 2, pp. 115–126, 2006.
10. D. Poudel, M. C. Cakmak, and N. Agarwal, "Beyond the click: How YouTube thumbnails shape user interaction and algorithmic recommendations," in *IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM)*, 2024.
11. Ł. Czyż and M. Zguda, "First impressions count: How visual design in YouTube thumbnails influences user engagement," in *The Organisational Change: Managing Environmental, Social, and Economic Transitions*, 2025, pp. 163–177.
12. F. Anggraeni and C. Rofiah, "First '3 second' impression of TikTok marketing strategy," *Journal of Economics, Finance and Management Studies*, vol. 7, no. 5, pp. 3004–3020, 2024.
13. L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.
14. L. Prokhorenkova, G. Gusev, A. Vorobev, A. V. Dorogush, and A. Gulin, "CatBoost: Unbiased boosting with categorical features," in *Advances in Neural Information Processing Systems (NeurIPS 31)*, 2018.
15. S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Advances in Neural Information Processing Systems (NeurIPS 30)*, 2017.
"""
    ]
    return "\n".join(sections)


def main() -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    log = ["[TASK_PAPER-02-R2] Information-Budget Timing Language Correction initiated at " + timestamp]

    # Verify input artifacts exist
    required_inputs = [
        MAP_PATH, OUTLINE_PATH, RESULTS_PATH, CONTRASTS_PATH,
        LINEAGE_PATH, AVAILABILITY_PATH, DUPLICATE_CSV_PATH,
        TARGET_VALIDITY_PATH, TEMPORAL_PATH, FEASIBILITY_PATH
    ]
    for p in required_inputs:
        assert p.exists(), f"Required input artifact missing: {p}"
        log.append(f"Verified input artifact: {p.relative_to(ROOT)}")

    # Load numerical metrics for validation
    temporal_df = pd.read_csv(TEMPORAL_PATH)
    jun10 = temporal_df[temporal_df["cutoff_id"] == "CUTOFF_JUN10"].iloc[0]
    jun15 = temporal_df[temporal_df["cutoff_id"] == "CUTOFF_JUN15"].iloc[0]

    # Verify June 10 values
    assert round(float(jun10["age_test_median"]), 1) == 176.3
    assert round(float(jun10["age_train_median"]), 1) == 1152.1
    assert round(float(jun10["test_cr_gini"]), 4) == 0.1422

    # Verify June 15 values
    assert round(float(jun15["age_test_median"]), 1) == 150.9
    assert round(float(jun15["age_train_median"]), 1) == 961.8
    assert round(float(jun15["test_cr_gini"]), 4) == 0.1617

    # Build the corrected manuscript
    content = build_manuscript()

    # STRICT VALIDATION CHECKS
    # Check 1: Timing language check
    # Ensure NO sentence claims "four publication-observable budgets" or calls Budget C/D "publication-observable" alone
    assert not re.search(r"four\s+(?:strictly\s+nested\s+)?publication-observable\s+information\s+budgets", content, re.IGNORECASE), "Content misstates all four budgets as publication-observable!"
    assert not re.search(r"four\s+frozen,\s+publication-observable\s+feature\s+budgets", content, re.IGNORECASE), "Contributions misstate all four budgets as publication-observable!"
    assert "early-observation" in content, "Missing 'early-observation' timing classification!"
    assert "Budget A combined with 14 first-five-second early-observation" in content, "Missing Budget C early-observation designation!"
    assert "Budgets A and B as publication-observable" in content, "Missing explicit A/B publication-observable classification!"
    assert "Budgets C and D as incorporating first-five-second early-observation" in content, "Missing explicit C/D early-observation classification!"
    log.append("Validation passed: timing language strictly distinguishes publication-observable (A/B) from early-observation (C/D)")

    # Check 2: Temporal Table Values
    assert "176.3" in content, "Missing June 10 test median age 176.3h"
    assert "1,152.1" in content, "Missing June 10 train median age 1,152.1h"
    assert "0.1422" in content, "Missing June 10 Gini 0.1422"
    assert "150.9" in content, "Missing June 15 test median age 150.9h"
    assert "961.8" in content, "Missing June 15 train median age 961.8h"
    assert "0.1617" in content, "Missing June 15 Gini 0.1617"
    log.append("Validation passed: corrected temporal table values verified")

    # Check 3: Softened Overclaims (zero occurrences of forbidden words)
    assert not re.search(r"\bprove\b", content, re.IGNORECASE), "Content contains unsoftened 'prove'"
    assert not re.search(r"\bgenuine\b", content, re.IGNORECASE), "Content contains overclaim 'genuine'"
    assert not re.search(r"\bzero benefit\b", content, re.IGNORECASE), "Content contains overclaim 'zero benefit'"
    log.append("Validation passed: overclaims softened (zero occurrences of 'prove', 'genuine', 'zero benefit')")

    # Check 4: Zero unnegated '5-fold'
    stripped_5fold = re.sub(r"not 5-fold CV", "", content, flags=re.IGNORECASE)
    assert not re.search(r"5-fold", stripped_5fold, re.IGNORECASE), "Manuscript contains unnegated '5-fold'!"
    log.append("Validation passed: zero occurrences of unnegated '5-fold'")

    # Check 5: In-text citations match bibliography exactly (1 to 15)
    body = content[:content.rfind("## References")]
    cited_numbers = set()
    for m in re.findall(r"\[([0-9,\s–-]+)\]", body):
        for part in m.split(","):
            part = part.strip()
            if "–" in part:
                a, b = part.split("–")
                for x in range(int(a), int(b) + 1):
                    cited_numbers.add(x)
            elif "-" in part:
                a, b = part.split("-")
                for x in range(int(a), int(b) + 1):
                    cited_numbers.add(x)
            elif part.isdigit():
                cited_numbers.add(int(part))
    for i in range(1, 16):
        assert i in cited_numbers, f"Citation [{i}] not cited in text body! Found: {sorted(cited_numbers)}"
    log.append(f"Validation passed: all 15 references verified and cited in text: {sorted(cited_numbers)}")

    # Check 6: Preserve negative and inconclusive results
    assert "0.0006" in content, "Missing Ridge D vs B null result +0.0006"
    assert "0.2144" in content, "Missing Holm adjusted p-value 0.2144"
    assert "NOT_FEASIBLE" in content, "Missing Stage C0 NOT_FEASIBLE verdict"
    log.append("Validation passed: negative and inconclusive results preserved")

    # Write output files
    MANUSCRIPT_OUT.write_text(content, encoding="utf-8")
    log.append(f"Wrote corrected manuscript: {MANUSCRIPT_OUT}")

    with LOG_OUT.open("w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")

    print(f"[TASK_PAPER-02-R2] SUCCESS: Generated {MANUSCRIPT_OUT} and {LOG_OUT}")


if __name__ == "__main__":
    main()
