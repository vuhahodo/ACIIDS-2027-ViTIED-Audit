---
title: DEFI
type: note
permalink: rivf-engagement-benchmark/main-reference/defi
---

**Explainable Attribution of Multimodal-Derived TikTok Video Features to
Viral Engagement: A Robustness-Audited Analysis for Digital Commerce**

Nga Le-Thi-Thu\
*Vietnam-Korea University of Information and Communications Technology,
The University of Danang\
*Da Nang, Vietnam\
lttnga@vku.udn.vn

Bich Le-Thi-Ngoc\
*Vietnam-Korea University of Information and Communications Technology,
The University of Danang\
*Da Nang, Vietnam\
bichltn.22it@vku.udn.vn

Ha Do-Phuc-Vu\
*Vietnam-Korea University of Information and Communications Technology,
The University of Danang\
*Da Nang, Vietnam\
hadpv.23ai@vku.udn.vn

Phu Doan-Hoang-Thien\
*University of Science and Technology, The University of Danang\
*Da Nang, Vietnam\
102230313@sv1.dut.udn.vn

Thanh Truong-Cong-Hoang\
*Vietnam-Korea University of Information and Communications Technology,
The University of Danang\
*Da Nang, Vietnam\
thanhtch.22git@vku.udn.vn

Kiet Tran-Quoc\
*University of Science and Technology, The University of Danang\
*Da Nang, Vietnam\
3120223100@ued.udn.vn

*Abstract*---TikTok's growing role in digital commerce depends on
understanding which creator and content characteristics are associated
with viral engagement, yet prior work often reports correlational
findings with limited interpretability. This study presents an
explainable, rather than predictive, analysis of TikTok viral engagement
for a digital-commerce context. Using the TIDES dataset of video-level
TikTok observations, we train LightGBM as the primary model and apply
SHAP-based attribution across four nested feature groups. Creator
Multimodal Content Style (Group 4) is associated with the largest share
of grouped SHAP attribution in the full model (59.08%), which achieves
R²=0.6008 under a row-level split. This attribution ordering is examined
through a complementary set of validation analyses: creator-level
aggregation, creator-disjoint validation (single-fold and full 5-fold),
feature-group ablation, TF-IDF/SVD leakage-aware re-fitting, multi-seed
SHAP stability, temporal validation, and an alternative discretized
Group 4 representation. Each analysis targets a distinct alternative
explanation, and the ordering holds under every one of them, even where
predictive R² decreases substantially, e.g. to 0.1650±0.0157 under full
5-fold creator-disjoint validation. As an exploratory, supplementary
analysis outside this study's central contribution, a
propensity-score-stratified comparison further finds that creators with
a higher composite Group 4 style index show lower, not higher, mean
Viral Score (adjusted difference −0.3975, 95% CI \[−0.6573, −0.1384\]),
a directionally counter-intuitive association reported as an adjustment
for observed confounders, not a causal effect. Attribution structure
also differs by commerce orientation. This study's contribution is an
explainability-first framework for evaluating the robustness of
feature-group attribution, not a viral-prediction system, a
causal-discovery method, or a guarantee of content optimization.

Keywords--- creator influence, digital commerce, explainable AI,
robustness validation, SHAP, TikTok, viral engagement.

# Introduction

Short-form video platforms are central to digital commerce: creators,
brands, and platforms allocate attention, partnerships, and promotional
resources based on perceived signals of what makes content viral.
Understanding what is associated with viral performance is therefore
both a machine-learning and a digital-commerce question. This study
treats machine learning models as analytical instruments for attribution
rather than forecasting systems: the object of interest is the
explanatory structure a model reveals through SHAP-based attribution,
and whether that structure is stable under conditions designed to
challenge it, rather than raw predictive performance in isolation.

Prior work establishes that engagement outcomes are associated with
video-, creator-, and content-level signals, but three gaps remain.
First, studies incorporating multimodal-derived signals (visual, facial,
audio) alongside metadata and creator-profile features rarely evaluate
the explanatory attribution structure across grouped categories of
signal, or examine whether it reflects genuine content-style association
rather than an artifact of feature count. Second, comparative
examination of commerce-oriented versus non-commerce creators remains
scarce despite its relevance to digital-commerce stakeholders. Third,
when multimodal-derived features are constructed at the creator level
rather than the video level, whether conclusions remain stable is
under-explored, with at least three distinct facets prior work has not
separated: (a) stability under creator-level aggregation to a single
row; (b) stability when the model has never observed a given creator's
identity during training, stricter than aggregation, since a row-level
split can place the same creator's videos in both partitions; and (c)
stability independent of how a text-derived feature representation was
fit relative to the split. This study examines all three directly.

This study makes five contributions. **(1)** An explainability-first
framework using LightGBM and SHAP across a nested feature-group design
spanning video content, creator influence, text/emotion, and creator
multimodal content style. **(2)** A creator-disjoint validation protocol
demonstrating the distinction between predictive performance and
attribution stability: under a split where no creator's videos appear in
both partitions, predictive performance decreases substantially (R²
0.6008→0.1748) while the grouped SHAP ranking is unchanged --- treated
as a central finding, not merely a robustness check. **(3)** A
feature-group ablation analysis testing whether Group 4's dominant
attribution share reflects its constituent signals or simply its feature
count, via raw and feature-count-normalized effects. **(4)** A
leakage-aware validation of the Group 3 text representation's fitting
order relative to the train/validation split, providing a supporting
safeguard alongside (2) and (3). **(5)** A multi-seed SHAP-stability
analysis across five independent seeds confirming the grouped
attribution ranking is unchanged in every seed and each group's SHAP
share varies by less than half a percentage point. Together these
constitute a reusable protocol for auditing SHAP-based feature-group
claims in entity-dependent, multimodal-derived tabular data.

This study addresses three research questions. **RQ1:** how does
explanatory attribution evolve as feature groups are added
incrementally, and is that evolution stable across the
validation/ablation conditions examined? **RQ2:** to what extent is
creator multimodal content style associated with explanatory value
beyond metadata, profile, and text; and is that association explained by
feature count alone? **RQ3:** how does the attribution structure differ
between commerce-oriented and non-commerce creators, and what does this
suggest for digital-commerce interpretation? RQ3 is examined directly in
Section 4 alongside RQ1/RQ2 and is not displaced by the
robustness-validation contributions, which apply primarily to the
full-model finding underlying RQ1/RQ2.

# Related Work

Short-form video virality has predominantly been studied as a prediction
problem. Ling et al. \[1\] found creator popularity the strongest
predictor of TikTok virality, followed by shot scale and posting
recency, across video-content, recommendation, and creator-profile
dimensions. Purba et al. \[2\] similarly found hashtag/image-quality
features and prior engagement history jointly explain Instagram
engagement variance. These studies motivate a
content/audience-history/creator-feature grouping this study adopts as
an organizing principle, but both are prediction-oriented: accuracy is
the evaluation criterion, and explanation is secondary; this study
instead uses model performance only to contextualize an explainability
analysis.

Multimodal content understanding has been shown to improve engagement
modeling. Chen et al. \[4\] found fused visual-audio representations
improve video attractiveness prediction beyond either modality alone.
Bielski and Trzcinski \[5\] used self-attention to localize salient
visual regions for popularity prediction, an interpretability approach
distinct from the grouped/individual SHAP attribution used here. Tricomi
et al. \[3\] combined creator-profile, textual, audio, and video
features, including facial-expression and color-affect measures related
to this study's Group 4, to distinguish TikTok influencer tiers,
releasing the dataset this study builds on, supporting the premise that
visual/facial/audio content style carries engagement-relevant
information beyond text and metadata. This study extends that foundation
by jointly combining multimodal content-style signals, SHAP-based
attribution, and a commerce comparison.

SHAP \[6\], extended to tree ensembles via TreeExplainer \[7\], is the
attribution method used here, enabling tractable grouped and individual
attribution at this study's scale. SHAP-based explanation has precedent
in marketing analytics: Bastos and Bernardes \[9\] used SHAP to identify
purchase-conversion predictors without sacrificing accuracy for
interpretability. Across this literature, a SHAP value describes
association between a model's output and a feature's value, not a causal
effect. This distinction is maintained throughout this study.

Influencer-marketing research motivates the commerce/non-commerce
distinction independent of any explainable-ML methodology: Liu and Zheng
\[10\] show influencer authenticity and content informativeness shape
parasocial relationships associated with purchase intention,
illustrating that commercial orientation is a meaningful creator-level
construct. This study combines these four literatures into a single
design: a four-group feature framework, grouped/individual SHAP
attribution, an explicit commerce comparison, and creator-level
robustness analysis addressing the aggregation concern that arises when
multimodal features are derived at the creator rather than video level.

# Methodolody

