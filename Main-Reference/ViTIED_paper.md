---
title: ViTIED_paper
type: note
permalink: rivf-engagement-benchmark/main-reference/vi-tied-paper
---

# ViTIED: A Vietnamese TikTok Influencer Engagement Dataset and Big Data–Driven Predictive Framework

**Mai Ngoc Ho¹˒³, Nhung Thi-Hong Duong¹˒³, Phuc Ngoc-Thien Le¹˒³, Anh Thi-Hoang Nguyen¹˒³, Trong-Hop Do²˒³**

¹ Faculty of Information Science and Engineering, UIT, VNU-HCM, Vietnam
² Faculty of Software Engineering, UIT, VNU-HCM, Vietnam
³ University of Information Technology, Vietnam National University, Ho Chi Minh City, Vietnam

Emails: {22520839, 22521056, 22521117}@gm.uit.edu.vn, {anhnth, hopdt}@uit.edu.vn

---

## Abstract

TikTok has become a key platform for digital marketing, yet the Vietnamese market still lacks large-scale datasets and predictive frameworks for influencer engagement. To address this, we introduce ViTIED, a dataset of nearly 14,000 videos from 400 Vietnamese KOL/KOC accounts across domains such as beauty, fashion, and food. Based on ViTIED, we develop a Big Data–driven predictive framework that integrates structured, textual, and temporal features with machine learning, supported by an offline training pipeline and a real-time Apache Kafka–Spark architecture. Experiments show that LightGBM achieves strong performance, with an R² of 0.94 for engagement regression and an F1-score of 0.91 for trend classification. Feature analysis offers interpretable insights into how captions, hashtags, and posting behavior influence engagement. Overall, this work provides the first large-scale Vietnamese TikTok influencer engagement dataset and a practical, scalable framework for data-driven influencer selection and campaign optimization. The ViTIED dataset is publicly available at https://github.com/dthn-anna/ViTIED.git.

**Index Terms** — ViTIED, TikTok, Influencer Marketing, Engagement Prediction, Big Data Streaming Analytics, Multimodal Learning

---

## I. Introduction

In today's digital landscape, TikTok has become a dominant platform shaping consumer trends, especially among younger audiences. Influencer marketing is now a multi-billion-dollar industry, yet many brands still rely on superficial indicators such as follower counts, which poorly reflect real engagement or predict future performance. Recent studies emphasize the need for data-driven, predictive approaches to influencer selection and campaign planning [12], [20].

In Vietnam, despite TikTok's rapid growth and high youth adoption, research on influencer engagement remains limited [19]. To address this gap, we propose a Big Data–Driven platform that automatically collects, processes, and predicts TikTok influencer performance at scale. The system continuously gathers public video data across multiple content categories, enabling near–real-time analysis of user behavior, content characteristics, and posting dynamics.

Our platform supports forecasting of key engagement metrics, detection of emerging trends, and data-driven ranking of influencers for marketing campaigns. It moves beyond manual reports and intuition, offering automated, forward-looking insights. Key contributions include a real-time data pipeline, a comparative evaluation of machine learning models, and a large curated dataset for future research.

Ultimately, our goal is to shift influencer marketing from reactive to predictive, empowering brands to make faster, smarter, and more confident decisions.

---

## II. Related Work

TikTok's explosive growth and its impact on digital content creation have been widely studied across domains such as media studies, network science, and computational social science. The platform's recommendation algorithm, which personalizes the "For You" feed based on short-term behavior signals, has redefined how content spreads and how users interact [1], [17].

