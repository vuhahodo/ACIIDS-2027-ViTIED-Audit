---
title: CSoNet2026_Viral_Score_Prediction
type: note
permalink: rivf-engagement-benchmark/main-reference/cso-net2026-viral-score-prediction
---

# Predicting TikTok Viral Score from Public Video Snapshots: A Controlled Study of Metadata, Caption–Hashtag, and Creator Signals

**Nga Le-Thi-Thu**<sup>1,*</sup> [ORCID: 0000-0003-3709-1076]  
**Thanh Truong-Cong-Hoang**<sup>1</sup> [ORCID: 0009-0005-4436-3799]  
**Bich Le-Thi-Ngoc**<sup>1</sup> [ORCID: 0009-0000-4081-8075]  
**Ha Do-Phuc-Vu**<sup>1</sup> [ORCID: 0009-0004-8291-3563]  
**Phu Doan-Hoang-Thien**<sup>2</sup> [ORCID: 0009-0009-3085-8001]  
**Kiet Tran-Quoc**<sup>3</sup> [ORCID: 0009-0005-5376-6952]

<sup>1</sup> Vietnam–Korea University of Information and Communications Technology, The University of Danang, Vietnam  
<sup>2</sup> University of Science and Technology, The University of Danang, Vietnam  
<sup>3</sup> University of Science and Education, The University of Danang, Vietnam

**Emails:** lttnga@vku.udn.vn, thanhtch.22git@vku.udn.vn, bichltn.22it@vku.udn.vn, hadpv.23ai@vku.udn.vn, 102230313@sv1.dut.udn.vn

## Abstract

Predicting the engagement potential of short-form videos before or shortly after publication is valuable for creator analytics, influencer selection, and campaign planning. This paper presents a reproducible framework for predicting the TikTok Viral Score from publicly available video snapshots. The Viral Score is defined as an engagement-based target that integrates likes, comments, shares, and saves, normalized by the number of views to provide a unified measure of video popularity.

Five machine-learning models are evaluated, including Random Forest, XGBoost, LightGBM, CatBoost, and Linear Regression. To systematically investigate the predictive contribution of different information sources, three progressively enriched feature sets are designed: SetA, consisting of video metadata, posting time, and audio-related features; SetB, which extends SetA with caption and hashtag representations; and SetC, which further incorporates static creator-profile attributes together with time-aware creator-history features. This incremental design enables a direct assessment of how each feature group contributes to Viral Score prediction.

Experimental results on the streaming test set show that Random Forest with SetC achieves the strongest global ranking performance, reaching a Stream Spearman correlation of 0.4298 and a Kendall correlation of 0.297, while LightGBM with SetC attains the highest Precision@Top10% of 0.341. The findings demonstrate that caption and hashtag features provide substantial predictive signals beyond video metadata, whereas creator-related features contribute the largest performance gains. Grouped SHAP analysis further confirms that creator-history dominates the predictive behavior of SetC, while textual features remain complementary, particularly for Top-K ranking tasks.

**Keywords:** TikTok engagement prediction; viral score prediction; video metadata; creator-history features; global ranking; Top-K ranking.

## 1. Introduction

Short-form video platforms have become a dominant channel for online communication, entertainment, and influencer marketing. On TikTok, creators, agencies, and brands increasingly require reliable estimates of a video's engagement potential before publication or during the early stages of its lifecycle, when observed engagement remains sparse and unstable. Two major sources of predictive signals have been widely considered for this task: who publishes the content, such as creator history and follower profile, and what is published, such as video content, captions, and hashtags. From a practical perspective, understanding which source contributes more substantially to Viral Score prediction has direct implications for resource allocation. Specifically, it informs whether greater effort should be invested in collecting creator-history information or in optimizing textual content such as captions and hashtags.

