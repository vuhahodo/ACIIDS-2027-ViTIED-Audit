---
title: Multimodal_TikTok_Mental_Health
type: note
permalink: rivf-engagement-benchmark/main-reference/multimodal-tik-tok-mental-health
---

# Interpreting Multimodal Communication at Scale in Short-Form Video: Visual, Audio, and Textual Mental Health Discourse on TikTok

**Mingyue Zha¹, Ho-Chun Herbert Chang¹**
¹ Program in Quantitative Social Science, Dartmouth College, Hanover, NH 03755 USA

arXiv:2601.15278v1 [cs.MM] 21 Jan 2026

---

## Abstract

Short-form video platforms integrate text, visuals, and audio into complex communicative acts, yet existing research analyzes these modalities in isolation, lacking scalable frameworks to interpret their joint contributions. This study introduces a pipeline combining automated multimodal feature extraction with Shapley value-based interpretability to analyze how text, visuals, and audio jointly influence engagement. Applying this framework to 162,965 TikTok videos and 814,825 images about social anxiety disorder (SAD), we find that facial expressions outperform textual sentiment in predicting viewership, informational content drives more attention than emotional support, and cross-modal synergies exhibit threshold-dependent effects. These findings demonstrate how multimodal analysis reveals interaction patterns invisible to single-modality approaches. Methodologically, we contribute a reproducible framework for interpretable multimodal research applicable across domains; substantively, we advance understanding of mental health communication in algorithmically mediated environments.

---

## Introduction

The rise of social media has fundamentally transformed interpersonal communication, allowing for digitally mediated exchanges that are networked, asynchronous, and public. The recent proliferation of multimodal platforms has integrated text, images, video, audio, and ephemeral content across synchronous and asynchronous formats. Platforms like Instagram, TikTok, and Snapchat privilege visual and performative communication over text-based exchange (Violot et al. 2024; Huang, Lei, and Chen 2025; Xie, Lin, and Bai 2025), demanding "multimodal literacy" and have reshaped how identity, emotion, and relational connection are expressed online. Kress and van Leeuwen conceptualize meaning-making now occurs through integrated semiotic systems rather than verbal language alone (Kress and Van Leeuwen 2001). Online, interpersonal communication now operate at the milieu of visual, textual, and algorithmic, with necessitate not just a theoretical, but methodological framework, that account for the various sensory dimensions of digital interaction (Andalibi, Ozturk, and Forte 2017; Niu et al. 2021).

Despite the growing importance of short-form videos, methodological tools for analyzing such content at scale remain underdeveloped. Much existing social media research focuses on single modalities (most commonly text) (Islam et al. 2025), while multimodal studies often rely on small samples and manual annotation (Wang 2021; Wu et al. 2025). As a result, there is limited consensus on how to systematically extract and interpret multimodal signals from a large dataset of short-form videos (Ali and Molla 2025). Researchers need a principled workflow for comparing the relative contributions of textual, visual, and audio features within a unified framework.

Recent advances in machine learning, including pretrained language models, image recognition, and audio embeddings, make such integration computationally feasible at scale (Wang et al. 2023). Emerging studies demonstrate that LLM-assisted content analysis can effectively extract and annotate visual features from online videos (Li et al. 2024; Liu et al. 2025). However, these tools are often deployed with less attention to interpretability, reproducibility, or cross-modal comparability.

This paper addresses this gap by introducing a scalable pipeline for multimodal analysis of short-form social media videos. Our approach integrates automated feature extraction across text, image, and audio modalities with Shapley value–based interpretability, enabling direct comparison of heterogeneous features within a common explanatory framework. By treating multimodal annotations as probabilistic inputs and applying Shapley value analysis, our method attributes attention and engagement outcomes to not just individual modal features but their interaction. Additionally, we build an interpretable framework on top of point-level explainers to aid social scientific interpretation.

We demonstrate the utility of this methodology through a case study of mental health discourse on social media. Mental health content provides a particularly compelling case for multimodal analysis, as affective expression is distributed across written, spoken, and visual presentation (Yazdavar et al. 2020). In this paper, we examine how different multimodal elements shape attention dynamics in mental health TikToks related to social anxiety disorder (SAD).

---

## Literature Review

### Multimodal Communication in Digital Spaces

The shift from text-dominant to multimodal social media platforms represents a fundamental transformation in how communication occurs online. Kress and van Leeuwen argue that contemporary communication operates through integrated semiotic systems rather than verbal language alone, where visual, textual, and auditory elements function as distinct but interconnected meaning-making resources (Kress and Van Leeuwen 2001). In digital contexts, these modalities interact, sometimes reinforcing and sometimes contradicting one another.

Short-form video platforms like TikTok, Instagram Reels, and YouTube Shorts exemplify this multimodal complexity. These platforms privilege visual performance and algorithmic curation over traditional text-based discourse. The affordances of these platforms—vertical video format, music integration, text overlay capabilities, rapid content consumption—create unique communicative environments where success depends on coordinating elements across modalities. Media richness theory suggests that face-to-face communication is traditionally considered the "richest" medium due to its integration of verbal, vocal, and visual cues (Daft and Lengel 1986). Short-form video platforms approximate this richness in asynchronous, algorithmically mediated formats.

Yet we know surprisingly little about how these multimodal elements function in practice, and integrated frameworks to conduct these analyses are growing but still sparse.

### Mental Health Disclosure in Digital Spaces

Social media has become a primary site for mental health communication, peer support, and health information seeking. Research on mental health disclosure online reveals complex motivations: individuals seek emotional validation, practical coping strategies, reduced stigma through normalized discussion, and connections with others sharing similar experiences (Andalibi, Ozturk, and Forte 2017). Platforms like TikTok have emerged as particularly important spaces for youth mental health discourse, with users creating content that ranges from personal narrative and peer support to psychoeducation and advocacy (Milton et al. 2023).

Self-disclosure theory suggests that revealing personal information serves relationship-building functions, but digital self-disclosure operates under different constraints than face-to-face interaction. Online disclosures are often public, persistent, and algorithmically mediated, reaching audiences that extend far beyond immediate social networks (Bazarova and Choi 2014). The permanence and visibility of digital disclosures can amplify both benefits (finding community, reducing isolation) and risks (privacy concerns, unwanted attention, stigmatization). For individuals with social anxiety disorder specifically—characterized by intense fear of social evaluation and performance situations—the act of creating video content that foregrounds the self presents a notable paradox. Visual self-presentation, the core anxiety trigger for those with SAD, becomes the primary medium through which individuals discuss their social anxiety experiences.

Studies of online support communities identify different forms of social support: emotional support (expressions of empathy and caring), informational support (advice and practical guidance), instrumental support (tangible assistance), and appraisal support (feedback for self-evaluation) (Cutrona and Suhr 1992). These distinctions matter because different types of content may serve different audience needs and may be differentially valued by platform algorithms.

Recent work examining TikTok mental health content specifically has found that algorithmic recommendation systems shape which mental health narratives become visible, with potential implications for both helpful peer support and misinformation spread (Bickham et al. 2024). Milton et al. (Milton et al. 2023) document how TikTok users with mental health conditions find community and validation through algorithmically curated content, but also note concerns about the quality and accuracy of peer-generated health information. Social media conversations around social anxiety thus become a useful testbed, due to the hyper self-aware nature of interpersonal communication and self-presentation. However, prior studies largely relied on qualitative methods or small-scale quantitative analysis unable to capture the full complexity and diversity of multimodal expression.

### Multimodal Analysis of Social Media: Current Approaches and Limitations

Research on social media viewership has largely proceeded along single-modality lines. Text-based studies examine how linguistic features—sentiment, lexical diversity, emotional intensity, linguistic style—predict popularity outcomes (Vilares, Alonso, and Gómez-Rodríguez 2015; Hong, Doumith, and Davison 2013). Visual analysis focuses on image aesthetics, color composition, facial presence, and object recognition (Trzcinski and Rokita 2017; Wu et al. 2017). Audio studies, though less common, investigate music characteristics, vocal prosody, and speech patterns (Li et al. 2024). These single-modality approaches have generated valuable insights but necessarily provide incomplete accounts of how multimodal content functions.

The few existing multimodal studies typically combine features from two modalities—most commonly text and images—and feed concatenated feature vectors into prediction models (Meghawat et al. 2018). While this approach can improve predictive accuracy over single-modality models, it treats multimodal features as a flat input space, making it difficult to understand how different modalities individually contribute or interact. More critically, these studies often rely on small samples with manual annotation, limiting both the scale of analysis and the generalizability of findings. As Chen et al. (2025) demonstrate, multimodal annotation requires substantial human labor, and the rapid evolution of platform norms means that manually coded datasets quickly become outdated.

Recent work in computer science uses deep learning to analyze how visual, audio, and textual features jointly predict TikTok creator influence tiers. However, as is common with deep learning, embeddings sacrifice interpretability—researchers cannot easily identify which specific features drive predictions or how features from different modalities interact. For social scientists interested in understanding the mechanisms through which content characteristics shape attention, prediction accuracy alone is insufficient.

### Interpretability in Computational Social Science

For social scientists, interpretability is not merely a technical desideratum—it is fundamental to scientific generalizability and normatively, the design of interventions. Shapley values, derived from cooperative game theory, offer a principled approach to model interpretation (Winter 2002). The core insight is to treat each feature as a "player" contributing to a prediction "payout," and to compute each feature's contribution by considering its average marginal effect across all possible coalitions of other features. SHAP (SHapley Additive exPlanations) operationalizes this concept for machine learning models, providing a unified framework that decomposes any prediction into additive feature contributions (Lundberg and Lee 2017).

Recent applications of SHAP in computational social science have demonstrated its value for understanding feature importance in tabular data settings (Salih et al. 2025). However, SHAP has not been systematically applied to multimodal social media analysis in ways that preserve and leverage modality structure. Standard global SHAP summaries (e.g., mean absolute attribution) exist, but they do not provide a coefficient-like directional summary conditioned on feature presence/intensity, which is often what social scientists want.