Recent research has identified key factors driving virality, including posting time, audio trends, caption length, symbolic visuals, and audience engagement loops [5], [15]. Studies on Douyin (TikTok's Chinese version) further highlight how music usage, video length, and rapid interaction accumulation contribute to performance [22].

In terms of influencer marketing, the literature has confirmed the growing importance of micro-influencers and niche KOCs in driving high engagement-to-cost ratios [7]. The structure of online diffusion—particularly temporal cascades and social amplification—has been modeled using graph theory, stochastic processes, and causal inference frameworks [6], [10], [21].

This project builds upon predictive modeling work that employs ensemble learning techniques such as XGBoost and LightGBM [4], [13], temporal neural models such as LSTM, Transformer, and Temporal Fusion Transformer (TFT) [14], and AutoML frameworks like FLAML, AutoSklearn, TPOT, and H2O [9], [23]. For content understanding, semantic features are extracted using TF-IDF and transformer-based models such as PhoBERT [16], allowing the system to capture nuanced language cues and cultural references.

Building on these advancements, we introduce a Big Data–Driven predictive framework that analyzes video performance using multimodal features (content, context, temporal signals) collected from over 400 verified KOL/KOC accounts across domains such as food, beauty, and fashion.

---

## III. Overview

TikTok's virality-driven recommendation mechanism creates significant challenges for influencer evaluation, as traditional indicators such as follower count or average engagement fail to capture short-term fluctuations and real-time performance dynamics [2]. To address this limitation, we develop a scalable framework that integrates offline deep learning models with a real-time processing pipeline built on Apache Kafka and Spark Streaming. This design enables continuous video ingestion, rapid feature extraction, and adaptive model updates as new content appears.

Within this framework, we focus on two complementary predictive tasks:

1. **Engagement Regression**: forecasting near-future interaction metrics — including views, likes, shares, and saves — across upcoming content intervals.
2. **Interaction Trend Classification**: identifying engagement trajectories as Increase, Stable, or Decrease, providing interpretable signals for tracking evolving content performance.

Together, these tasks provide a unified view of influencer growth patterns and content effectiveness. Both objectives are optimized jointly through a multi-task learning formulation, allowing the model to exploit shared temporal and contextual representations. The resulting insights support data-driven influencer selection, content strategy refinement, and budget allocation in fast-moving campaign environments.

---

## IV. Dataset

### A. Data Collection

As the foundation of ViTIED, we systematically monitor Vietnamese KOLs and KOCs on TikTok using a real-time dataset. Data were collected from the Explore page and individual profiles of over 400 verified accounts across six categories: beauty, fashion, food, tech & household, health, and mom & baby.

To capture real-time engagement changes, we applied repeated sampling of the 20 most recent videos from each account at short intervals. Data collection was automated via a Playwright–Python pipeline simulating natural browsing without login, and videos were categorized using TikTok's native taxonomy.

For each video, we recorded detailed metadata including views, likes, comments, shares, captions, hashtags, posting time, duration, and music. Data were streamed through Apache Kafka and stored in CSV format for reproducibility.

The final dataset contains over 35,000 videos from verified influencers, providing a robust foundation for predictive modeling and real-time trend analysis.

### B. Ethical and Privacy Considerations

All TikTok data used in this study were collected exclusively from publicly accessible sources. No private, restricted, or deleted content was accessed. The collected data are used solely for academic and analytical purposes to study engagement dynamics and content virality patterns, without any commercial or invasive intent.

### C. Data Description

The ViTIED dataset is organized into three primary feature groups: user attributes, video metadata, and music-related information, with the following columns:

- **User-Level Attributes**: `user_name`, `user_nfollower`, `total_likes`, `engagement_rate`, `niche` — provide information about the user profile, popularity, and main content domain.
- **Video-Level Attributes**: `vid_id`, `vid_url`, `vid_caption`, `vid_hashtag`, `vid_duration`, `vid_postTime`, `vid_scrapeTime`, `vid_nview`, `vid_nlike`, `vid_ncomment`, `vid_nshare`, `vid_nsave`, `topic`, `hour_of_day`, `is_weekend`, `is_holiday` — describe the content, context, and engagement performance of each video.
- **Music Metadata**: `music_id`, `music_title`, `music_nused`, `music_author`, `music_originality` — capture information about the background music used, its popularity, and whether it is original or reused.

This rich, multi-modal, and temporal dataset enables both supervised and unsupervised analysis of influencer activity, content virality, and campaign performance.

### D. Data Preprocessing

To prepare the raw TikTok data for analysis, we carefully cleaned and structured it through a multi-step process. This was essential to handle the natural inconsistencies found in user-generated content, such as informal text, abbreviated numbers, and varying time formats.

- **Content Refinement**: Cleaning of video captions — removing emojis, special characters, and punctuation, then converting everything to lowercase. For Vietnamese text, the PyVi library was used to segment captions into meaningful word units, followed by stopword filtering.
- **Numerical Normalization**: Shorthand metrics (e.g., "1.2M", "3.4K") were converted into raw float values to standardize engagement indicators.
- **Hashtag Processing**: Using regular expressions, hashtags were extracted, lowercased, and de-duplicated, producing a clean, structured tag set for trend analysis.
- **Time-Based Features**: All timestamps were converted to the Asia/Ho Chi Minh timezone, from which new temporal-context features were derived.
- **Duration Parsing**: Durations (e.g., "00:45", "01:02:15") were parsed into total seconds for consistent representation.
- **Missing Values Handling**: Records missing critical values (e.g., views, post time) were dropped; non-critical fields (e.g., topic, music title) were imputed using default labels or statistical estimates.
- **Invalid Record Filtering**: Content from deleted or inactive accounts was removed based on metadata checks and HTTP validation.

In summary, this pipeline transformed over 35,000 raw videos from more than 400 validated influencer accounts into a structured, analysis-ready dataset, providing a high-quality foundation for feature engineering and predictive modeling within ViTIED.

### E. Data Analysis

To explore engagement dynamics within ViTIED, descriptive analysis was conducted on key factors such as hashtags, video duration, caption length, posting time, follower count, and music usage.

- **Hashtags**: Enhance discoverability, but their impact is non-linear. Posts with 1–4 hashtags yield the highest engagement, while over-tagging may reduce relevance or trigger spam filters. Popular tags like "#fyp", "#xuhuong", and "#viral" are frequently used and treated as categorical features (*Fig. 1*).
- **Video Duration**: Short videos (60–90 seconds) perform best, aligning with TikTok's preference for concise, engaging content. Videos exceeding two minutes show lower retention and engagement.
- **Caption Length**: Captions between 20–50 characters — brief yet informative — drive better engagement.
- **Timing**: Videos posted after 8 PM or on weekends (Friday–Sunday) consistently receive higher engagement, reflecting peak user activity and optimal visibility windows (*Fig. 2*).
- **Follower Count**: Does not guarantee high engagement. Micro-influencers (10K–100K followers) often achieve better engagement rates than macro-influencers, suggesting niche communities foster stronger interaction (*Fig. 3*).
- **Background Music**: Videos featuring trending or original sounds with high platform usage tend to perform better, indicating the importance of audio in emotional and trend alignment.

In summary, ViTIED reveals that content strategy, timing, and contextual factors jointly drive engagement, providing essential features for the predictive framework.

*[Fig. 1 — Engagement rate by number of hashtags used]*
*[Fig. 2 — Engagement rate by time slot of posting]*
*[Fig. 3 — Engagement rate by KOL segmentation (Nano, Micro, Macro, Mega)]*

### F. Feature Extraction

To support predictive modeling, a diverse set of features was engineered from raw TikTok data, capturing engagement signals, textual content, user profiles, temporal context, and video characteristics.

- **Engagement Metrics**: total interactions (likes, comments, shares, saves), rates normalized by views, a weighted engagement index prioritizing active shares, and engagement velocity to gauge early momentum.
- **Textual Features**: derived from combined captions, hashtags, and topics; n-gram TF-IDF features help identify trending phrases and contextual cues.
- **Content-Based Features**: categorize video length and music popularity; hashtag density, caption length, and interaction terms assess content discoverability.
- **User-Centric Features**: capture creator influence through verification status, influencer tier, follower ratio, and recent performance trends.
- **Temporal Features**: posting time, holiday/weekend flags, and hourly growth rates to model engagement over time.

These engineered features offer a robust representation of both creator behavior and content dynamics, supporting short-term virality detection and long-term engagement analysis on TikTok.

---

## V. Methodology

The proposed architecture consists of two core components: an **Offline System** for model training and evaluation, and an **Online System** for real-time prediction and decision support. Together, these components enable continuous monitoring and forecasting of TikTok post virality and user engagement metrics, supporting both analytic insights and marketing automation.

### A. Offline System: Model Training and Evaluation

The offline pipeline processes historical TikTok creator data across multiple domains. After cleaning and normalization, features from textual content, temporal activity, and user metrics are extracted. Models predict interaction metrics (views, likes, shares) and growth trends (increase, stable, decrease), evaluated using regression (MAE, MSE, R²) and classification metrics (F1-score, AUC-ROC). The best models are serialized for online deployment.

**1) Multi-modal Neural Architecture**