Predicting the popularity of social media content has been extensively studied across multiple platforms, with previous work focusing on images, videos, and textual descriptions. Purba et al. predicted Instagram engagement rates using hashtags, image quality assessment, metadata, and user-history features, demonstrating that historical user information provides an important signal for explaining the large variation in engagement across users, alongside image quality, posting time, and content characteristics [1]. Similarly, Mazloom et al. investigated multimodal visual and textual representations for Instagram posts but did not explicitly isolate the contribution of creator-related features [2]. More recent studies have increasingly explored multimodal learning by integrating video representations, textual information, user metadata, and contextual attributes to improve popularity prediction [3–6].

Another important challenge is the temporal maturity of the prediction target. Haimovich et al. investigated popularity prediction over arbitrary forecasting horizons using both static and dynamic features within a Hawkes-process framework [7]. More recently, the SMTPD benchmark highlighted that many existing popularity-prediction studies overlook temporal alignment among samples and proposed temporal dynamics as an independent evaluation dimension for future research [8].

Research focusing specifically on TikTok has also provided valuable insights into engagement modeling. Lau et al. analyzed TikTok engagement using normalized interactions—including likes, comments, shares, and saves relative to view counts—to characterize user engagement more comprehensively [9]. Ho et al. introduced the ViTIED dataset, which contains TikTok video snapshots together with a predictive framework for influencer engagement, reporting strong performance for LightGBM-based models [10]. Using TikTok data, Tricomi et al. further examined how creator influence tiers are associated with the engagement achieved by their videos [11].

Despite these advances, existing studies provide limited evidence regarding the relative predictive value of different information sources for TikTok engagement prediction. In particular, it remains unclear whether video metadata, caption–hashtag representations, or creator-related signals contribute most substantially to Viral Score prediction before or shortly after publication. Rather than treating Viral Score as a universal definition of virality, we regard it as an engagement-oriented target derived from publicly observable interactions, including likes, comments, shares, and saves, normalized by view counts.

This study addresses the problem of predicting the Viral Score of TikTok video snapshots collected before or shortly after publication. Our experiments are explicitly designed to isolate the contribution of different feature groups through a controlled incremental feature-setting design. We utilize the publicly available ViTIED dataset [10]. While Ho et al. [10] demonstrated the feasibility of a predictive framework for TikTok influencer engagement, our work leverages the processed ViTIED data to answer a more focused research question: **How do video metadata, caption–hashtag representations, and creator-profile/history features contribute to Viral Score prediction?**

Unlike previous studies that primarily integrate multiple information sources to maximize predictive performance, we conduct a controlled comparison between metadata and video-context features, caption–hashtag representations, and creator-related signals. Furthermore, we complement predictive evaluation with model interpretability through grouped SHAP analysis, explicitly quantifying the contribution of creator-history, creator-profile, and creator-tier features within SetC, rather than merely describing engagement differences across creator tiers as in [11].

In addition, because Viral Score may not be directly comparable across videos with different publication times and engagement maturities, the temporal considerations highlighted in [7, 8] motivate our investigation of target-age effects. Specifically, the streaming test set exhibits a substantially higher median target age than the training set; therefore, we further evaluate model robustness after target-age normalization.

The main contributions of this paper are summarized as follows:

- We develop a reproducible framework for predicting TikTok Viral Score from publicly available video snapshots, including target reconstruction, snapshot aggregation, feature extraction, regression and ranking evaluation, robustness assessment, and model interpretation.
- We perform a controlled comparison of five machine-learning models—Random Forest, XGBoost, LightGBM, CatBoost, and Linear Regression—under three progressively enriched feature settings: SetA, SetB, and SetC.
- We analyze target-age distribution shift, evaluate robustness through five-fold cross-validation and target-age normalization, and interpret model behavior using grouped SHAP importance.
- We quantify the contribution of each feature group using grouped SHAP analysis and demonstrate that global-ranking performance and Top-K retrieval performance respond differently to different categories of predictive signals.

The remainder of this paper is organized as follows. Section 2 describes the proposed methodology, including the construction of the Viral Score target, feature engineering, model training, and evaluation protocol. Section 3 presents the experimental results, including ranking performance, robustness analysis, and SHAP-based model interpretation. Finally, Section 4 concludes the paper and discusses future research directions.