The existing literature reveals several critical gaps. First, little prior work has worked to develope a comprehensive automated pipeline for extracting theory-driven features across text, visual, and audio modalities from short-form videos at scale. Second, while multimodal prediction models exist, they often lack the interpretability needed to understand how specific features within and across modalities shape outcomes. Third, mental health communication research has not systematically examined how affective expression diverges across modalities.

This study addresses these gaps by introducing an automated multimodal analysis pipeline that integrates zero-shot classification for semantic features with Shapley value-based interpretability. We apply this framework to mental health discourse about social anxiety disorder on TikTok, examining three research questions:

**RQ1**: How do textual, audio, and visual sentiment diverge in characterizing mental health-related discourse?

**RQ2**: To what extent do textual, visual, and audio modalities contribute to attention dynamics in short-form mental health-related videos?

**RQ3**: How do textual, visual, and audio features jointly shape attention dynamics in short-form mental health videos?

By answering these questions, we contribute both methodologically (a reproducible framework for interpretable multimodal analysis) and substantively (new insights into how mental health communication functions in algorithmically mediated environments).

---

## Methodology

### Overview of Multimodal Pipeline

Our analytical pipeline integrates textual, visual, and audio information from social media videos into a unified, interpretable multimodal framework. Figure 1 provides a schematic overview of the pipeline. Each video is decomposed into three modalities, which are processed independently using modality-appropriate feature extraction methods. Textual content is analyzed using sentiment analysis and zero-shot discourse labeling, visual frames are coded using facial analysis and zero-shot visual labeling, and audio tracks are analyzed for acoustic features with spoken content transcribed for downstream textual analysis. Across modalities, zero-shot labeling produces probabilistic feature representations that enable additive and comparable attribution across heterogeneous feature types. All features are concatenated into a unified multimodal model, and Shapley value analysis is applied to quantify feature- and modality-level contributions to model predictions.

---

**Figure 1: Overview of the multimodal analysis pipeline**

```
                    ┌───────────────────────────────┐
                    │       Social Media Video        │
                    │  (multimodal data & metadata)   │
                    └───────────────────────────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              ▼                     ▼                     ▼
   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
   │       Text         │  │      Visual        │  │       Audio        │
   │  Description        │  │  Frame extraction   │  │  Audio track        │
   │  Hashtags           │  │                     │  │  Audio transcript   │
   │ (Modality-Specific  │  │(Modality-Specific   │  │(Modality-Specific   │
   │  Extraction)        │  │ Extraction)         │  │ Extraction)         │
   └──────────────────┘  └──────────────────┘  └──────────────────┘
              │                     │                     │
              ▼                     ▼                     ▼
   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
   │       Text         │  │      Visual        │  │       Audio        │
   │  VaderSentiment      │  │  Pyfeat affect      │  │  Zero-shot discourse│
   │  Zero-shot discourse │  │  Zero-shot visual   │  │  labeling (LLM)     │
   │  labeling (LLM)      │  │  labeling (LLM)     │  │  Pitch mean          │
   │ (Feature Construction│  │ (Feature Construction│  │  Pitch variance      │
   │  & Labeling)         │  │  & Labeling)         │  │ (Feature Construction│
   │                      │  │                      │  │  & Labeling)         │
   └──────────────────┘  └──────────────────┘  └──────────────────┘
              └─────────────────────┼─────────────────────┘
                                    ▼
              ┌───────────────────────────────────┐
              │  Machine Learning Gradient Boosting  │
              │        & Shapley Value Analysis        │
              └───────────────────────────────────┘
                                    │
                                    ▼
              ┌───────────────────────────────────┐
              │   Feature-level attributions          │
              │   Cross-modal comparability           │
              │   OLS regression                       │
              └───────────────────────────────────┘
```

> **Mô tả chi tiết:** Đây là sơ đồ khối (flowchart) dạng cây, chia làm 4 tầng từ trên xuống dưới, minh họa toàn bộ pipeline phân tích đa phương thức.
>
> **Tầng 1 (trên cùng):** Một ô chữ nhật viền đen ghi "**Social Media Video**" với dòng phụ "(multimodal data & metadata)" — điểm khởi đầu, đại diện cho video TikTok đầu vào cùng siêu dữ liệu đi kèm.
>
> **Tầng 2 ("Modality-Specific Extraction"):** Từ ô video, ba mũi tên tỏa xuống ba ô song song, mỗi ô một màu nền khác nhau: ô màu xanh lá nhạt "**Text**" (Description, Hashtags — mô tả và hashtag), ô màu vàng/cam nhạt "**Visual**" (Frame extraction — trích xuất khung hình), ô màu xanh dương nhạt "**Audio**" (Audio track, Audio transcript — track âm thanh và bản chép lời). Đây là bước trích xuất dữ liệu thô đặc thù cho từng phương thức.
>
> **Tầng 3 ("Feature Construction & Labeling"):** Từ mỗi ô ở tầng 2, một mũi tên đi thẳng xuống ô tương ứng cùng màu ở tầng dưới: ô "**Text**" chứa "VaderSentiment" và "Zero-shot discourse labeling (LLM)"; ô "**Visual**" chứa "Pyfeat affect" và "Zero-shot visual labeling (LLM)"; ô "**Audio**" chứa "Zero-shot discourse labeling (LLM)", "Pitch mean", "Pitch variance". Đây là bước xây dựng đặc trưng cụ thể và gán nhãn cho từng phương thức bằng các công cụ chuyên biệt (phân tích cảm xúc quy tắc VADER, phân tích biểu cảm khuôn mặt PyFeat, gán nhãn zero-shot bằng LLM, và các đặc trưng âm học như cao độ trung bình/phương sai).
>
> **Tầng 4 (hội tụ):** Cả ba nhánh (Text, Visual, Audio) đều có mũi tên hội tụ vào một ô xám lớn duy nhất ở giữa: "**Machine Learning Gradient Boosting & Shapley Value Analysis**" — đây là bước ghép nối tất cả đặc trưng từ ba phương thức thành một mô hình thống nhất (CatBoost/XGBoost) và áp dụng phân tích giá trị Shapley.
>
> **Tầng 5 (cuối cùng):** Từ ô mô hình, một mũi tên dẫn xuống ô kết quả cuối: "**Feature-level attributions**" (quy kết đóng góp ở cấp độ đặc trưng), "**Cross-modal comparability**" (khả năng so sánh giữa các phương thức), "**OLS regression**" (hồi quy tuyến tính thường).
>
> Sơ đồ này tóm tắt toàn bộ quy trình: từ một video mạng xã hội thô, dữ liệu được tách thành 3 luồng xử lý song song riêng biệt cho văn bản, hình ảnh, và âm thanh; mỗi luồng trích xuất đặc trưng đặc thù rồi được gán nhãn xác suất; tất cả đặc trưng sau đó được ghép nối và đưa vào mô hình gradient boosting, cuối cùng dùng phân tích Shapley để định lượng đóng góp của từng đặc trưng và từng phương thức, cho phép so sánh trực tiếp giữa các loại đặc trưng khác biệt nhau.

### Data extraction

We collected data via the TikTok Research API using keywords related to social anxiety disorder: "social anxiety", "socialanxiety", "social phobia", "socialphobia", "social anxiety disorder", "socialanxietydisorder". Our final dataset included 162,965 posts published in the United States between January 1, 2020, and January 1, 2025. For each post, the API returned metadata including upload date, video URL, description text, like count, comment count, and view count. All corresponding videos were downloaded using the Python module Pyktok for multimodal analysis.

### Textual Modality

**Text Extraction.** We analyzed sources of textual content associated with each video from video descriptions captions and hashtags. All textual content was minimally preprocessed through lowercasing and removal of URLs and nonsemantic artifacts, preserving informal language, emojis, and punctuation where present to retain affective and stylistic signals characteristic of social media discourse.

**Sentiment Analysis.** To quantify affective tone, we applied VADER (Valence Aware Dictionary and sEntiment Reasoner), a rule-based sentiment analysis tool optimized for short, informal social media text (Elbagir and Yang 2019). VADER produced four scores for each text input: positive, negative, neutral, and compound sentiment.

**Zero-shot Discourse Labeling.** Beyond surface-level sentiment, we employed zero-shot classification to capture higher-order communicative intent. We used GPT-4o-Mini to assign probabilistic labels across predefined discourse categories, including self-disclosure, coping strategies, humor, informational support, emotional support, and other theoretically motivated constructs relevant to mental health communication. Video descriptions and hashtags were passed to the model using a structured prompt requesting probability scores for each category rather than discrete class assignments. Treating discourse labels as continuous probability distributions (0-100) allowed these features to integrate naturally into downstream predictive models. The full classification prompt is documented in Appendix A.

### Visual Modality

**Frame Extraction.** For each video, we extracted five frames evenly spaced across the video duration. This sampling strategy was chosen to balance representational coverage of visual content with computational efficiency and consistency across videos of slightly varying lengths.

Evenly spaced sampling ensures that frames capture visual information from the beginning, middle, and end of each video, reducing bias toward temporally localized moments such as openings or climactic segments. Compared to random sampling, this approach provides standardized coverage and reproducibility (Brkic et al. 2025). Compared to dense frame extraction, it reduces computational cost while preserving important visual cues related to video format, subjects, and environment, which tend to be relatively stable in short-form videos. Prior work in multimodal and video-based social media analysis suggests that a small number of representative frames is sufficient for capturing high-level visual characteristics relevant to perception and engagement (Kandhare and Gisselbrecht 2024; Kennedy et al. 2025). Five frames per video is a good compromise between coverage and efficiency, enabling scalable analysis.

**Affective Analysis.** Frames containing faces were analyzed using open-sourced PyFeat (Cheong et al. 2023), which extracts Action Units (facial muscle movements) and classifies emotions into seven categories: happiness, sadness, anger, fear, surprise, disgust, and neutral. Each emotion was quantified with intensity values ranging from 0 to 1. We aggregated these into positive affect (happiness, surprise, neutral) and negative affect (anger, disgust, fear, sadness) measures.

