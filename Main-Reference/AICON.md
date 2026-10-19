---
title: AICON
type: note
permalink: rivf-engagement-benchmark/main-reference/aicon
---

# Beyond Virality Prediction: An Explainable Creator-Centric Framework for Breakout Content Discovery on TikTok

**Nga Le-Thi-Thu**¹'²'* [0000-0003-3709-1076], **Thanh Truong-Cong-Hoang**¹ [0009-0005-4436-3799], **Bich Le-Thi-Ngoc**¹ [0009-0000-4081-8075], **Ha Do-Phuc-Vu**¹ [0009-0004-8291-3563]

¹ Vietnam - Korea University of Information and Communications Technology, The University of Danang, Vietnam
² MIND Lab – Machine Intelligence from Data, The University of Danang, Vietnam

{lttnga, thanhtch.22git, bichltn.22it, hadpv.23ai}@vku.udn.vn

---

## Abstract

Short-video platforms have created growing demand for creator analytics that can identify content exceeding a creator's typical performance. However, most popularity-prediction studies rely on absolute engagement metrics, which are strongly influenced by audience size and creator popularity, providing limited insight into creator-relative success. This study reframes breakout-content discovery as an explainable creator-analytics problem. We introduce a creator-relative Breakout Score, a percentile-based metric that evaluates each video against the creator's own historical baseline. Using 135,460 TikTok videos from 4,717 creators in the TIDES dataset, we investigate the contributions of four creator-centric information sources: Video Content, Creator Multimodal Style, Text and Emotion, and Creator Profile and History. Experiments are conducted using creator-disjoint cross-validation to mitigate information leakage. The best-performing configuration achieves a macro within-creator Spearman correlation of 0.1931. Sequential information-source analysis identifies Creator Profile and History as the largest contributor to ranking performance, while SHAP-based explainability analysis attributes 44.8% of the model's predictive evidence to this category. Sensitivity analyses across alternative historical-depth thresholds yield consistent conclusions. The results highlight the dominant role of creator-specific historical context in breakout-content discovery and demonstrate the value of explainable creator analytics for creator benchmarking and decision support.

**Keywords:** Creator analytics; Explainable AI; TikTok; Breakout content; Social media analytics; SHAP; Influencer marketing.

---

## 1 Introduction

Short-video platforms have become a key component of the creator economy, enabling creators to influence consumer behavior, shape brand perception, and participate directly in digital commerce ecosystems [1,2]. Among these platforms, TikTok has attracted particular attention because of its recommendation-driven content distribution and large-scale creator ecosystem [3,14]. Consequently, understanding why some videos substantially outperform others has become an important challenge for creator analytics and AI-driven decision support.

Prior research has extensively studied social-media popularity prediction using creator attributes, textual information, visual content, user-history signals, and multimodal representations [5–9]. Recent studies demonstrate that combining multiple information sources can improve predictive performance across social-media platforms [3,8,9]. However, most existing work evaluates success using absolute popularity metrics, such as views, likes, or engagement volume. These measures are heavily influenced by creator size and audience reach, making it difficult to determine whether a video truly exceeds expectations for a particular creator. From a creator-centric perspective, content success is inherently relative. A video with moderate engagement may represent exceptional performance for one creator, while a much larger engagement volume may be routine for another. Creator-relative evaluation therefore provides a more meaningful view of content success than population-level popularity measures alone. Moreover, unusually successful content can influence future visibility and audience behavior, highlighting the practical importance of identifying creator-specific breakout content [4].

Despite growing interest in social-media analytics, three limitations remain. First, most studies focus on predicting absolute popularity rather than creator-relative breakout performance [5–9]. Second, existing research emphasizes predictive accuracy while providing limited insight into which information sources drive exceptional content performance. Third, social-media prediction models are susceptible to creator-level information leakage, potentially producing overly optimistic performance estimates [13]. Meanwhile, explainable artificial intelligence (XAI) has shown substantial value for improving transparency and decision support, yet its application in creator analytics remains limited [10–12].