## 2. Methodology

### 2.1. Overall Framework

Figure 1 presents the overall workflow of the proposed framework. Starting from publicly available TikTok snapshots, the pipeline consists of six consecutive stages: data collection, data preprocessing and Viral Score construction, feature engineering, model training, performance evaluation with robustness analysis, and model interpretation through grouped SHAP.

![Figure 1. Overall workflow of the proposed framework](viral_markdown_assets/figure1_workflow.png)

*Figure 1. Overall workflow of the proposed framework.*

### 2.2. Dataset and Viral Score Construction

This study is based on the processed ViTIED dataset [10], which consists of publicly available TikTok video snapshots. Because multiple snapshots may correspond to the same video, all snapshots belonging to the same video were aggregated into a single video-level record. Table 1 summarizes the number of video-level records in each data split after snapshot aggregation.

**Table 1. Number of video-level records after snapshot aggregation**

| Dataset | Train | Validation | Test | Total |
|---|---:|---:|---:|---:|
| Number of video-level records | 5,927 | 1,482 | 1,705 | **9,114** |

To investigate how video metadata, caption–hashtag representations, and creator-profile/history features contribute to Viral Score prediction, as well as whether their contributions remain consistent across different learning algorithms, we design three nested feature sets, denoted by $\mathrm{SetA} \subset \mathrm{SetB} \subset \mathrm{SetC}$:

- **SetA** serves as the metadata-only baseline, comprising features directly associated with the video and its publication context, including video metadata and video-context attributes. It deliberately excludes caption and hashtag information, creator-profile attributes, and creator-history features.
- **SetB** extends SetA by incorporating TF-IDF representations of captions and hashtags, followed by dimensionality reduction using truncated Singular Value Decomposition (SVD). This feature set is designed to quantify the incremental predictive value of textual information beyond metadata alone.
- **SetC** further extends SetB by introducing creator-profile and time-aware creator-history features, forming the complete feature set. This configuration enables the additional contribution of creator-related signals to be evaluated independently of metadata and textual information.

To better represent creators with fewer than 1,000 followers, we extend the conventional creator-tier categorization by introducing an additional sub-nano bucket (<1K followers). This category is introduced solely for feature engineering and should not be interpreted as an independent influence tier as defined in [11]. Furthermore, the time-aware creator-history statistics summarize each creator's recent historical performance using only videos published prior to the target video, thereby preventing information leakage during model training.

#### Viral Score Construction

The Viral Score serves as the supervised-learning target and is computed from the engagement observed at the selected snapshot of each video. The cumulative numbers of views, likes, comments, shares, and saves recorded at the selected snapshot are used to construct the target. Following the normalized engagement-rate definition proposed by Lau et al. [9], the engagement rate of video $i$ is defined as

$$
ER_i = \frac{\mathrm{like}_i + \mathrm{comment}_i + \mathrm{share}_i + \mathrm{save}_i}{\max(\mathrm{view}_i, 1)} \times 100. \tag{1}
$$

Here, $ER_i$ represents the average number of public interactions generated per 100 views.

Because engagement rates on social media typically exhibit highly skewed distributions with a small number of extreme observations, the target variable is processed using percentile clipping (Winsorization). Rather than removing outliers, values exceeding the upper-percentile threshold are capped at the corresponding percentile value, thereby reducing the influence of extreme observations while preserving all training samples.

Let $q_L$ and $q_U$ denote the lower and upper clipping thresholds estimated from the engagement-rate distribution of the training split:

$$
q_L = \operatorname{Quantile}(ER_{\mathrm{train}}, \mathrm{TARGET\_LOWER\_Q}),
$$

$$
q_U = \operatorname{Quantile}(ER_{\mathrm{train}}, \mathrm{TARGET\_UPPER\_Q}).
$$

In our experiments, $\mathrm{TARGET\_LOWER\_Q}=0.00$ and $\mathrm{TARGET\_UPPER\_Q}=0.99$.