**Zero-shot Visual Labeling.** To systematically code higher-level visual characteristics, each frame was passed to GPT-4o-Mini using a structured visual prompt requesting probability scores for visual attributes including video format (selfie, professional, homemade, meme), shot type (close-up, wide, point-of-view), presence of special effects, number of people visible, and environmental context. This zero-shot visual labeling approach mirrors the textual labeling pipeline, enabling consistent annotation rigor across modalities. The complete visual classification prompt is provided in Appendix B.

### Audio Modality

**Audio Extraction.** Audio tracks were extracted from video files using pydub's AudioSegment class and converted to uncompressed WAV format. Pydub is a widely-used, open-source Python library for audio manipulation (PyDub Developers 2025; FFmpeg Developers 2025). These files served as inputs for audio feature extraction and analysis.

A limitation of our audio analysis was that short-form videos, especially those on TikTok, sometimes overlay music with speech. We acknowledge this as a measurement limitation and interpret audio features as composite signals rather than isolating speech or music independently.

**Acoustic Feature Extraction.** We extracted acoustic features using Aubio (Brossier 2006), computing measures of mean pitch, pitch variability, and the presence of background music. These features capture paralinguistic and musical cues that contribute to production style.

**Speech Transcription and Labeling.** We employed OpenAI Whisper (Radford et al. 2023) to generate transcripts from each audio track. These transcripts were incorporated into the textual modality and processed using the same sentiment and discourse labeling pipelines described above.

### Predictive Modeling and Shapley Value Analysis

**Modeling Framework.** To evaluate how multimodal features shape attention dynamics, we employed gradient boosting regression models using CatBoost (Prokhorenkova et al. 2018). Gradient boosting methods accommodate heterogeneous feature types, capture nonlinear relationships and higher-order interactions, and achieve strong predictive performance (Chen 2016). We used logged view count as the dependent variable, as it represents initial attention capture rather than post-viewing behaviors (likes, comments, shares). All input features were normalized to a 0-100 scale to ensure standardization across variables, where 100 represents full confidence of the feature being present.

We configured the CatBoost regressor with 1,000 iterations, a learning rate of 0.1, and a maximum tree depth of 6. We trained models on an 80-20 train-test split to evaluate predictive performance.

**SHAP Value Analysis.** To interpret predictions from our gradient boosting models, we use SHAP (SHapley Additive exPlanations), which attributes each prediction to input features using Shapley values from cooperative game theory (Lundberg and Lee 2017). For a fitted model f(x) and a background (reference) distribution over inputs X, SHAP constructs an additive explanation model

$$f(x) = E[f(X)] + \sum_{i=1}^{p} \phi_i(x), \quad (1)$$

where E[f(X)] is the baseline prediction and φᵢ(x) is feature i's contribution (in the units of the model output) for observation x. Shapley values are defined as the average marginal contribution of a feature across all subsets (coalitions) of the remaining features:

$$\phi_i(x) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(|N|-|S|-1)!}{|N|!} \left[ v(S \cup \{i\}) - v(S) \right] \quad (2)$$

where N = {1, ..., p} are index features and v(S) denote the model value when only features in subset S ⊆ N are present.

SHAP can be further decomposed into main effects and pairwise interaction effects. For each observation x, SHAP interaction values allocate the deviation from the baseline prediction into (i) a main-effect contribution for each feature and (ii) additional terms capturing how pairs of features jointly contribute beyond their individual effects:

$$f(x) = E[f(X)] + \sum_{i=1}^{p} \phi_{ii}(x) + \sum_{i<j} \phi_{ij}(x). \quad (3)$$

where ϕᵢᵢ(x) denotes the main-effect attribution for feature i, and ϕᵢⱼ(x) for i ≠ j denotes the interaction attribution between features i and j. In additive models without interactions between i and j, ϕᵢⱼ(x) is approximately zero across observations.

**Linearization of Estimator Surfaces.** While SHAP beeswarm plots reveal heterogeneity across individual predictions, social scientists typically require aggregate measures of feature importance analogous to regression coefficients. We address this by computing feature-weighted SHAP contributions. We first standardize the underlying features. The centering operation is domain-specific (i.e. mean or media); we elect 0.5 as our annotations represent probabilities.

Feature-weighted SHAP contributions can therefore be expressed as:

$$\beta_{i,SHAP} = \sum_{N}^{k=0} x_k \phi_k \quad (4)$$

This aggregation weights each observation's SHAP value by its feature magnitude, providing a summary measure of how strongly feature i influences predictions when present. Unlike raw SHAP means, this approach accounts for feature intensity: a feature with consistently high SHAP values only when strongly present (high xₖ) receives appropriate weight.

**Piecewise OLS on SHAP.** To characterize threshold-dependent interactions between features from different modalities, we partitioned the feature space at median values (50 for probabilistic features) and estimated separate linear relationships within each quadrant. In the continuous domain, this corresponds to the SHAP value z with respect to variables x and y: z″ = ∂²z/∂x∂y.

Suppose there exists a median threshold x₀ such that the effect of y diverges once x exceeds this threshold:

$$\begin{cases} z'' > 0, & \text{if } x > x_0 \ \& \ y > y_0, \\ z'' < 0, & \text{if } x > x_0 \ \& \ y < y_0, \\ z'' = 0, & \text{if } x < x_0. \end{cases}$$

To characterize the analogous case in which the interaction is rotated along the y-axis, the conditions on x are inverted (i.e., z″ = 0 when x > x₀). The third scenario arises when the direction of interaction depends on the quadrant defined by the thresholds of both variables, yielding a sign change across quadrants:

$$\begin{cases} z'' > 0, & \text{if } xy > 0, \\ z'' < 0, & \text{if } xy < 0. \end{cases}$$

This approach reveals whether synergies emerge only when both features exceed thresholds (asymmetric interactions) or operate across all quadrants (symmetric interactions). Because SHAP values are centered at zero by default, the correlation coefficient directly estimates the linear effect of the interaction within each quadrant.

### Within-modality and cross-modal Analysis

Using CatBoost, we computed SHAP values separately within each modality to quantify how individual textual, visual, and audio features contributed to predicted view counts. This within-modality approach allowed us to identify the most influential features while preserving the internal structure of each modality. To enable cross-modal comparisons and assess interactions between features from different modalities, we employed XGBoost (Chen 2016), training models on the same 80-20 train-test split. The model was trained for up to 10,000 boosting rounds with early stopping based on test set performance, evaluated every 1,000 rounds to monitor convergence. Feature-level SHAP values were then analyzed to examine interactions between features from different modalities.

### Validation

To ensure the accuracy of our zero-shot classifications, we manually validated a random sample of 200 frames (captions, transcripts, and images) against human annotations. Validation results (Appendix C) demonstrate overall accuracy rates of 90% for captions, 86.5% for transcripts, and 83.5% for images. Categories with clear behavioral referents (e.g., Healthcare: 100%, Self-Disclosure: 100%) showed near-perfect agreement, while more abstract constructs showed lower validity (e.g., Situational Stressors: 65%, AI-generated content: 60%). We retain all features to maintain theoretical completeness but interpret low-validity features cautiously in our results.

---

## Results

### Modality Specific Feature Contributions

First, we consider how sentiment features across modalities differentially predict exposure outcomes using SHAP values. Figure 2a presents a beeswarm plot of SHAP value distributions for sentiment features extracted from textual (caption), visual (facial expression), and audio (speech transcript) modalities. The color gradient shows feature magnitude (high values in red/pink, low in blue), while horizontal position indicates impact on viewership. Facial expressions of happiness and neutral affect seems to predict higher viewership, with positive SHAP values (pink) concentrated right of zero, whereas caption and transcript sentiment measures show noisy, scattered patterns across both positive and negative ranges.

---

**Figure 2: a) SHAP beeswarm plot of features from the visual, text, and audio modalities and b) point-weighted aggregate SHAP values as a forest plot.**

> **Mô tả chi tiết:** Hình gồm hai biểu đồ xếp chồng theo chiều dọc.
>
> **Panel a (trên) — biểu đồ "beeswarm" (bầy ong):** Trục hoành là "SHAP value (impact on model output)", chạy từ khoảng -0.8 đến 0.6. Trục tung liệt kê 9 đặc trưng cảm xúc/tình cảm theo thứ tự từ trên xuống: **TranscriptSent** (cảm xúc bản chép lời), **CaptionSent** (cảm xúc chú thích văn bản), **Happiness**, **Sadness**, **Fear**, **Neutral**, **Surprise**, **Anger**, **Disgust** (6 cảm xúc khuôn mặt cuối từ PyFeat). Với mỗi đặc trưng, hàng trăm/nghìn điểm dữ liệu nhỏ (mỗi điểm là một video) được vẽ chồng lên nhau theo chiều ngang tạo hình dạng như "bầy ong" tụ quanh trục 0, màu sắc mỗi điểm thể hiện độ lớn giá trị đặc trưng (thang màu bên phải: hồng/đỏ = cao "High", xanh dương = thấp "Low"). Quan sát chính: hàng **TranscriptSent** và **CaptionSent** có các điểm trải rộng và lẫn lộn màu sắc (cả đỏ và xanh) ở cả hai phía dương và âm của trục 0 — thể hiện mẫu hình "nhiễu" (noisy), không có xu hướng rõ ràng. Ngược lại, hàng **Happiness** có các điểm màu hồng/đỏ (giá trị cao) tập trung rõ rệt ở bên phải trục 0 (SHAP dương) — nghĩa là biểu cảm hạnh phúc mạnh trên khuôn mặt gắn liền với lượt xem cao hơn một cách nhất quán.
>
> **Panel b (dưới) — biểu đồ rừng (forest plot):** Cùng 9 đặc trưng nhưng giờ hiển thị dưới dạng điểm tổng hợp có trọng số (feature-weighted aggregate SHAP, công thức 4 trong bài) kèm khoảng tin cậy (thanh ngang qua mỗi điểm). Trục hoành "Mean Directional SHAP Contribution" từ -0.5 đến 2.0. Sắp xếp theo thứ tự đóng góp giảm dần: **Neutral** (cao nhất, khoảng 1.9, dương rõ rệt), **Happiness** (khoảng 1.7, dương), **Fear** (khoảng 0.4, dương nhẹ), **TranscriptSent** (gần 0, khoảng tin cậy rất rộng trải từ âm đến dương — không rõ ràng), **Sadness** (khoảng -0.1, âm nhẹ), **Anger** (gần 0, âm nhẹ), **CaptionSent** (gần 0, khoảng tin cậy rộng — cũng không rõ ràng), **Disgust** (khoảng -0.3, âm), **Surprise** (khoảng -0.4, âm nhất).
>
> Hình này minh chứng trực tiếp cho luận điểm cốt lõi của bài báo: trong khi biểu cảm khuôn mặt trung tính và hạnh phúc có ảnh hưởng dương rõ ràng và nhất quán đến lượt xem, thì các thước đo cảm xúc dựa trên văn bản (chú thích, bản chép lời) lại cho kết quả mơ hồ, khoảng tin cậy rộng bao trùm cả 0 — cho thấy văn bản là một tín hiệu "nhiễu" kém tin cậy hơn nhiều so với biểu cảm khuôn mặt trong việc dự đoán mức độ lan truyền.