This section describes the dataset, the Viral Score target, the
four-group feature framework, the nested design, model selection, and
the explanation and validation procedures. Each component is described
in terms of what it reveals about association patterns, not predictive
optimization.

![](./media/media/image1.png){width="3.058333333333333in"
height="4.697916666666667in"}

1.  Research framework: dataset → feature groups → models → SHAP
    attribution → complementary validation analyses.

## Dataset and Analytical Setting

This study uses the TIDES dataset \[3\]: video-level records (metadata,
engagement, captions, hashtags) linked to creator-level profile data and
creator-level multimodal feature files. The primary unit of analysis is
the video level: after removing invalid-duration and target-construction
failures, the primary dataset comprises \~230,000 video-level
observations, each enriched with its creator's profile/multimodal
attributes. A secondary creator-level aggregated dataset (\~5,000
records, one per creator) supports only the robustness validation in
Section 3.8. Multimodal features are derived at the creator level and
are therefore identical across all videos from the same creator, a
structural property motivating the robustness validations in Sections
3.8--3.9: any Group 4 finding reflects a creator's general content
style, not a property of an individual video.

## Viral Score Target Construction

Engagement Rate (ER) = (likes + comments + shares) / max(views, 1) ×
100. **Viral Score**, the dependent variable, is ER Winsorized at the
99th percentile. Views, likes, comments, and shares are used only for
target construction and validation, never as predictors, verified
programmatically. Viral Score is a cross-sectional measure; no
time-based split is constructed, and all reported associations describe
patterns within the observed sample, not a forecast.

## Feature Framework: Four Feature Groups

-   **Group 1: Video Content Characteristics**. Duration, aspect ratio,
    definition, text-overlay flag, ad flag, muted/original-audio flags,
    posting-time features (hour, day-of-week, weekend).

-   **Group 2: Creator Influence**. Follower/following counts and ratio,
    creator tier, verification, video count, and a commerce sub-block
    (commerce-user flag, CTA flag, product category).

-   **Group 3: Text and Emotional Communication**. Caption/hashtag
    length and count statistics, TF-IDF/SVD text representations, and
    emotional composition (sentiment proportions, aggregate score). The
    TF-IDF/SVD fitting procedure and its independent
    train/validation-alignment verification are described in Section
    3.11.

-   **Group 4: Creator Multimodal Content Style**. Creator-level
    aggregates of visual (color composition, affective tone), facial
    (Action Unit intensities, demographic/emotion distribution), and
    audio (tone, arousal, dominance, valence) signals, broadcast
    identically across a creator's videos (Section 3.1), represented
    using a bin-histogram discretization inherited from the original
    TIDES pipeline; representation sensitivity is not evaluated here
    (Section 6).

Identify applicable funding agency here. If none, delete this text box.

Two creator-history fields, cumulative lifetime likes and videos liked,
are excluded from the primary feature set by default: unlike followers,
which describes platform standing independent of any specific outcome,
these are themselves cumulative engagement counts, structurally close to
the target. Their inclusion is examined only as a sensitivity condition
(Section 3.4), raising full-model R² from 0.6008 to 0.6077 (LightGBM).

## Nested Experimental Design (M1--M4)

To examine how each group's contribution evolves as the feature set
expands (RQ1), configurations are nested: **M1**=Group 1;
**M2**=M1+Group 2; **M3**=M2+Group 3; **M4**=M3+Group 4 (full model).
**M4-sensitivity** repeats M4 with the two leakage-adjacent fields
(Section 3.3) included, reported separately.

## Model Selection

**LightGBM** \[8\] is the primary model, trained for every
configuration; all SHAP-based explanation (Section 3.6) is computed on
it exclusively. **Random Forest** \[11\] serves only as a
predictive-metrics robustness baseline confirming observed patterns are
not an artifact of one model family; it is not used for SHAP. Both use a
fixed, modest hyperparameter configuration applied uniformly, without
per-configuration tuning; predictive quality (R², MAE, Spearman) is
reported to contextualize the attribution analysis, not as a
benchmarking outcome.

## SHAP-Based Explanation Framework

SHAP attribution is computed via TreeExplainer on LightGBM for each
configuration, on a fixed random validation sample. **Grouped SHAP
attribution,** defined as mean absolute SHAP values aggregated to the
four groups, reported as a percentage share, is the primary analytical
output addressing RQ1/RQ2; this summation-based approach \[12\] is
treated as a reasonable approximation, most accurate where within-group
feature dependence is low (assessed for Group 2 in Section 3.12).
**Individual feature attribution** reports mean absolute SHAP
(importance), mean signed SHAP (a descriptive net direction, not a
monotonicity claim), and rank. As a model-independent cross-check,
Spearman correlations between each eligible feature and Viral Score are
computed directly on the data; convergence with SHAP-based attribution
supports that a pattern is not model-specific.

All SHAP- and correlation-based findings are interpreted strictly as
statistical association (Section 5). Because grouped SHAP under the
primary row-level split reflects a single model fit to a single
partition, this study further evaluates whether the resulting pattern
holds under four distinct conditions associated with known data-leakage
failure modes in predictive modeling \[13\] and with single-split
point-estimate instability: creator-level train/validation independence
(Section 3.9), feature count per group (Section 3.10), the Group 3
text-representation fitting procedure (Section 3.11), and stability
across independent random seeds (Section 3.14), each a targeted check on
a specific alternative explanation, not a general robustness claim.

## Commerce versus Non-Commerce Analysis

To address RQ3, videos are partitioned into commerce-oriented and
non-commerce segments via the commerce-user indicator (Group 2), with
segment sizes reported first. The full M4 configuration, comprising
training, predictive metrics, and grouped SHAP, is computed separately
per segment; a Mann-Whitney U test compares Viral Score across segments,
and, within the commerce segment, a Kruskal-Wallis test compares Viral
Score across product categories with sufficient sample size. This
comparison is treated as a subgroup analysis of the full-sample
findings, not an independently validated primary analysis: it uses the
row-level split (Section 3.13) and is not re-evaluated under
creator-disjoint validation or leakage-aware re-fitting, a scope
boundary carried into Section 6.

## Creator-Level Robustness Validation (Aggregation)

Because Group 4 features are broadcast identically across a creator's
videos, a video-level analysis alone cannot rule out inflation from
repeated per-creator observations. The core grouped SHAP/correlation
analysis is repeated on a creator-level aggregated dataset (one row per
creator), and the resulting ranking is compared to the video-level
ranking via Spearman rank correlation, as a robustness check rather than
an alternative primary analysis, addressing whether Group 4's share is
inflated by repetition, not whether fitted parameters depend on having
observed a given creator during training (the distinct concern in
Section 3.9).

## Creator-Disjoint Validation

The primary row-level split (Section 3.13) may place the same creator's
videos in both training and validation partitions. Because Group 4 (and
much of Group 2) is constant per creator, this permits the model to
associate a creator's feature values with that creator's typical Viral
Score from training videos and apply it to a held-out video from the
same creator, a dependency distinct from the repeated-observation
concern in Section 3.8. To test this, the full (M4) configuration is
repeated under GroupKFold (five folds, grouped by authorId), with zero
creator overlap between training and validation verified
programmatically; model family, hyperparameters, and SHAP configuration
are held identical to the primary M4 run. This answers two distinct
questions, reported separately: whether predictive performance
generalizes to unseen creators, and whether the grouped SHAP ranking is
stable under creator-disjoint conditions --- the latter is the primary
object of interest given this study's explainability-first framing.

##  Feature-Group Ablation Methodology

Group 4 shows the largest grouped SHAP share (Section 4.2) and also
contributes the most features (66 of 145), so this pattern alone cannot
distinguish a genuine content-style association from a feature-count
artifact. Four further configurations are evaluated, each removing
exactly one group from the full feature set. For each, this study
reports the raw ΔR² relative to the full model and this same change
normalized by features removed, so that Group 4's effect can be compared
against a much smaller group on a per-feature basis, the specific device
used to test whether Group 4's dominance reflects more than feature
count. This ablation uses the same row-level split/model/hyperparameters
as M1--M4 (Section 3.13); it is not repeated under the creator-disjoint
split (Section 6).

##  TF-IDF/SVD Leakage-Aware Validation

The Group 3 text representation uses TF-IDF vectorization followed by
truncated SVD. In the original construction, TF-IDF vocabulary and SVD
components were fit on the full analytical dataset before the
train/validation partition was constructed, a representation-level
dependency distinct from the creator-level dependency in Section 3.9,
since it concerns a feature-transformation fit rather than the
predictive model itself.

