---
title: Engagement Prediction of Short Videos with LMMs
type: note
permalink: rivf-engagement-benchmark/main-reference/engagement-prediction-of-short-videos-with-lmms
---

# Engagement Prediction of Short Videos with Large Multimodal Models

**Wei Sun¹\*, Linhan Cao²\*, Yuqin Cao², Weixia Zhang¹†, Wen Wen³, Kaiwei Zhang², Zijian Chen², Fangfang Lu⁴, Xiongkuo Min²†, Guangtao Zhai²†**

¹East China Normal University, ²Shanghai Jiao Tong University, ³City University of Hong Kong, ⁴Shanghai University of Electric Power

\*These authors contributed equally to this work.
†Corresponding authors.

arXiv:2508.02516v2 [cs.CV] 10 Aug 2025

Code available at: https://github.com/sunwei925/LMM-EVQA.git

---

## Abstract

The rapid proliferation of user-generated content (UGC) on short-form video platforms has made video engagement prediction increasingly important for optimizing recommendation systems and guiding content creation. However, this task remains challenging due to the complex interplay of factors such as semantic content, visual quality, audio characteristics, and user background. Prior studies have leveraged various types of features from different modalities, such as visual quality, semantic content, background sound, etc., but often struggle to effectively model their cross-feature and cross-modality interactions. In this work, we empirically investigate the potential of large multimodal models (LMMs) for video engagement prediction. We adopt two representative LMMs: VideoLLaMA2, which integrates audio, visual, and language modalities, and Qwen2.5-VL, which models only visual and language modalities. Specifically, VideoLLaMA2 jointly processes key video frames, text-based metadata, and background sound, while Qwen2.5-VL utilizes only key video frames and text-based metadata. Trained on the SnapUGC dataset, both models demonstrate competitive performance against state-of-the-art baselines, showcasing the effectiveness of LMMs in engagement prediction. Notably, VideoLLaMA2 consistently outperforms Qwen2.5-VL, highlighting the importance of audio features in engagement prediction. By ensembling two types of models, our method achieves first place in the ICCV VQualA 2025 EVQA-SnapUGC Challenge on short-form video engagement prediction. The code is available at https://github.com/sunwei925/LMM-EVQA.git.

---

## 1. Introduction

The widespread popularity of short-form video platforms such as TikTok, YouTube Shorts, and Snapchat has led to an unprecedented surge in user-generated content (UGC). With millions of UGC videos uploaded to these platforms every day, accurately predicting video engagement (i.e., estimating how likely a video is to capture and sustain viewer attention) has become essential for optimizing content recommendation, enhancing user retention, and also guiding content creation.

Video engagement is commonly measured using metrics such as view count, average watch time, average watch percentage, and like rate [2]. However, these metrics can be biased; for instance, longer videos are inherently less likely to be watched in full compared to shorter ones. To address such limitations, several studies have proposed more robust engagement metrics. Wu et al. [55] introduce a relative engagement metric that accounts for varying video durations by modeling mutual relationships and ranking orders among videos with similar durations. Zhan et al. [60] suggest training separate models for videos of different durations to mitigate duration-related bias. Li et al. [21] propose two alternative metrics: Normalized Average Watch Percentage (NAWP), which normalizes average watch percentage across videos, and Engagement Continuation Rate (ECR), which measures the proportion of users who watch beyond a certain duration (e.g., five seconds). In this paper, we focus on the ECR metric, as it better reflects a video's ability to attract and retain viewer attention, and is also highly correlated with NAWP.

However, predicting ECR in cold-start scenarios (i.e., when newly uploaded videos lack any user interaction data) remains a challenging task, as it requires modeling the complex interplay among various factors, including the video's semantic content, visual quality, background audio, and user-related characteristics. Recent studies [21, 55] have attempted to address this by leveraging various features from multiple modalities, such as video quality assessment (VQA) features [32], aesthetic features [44], background sound [4], and textual metadata (e.g., titles and descriptions) [21], video captioning [21], etc., and feeding them into regression networks to estimate the ECR value. Nevertheless, these approaches often suffer from limitations in the expressiveness of the extracted features and the ability of regression networks to effectively model cross-feature and cross-modality interactions, resulting in suboptimal performance.

In addition to the two-stage video engagement prediction paradigm, large multimodal models (LMMs), which directly model multi-modal data such as visual, audio, and textual inputs, hold strong potential for predicting video engagement, yet remain largely unexplored. In this work, we empirically investigate the effectiveness of LMMs for ECR prediction. Given that video engagement is influenced by a combination of factors, we adopt two representative LMMs: VideoLLaMA2 [8], an audio-visual-language model, and Qwen2.5-VL [1], a visual-language model — both state-of-the-art in their respective domains. By comparing these two types of LMMs, we could further analyze the role of audio in video engagement prediction.

Specifically, we categorize the inputs to LMMs into three modalities: (1) visual input, which consists of key video frames used to extract semantic content, visual quality, aesthetic attributes, and other visual features; (2) textual metadata, including video titles and descriptions that provide keywords and high-level summaries of the content (e.g., video category or topic); and (3) background sound, which captures audio information such as music and speech. For VideoLLaMA2, all three modalities are utilized, while Qwen2.5-VL leverages only visual input and textual metadata. In terms of prediction strategy, we explore two types of regression methods. For VideoLLaMA2, we extract the hidden representation from the model's final layer and append a lightweight regression head composed of a two-layer multilayer perceptron (MLP). In contrast, for Qwen2.5-VL, we formulate ECR prediction as a token-level regression task, where the model directly generates a numerical value as output.

By training both models on the SnapUGC dataset [21] — a large-scale collection of user-generated short videos from Snapchat Spotlight annotated with ECR values — we observe that both types of LMMs consistently outperform the baseline model, a two-stage video engagement prediction method. This demonstrates the strong potential of LMMs for video engagement prediction. Furthermore, we find that VideoLLaMA2 significantly outperforms Qwen2.5-VL, despite the latter being a more recent model with superior performance on general visual tasks. This performance gap highlights the important role of audio in engagement prediction and suggests that audio information should not be overlooked. Finally, by ensembling predictions from both models, our method achieves first place in the EVQA-SnapUGC Challenge on short-form video engagement prediction [22] held by the ICCV VQualA 2025 [5, 14, 22, 23, 29, 67].

In summary, the main contributions of this paper are as follows:

- We propose leveraging large multimodal models for end-to-end video engagement prediction using multi-modal inputs, including visual, audio, and textual information.
- We design and evaluate two representative LMMs: Video-LLaMA2, an audio-visual-language model, and Qwen2.5-VL, a visual-language model. Each employs a different regression strategy for engagement prediction.
- We validate our approach on the SnapUGC dataset and achieve competitive performance, highlighting the potential of general-purpose LMMs, especially audio-visual-language models, for real-world engagement understanding tasks.