To address these limitations, this study proposes an explainable creator-centric analytics framework for breakout-content discovery on TikTok. We introduce Breakout Score, a creator-relative metric that evaluates video performance against a creator's own historical baseline rather than against the platform population. Using the large-scale TIDES dataset containing 233,977 videos from 4,998 creators [3], we investigate four categories of creator-centric information: Video Content, Creator Multimodal Style, Text and Emotion, and Creator Profile and History. To reduce information leakage and obtain realistic performance estimates, all experiments employ creator-disjoint validation [13].

Beyond prediction, the primary objective of this work is to understand which creator-centric signals are most strongly associated with breakout performance. Accordingly, SHAP-based explainability analysis is used to quantify the contribution of different information sources and identify the factors underlying breakout-content discovery [10,11].

The study addresses the following research questions:

- **RQ1:** Can creator-relative breakout performance be identified from publicly observable signals?
- **RQ2:** Which information sources contribute most strongly to breakout-content discovery?
- **RQ3:** Are the findings robust across alternative historical-context requirements?

The main contributions of this study are fourfold:

- Introducing Breakout Score, a creator-relative measure of content performance based on a creator's historical baseline.
- Developing a creator-centric framework that integrates Video Content, Creator Multimodal Style, Text and Emotion, and Creator Profile and History information.
- Performing a leakage-aware evaluation through creator-disjoint validation, sequential information-source analysis, and robustness testing.
- Providing SHAP-based explanations that reveal the relative importance of creator-centric information sources in breakout-content discovery.

The remainder of this paper is organized as follows. Section 2 reviews related work. Section 3 presents the proposed methodology. Section 4 reports experimental results and explainability analyses addressing the three research questions. Finally, Section 5 concludes the paper and outlines future research directions.

---

## 2 Related Work

### 2.1 Social Media Popularity Prediction

Predicting the popularity of online content has been a long-standing research topic in social-media analytics. Early studies investigated the problem from a general web-content perspective, emphasizing the roles of user behavior, content characteristics, and network dynamics in shaping popularity outcomes [6]. With the rapid growth of social-media platforms, subsequent research explored a wide range of predictive signals, including creator attributes, historical engagement patterns, textual information, visual content, and multimodal representations [5,7–9].

Several studies have demonstrated the value of creator-related information. Purba et al. [5] showed that user-history features contribute substantially to Instagram post popularity prediction, while Carta et al. [7] reported similar findings using account-level and content-level characteristics. More recently, multimodal approaches have combined textual, visual, and behavioral signals to improve popularity prediction performance [8,9]. On TikTok, Tricomi et al. [3] highlighted the importance of integrating multiple information sources for understanding creator influence and engagement patterns.

Although these studies have achieved encouraging predictive results, most evaluate success using absolute engagement metrics such as views, likes, or engagement rates. Consequently, they provide limited insight into whether a video performs exceptionally well relative to a creator's own historical baseline.

### 2.2 Creator-Centric Analytics

The growing importance of the creator economy has increased interest in creator-level performance analysis. In influencer marketing and digital commerce, creators are often evaluated using audience reach and engagement outcomes [1,2]. However, such measures largely reflect creator size and accumulated visibility rather than exceptional content performance. Although prior studies have incorporated creator characteristics and historical signals into popularity-prediction models [3,5,7], these factors are typically treated as predictive inputs within platform-level frameworks. Consequently, creator-relative breakout performance remains underexplored.

This distinction is important because content success is inherently contextual: engagement that is exceptional for one creator may be routine for another. Evaluating performance relative to a creator's own historical baseline therefore provides a more meaningful perspective for creator analytics and influencer marketing.

### 2.3 Explainable AI for Decision Support

As machine-learning models become increasingly complex, explainability has become essential for trustworthy decision-support systems. Explainable Artificial Intelligence (XAI) seeks to improve transparency by identifying the factors that influence model predictions and providing human-interpretable explanations [10,11]. Among XAI methods, SHAP is widely adopted because it offers theoretically grounded feature-attribution explanations at both local and global levels, while remaining efficient for tree-based models [10,11]. Explainable machine learning has demonstrated practical value in domains such as consumer analytics, where understanding model behavior is often as important as predictive performance [12].