While the beeswarm plot is valuable for exploring distributional patterns, it lacks interpretability. For instance, although both transcript and caption sentiment have high feature importance, such importance is not necessarily clear. Utilizing feature-weighted SHAP (Eq. 4), direct interpretation of direction and magnitude becomes possible. Figure 2 reveals that facial expressions of happiness and neutral affect have clear positive SHAP contributions compared to textual and speech sentiment, whose SHAP values span a large range. This suggests that in multimodal content, creator facial expressions produce unambiguous influence on virality (Slepian and Carr 2019; Horstmann 2003).

---

**Figure 3: Mean directional SHAP contributions for textual (blue), audio (red), and visual (green) features.**

> **Mô tả chi tiết:** Đây là một biểu đồ điểm ngang (dot/point plot) chia thành **ba khối theo màu**, mỗi khối liệt kê 10 đặc trưng có ảnh hưởng mạnh nhất (5 dương rõ nhất + 5 âm rõ nhất) của một phương thức, xếp từ trên xuống dưới trong cùng một biểu đồ, trục hoành chung là "Mean Directional SHAP Contribution" chạy từ khoảng -1.5 đến 1.2, có đường đứt nét dọc đánh dấu ngưỡng 0.
>
> - **Khối xanh dương (Text — văn bản), nhóm trên cùng:** InfoSupport (cao nhất, dương mạnh, gần 1.2), Humor (dương, ~0.9), InterRel (Interpersonal Relationships, dương nhẹ), Appraisal (dương nhẹ), SituStress (Situational Stressors, dương nhẹ), Healthcare (gần 0), SelfGrowth (gần 0, hơi âm), CopingStrat (Coping Strategies, âm nhẹ), Politics (âm nhẹ), EmotSupport (Emotional Support, âm nhất trong khối này, khoảng -0.9).
> - **Khối đỏ (Audio — âm thanh), nhóm giữa:** InfoSupport (cao nhất, dương mạnh, ~1.1), Communic (Communication, dương, ~0.6), Appraisal (dương, ~0.5), Humor (dương nhẹ), InstrSupport (Instrumental Support, dương nhẹ), Healthcare (âm nhẹ), SelfDisclose (Self-Disclosure, âm), SelfGrowth (âm), CopingStrat (âm), EmotSupport (âm nhất trong khối, khoảng -0.6).
> - **Khối xanh lá (Visual — hình ảnh), nhóm dưới cùng, dùng tam giác thay vì chấm tròn:** Real (dương mạnh nhất trong khối, ~0.5, có thanh sai số ngang), Professional (dương, ~0.4), Wide (dương, ~0.3), Text (dương nhẹ, ~0.2), Fullshot (dương nhẹ), Selfie (âm nhẹ), AI (âm nhẹ), Homemade (âm), Split (âm), SpecEffects (Special Effects, âm nhất toàn biểu đồ, khoảng -1.3).
>
> Chú giải màu ở góc trên bên trái ghi rõ: "Text" (chấm xanh dương), "Audio" (chấm đỏ), "Visual" (tam giác xanh lá). Hình này cho thấy pattern nhất quán xuyên suốt cả ba phương thức: nội dung "hỗ trợ thông tin" (informational support) luôn có đóng góp dương mạnh nhất, trong khi "hỗ trợ cảm xúc" (emotional support) luôn có đóng góp âm — khớp với phát hiện chính rằng khán giả ưu tiên nội dung mang tính thông tin hơn là hỗ trợ cảm xúc thuần túy. Ở phương thức hình ảnh, "footage thật/chân thực" (Real) và "chuyên nghiệp" (Professional) có ảnh hưởng dương mạnh nhất, còn "hiệu ứng đặc biệt" (SpecEffects) có ảnh hưởng âm mạnh nhất toàn bộ biểu đồ.

To identify which modality-specific features most strongly predict viewership more generally, we computed feature-weighted SHAP values for all textual, visual, and audio features. Figure 3 presents the ten most influential features from each modality (five with the clearest positive effects and five with the most negative).

Textual and audio analysis revealed that posts labeled as relating to "informational support" demonstrated substantially higher positive SHAP values, while posts labels as "emotional support" yielded low SHAP values. This suggests that audiences engaging with mental health-related content prioritize actionable information over affective expression. This finding has important implications for understanding how social media platforms function as informal health information systems. The preference for informational over emotional support content indicates that users may be actively seeking mental health guidance and practical coping strategies through these platforms. This behavior aligns with emerging research on digital health-seeking and suggests opportunities for future investigation into how AI-driven content moderation and recommendation systems might be audited or designed to support mental health information access while maintaining safety and accuracy standards. Results in the visual analysis corroborate these findings.

Additionally, videos appearing "real" (authentic footage) showed the strongest positive effect (Mean SHAP ≈ 0.5), followed by professional-appearing production quality, wide shots, and visible text overlays (Mean SHAP ≈ 0.3–0.4). Conversely, special effects showed the most dramatically negative contribution (Mean SHAP ≈ −1.3). Split-screen formats, homemade appearance, AI-generated content, and selfie framing all showed modest negative effects. Not only do audiences seem to favor informative content, but they also have preferences for high perceived authenticity and visual production polish in mental health content.

### Cross-Modal Interactions

Through modeling with XGBoost, we find that the interaction effects between visual and textual modalities reveal that differing levels of feature interactions drive engagement synergistically while others reduce engagement.

Figure 4a illustrates how visual meme formatting and textual humor interact to shape engagement. The interaction exhibits a threshold effect: when the probability of meme formatting exceeds 50%, the presence of humor in captions significantly amplifies engagement, as indicated by positive SHAP interaction values. This synergy is strongest when both features are highly probable. Below the 50% meme probability threshold, humor shows no discernible effect on engagement, suggesting that ambiguous or weak meme formatting fails to activate audience expectations for humorous content. This uni-directional pattern indicates that meme formats function as a visual cue that primes audiences to reward humor, but this only occurs when the meme format is sufficiently recognizable.

Figure 4b, showing the interaction between number of people present in image and textual probability of interpersonal relationship, demonstrates the opposite effect of Figure 4a. Here, divergence occurs on the left side of the graph. When videos contain no visible humans, discussions of interpersonal relationships increase viewership, as shown by positive SHAP interaction values. However, when one or more people appear in the visual frame, interpersonal relationship themes have no discernible effect on engagement. This suggests that non-literal representations of social connection may enhance viewership.

Lastly, Figure 4c, illustrates how selfie framing and self-disclosure interact to shape viewership through a threshold-dependent relationship. When selfie probability is low (left side of the graph), high self-disclosure (red/pink points) is associated with negative SHAP interaction values, indicating reduced viewership. Conversely, when selfie probability exceeds approximately 60 (right side of the graph), high self-disclosure (red/pink points) shifts to positive SHAP interaction values, indicating increased viewership. This pattern reveals that self-disclosure narratives require visual self-presentation to drive viewership effectively. Personal storytelling demands visual self-exposure to signal authenticity and build virtual connection.

---

**Figure 4: SHAP interaction plots illustrating cross-modal feature effects on viewership. Y-axis shows SHAP Values. X-axis shows one feature's magnitude. Blue represents low feature magnitude and red represents high magnitude.**