---

## 2. Related Work

We review related work from two aspects: video quality assessment, a closely related field that focuses on evaluating visual quality, and video engagement prediction.

### 2.1. Video Quality Assessment

Video quality assessment (VQA) [32] aims to automatically evaluate the visual quality of a given video and is a well-established research topic that has been studied for many years. In the literature, visual quality is typically assessed by human viewers and annotated using Mean Opinion Scores (MOS), which represent the average of subjective quality ratings collected from a small group of individuals. In general, constructing such VQA datasets with MOS is referred to as subjective VQA, while developing models to automatically predict quality scores is known as objective VQA.

Early subjective VQA datasets [9, 17, 25, 30, 31, 34, 37, 49] primarily target synthetic distortions introduced by various video processing stages, such as compression, transmission, up/down-sampling, etc. These datasets typically consist of a limited number of pristine source videos along with their artificially distorted counterparts. While valuable for benchmarking classical VQA algorithms, they suffer from low content diversity and limited realism, which hinder their generalizability to UGC videos on social media platforms. To address this limitation and enhance real-world applicability, more recent datasets [12, 13, 35, 38, 58, 59] have shifted their focus toward authentic distortions captured in the wild, including camera shake, focus issues, exposure imbalance, compression artifacts etc. Furthermore, with the rapid rise of generative models, a new line of research [6, 7, 24, 62, 63] has emerged to study distortions introduced by AI-generated content (AIGC) algorithms, which present unique challenges due to their semantic inconsistencies, unnatural textures, and generation-induced artifacts.

Objective VQA algorithms can be broadly categorized into three types: handcrafted feature-based methods, deep-neural network (DNN)-based methods, and multimodal-based methods. Specifically, handcrafted feature-based VQA methods [10, 16, 33, 36, 47, 48] primarily rely on manually designed features that capture fundamental perceptual cues such as brightness, contrast, edge sharpness, and motion artifacts. A common paradigm involves first extracting quality-relevant features and then applying a regression model, such as a support vector regressor (SVR), to predict the quality score. For example, V-BLIINDS [36] leverages natural scene statistics (NSS) across both spatial and temporal domains and uses SVR for quality prediction. TLVQM [16] introduces a comprehensive set of spatiotemporal features, including jitter, blur, and noise, combined with SVR and random forest regressors. Although handcrafted features are interpretable, they often struggle to capture the complex and subtle distortions present in real-world videos, limiting the overall effectiveness and generalizability of these models.

DNN-based VQA methods [18, 20, 26–28, 39–43, 45, 46, 51, 52, 57, 59, 61] leverage deep neural networks, such as convolution neural networks (CNN) and Transformers, to automatically extract quality-aware features. For example, VSFA [20] employs a pre-trained CNN to extract frame-level features and uses a GRU network to model temporal dependencies. Li et al. [18] integrate both IQA and action recognition networks to jointly model spatial and temporal aspects of video quality. SimpleVQA [40] and MinimalisticVQA [42] design a simple architecture that incorporates trainable spatial extractors and pre-trained motion modules. FAST-VQA [51] samples spatiotemporal grid mini-cubes and utilizes a transformer-based attention mechanism for end-to-end modeling. DOVER [52] extends FAST-VQA by adding an additional branch to assess aesthetic quality. Despite these advancements, most existing methods rely solely on the visual modality and overlook critical engagement-related factors such as background music, sound effects, and textual overlays. This unimodal limitation restricts their effectiveness in modeling user engagement in short-form videos, where the interplay between visual, audio, and textual cues is essential.

To overcome this limitation, recent studies [1, 3, 19, 50, 54, 56, 64–66, 68] have explored the use of large multimodal models (LMMs), which exhibit strong capabilities in understanding and reasoning over both visual and textual inputs, to improve VQA performance. Representative multimodal-based VQA methods such as Q-Align [53], LMM-VQA [11], VQA-Scorer [15], and LMM-PVQA [3] align visual encoders with large language models (LLMs) using instruction tuning or alignment-based training objectives. These models leverage natural language queries to interpret low-level visual distortions and show promising performance in zero-shot and open-set quality assessment scenarios. In addition, AGAV-Rater [4] introduces a benchmark for evaluating the perceptual quality of AI-generated audio-visual content. It employs a transformer-based architecture that fuses audio and visual features extracted from pre-trained encoders, followed by a lightweight regression head built on top of a language model to predict quality scores.

### 2.2. Video Engagement Prediction

Several recent works [2, 21, 55, 60] have explored large-scale datasets and models for video engagement estimation under cold-start settings. Wu et al. [55] construct a large-scale dataset of 5.3 million YouTube videos to study video engagement beyond views. They define relative engagement, a duration-normalized watch percentage, and show it is stable over time and correlated with video quality. Using only content and channel features, their model predicts engagement in a cold-start setting with high accuracy, demonstrating the feasibility of pre-upload engagement prediction. Bulathwela et al. [2] propose VLEngagement, a large-scale dataset containing 4,046 scientific video lectures annotated with user engagement signals, including average star ratings, view counts, and normalized median and average watch time. The dataset incorporates a wide range of content-based, Wikipedia-based, and video-specific features. Ensemble models such as random forests and gradient boosting machines are used to predict and rank engagement levels, providing strong baselines for context-agnostic engagement prediction. Zhan et al. [60] introduce a large-scale dataset from Kuaishou with over 1.3 billion user-video interactions, labeled with actual watch time and video duration. To address duration bias in watch-time prediction, they propose the D2Q framework, which splits the data by duration and learns a unified quantile regression model for watch-time estimation. Its enhanced version, Res-D2Q, further incorporates duration as a network input, leading to improved performance in both offline and online evaluations. Li et al. [21] introduce SnapUGC, a large-scale dataset of 90,000 short videos from Snapchat Spotlight, annotated with two engagement metrics — normalized average watch percentage (NAWP) and engagement continuation rate (ECR) — aggregated from over 2,000 real users per video. To predict engagement in a cold-start setting, they propose a multimodal model that integrates visual, audio, and textual features via cross-modal attention, achieving superior performance over traditional VQA-based methods.

---

## 3. Method

In this section, we introduce the proposed LMM-based model for video engagement prediction in cold-start scenarios. An overview of the model is shown in Figure 1. The LMM takes as input multi-modal signals, including visual inputs, background audio, and textual metadata, and regresses them to an engagement score.