The engagement rates are first clipped using percentile-based Winsorization and then rescaled to the range $[0,100]$ using standard min–max normalization. Specifically, the clipped engagement rate is computed as

$$
\widetilde{ER}_i = \min\left(\max(ER_i, q_L), q_U\right). \tag{2}
$$

The final Viral Score is subsequently obtained by

$$
VS_i = 100 \times \frac{\widetilde{ER}_i-q_L}{q_U-q_L}. \tag{3}
$$

#### Target-Age Analysis

Target age is defined as the elapsed time between the posting time and the snapshot collection time (scrape time). This variable is monitored because older videos have had more time to accumulate user engagement, potentially affecting the observed Viral Score. Examining target age is therefore consistent with previous studies emphasizing the importance of prediction time, prediction horizon, and temporal alignment in popularity prediction [7, 8].

**Table 2. Comparison of target-age distributions across data splits**

| Comparison | Train median (hours) | Comparison-set median (hours) | Median difference | KS D-statistic | KS p-value | Robustness analysis required |
|---|---:|---:|---:|---:|---:|---|
| Validation vs. Train | 541.73 | 555.06 | 2.46% | 0.0286 | 0.2793 | No |
| Test vs. Train | 541.73 | 876.54 | 61.80% | 0.1927 | $1.76 \times 10^{-43}$ | Yes |

The validation set closely matches the training distribution, whereas the test set exhibits substantially older videos, with a median target age 61.80% higher than that of the training set. This discrepancy is further confirmed by the two-sample Kolmogorov–Smirnov (KS) test, which indicates a statistically significant distributional shift ($p=1.76\times10^{-43}$). Because the KS test can become overly sensitive for large sample sizes, we additionally report the KS D-statistic, which measures the maximum absolute difference between the two empirical cumulative distribution functions (ECDFs) [14]:

$$
D_{m,n}=\sup_x \left|F_m(x)-G_n(x)\right|. \tag{4}
$$

Here, $F_m(x)$ and $G_n(x)$ denote the empirical cumulative distribution functions of target age for the training set and the comparison set, respectively, with sample sizes $m$ and $n$. A larger value of $D_{m,n}$ indicates a greater discrepancy between the two distributions.

Since the Viral Score is computed from engagement observed at a specific snapshot, differences in target age may influence the amount of accumulated engagement available at the time of observation. To evaluate whether this temporal discrepancy affects model performance, we further assess model robustness under target-age normalization, as presented in Section 3.2.

### 2.3. Training Models and Evaluation

Five machine-learning models were evaluated in this study: Random Forest, XGBoost, LightGBM, Linear Regression, and CatBoost. Each model was trained using the three feature sets, resulting in a total of 15 experimental configurations. During model development, the training data were partitioned into fixed 80/20 training and validation splits. Regression performance was evaluated using the coefficient of determination ($R^2$), mean absolute error (MAE), and the generalization gap (Gap).

Both global-ranking and Top-K-ranking performance were evaluated on the streaming test set, as they represent two complementary objectives: accurately preserving the relative ordering of all videos and correctly identifying the most viral candidates. Global-ranking performance was assessed using Spearman's rank correlation coefficient and streaming Kendall's Tau between the predicted and observed Viral Scores.

For Top-K ranking, $K$ was defined as 10% of the streaming test set ($K=170$ out of 1,705 videos). Let $T_K$ denote the set of videos with the highest observed Viral Scores and $\widehat{T}_K$ denote the corresponding set selected according to the predicted Viral Scores. The Precision@K metric is defined as

$$
\operatorname{Precision@K}=\frac{|T_K\cap\widehat{T}_K|}{K}. \tag{5}
$$

Because $|T_K|=K$ by construction, Precision@K is equivalent to Recall@K. Therefore, only Precision@Top10% and NDCG@10% are reported for evaluating Top-K retrieval performance.

In addition to the primary evaluation, several complementary analyses were conducted to assess model robustness and improve the interpretability of the results:

1. Five-fold cross-validation was performed for all 15 experimental configurations, with all preprocessing steps and feature transformations refitted within each training fold to prevent information leakage.
2. Feature-ablation analysis was conducted on SetB and SetC to quantify the incremental predictive contribution of caption–hashtag representations and creator-profile/history features.
3. Model performance was re-evaluated after target-age normalization to examine robustness under the target-age distribution shift between the training and streaming test sets.

## 3. Experimental Results

### 3.1. Global Ranking and Top-K Ranking Performance

Table 3 presents the performance of all 15 experimental configurations on the global-ranking and Top-10%-ranking tasks. The best global-ranking performance is achieved by Random Forest with SetC, yielding a Spearman correlation of 0.4298 and a Kendall's Tau of 0.297. LightGBM with SetC ranks second in global ranking but achieves the strongest Top-K-ranking performance, with a Precision@Top10% of 0.341 and an NDCG@10% of 0.608.

A notable observation is the consistent monotonic improvement in global-ranking performance across all five learning algorithms. For every model, the ranking performance follows the same ordering:

$$
\mathrm{SetC} > \mathrm{SetB} > \mathrm{SetA}.
$$

This pattern indicates that progressively enriching the feature space with caption–hashtag representations and subsequently creator-profile/history features consistently improves the models' ability to rank videos according to their Viral Scores. Importantly, these improvements are observed on the streaming test set, suggesting that the additional feature groups enhance generalization rather than merely improving validation performance.

**Table 3. Global-ranking and Top-10%-ranking performance of the 15 experimental configurations**

| Feature set | Rank | Model | Spearman | Kendall | Precision@Top10% | NDCG@10% | $R^2$ | Gap | MAE |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| SetA | 1 | LightGBM | 0.2015 | 0.136 | 0.147 | 0.321 | -0.13 | 0.051 | 12.81 |
| SetA | 2 | Random Forest | 0.1997 | 0.136 | 0.200 | 0.324 | -0.81 | 0.078 | 15.39 |
| SetA | 3 | Linear Regression | 0.1939 | 0.131 | 0.229 | 0.374 | -0.82 | 0.076 | 15.12 |
| SetA | 4 | CatBoost | 0.1824 | 0.126 | 0.194 | 0.365 | -0.41 | 0.094 | 14.03 |
| SetA | 5 | XGBoost | 0.1659 | 0.113 | 0.224 | 0.349 | -0.87 | 0.075 | 15.91 |
| SetB | 1 | LightGBM | 0.3472 | 0.242 | 0.282 | 0.553 | 0.12 | 0.103 | 10.81 |
| SetB | 2 | Random Forest | 0.3188 | 0.226 | 0.288 | 0.503 | 0.04 | 0.153 | 11.70 |
| SetB | 3 | CatBoost | 0.2964 | 0.208 | 0.306 | 0.526 | 0.09 | 0.159 | 11.47 |
| SetB | 4 | XGBoost | 0.2760 | 0.192 | 0.265 | 0.487 | -0.12 | 0.196 | 12.78 |
| SetB | 5 | Linear Regression | 0.2336 | 0.159 | 0.224 | 0.390 | -0.51 | 0.092 | 14.27 |
| SetC | 1 | **Random Forest** | **0.4298** | **0.297** | 0.312 | 0.589 | 0.17 | 0.253 | **9.91** |
| SetC | 2 | **LightGBM** | 0.4205 | 0.292 | **0.341** | **0.608** | **0.18** | 0.264 | **9.91** |
| SetC | 3 | CatBoost | 0.3876 | 0.266 | 0.288 | 0.580 | **0.18** | 0.291 | 10.07 |
| SetC | 4 | XGBoost | 0.3829 | 0.269 | 0.300 | 0.532 | 0.14 | 0.298 | 10.57 |
| SetC | 5 | Linear Regression | 0.3480 | 0.239 | 0.294 | 0.543 | 0.15 | 0.297 | 10.72 |

The average generalization gap increases progressively across the three feature sets, from 0.0749 for SetA to 0.1406 for SetB and 0.2807 for SetC. Although SetC consistently delivers the strongest predictive performance, it also exhibits the largest generalization gap. This observation suggests that creator-profile/history features, while highly informative, may be more sensitive to temporal distribution shifts, particularly because the streaming test set contains substantially older videos than the training set in terms of target age.