To capture the heterogeneous nature of TikTok data, a multi-modal neural model integrates three feature types:

- **Textual features** (captions, hashtags, audio metadata) encoded using TF-IDF or pretrained embeddings such as PhoBERT [16].
- **Structured features** (follower count, video length, hashtag density) processed with TabTransformer [11].
- **Temporal patterns** (posting time, engagement velocity) modeled using the Temporal Fusion Transformer (TFT) [14].

A cross-modal attention fusion layer combines these representations for joint regression and classification tasks.

**2) Baseline Models**

Several baselines are evaluated, including Linear/Logistic Regression, Random Forest [3], XGBoost [4], LightGBM [13], CatBoost [8], and N-BEATS [18] for time-series forecasting. All models are trained under consistent cross-validation settings, with hyperparameters tuned via grid search or Bayesian optimization.

### B. Online System: Real-Time Prediction Pipeline

The Online System enables near real-time prediction of TikTok post virality through an integrated stream-processing architecture, leveraging Apache Kafka and Apache Spark Streaming to continuously ingest, process, and analyze live TikTok data.

1. **Data Ingestion**: TikTok posts are continuously collected from streaming sources via Kafka, ensuring efficient buffering and fault-tolerant delivery.
2. **Stream Processing**: Incoming data is processed in real time using Spark Streaming for timely feature extraction and transformation.
3. **Model Inference**: Pre-trained offline models generate real-time predictions of engagement metrics (views, likes, shares) and growth trends.
4. **Storage and Visualization**: Predictions are stored in MongoDB and displayed on an interactive dashboard for real-time monitoring of content performance and influencer effectiveness.