> **[Figure 1 description]** A diagram titled "Overview of the proposed ensemble framework for engagement continuation rate prediction." On the left, a sequence of sampled video keyframes (showing a person doing a skateboarding trick, illustrated across several frames connected by "…") feeds into the pipeline, along with a waveform representing the extracted background audio track. Two parallel model branches are shown inside dashed boxes under a "Train" heading:
> - **Top branch — Qwen2.5-VL-7B-Instruct:** Visual encoder → Visual projector → LLM decoder. All three blocks are marked with a "flame" icon (Learning/trainable).
> - **Bottom branch — VideoLLaMA2.1-7B-AV:** Visual encoder (marked with a "snowflake" icon, i.e., Frozen) → Visual projector (Learning) → LLM decoder (Learning); in parallel, an Audio encoder (Learning) → Audio projector (Learning) also feeds into the same LLM decoder.
> Above the diagram, the natural-language prompt template used for training is shown: *"The video frames: <frames tokens><frames tokens> … <frames tokens>, the audio: <audio tokens>: how would you judge the engagement continuation rate of the given content, where engagement continuation rate represents the probability of watch time exceeding 5 seconds. The title of the video is: <title>, and the description of the video is: <description>."*
> On the right, under an "Infer" heading, each branch outputs a predicted engagement score (labeled E1 for Qwen2.5-VL and E2 for VideoLLaMA2), which are then combined in an "Ensemble" box to produce the final score E. A legend at the bottom right explains the flame icon = "Learning" and the snowflake icon = "Frozen."
> The caption reads: "Overview of the proposed ensemble framework for engagement continuation rate prediction. The model integrates two large multimodal branches: Qwen2.5-VL-7B-Instruct and Video-LLaMA2-7B-AV. Each branch takes keyframes and textual metadata as input, while Video-LLaMA2 additionally incorporates audio signals. Visual and audio features are first encoded and projected into the language space, then fused with the textual prompt and processed by the LLM decoder."

### 3.1. Multi-modal Inputs

To capture the diverse factors influencing user engagement for UGC videos, we incorporate three complementary input modalities: visual, textual, and audio. Each modality contributes information to characterize the semantic content, aesthetic appeal, and contextual cues for video engagement.

- **Visual Input.** We extract a set of keyframes from each video using uniform sampling to capture its visual dynamics and content. Specifically, since we focus on the engagement continuation rate, which measures the proportion of users who watch a video for at least five seconds, we extract the first eight keyframes from each video as the visual input. We denote the set of keyframes as **x** = {xᵢ}ᴺᵢ₌₁, where xᵢ represents the i-th keyframe and N = 8.

- **Textual Metadata.** Each video is accompanied by user-provided or platform-generated metadata, including titles and descriptions. These texts offer high-level summaries of the video's topic, category, or style, and often contain keywords indicative of viewer interest. If either field is missing, we replace it with the placeholder token "None" to keep input format consistency. We tokenize and embed these texts using the respective language encoder in each model to integrate language-level priors. The title and description of a video are denoted as T_title and T_description, respectively.

- **Background Audio.** Background audio, such as music, speech, sound effects, and ambient noise, plays a crucial role in influencing viewer engagement. It helps establish the emotional atmosphere, highlight key moments, and deliver narrative cues that enrich the overall viewing experience. Optionally, we incorporate the background audio, denoted as A, as an input to the model.

### 3.2. Model Structures

We explore two representative LMMs for the video engagement prediction task: VideoLLaMA2 [8] and Qwen2.5-VL [1]. In addition, we equip each model with different regression strategies to investigate their impact on LMM-based video engagement prediction.

#### 3.2.1. VideoLLaMA2

VideoLLaMA2 is a large multimodal model designed for audio-visual and spatiotemporal understanding. It is originally designed to take video frames, textual instructions, and audio signals as inputs. Accordingly, we provide VideoLLaMA2 with the visual input **x**, textual metadata T_title and T_description, and background audio A.

The keyframes **x** are first resized to 384 × 384 and then encoded into visual embeddings zᵢ^visual using the vision encoder f_visual:

**z_i^visual = f_visual(x_i), i = 1, …, N.**  (1)

The complete audio track is converted into a spectrogram and encoded into a sequence of audio embeddings z^audio using the audio encoder f_audio:

**z^audio = f_audio(A).**  (2)

The visual and audio tokens are then formatted into a natural language prompt P by inserting modality-specific tokens, along with the textual metadata:

> *"The video frames: `<frames tokens>` ... `<frames tokens>`, the audio: `<audio tokens>`. How would you judge the engagement continuation rate of the given content, where engagement continuation rate represents the probability of watch time exceeding 5 seconds. The title of the video is: `<title>`, and the description of the video is: `<description>`."*

The entire prompt is then tokenized and encoded using the LLM's language encoder f_text, resulting in a sequence of token embeddings z_i^text:

**z^text = f_text(P).**  (3)

In contrast to previous methods that discretize the continuous score into categorical classes [53], we formulate the task as a continuous regression problem. Given the fused multimodal input **Z = [z^visual, z^audio, z^text]**, the LLM decoder produces a sequence of hidden states h₁:T. We compute the mean hidden state ĥ and use it to predict a scalar ECR score ŷ through a lightweight regression head g(·) implemented via a multi-layer perceptron:

**ĥ = (1/T) Σᵢ₌₁ᵀ hᵢ**  (4)

**ŷ = MLP(ĥ)**  (5)

where MLP consists of a dropout layer, a fully connected layer with 2048 neurons, a ReLU activation, and a final fully connected layer that outputs a single neuron representing the predicted ECR score ŷ.

We optimize the model using the MSE loss between predictions and ground-truth labels:

**L_MSE = (1/N) Σᵢ₌₁ᴺ (ŷᵢ − yᵢ)²**  (6)

where ŷᵢ and yᵢ denote the predicted and ground-truth ECR scores for the i-th sample, respectively, and N is the total number of training samples in a batch.

#### 3.2.2. Qwen2.5-VL

Qwen2.5-VL is a general-purpose vision-language model capable of processing both visual and textual modalities. In our setting, it takes the same visual input **x** and textual metadata T_title, T_description as the VideoLLaMA2 branch, excluding the audio modality. For memory efficiency, the visual input is resized to a maximum spatial resolution of 768 × 28 × 28 before being encoded.

The keyframes **x** are first passed through the vision encoder f_visual to extract a sequence of visual embeddings zᵢ^visual via Equation (1). The multimodal prompt embeds the visual tokens into a natural language template P and appends the title and description as plain text:

> *"The video frames: `<frames tokens>` ... `<frames tokens>`. How would you judge the engagement continuation rate of the given content, where engagement continuation rate represents the probability of watch time exceeding 5 seconds. The title of the video is: `<title>`, and the description of the video is: `<description>`."*