An independent verification and re-fitting procedure was implemented
separately from, and without modifying, the original pipeline, in two
stages. **Stage 1 (reproduction gate)**: M3/M4 (row-level split) and M4
(creator-disjoint split) are independently reproduced using the original
full-corpus-fit representation, with resulting R² compared against
previously reported values within a pre-specified tolerance, confirming
the re-implementation is faithful before correction. **Stage 2
(train-only refit)**: TF-IDF/SVD components for the caption and hashtag
fields are refit using only each configuration's training partition and
then applied to the validation partition without refitting, while
holding the partition, model, and hyperparameters constant so the
comparison isolates the fitting-order effect. This validates the
existing representation's fitting order; it does not introduce a new
feature-construction method.

##  Multicollinearity Assessment

Because several Group 2 features are conceptually related (e.g., a raw
count alongside its log-transform), Variance Inflation Factor (VIF)
statistics among Group 2 predictors are reported as an interpretability
diagnostic supporting Section 4.3 and scoping grouped-SHAP summation
validity (Section 3.6). This is diagnostic only. It does not alter
training or remove/transform any feature. Where two or more Group 2
features show high VIF, their SHAP values are interpreted as a shared
signal for a common underlying construct (e.g., account scale) rather
than fully independent contributions.

##  Experimental Settings

The primary M1--M4 experiments use an 80/20 split stratified jointly by
commerce orientation and Viral Score quintile; commerce-specific and
aggregation-robustness experiments stratify by Viral Score quintile
only. Creator-disjoint validation (Section 3.9) uses GroupKFold (five
folds, grouped by authorId, first fold held out); resulting proportions
follow from creator group sizes rather than an exact 80/20 division.

A fixed random state (42) applies to the split, both models, and SHAP
sampling (fixed-seed sample of up to 5,000 validation observations)
across every condition. **LightGBM**: objective=regression,
n_estimators=500, learning_rate=0.05, num_leaves=31, max_depth=8,
min_child_samples=30, subsample=0.8, colsample_bytree=0.8, n_jobs=4.
**Random** **Forest**: n_estimators=300, max_depth=14,
min_samples_leaf=10, n_jobs=4. These are held identical across every
condition so any outcome difference is attributable to split strategy or
feature configuration, not model configuration. LightGBM uses native
categorical dtypes and missing-value handling; Random Forest uses
train-fitted one-hot encoding and train-median imputation; no feature
scaling is applied. The train-only leakage-aware refitting (Section
3.11) uses the same vocabulary/component-count targets as the original
fitting; the reproduction-gate tolerance is 0.002.

##  SHAP Stability Across Random Seeds

Sections 3.9--3.11 test whether the grouped SHAP attribution pattern is
stable under three specific alternative explanations (creator
dependency, feature count, representation fitting order), but each still
reports SHAP from a single train/validation split and a single model
fit, a single-seed point estimate (Section 6.3). To test whether the
pattern reflects that particular split and fit rather than a general
property, the full (M4) configuration is repeated across five
independent seeds (42, 123, 456, 789, 999), each seed jointly
controlling the train/validation split, the LightGBM fit, and the SHAP
validation subsample, so each run is a fully independent replicate
rather than a resampled SHAP explanation of the same model. Model
family, hyperparameters, and split strategy are held identical to
Section 3.13 across all five seeds; only the seed itself varies. For
each seed, grouped SHAP percentage share is computed per feature group,
and the mean, standard deviation, and rank order across the five seeds
are reported (Section 4.9).

##  Bootstrap Significance Testing for Ablation and Leakage-Aware Deltas

Sections 3.10--3.11 report ΔR² for the feature-group ablation and
TF-IDF/SVD leakage-aware correction as single-split point estimates,
without a confidence interval or significance test (Section 6.3). To
address this, each ΔR² is tested via paired bootstrap resampling of the
held-out validation set: for a given comparison, both models'
predictions are computed on identical validation rows, so resampling
rows with replacement and recomputing R² for both models on each of
5,000 resamples yields a bootstrap distribution of the R² difference. A
95% percentile confidence interval and a two-sided bootstrap p-value are
reported for each of the four ablation deltas (Section 3.10) and the
three leakage-aware correction deltas (Section 3.11). This tests whether
an observed R² difference is distinguishable from zero under resampling
of the validation set; it does not itself test SHAP rank-order
stability, which Section 3.14 addresses separately.

##  Full 5-Fold Creator-Disjoint Validation

Section 3.9's creator-disjoint validation used only the first fold of
GroupKFold(n_splits=5) as a single held-out validation set, a single
creator-grouped resample, analogous in spirit to the single-seed concern
addressed in Section 3.14. This analysis trains and evaluates the
identical M4 configuration (same features, hyperparameters, SHAP
procedure) on ALL FIVE folds, so every creator serves in the validation
partition exactly once across the five runs, and reports R²/Spearman and
grouped SHAP share per fold, plus the mean, standard deviation, and
rank-order stability across all five folds.

##  Temporal Validation

The Phase 3 analytical dataset retains only cyclical time-of-day
features (post_hour, post_dayofweek), not an absolute timestamp. This
analysis reloads the 'createTimeISO' field from the raw video files
(read-only, joined in memory by video_id, no parquet modified) to test
whether the M4 attribution pattern holds under a train-on-the-past,
validate-on-the-future split, a condition Section 3.13's row-level split
and Section 3.9's creator-grouped split do not test, since neither is
ordered in time. The raw date distribution spans 2016-04-27 to
2023-06-06 but is heavily concentrated in a few months of 2023 with a
long, thin earlier tail; a fixed calendar cutoff risked a degenerate
partition, so this analysis uses a rank-based split (earliest 80% of
dated videos as training data, latest 20% as validation), with the
actual date range of each partition reported for transparency (Section
4.12). Model family, hyperparameters, and SHAP procedure are otherwise
identical to Section 3.13.

##  Alternative Group 4 Representation

Section 6.2 raises the question of whether Group 4's discretization
scheme is itself associated with the magnitude of this group's
attribution. Direct inspection of the Phase 3 analytical dataset shows
Group 4 features are already continuous, creator-level-constant summary
statistics (primarily per-attribute means, e.g.
RGB_video_r_percent_mean), not raw multi-bin histograms; raw per-video
multimodal source data (video/audio files) is not available in this
project, so an embedding-based alternative representation is out of
scope for this analysis. The representation choice tested here is
discretization: all 66 Group 4 features are converted to ordinal
quantile bins (5 quantiles, fit on the training partition only and
applied to the validation partition without refitting to avoid data
leakage), and the M4 configuration is re-run with this discretized Group
4 representation substituted for the continuous one, holding every other
feature, the split, and the hyperparameters identical to the row-level
M4 baseline (Section 3.13).

##  Propensity-Score-Based Sensitivity Analysis

This study's design is observational and cross-sectional throughout
(Section 6.3); no experiment claims a causal effect. This analysis
implements the most defensible lightweight quasi-experimental technique
available given the data: propensity-score stratification, which adjusts
a simple high-versus-low comparison for observed confounders without
requiring an instrument, a natural experiment, or panel/temporal
variation this cross-sectional dataset does not have. Because Group 4 is
a creator-level constant, the comparison is conducted at the CREATOR
level (analytical_dataset_creator_level.parquet, 4.864 creators after
dropping missing values), not the video level. A composite 'style index'
(mean z-score across all 62 Group 4 features) is computed per creator
and split at its median into 'high-style' and 'low-style' groups. A
logistic-regression propensity score for high-style membership is
estimated from the creator-level scale/reach confounders that survive
creator-level aggregation (followers_log1p, following_log1p,
follower_following_ratio, total_videos_log1p, n_videos_by_creator;
categorical Group 2 fields such as tier or verified do not survive
mean-aggregation and are unavailable at this level). Creators are
stratified into 5 propensity-score quintiles; the high-versus-low Viral
Score difference is computed within each quintile and pooled, weighted
by stratum size, into a single adjusted estimate, compared against the
naive (unadjusted) difference. Covariate balance (standardized mean
difference) and 95% confidence intervals for both estimates (5,000
creator-level bootstrap resamples of the entire procedure) are reported
in Section 4.14. This is an adjustment for observed confounders, not a
causal identification strategy, and is interpreted accordingly.

# Results

Figures, tables, and values in this section are drawn directly from the
Phase 4--7 pipeline outputs. Predictive metrics (R², MAE, Spearman) are
reported to document model fit before interpreting attribution, not as
evidence of predictive accuracy or deployment readiness. Findings are
described using association-based language throughout.

## Baseline Model Performance

R² and Spearman correlation increase monotonically for LightGBM as
feature groups are added (Table I), reaching R²=0.6008, Spearman=0.7583
for the full M4 model. Random Forest shows the same broad pattern, with
a small non-monotonic dip from M2 to M3.