Despite these advances, explainability remains underexplored in social-media analytics. Most existing studies emphasize predictive accuracy and provide limited insight into the relative importance of different information sources underlying content success.

### 2.4 Research Gap

The literature reveals three limitations: a focus on absolute popularity rather than creator-relative performance [3,5–9], limited understanding of the relative importance of creator-centric information sources, and insufficient use of explainability in social-media analytics despite its value for trustworthy AI [10–12].

To address these gaps, we propose a creator-centric explainable analytics framework based on Breakout Score, progressive information-source evaluation, and SHAP-based interpretation. The goal is to identify and explain creator-relative breakout performance rather than merely predict popularity.

---

## 3 Methodology

### 3.1 Dataset

Experiments were conducted on the TikTok Influencer Dataset for Engagement Studies (TIDES) introduced by Tricomi et al. [3]. TIDES contains 233,977 publicly available TikTok videos collected from 4,998 creators spanning multiple influence tiers and content categories. The dataset provides engagement statistics, creator attributes, textual metadata, and multimodal creator representations, making it suitable for studying creator-centric breakout performance.

Videos were first ordered chronologically within each creator. Following the creator-relative evaluation protocol, a target video was considered eligible only when at least $h_{min} = 20$ prior videos from the same creator were available. After applying this historical-depth requirement, the final experimental cohort consisted of 135,460 videos from 4,717 creators. This cohort was used in all primary experiments, while alternative values of $h_{min}$ were evaluated separately in the robustness analysis presented in Section 4.3.

### 3.2 Creator-Relative Breakout Score

This study assumes that content performance should be evaluated relative to a creator's historical baseline. Because views, likes, and engagement rates are strongly affected by audience size and creator popularity, absolute engagement metrics may provide misleading comparisons across creators [6,7].

For each target video $i$, videos published earlier by the same creator are collected to form a strict-past history. Let $H_i$ denote the number of eligible historical videos available before video $i$; a video is considered eligible only when at least $h_{min} = 20$ historical observations are available. Let $L_i$ denote the number of historical videos with lower engagement rates than the target video and $E_i$ the number of historical videos with equal engagement rates. The Breakout Score (BS) is defined as:

$$BS_i = \frac{100\left(1 + L_i + \frac{1}{2}E_i\right)}{H_i + 1}, \quad BS_i \in [0, 100]$$

The resulting score can be interpreted as a creator-relative percentile rank. A value of 80, for example, indicates that the target video outperformed approximately 80% of the creator's historical content. By construction, Breakout Score evaluates performance relative to creator-specific historical context and therefore reduces creator-size bias.

### 3.3 Creator-Centric Information Sources