The entire prompt P is tokenized and processed by the autoregressive transformer decoder of Qwen2.5-VL. Unlike Video-LLaMA2, which employs a regression head to predict a scalar value, Qwen2.5-VL generates the ECR score directly in the form of next-token generation. Let the ground-truth score token sequence be denoted as Y = y₁, …, y_T, where each y_t is a token corresponding to the characters in the numerical score. The model is trained via standard cross-entropy loss:

**L_CE = − Σₜ₌₁ᵀ log P(yₜ | y_{<t}, P)**  (7)

This formulation enables Qwen2.5-VL to model the ECR prediction task as a sequence generation problem, leveraging its strong language modeling capabilities to infer engagement scores in a token-wise manner.

---

## 4. Experiments

### 4.1. Implementation Details

We adopt VideoLLaMA2.1-7B-AV and Qwen2.5-VL-7B-Instruct as the backbone weights for the Video-LLaMA2 and Qwen2.5-VL models, respectively. For VideoLLaMA2, we freeze the vision encoder and fine-tune the remaining components. Training is conducted on two A800 GPUs with a batch size of 12 for one epoch, using the AdamW optimizer with a learning rate of 5 × 10⁻⁵. In contrast, for Qwen2.5-VL-7B, we perform full-parameter fine-tuning, updating both the vision and language components. This training is performed on eight A800 GPUs with a batch size of 16 for one epoch. The AdamW optimizer is used with separate learning rates: 2 × 10⁻⁶ for the vision encoder and 1 × 10⁻⁵ for all other components.

### 4.2. Validation Dataset

We conduct experiments on the SnapUGC dataset [21], which comprises short-form videos ranging from 5 to 60 seconds in duration. Each video is accompanied by user-provided metadata, including a title and description. The dataset is divided into three splits: 106,192 videos for training, 6,000 for validation, and 8,459 for testing. The provided ground-truth metric for evaluating video engagement is the Engagement Continuation Rate (ECR), which reflects the likelihood that a viewer watches a video for more than five seconds.

### 4.3. Evaluation Metrics

The performance of the video engagement prediction model is evaluated by comparing its predicted ECR scores against the ground-truth values using two correlation-based metrics. The Spearman Rank-Order Correlation Coefficient (SROCC) assesses the model's ability to preserve the relative ranking of videos in terms of engagement, while the Pearson Linear Correlation Coefficient (PLCC) measures the linear agreement between predicted and actual ECR scores. The final performance score is computed as a weighted combination of the two metrics:

**Final Score = 0.6 × SROCC + 0.4 × PLCC**

This composite metric provides a balanced evaluation of both ranking consistency and prediction accuracy for engagement estimation.

### 4.4. Compared Methods

We compare our methods with two representative baselines: a video quality assessment method, MinimalisticVQA [42], and a video engagement prediction method, Li24 [21]. MinimalisticVQA performs end-to-end training of a spatial quality analyzer along with a pre-trained temporal quality analyzer to assess visual quality. Li24 is a two-stage video engagement prediction framework that first extracts a diverse set of multimodal features, including semantic content, distortion-aware features, captioning features, sound classification features, etc., and then employs an MLP for engagement score regression. For fair comparison, both baseline methods are re-trained on the SnapUGC dataset [21].

### 4.5. Performance Comparison

**Table 1. Performance comparison of different methods on the SnapUGC test set.**

| Model | SROCC | PLCC | Final Score |
|---|---|---|---|
| MinimalisticVQA [42] | 0.587 | 0.582 | 0.585 |
| Li24 [21] | 0.657 | 0.665 | 0.660 |
| Qwen2.5-VL [1] | 0.665 | 0.662 | 0.664 |
| VideoLLaMA2 [8] | **0.691** | **0.701** | **0.695** |

Table 1 presents the performance of our models and the baseline methods on the SnapUGC test set. As shown in Table 1, MinimalisticVQA performs poorly on SnapUGC, suggesting that pure VQA models struggle to capture video engagement. In contrast, Qwen2.5-VL slightly outperforms Li24, a method that leverages rich engagement-related features, demonstrating that LMMs can automatically learn comparable engagement representations without relying on predefined features. Furthermore, VideoLLaMA2 significantly outperforms Qwen2.5-VL, despite the latter being a more recent LMM with strong general visual understanding capabilities. We attribute this improvement to the inclusion of background audio in VideoLLaMA2, highlighting the importance of audio cues in modeling viewer engagement.

### 4.6. Ablation Studies

We conduct three ablation studies to investigate the impact of (1) the number of input video frames, (2) the amount of training data, and (3) the choice of regression strategy on model performance.

**Number of Video Frames.** To evaluate the effect of input frame count, we perform an ablation study on the number of keyframes used in VideoLLaMA2.

**Table 2. Performance comparison of VideoLLaMA2 with different numbers of input frames on the SnapUGC test set.**

| Model | # Frames | SROCC | PLCC | Final Score |
|---|---|---|---|---|
| VideoLLaMA2 | 5 | 0.686 | 0.695 | 0.690 |
| VideoLLaMA2 | 8 | 0.691 | 0.701 | 0.695 |

As shown in Table 2, increasing the number of keyframes consistently improves performance across all evaluation metrics. This suggests that incorporating a richer sequence of visual information enables the model to better capture temporal patterns and viewer engagement cues in UGC videos. The findings underscore the importance of frame sampling density in enhancing engagement prediction accuracy.

**Amount of Training Data.** We analyze the impact of training data volume by comparing the performance of VideoLLaMA2 trained with 60% and 100% of the available data.

**Table 3. Performance comparison of VideoLLaMA2 variants on the SnapUGC test set under different proportions of training data.**

| Model | Training Proportion | SROCC | PLCC | Final Score |
|---|---|---|---|---|
| VideoLLaMA2 | 60% | 0.687 | 0.696 | 0.691 |
| VideoLLaMA2 | 100% | 0.691 | 0.701 | 0.695 |

As shown in Table 3, using the full training set results in consistently better performance across all metrics. This demonstrates that larger-scale supervision provides richer learning signals, allowing the model to better generalize engagement patterns. The results highlight the importance of data scale in training LMMs for video engagement prediction.

**Regression Strategy.** We adopt different regression strategies for VideoLLaMA2 and Qwen2.5-VL. Specifically, VideoLLaMA2 employs a feature-based regression approach, where a two-layer MLP is used to map hidden features to quality scores, optimized with mean squared error (MSE) loss. In contrast, Qwen2.5-VL utilizes a token-based regression approach, where the model directly generates quality scores as output tokens and is trained using cross-entropy loss. To evaluate the effectiveness of these two strategies, we apply both regression methods to Qwen2.5-VL and report the experimental results in Table 4.