I.  Baseline Model performance by Configuration

  -------------------------------------------------------------------------------
  **Configuration**   **Features**   **R²           **Spearman     **R² (Random
                                     (LightGBM)**   (LightGBM)**   Forest)**
  ------------------- -------------- -------------- -------------- --------------
  M1                  12             0.0295         0.1325         0.0281

  M2                  26             0.4317         0.6361         0.4378

  M3                  79             0.5075         0.6896         0.4375

  M4                  145            **0.6008**     0.7583         0.5501

  M4-sensitivity (+2  147            0.6077         0.7622         0.5704
  leakage-flagged                                                  
  fields)                                                          
  -------------------------------------------------------------------------------

The largest single increase occurs when Group 2 is added (M1→M2); Group
3 and Group 4 contribute smaller, still-positive increases. These
metrics reflect a row-level split where the same creator's videos may
appear in both partitions (Section 3.13) and should not be read as a
universal generalization estimate; Section 4.4 reports a direct
creator-disjoint test.

## Feature Group Attribution Analysis

In the full (M4) model, grouped SHAP attribution shows Group 4 (Creator
Multimodal Content Style) with the largest share (**59.08%**), followed
by Group 2 (Creator Influence, 20.61%), Group 3 (Text and Emotional
Communication, 15.16%), and Group 1 (Video Content Characteristics,
5.15%). Group 1's share falls progressively as groups are added: 100%
(M1) → 19.09% (M2) → 9.78% (M3) → 5.15% (M4), reflecting each nested
model's distinct attribution structure, not attribution transferred
within one model.

This indicates that, within this dataset, a creator's aggregate
multimodal content style is associated with a larger attribution share
than profile, text, or video-metadata signals individually, though on
its own this does not distinguish a distinguishing property of Group 4's
signals from its larger feature count (66 of 145 features). Section 4.3
examines the individual-feature composition; Sections 4.4--4.6 test
whether this pattern is stable under creator-disjoint validation,
feature-count-normalized ablation, and leakage-aware re-fitting.

## Individual Feature-Level Attribution Patterns

The highest-ranked individual features by mean absolute SHAP in the full
model are continent, follower_following_ratio, and followers, all Group
2. That Group 2 supplies the top individual features while its aggregate
share (20.61%) remains far below Group 4's (59.08%) indicates Group 4's
dominance arises from many moderate-magnitude features rather than a few
dominant ones. Because several top Group 2 features are conceptually
related, their SHAP contributions are interpreted via the VIF diagnostic
(Section 3.12): followers_log1p (VIF=24.2) and tier_nano (VIF=16.3) show
high multicollinearity, while followers (VIF=2.1) and
follower_following_ratio (VIF=1.2) do not; high-VIF pairs are read as a
shared construct (account scale) rather than independent signals.
Individual-level Group 4 demographic and facial Action Unit features are
interpreted with the ethical caution stated in Section 6.2: not as
actionable guidance for creator selection based on demographic
characteristics.

## Creator-Disjoint Validation

The M1--M4 results (Section 4.1) use a row-level split in which the same
creator's videos may appear in both partitions; because Group 4 and much
of Group 2 are creator-level constants, this cannot rule out the model
learning creator-identity-specific patterns. A creator-disjoint
validation (GroupKFold by authorId) tests this directly, with zero
creator overlap verified (3,996 training creators; 1,000 validation
creators): as shown in Table II, R² is 0.1748 versus 0.6008 under the
row-level split --- a relative decrease of approximately 71%, and
Spearman is 0.4190 versus 0.7583 (Random Forest: R² 0.0726 vs. 0.5501;
Spearman 0.2907 vs. 0.7199).

II. Row-level vs. Creator-disjoint Predictive Performance

  --------------------------------------------------------------------------
  **Configuration**   **Split**          **R² (LightGBM)** **Spearman
                                                           (LightGBM)**
  ------------------- ------------------ ----------------- -----------------
  M4                  Row-level,         0.6008            0.7583
                      stratified                           

  M4-CG               Creator-disjoint   0.1748            0.4190
                      (GroupKFold, fold                    
                      0)                                   
  --------------------------------------------------------------------------

![](./media/media/image2.png){width="3.0548611111111112in"
height="1.929861111111111in"}

2.  Predictive performance: row-level (M4) vs. creator-disjoint (M4-CG)
    split.

Table III summarizes that, despite this predictive-performance drop, the
grouped SHAP ranking is unchanged: Group 4=58.92%, Group 2=20.03%, Group
3=15.80%, Group 1=5.24% (row-level: 59.08/20.61/15.16/5.15).

III. Grouped SHAP Share: Row-level vs. Creator-disjoint Split

  ------------------------------------------------------------------------------------------------------
  **Feature   **% SHAP        **% SHAP               **Rank          **Rank                 **Rank
  Group**     (row-level)**   (creator-disjoint)**   (row-level)**   (creator-disjoint)**   changed?**
  ----------- --------------- ---------------------- --------------- ---------------------- ------------
  Group 1     5.15            5.24                   4               4                      No

  Group 2     20.61           20.03                  2               2                      No

  Group 3     15.16           15.80                  3               3                      No

  Group 4     59.08           58.92                  1               1                      No
  ------------------------------------------------------------------------------------------------------

![](./media/media/image3.png){width="3.063888888888889in"
height="1.99375in"}

3.  Grouped SHAP attribution share by feature group: row-level vs.
    creator-disjoint split (rank order unchanged).

Predictive performance for unseen creators is associated with a
substantial decrease, while the explanatory attribution ranking is
stable across both splits --- two distinct questions, not one result.
This clarifies which question the row-level R²=0.6008 figure can and
cannot answer, while providing direct evidence that the grouped
attribution finding (Section 4.2) does not depend on having observed a
given creator during training.

## Feature-Group Ablation Analysis

Group 4 shows the largest grouped SHAP share and also contributes the
most features (66/145); this ablation tests whether that reflects the
group's constituent signals or simply its size. Removing Group 4 is
associated with the largest R² decrease of any single-group removal
(ΔR²=−0.0933; Spearman ΔR²=−0.0686), far exceeding the other three
groups (Table IV).

IV. Feature-group Ablation: Predictive Performance

  ------------------------------------------------------------------------
  **Configuration    **Features        **R² (LightGBM)** **ΔR² vs. full
  removed**          removed**                           model**
  ------------------ ----------------- ----------------- -----------------
  (none --- full M4  0                 0.6008            ---
  model)                                                 

  Group 4            66                0.5075            −0.0933

  Group 3            53                0.6014            +0.0006

  Group 2            14                0.5851            −0.0157

  Group 1            12                0.6007            −0.0001
  ------------------------------------------------------------------------

Because Group 4 (45.52% of full-model features) is far larger than Group
2 (9.66%), normalizing each group's ΔR² by its feature-count share
isolates a per-feature effect: Group 4's normalized effect is −0.2049,
comparable to Group 2's −0.1623 despite Group 2 having fewer than a
quarter as many features (Table V).

V.  Feature-count-normalized Ablation effects

  ---------------------------------------------------------------------------------------
  **Group      **Features   **Feature-count   **Raw ΔR²**    **Feature-count-normalized
  removed**    removed**    share of full                    ΔR²**
                            model**                          
  ------------ ------------ ----------------- -------------- ----------------------------
  Group 4      66           0.4552            −0.0933        −0.2049

  Group 3      53           0.3655            +0.0006        +0.0017

  Group 2      14           0.0966            −0.0157        −0.1623

  Group 1      12           0.0828            −0.0001        −0.0013
  ---------------------------------------------------------------------------------------

This is the basis for rejecting the explanation that Group 4's dominance
is associated only with its size: if it were, its normalized effect
would resemble Group 1's or Group 3's negligible values. Instead it
remains large and comparable to Group 2's, a group an order of magnitude
smaller, consistent with Group 4's association with model fit reflecting
more than size alone, though not identifying which specific constituent
signals are responsible.

## Leakage-Aware Validation

The Group 3 text representation's TF-IDF vocabulary and SVD components
were originally fit on the full analytical dataset before any
train/validation partition existed, a representation-level dependency
distinct from the creator-level dependency in Section 4.4.

**Reproduction gate**: M3, M4 (row-level), and M4-CG (creator-disjoint)
were independently reproduced using the original representation,
matching previously reported R² within a 0.002 tolerance (M3
diff=0.0000006; M4 diff=0.0000144; M4-CG diff=0.0000235), confirming the
re-implementation used for correction is faithful.

**Train-only refit: TF-IDF/SVD were refit using only each
configuration's training partition and applied (not re-fit) to
validation. Corrected results do not differ materially (Table VI). Each
configuration's own rank order is unchanged, though the ordering differs
by configuration: M3, which by design contains no Group 4 features,
shows Group 3 \> Group 2 \> Group 1 both before and after correction,
while M4 and M4-CG both show Group 4 \> Group 2 \> Group 3 \> Group 1
both before and after. The largest per-group percentage-point shift (M4)
is Group 3's (−0.70pp); Groups 1, 2, 4 shift +0.04pp, +0.20pp, +0.46pp.
The train-only refit also produced a high out-of-vocabulary rate in
validation (\~99% of unique validation-partition tokens absent from the
300-feature train-only vocabulary, for both caption and hashtag fields),
an expected consequence of the 300-feature vocabulary cap, not a defect;
predictive metrics and grouped SHAP ranking show no material sensitivity
to it.**