This architecture integrates scalable data engineering tools (Kafka, Spark) with advanced machine learning models, forming a robust foundation for predicting TikTok engagement and optimizing influencer marketing strategies.

---

## VI. Experiments

### A. Experimental Setup

All experiments were conducted on a Kaggle cloud environment with dual NVIDIA T4 GPUs, 16 GB RAM, and an Intel Xeon processor. The dataset was split 80/20 for training and validation using stratified sampling to preserve engagement class balance. Optimization employed the AdamW optimizer with decoupled weight decay and the OneCycleLR scheduler for stable convergence. Gradient clipping (max_norm = 1.0) and early stopping (patience = 5) were applied to prevent overfitting.

### B. Loss Functions

Regression heads use SmoothL1Loss (Huber Loss) for robustness to outliers common in engagement data. Classification heads use CrossEntropyLoss with label smoothing to improve generalization and reduce overconfidence.

### C. Training Process

The model jointly optimized regression and classification losses using weighted multi-objective learning. Validation was performed after each epoch, and the checkpoint with the lowest validation loss was retained. Training logs captured loss curves and performance metrics for post-analysis.

### D. Evaluation Metrics

**For regression:**
- **R²-score** (Coefficient of Determination): measures the proportion of variance explained by the model.
- **Mean Squared Error (MSE)**: quantifies average squared differences between predicted and actual values.

**For classification:**
- **F1-score** (macro average): accounts for precision and recall in imbalanced classes.
- **Accuracy**: measures the overall proportion of correct predictions.

---

## VII. Experimental Results

### A. Interaction Metric Prediction (Regression)