In contrast to the global-ranking results, where SetC consistently outperforms the other feature sets, the performance differences between SetB and SetC become much smaller for Top-K ranking. Across Precision@Top10% and NDCG@10%, the relative ordering of the two feature sets varies depending on the learning algorithm. LightGBM and Random Forest achieve slightly better Top-K retrieval performance with SetC, whereas CatBoost shows a marginal advantage with SetB. Nevertheless, these differences are consistently small, suggesting that textual features alone already capture a substantial proportion of the information required for identifying the highest-ranking videos.

### 3.2. Robustness Analysis

#### 3.2.1. Robustness under Five-Fold Cross-Validation

Table 4 summarizes the five-fold cross-validation results for the three feature sets by reporting the mean and range of the evaluation metrics across the five learning algorithms. The five SetC configurations consistently outperform those of SetB and SetA, in agreement with the global-ranking results reported in Table 3.

**Table 4. Five-fold cross-validation performance summarized by feature set**

| Feature set | Validation Spearman mean (min–max) | Standard deviation mean (min–max) | Validation MAE mean (min–max) |
|---|---:|---:|---:|
| SetC | 0.6635 (0.6361–0.6728) | 0.0183 (0.0156–0.0229) | 7.7890 (7.6695–8.1728) |
| SetB | 0.4355 (0.3345–0.4676) | 0.0240 (0.0188–0.0351) | 9.8754 (9.6040–10.6250) |
| SetA | 0.2761 (0.2622–0.2913) | 0.0292 (0.0132–0.0363) | 11.0131 (10.8133–11.1585) |

The average validation Spearman correlation increases from 0.2761 for SetA to 0.4355 for SetB and 0.6635 for SetC, whereas the corresponding standard deviations remain consistently low. Moreover, the performance gaps between consecutive feature sets—approximately 0.23 for SetC–SetB and 0.16 for SetB–SetA—are substantially larger than the observed fold-to-fold variability. These results indicate that both caption–hashtag representations and creator-profile/history features provide consistent and robust improvements in validation-ranking performance, rather than reflecting random variation or fold-specific effects.

#### 3.2.2. Robustness under Target-Age Normalization

Table 5 reports the test results after target-age normalization. The 15 experimental configurations are grouped by feature set and ranked according to Stream Spearman. In addition to Stream Spearman, Kendall's Tau, $R^2$, Gap, and MAE are reported using the normalized target.

**Table 5. Performance after target-age normalization, grouped by feature set**

| Feature set | Rank | Model | Spearman | Kendall | $R^2$ | Gap | MAE |
|---|---:|---|---:|---:|---:|---:|---:|
| SetA | 1 | LightGBM | 0.1895 | 0.128 | -0.12 | 0.050 | 12.73 |
| SetA | 2 | Random Forest | 0.1620 | 0.113 | -0.83 | 0.103 | 15.43 |
| SetA | 3 | Linear Regression | 0.1522 | 0.104 | -0.83 | 0.098 | 15.04 |
| SetA | 4 | CatBoost | 0.1393 | 0.098 | -0.47 | 0.115 | 14.31 |
| SetA | 5 | XGBoost | 0.1237 | 0.087 | -0.92 | 0.120 | 16.02 |
| SetB | 1 | LightGBM | 0.3587 | 0.250 | 0.12 | 0.109 | 10.78 |
| SetB | 2 | Random Forest | 0.3079 | 0.223 | 0.04 | 0.164 | 11.57 |
| SetB | 3 | CatBoost | 0.2862 | 0.204 | 0.09 | 0.162 | 11.37 |
| SetB | 4 | XGBoost | 0.2671 | 0.190 | -0.13 | 0.206 | 12.69 |
| SetB | 5 | Linear Regression | 0.1992 | 0.138 | -0.51 | 0.120 | 14.19 |
| SetC | 1 | **LightGBM** | **0.4463** | **0.311** | **0.18** | 0.228 | **10.02** |
| SetC | 2 | **Random Forest** | **0.4445** | **0.309** | 0.17 | 0.232 | 10.05 |
| SetC | 3 | XGBoost | 0.3795 | 0.266 | 0.17 | 0.293 | 10.46 |
| SetC | 4 | CatBoost | 0.3678 | 0.255 | 0.16 | 0.308 | 10.32 |
| SetC | 5 | Linear Regression | 0.3277 | 0.229 | 0.14 | 0.312 | 10.88 |