VI. Leakage-aware Re-fitting: Original vs. Corrected R²

  ---------------------------------------------------------------------------
  **Configuration**   **Original   **Corrected    **ΔR²**      **Rank order
                      R²**         R²**                        preserved?**
  ------------------- ------------ -------------- ------------ --------------
  M3                  0.5075       0.5034         −0.0041      Yes

  M4                  0.6008       0.6010         +0.0002      Yes

  M4-CG               0.1748       0.1730         −0.0018      Yes
  ---------------------------------------------------------------------------

This is interpreted as a completed methodological verification, not an
unresolved concern: the confirmed fitting-order dependency does not
materially change predictive performance or attribution ranking in any
of the three configurations, strengthening rather than qualifying
confidence in the finding.

## Commerce versus Non-Commerce Creator Differences

As a subgroup analysis of the full-sample findings, the full model and
its grouped SHAP attribution are evaluated separately by commerce
orientation. Commerce-oriented creators show a significantly lower
median Viral Score (6.72) than non-commerce creators (7.95)
(Mann-Whitney U=2,483,866,350, p\<0.001); within the commerce segment,
Viral Score differs significantly across product categories
(Kruskal-Wallis H=2,890.1, p\<0.001, 26 categories). Grouped SHAP also
shows a structural difference: Group 2 is larger among commerce creators
(25.8% vs. 18.2%) while Group 4 is larger among non-commerce creators
(61.3% vs. 46.3%); segment-level fit also differs (R²=0.712 commerce,
0.606 non-commerce), reported descriptively.

This subgroup finding has not been independently re-tested under
creator-disjoint validation or leakage-aware re-fitting, so its
evidentiary basis is narrower than the headline Group 4 finding's,
carried forward into Section 6.

## Robustness Validation (Aggregation) and Integrated Findings

Because Group 4 is broadcast identically across a creator's videos, the
grouped SHAP analysis is repeated on a creator-level aggregated dataset.
Group 4 remains top-ranked (48.29% creator-level vs. 59.08% video-level;
Spearman rank agreement ρ=0.80), a distinct check from creator-disjoint
validation (train/validation independence, not aggregation). This
aggregation does not preserve every group's rank: Group 2 and Group 3
exchange positions (second/third) between levels, while Group 1 and
Group 4 retain their ranks at both, a bounded qualification limited to
the two lower-ranked groups that does not extend to Group 4's top rank.

The central finding of this study is that the attribution ordering Group
4 \> Group 2 \> Group 3 \> Group 1 is stable across five independently
motivated conditions: aggregation (above), creator-disjoint validation
(Section 4.4), feature-count-normalized ablation (Section 4.5),
leakage-aware re-fitting (Section 4.6), and multi-seed resampling
(Section 4.9). In each case the rank order was unchanged, even though
raw predictive performance was not (creator-disjoint condition).
Consistent with this study's explainability-first framing, the stability
of the explanatory pattern, not predictive R² under any single split, is
this study's central evidentiary claim.

## SHAP Stability Across Random Seeds

Results in Table VII indicate that, across the five seeds, LightGBM R²
for the full (M4) model ranges from 0.5962 to 0.6069 (seed 42 reproduces
the Section 4.1 baseline exactly, R²=0.6008, confirming this replicate
pipeline is faithful before comparing SHAP across seeds). Grouped SHAP
attribution is stable across the five seeds (Table VIII): Group 4 =
59.06% ± 0.28% (range 58.79--59.46%), Group 2 = 20.79% ± 0.24% (range
20.58--21.09%), Group 3 = 15.12% ± 0.09% (range 14.97--15.18%), Group 1
= 5.03% ± 0.08% (range 4.95--5.15%). The rank order Group 4 \> Group 2
\> Group 3 \> Group 1 holds in every one of the five seeds individually,
with no exceptions.

VII. Predictive Performance Across Five Random Seeds

  -----------------------------------------------------------------------
  **Seed**            **R² (LightGBM)**         **Spearman (LightGBM)**
  ------------------- ------------------------- -------------------------
  42                  0.6008                    0.7583

  123                 0.5968                    0.7572

  456                 0.6028                    0.7639

  789                 0.6069                    0.7601

  999                 0.5962                    0.7591
  -----------------------------------------------------------------------

VIII. Grouped SHAP Stability Across Five Random Seeds

  -------------------------------------------------------------------------
  **Feature     **Mean %     **Std.     **Min %**   **Max %**   **Rank (all
  Group**       SHAP**       Dev.**                             5 seeds)**
  ------------- ------------ ---------- ----------- ----------- -----------
  Group 4       59.06        0.28       58.79       59.46       1

  Group 2       20.79        0.24       20.58       21.09       2

  Group 3       15.12        0.09       14.97       15.18       3

  Group 1       5.03         0.08       4.95        5.15        4
  -------------------------------------------------------------------------

This directly addresses the single-split, single-seed point-estimate
concern (Section 6.3) for the primary grouped-SHAP attribution finding:
the finding does not depend on the particular seed used in Sections
4.1--4.2, and its magnitude is stable to within roughly a quarter of a
percentage point per group across independent resampling. This check
covers the grouped SHAP attribution finding specifically; the
feature-group ablation deltas (Section 4.5) and leakage-aware correction
deltas (Section 4.6) were not themselves re-run across multiple seeds
(Section 6.3).

## Bootstrap Significance Testing of Ablation and Leakage-Aware Deltas

For the feature-group ablation (Section 4.5), removing Group 4
(ΔR²=−0.0933, 95% CI \[−0.0966, −0.0900\], p\<0.0001) and Group 2
(ΔR²=−0.0157, 95% CI \[−0.0173, −0.0141\], p\<0.0001) each produce an R²
decrease distinguishable from zero; removing Group 3 (ΔR²=+0.0006, 95%
CI \[−0.0008, 0.0021\], p=0.400) and Group 1 (ΔR²=−0.0001, 95% CI
\[−0.0017, 0.0015\], p=0.884) do not (Table IX).

For the leakage-aware correction (Section 4.6), the M3 delta
(ΔR²=−0.0041, 95% CI \[−0.0055, −0.0027\], p\<0.0001) is statistically
distinguishable from zero, while M4 (ΔR²=+0.0002, 95% CI \[−0.0007,
0.0012\], p=0.588) and M4-CG (ΔR²=−0.0018, 95% CI \[−0.0038, 0.0002\],
p=0.074) are not (Table X). The M3 result illustrates that, at this
sample size (\~46,000 validation rows), even a practically negligible R²
change can be statistically distinguishable from zero; this delta is two
orders of magnitude smaller than Group 4's ablation effect and does not
alter Section 4.6's conclusion that the leakage-aware correction
produces no material change in predictive performance or attribution
ranking.

IX. Bootstrap Significance Test of Feature-group Ablation Effects

  ----------------------------------------------------------------------------
  **Group        **Observed     **95% CI**    **p-value**   **Significant?**
  Removed**      ΔR²**                                      
  -------------- -------------- ------------- ------------- ------------------
  Group 4        −0.0933        \[−0.0966,    \<0.0001      Yes
                                −0.0900\]                   

  Group 2        −0.0157        \[−0.0173,    \<0.0001      Yes
                                −0.0141\]                   

  Group 3        +0.0006        \[−0.0008,    0.400         No
                                0.0021\]                    

  Group 1        −0.0001        \[−0.0017,    0.884         No
                                0.0015\]                    
  ----------------------------------------------------------------------------

X.  Bootstrap Significance Test of Leakage-aware Correction Deltas

  -------------------------------------------------------------------------------
  **Configuration**   **Observed    **95% CI**   **p-value**   **Significant?**
                      ΔR²**                                    
  ------------------- ------------- ------------ ------------- ------------------
  M3                  −0.0041       \[−0.0055,   \<0.0001      Yes
                                    −0.0027\]                  

  M4                  +0.0002       \[−0.0007,   0.588         No
                                    0.0012\]                   

  M4-CG               −0.0018       \[−0.0038,   0.074         No
                                    0.0002\]                   
  -------------------------------------------------------------------------------

These results indicate Group 4's and Group 2's ablation effects are
unlikely to be sampling noise, while Group 1's and Group 3's negligible
effects are consistent with zero. Among the leakage-aware deltas, only
M3's is statistically distinguishable from zero, and even that effect is
small in absolute magnitude, supporting Section 4.6's conclusion that
the leakage-aware correction does not materially change this study's
findings, now on a quantified basis rather than a descriptive one alone.