**Table 4. Performance comparison of Qwen2.5-VL with different regression methods on the SnapUGC test set.** "Feature-based" refers to applying a two-layer MLP regressor on the hidden representations to predict engagement scores, optimized with a mean squared error loss. "Token-based" denotes directly generating the quality score as output tokens from the LMM, with training guided by a cross-entropy loss.

| Model | Regression | SROCC | PLCC | Final Score |
|---|---|---|---|---|
| Qwen2.5-VL | Token-based | 0.665 | 0.662 | 0.664 |
| Qwen2.5-VL | Feature-based | **0.674** | **0.679** | **0.676** |

As shown in Table 4, feature-based regression consistently outperforms token-based regression, suggesting that regressing the hidden features via an MLP is a more effective regression method for video engagement prediction. This advantage stems from the ability of feature-based regression to exploit continuous latent representations and optimize a smooth regression objective, which is more effective for fine-grained score prediction than the discrete and often noisy supervision provided by token-level cross-entropy loss.

### 4.7. Performance on the EVQA Challenge

**Table 5. Result of VQualA 2025 EVQA-SnapUGC Challenge.**

| Team name | Final Score | SROCC | PLCC |
|---|---|---|---|
| **ECNU-SJTU VQA (ours)** | **0.710** | **0.707** | **0.714** |
| IMCL-DAMO | 0.698 | 0.696 | 0.702 |
| HKUST-Cardiff-MI-BAAI | 0.680 | 0.677 | 0.684 |
| MCCE | 0.667 | 0.666 | 0.668 |
| EasyVQA | 0.667 | 0.664 | 0.671 |
| Rochester | 0.449 | 0.405 | 0.515 |
| brucelyu | 0.441 | 0.439 | 0.444 |

Table 5 summarizes the results of the ICCV 2025 VQualA EVQA-SnapUGC: Engagement Prediction for Short Videos Challenge. Our method, which ensembles four models, including three VideoLLaMA2 variants (from Table 2 and Table 3) and one Qwen2.5-VL model (from Table 1) achieves the highest final score of 0.714 and ranks first in the competition. This result demonstrates the effectiveness of our ensemble strategy and highlights the strong performance of our models in video engagement prediction.

---

## 5. Conclusion

In this work, we explore the effectiveness of large multimodal models for video engagement prediction in user-generated content. We evaluate two representative LMMs, VideoLLaMA2, which incorporates audio, visual, and textual modalities, and Qwen2.5-VL, which relies on visual and textual inputs. Experimental results on the SnapUGC dataset demonstrate that both models achieve competitive performance compared to state-of-the-art baselines, validating the potential of LMMs in modeling complex engagement patterns. Furthermore, the superior performance of VideoLLaMA2 over Qwen2.5-VL highlights the critical role of audio features in improving engagement prediction accuracy. By ensembling both models, our approach achieves first place in the ICCV VQualA 2025 EVQA-SnapUGC Challenge. We believe our findings offer valuable insights into the design of multimodal systems for real-world video engagement and user interaction modeling.

## 6. Acknowledgement

This work was supported in part by the National Natural Science Foundation of China under Grants 62301316 and 62371283.

---

## References

[1] Shuai Bai, Keqin Chen, Xuejing Liu, Jialin Wang, Wenbin Ge, Sibo Song, Kai Dang, Peng Wang, Shijie Wang, Jun Tang, et al. Qwen2.5-vl technical report. arXiv preprint arXiv:2502.13923, 2025. 2, 3, 4, 6

[2] Sahan Bulathwela, Maria Perez-Ortiz, Emine Yilmaz, and John Shawe-Taylor. Vlengagement: A dataset of scientific video lectures for evaluating population-based engagement. arXiv preprint arXiv:2011.02273, 2020. 1, 3

[3] Linhan Cao, Wei Sun, Kaiwei Zhang, Yicong Peng, Guangtao Zhai, and Xiongkuo Min. Breaking annotation barriers: Generalized video quality assessment via ranking-based self-supervision. arXiv preprint arXiv:2505.03631, 2025. 3

[4] Yuqin Cao, Xiongkuo Min, Yixuan Gao, Wei Sun, and Guangtao Zhai. Agav-rater: Adapting large multimodal model for ai-generated audio-visual quality assessment. arXiv preprint arXiv:2501.18314, 2025. 1, 3

[5] Ying Chen, Huasheng Wang, Pengxiang Xiao, Yukang Ding, Enpeng Liu, Chris Wei Zhou, and et al. Vquala 2025 challenge on genai-bench aigc video quality assessment: Methods and results. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–11, 2025. 2

[6] Zijian Chen, Wei Sun, Yuan Tian, Jun Jia, Zicheng Zhang, Wang Jiarui, Ru Huang, Xiongkuo Min, Guangtao Zhai, and Wenjun Zhang. Gaia: Rethinking action quality assessment for ai-generated videos. *Advances in Neural Information Processing Systems*, 37:40111–40144, 2024. 2

[7] Zijian Chen, Wei Sun, Haoning Wu, Zicheng Zhang, Jun Jia, Ru Huang, Xiongkuo Min, Guangtao Zhai, and Wenjun Zhang. Study of subjective and objective naturalness assessment of ai-generated images. *IEEE Transactions on Circuits and Systems for Video Technology*, 2024. 2

[8] Zesen Cheng, Sicong Leng, Hang Zhang, Yifei Xin, Xin Li, Guanzheng Chen, Yongxin Zhu, Wenqi Zhang, Ziyang Luo, Deli Zhao, et al. Videollama 2: Advancing spatial-temporal modeling and audio understanding in video-llms. arXiv preprint arXiv:2406.07476, 2024. 2, 4, 6

[9] Francesca De Simone, Marco Tagliasacchi, Matteo Naccari, Stefano Tubaro, and Touradj Ebrahimi. A h.264/avc video database for the evaluation of quality metrics. In *2010 IEEE International Conference on Acoustics, Speech and Signal Processing*, pages 2430–2433. IEEE, 2010. 2

[10] Joshua Peter Ebenezer, Zaixi Shang, Yongjun Wu, Hai Wei, Sriram Sethuraman, and Alan C Bovik. Chipqa: No-reference video quality prediction via space-time chips. *IEEE Transactions on Image Processing*, 30:8059–8074, 2021. 3

[11] Qihang Ge, Wei Sun, Yu Zhang, Yunhao Li, Zhongpeng Ji, Fengyu Sun, Shangling Jui, Xiongkuo Min, and Guangtao Zhai. Lmm-vqa: Advancing video quality assessment with large multimodal models. arXiv preprint arXiv:2408.14008, 2024. 3