After target-age normalization, SetC + LightGBM achieves the highest Stream Spearman (0.4463), followed closely by SetC + Random Forest (0.4445). Notably, all five SetC configurations remain the top-performing models, preserving the same ordering observed before normalization. This consistency confirms that the superiority of SetC is robust to differences in target-age distribution and supports the conclusion that creator-profile/history features improve global-ranking performance, rather than merely benefiting from the target-age shift between the training and streaming test sets.

### 3.3. SHAP-Based Model Interpretation

To complement the quantitative evaluation, SHAP was employed for post-hoc feature interpretation. Consistent with previous studies, SHAP is used as predictive evidence rather than causal evidence [12]. SHAP represents one of the two main approaches to interpreting multimodal Viral Score prediction. Unlike attention-based methods, which explain predictions by identifying influential frames or image regions within deep video models [13], this study adopts grouped SHAP importance to interpret the best-performing model for each feature set: LightGBM for SetA and SetB, and Random Forest for SetC. SHAP values were computed on a fixed validation subset and aggregated at the feature-group level.

![Figure 2. Grouped SHAP importance for SetA, SetB, and SetC](viral_markdown_assets/figure2_shap.png)

*Figure 2. Grouped SHAP importance for SetA, SetB, and SetC.*

Figure 2 shows that `topic_metadata` and `music_metadata` are the two most influential feature groups in SetA. In SetB, the dominant contributions come from `hashtag_text_svd` and `caption_text_svd`. After introducing creator-related information in SetC, `creator_history` becomes the most influential feature group, while the relative contributions of caption, hashtag, and metadata features decrease. Here, `creator_history` represents time-aware historical-performance statistics, whereas `creator_profile` comprises static creator attributes; both feature groups are included only in SetC.

The SHAP analysis supports three observations. First, creator-history consistently dominates the grouped SHAP importance in SetC, consistent with its superior ranking performance. Second, although creator-history contributes more strongly than caption–hashtag features, the advantage is not absolute, as richer TF-IDF/SVD representations partially reduce the performance gap. Third, the SHAP results should be interpreted strictly as predictive explanations at the feature-group level, rather than as evidence of causal relationships.

## 4. Conclusion

This paper presented a controlled comparative study of three categories of predictive signals for TikTok Viral Score prediction: video metadata/context, caption–hashtag representations based on TF-IDF/SVD, and creator-profile/history features. Five machine-learning models—Random Forest, XGBoost, LightGBM, CatBoost, and Linear Regression—were evaluated under three nested feature settings: SetA, SetB, and SetC.

Across all 15 experimental configurations, Random Forest with SetC achieved the best global streaming-ranking performance. Moreover, the monotonic performance pattern $(\mathrm{SetA}<\mathrm{SetB}<\mathrm{SetC})$ was consistently observed across all five models and was independently confirmed through both five-fold cross-validation and target-age normalization. The grouped SHAP analysis further identified creator-history as the dominant feature group, consistent with the observed performance gains obtained by incorporating creator-related signals.

Enriching the TF-IDF/SVD representations with bigrams and higher-dimensional embeddings consistently improved the global-ranking performance of SetB across most models without evidence of overfitting. Nevertheless, even the richest textual representation did not surpass SetC, indicating that creator-related features provide additional predictive information beyond caption and hashtag representations alone. For Top-K ranking, however, SetB remained competitive with SetC for several models, suggesting that textual features retain practical value for identifying high-potential videos despite their weaker global-ranking performance.