Regression results indicate that tree-based boosting models consistently outperform both traditional linear models and basic neural networks. LightGBM achieved the highest R²-score (0.94) and lowest MSE (301.24), highlighting its ability to capture complex non-linear relationships within the dataset. XGBoost and CatBoost also performed strongly, with R²-scores above 0.92. N-BEATS, a deep temporal model, achieved R² = 0.9344, demonstrating that time-aware architectures can effectively learn growth dynamics. Basic neural networks and linear regression exhibited limited predictive capacity.

**Table I. Regression Performance of Different Models**

| Model | R²-score | MSE |
|---|---|---|
| Neural Network | 0.1155 | 4443.2565 |
| Linear Regression | 0.0221 | 4912.4232 |
| Random Forest | 0.9159 | 442.5539 |
| XGBoost | 0.9257 | 373.0332 |
| **LightGBM** | **0.9400** | **301.2373** |
| CatBoost | 0.9216 | 393.7798 |
| N-BEATS | 0.9344 | 329.6871 |

### B. Interaction Trend Classification

Boosting models consistently outperformed other approaches. LightGBM achieved the highest accuracy (98.99%) and F1-score (0.9172), demonstrating balanced predictions across all three interaction growth categories. XGBoost and CatBoost followed closely, maintaining F1-scores above 0.89. The Neural Network attained relatively high accuracy (89.47%) but a much lower F1-score (0.4994), indicating difficulty handling class imbalance or overfitting to dominant classes. Ensemble-based models are better suited for multi-class growth classification under real-world imbalanced conditions.

**Table II. Classification Performance of Different Models**

| Model | Accuracy | F1-score |
|---|---|---|
| Neural Network | 0.8947 | 0.4994 |
| Logistic Regression | 0.9514 | 0.7518 |
| Random Forest | 0.9750 | 0.8271 |
| XGBoost | 0.9852 | 0.8912 |
| **LightGBM** | **0.9899** | **0.9172** |
| CatBoost | 0.9852 | 0.8929 |

*[Fig. 4 — Experimental procedure]*
*[Fig. 5 — Real-time multimodal social listening system]*
*[Fig. 6 — CDF of Preprocess and Inference Latency]*

### C. System Latency Analysis

Inference completes within 0.06 seconds for most cases, while preprocessing remains below 0.12 seconds. With total operations consistently under 0.25 seconds, the system meets real-time processing requirements reliably.

### D. Model Explainability

SHAP results show that temporal growth dynamics dominate prediction, with `view_growth_trend` being the most influential feature (*Fig. 7*). Other view-based signals — acceleration, momentum, volatility, and min/max growth rates — also contribute strongly, while engagement trends play a smaller role. Static attributes (followers, recent views, posting time, duration) have minimal impact. Overall, the model relies primarily on real-time growth patterns, consistent with TikTok's virality-driven behavior.

*[Fig. 7 — SHAP Summary Plot for XGBoost Regression Model]*

---

## VIII. Conclusion

This paper presents a Big Data–driven system for predicting TikTok video performance and popularity trends for both influencers (KOLs) and everyday users (KOCs). The framework combines offline machine learning models with a near-real-time Kafka–Spark pipeline to forecast key engagement metrics and classify growth patterns. Boosted tree models, especially LightGBM and CatBoost, deliver the best predictive accuracy. The system supports timely, data-informed marketing decisions. Future work will enhance temporal and multimodal modeling, extend the approach to other short-form platforms, and improve automation and visualization for practical deployment.

---

## Acknowledgments

This research was supported by The VNUHCM-University of Information Technology's Scientific Research Support Fund.

---

## References