[12] Deepti Ghadiyaram, Janice Pan, Alan C Bovik, Anush Krishna Moorthy, Prasanjit Panda, and Kai-Chieh Yang. In-capture mobile video distortions: A study of subjective behavior and objective algorithms. *IEEE Transactions on Circuits and Systems for Video Technology*, 28(9):2061–2077, 2017. 2

[13] Vlad Hosu, Franz Hahn, Mohsen Jenadeleh, Hanhe Lin, Hui Men, Tamas Szirányi, Shujun Li, and Dietmar Saupe. The konstanz natural video database (konvid-1k). In *2017 Ninth international conference on quality of multimedia experience (QoMEX)*, pages 1–6. IEEE, 2017. 2

[14] Fan Huang, Xiongkuo Min, Zhichao Ma, Xiaohong Liu, Chris Wei Zhou, Guangtao Zhai, and et al. Vquala 2025 document image quality assessment challenge. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–8, 2025. 2

[15] Ziheng Jia, Zicheng Zhang, Jiaying Qian, Haoning Wu, Wei Sun, Chunyi Li, Xiaohong Liu, Weisi Lin, Guangtao Zhai, and Xiongkuo Min. Vqa2: Visual question answering for video quality assessment. arXiv preprint arXiv:2411.03795, 2024. 3

[16] Jari Korhonen. Two-level approach for no-reference consumer video quality assessment. *IEEE Transactions on Image Processing*, 28(12):5923–5938, 2019. 3

[17] Dae Yeol Lee, Somdyuti Paul, Christos G Bampis, Hyunsuk Ko, Jongho Kim, Se Yoon Jeong, Blake Homan, and Alan C Bovik. A subjective and objective study of space-time subsampled video quality. *IEEE Transactions on Image Processing*, 31:934–948, 2021. 2

[18] Bowen Li, Weixia Zhang, Meng Tian, Guangtao Zhai, and Xianpei Wang. Blindly assess quality of in-the-wild videos via quality-aware pre-training and motion perception. *IEEE Transactions on Circuits and Systems for Video Technology*, 32(9):5944–5958, 2022. 3

[19] Bo Li, Yuanhan Zhang, Dong Guo, Renrui Zhang, Feng Li, Hao Zhang, Kaichen Zhang, Peiyuan Zhang, Yanwei Li, Ziwei Liu, et al. Llava-onevision: Easy visual task transfer. arXiv preprint arXiv:2408.03326, 2024. 3

[20] Dingquan Li, Tingting Jiang, and Ming Jiang. Quality assessment of in-the-wild videos. In *Proceedings of the 27th ACM international Conference on Multimedia*, pages 2351–2359, 2019. 3

[21] Dasong Li, Wenjie Li, Baili Lu, Hongsheng Li, Sizhuo Ma, Gurunandan Krishnan, and Jian Wang. Delving deep into engagement prediction of short videos. In *European Conference on Computer Vision*, pages 289–306, 2024. 1, 2, 3, 5, 6

[22] Dasong Li, Sizhuo Ma, Hang Hua, Wenjie Li, Jian Wang, Chris Wei Zhou, Fengbin Guan, Xin Li, Zihao Yu, Yiting Lu, Ru-Ling Liao, Yan Ye, Zhibo Chen, Wei Sun, Linhan Cao, Yuqin Cao, Weixia Zhang, Wen Wen, Kaiwei Zhang, Zijian Chen, Fangfang Lu, Xiongkuo Min, Guangtao Zhai, Erjia Xiao, Lingfeng Zhang, Zhenjie Su, Hao Cheng, Yu Liu, Renjing Xu, Long Chen, Xiaoshuai Hao, Zhenpeng Zeng, Jianqin Wu, Xuxu Wang, Qian Yu, Bo Hu, Weiwei Wang, Pinxin Liu, Yunlong Tong, Luchuan Song, Jinxi He, Jiaru Wu, and Hanjia Lyu. Vquala 2025 challenge on engagement prediction for short videos: Methods and results. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–13, 2025. 2

[23] Yixiao Li, Xin Li, Chris Wei Zhou, Shuo Xing, Hadi Amirpour, Xiaoshuai Hao, Guanghui Yue, Baoquan Zhao, Weide Liu, Xiaoyuan Yang, Zhengzhong Tu, and et al. Vquala 2025 challenge on image super-resolution generated content quality assessment: Methods and results. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–10, 2025. 2

[24] Yunhao Li, Sijing Wu, Wei Sun, Zhichao Zhang, Yucheng Zhu, Zicheng Zhang, Huiyu Duan, Xiongkuo Min, and Guangtao Zhai. Aghi-qa: A subjective-aligned dataset and metric for ai-generated human images. arXiv preprint arXiv:2504.21308, 2025. 2

[25] Zhuoran Li, Zhengfang Duanmu, Wentao Liu, and Zhou Wang. Avc, hevc, vp9, avs2 or av1?—a comparative study of state-of-the-art video encoders on 4k videos. In *Image Analysis and Recognition: 16th International Conference, ICIAR 2019*, Waterloo, ON, Canada, August 27–29, 2019, Proceedings, Part I 16, pages 162–173. Springer, 2019. 2

[26] Hongbo Liu, Mingda Wu, Kun Yuan, Ming Sun, Yansong Tang, Chuanchuan Zheng, Xing Wen, and Xiu Li. Ada-dqa: Adaptive diverse quality-aware feature acquisition for video quality assessment. In *Proceedings of the 31st ACM International Conference on Multimedia*, pages 6695–6704, 2023. 3

[27] Wentao Liu, Zhengfang Duanmu, and Zhou Wang. End-to-end blind quality assessment of compressed videos using deep neural networks. In *ACM Multimedia*, pages 546–554, 2018.

[28] Wei Lu, Wei Sun, Zicheng Zhang, Danyang Tu, Xiongkuo Min, and Guangtao Zhai. Bh-vqa: blind high frame rate video quality assessment. In *2023 IEEE International Conference on Multimedia and Expo (ICME)*, pages 2501–2506. IEEE, 2023. 3

[29] Sizhuo Ma, Wei-Ting Chen, Qiang Gao, Jian Wang, Chris Wei Zhou, Wei Sun, Weixia Zhang, Linhan Cao, Jun Jia, Xiangyang Zhu, Dandan Zhu, Xiongkuo Min, Guangtao Zhai, Baoying Chen, Xiongwei Xiao, Jishen Zeng, Wei Wu, Tiexuan Lou, Yuchen Tan, Chunyi Song, Zhiwei Xu, MohammadAli Hamidi, Hadi Amirpour, Mingyin Bai, Jiawang Du, Zhenyu Jiang, Zilong Lu, Ziguan Cui, Zongliang Gan, Xinpeng Li, Shiqi Jiang, Chenhui Li, Changbo Wang, Weijun Yuan, Zhan Li, Yihang Chen, Yifan Deng, Ruting Deng, Zhanglu Chen, Boyang Yao, Shuling Zheng, Feng Zhang, Zhiheng Fu, Abhishek Joshi, Aman Agarwal, Rakhil Immidisetti, Ajay Narasimha Mopidevi, Vishwajeet Shukla, Hao Yang, Ruikun Zhang, Liyuan Pan, Kaixin Deng, Hang Ouyang, Fan Yang, Zhizun Luo, Zhuohang Shi, Songning Lai, Weilin Ruan, and Yutao Yue. Vquala 2025 challenge on face image quality assessment: Methods and results. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–10, 2025. 2