Future work will investigate richer textual representations by optimizing caption and hashtag embeddings separately and jointly integrating them with creator-history features within a unified feature set. Additional directions include adopting domain-adapted deep-language representations for TikTok captions and hashtags, incorporating visual and audio representations, and developing prediction models that explicitly account for different target-age conditions.

## Acknowledgments

This paper was supported by The University of Danang, Vietnam–Korea University of Information and Communication Technology.

## References

1. Purba, K. R., Asirvatham, D., & Murugesan, R. K. (2021). Instagram post popularity trend analysis and prediction using hashtag, image assessment, and user history features. *The International Arab Journal of Information Technology, 18*(1), 85–94.
2. Mazloom, M., Rietveld, R., Rudinac, S., Worring, M., & van Dolen, W. (2016). Multimodal popularity prediction of brand-related social media posts. In *Proceedings of the 24th ACM International Conference on Multimedia (MM 2016)* (pp. 197–201). ACM.
3. Ye, L., Zhang, Y., Wu, Y., Chen, Y.-P. P., Yu, J., Yang, W., & Song, Z. (2025). MVP: Winning solution to SMP Challenge 2025 video track. In *Proceedings of the 33rd ACM International Conference on Multimedia (MM 2025)* (pp. 1–7). ACM.
4. Wu, B., Liu, P., Cheng, W.-H., Liu, B., Zeng, Z., Wang, J., Huang, Q., & Luo, J. (2023). SMP Challenge: An overview and analysis of Social Media Prediction Challenge. In *Proceedings of the 31st ACM International Conference on Multimedia (MM 2023)* (pp. 9542–9548). ACM.
5. Lai, X., Zhang, Y., & Zhang, W. (2020). HyFea: Winning solution to Social Media Popularity Prediction for Multimedia Grand Challenge 2020. In *Proceedings of the 28th ACM International Conference on Multimedia (MM 2020)* (pp. 4565–4569). ACM.
6. Chen, J., Liang, D., Zhu, Z., Zhou, X., Ye, Z., & Mo, X. (2019). Social media popularity prediction based on visual-textual features with XGBoost. In *Proceedings of the 27th ACM International Conference on Multimedia (MM 2019)* (pp. 2692–2696). ACM.
7. Haimovich, D., Karamshuk, D., Leeper, T. J., Riabenko, E., & Vojnovic, M. (2022). Popularity prediction for social media over arbitrary time horizons. *Proceedings of the VLDB Endowment, 15*(4), 841–849.
8. Xu, Y., Zheng, B., Zhu, W., Pan, H., Yao, Y., Xu, N., Liu, A., Zhang, Q., & Yan, C. (2025). SMTPD: A new benchmark for temporal prediction of social media popularity. In *2025 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 18847–18857). IEEE.
9. Lau, N., Srinakarin, K., Aalfs, H., Zhao, X., & Palermo, T. M. (2025). TikTok and teen mental health: An analysis of user-generated content and engagement. *Journal of Pediatric Psychology, 50*, 63–75.
10. Ho, M. N., Duong, N. T.-H., Le, P. N.-T., Nguyen, A. T.-H., & Do, T.-H. (2025). ViTIED: A Vietnamese TikTok influencer engagement dataset and big data-driven predictive framework. In *2025 RIVF International Conference on Computing and Communication Technologies (RIVF)*.
11. Tricomi, P. P., Kumar, S., Conti, M., & Subrahmanian, V. S. (2024). Climbing the influence tiers on TikTok: A multimodal study. *Proceedings of the International AAAI Conference on Web and Social Media, 18*(1), 1503–1516.
12. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In *Advances in Neural Information Processing Systems 30*.
13. Bielski, A., & Trzcinski, T. (2018). Understanding multimodal popularity prediction of social media videos with self-attention. *IEEE Access, 6*, 74277–74287.
14. Smirnov, N. (1948). Table for estimating the goodness of fit of empirical distributions. *The Annals of Mathematical Statistics, 19*(2), 279–281.