> **Mô tả chi tiết:** Gồm ba biểu đồ phân tán (scatter plot) xếp theo chiều dọc, mỗi biểu đồ minh họa tương tác giữa một cặp đặc trưng thuộc hai phương thức khác nhau. Ở mỗi biểu đồ: trục hoành là độ lớn của một đặc trưng (0–100), trục tung là "SHAP interaction value" cho cặp đặc trưng đó, và một **thang màu dọc bên phải** (từ xanh dương "thấp" đến hồng/đỏ "cao") thể hiện độ lớn của đặc trưng thứ hai — mỗi điểm trên biểu đồ được tô màu theo giá trị của đặc trưng thứ hai này.
>
> - **(a) "SHAP interaction between Meme format and caption humor":** Trục hoành "Meme" (xác suất định dạng meme, 0–100), trục tung "SHAP interaction value for Meme and Humor" (khoảng -0.02 đến 0.06), thang màu bên phải là "Humor" (0–90). Quan sát: ở vùng Meme thấp (0–50), các điểm dao động gần 0 bất kể màu sắc (giá trị Humor). Nhưng ở vùng Meme cao (>80), các điểm màu hồng/đỏ đậm (Humor cao) tách hẳn lên trên, đạt giá trị dương cao (~0.05–0.06), trong khi điểm màu xanh (Humor thấp) vẫn ở gần 0 hoặc âm nhẹ — thể hiện rõ hiệu ứng ngưỡng: chỉ khi định dạng meme đủ rõ ràng thì hài hước mới khuếch đại được tương tác.
> - **(b) "SHAP interaction between Number of People in frame and Interpersonal Relationship narratives in caption":** Trục hoành "NumberHuman" (số người trong khung hình, 0–6), trục tung "SHAP interaction value for NumberHuman and InterRel" (khoảng -0.02 đến 0.06), thang màu bên phải là "InterRel" (0–70). Quan sát: ở NumberHuman = 0 (không có người), các điểm màu hồng/đỏ đậm (InterRel cao) tách lên trên đạt giá trị dương cao nhất trong biểu đồ (~0.06), còn các điểm màu xanh vẫn thấp. Khi NumberHuman ≥ 1, tất cả các điểm (bất kể màu) đều co cụm gần 0 — không còn khác biệt rõ rệt. Đây là hiệu ứng ngưỡng ngược với biểu đồ (a): phân kỳ xảy ra ở phía **trái** (giá trị đặc trưng thấp) thay vì phía phải.
> - **(c) "SHAP interaction between Selfie visual format and Self Disclosure narrative in caption":** Trục hoành "Selfie" (0–90), trục tung "SHAP interaction value for Selfie and SelfDisclose" (khoảng -0.005 đến 0.010), thang màu bên phải là "SelfDisclose" (0–80). Quan sát: ở vùng Selfie thấp (bên trái), các điểm màu hồng/đỏ (SelfDisclose cao) có xu hướng nằm ở vùng **âm** (dưới 0). Nhưng khi Selfie tăng cao (bên phải, đặc biệt >60), các điểm màu hồng/đỏ chuyển sang vùng **dương** — thể hiện sự đảo chiều dấu tùy theo mức độ của biến còn lại, đúng như mô tả "threshold-dependent relationship" trong văn bản.
>
> Ba biểu đồ này minh họa trực quan ba dạng tương tác chéo phương thức (cross-modal) khác nhau được phát hiện trong nghiên cứu: (a) hiệp lực một chiều xuất hiện khi định dạng hình ảnh (meme) vượt ngưỡng; (b) hiệp lực chỉ xuất hiện khi KHÔNG có yếu tố hình ảnh cụ thể (không có người) — gợi ý biểu tượng trừu tượng có thể hiệu quả hơn; (c) tương tác đảo dấu hoàn toàn tùy theo ngưỡng của biến hình ảnh.

Similar to the beeswarm plot in Figure 2a, it is difficult to precisely interpret the SHAP interaction plots. To mathematically model how cross-modal interactions vary depending on feature intensity, we conducted piecewise regression analysis on SHAP interaction values across four quadrants using feature medians as thresholds. Figure 5 presents regression coefficients (beta values) for the three interaction pairs.

---

**Figure 5: Piecewise regression coefficients from SHAP interaction values across quadrants. Each interaction pair is represented by a distinct marker. Four quadrants represent different combinations of feature values: (-, -) indicates both features below median threshold; (+, +) indicates both above threshold; (-, +) and (+, -) represent mixed conditions where one feature is above and one below.**

> **Mô tả chi tiết:** Đây là một biểu đồ phân tán đơn giản với trục tung liệt kê **4 nhãn hạng mục (quadrant)** từ trên xuống dưới: "**(-, -)**", "**(+, -)**", "**(-, +)**", "**(+, +)**", và trục hoành "Beta" chạy từ khoảng -0.6 đến 0.8, có đường đứt nét dọc tại 0. Với mỗi hạng mục (mỗi hàng ngang), có **ba ký hiệu khác nhau** đại diện ba cặp tương tác, phân biệt bằng hình dạng và màu sắc (xem chú giải trong khung ở giữa biểu đồ):
> - **Tam giác xanh dương ("Meme / Humor")**
> - **Tam giác cam ("NumHuman / InterRel")**
> - **Dấu X xanh lá ("Selfie / SelfDisclose")**
>
> Đọc theo từng hàng: ở hàng **(-, -)** (cả hai đặc trưng đều thấp hơn median), tam giác xanh dương (Meme/Humor) nằm ở khoảng -0.35 (âm nhẹ), tam giác cam (NumHuman/InterRel) nằm gần 0 (~0.02), dấu X xanh lá (Selfie/SelfDisclose) nằm xa nhất về bên trái, khoảng -0.6 (âm mạnh nhất). Ở hàng **(+, -)** (đặc trưng thứ nhất cao, thứ hai thấp), tam giác xanh dương ở khoảng -0.5 (âm), cam ở gần 0, xanh lá X ở khoảng -0.55. Ở hàng **(-, +)** (đặc trưng thứ nhất thấp, thứ hai cao), tam giác xanh dương nhảy lên dương mạnh (~0.55–0.6), cam đạt giá trị dương rõ nhất trong hàng này (~0.3), xanh lá X ở khoảng -0.3 (vẫn âm nhưng ít hơn). Ở hàng **(+, +)** (cả hai đều cao), tam giác xanh dương ở khoảng 0.6–0.65 (dương mạnh), cam gần 0, xanh lá X đạt giá trị dương cao nhất (~0.7).
>
> Hình này trực quan hóa hệ số hồi quy tuyến tính từng khúc (piecewise regression beta) cho ba cặp tương tác chéo phương thức, phân theo 4 góc phần tư giá trị đặc trưng. Có thể thấy rõ 3 mẫu hình khác biệt: **Meme/Humor** (tam giác xanh dương) có hiệp lực rõ rệt ở cả hai hạng mục có Humor cao — (-, +) và (+, +) — nghĩa là hài hước trong văn bản luôn tăng lượt xem bất kể định dạng meme; **NumHuman/InterRel** (tam giác cam) chỉ có hiệu ứng dương đáng kể duy nhất ở hạng mục (-, +) — tức khi KHÔNG có người trong khung hình nhưng có chủ đề quan hệ liên cá nhân; **Selfie/SelfDisclose** (dấu X xanh lá) có sự phụ thuộc rõ rệt nhất: âm mạnh khi cả hai đều thấp, và chỉ dương mạnh khi cả hai đều cao — thể hiện tính chất "cần thiết lẫn nhau" giữa việc tự bộc lộ bằng lời và tự trình hiện bằng hình ảnh selfie.

The meme / humor interaction (blue triangles) shows clear synergy in the (+, +) and (-, +) quadrants. This indicates that high probability of humor in text correlates with an increase in viewership of the video irrespective of the meme format. Quadrants (-, -) and (+, -) show a moderate decrease in viewership. The number of humans / interpersonal relationships interaction (orange triangles) exhibits a different pattern: as noted previously, positive effects emerge when humans are absent but relationship discourse is present (-, + quadrant: β ≈ 0.3), and all other quadrants have nearly no effect on viewership. This asymmetry suggests audiences may engage more readily with abstract relationship representations—text screenshots, empty spaces, metaphorical imagery—allowing viewers to project their own experiences onto ambiguous visual content. The selfie / self-disclosure interaction (green ×) demonstrates the most pronounced dependency: strongly negative when both features are absent (-, - quadrant: β ≈ −0.6) and negative when self-disclosure occurs without visual self-presentation (-, + quadrant: β ≈ −0.3), but robustly positive when both are present (+, + quadrant: β ≈ 0.7).

The piecewise regression approach reveals interaction structures that would be obscured by linear modeling, providing more nuanced understanding of how multimodal features shape attention dynamics.

### Unimodal Measures are Inadequate in Multimodal Contexts

Lastly, we construct an example where unimodal measurements lack nuance. A common assumption of existing social science research is that coarse features–typically measured through textual lexicon–serve as reliable and effective proxies for making inferences on attention dynamics. Our findings challenge this assumption using sentiment, a common predictive variable for social media engagement, to show that affective measures can diverge substantially across modalities within the same content and textual sentiment fail to capture nuance in negative emotion across domains.

Figure 6 shows how facial emotions (as measured by Pyfeat) compare with textual sentiments from post caption and transcript sentiments. Since facial emotions are probabilities, points represent the average of emotions multiplied by the sentiment (Wei, Noh, and Chang 2025).

Figure 6 reveals inconsistent trends in the alignment between text sentiment, speech sentiment, and visual affect. Overall, captions are markedly flatter and more muted, with weighted average scores clustered in a narrow low range (≈ 0.05–0.10) across all emotion categories. In contrast, transcripts exhibit substantially higher and more differentiated sentiment weights (≈ 0.17–0.29), indicating stronger emotional expression in spoken content. Consequently, caption-based sentiment alone may systematically underestimate both emotional strength and emotional diversity relative to transcript-based analysis. The only consistent pattern observed across caption- and transcript-based sentiment is that sadness corresponds to the lowest sentiment in both written and spoken modalities.

Additionally, comparing our findings to a different domain of discourse reveals contextual variations. Interestingly, recent work in political communication showed that the facial emotion of anger is correlated to the most negative textual sentiment (Wei, Noh, and Chang 2025). In mental health, sadness seemed to be most correlated with a negative sentiment. As Leo Tolstoy famously wrote in *Anna Karenina* (1877), "Happy families are all alike; every unhappy family is unhappy in its own way." Similarly, the manifestation of negativity may be domain specific, with anger in politics sadness in mental health.

---

**Figure 6: Comparison of Facial Emotion Scores with 95% Confidence Intervals against Caption and Transcript Text Sentiment**