[30] Alex Mackin, Fan Zhang, and David R Bull. A study of subjective video quality at various frame rates. In *2015 IEEE International Conference on Image Processing (ICIP)*, pages 3407–3411. IEEE, 2015. 2

[31] Pavan C Madhusudana, Xiangxu Yu, Neil Birkbeck, Yilin Wang, Balu Adsumilli, and Alan C Bovik. Subjective and objective quality assessment of high frame rate videos. *IEEE Access*, 9:108069–108082, 2021. 2

[32] Xiongkuo Min, Huiyu Duan, Wei Sun, Yucheng Zhu, and Guangtao Zhai. Perceptual video quality assessment: A survey. *Science China Information Sciences*, 67(11):211301, 2024. 1, 2

[33] Anish Mittal, Michele A Saad, and Alan C Bovik. A completely blind video integrity oracle. *IEEE Transactions on Image Processing*, 25(1):289–300, 2015. 3

[34] Rasoul Mohammadi Nasiri, Jiheng Wang, Abdul Rehman, Shiqi Wang, and Zhou Wang. Perceptual quality assessment of high frame rate video. In *2015 IEEE 17th International Workshop on Multimedia Signal Processing (MMSP)*, pages 1–6. IEEE, 2015. 2

[35] Mikko Nuutinen, Toni Virtanen, Mikko Vaahteranoksa, Tero Vuori, Pirkko Oittinen, and Jukka Hakkinen. Cvd2014—a database for evaluating no-reference video quality assessment algorithms. *IEEE Transactions on Image Processing*, 25(7):3073–3086, 2016. 2

[36] Michele A Saad, Alan C Bovik, and Christophe Charrier. Blind prediction of natural video quality. *IEEE Transactions on Image Processing*, 23(3):1352–1365, 2014. 3

[37] Kalpana Seshadrinathan, Rajiv Soundararajan, Alan Conrad Bovik, and Lawrence K Cormack. Study of subjective and objective quality assessment of video. *IEEE transactions on Image Processing*, 19(6):1427–1441, 2010. 2

[38] Zeina Sinno and Alan Conrad Bovik. Large-scale study of perceptual video quality. *IEEE Transactions on Image Processing*, 28(2):612–627, 2018. 2

[39] Wei Sun, Tao Wang, Xiongkuo Min, Fuwang Yi, and Guangtao Zhai. Deep learning based full-reference and no-reference quality assessment models for compressed ugc videos. In *2021 IEEE International Conference on Multimedia & Expo Workshops (ICMEW)*, pages 1–6. IEEE, 2021. 3

[40] Wei Sun, Xiongkuo Min, Wei Lu, and Guangtao Zhai. A deep learning based no-reference quality assessment model for ugc videos. In *Proceedings of the 30th ACM International Conference on Multimedia*, pages 856–865, 2022. 3

[41] Wei Sun, Xiongkuo Min, Danyang Tu, Siwei Ma, and Guangtao Zhai. Blind quality assessment for in-the-wild images via hierarchical feature fusion and iterative mixed database training. *IEEE Journal of Selected Topics in Signal Processing*, 17(6):1178–1192, 2023.

[42] Wei Sun, Wen Wen, Xiongkuo Min, Long Lan, Guangtao Zhai, and Kede Ma. Analysis of video quality datasets via design of minimalistic video quality models. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 2024. 3, 6

[43] Wei Sun, Haoning Wu, Zicheng Zhang, Jun Jia, Zhichao Zhang, Linhan Cao, Qiubo Chen, Xiongkuo Min, Weisi Lin, and Guangtao Zhai. Enhancing blind video quality assessment with rich quality-aware features. arXiv preprint arXiv:2405.08745, 2024. 3

[44] Wei Sun, Weixia Zhang, Yuqin Cao, Linhan Cao, Jun Jia, Zijian Chen, Zicheng Zhang, Xiongkuo Min, and Guangtao Zhai. Assessing uhd image quality from aesthetics, distortions, and saliency. In *European Conference on Computer Vision*, pages 109–126. Springer, 2024. 1

[45] Wei Sun, Linhan Cao, Kang Fu, Dandan Zhu, Jun Jia, Menghan Hu, Xiongkuo Min, and Guangtao Zhai. Compressedvqa-hdr: Generalized full-reference and no-reference quality assessment models for compressed high dynamic range videos. arXiv preprint arXiv:2506.22790, 2025. 3

[46] Wei Sun, Kang Fu, Linhan Cao, Dandan Zhu, Kaiwei Zhang, Yucheng Zhu, Zicheng Zhang, Menghan Hu, Xiongkuo Min, and Guangtao Zhai. An empirical study for efficient video quality assessment. In *Proceedings of the Computer Vision and Pattern Recognition Conference*, pages 1403–1413, 2025. 3

[47] Zhengzhong Tu, Yilin Wang, Neil Birkbeck, Balu Adsumilli, and Alan C Bovik. Ugc-vqa: Benchmarking blind video quality assessment for user generated content. *IEEE Transactions on Image Processing*, 30:4449–4464, 2021. 3

[48] Zhengzhong Tu, Xiangxu Yu, Yilin Wang, Neil Birkbeck, Balu Adsumilli, and Alan C Bovik. Rapique: Rapid and accurate video quality prediction of user generated content. *IEEE Open Journal of Signal Processing*, 2:425–440, 2021. 3

[49] Phong V Vu and Damon M Chandler. Vis3: An algorithm for video quality assessment via analysis of spatial and spatiotemporal slices. *Journal of Electronic Imaging*, 23(1):013016–013016, 2014. 2

[50] Puyi Wang, Wei Sun, Zicheng Zhang, Jun Jia, Yanwei Jiang, Zhichao Zhang, Xiongkuo Min, and Guangtao Zhai. Large multi-modality model assisted ai-generated image quality assessment. In *Proceedings of the 32nd ACM International Conference on Multimedia*, pages 7803–7812, 2024. 3