To investigate which publicly observable signals contribute to breakout-content discovery, explanatory variables are organized into four creator-centric information categories: Video Content (Video-level metadata and observable content characteristics), Creator Multimodal Style (Visual, textual, and behavioral patterns summarizing a creator's content-production style), Text and Emotion (Linguistic, caption, hashtag, and emotion-related signals extracted from video text), and Creator Profile and History (Creator attributes and historical performance signals, including engagement trends, breakout indicators, and posting behavior).

To quantify the contribution of each information source, four nested information configurations are constructed:

- **Set 1:** Video Content
- **Set 2:** Set 1 + Creator Multimodal Style
- **Set 3:** Set 2 + Text and Emotion
- **Set 4:** Set 3 + Creator Profile and History

This progressive design enables controlled evaluation of the incremental value contributed by each information category.

### 3.4 Models and Evaluation

Five machine-learning algorithms were evaluated, including Linear Regression (LR), Random Forest (RF), XGBoost (XGB), LightGBM (LGBM), and CatBoost (CAT). These models represent diverse learning paradigms ranging from linear regression to ensemble and gradient-boosting approaches, enabling a comprehensive assessment of creator-relative breakout-content discovery.

To prevent creator-level information leakage, all experiments employed five-fold creator-disjoint cross-validation, ensuring that videos from the same creator never appeared simultaneously in training and validation partitions [13]. Performance was primarily evaluated using Macro Within-Creator Spearman Correlation (ρ) [15], which measures ranking quality within individual creators and aligns with the objective of identifying creator-relative breakout performance. Precision@20% and NDCG@5 were additionally reported to evaluate breakout-content retrieval quality.

### 3.5 Explainability and Robustness Analysis

The primary objective of this study is not only to identify breakout content but also to understand which information sources contribute to creator-relative breakout performance.

First, a sequential information-source comparison is conducted by comparing adjacent information configurations (Set1→Set2, Set2→Set3, Set3→Set4). This analysis quantifies the incremental contribution of each information category to breakout-content discovery.

Second, SHAP (SHapley Additive exPlanations) is employed to interpret the best-performing model configuration [10,11]. Two complementary levels of analysis are performed. Group-level attribution aggregates SHAP values within each information category to quantify their relative importance, whereas feature-level attribution identifies the individual variables most strongly associated with breakout-content discovery.

Finally, robustness is assessed through historical-context sensitivity analysis. The minimum historical-depth requirement $h_{min}$ is varied from 5 to 40 prior videos to evaluate whether the principal findings remain consistent under alternative definitions of creator history. This analysis examines the stability of the observed conclusions across different levels of historical information availability.

---

## 4 Experimental Results

This section presents the empirical findings of the proposed creator-centric analytics framework and is organized around the three research questions introduced in Section 1.

### 4.1 Breakout-Content Discovery Performance – RQ1

This subsection evaluates the effectiveness of the proposed framework in identifying creator-relative breakout content, thereby addressing RQ1. The analysis is based on ranking and Top-K retrieval performance under creator-disjoint validation. Evidence is drawn from the best-performing configurations reported in Table 1, the comprehensive comparison across the 20 model–feature-set configurations presented in Fig. 1 and the Top-K retrieval results summarized in Table 2.

To highlight the most competitive configurations, Table 1 reports the top-performing results among the 20 evaluated model–feature-set combinations. Among the 20 evaluated model–feature-set configurations, XGBoost with Set 4 achieved the highest Macro Spearman (0.1931 ± 0.0088), followed by LightGBM with Set 4 (0.1850) and CatBoost with Set 4 (0.1806). The same configuration also produced the strongest breakout-content retrieval performance, achieving Precision@20% = 0.2940 and NDCG@5 = 0.6860. The consistency between ranking and retrieval metrics indicates that the proposed creator-relative framework can effectively identify videos that substantially outperform a creator's historical baseline.

**Table 1.** Top-K performance of the 20 model–feature-set configurations.

| Configuration + Model | Macro ρ (mean ± sd) | Precision@20% | NDCG@5 |
|---|---|---|---|
| **Set 4 + XGB** | **0.1931 (± 0.0088)** | 0.2940 | 0.6860 |
| Set 4 + LGBM | 0.1850 (± 0.0077) | 0.2880 | 0.6801 |
| Set 4 + CAT | 0.1806 (± 0.0048) | 0.2893 | 0.6760 |

**Fig. 1.** Macro within-creator Spearman across the 20 model–feature-set configurations — a line chart with feature sets (Set1–Set4) on the x-axis and Macro ρ on the y-axis, plotting five model families (Linear Regression, Random Forest, XGBoost, LightGBM, CatBoost). All models rise from roughly 0.08–0.10 at Set1 to their respective endpoints at Set4, with XGBoost, LightGBM, and CatBoost converging near 0.18–0.19 while Random Forest and Linear Regression trail at approximately 0.12.

While Table 1 focuses on the strongest configurations, Fig. 1 provides a complete view of all 20 model–configuration combinations. A clear pattern emerges across all model families: performance generally improves as progressively richer creator-centric information is incorporated. However, the improvement is not uniform across feature sets. Differences among models remain relatively modest from Set 1 to Set 3, whereas the largest gains occur after introducing Creator Profile and History information in Set 4, particularly for XGBoost, LightGBM, and CatBoost. This pattern suggests that historical creator context contributes substantially to the identification of creator-relative breakout content.

Because creator-analytics workflows often prioritize a small number of candidate videos for manual inspection, Top-K retrieval performance is also evaluated. To evaluate this scenario, Table 2 reports Top-K retrieval performance. The results are consistent with the ranking analysis. XGBoost/Set 4 achieves the best performance on both metrics, with Precision@20% = 0.2940 and NDCG@5 = 0.6860. Relative to XGBoost/Set 3, the inclusion of additional creator-history information improves Precision@20% by +0.0517 and NDCG@5 by +0.0512. Similar performance is observed for LightGBM/Set 4 and CatBoost/Set 4, further confirming the value of richer creator-centric information.

**Table 2.** Top-K retrieval performance of the best-performing configurations.

| Model | Set | Precision@20% | NDCG@5 |
|---|---|---|---|
| XGBoost | Set 3 | 0.2423 | 0.6348 |
| XGBoost | Set 4 | 0.2940 | 0.6860 |
| LightGBM | Set 4 | 0.2880 | 0.6801 |
| CatBoost | Set 4 | 0.2893 | 0.6760 |
| XGBoost | Set 4 − Set 3 | +0.0517 | +0.0512 |

In practice, the framework can narrow a large set of candidate videos into a smaller shortlist for review. However, the observed Precision@20% suggests that predictions should be treated as decision-support signals rather than automated selection decisions.

The results provide a clear answer to RQ1. XGBoost with Set 4 achieved the best performance across both ranking and Top-K retrieval metrics, demonstrating that creator-relative breakout content can be identified from publicly observable creator-centric signals. The gains observed from progressively richer information configurations further highlight the value of incorporating creator context into breakout-content discovery.

### 4.2 Contribution of Creator-Centric Information Sources – RQ2

Having established that creator-relative breakout content can be identified, this subsection investigates which information sources contribute most strongly to breakout-content discovery, thereby addressing RQ2. Evidence is drawn from two complementary analyses. First, a sequential feature-set comparison quantifies the incremental predictive value of each information category. Second, SHAP-based explainability analysis examines how the best-performing model utilizes these information sources during prediction. These analyses provide both performance-based and explanation-based evidence regarding the drivers of creator-relative breakout performance.

#### 4.2.1 Sequential Information-Source Comparison

To quantify the contribution of different information sources, Table 3 reports the change in Macro Spearman when progressively adding Creator Multimodal Style, Text and Emotion, and Creator Profile and History information within the same model family.

A consistent pattern emerges across all three boosting models. The largest performance improvement occurs when Creator Profile and History information is introduced. For XGBoost, the gain associated with Set4 − Set3 (+0.0609) is more than twice the improvement produced by either Creator Multimodal Style or Text and Emotion. Similar patterns are observed for LightGBM and CatBoost. In contrast, Creator Multimodal Style and Text and Emotion contribute smaller but still meaningful improvements.

**Table 3.** Incremental contribution of each information category (95% CI in brackets).

| Category | XGB | LGBM | CAT |
|---|---|---|---|
| Creator Multimodal Style (Set2 − Set1) | +0.0242 [0.0181; 0.0302] | +0.0147 [0.0091; 0.0206] | +0.0191 [0.0136; 0.0244] |
| Text and Emotion (Set3 − Set2) | +0.0187 [0.0127; 0.0245] | +0.0216 [0.0156; 0.0276] | +0.0237 [0.0182; 0.0291] |
| Creator Profile and History (Set4 − Set3) | +0.0609 [0.0537; 0.0681] | +0.0530 [0.0458; 0.0602] | +0.0386 [0.0313; 0.0458] |

These findings indicate that creator-relative breakout performance depends not only on the characteristics of the target video itself, but also on information describing a creator's historical trajectory, prior performance, and behavioral context. However, while the sequential comparison reveals which information categories improve predictive performance, it does not explain how the model distributes importance across these information sources. To address this question, we next examine SHAP-based feature attribution.

#### 4.2.2 Group-Level SHAP-Based Attribution Analysis

SHAP analysis was conducted on the best-performing configuration (XGBoost/Set4) using held-out observations from all creator-disjoint folds. Table 4 summarizes attribution statistics across the four creator-centric information groups, while Fig. 2 provides a visual comparison of their relative contributions.

**Table 4.** SHAP attribution by feature group for the best-performing configuration.

| Feature Group | #Features | Attribution Share | Total Mean \|SHAP\| | Mean \|SHAP\| per Feature |
|---|---|---|---|---|
| Video Content | 10 | 11.7% | 4.231 | 0.423 |
| Creator Multimodal Style | 66 | 18.0% | 6.551 | 0.099 |
| Text and Emotion | 113 | 25.5% | 9.265 | 0.082 |
| Creator Profile and History | 38 | 44.8% | 16.251 | 0.428 |

As shown in Table 4 and Fig. 2, Creator Profile and History accounts for the largest share of total attribution (44.8%), substantially exceeding Text and Emotion (25.5%), Creator Multimodal Style (18.0%), and Video Content (11.7%). This pattern closely mirrors the sequential performance gains reported in Table 3, providing independent evidence that historical creator context is the dominant source of predictive information for breakout-content discovery. A second observation concerns attribution density. Although Video Content contributes the smallest attribution share, its mean attribution per feature (0.423) is nearly identical to that of Creator Profile and History (0.428). This suggests that a relatively small number of video-level signals exert strong individual influence, whereas attribution within Text and Emotion and Creator Multimodal Style is distributed across a much larger set of features.

**Fig. 2.** SHAP attribution across the four creator-centric information groups — a pie chart (left) showing the share of total SHAP attribution per group (Creator Profile and History 44.8%, Text and Emotion 25.5%, Creator Multimodal Style 18.0%, Video Content 11.7%) alongside a bar chart (right) of mean |SHAP| per feature (Video Content 0.423, Creator Profile and History 0.428, Text and Emotion 0.082, Creator Multimodal Style 0.099).

The convergence between Table 4 and Fig. 2 is particularly noteworthy because the two analyses are methodologically independent. The sequential comparison evaluates predictive gains when information sources are added, whereas SHAP quantifies how the trained model distributes predictive importance. Nevertheless, both analyses identify Creator Profile and History as the primary driver of breakout-content discovery.

#### 4.2.3 Feature-Level Attribution Analysis

To identify the specific variables responsible for the dominance of creator-history information, Fig. 3 ranks the ten most influential individual features according to their SHAP attribution.

**Fig. 3.** Top-10 individual features ranked by SHAP attribution (% of total mean |SHAP|):

| Rank | Feature | Category | % of Total Mean \|SHAP\| |
|---|---|---|---|
| 1 | creator_post_count_history | Creator Profile and History | 6.88% |
| 2 | duration | Video Content | 6.49% |
| 3 | history_bs_mean_w5 | Creator Profile and History | 5.47% |
| 4 | history_bs_mean_w3 | Creator Profile and History | 4.55% |
| 5 | history_er_mean_w10 | Creator Profile and History | 4.01% |
| 6 | history_bs_mean_w10 | Creator Profile and History | 3.56% |
| 7 | history_lag1_breakout_score | Creator Profile and History | 2.86% |
| 8 | creator_avg_inter_posting_time | Creator Profile and History | 2.84% |
| 9 | has_mentions | Text and Emotion | 2.36% |
| 10 | creator_time_since_last_post | Creator Profile and History | 2.27% |

Eight of the ten most influential features belong to the Creator Profile and History category, including historical Breakout Score statistics, historical engagement indicators, posting-frequency measures, and temporal activity patterns. The most influential feature is `creator_post_count_history`, followed by several rolling historical-performance indicators. These findings indicate that breakout-content discovery is strongly associated with creator-specific historical context rather than isolated content attributes alone. At the same time, the presence of duration and other content-related variables among the highest-ranked features suggests that content characteristics remain relevant. Rather than replacing creator history, these signals provide complementary information that helps distinguish exceptionally successful videos from a creator's regular content.

Taken together, the sequential comparison and SHAP analyses provide a clear answer to RQ2. Creator Profile and History emerges as the most influential information source for breakout-content discovery, while Text and Emotion and Creator Multimodal Style contribute complementary predictive value beyond historical context. These results suggest that creator-relative breakout performance is driven more strongly by historical creator context than by content characteristics alone.

### 4.3 Robustness Across Historical-Context Requirements – RQ3

This subsection evaluates the robustness of the proposed framework under alternative definitions of creator history, thereby addressing RQ3. Specifically, the minimum historical-depth threshold ($h_{min}$) is varied from 5 to 40 prior videos. The resulting changes in cohort size and ranking performance are summarized in Table 5, allowing us to assess whether the main findings remain stable across different historical-context requirements.

**Table 5.** Sensitivity analysis across different minimum historical-depth thresholds ($h_{min}$).

| $h_{min}$ | Eligible Videos | Eligible Creators | Macro Spearman |
|---|---|---|---|
| 5 | 207,600 | 4,897 | 0.2149 |
| 10 | 183,232 | 4,834 | 0.2084 |
| 15 | 159,196 | 4,771 | 0.2002 |
| **20 (Primary Setting)** | **135,460** | **4,717** | **0.1931** |
| 25 | 112,034 | 4,639 | 0.1790 |
| 30 | 88,928 | 4,570 | 0.1690 |
| 35 | 66,206 | 4,507 | 0.1529 |
| 40 | 43,775 | 4,445 | 0.1343 |

A clear monotonic pattern emerges across the examined thresholds. As the minimum historical-depth requirement becomes more restrictive, both cohort coverage and observed ranking performance decrease. Macro Spearman declines from 0.2149 at $h_{min} = 5$ to 0.1343 at $h_{min} = 40$, while the number of eligible videos decreases from 207,600 to 43,775. This pattern indicates a systematic association between cohort definition, available historical context, and observed ranking performance. Importantly, the behavior of the framework remains stable across all threshold settings. Creator-relative breakout performance remains identifiable throughout the entire range of $h_{min}$ values, and no threshold produces a qualitatively different performance pattern. The primary setting ($h_{min} = 20$) therefore represents a practical balance between historical reliability and cohort coverage rather than a uniquely optimal operating point.

The results provide a positive answer to RQ3. Although performance varies across historical-depth requirements, the main conclusions remain unchanged. The consistent pattern in Table 5 demonstrates that the proposed creator-centric analytics framework is robust to alternative definitions of creator history and cohort construction.

---

## 5 Conclusion

This study reframes breakout-content discovery as a creator-centric and explainable analytics problem rather than a conventional popularity-prediction task. By evaluating videos relative to a creator's own historical baseline, the proposed Breakout Score provides a more contextual view of content success that is less influenced by audience size and accumulated visibility.

Experiments on 135,460 TikTok videos from 4,717 creators show that creator-relative breakout performance can be identified from publicly observable signals. Among the evaluated configurations, XGBoost with the full information setting achieved the strongest ranking performance (Macro Spearman = 0.1931). More importantly, both sequential feature-set comparisons and SHAP-based explanations consistently identify Creator Profile and History as the dominant source of predictive information, while content, stylistic, and textual signals contribute complementary value. Sensitivity analysis across alternative historical-depth thresholds further demonstrates that these findings remain stable under different cohort definitions.

The results suggest that exceptional content performance is shaped not only by the characteristics of individual videos but also by the creator's historical context and behavioral trajectory. From a practical perspective, the proposed framework can support creator screening, content benchmarking, and campaign evaluation by highlighting content that substantially outperforms a creator's established baseline. Future work may extend this approach to prospective prediction settings, cross-platform creator ecosystems, and causal investigations of breakout-performance mechanisms.

---

## Acknowledgments

This paper was supported by The University of Danang, Vietnam-Korea University of Information and Communication Technology.

---

## References

1. M. Haenlein, E. Anadol, T. Farnsworth, H. Hugo, J. Hunichen, and D. Welte, "Navigating the New Era of Influencer Marketing: How to be Successful on Instagram, TikTok, & Co.," *California Management Review*, vol. 63, no. 1, pp. 5–25, 2020.
2. X. Liu and X. Zheng, "The Persuasive Power of Social Media Influencers in Brand Credibility and Purchase Intention," *Humanities and Social Sciences Communications*, vol. 11, art. no. 15, 2024.
3. P. P. Tricomi, S. Kumar, M. Conti, and V. S. Subrahmanian, "Climbing the Influence Tiers on TikTok: A Multimodal Study," *Proceedings of the International AAAI Conference on Web and Social Media*, vol. 18, no. 1, pp. 1503–1516, 2024.
4. R. Hasan, C. Cheyre, Y.-Y. Ahn, R. Hoyle, and A. Kapadia, "The Impact of Viral Posts on Visibility and Behavior of Professionals: A Longitudinal Study of Scientists on Twitter," *Proceedings of the International AAAI Conference on Web and Social Media*, vol. 16, no. 1, pp. 323–334, 2022.
5. K. R. Purba, D. Asirvatham, and R. K. Murugesan, "Instagram Post Popularity Trend Analysis and Prediction using Hashtag, Image Assessment, and User History Features," *The International Arab Journal of Information Technology*, vol. 18, no. 1, 2021.
6. A. Tatar, M. D. de Amorim, S. Fdida, and P. Antoniadis, "A survey on predicting the popularity of web content," *Journal of Internet Services and Applications*, vol. 5, art. no. 8, 2014, doi: 10.1186/s13174-014-0008-y.
7. S. Carta, A. S. Podda, D. Reforgiato Recupero, R. Saia, and G. Usai, "Popularity Prediction of Instagram Posts," *Information*, vol. 11, no. 9, art. no. 453, 2020, doi: 10.3390/info11090453.
8. M. Mazloom, R. Rietveld, S. Rudinac, M. Worring, and W. van Dolen, "Multimodal Popularity Prediction of Brand-Related Social Media Posts," in *Proceedings of the 24th ACM International Conference on Multimedia*, 2016, pp. 197–201, doi: 10.1145/2964284.2967210.
9. X. Chen, J. Chen, L. Ma, J. Yao, W. Liu, J. Luo, and T. Zhang, "Fine-Grained Video Attractiveness Prediction Using Multimodal Deep Learning on a Large Real-World Dataset," in *Companion Proceedings of the Web Conference 2018*, 2018, doi: 10.1145/3184558.3186584.
10. S. M. Lundberg and S.-I. Lee, "A Unified Approach to Interpreting Model Predictions," in *Advances in Neural Information Processing Systems 30*, 2017, pp. 4765–4774.
11. S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, J. Himmelfarb, N. Bansal, and S.-I. Lee, "From Local Explanations to Global Understanding with Explainable AI for Trees," *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56–67, 2020, doi: 10.1038/s42256-019-0138-9.
12. J. A. Bastos and M. I. Bernardes, "Understanding Online Purchases with Explainable Machine Learning," *Information*, vol. 15, no. 10, art. no. 587, 2024, doi: 10.3390/info15100587.
13. S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, "Leakage in Data Mining: Formulation, Detection, and Avoidance," *ACM Transactions on Knowledge Discovery from Data*, vol. 6, no. 4, art. no. 15, 2012, doi: 10.1145/2382577.2382579.
14. N. Lau, K. Srinakarin, H. Aalfs, X. Zhao, and T. M. Palermo, "TikTok and teen mental health: An analysis of user-generated content and engagement," *Journal of Pediatric Psychology*, vol. 50, pp. 63–75, 2025, doi: 10.1093/jpepsy/jsae039.
15. M. G. Kendall and J. D. Gibbons, *Rank Correlation Methods*, 5th ed. Oxford, U.K.: Oxford University Press, 1990.