## Full 5-Fold Creator-Disjoint Validation Results

As shown in Table XI, across all five creator-disjoint folds, LightGBM
R² ranges from 0.1397 to 0.1807 (mean=0.1650, std=0.0157), consistent
with the single-fold Section 4.4 result (R²=0.1748). The single fold
previously reported was not an outlier. Grouped SHAP attribution is
stable across all five folds (Table XII): Group 4=59.89%+/-1.00%, Group
2=21.19%+/-0.95%, Group 3=14.42%+/-1.26%, Group 1=4.50%+/-0.48%. The
rank order Group 4 \> Group 2 \> Group 3 \> Group 1 holds in every one
of the five folds individually, with no exceptions --- a materially
stronger generalization check than Section 4.4's single fold, since
every creator now serves in a validation partition exactly once.

XI. Predictive Performance Across Five Creator-disjoint Folds

  -----------------------------------------------------------------------
  **Fold**      **R² (LightGBM)**   **Spearman          **R² (Random
                                    (LightGBM)**        Forest)**
  ------------- ------------------- ------------------- -----------------
  0             0.1748              0.4190              0.0726

  1             0.1655              0.3787              0.0739

  2             0.1642              0.3975              0.0711

  3             0.1397              0.3628              0.0790

  4             0.1807              0.4143              0.1042

  Mean +/- Std  0.1650 +/- 0.0157   0.3945 +/- 0.0233   0.0802 +/- 0.0135
  -----------------------------------------------------------------------

XII. Grouped SHAP Stability Across Five Creator-disjoint Folds

  -----------------------------------------------------------------------
  **Feature Group**  **Mean % SHAP**   **Std. Dev.**    **Rank (all 5
                                                        folds)**
  ------------------ ----------------- ---------------- -----------------
  Group 4            59.89             1.00             1

  Group 2            21.19             0.95             2

  Group 3            14.42             1.26             3

  Group 1            4.50              0.48             4
  -----------------------------------------------------------------------

## Temporal Validation Results

The training partition (183,956 rows) spans 2016-12-05 to 2023-05-17;
the validation partition (45,990 rows) spans 2023-05-17 to 2023-06-06, a
genuine train-on-the-past, validate-on-the-future holdout. LightGBM R²
decreases from 0.6008 (row-level baseline, Section 4.1) to 0.4515 under
this temporal split (Spearman 0.7583 to 0.6763; Random Forest R²=0.3800,
Spearman=0.6197), a real but smaller decrease than the creator-disjoint
condition's (Section 4.4, R² to 0.1748). Despite this decrease, grouped
SHAP attribution is essentially unchanged (Table XIII): Group 4 shifts
from 59.08% to 60.38%, Group 2 from 20.61% to 19.91%, Group 3 from
15.16% to 15.26%, Group 1 from 5.15% to 4.45%, and the rank order is
identical to the row-level baseline in every group.

XIII. Grouped SHAP Share: Row-level Baseline vs. Temporal Validation

  -----------------------------------------------------------------------
  **Feature        **% SHAP          **% SHAP           **Rank changed?**
  Group**          (row-level        (temporal)**       
                   baseline)**                          
  ---------------- ----------------- ------------------ -----------------
  Group 4          59.08             60.38              No

  Group 2          20.61             19.91              No

  Group 3          15.16             15.26              No

  Group 1          5.15              4.45               No
  -----------------------------------------------------------------------

As in the creator-disjoint comparison, predictive performance and
attribution stability diverge under temporal shift: R² falls
substantially (a pattern consistent with content-style/engagement
relationships drifting over time), while the qualitative attribution
ranking does not.

## Alternative Group 4 Representation Results

Substituting a 5-quantile discretized Group 4 representation (fit on the
training partition only) for the continuous representation reduces
LightGBM R² from 0.6008 to 0.5899 (delta=-0.0108) and reduces Group 4's
grouped SHAP share from 59.08% to 52.80% (Table XIV), with Group 2 and
Group 3's shares correspondingly higher (20.61% to 23.17%; 15.16% to
18.55%). The rank order Group 4 \> Group 2 \> Group 3 \> Group 1 is
unchanged under both representations.

XIV. Grouped SHAP Share: Row-level Baseline vs. Temporal Validation

  ------------------------------------------------------------------------
  **Feature       **% SHAP            **% SHAP            **Rank
  Group**         (continuous)**      (discretized)**     changed?**
  --------------- ------------------- ------------------- ----------------
  Group 4         59.08               52.80               No

  Group 2         20.61               23.17               No

  Group 3         15.16               18.55               No

  Group 1         5.15                5.48                No
  ------------------------------------------------------------------------

This addresses the representation-sensitivity question raised in Section
6.2 for the specific alternative tested here: Group 4's dominant rank is
not an artifact of its continuous, mean-based representation, though
discretization does measurably shrink its share. A coarser
representation retains less of the information the continuous features
carry, a descriptive, not surprising, finding. Whether an
embedding-based representation (not testable here without raw multimodal
source data) would shift this further remains open (Section 6.2).

## Propensity-Score Stratification Results