[51] Haoning Wu, Chaofeng Chen, Jingwen Hou, Liang Liao, Annan Wang, Wenxiu Sun, Qiong Yan, and Weisi Lin. Fast-vqa: Efficient end-to-end video quality assessment with fragment sampling. In *European Conference on Computer Vision*, pages 538–554. Springer, 2022. 3

[52] Haoning Wu, Erli Zhang, Liang Liao, Chaofeng Chen, Jingwen Hou, Annan Wang, Wenxiu Sun, Qiong Yan, and Weisi Lin. Exploring video quality assessment on user generated contents from aesthetic and technical perspectives. In *Proceedings of the IEEE/CVF International Conference on Computer Vision*, pages 20144–20154, 2023. 3

[53] Haoning Wu, Zicheng Zhang, Weixia Zhang, Chaofeng Chen, Liang Liao, Chunyi Li, Yixuan Gao, Annan Wang, Erli Zhang, Wenxiu Sun, et al. Q-align: Teaching lmms for visual scoring via discrete text-defined levels. arXiv preprint arXiv:2312.17090, 2023. 3, 5

[54] Haoning Wu, Zicheng Zhang, Erli Zhang, Chaofeng Chen, Liang Liao, Annan Wang, Kaixin Xu, Chunyi Li, Jingwen Hou, Guangtao Zhai, et al. Q-instruct: Improving low-level visual abilities for multi-modality foundation models. In *Proceedings of the IEEE/CVF conference on computer vision and pattern recognition*, pages 25490–25500, 2024. 3

[55] Siqi Wu, Marian-Andrei Rizoiu, and Lexing Xie. Beyond views: Measuring and predicting engagement in online videos. In *Proceedings of the International AAAI Conference on Web and Social Media*, 2018. 1, 3

[56] Sijing Wu, Yunhao Li, Ziwen Xu, Yixuan Gao, Huiyu Duan, Wei Sun, and Guangtao Zhai. Fvq: A large-scale dataset and a lmm-based method for face video quality assessment. arXiv preprint arXiv:2504.09255, 2025. 3

[57] Fuwang Yi, Mianyi Chen, Wei Sun, Xiongkuo Min, Yuan Tian, and Guangtao Zhai. Attention based network for no-reference ugc video quality assessment. In *2021 IEEE international conference on image processing (ICIP)*, pages 1414–1418. IEEE, 2021. 3

[58] Joong Gon Yim, Yilin Wang, Neil Birkbeck, and Balu Adsumilli. Subjective quality assessment for youtube ugc dataset. In *2020 IEEE International Conference on Image Processing (ICIP)*, pages 131–135. IEEE, 2020. 2

[59] Zhenqiang Ying, Maniratnam Mandal, Deepti Ghadiyaram, and Alan Bovik. Patch-vq: 'patching up' the video quality problem. In *Proceedings of the IEEE/CVF conference on computer vision and pattern recognition*, pages 14019–14029, 2021. 2, 3

[60] Ruohan Zhan, Changhua Pei, Qiang Su, Jianfeng Wen, Xueliang Wang, Guanyu Mu, Dong Zheng, Peng Jiang, and Kun Gai. Deconfounding duration bias in watch-time prediction for video recommendation. In *Proceedings of the 28th ACM SIGKDD conference on knowledge discovery and data mining*, pages 4472–4481, 2022. 1, 3

[61] Zicheng Zhang, Wei Wu, Wei Sun, Danyang Tu, Wei Lu, Xiongkuo Min, Ying Chen, and Guangtao Zhai. Md-vqa: Multi-dimensional quality assessment for ugc live videos. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition*, pages 1746–1755, 2023. 3

[62] Zhichao Zhang, Wei Sun, Xinyue Li, Jun Jia, Xiongkuo Min, Zicheng Zhang, Chunyi Li, Zijian Chen, Puyi Wang, Fengyu Sun, et al. Benchmarking multi-dimensional aigc video quality assessment: A dataset and unified model. arXiv preprint arXiv:2407.21408, 2024. 2

[63] Zhichao Zhang, Wei Sun, Xinyue Li, Yunhao Li, Qihang Ge, Jun Jia, Zicheng Zhang, Zhongpeng Ji, Fengyu Sun, Shangling Jui, et al. Human-activity agv quality assessment: A benchmark dataset and an objective evaluation metric. arXiv preprint arXiv:2411.16619, 2024. 2

[64] Zicheng Zhang, Haoning Wu, Yingjie Zhou, Chunyi Li, Wei Sun, Chaofeng Chen, Xiongkuo Min, Xiaohong Liu, Weisi Lin, and Guangtao Zhai. Lmm-pcqa: Assisting point cloud quality assessment with lmm. In *Proceedings of the 32nd ACM International Conference on Multimedia*, pages 7783–7792, 2024. 3

[65] Zicheng Zhang, Tengchuan Kou, Shushi Wang, Chunyi Li, Wei Sun, Wei Wang, Xiaoyu Li, Zongyu Wang, Xuezhi Cao, Xiongkuo Min, et al. Q-eval-100k: Evaluating visual quality and alignment level for text-to-vision content. In *Proceedings of the Computer Vision and Pattern Recognition Conference*, pages 10621–10631, 2025.

[66] Zhichao Zhang, Xinyue Li, Wei Sun, Zicheng Zhang, Yunhao Li, Xiaohong Liu, and Guangtao Zhai. Leveraging multimodal large language models for joint discrete and continuous evaluation in text-to-image alignment. In *Proceedings of the Computer Vision and Pattern Recognition Conference*, pages 977–986, 2025. 3

[67] Hanwei Zhu, Haoning Wu, Zicheng Zhang, Lingyu Zhu, Yixuan Li, Peilin Chen, Shiqi Wang, Chris Wei Zhou, Linhan Cao, Wei Sun, Xiangyang Zhu, Weixia Zhang, Yucheng Zhu, Jing Liu, Dandan Zhu, Guantao Zhai, Xiongkuo Min, Zhichao Zhang, Xinyue Li, Shubo Xu, Anh Dao, Yifan Li, Hongyuan Yu, Jiaojiao Yi, Yiding Tian, Yupeng Wu, Feiran Sun, Jiao Lijuan, and Song Jiang. Vquala 2025 challenge on visual quality comparison for large multimodal models: Methods and results. In *Proceedings of the IEEE/CVF Conference on Computer Vision (ICCV) Workshops*, pages 1–11, 2025. 2

[68] Jinguo Zhu, Weiyun Wang, Zhe Chen, Zhaoyang Liu, Shenglong Ye, Lixin Gu, Hao Tian, Yuchen Duan, Weijie Su, Jie Shao, et al. Internvl3: Exploring advanced training and test-time recipes for open-source multimodal models. arXiv preprint arXiv:2504.10479, 2025. 3