> **Mô tả chi tiết:** Đây là một biểu đồ điểm ngang (dot plot) với thanh sai số, trục tung liệt kê 7 loại cảm xúc từ PyFeat theo thứ tự từ trên xuống: **happiness, surprise, disgust, fear, neutral, anger, sadness**. Trục hoành "Weighted Average Score" chạy từ 0.05 đến 0.30. Với mỗi cảm xúc, có **hai điểm** đặt cạnh nhau theo chú giải (góc trên trái): chấm **xanh dương** = "Caption Sentiment" (cảm xúc trọng số theo văn bản chú thích) và chấm **cam** = "Transcript Sentiment" (cảm xúc trọng số theo bản chép lời giọng nói), mỗi chấm có thanh sai số ngang mảnh thể hiện khoảng tin cậy 95%.
>
> Quan sát rõ ràng: với **mọi** loại cảm xúc, chấm cam (Transcript) luôn nằm **bên phải** (giá trị cao hơn) chấm xanh dương (Caption) — khoảng cách này khá lớn và nhất quán. Cụ thể, các chấm xanh dương (Caption) đều tập trung trong khoảng hẹp 0.05–0.10, trong khi các chấm cam (Transcript) trải rộng và cao hơn, trong khoảng 0.17–0.29 (transcript của "disgust" và "surprise" đạt giá trị cao nhất, gần 0.28-0.29). Điểm đáng chú ý là **sadness** (buồn bã) có giá trị thấp nhất ở cả hai màu (thấp nhất trong toàn bộ 7 hạng mục cho cả Caption và Transcript) — đây là mẫu hình nhất quán duy nhất giữa hai phương thức văn bản.
>
> Hình này minh chứng cho luận điểm chính của phần "Unimodal Measures are Inadequate": cảm xúc đo từ văn bản chú thích (caption) hệ thống hóa đánh giá thấp cả cường độ lẫn sự đa dạng cảm xúc so với bản chép lời giọng nói — nghĩa là nếu chỉ dùng phân tích cảm xúc dựa trên văn bản chú thích đơn lẻ, nhà nghiên cứu sẽ bỏ lỡ phần lớn tín hiệu cảm xúc thực sự có trong nội dung video.

Applying this framework to 162,965 TikTok videos about social anxiety disorder demonstrates its empirical value. We show that sentiment diverges systematically across modalities, with facial expressions predicting engagement while textual sentiment produces noisy signals—evidence that single-modality proxies introduce systematic bias. Cross-modal interactions exhibit clear threshold effects: meme formats synergize with humor only when both are strongly present and selfie framing amplifies self-disclosure. These threshold-dependent patterns would be impossible to detect through manual coding at scale or through learned embeddings without interpretable attribution.

The framework generalizes beyond mental health communication through its modular architecture. Researchers can substitute domain-appropriate classification schemes (political frames, misinformation indicators) while maintaining the same analytical pipeline.

---

## Discussion

### Methodological Contributions

Multimodal communication on short-form video platforms presents computational social scientists with a fundamental challenge: how to systematically extract, integrate, and interpret heterogeneous features across text, visual, and audio modalities at scale while preserving interpretability. This study addresses that challenge by introducing a methodological framework that combines automated probabilistic feature extraction with Shapley value-based attribution, enabling researchers to quantify both individual feature contributions and cross-modal interactions in a unified explanatory framework.

Our approach makes three integrated methodological advances that together transform opaque multimodal content into interpretable, theory-grounded variables. First, zero-shot probabilistic classification enables theory-driven feature extraction without fine-tuning, representing discourse categories and visual attributes as continuous probability distributions (0-100) rather than discrete labels. This preserves measurement uncertainty, a theoretical central value, while producing features directly comparable across modalities.

Second, we extend SHAP interpretability through feature-weighted aggregation (β_SHAP), consolidating point-level attributions into regression-style coefficients that social scientists can interpret as clarity in direction of impact, while respecting the nonlinear complexity of gradient-boosting trees.

Third, piecewise regression on SHAP interaction values reveals threshold-dependent cross-modal synergies by partitioning feature space at median thresholds and estimating separate effects within each quadrant. This formalizes when modalities must coordinate versus when they operate independently.

Applying this framework to 162,965 TikTok videos about social anxiety disorder demonstrates its empirical value. We show that sentiment diverges systematically across modalities, with facial expressions predicting engagement while textual sentiment produces noisy signals—evidence that single-modality proxies introduce systematic bias. Cross-modal interactions exhibit clear threshold effects: meme formats synergize with humor only when both are strongly present and selfie framing amplifies self-disclosure. These threshold-dependent patterns would be impossible to detect through manual coding at scale or through learned embeddings without interpretable attribution.

The framework generalizes beyond mental health communication through its modular architecture. Researchers can substitute domain-appropriate classification schemes (political frames, misinformation indicators) while maintaining the same analytical pipeline.

### Mental Health Communication

In addition to methodological contributions, our findings reveal several substantive patterns about how mental health content functions in algorithmically mediated environments, with implications for both health communication research and platform design.

In affective analysis, the primacy of facial expressions over textual sentiment suggests visual self-presentation signals authenticity more effectively than text. Positive facial expressions, particularly happiness and neutral affect, predicted higher potentially because they signal approachability and emotional safety to audiences navigating sensitive content. This aligns with research on nonverbal communication showing that faces serve as privileged channels for affective authenticity (Slepian and Carr 2019). This also has implications for peer support interventions and mental health advocacy campaigns, suggesting that visual warmth may be more critical in engaging audiences than text in multimodal contexts.

The preference for informational over emotional support indicates TikTok functions as an informal health information system rather than a traditional support group. Content labeled as providing informational support demonstrated higher viewership than content offering emotional validation or empathy. This pattern suggests users actively seek actionable guidance rather than affective connection, treating short-form video platforms as educational resources for mental health literacy. This behavior has important implications for understanding digital health-seeking and raises questions about information quality, accuracy, and potential harms. If audiences prioritize informational content from peer creators over emotional support, platforms should consider how recommendation algorithms might inadvertently amplify health misinformation or unqualified advice while suppressing professionally vetted resources.

### Limitations and Future Work

Our study faces three limitations that point to methodological refinements. First, TikTok's practice of overlaying music with speech creates noise in audio attribution, as our pipeline does not separate these sources. Acoustic features thus capture composite signals rather than isolating speech or music independently—audio source separation techniques would enable more precise attribution. Second, our focus on TikTok limits generalizability, as algorithmic recommendation systems, user demographics, and interface affordances differ across platforms like Instagram Reels and YouTube Shorts. Cross-platform comparative studies would distinguish universal multimodal principles from platform-specific effects. Third, treating videos as static snapshots ignores how multimodal composition evolves temporally within content. Future work incorporating temporal feature extraction would reveal narrative dynamics and attention retention patterns throughout video duration.

The pipeline's modular architecture facilitates these extensions while supporting adaptation to other domains. Researchers can substitute classification schemes (political frames, misinformation indicators), outcome variables (shares, comments, conversion), and contextual features (creator demographics, posting time) to address questions in political communication, public health campaigns, or commercial content. Just as negative sentiment present differentially with facial affect, the dynamics of cross-modal interaction may yield fruitful, domain-specific outcomes.

---

## Conclusion

As computational social science increasingly grapples with rich, unstructured data from platforms where meaning-making operates multimodally, the methodological tools developed here become essential infrastructure. This study introduces a framework that combines automated probabilistic feature extraction with Shapley value-based attribution, enabling researchers to quantify individual feature contributions and cross-modal interactions while preserving interpretability. Our contribution, and hope, is that this helps envelop the necessary conditions for computation social science: analysis at scale, with theoretical grounding, and with interpretability sufficient for social scientific inference.

---

## References

Ali, A.; and Molla, D. 2025. A Systematic Literature Review on Multimodal Text Summarization. *ACM Computing Surveys*, 58(3): 1–38.

Andalibi, N.; Ozturk, P.; and Forte, A. 2017. Sensitive self-disclosures, responses, and social support on Instagram: The case of #depression. In *Proceedings of the 2017 ACM conference on computer supported cooperative work and social computing*, 1485–1500.

Bazarova, N. N.; and Choi, Y. H. 2014. Self-disclosure in social media: Extending the functional approach to disclosure motivations and characteristics on social network sites. *Journal of Communication*, 64(4): 635–657.

Bickham, C.; Kazemi-Nia, K.; Luceri, L.; Lerman, K.; and Ferrara, E. 2024. Hidden in Plain Sight: Exploring the Intersections of Mental Health, Eating Disorders, and Content Moderation on TikTok. In *Proceedings of the ICWSM Workshop on Data for the Wellbeing of Most Vulnerable*.

Brkic, M.; Razzouki, A. F.; Tevissen, Y.; Guetari, K.; and Yacoubi, M. A. E. 2025. Frame Sampling Strategies Matter: A Benchmark for small vision language models. arXiv preprint arXiv:2509.14769.

Brossier, P. M. 2006. Automatic annotation of musical audio for interactive applications. Ph.D. thesis.

Chen, H.; Bisbee, J.; Tucker, J. A.; and Nagler, J. 2025. Labeling social media posts: does showing coders multimodal content produce better human annotation, and a better machine classifier? *Political Science Research and Methods*, 1–13.

Chen, T. 2016. XGBoost: A Scalable Tree Boosting System. Cornell University.

Cheong, J. H.; Jolly, E.; Xie, T.; Byrne, S.; Kenney, M.; and Chang, L. J. 2023. Py-feat: Python facial expression analysis toolbox. *Affective Science*, 4(4): 781–796.

Cutrona, C. E.; and Suhr, J. A. 1992. Controllability of stressful events and satisfaction with spouse support behaviors. *Communication Research*, 19(2): 154–174.

Daft, R. L.; and Lengel, R. H. 1986. Organizational information requirements, media richness and structural design. *Management Science*, 32(5): 554–571.

Elbagir, S.; and Yang, J. 2019. Twitter sentiment analysis using natural language toolkit and VADER sentiment. In *Proceedings of the international multiconference of engineers and computer scientists*, volume 122, 13–15. International Association of Engineers.

FFmpeg Developers. 2025. FFmpeg: A complete, cross-platform solution to record, convert and stream audio and video. https://www.ffmpeg.org/. Official website of the FFmpeg open-source multimedia framework.