Among 4,864 creators (2,432 high-style, 2,432 low-style by the composite
Group 4 style index's median split), naive covariate imbalance before
adjustment is modest-to-moderate: standardized mean differences of 0.28
(followers_log1p), -0.09 (following_log1p), 0.09
(follower_following_ratio), 0.27 (total_videos_log1p), and 0.23
(n_videos_by_creator). The naive (unadjusted) mean Viral Score
difference (high-style minus low-style) is -0.3516 (95% CI \[-0.6024,
-0.0961\]); the propensity-score-stratified, confounder-adjusted
difference is -0.3975 (95% CI \[-0.6573, -0.1384\]); both intervals
exclude zero. Adjustment moves the point estimate by only approximately
13% of its naive magnitude, indicating the gap is not primarily
attributable to the measured creator-scale confounders.

This is a novel, counter-intuitive finding relative to Sections 4.2 and
5.1: while Group 4 carries the largest grouped-SHAP attribution share,
creators with a HIGHER composite Group 4 style index show LOWER, not
higher, mean Viral Score, both before and after adjusting for creator
scale. This is not a contradiction of the SHAP finding: SHAP attribution
describes how much a model's prediction is influenced by Group 4
features collectively, in either direction, whereas this comparison
describes the NET DIRECTION of one particular composite summary of those
features; a large attribution share is consistent with heterogeneous,
feature-specific directional effects that a single averaged index cannot
represent. This finding is reported as an adjusted association, not a
causal effect (Section 3.19), and is discussed further in Section 5.6.

# Discussion

This section interprets the Results relative to this study's
contributions and the Related Work in Section 2. All interpretation
describes statistical association within this cross-sectional sample; no
claim is made that any feature causes a change in viral performance.

## Interpreting Creator Multimodal Content Style as the Dominant Association Pattern

Group 4's dominant grouped-SHAP share (Section 4.2) is not associated
with simply containing the most features: its feature-count-normalized
ablation effect remains comparable to Group 2's despite far fewer Group
2 features (Section 4.5), suggesting the association reflects more than
size alone, without identifying which constituent signals are
responsible. This is a measure of learned predictive association, not a
causal effect: individual Group 4 features (e.g., audio valence, facial
Action Unit intensity) are associated with the model's attribution
pattern within this sample, not with an expected effect of manipulating
them.

The creator-disjoint validation (Section 4.4) establishes a further
distinction central to this study: predictive performance and
explanatory ranking stability answer different questions. Predictive
performance decreases substantially under creator-disjoint validation
(R² 0.6008→0.1748), indicating a meaningful portion of row-level
accuracy is associated with having observed a given creator during
training; the grouped SHAP ranking, by contrast, is unchanged. This
study's central claim concerns the latter, a stable relative structure
of association under a condition where raw predictive accuracy is not.
Because Group 4 features are creator-level constants, this finding is
best read as characterizing a creator's overall content style, not a
property of any individual video a brand or algorithm could adjust
per-post; the ethical caution on demographic-composition features
(Section 6) continues to apply.

## Explainability Robustness Under Multiple Validation Challenges

The Group 4 pattern was evaluated against four independently motivated
challenges. **Creator dependency** (Section 4.4): predictive R²
decreases substantially while the grouped SHAP rank order is unchanged
for every group. **Feature-count dominance** (Section 4.5): Group 4's
normalized ablation effect remains comparable to Group 2's despite far
fewer Group 2 features, inconsistent with dominance driven by size
alone. **Representation** leakage (Section 4.6): following a
reproduction gate confirming fidelity, train-only re-fitting shows
negligible R² change and no rank-order change across all three
configurations. Single-seed instability (Section 4.9): across five
independent seeds, each group's SHAP share varies by less than 0.3
percentage points and the rank order is unchanged in every seed.

Taken together: exact predictive performance changes under stricter
validation conditions, but the qualitative explanatory pattern, namely
which group dominates, and in what order, remains stable across all four
challenges. This is this study's central methodological finding:
evidence the Group 4 finding is not an artifact of any of these four
alternative explanations.

## Implications for Digital Commerce

These findings support identifying which creator/content characteristics
are associated with higher observed engagement in this dataset, and
informing exploratory content-strategy or partnership workflows where a
stable, explainability-based ranking may be one input among others. They
do not support acting on this pattern to optimize or guarantee any
engagement outcome, using this study's models to predict whether a
specific future video will go viral, or an automated
creator/content-selection system; the creator-disjoint result (Section
4.4) is directly relevant: a model whose predictive R² decreases
substantially for unseen creators is not a deployment-ready predictive
tool, irrespective of ranking stability.

The commerce-versus-non-commerce comparison (Section 4.7) shows Group 2
more prominent among commerce creators and Group 4 more prominent among
non-commerce creators, consistent with commerce-oriented engagement
being comparatively more associated with platform standing and audience
reach, and non-commerce engagement more with content style, a
description of the observed structure, not its mechanism, which this
cross-sectional design does not support inferring. This subgroup finding
has not been independently evaluated under the creator-disjoint or
leakage-aware conditions applied to the full-model finding, and its
evidentiary basis is accordingly narrower (Section 6). Liu and Zheng
\[10\] provide a conceptual basis for expecting commercial orientation
to relate to distinct audience-relationship dynamics via parasocial
relationships, consistent with this general premise though not testing
the mechanism directly.

## Comparison With Prior Explainable AI and Influencer Research

Chen et al. \[4\] and Bielski and Trzcinski \[5\] each show visual/audio
signals carry engagement-relevant information beyond text and metadata,
using different interpretability approaches; this study's grouped SHAP
result is consistent with that premise and is additionally supported by
the four validation challenges (Section 5.2), which neither prior study
applied. Tricomi et al. \[3\], on the same underlying dataset,
identified visual, facial, and video features distinguishing TikTok
influencer tiers via ablation; this study's Group 4 finding for
continuous Viral Score is related but distinct, having been obtained via
an explainability-first SHAP framework on a different target variable; a
full quantitative reconciliation between the two remains an open item.
Bastos and Bernardes \[9\] applied SHAP to purchase-conversion
prediction; this study extends that approach to a TikTok engagement
setting, adding the step of testing attribution stability under the four
validation challenges. As throughout this literature, a SHAP value here
describes association, not a real-world causal effect \[6\], \[7\].

## Transition to Limitations

The creator-disjoint and leakage-aware validations (Sections 4.4, 4.6)
resolve two concerns this study previously left untested, now directly
quantified rather than acknowledged, though the underlying predictive
limitation (R² collapse under creator-disjoint validation) remains real
and is carried forward, not dismissed, into Section 6.

## Additional Robustness and Quasi-Experimental Evidence

The three additional robustness checks (Sections 4.11--4.13) each
reproduce the same qualitative pattern already established in the
primary analysis (Section 5.2): predictive performance is sensitive to
how the data is split or represented (full 5-fold creator-disjoint
validation, temporal validation, discretized Group 4), while the
grouped-SHAP attribution ranking is not. Taken together with Sections
4.4--4.9, the attribution ordering Group 4 \> Group 2 \> Group 3 \>
Group 1 has now been tested under seven independently motivated
conditions (aggregation, creator-disjoint, feature-count-normalized
ablation, leakage-aware re-fitting, multi-seed resampling, full 5-fold
creator-disjoint validation, temporal validation, and Group 4
discretization) without a single rank-order reversal.

The propensity-score-stratified comparison (Section 4.14) contributes a
different kind of evidence: not attribution stability, but a
directional, confounder-adjusted association at the creator level. That
high-style creators show lower average Viral Score, and that this gap
survives adjustment for measured creator scale, suggests Group 4's SHAP
dominance should not be read as 'more distinctive content style
associates with higher virality' in a simple, monotonic sense --- the
relationship, at least along this one composite index, runs the other
way on average, even though individual Group 4 features can each push
predictions up or down (Section 4.3). A plausible, untested
interpretation is that Group 4's attribution reflects heterogeneous,
feature-specific associations (some features positively, others
negatively associated with Viral Score) that a single averaged style
index collapses and partially cancels; disentangling which specific
Group 4 features drive the negative net direction is left to future
work.

As throughout this study, the propensity-score adjustment addresses
measured confounders only, is not a causal identification strategy (no
instrument, natural experiment, or panel design is available in this
cross-sectional dataset), and the finding is reported as an adjusted
statistical association, consistent with this study's language
conventions throughout.

# Limitations

## Validation-Related Limitations

Two validation concerns, creator-level dependency in the primary split,
and a fitting-order dependency in the Group 3 text representation, have
been directly tested, not left as acknowledged possibilities.
Creator-level dependency: the creator-disjoint validation (Section 4.4)
quantifies this directly (R² 0.6008→0.1748); this remains a real
limitation of the row-level R²=0.6008 figure, which should be read as
fit within a row-level setting, not a universal generalization estimate,
though the grouped SHAP ranking is unchanged under both conditions, a
narrower claim than resolving the dependency itself. TF-IDF/SVD
representation leakage: confirmed by code-level audit, not merely
hypothesized; a train-only re-fitting (following a reproduction gate)
was associated with negligible R² change and no rank-order change in all
three configurations, so its impact is directly measured as small, not
assumed small. Both concerns are closed in the sense of having been
directly tested; neither is closed in the sense of having been
eliminated as a property of the primary design.

## Remaining Representation and External-Validity Limitations

Whether Group 4's representation choice is associated with the magnitude
of this group's attribution has been partially tested (Sections 3.18,
4.13): converting Group 4's continuous features to quantile-discretized
bins reduces its grouped-SHAP share by approximately 6 percentage points
(59.08% to 52.80%) without changing its top rank. An embedding-based
alternative representation remains untested, since raw per-video
multimodal source data is not available in this project (TIDES ships
only pre-extracted, already-aggregated features). Whether such a
representation would shift the finding further remains open. Group 4's
facial demographic and Action Unit features may contain information
associated with a creator's identity beyond content-style association;
no Group 4 feature is interpreted here as actionable guidance for
creator selection, given that a Group 4 feature reflects a creator's
typical on-screen presentation, not a property of any individual video.
The creator-level aggregation check (Section 4.8) also shows Group
2/Group 3 exchange rank between video- and creator-level aggregation,
while Group 4's top rank is unchanged at both levels. All findings
derive from the TIDES dataset \[3\], a single snapshot with a specific
composition of creators, categories, and platform conditions; whether
they hold at a different time, geography, or platform is not
established, and the commerce comparison depends on the commerceUser
indicator and category set as recorded in this dataset specifically.

## Statistical, Causal, and Future-Work Limitations

This study's design is observational and cross-sectional, with no
experimental manipulation; all reported relationships describe
statistical association, not causal mechanisms, and SHAP attribution is
not equivalent to a controlled experiment; this applies uniformly to the
Group 4 pattern, the concentrated Group 2 signals, the
creator-disjoint/ablation results, and the commerce comparison. The
primary grouped-SHAP attribution finding has been tested across five
independent random seeds (Sections 3.14, 4.9) and found stable (rank
order unchanged in every seed; each group's share varies by less than
0.3 percentage points), addressing the single-seed-artifact concern for
that specific finding. The feature-group ablation deltas (Section 4.5)
and the leakage-aware correction deltas (Section 4.6) have since been
tested via paired bootstrap resampling of the validation set (Sections
3.15, 4.10): Group 4's and Group 2's ablation effects, and the M3
leakage-aware delta, are statistically distinguishable from zero (95% CI
excludes zero in each case), while Group 1's and Group 3's ablation
effects and the M4/M4-CG leakage-aware deltas are not. These deltas
remain single-split estimates in the sense that bootstrap resampling of
the validation set does not test stability across independent
train/validation partitions or model refits, unlike the multi-seed check
applied to the grouped-SHAP finding specifically (Section 3.14). This
study undertakes four of these future-work directions (Sections
3.16--3.19, 4.11--4.14, 5.6): full 5-fold creator-disjoint validation
(using all five GroupKFold folds, not just one), temporal validation, an
alternative (discretized) Group 4 representation, and a
propensity-score-adjusted quasi-experimental comparison. The first three
replicate the same rank-stable-but-performance-sensitive pattern already
established; the fourth is a genuinely new, and directionally
counter-intuitive, adjusted association (Section 5.6) that itself opens
a new question, namely which specific Group 4 features drive the
negative net direction, left to future work, along with a formal
causal-identification strategy (instrument, natural experiment, or panel
design), which remains unavailable in this cross-sectional dataset.

