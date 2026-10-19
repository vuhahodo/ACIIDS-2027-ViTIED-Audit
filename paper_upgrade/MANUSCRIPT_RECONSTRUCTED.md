---
title: MANUSCRIPT_RECONSTRUCTED
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/manuscript-reconstructed
---

# Auditable Information-Budget Benchmarking for Short-Video Engagement under Creator Cold-Start Constraints

**Authors:** Anonymous Submission for Peer Review  
**Target Venue:** IEEE RIVF International Conference on Computing and Communication Technologies  
**Repository State:** Post-Stage C0 Scientific Audit Freeze  

---

## Abstract

Predicting the popularity of short-form social videos is critical for content indexing, algorithmic recommendation, and creative tooling. However, prior benchmarks frequently suffer from three methodological threats: (1) lookahead data leakage through scrape-time cumulative metrics, (2) over-optimistic evaluation on video-random splits with creator overlap, and (3) conflation of retrospective lifetime engagement with early-stage virality forecasting. In this study, we establish an audited, leakage-controlled empirical benchmark on **7,046 Vietnamese TikTok videos across 358 unique creators** (derived from source files of 5,819 training and 1,227 streaming raw rows). We formulate four controlled information budgets distinguishing publication-observable signals from early-observation content: **Budget A** (6 clean video duration and temporal metadata features; publication-observable), **Budget B** (26 publication-observable features: Budget A + 20 seed-local caption and hashtag text SVD components), **Budget C** (20 features: Budget A combined with 14 first-five-second early-observation audio, visual, and linguistic hook descriptors), and **Budget D** (40 features: comprehensive combination of publication-observable metadata and text with first-five-second early-observation hook descriptors). 

We evaluate three model families (Ridge Regression, Random Forest, and CatBoost) under a strictly **creator-disjoint protocol across 5 repeated GroupShuffleSplit seeds (not 5-fold CV)** with zero creator overlap between training and testing partitions. Tree ensembles achieved higher mean ranking correlations than Ridge across the evaluated information budgets, with CatBoost yielding mean Spearman rank correlations of $\rho = 0.3644$ (Budget A), $0.3749$ (Budget B), $0.4102$ (Budget C), and $\mathbf{0.4201}$ (Budget D). Paired confirmatory testing using creator-cluster bootstrap intervals and sign-flip permutations under family-wise Holm multiplicity control reveals an estimator-dependent hook effect: CatBoost gains from adding hook descriptors to text (Budget D vs. B: mean $\Delta \rho = +0.0452$, 95% bootstrap CI $[+0.0216, +0.0688]$, permutation $p = 0.0004$, Holm $p_{\text{adj}} = \mathbf{0.0048}$), whereas Random Forest yields a non-significant gain after correction ($\Delta \rho = +0.0350$, $p_{\text{adj}} = 0.0935$) and Ridge resolves no benefit ($\Delta \rho = +0.0011$, $p_{\text{adj}} = 1.0000$). Sensitivity audits further establish that exact caption/hashtag collision filtering (excluding ~10.5% test rows with zero test creator loss) yields non-negative cross-seed Spearman changes for 11/12 model-budget configurations (Ridge D at -0.0011), while target-construct weight sensitivity tests demonstrate that point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across hand-specified interaction weights, though strict monotonic order $D > C > B > A$ holds in exactly 7/15 evaluations (46.7%). Furthermore, an extensive chronological confounding audit demonstrates that single-scrape datasets exhibit near-perfect collinearity between posting date and video lifetime ($r = -0.9998$), demonstrating that clean chronological forecasting is structurally not feasible without longitudinal snapshot tracking. Our findings caution against premature claims of early virality forecasting: incremental gains from opening-second descriptors are strictly estimator-dependent rather than architectural or universal, warranting descriptive interpretation without causal claims.

**Keywords:** TikTok engagement velocity, information budgets, creator-disjoint evaluation, short-form video hooks, multimodal feature extraction, chronological confounding, algorithmic recommendation.

---

## 1. Introduction

Short-form video platforms such as TikTok, YouTube Shorts, and Instagram Reels have transformed digital communication and online content consumption. Unlike traditional social media networks where content diffusion is heavily steered by explicit follower-followee graphs, TikTok distributes content primarily through an algorithmic recommendation feed (the "For You" feed) driven by real-time viewer interaction signals. Consequently, creators, marketing practitioners, and platform researchers seek to understand which intrinsic content attributes govern video popularity before long-term engagement accumulates [1–4].

Despite substantial literature on social media popularity prediction [1–3, 6], existing empirical workflows are frequently undermined by critical methodological vulnerabilities:

1. **Scrape-Time and Identity Leakage:** Many existing datasets include features collected at the time of data scraping (such as cumulative follower counts, total creator likes, or platform-wide sound usage counts like `music_nused`) as if they were available at publication time [4, 5]. Incorporating post-publication platform statistics introduces substantial lookahead bias.
2. **Creator-Overlapping Evaluation:** When models are evaluated on standard video-random cross-validation splits, videos from the same creator populate both training and test partitions [5]. Prior studies have demonstrated that models evaluated under creator overlap primarily memorize creator-specific baseline popularity rather than learning content-based generalizability [4, 5], substantially inflating apparent performance estimates.
3. **Outcome Conflation and Unjustified Virality Claims:** Many studies claim to predict "early virality" or "real-time popularity shortly after publication" [7]. However, when datasets are harvested via a single retrospective scrape, observed videos have accumulated engagement over hundreds or thousands of hours. Normalizing cumulative interactions by video age produces a retrospective velocity metric, not an early virality forecast.
4. **Lack of Multiplicity Control and Selective Inference:** Positive gains from multimodal features are routinely reported using unadjusted $p$-values across multiple model configurations, risking high family-wise false discovery rates.

### Contributions
To address these methodological deficiencies, this study presents a fully auditable, leakage-controlled empirical investigation grounded in the **VN-ViTIED-Hook** dataset. Our contributions are fivefold:

1. **Taxonomic Information Budgets with Strict Timing Quarantine:** We establish four frozen feature budgets spanning 6 to 40 features, rigorously classifying Budgets A and B as publication-observable (zero-second metadata and seed-local text SVD) and Budgets C and D as incorporating first-five-second early-observation audio, visual, and linguistic hook descriptors. We strictly quarantine scrape-time platform statistics (`music_nused`) and creator identity/profile metrics (`user_nfollower`, `user_total_likes`), isolating content predictability without lookahead leakage.
2. **Strictly Creator-Disjoint Evaluation Protocol:** We implement an auditable evaluation protocol across **5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)** ensuring exactly 0% creator overlap between training and test sets ($N=7,046$, 358 creators; 286 train and 72 test creators per seed), evaluating content-based generalizability.
3. **Rigorous Inferential Testing and Estimator-Dependent Hook Effects:** We subject all 12 model-budget contrasts to paired creator-cluster bootstrap confidence intervals (10,000 resamples) and exact creator-level permutation tests (10,000 permutations) under family-wise Holm-Bonferroni multiplicity control. We report that incremental hook gains over text alone are strictly estimator-dependent: linear models resolve no benefit (Ridge $\Delta \rho = +0.0011$, $p_{\text{adj}} = 1.0000$) and Random Forest gains are not statistically resolved after Holm correction ($\Delta \rho = +0.0350$, $p_{\text{adj}} = 0.0935$), whereas CatBoost demonstrates a significant gain ($\Delta \rho = +0.0452$, 95% bootstrap CI $[+0.0216, +0.0688]$, $p_{\text{adj}} = \mathbf{0.0048}$), precluding universal or causal claims of hook efficacy.
4. **Contamination and Target-Construct Sensitivity Audits:** We conduct bounded sensitivity audits showing that ranking estimates were not reduced in 11/12 cross-seed model-budget means after filtering exact normalized caption/hashtag collisions (~10.5% of test support, 0 test creators lost); however, because filtering shifts test support without retraining models on content-cluster-disjoint partitions, this sensitivity does not rule out contamination. Target sensitivity tests further show that relative point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across three interaction-weighting formulations without establishing causal construct validity.
5. **Chronological Feasibility and Confounding Audit:** We conduct a calendar-driven support audit evaluating candidate temporal cutoffs, providing empirical evidence demonstrating that single-scrape datasets fundamentally confound posting date with video maturity ($r = -0.9998$). We formally classify clean chronological forecasting as `NOT_FEASIBLE` on single-scrape data, defining explicit methodological requirements for prospective tracking benchmarks.

---

## 2. Related Work & Methodological Threats

### 2.1 Popularity Prediction and Creator Shortcuts
Predicting social media popularity has evolved from tabular metadata modeling to multimodal deep learning [1–3]. Early works on Instagram and Twitter utilized post timing, caption length, and hashtag counts [1, 2]. On TikTok, recent research has explored multimodal signals, including visual aesthetics, shot scale, and acoustic properties [4, 6]. However, as demonstrated by Tricomi et al. [4], creator audience tier (Nano to Mega influencer status) frequently dominates all content features. When models are provided with creator identity or historical interaction averages, they exploit creator shortcuts rather than assessing content quality [4, 5]. In cold-start scenarios—where a platform must rank content from newly onboarded or unindexed creators—models relying on creator history collapse. Creator-disjoint evaluation is necessary when the intended evaluation setting requires generalization to previously unseen creators [5].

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
The target variable is formulated as the logarithmic retrospective hourly engagement velocity ($):