Hong, L.; Doumith, A. S.; and Davison, B. D. 2013. Co-factorization machines: modeling user interests and predicting individual decisions in twitter. In *Proceedings of the sixth ACM international conference on Web search and data mining*, 557–566.

Horstmann, G. 2003. What do facial expressions convey: Feeling states, behavioral intentions, or actions requests? *Emotion*, 3(2): 150.

Huang, Q.; Lei, S.; and Chen, Z. 2025. Parasocial interaction and problematic use of short-form video applications: unveiling the mediating mechanism. *Frontiers in Psychology*, 16: 1584685.

Islam, M. M.; Kakouros, S.; Heikkila, J.; and Oussalah, M. 2025. Towards an Automated Multimodal Approach for Video Summarization: Building a Bridge Between Text, Audio and Facial Cue-Based Summarization. arXiv preprint arXiv:2506.23714.

Kandhare, M.; and Gisselbrecht, T. 2024. An empirical comparison of video frame sampling methods for multi-modal rag retrieval. arXiv preprint arXiv:2408.03340.

Kennedy, C. J.; Gajjar, B.; Chang, H.-C. H.; Unger, J. B.; and Vassey, J. 2025. Demographic trends in e-cigarette social media marketing: perceiving gender presentation and facial age via computer vision. *Nicotine and Tobacco Research*, ntaf057.

Kress, G. R.; and Van Leeuwen, T. 2001. Multimodal discourse: The modes and media of contemporary communication. (No Title).

Li, S.; Wu, S.; Liu, T.; Zhang, H.; Guo, Q.; and Peng, Z. 2024. Understanding the Features of Text-Image Posts and Their Received Social Support in Online Grief Support Communities. In *Proceedings of the International AAAI Conference on Web and Social Media*, volume 18, 917–929.

Liu, J.; Su, Y.; Seth, P.; et al. 2025. Can Large Language Models Grasp Concepts in Visual Content? A Case Study on YouTube Shorts about Depression. arXiv preprint arXiv:2503.05109.

Lundberg, S. M.; and Lee, S.-I. 2017. A unified approach to interpreting model predictions. *Advances in neural information processing systems*, 30.

Meghawat, M.; Yadav, S.; Mahata, D.; Yin, Y.; Shah, R. R.; and Zimmermann, R. 2018. A multimodal approach to predict social media popularity. In *2018 IEEE conference on multimedia information processing and retrieval (MIPR)*, 190–195. IEEE.

Milton, A.; Ajmani, L.; DeVito, M. A.; and Chancellor, S. 2023. "I see me here": Mental health content, community, and algorithmic curation on TikTok. In *Proceedings of the 2023 CHI Conference on Human Factors in Computing Systems*, 1–19.

Niu, S.; Bartolome, A.; Mai, C.; and Ha, N. B. 2021. #StayHome #WithMe: how do YouTubers help with COVID-19 loneliness? In *Proceedings of the 2021 CHI conference on human factors in computing systems*, 1–15.

Prokhorenkova, L.; Gusev, G.; Vorobev, A.; Dorogush, A. V.; and Gulin, A. 2018. CatBoost: unbiased boosting with categorical features. *Advances in neural information processing systems*, 31.

PyDub Developers. 2025. PyDub: Manipulate audio with a simple and easy high-level interface. https://www.pydub.com/. Official homepage and documentation for the PyDub Python audio processing library.

Radford, A.; Kim, J. W.; Xu, T.; Brockman, G.; McLeavey, C.; and Sutskever, I. 2023. Robust speech recognition via large-scale weak supervision. In *International conference on machine learning*, 28492–28518. PMLR.

Salih, A. M.; Raisi-Estabragh, Z.; Galazzo, I. B.; Radeva, P.; Petersen, S. E.; Lekadir, K.; and Menegaz, G. 2025. A perspective on explainable artificial intelligence methods: SHAP and LIME. *Advanced Intelligent Systems*, 7(1): 2400304.

Slepian, M. L.; and Carr, E. W. 2019. Facial expressions of authenticity: Emotion variability increases judgments of trustworthiness and leadership. *Cognition*, 183: 82–98.

Trzcinski, T.; and Rokita, P. 2017. Predicting popularity of online videos using support vector regression. *IEEE Transactions on Multimedia*, 19(11): 2561–2570.

Vilares, D.; Alonso, M. A.; and Gómez-Rodríguez, C. 2015. On the usefulness of lexical and syntactic processing in polarity classification of Twitter messages. *Journal of the Association for Information Science and Technology*, 66(9): 1799–1816.

Violot, C.; Elmas, T.; Bilogrevic, I.; and Humbert, M. 2024. Shorts vs. regular videos on YouTube: A comparative analysis of user engagement and content creation trends. In *Proceedings of the 16th ACM Web Science Conference*, 213–223.

Wang, X.; Chen, G.; Qian, G.; Gao, P.; Wei, X.-Y.; Wang, Y.; Tian, Y.; and Gao, W. 2023. Large-scale multi-modal pre-trained models: A comprehensive survey. *Machine Intelligence Research*, 20(4): 447–482.

Wang, Y. 2021. Multimodal analysis: researching short-form videos and the theatrical practices. *Proceedings of the 104th Association for Education in Journalism and Mass Communication*, 1: 1–19.

Wei, C.; Noh, S.; and Chang, H.-C. H. 2025. Faces Speak Louder Than Words: Emotions Versus Textual Sentiment in the 2024 USA Presidential Election. In *Companion Proceedings of the ACM on Web Conference 2025*, 1390–1393.

Winter, E. 2002. The shapley value. *Handbook of game theory with economic applications*, 3: 2025–2054.

Wu, B.; Cheng, W.-H.; Zhang, Y.; Huang, Q.; Li, J.; and Mei, T. 2017. Sequential prediction of social media popularity with deep temporal context networks. arXiv preprint arXiv:1712.04443.

Wu, P.; Zou, S.; Chen, C.; and Song, Y. 2025. Hotbed of Stigmatization or Source of Support: A Multimodal Analysis of Mental Health-Related Videos on Douyin. *Computers in Human Behavior*, 108716.

Xie, X.; Lin, Y.; and Bai, Q. 2025. The recovery function of parasocial relationships for hopelessness on short-form video platforms: a moderated mediation study. *BMC Public Health*, 25(1): 3668.

Yazdavar, A. H.; Mahdavinejad, M. S.; Bajaj, G.; Romine, W.; Sheth, A.; Monadjemi, A. H.; Thirunarayan, K.; Meddar, J. M.; Myers, A.; Pathak, J.; et al. 2020. Multimodal mental health analysis in social media. *Plos one*, 15(4): e0226248.

---

## Appendix

### Textual/Transcript Classification Prompt

**System prompt**

You are a public health researcher analyzing mental health discourse in social media post texts. Your task is to evaluate the following text:

The following formatting notes are extremely important to follow exactly correctly:

Please give probabilities as percentage likelihood (i.e. 1% if very unlikely and 99% if extremely likely)

Corresponding to the questions below, you will need to output a JSON object. Return the structured JSON only, with no additional text, descriptions, or explanations.

**Mental health topics**

Please provide the probability that the text's content relates to coping strategies?

Please provide the probability that the text's content relates to communication in social interactions?

Please provide the probability that the text's content relates to interpersonal relationships?

Please provide the probability that the text's content relates to self-growth? Please provide the probability that the text's content relates to situational stressors?

Please provide the probability that the text's content contains the use of humor?

**Types of Social Support**

Please provide the probability that the text's content relates to emotional support (e.g., expressions of empathy, love, trust and caring)?

Please provide the probability that the text's content relates to instrumental support (e.g., tangible aid and service)?

Please provide the probability that the text's content relates to informational support (e.g., advice, suggestions, and information)?

Please provide the probability that the text's content relates to appraisal support (e.g., information that is useful for self-evaluation)?

Based on the content, determine whether the text is seeking information, providing information, both, neither or unclear. Return this as a string: `"seeking"`, `"providing"`, `"both"`, `"neither"`, or `"unclear"`.

**Content Themes**

Please provide the probability that the text's content relates to political issues.

Please also provide the probability that the text's content relates to healthcare.

Please also provide the probability that the text's content relates to foreign affairs (e.g., foreign policy, war, global leaders).

Please also provide the probability that the text's content relates to economic issues.

Please also provide the probability that the text's content relates to climate issues.

Please also provide the probability that the text's content relates to COVID-19. Please also provide the probability that the text's content relates to immigration.

Please also provide the probability that the text's content relates to crime or law enforcement.

Please also provide the probability that the text's content relates to technology.

Please also provide the probability that the text's content relates to large language models or AI chatbots. If large language models or AI chatbots are mentioned, also describe the stance as "positive", "neutral", "negative", or "unclear".

Please also provide the probability that the text's content engages in advocacy, such as promoting a cause or calling for social or political change?

Please also provide the probability that the text's content aims to raise awareness, such as by educating others about a specific issue or condition?

Please also provide the probability that the text's content includes a call to action, such as encouraging the audience to take a specific step (e.g., donate, reach out, seek help)?

Please also provide the probability that the text's content involves self-disclosure through personal narrative, such as sharing one's own experiences or mental health journey?

If the text mentions any mental health conditions (e.g., depression, anxiety, PTSD), list all mentioned conditions as strings.

If the text mentions other social media profiles (e.g., @username), list all usernames mentioned.

If the text references social media platforms other than TikTok (e.g., Instagram, Twitter), list all platforms referenced.

### Visual Classification Prompt

**System prompt**

You are a public health researcher analyzing mental health discourse in social media post visuals. Your task is to evaluate the following image.

The following formatting notes are extremely important to follow exactly correctly:

If an image includes any text, please extract it all into a string.

Please give probabilities as percentage likelihood (i.e. 1% if very unlikely and 99% if extremely likely)

Corresponding to the questions below, you will need to output a JSON object. Return the structured JSON only, with no additional text, descriptions, or explanations.

**Basic Identification**

Describe this image in 200 words or less. Return as string.