1. Anderson, K.E.: Getting acquainted with social networks and apps: it is time to talk about TikTok. *Library Hi Tech News*, 37(4), 7–12 (2020)
2. Babu, S., Iqbal, A., Saha, S., Koneti, C., Eni, L. N., Premkumar, I., & Suman, S. (2024). Content marketing in the era of short-form video: TikTok and beyond. *Journal of Informatics Education and Research*, 4(2), 2700-2707.
3. Breiman, L.: Random forests. *Machine learning* 45(1), 5–32 (2001)
4. Chen, T., Guestrin, C.: XGBoost: A scalable tree boosting system. In: *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794 (2016)
5. Chen, Z., Zhou, Y., Zhang, J.: A study of short video recommendation algorithms: Evidence from TikTok. *Social Computing and Information Science*, 17(3), 233–248 (2019)
6. Cheng, J., Adamic, L.A., Dow, P.A., Kleinberg, J.M., Leskovec, J.: Can cascades be predicted? In: *Proceedings of the 23rd International Conference on World Wide Web*, pp. 925–936 (2014)
7. De Veirman, M., Cauberghe, V., Hudders, L.: Marketing through Instagram influencers: The impact of number of followers and product divergence on brand attitude. *International Journal of Advertising*, 36(5), 798–828 (2017)
8. Dorogush, A.V., Ershov, V., Gulin, A.: CatBoost: gradient boosting with categorical features support. arXiv preprint arXiv:1810.11363 (2018)
9. Feurer, M., Klein, A., Eggensperger, K., Springenberg, J.T., Blum, M., Hutter, F.: Efficient and robust automated machine learning. In: *Advances in Neural Information Processing Systems*, vol. 28 (2015)
10. Goel, S., Anderson, A., Hofman, J., Watts, D.J.: The structural virality of online diffusion. *Management Science*, 62(1), 180–196 (2016)
11. Huang, X., Khetan, A., Cvitkovic, M., Karnin, Z.: TabTransformer: Tabular data modeling using contextual embeddings. arXiv preprint arXiv:2012.06678 (2020)
12. Influencer Marketing Hub: "Influencer Marketing Benchmark Report 2025," April 25 2025. [Online]. Available: https://influencermarketinghub.com/influencer-marketing-benchmark-report/ [Accessed: Nov. 10 2025].
13. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., Liu, T.Y.: LightGBM: A highly efficient gradient boosting decision tree. In: *Advances in Neural Information Processing Systems*, vol. 30 (2017)
14. Lim, B., Arik, S. Ö., Loeff, N., Pfister, T.: Temporal Fusion Transformers for interpretable multi-horizon time series forecasting. *International Journal of Forecasting*, 37(4), 1748–1764 (2021)
15. Ling, C., Mou, J., Zhang, R.: Slapping cats, bopping heads, and Oreo shakes: Understanding indicators of virality in TikTok short videos. In: *Proceedings of the 2022 International Conference on Information Systems (ICIS)*, pp. 1–17 (2022)
16. Nguyen, D.Q., Nguyen, T.V., Vu, A.T.: PhoBERT: Pre-trained language models for Vietnamese. In: *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: Findings*, pp. 1037–1042 (2020)
17. Omar, B., Wang, D.: Watch, share or create: The influence of personality traits and user motivation on TikTok mobile video usage. *International Journal of Interactive Mobile Technologies*, 14(4), 121–137 (2020)
18. Oreshkin, B.N., Carpov, D., Chapados, N., Bengio, Y.: N-BEATS: Neural basis expansion analysis for interpretable time series forecasting. In: *International Conference on Learning Representations (ICLR)* (2020)
19. Phan, K. D.: "The Influence of TikTok and Instagram Influencers on Gen Z Purchasing Behavior in Vietnam," *Journal of Aviation Science & Technology (JAST)*, 2024.
20. Socialfly: "Data-Driven Influencer Marketing: Supercharge Your Success," Aug. 12 2025. [Online]. Available: https://socialflyny.com/what-is-data-driven-influencer-marketing/ [Accessed: Nov. 10 2025].
21. Szabo, G., Huberman, B.A.: Predicting the popularity of online content. *Communications of the ACM*, 53(8), 80–88 (2010)
22. Zhou, H., Li, X., Chen, S.: Ensemble modeling of short video popularity on Douyin. *Journal of Computational Social Science*, 6(1), 45–60 (2025)
23. Zöller, M.-A., Huber, M.F.: Benchmark and survey of automated machine learning frameworks. *Journal of Artificial Intelligence Research*, 70, 409–472 (2021)