y_i = \ln\left(1 + \frac{\min(W_i,\, q_{99})}{\max(T_{\\text{exist}, i},\, 1.0)}\right)

where cumulative weighted interactions $ aggregate five observable signals:

W_i = 1.0\cdot\text{views}_i + 3.0\cdot\text{likes}_i + 5.0\cdot\text{comments}_i + 7.0\cdot\text{shares}_i + 4.0\cdot\text{saves}_i

- **Elapsed Time ({\\text{exist}}$):** Measured in hours from publication to scrape timestamp. The median video age in the pooled cohort is .4$ hours (.4 in training, .4 in streaming, range: .8 to ,403.6). No video is younger than 24 hours.
- **Missing Share Imputation:** Missing share counts ($ rows in streaming data, $ in training; .57\%$ pooled missingness) are imputed strictly using the training fold median ($).
- **Winsorization:** To prevent extreme viral outliers from dominating squared-error losses, $ is capped at the train-only 99th percentile: {99} \approx \mathbf{6,788,146.22}$ (pooled descriptive {99} = 6,754,817.77$).

### 3.4 Taxonomic Information Budgets
To establish controlled ablation boundaries, we freeze four controlled information budgets reflecting explicit observation horizons:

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
| Budget C: Metadata + Opening Descriptors (20 features) [Early-Observation]        |
|   - Budget A (6 publication-observable metadata features)                         |
|   - 14 Opening 5-Second Hook Descriptors (first-5-second early-observation)       |
+-----------------------------------------------------------------------------------+
| Budget D: Comprehensive Features (40 features) [Combined Budgets]                 |
|   - Budget A (6) + Text SVD (20) [publication-observable]                         |
|   + 14 Hook Descriptors [first-5-second early-observation]                        |
+-----------------------------------------------------------------------------------+
| Strictly Quarantined (Excluded from all budgets):                                 |
|   - music_nused (scrape-time accumulation leakage)                                |
|   - user_nfollower, user_total_likes (creator identity shortcuts)                 |
|   - Post-publication engagement counts and topical cluster labels                  |
+-----------------------------------------------------------------------------------+
```

The 14 machine-derived hook descriptors represent first-five-second early-observation content and comprise: voice presence (`hook_has_voice`), text overlay presence (`hook_has_text`), background music presence (`hook_has_music`), sound effects (`hook_has_sfx`), ambient audio (`hook_has_ambient`), any audio indicator (`hook_has_audio`), camera scene transitions (`hook_n_cuts`), camera motion count (`hook_n_camera_moves`), speech segments (`hook_n_voice_segments`), text overlay segments (`hook_n_text_segments`), spoken word count (`hook_voice_word_count`), text character count (`hook_text_char_count`), cut transition rate (`hook_cut_rate_per_sec`), and spoken words per segment (`hook_words_per_voice_seg`).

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
2. **Random Forest:** Non-parametric ensemble ($n_{\text{estimators}} = 200$, $\text{max\_depth} = 12$, $\text{min\_samples\_leaf} = 5$) [13].
3. **CatBoost:** Gradient boosted decision trees ($n_{\text{iterations}} = 500$, $\text{learning\_rate} = 0.05$, $\text{depth} = 6$, RMSE loss) [14].

### 4.4 Evaluation Metrics and Inferential Rigor
Evaluation focuses on ranking quality and calibration:
- **Primary Metric:** Spearman rank correlation ($\rho$).
- **Secondary Metrics:** Kendall's $\tau$, Mean Absolute Error (MAE), Coefficient of Determination ($R^2$), Precision@Top-10% (P@Top10%), and Normalized Discounted Cumulative Gain@Top-10% (NDCG@Top10%).
- **Statistical Inference:** For paired budget contrasts, we evaluate the mean paired Spearman difference across the 5 seeds ($T_{\text{obs}}$). We compute 10,000 creator-cluster bootstrap resamples (resampling unique test creators with replacement globally across seeds) to construct 95% percentile confidence intervals. Hypothesis testing evaluates conditionally exchangeable predictions within creator clusters via 10,000 creator-level sign-flip permutations, yielding exact two-sided permutation $p$-values. Family-wise error rate across the complete confirmatory family of 12 contrasts (3 models $\times$ 4 contrasts) is controlled via the step-down Holm-Bonferroni procedure with cumulative maximum monotonicity. As non-parametric procedures, bootstrap intervals and permutation tests operate under distinct mechanics and do not represent direct algebraic inversions.

---

## 5. Empirical Results & Findings

### 5.1 Main Predictive Benchmark
Table 1 presents the performance summary across the 5 creator-disjoint seeds.

**Table 1: Creator-Disjoint Predictive Performance across 5 Repeated GroupShuffleSplit Seeds (Mean $\pm$ SD).**

| Model | Information Budget | Num Feats | Spearman ($\rho$) | Kendall ($\tau$) | MAE | $R^2$ | P@Top10% | NDCG@Top10% |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Ridge** | Budget A (Metadata) | 6 | $0.2999 \pm 0.0562$ | $0.2011 \pm 0.0384$ | $1.8841 \pm 0.0886$ | $0.0775 \pm 0.0256$ | $0.2247 \pm 0.0306$ | $0.6847 \pm 0.0366$ |
| | Budget B (Meta + Text) | 26 | $0.3666 \pm 0.0593$ | $0.2496 \pm 0.0410$ | $1.8313 \pm 0.0898$ | $0.1140 \pm 0.0287$ | $0.3060 \pm 0.0345$ | $0.7189 \pm 0.0149$ |
| | Budget C (Meta + Hook) | 20 | $0.3118 \pm 0.0445$ | $0.2112 \pm 0.0307$ | $1.8579 \pm 0.0827$ | $0.0878 \pm 0.0242$ | $0.2322 \pm 0.0062$ | $0.6718 \pm 0.0163$ |
| | Budget D (Comprehensive) | 40 | $0.3677 \pm 0.0612$ | $0.2510 \pm 0.0423$ | $1.8167 \pm 0.0903$ | $0.1158 \pm 0.0326$ | $0.2860 \pm 0.0442$ | $0.6969 \pm 0.0189$ |
| **Random Forest** | Budget A (Metadata) | 6 | $0.3402 \pm 0.0521$ | $0.2308 \pm 0.0365$ | $1.8549 \pm 0.0617$ | $0.1056 \pm 0.0449$ | $0.2372 \pm 0.0385$ | $0.6712 \pm 0.0300$ |
| | Budget B (Meta + Text) | 26 | $0.3716 \pm 0.0397$ | $0.2538 \pm 0.0280$ | $1.8094 \pm 0.0637$ | $0.1313 \pm 0.0285$ | $0.3127 \pm 0.0478$ | $0.7234 \pm 0.0263$ |
| | Budget C (Meta + Hook) | 20 | $0.3911 \pm 0.0354$ | $0.2670 \pm 0.0249$ | $1.7911 \pm 0.0574$ | $0.1501 \pm 0.0349$ | $0.2430 \pm 0.0307$ | $0.6797 \pm 0.0173$ |
| | Budget D (Comprehensive) | 40 | $0.4066 \pm 0.0322$ | $0.2805 \pm 0.0229$ | $1.7735 \pm 0.0573$ | $0.1617 \pm 0.0253$ | $0.3219 \pm 0.0350$ | $0.7148 \pm 0.0286$ |
| **CatBoost** | Budget A (Metadata) | 6 | $\mathbf{0.3644} \pm 0.0528$ | $0.2468 \pm 0.0371$ | $1.8393 \pm 0.0638$ | $0.1308 \pm 0.0409$ | $0.2269 \pm 0.0368$ | $0.6743 \pm 0.0346$ |
| | Budget B (Meta + Text) | 26 | $\mathbf{0.3749} \pm 0.0206$ | $0.2552 \pm 0.0142$ | $1.8182 \pm 0.0784$ | $0.1309 \pm 0.0097$ | $0.3302 \pm 0.0335$ | $0.7347 \pm 0.0228$ |
| | Budget C (Meta + Hook) | 20 | $\mathbf{0.4102} \pm 0.0367$ | $0.2801 \pm 0.0257$ | $1.7728 \pm 0.0574$ | $0.1696 \pm 0.0334$ | $0.2547 \pm 0.0306$ | $0.6952 \pm 0.0259$ |
| | Budget D (Comprehensive) | 40 | $\mathbf{0.4201} \pm 0.0262$ | $0.2893 \pm 0.0182$ | $1.7691 \pm 0.0735$ | $0.1734 \pm 0.0125$ | $0.3217 \pm 0.0357$ | $0.7182 \pm 0.0264$ |

Key empirical observations:
1. **Tree Ensembles Achieve Higher Mean Ranking Correlations Than Linear Baselines:** CatBoost and Random Forest consistently achieve higher ranking correlation across all budgets compared to Ridge regression. Ridge reaches $\rho = 0.3677$ on Budget D, while CatBoost reaches $\rho = 0.4201$.
2. **Monotonic Gain in CatBoost:** CatBoost displays steady performance increments: $\rho = 0.3644$ (A) $\to 0.3749$ (B) $\to 0.4102$ (C) $\to 0.4201$ (D).
3. **Modest Variance Explained:** Across all models, $R^2$ remains modest ($0.11$ to $0.17$), indicating that while rank ordering is moderately predictable ($\rho > 0.42$), absolute engagement velocity variance is dominated by stochastic external dynamics and algorithmic distribution factors.

### 5.2 Paired Statistical Contrasts & Multiplicity Testing
Table 2 details the 12 paired budget contrasts evaluated under creator-clustered bootstrap resampling and permutation testing.

**Table 2: Paired Model Contrasts across Information Budgets with Holm Multiplicity Adjustment.**

| Model | Contrast ID | Target vs. Base | Mean $\Delta \rho$ | 95% Bootstrap CI | Permutation $p$ | Holm $p_{\text{adj}}$ | Significant? |
|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **Ridge** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0667$ | $[+0.0054, +0.1262]$ | $0.0402$ | $0.2814$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0119$ | $[-0.0324, +0.0565]$ | $0.6150$ | $1.0000$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0011$ | $[-0.0219, +0.0236]$ | $0.9279$ | $1.0000$ | False |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0559$ | $[+0.0098, +0.1021]$ | $0.0220$ | $0.1760$ | False |
| **Random Forest** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0314$ | $[-0.0159, +0.0761]$ | $0.1788$ | $1.0000$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0509$ | $[+0.0149, +0.0850]$ | $0.0090$ | $0.0935$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0350$ | $[+0.0096, +0.0598]$ | $0.0085$ | $0.0935$ | False |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0155$ | $[-0.0244, +0.0560]$ | $0.4379$ | $1.0000$ | False |
| **CatBoost** | BUDGET_B_vs_BUDGET_A | Text over Metadata | $+0.0105$ | $[-0.0385, +0.0586]$ | $0.6653$ | $1.0000$ | False |
| | BUDGET_C_vs_BUDGET_A | Hook over Metadata | $+0.0458$ | $[+0.0122, +0.0773]$ | $0.0132$ | $0.1188$ | False |
| | BUDGET_D_vs_BUDGET_B | Hook added to Text | $+0.0452$ | $[+0.0216, +0.0688]$ | $0.0004$ | $\mathbf{0.0048}$ | **True** |
| | BUDGET_D_vs_BUDGET_C | Text added to Hook | $+0.0099$ | $[-0.0294, +0.0498]$ | $0.6152$ | $1.0000$ | False |

### 5.3 Critical Negative & Estimator-Dependent Findings
Transparent reporting requires highlighting where empirical evidence fails to support conventional assumptions or reveals architectural dependency:
1. **Estimator-Dependent Hook Uplift under Multiplicity Control:** While incorporating first-five-second hook descriptors over text alone yields a statistically significant gain in CatBoost (Budget D vs. B: $\Delta \rho = +0.0452$, 95% bootstrap CI $[+0.0216, +0.0688]$, permutation $p = 0.0004$, Holm-adjusted $p_{\text{adj}} = \mathbf{0.0048}$), this gain is not universal across model families. In Random Forest, an unadjusted gain of $\Delta \rho = +0.0350$ (raw $p = 0.0085$) fails to survive family-wise multiplicity adjustment across the 12-contrast family ($p_{\text{adj}} = 0.0935$). In Ridge regression, the incremental effect is negligible ($\Delta \rho = +0.0011$, 95% bootstrap CI $[-0.0219, +0.0236]$, $p_{\text{adj}} = 1.0000$). Thus, hook descriptors do not provide an estimator-agnostic universal signal; the observed ranking gain is strictly model-dependent and absent under linear modeling.
2. **Absence of Resolved Benefit in Linear Baselines:** In Ridge regression, adding opening-second hook descriptors to text yields negligible difference ($\Delta \rho = +0.0011$), resolving no ranking benefit under this linear specification. We report only this empirical absence of resolved benefit; non-significance under multiplicity correction across linear and forest models prevents inferring architectural claims or causal inability to capture interactions.
3. **Hook Features Do Not Improve Top-Tail Precision:** In CatBoost Seed 42, Budget B achieves higher Precision@Top-10% ($0.2985$) than Budget D ($0.2836$), indicating that opening-second descriptors do not consistently refine high-engagement tail retrieval over lexical signals alone.

### 5.4 Descriptive Feature Attribution via TreeSHAP
To describe the internal attribution of feature groups within the trained CatBoost Budget D model, we inspect global mean absolute Shapley values from the verified machine-readable artifact (SHAP_GROUP_IMPORTANCE.csv) computed via TreeSHAP [15]:
- **Text SVD Components (20 features; publication-observable):** **44.94%** of total mean absolute attribution (mean per feature: $0.0564$).
- **Metadata Technical (`vid_duration_sec`, 1 feature; publication-observable):** **26.85%** of total attribution (mean per feature: $0.6739$).
- **Multimodal Hook Descriptors (14 features; early-observation):** **20.49%** of total attribution (mean per feature: $0.0367$).
- **Metadata Temporal (5 timing features; publication-observable):** **7.72%** of total attribution (mean per feature: $0.0387$).

We emphasize critical methodological caveats regarding feature attribution:
1. **Model-Internal Association, Not Platform Causality:** TreeSHAP reflects internal attribution in a single gradient-boosted tree model under specific collinear feature sets; it does not measure algorithmic recommendation weights or real-world causal mechanisms.
2. **No Feature Dominance or Cross-Model Generalization:** Summed attribution across feature groups is sensitive to group cardinality and inter-feature correlations (e.g., a single duration feature accounts for 26.85% while 20 text components sum to 44.94%). These descriptive shares cannot be compared across different model architectures or interpreted as causal dominance.

### 5.5 Contamination Sensitivity Audit (Caption & Hashtag Collisions)
To assess sensitivity to exact text reuse across creators (e.g., promotional copypasta or viral memes), we conducted a bounded sensitivity audit (B05_R1_REPORT.md):
- **Collision Volume:** Exact normalized caption or hashtag matching between training and test sets identifies an average of $146.2$ colliding test videos per seed ($10.50\%$ of test observations).
- **Creator Support Preservation:** Filtering these colliding test rows results in **zero test creator loss**: all 72 test creators in every seed retain evaluated test videos (averaging $1,245.2$ clean test videos per seed).
- **Empirical Impact:** Across the 12 model-budget configurations (3 models $\times$ 4 budgets), **11 of 12 cross-seed Spearman means are non-negative** after collision exclusion (cross-seed mean $\Delta \rho$ ranges from $+0.0030$ to $+0.0304$). Only Ridge Budget D exhibits a negligible decline ($-0.0011$).
- **Seed-Specific Inference:** Paired creator-cluster bootstrap tests on held-out test rows (60 evaluations in B05_R1_SEED_INFERENCE.csv) show that 95% bootstrap confidence intervals span zero in 56 of 60 evaluations. The few positive shifts reflect changed evaluation support (excluded rows have strictly higher mean target velocity across all seeds and heterogeneous age distributions) rather than content memorization.
- **Explicit Limitations:** This audit evaluates filtered-test sensitivity, not content-cluster-disjoint retraining. Furthermore, because perceptual media fingerprints were unavailable, audio and visual near-duplicates crossing creator boundaries remain an unquantified empirical limitation.

### 5.6 Target-Construct Weight Sensitivity Audit
To assess whether benchmark conclusions depend artifactually on the hand-specified interaction weights $(1, 3, 5, 7, 4)$, we evaluated CatBoost across three preregistered targets (`B06_TARGET_REPORT.md`):
1. **`PRIMARY`:** Authoritative hand-specified weights `(view:1, like:3, comment:5, share:7, save:4)`.
2. **`EQUAL_ALL`:** Unweighted sum of components `(view:1, like:1, comment:1, share:1, save:1)`.
3. **`ENGAGEMENT_ONLY`:** Interactions strictly excluding view count `(view:0, like:1, comment:1, share:1, save:1)`.

Key findings across identical split test rows:
- **High Inter-Target Correlation:** `PRIMARY` and `EQUAL_ALL` exhibit near-perfect rank correlation ($\text{mean } \rho = 0.9996$), while `PRIMARY` and `ENGAGEMENT_ONLY` correlate strongly ($\text{mean } \rho = 0.9583$).
- **Descriptive Performance Shifts:** Under `EQUAL_ALL`, CatBoost cross-seed means ($0.3622$ for A, $0.3708$ for B, $0.4078$ for C, $0.4193$ for D) show small negative shifts versus `PRIMARY` in 14 of 20 evaluations (cross-seed mean $\Delta \rho \in [-0.0042, -0.0009]$). Under `ENGAGEMENT_ONLY` ($0.3870$ for A, $0.4073$ for B, $0.4340$ for C, $0.4330$ for D), point estimates shift slightly positive (cross-seed mean $\Delta \rho \in [+0.0129, +0.0324]$). These higher correlations do not select a 'better' target.
- **Ordering Persistence vs. Strict Monotonicity:** Point-estimate orderings $D > B$ (multimodal hook additivity) and $C > B$ (standalone hooks vs text) persist in **15 out of 15 seed-target evaluations (100%)**. However, strict monotonic progression $D > C > B > A$ holds in exactly **7 out of 15 evaluations (46.7%)**, failing where Budget A exceeds Budget B (Seeds 42, 789, 1010) or Budget C exceeds Budget D (Seeds 789, 1010).
- **Methodological Limitations:** Weight sensitivity establishes numerical and ordering stability across heuristic weighting schemes, but **does not establish construct validity**. Neither target measures intrinsic 'virality,' and all three remain retrospective engagement-velocity proxies normalized by scrape age and subject to temporal confounding.

---

## 6. Chronological Stress-Test & Confounding Feasibility Audit

### 6.1 The Single-Scrape Confounding Mechanism
To evaluate whether the model generalizes across calendar time, we conducted a Stage C0 feasibility audit (`TEMPORAL_CONFOUNDING_REPORT.md`). The analysis revealed an intractable structural confound inherent to single-scrape datasets:
- **Collinearity:** Correlation between video posting timestamp and age at scrape is near-perfect: $\text{Spearman} = -0.9933$, $\text{Pearson} = \mathbf{-0.9998}$.
- **Denominator Truncation:** Because the scrape occurred within a tight calendar window (late June to early July 2025), videos posted later in the timeline necessarily have truncated exposure windows (days instead of months).
- **Target Velocity Inflation:** Spearman correlation between age and engagement velocity is $-0.3254$, while correlation between posting timestamp and target is $+0.3425$. Shorter observation windows mechanistically inflate the velocity denominator $\max(T_{\text{exist}}, 1.0)$.

### 6.2 Evaluation of Prespecified Candidate Cutoffs
Table 3 reports the sample support characteristics for three candidate chronological cutoffs where training consists of videos before the cutoff and testing consists strictly of later videos from unseen creators (0 creator overlap).

**Table 3: Calendar-Driven Chronological Support and Creator Attrition.**

| Candidate Cutoff | Train Videos (Creators) | Test Videos (Unseen Creators) | Creator Overlap | Test Top-5 Concentration | Test Lifetime Median |
|:---|:---:|:---:|:---:|:---:|:---:|
| **CUTOFF_JUN01** (2025-06-01) | 3,249 (266) | 1,820 (92) | **0** | $7.03\%$ (Gini: $0.1231$) | $225.8\text{ h}$ (vs $1,491.2\text{ h}$ train) |
| **CUTOFF_JUN10** (2025-06-10) | 4,132 (305) | 999 (53) | **0** | $12.21\%$ (Gini: $\mathbf{0.1422}$) | $\mathbf{176.3\text{ h}}$ (vs $\mathbf{1,152.1\text{ h}}$ train) |
| **CUTOFF_JUN15** (2025-06-15) | 4,793 (325) | 603 (33) | **0** | $20.07\%$ (Gini: $\mathbf{0.1617}$) | $\mathbf{150.9\text{ h}}$ (vs $\mathbf{961.8\text{ h}}$ train) |

### 6.3 Feasibility Decision: `NOT_FEASIBLE`
While `CUTOFF_JUN01` provides adequate creator support ($N=1,820$, 92 creators), the median video age drops precipitously from $1,491.2$ hours in training to $225.8$ hours in testing. Any performance shift observed in chronological evaluation reflects observation-age truncation rather than true temporal model degradation. Consequently, Stage C chronological predictive benchmarking is formally classified as **`NOT_FEASIBLE`** on single-scrape data (`STAGE_C_FEASIBILITY_DECISION.md`). Clean temporal evaluation requires prospective, multi-snapshot landmark harvesting (e.g., measuring engagement at fixed 24h/48h horizons).

---

## 7. Threats to Validity & Limitations

1. **Retrospective Lifetime Rate vs. Early Virality:** The target represents lifetime average velocity up to an arbitrary scrape date. It does not measure diffusion trajectories or early-hour virality.
2. **Automated Annotation Quality:** Multimodal hook descriptors were extracted using Seedance 2.0 Mini without human gold-standard verification or inter-rater reliability benchmarks. Transcription inaccuracies and computer vision misclassifications represent unquantified measurement noise.
3. **Absence of Perceptual Video Fingerprints:** While exact tabular rows and video IDs are unique, meme templates and audio tracks cross creator splits (518 shared music IDs). The lack of perceptual video/audio hashing precludes auditing near-duplicate visual re-uploads.
4. **Contamination Sensitivity Evaluation Scope:** Our text collision audit evaluated test-support filtering on held-out partitions rather than retraining estimators on content-cluster-disjoint partitions. Audio and visual near-duplicates crossing creator boundaries remain unmeasured due to the absence of perceptual hashes.
5. **Target Weight Sensitivity and Construct Validity:** Evaluated targets demonstrate descriptive numerical and ordering robustness to alternative interaction weights, but this does not establish construct validity. All target formulations remain retrospective engagement-velocity proxies normalized by scrape age and subject to temporal observation confounding.
6. **Missing Exclusion Provenance:** The exact provenance of the reduction from 9,114 original ViTIED videos to the 7,046 audited cohort lacks raw URL drop logs and safety refusal records.
7. **Platform and Linguistic Specificity:** The corpus is restricted to commercial Vietnamese TikTok influencers across five product domains; generalizability to other languages, platforms, or non-commercial content cannot be assumed.

### 7.1 Future Work
Several important methodological and modeling extensions remain outside the scope of this benchmark:
1. **Data-Derived Engagement Constructs:** Formulating engagement targets via principal component analysis, exploratory factor analysis, or latent variable constructs, with weights validated against downstream commercial outcomes to avoid circular target optimization.
2. **Prospective Longitudinal Tracking:** Collecting prospective multi-snapshot tracking data ($T_0 \to 1\text{h} \to 6\text{h} \to 24\text{h} \to 72\text{h} \to 7\text{d}$) to enable genuine fixed-horizon early engagement forecasting without observational confounding.
3. **External Multi-Platform Validation:** Evaluating benchmark protocols on independent non-commercial TikTok corpora and cross-platform repositories (e.g., YouTube Shorts, Instagram Reels).
4. **Human Gold-Standard Hook Validation:** Conducting human expert annotations to validate machine-derived opening-second descriptors and calibrate inter-rater reliability.
5. **Raw Multimodal Deep Representations:** Benchmarking frozen or fine-tuned end-to-end video, audio, and language representations against audited tabular feature budgets.

---

## 8. Conclusion & Methodological Recommendations

This study establishes a methodologically rigorous, audited, leakage-controlled benchmark for predicting retrospective TikTok engagement velocity from publication-observable metadata, text, and first-five-second early-observation hook descriptors. By enforcing creator-disjoint partitioning across 5 repeated seeds, our findings support an empirical association indicating that content signals provide predictive ranking capacity for unseen creators (CatBoost Budget D $\rho = 0.4201$). Incorporating opening-second hook descriptors over text alone yields an estimator-dependent gain: significant in gradient-boosted trees (CatBoost Budget D vs. B: $\Delta \rho = +0.0452$, $p_{\text{adj}} = 0.0048$), but non-significant in Random Forest after multiplicity control ($p_{\text{adj}} = 0.0935$) and absent in Ridge regression ($p_{\text{adj}} = 1.0000$), precluding universal or causal claims of hook efficacy. Finally, our temporal audit demonstrates that retrospective single-scrape datasets fundamentally confound calendar time with video maturity ($r = -0.9998$), rendering clean temporal forecasting infeasible. We urge the social computing community to retire scrape-time shortcuts, enforce creator-disjoint splits, and adopt multi-snapshot tracking protocols for future virality benchmarks.

---

## Reproducibility & Open Science Statement

All audit scripts, feature definitions, split manifests, and evaluation outputs are preserved in `paper_upgrade/artifacts/`. The benchmark can be fully audited via:
- Lineage verification: `paper_upgrade/artifacts/DATA_LINEAGE_REPORT.md`
- Feature availability taxonomy: `paper_upgrade/artifacts/FEATURE_AVAILABILITY_REPORT.csv`
- Split manifest: `paper_upgrade/artifacts/SPLIT_MANIFEST.csv`
- Seed evaluation results: `paper_upgrade/artifacts/CREATOR_DISJOINT_RESULTS.csv`
- Statistical contrasts & inference audit: `paper_upgrade/artifacts/STATISTICAL_CONTRASTS_CORRECTED.csv`, `INFERENCE_CONSISTENCY_AUDIT.md`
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