State whether the frame is most likely a real photo or AI-generated.

Please provide the probability that the frame contains text (label as Text:).

Please provide the probability that the frame uses special effects (label as SpecialEffects:).

**Textual content:**

If the frame includes any text, please extract it all into a string (label as TextContent:).

If it contains text, what language is it (label as Language:)? If there are multiple languages, please include them as multiple fields. If the frame includes any hashtags, please extract it all into a string (label as Hashtags:).

If the frame includes any locations, please extract it all into a string (label as Location:).

If the frame includes any date, please extract it all into a string (label as Date:).

If the frame includes any link or QR code, please extract the link all into a string (label as Link:).

If the frame includes any song names or music, please extract it all into a string (label as Music:).

**Visual content**

If the image contains an individual, what objects are the person interacting with directly? List all objects as strings. If there are multiple individuals, list all (label as RelevantObjects:).

Do you recognize any individuals or public figures from the frame? If so, who are they? (label as KnownIndividuals:)

Where is the setting of the location (e.g., bedroom, car, park, office, etc.) (label as Location:)?

Please provide the probability that the style of video shot is a close-up (label as CloseUp:).

Please provide the probability that the style of video shot is a full shot (label as FullShot:).

Please provide the probability that the style of video shot is a two shot (label as TwoShot:).

Please provide the probability that the style of video shot is a point-of-view (label as POV:).

Please provide the probability that the style of video shot is a Wide (label as Wide:).

Please provide the probability that the frame is split into segments (label as Split:).

How many segments is the frame split into? (label as Segments:).

How are the segments split? Vertically, horizontally or other? (label as Orientation:).

Please provide the probability that the recording is a Selfie, i.e., very close-up and clearly hand-held (label as Selfie:)

Please provide the probability that the recording is Homemade, i.e., non-professional and clearly not hand-held, such as footage filmed on a tripod (label as Homemade:).

Please provide the probability that the type of recording is professional (label as Professional:).

Please provide the probability that the frame depicts a meme (label as Meme:)?

What cartoon or anime source is this meme from (Family Guys, The Simpsons, etc.) (label as MemeSource:)?

Please provide the probability that the frame is a drawing/illustration? (label as Illustration:)

Please provide the probability that the frame shows someone dancing (label as Dance:).

Please provide the probability that the frame shows someone singing (label as Sing:).

### Zero-shot Labeling Validation

**Table 1: Percent Validity of Caption Labeling by Category**

| Category | Validity |
|---|---|
| Appraisal Support | 75% |
| Coping Strategies | 90% |
| Emotional Support | 90% |
| Healthcare | 100% |
| Humor | 95% |
| Informational Support | 90% |
| Interpersonal Relationships | 100% |
| Political Issues | 100% |
| Self-Growth | 95% |
| Situational Stressors | 65% |
| **Overall** | **90%** |

**Table 2: Percent Validity of Transcript Labeling by Category**

| Category | Validity |
|---|---|
| Appraisal Support | 85% |
| Communication Probability | 75% |
| Coping Strategies | 90% |
| Emotional Support | 70% |
| Healthcare | 90% |
| Humor | 85% |
| Informational Support | 95% |
| Instrumental Support | 85% |
| Self-Disclosure Narrative | 100% |
| Self-Growth | 90% |
| **Overall** | **86.5%** |

**Table 3: Percent Validity of Image Labeling by Category**

| Category | Validity |
|---|---|
| AI | 60% |
| Full Shot | 75% |
| Homemade | 100% |
| Professional | 70% |
| Real | 100% |
| Selfie | 75% |
| Special Effects | 75% |
| Split | 100% |
| Text | 85% |
| Wide | 95% |
| **Overall** | **83.5%** |

### Full Shap Beeswarm Plots

---

**Figure 7: SHAP Summary Plot of textual, visual, and auditory features. Colors represent the feature magnitude, where blue represents low magnitude and red represents high magnitude.**

> **Mô tả chi tiết:** Đây là bộ ba biểu đồ beeswarm đầy đủ (mở rộng của Figure 2a nhưng bao trùm toàn bộ đặc trưng, không chỉ đặc trưng cảm xúc), trình bày trong 3 panel:
>
> **(a) "SHAP value distributions for probabilistic textual features"** (góc dưới trái): Trục hoành "SHAP value (impact on model output)" từ khoảng -0.6 đến 0.5. Trục tung liệt kê 19 đặc trưng văn bản từ trên xuống: informational_support (điểm hồng/đỏ tập trung dương mạnh nhất), humor, self_disclosure_narrative, interpersonal_relationships, awareness, emotional_support (điểm trải khá đều, có nhánh âm), self_growth, healthcare, call_to_action, advocacy, communication_probability, coping_strategies, situational_stressors, technology, instrumental_support, political_issues (đặc biệt: các điểm trải rộng cả hai phía cực đoan, từ rất âm -0.5 đến dương 0.3, phản ánh tính phân cực cao của chủ đề chính trị), appraisal_support, crime_law_enforcement, economic_issues, covid_19 (đặc trưng thưa, gần 0).
>
> **(b) "SHAP value distributions for probabilistic auditory features"** (trên cùng bên phải): Trục hoành cùng thang, từ -0.15 đến 0.5. Trục tung liệt kê 19 đặc trưng âm thanh: fluctuation_pitch, informational_support (điểm hồng đậm dương rõ, tương tự văn bản), communication_probability, self_disclosure_narrative, average_pitch, humor, situational_stressors, awareness, coping_strategies, advocacy, interpersonal_relationships, instrumental_support, self_growth, emotional_support, call_to_action, music_present, political_issues, appraisal_support, crime_law_enforcement, healthcare — hầu hết các điểm tập trung sát quanh 0 với một số điểm ngoại lai (outlier) trải xa về phía dương, đặc biệt là communication_probability và political_issues.
>
> **(c) "SHAP value distributions for probabilistic visual features"** (dưới cùng bên phải): Trục hoành từ -0.3 đến 0.3+. Trục tung liệt kê 17 đặc trưng hình ảnh: Real (điểm hồng/đỏ dương rõ nhất), SpecialEffects (điểm phân tán rộng, có xu hướng âm khi giá trị cao — màu đỏ nằm bên trái), Professional, Selfie, NumberHuman, Wide, Meme, CloseUp, Homemade (điểm màu xanh dương/thấp trải dài dương, màu đỏ/cao lại âm — mẫu hình đảo ngược), FullShot, POV, Segments, Text, Dance (đặc trưng có điểm ngoại lai dương xa nhất, tới hơn 0.3), AI, Split, TwoShot, Sing.
>
> Cả ba panel đều dùng chung một thang màu dọc bên phải mỗi biểu đồ, từ xanh dương ("Low" - giá trị đặc trưng thấp) đến đỏ/hồng ("High" - giá trị đặc trưng cao). Hình này là phiên bản đầy đủ, chi tiết của toàn bộ tập đặc trưng cho cả ba phương thức, dùng để tham khảo bổ sung (trong phần Phụ lục) ngoài các đặc trưng nổi bật đã chọn lọc và trình bày ở Figure 3 trong phần kết quả chính.

### Regression Plots

---

**Figure 8: Regression plots for textual, visual, and auditory features.**

> **Mô tả chi tiết:** Gồm ba biểu đồ phân tán (scatter plot) xếp theo chiều dọc, mỗi biểu đồ thể hiện mối quan hệ giữa lượt xem dự đoán (predicted viewership, trục hoành) từ mô hình chỉ dùng một phương thức, và lượt xem thực tế đã lấy log (trục tung "view_count"), kèm một đường hồi quy tuyến tính màu xanh dương đậm với dải tin cậy màu xanh nhạt bao quanh.
>
> - **(a) Đặc trưng văn bản (Textual features):** Trục hoành từ khoảng 2.0 đến 3.4. Các điểm phân tán khá rộng quanh đường hồi quy, với một cụm điểm dày đặc ở khoảng giữa (2.4–3.0) và một số điểm nằm ở trục tung = 0 (video có ít/không lượt xem) rải rác ở phía dưới. Đường hồi quy có độ dốc dương rõ ràng, đi từ khoảng (2.0, 2.0) đến (3.4, 3.5) — cho thấy quan hệ dương giữa dự đoán dựa trên văn bản và lượt xem thực tế.
> - **(b) Đặc trưng hình ảnh (Visual features):** Trục hoành hẹp hơn, từ khoảng 2.4 đến 3.2 — cho thấy mô hình chỉ dùng đặc trưng hình ảnh có độ phân tán dự đoán hẹp hơn nhiều so với văn bản. Đường hồi quy cũng có độ dốc dương nhưng thoải hơn, từ khoảng (2.4, 2.4) đến (3.2, 3.4). Các điểm phân tán rất dày đặc quanh giá trị trung tâm (~2.7–2.9), với đuôi các điểm 0 ở phía dưới.
> - **(c) Đặc trưng âm thanh (Auditory features):** Trục hoành rộng nhất, từ 1.0 đến hơn 4.0. Đây là biểu đồ có mật độ điểm dữ liệu dày đặc nhất, tạo thành một "đám mây" lớn tập trung quanh khoảng (2.5–3.0, 2–4), với đường hồi quy dốc lên rõ ràng từ khoảng (1.0, 1.2) đến (4.2, 4.3) — độ dốc trực quan có vẻ mạnh hơn so với hai phương thức kia. Cũng có một dải các điểm ở trục tung = 0 trải dài toàn bộ trục hoành, đại diện cho các video không có lượt xem ghi nhận.
>
> Ba biểu đồ hồi quy đơn giản này minh họa trực quan mối quan hệ tuyến tính tổng thể (không phân rã theo đặc trưng riêng lẻ như SHAP) giữa dự đoán lượt xem từ mỗi phương thức đơn lẻ và lượt xem thực tế đã log — cung cấp bằng chứng bổ sung cho khả năng dự đoán cơ bản của mỗi phương thức trước khi đi vào phân tích SHAP chi tiết hơn.