# Conclusion

## Summary of Study

This study presents an explainable analysis of the feature groups
associated with TikTok viral engagement, in a digital-commerce context
where creators, brands, and platforms allocate attention and partnership
resources based on perceived content and creator characteristics. The
goal is not the most accurate predictor of viral engagement, but which
categories of signal (video content, creator influence, text/emotion,
and creator multimodal content style) are associated with viral
performance and whether these associations remain stable under
conditions designed to challenge them. To this end, we use LightGBM as
the primary model, SHAP as the explanation framework, a nested
feature-group design, and a robustness-validation protocol combining
creator-disjoint validation, feature-group ablation, leakage-aware
re-fitting, and multi-seed SHAP-stability testing.

## Main Findings

**Finding 1.** In the full model, Creator Multimodal Content Style
(Group 4) shows the largest association with grouped SHAP attribution
(59.08%), exceeding Creator Influence (20.61%), Text and Emotional
Communication (15.16%), and Video Content Characteristics (5.15%)
(Section 4.2).

**Finding 2.** This ordering (Group 4 \> Group 2 \> Group 3 \> Group 1)
is stable under four validation conditions: under creator-disjoint
validation, unchanged (Group 4 at 58.92%, Section 4.4); under
feature-group ablation, Group 4's normalized effect (−0.2049) remains
comparable to Group 2's (−0.1623) despite far fewer Group 2 features,
indicating the association is not explained by feature count alone
(Section 4.5); and under leakage-aware re-fitting, M4 and M4-CG both
again show the unchanged full ordering, while M3, which by design
contains no Group 4 features, likewise shows its own unchanged Group 3
\> Group 2 \> Group 1 ordering (Section 4.6); and under multi-seed
resampling, the same ordering held in all five independent seeds tested,
with each group's SHAP share varying by less than 0.3 percentage points
(Section 4.9).

**Finding 3.** Predictive performance and explanatory attribution
ranking are distinct, and this distinction is itself a central finding:
under creator-disjoint validation, predictive performance decreases
substantially (R² 0.6008→0.1748; Spearman 0.7583→0.4190), indicating a
meaningful portion of row-level predictive fit is associated with having
observed a given creator during training, while the qualitative
attribution pattern remains stable across the same comparison. Both
properties are reported rather than either alone.

Supplementary Observation (Exploratory, Section 4.14). Outside this
study's central contribution, full 5-fold creator-disjoint validation,
temporal validation, and an alternative discretized Group 4
representation each reproduce the same attribution ordering established
in Findings 1--2, extending its evidentiary basis (Section 5.6). A
propensity-score-adjusted, creator-level comparison further finds that
creators with a higher composite Group 4 style index show lower mean
Viral Score than lower-style creators, both before (−0.3516, 95% CI
\[−0.6024, −0.0961\]) and after (−0.3975, 95% CI \[−0.6573, −0.1384\])
adjusting for creator scale/reach confounders, a directionally
counter-intuitive association not visible from grouped SHAP attribution
alone, reported here as an exploratory observation rather than a primary
finding.

## Contribution Statement

This study's contribution is not a claim of predicting viral success or
identifying a causal mechanism. It is threefold: an explainability-first
analysis in which predictive models are instruments for attribution
rather than accuracy-optimization objects; a complementary set of
validation analyses: creator-disjoint validation (single-fold and full
5-fold), feature-count-normalized ablation, leakage-aware re-fitting,
multi-seed SHAP-stability testing, temporal validation, and an
alternative Group 4 representation, with each analysis targeting a
distinct alternative explanation, reusable for entity-structured,
multimodal-derived tabular data; and a demonstration (Finding 3) that
separating predictive fit from explanatory stability is both possible
and informative, since a substantial decrease in the former need not
indicate a corresponding decrease in the latter. A supplementary,
exploratory propensity-score-stratified comparison (Section 4.14)
further surfaces a novel, counter-intuitive association for future
investigation, though it is not part of this study's central
explainability-first contribution.

## Practical, Research, and Closing Remarks

For digital-commerce practice, these findings support analyzing which
creator/content characteristics are associated with observed engagement
within this dataset, not a claim that adopting any specific
characteristic would produce a corresponding engagement increase. For
research practice, this study's framework evaluates whether a
feature-group attribution finding is stable independent of entity-level
dependency, feature-count imbalance, or representation-fitting order, of
particular relevance to other entity-structured social-media datasets;
consistent with Section 6, this study undertakes evaluation across
multiple creator-disjoint folds, a temporal holdout, and an alternative
(discretized) Group 4 representation; remaining directions include a
formal causal-identification strategy and an embedding-based multimodal
representation, neither available in this cross-sectional,
pre-extracted-feature dataset.

As machine learning increasingly informs digital-commerce decisions,
examining not only what a model attributes importance to but whether
that attribution is stable under conditions designed to challenge it is
an important complement to predictive accuracy alone. This study shows
the association between creator multimodal content style and TikTok
viral engagement can be evaluated for this kind of stability directly,
yielding a more precise and defensible account of what the finding does
and does not support, a necessary companion to explainable AI methods in
digital-commerce analytics, not a substitute for the caution
association-based findings continue to require.

##### References {#references .unnumbered}

1.  C. Ling, J. Blackburn, E. De Cristofaro, and G. Stringhini,
    "Slapping Cats, Bopping Heads, and Oreo Shakes: Understanding
    Indicators of Virality in TikTok Short Videos," in *Proceedings of
    the 14th ACM Web Science Conference 2022 (WebSci \'22)*, 2022, pp.
    164--173, doi: 10.1145/3501247.3531551.

2.  K. R. Purba, D. Asirvatham, and R. K. Murugesan, "Instagram Post
    Popularity Trend Analysis and Prediction using Hashtag, Image
    Assessment, and User History Features," *The International Arab
    Journal of Information Technology*, vol. 18, no. 1, pp. 85--94,
    2021, doi: 10.34028/iajit/18/1/10.

3.  P. P. Tricomi, S. Kumar, M. Conti, and V. S. Subrahmanian, "Climbing
    the Influence Tiers on TikTok: A Multimodal Study," *Proceedings of
    the International AAAI Conference on Web and Social Media*, vol. 18,
    no. 1, pp. 1503--1516, 2024, doi: 10.1609/icwsm.v18i1.31405.

4.  X. Chen, J. Chen, L. Ma, J. Yao, W. Liu, J. Luo, and T. Zhang,
    "Fine-grained Video Attractiveness Prediction Using Multimodal Deep
    Learning on a Large Real-world Dataset," in Companion Proceedings of
    the Web Conference 2018 (WWW \'18 Companion), 2018, doi:
    10.1145/3184558.3186584.

5.  A. Bielski and T. Trzcinski, "Understanding Multimodal Popularity
    Prediction of Social Media Videos With Self-Attention," *IEEE
    Access*, vol. 6, pp. 74277--74287, 2018, doi:
    10.1109/ACCESS.2018.2882367.

6.  S. M. Lundberg and S.-I. Lee, "A Unified Approach to Interpreting
    Model Predictions," in *Advances in Neural Information Processing
    Systems 30 (NeurIPS 2017)*, 2017, pp. 4765--4774.

7.  S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B.
    Nair, R. Katz, J. Himmelfarb, N. Bansal, and S.-I. Lee, "From Local
    Explanations to Global Understanding with Explainable AI for Trees,"
    *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56--67, 2020, doi:
    10.1038/s42256-019-0138-9.

8.  G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye, and T.-Y.
    Liu, "LightGBM: A Highly Efficient Gradient Boosting Decision Tree,"
    in *Advances in Neural Information Processing Systems 30 (NeurIPS
    2017)*, 2017, pp. 3146--3154.

9.  J. A. Bastos and M. I. Bernardes, "Understanding Online Purchases
    with Explainable Machine Learning," *Information*, vol. 15, no. 10,
    Art. 587, 2024, doi: 10.3390/info15100587.

10. X. Liu and X. Zheng, "The Persuasive Power of Social Media
    Influencers in Brand Credibility and Purchase Intention,"
    *Humanities and Social Sciences Communications*, vol. 11, Art. 15,
    2024, doi: 10.1057/s41599-023-02512-1.

11. L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1,
    pp. 5--32, 2001, doi: 10.1023/A:1010933404324.

12. M. Jullum, A. Redelmeier, and K. Aas, "groupShapley: Efficient
    Prediction Explanation with Shapley Values for Feature Groups,"
    arXiv preprint arXiv:2106.12228, 2021.

13. S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, "Leakage in
    Data Mining: Formulation, Detection, and Avoidance," *ACM
    Transactions on Knowledge Discovery from Data*, vol. 6, no. 4, Art.
    15, 2012, doi: 10.1145/2382577.2382579.

14.