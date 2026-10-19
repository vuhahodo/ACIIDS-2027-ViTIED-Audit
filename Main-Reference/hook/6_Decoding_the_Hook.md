---
title: 6_Decoding_the_Hook
type: note
permalink: rivf-engagement-benchmark/main-reference/hook/6-decoding-the-hook
---

# Decoding the Hook: A Multimodal LLM Framework for Analyzing the Hooking Period of Video Ads

**Kunpeng Zhang** — kpzhang@umd.edu — University of Maryland, College Park, College Park, Maryland, USA

**Poppy Zhang** — poppyzhang@meta.com — Meta Platforms, Inc., New York, USA

**Shawndra Hill** — shawndrahill@meta.com — Meta Platforms, Inc., New York, USA

**Amel Awadelkarim** — ameloa@meta.com — Meta Platforms, Inc., California, USA

*Conference, 2026, USA — © 2026 Copyright held by the owner/author(s). Publication rights licensed to ACM. ACM ISBN 978-1-4503-XXXX-X/2018/06 — https://doi.org/XXXXXXX.XXXXXXX*

arXiv:2602.22299v1 [cs.MM] 25 Feb 2026

---

## Abstract

Video-based advertisements have become an important medium for brands to engage consumers, with social media platforms leveraging extensive user data to optimize ad delivery and enhance engagement. An under-explored aspect of video ad effectiveness is the initial "hooking period" — the first three seconds that capture viewer attention and influence subsequent engagement metrics. Analyzing the factors that drive performance during this brief time frame is challenging due to the multimodal nature of video content, which integrates visual, auditory, and textual elements. Traditional analysis methods often fall short in capturing the nuanced interplay of these components, necessitating advanced frameworks for comprehensive evaluation.

This study introduces a framework that employs transformer-based multimodal large language models (MLLMs) to dissect the hooking period of video advertisements. It tests two different frame sampling strategies — uniform random sampling and key frame selection — to ensure a balanced and representative acoustic feature extraction, capturing the full spectrum of design elements. The hooking video is processed by state-of-the-art MLLMs to generate descriptive analyses of the ad's initial impact, which are then distilled into coherent topics using BERTopic for high-level abstraction. Additionally, the framework integrates additional features such as audio attributes and aggregated ad targeting information, enriching the feature set for subsequent analysis.

Empirical validation on large-scale real-world data from social media platforms demonstrates the efficacy of our framework, revealing correlations between hooking period features and the key performance metrics like conversion per investment. Our results highlight the practical applicability and predictive power of the proposed approach, offering valuable insights for optimizing video ad strategies. This study advances the state-of-the-art in video ad analysis by providing a comprehensive and scalable methodology for understanding and enhancing the initial moments of video advertisements.

**Keywords:** Video ads, Multimodal LLM, Hooking period, Conversion, Feature extraction

---

## 1 Introduction

In the rapidly evolving digital landscape, video-based advertisements have emerged as a pivotal medium for brands to engage consumers. Social media platforms have capitalized on this trend, leveraging vast amounts of user data to optimize ad delivery and enhance user engagement [31]. Understanding the elements that contribute to the effectiveness of video ads is paramount for both advertisers and platform providers. Specifically, the initial moments of an advertisement—the so-called "hooking period" comprising the first three seconds—are important in capturing viewer attention and influencing subsequent engagement metrics. Despite the significance of this brief yet impactful timeframe, comprehensively analyzing the factors that drive ad performance during the hooking period remains a formidable challenge.

Video advertisements are a cornerstone of digital marketing strategies, offering dynamic and immersive experiences that static ads cannot match [19]. The ability to convey compelling narratives, evoke emotional responses, and showcase products or services within a limited timeframe makes video ads exceptionally effective [18]. For social media platforms, which facilitate a considerable amount of ad impressions daily, optimizing ad performance directly correlates with user satisfaction and platform growth [24]. The hooking period is particularly influential, as it determines whether a viewer continues watching the ad or scrolls past it. A well-crafted hooking period can significantly enhance metrics such as impressions, conversion per investment (CPI, investment referring to advertisement budget), and user engagement rates, thereby delivering substantial returns on advertising investments [29].

However, the complexity of video content, which encompasses visual elements, audio cues, and temporal dynamics, poses significant challenges for analysis. Traditional methods often rely on manual annotation or simplistic feature extraction techniques that fail to capture the nuanced interplay of multimodal elements within the hooking period [5]. Consequently, there is a pressing need for advanced analytical frameworks that can automatically extract and interpret the important features of video ads, thereby informing the design and optimization of more effective advertising strategies.

The task of dissecting and understanding the hooking period of video ads involves several intricate challenges. First, the multimodal nature of video content—integrating visual, auditory, and textual information—necessitates sophisticated models capable of processing and interpreting diverse data types simultaneously. Traditional machine learning approaches may struggle with this complexity, often requiring separate processing pipelines for different modalities, which can lead to fragmented and less coherent feature representations [3]. Second, existing methodologies in video ad analysis predominantly focus on either broad content classification or superficial feature extraction [15], inadequately addressing the specific dynamics of the initial three seconds. These methods often overlook the subtle yet impactful design elements that characterize successful hooking periods, such as emotional appeal, visual aesthetics, interactivity, and challenges posed to the viewer [8]. Moreover, the temporal aspect of video content, where the sequence and timing of elements play an important role in viewer retention, is frequently under-explored [30]. Another significant challenge lies in linking the extracted features of the hooking period to concrete performance metrics. While various studies have attempted to correlate ad attributes with outcomes like impressions and engagement rates, establishing a robust and predictive relationship remains elusive. This gap is exacerbated by the sheer volume of ad data, which demands scalable and efficient analytical frameworks capable of handling large-scale datasets without compromising on the granularity of insights.

Addressing these challenges necessitates a multifaceted approach that leverages the latest advancements in machine learning, particularly in the realm of multimodal large language models (MLLMs) [17]. Our proposed framework harnesses the power of transformer-based architectures [28] to comprehensively analyze the hooking period of video ads, extracting and interpreting key features that drive performance metrics. The process begins with the conversion of each video ad into a sequence of frames, employing two distinct sampling strategies: uniform random sampling and key frame selection [26]. Uniform random sampling ensures a representative distribution of frames across the entire hooking period, while key frame selection targets frames that encapsulate significant visual or narrative shifts. This dual approach facilitates a more nuanced understanding of the temporal dynamics within the hooking period. Subsequently, the extracted frames are fed into state-of-the-art MLLM, which are adept at processing and interpreting multimodal data. These models generate text-based reasoning descriptions that encapsulate the design methodologies employed in the hooking period. For instance, the model may identify elements related to emotional appeal, visual aesthetics, interactivity, or viewer challenges. Such descriptive analyses provide a structured representation of the ad's initial impact, facilitating deeper insights into the factors that influence viewer engagement. To further distill the rich textual descriptions generated by the MLLMs, we employ BERTopic [14], a topic modeling technique that leverages transformer-based embeddings to identify coherent topics within large text corpora. By summarizing the methodology descriptions into a few salient topics, we obtain a high-level overview of the prevalent design strategies within the hooking period. This topic-level abstraction enables the integration of qualitative insights with quantitative performance metrics. In addition to the multimodal features extracted from the hooking period, our framework incorporates auxiliary features such as audio attributes and aggregated-level ad information (e.g., targeting, ad placement). By synthesizing these diverse data sources, we construct a comprehensive feature set that encapsulates both the intrinsic qualities of the ad content and the contextual factors influencing its performance. Finally, we employ predictive modeling techniques to establish the relationships between the extracted features and key performance metrics, including impressions, conversion per investment, and engagement rates. By training models on this enriched feature set, we aim to achieve improved predictive performance, thereby enabling more accurate forecasting of ad success based on the characteristics of the hooking period.

In summary, this paper presents a comprehensive and innovative approach to understanding the hooking period of video ads through the lens of multimodal large language models. By addressing the existing research gaps and introducing novel analytical techniques, we contribute valuable insights and methodologies that advance the state-of-the-art in video ad analysis and optimization. Specifically, we contribute to the literature as follows.

1. **Innovative Multimodal Analysis Framework:** We introduce a framework that leverages multimodal large language models to extract and interpret key features from the hooking period of video ads. This approach effectively integrates visual, auditory, and textual data, providing a comprehensive understanding of the elements that drive ad performance.
2. **Frame Sampling Strategies for Acoustic Feature Extraction:** By testing both uniform random sampling and key frame selection, our method ensures a balanced and representative extraction of frames, capturing the full spectrum of design elements within the hooking period. This enhances the robustness and granularity of the feature extraction process.
3. **Integration of Auxiliary Features:** Our framework seamlessly incorporates additional features such as audio attributes and aggregated ad information, enriching the feature set and enhancing the predictive capabilities of the model. This holistic approach ensures that both content-specific and contextual factors are accounted for in the analysis.
4. **Empirical Validation on Real-World Data:** Utilizing five categories of real-world data from a social platform, we demonstrate the efficacy of our interpretable framework through extensive experiments. The results reveal insightful findings regarding the relationship between hooking period features and ad performance metrics, showcasing the practical applicability and predictive power of our approach.

---

## 2 Related Work

We review the relevant research from the following two perspectives, including the use of multi-modal large language models for video understanding and ads performance prediction.

**Video understanding.** Recent advances in video understanding have significantly benefited from deep learning techniques, particularly leveraging architectures such as convolutional neural networks (CNNs) and Transformers. Early methods include extending 2D CNNs into 3D variants, such as C3D [27] and I3D [6], to effectively capture temporal information within videos, thereby achieving significant improvements in tasks like video classification and event detection. More recently, Transformer-based models, including Video Vision Transformer (ViViT) [1] and TimeSformer [4], have further advanced the state-of-the-art by explicitly modeling spatio-temporal relationships using self-attention mechanisms. These approaches excel at modeling long-range dependencies across video frames, enhancing their capability to capture complex semantic contexts.

However, despite these advancements, accurately interpreting content effectiveness in video advertisements remains challenging, largely due to multimodal dynamics involving visual, audio, and textual cues [12, 22]. Recent studies have explored multimodal fusion methods that integrate different modalities to better predict ad performance metrics. For example, multimodal Transformer-based models jointly encoding visual, audio, and textual features have demonstrated promising results in understanding viewer reactions and improving content personalization [11, 20]. To sum up, optimizing such models for video ad performance prediction remains an active research area, particularly in identifying effective methods for integrating multimodal data and interpreting the complex interactions among multiple modalities.

**Ads performance prediction.** Ad performance prediction using images or videos has gained considerable attention in recent years due to the rich content embedded in these mediums. Traditional methods of predicting ad performance mainly relied on text-based features and user interactions, but the inclusion of images or videos allows for a deeper analysis of the content itself. Researchers have leveraged advanced deep learning techniques, particularly Convolutional Neural Networks (CNNs) and Recurrent Neural Networks (RNNs), to successfully extract features from visual, audio, and textual data that are correlated with key performance metrics such as click-through rates (CTR), conversion rates, and overall user engagement [7]. They include color, objects, and facial expressions in images, motion and scene changes in videos, as well as text-based features. Moreover, recent advancements in multimodal learning have enabled the integration of visual, audio, and textual data for even more accurate performance forecasting [13]. Such a cross-modal approach captures the complex relationships between visual appeal and user responses, considering factors like emotional tone, product presentation, and visual aesthetics [16]. As digital advertising continues to evolve, these image- and video-based prediction models are expected to play a key role in optimizing ad strategies, ensuring that marketers can more effectively target their audiences and maximize return on investment (ROI) [21].

---

## 3 Methodology

In this section, we present a detailed description of our proposed method, **MLLM-VAU** (Multimodal LLM-based Video Ad Understanding). The overall framework of MLLM-VAU is illustrated in Figure 1. We first introduce an overview of the preliminaries in Section 3.1. Next, we detail the four core components of MLLM-VAU: the video processor (Sec. 3.2), prompt-based vision insights extractor (Sec. 3.3), audio attributes extractor (Sec. 3.4), and the predictive analyzer (Sec. 3.5).

### 3.1 Preliminary

Let $V = v^1, v^2, \cdots, v^n$ denote a set of videos in a specific industry vertical (e.g., Ecommerce). Each video $v^i = \{F^i, A^i, T^i\}$ has three components, where $F^i$ represents a sequence of $m$ image frames extracted from the hooking period of the video, $F^i = \{I^i_1, I^i_2, \cdots, I^i_m\}$, $A^i$ is the audio component in the hooking period, and potentially $T^i$ represents the text if the hooking period has human speech rather than just background music. $T^i$ can also be some textual descriptions of the video such as the title or the short summary. The objective of MLLM-VAU is to understand which design feature from the three components have an impact on some predefined metrics such as performance (e.g., click-through rate, impression, conversion per investment) or engagement (e.g., likes, shares).

In recent practice, researchers and practitioners mainly design various methods to extract features from a video. Each individual feature is often a well-trained model based on some manually labeled datasets. In addition, there exist many approaches that convert a video into an embedding upon which a predictive model is then built. One of the major drawbacks is lack of interpretability due to its nature of "black-box", which does not provide any guidance for advertisers and thus has limited practical value.

### 3.2 Video Processor

To harness the capabilities of multimodal large language models (MLLMs) for analyzing the hooking period of video advertisements, a sophisticated video processing framework is essential. This framework is designed to preprocess raw video data by extracting sequences of image frames, audio attributes, and generating corresponding textual descriptions. These multimodal inputs provide a comprehensive foundation for subsequent analysis, ensuring that the intricate interplay between visual, auditory, and textual elements within the hooking period is effectively captured and interpreted.

The initial phase of the video processing framework involves the extraction of image frames and audio attributes from each video advertisement. Image frames are sampled to represent the temporal dynamics of the first three seconds—the hooking period—of the advertisement. Concurrently, the audio stream is processed to extract relevant attributes such as volume levels, frequency components, and temporal variations, which are important for understanding the auditory appeal of the ads. Additionally, automatic speech recognition (ASR) systems are employed to transcribe any spoken content if it exists, thereby generating textual descriptions that complement the visual and auditory data. This multimodal preprocessing ensures that the MLLMs receive a rich and diverse set of features, enabling a more nuanced analysis of the ad's initial impact.

#### Two Frame Sampling Strategies

A pivotal component of the video processing framework is the selection of frames that best represent the hooking period. We have developed and implemented two distinct frame sampling strategies: random sampling and key frame selection.

**Random sampling** involves selecting frames at a uniform interval throughout the hooking period without any bias towards specific content changes or significant visual events. It can be formalized as uniformly and independently selecting a subset of $m$ frames from the total of $K$ frames, where $K$ is determined by the frames per second (fps). For example, the hooking period has 90 frames if fps=30. $\mathcal{F}^i = \{\}$. This ensures a broad and unbiased representation of the entire hooking period, capturing a diverse array of visual and auditory elements. Additionally, it is straightforward to implement and computationally efficient, making it suitable for processing large volumes of video data rapidly. However, it may miss key moments or significant transitions within the hooking period that are important for capturing the ad's impact. This approach does not account for the semantic or emotional significance of specific frames, potentially diluting the relevance of the extracted features.

**Key frame selection** focuses on identifying and extracting frames that encapsulate significant visual or narrative shifts within the hooking period. The process involves three key steps:

- Calculating the difference $D_i$ between consecutive frames ($D_i = 1 - SSIM(I_i, I_{i+1})$, $I_i$ is the $i^{th}$ frame) using a suitable metric, such as the Structural Similarity Index Measure (SSIM).
- Determine a threshold $\tau$ to identify significant changes: $\tau = \alpha \ast max(D_1, D_2, \cdots, D_K)$, where $\alpha$ is a scaling factor (e.g., 0.5).
- Select frames where the difference exceeds the threshold: $\mathcal{F} = \{I_i | D_i > \tau\}$. To ensure temporal diversity, impose a minimum interval $\Delta t$ between consecutive key frames: $\mathcal{F} = \{I_i | D_i > \tau \text{ and } i - j \geq \Delta t \ \forall \text{ selected frame}, j < i\}$.

This strategy leverages algorithms designed to detect changes in scene composition, motion intensity, and other salient features that indicate pivotal moments in the advertisement. As we can see, this strategy requires additional processing overhead, as it involves running algorithms to detect significant changes or events within the video. It may also introduce bias by prioritizing certain types of changes or events, potentially overlooking other relevant aspects of the hooking period. To sum up, the frame selection between random sampling and key frame selection presents a trade-off between computational efficiency and the depth of contextual representation.

**Figure 1: Overview of the proposed framework: multimodal LLM-based video ad understanding (MLLM-VAU)**

```
Ad Creative
   │
   ├──► Vision attributes extractor (Llama MLLM) ──generate──► Vision design methodology + brief reasoning ──► Topic modeling (BERTopic) ─┐
   │                                                                                                                                        │
   ├──► [aggregated] Ads targeting features ────────────────────────────────────────────────────────────────────────────────────────────┤──► ⊕ ──► Predictor (GBDT) ──► prediction / feature importance / PDP
   │                                                                                                                                        │
   └──► Audio attributes extractor (Librosa) ──extract──► Acoustic features ────────────────────────────────────────────────────────────┘
```

> **Mô tả chi tiết:** Đây là một sơ đồ khối (flowchart) nằm ngang, mô tả luồng xử lý từ đầu vào đến đầu ra của hệ thống. Bên trái là ô hình chữ nhật viền đen ghi "**Ad Creative**" (video quảng cáo đầu vào) — điểm khởi đầu của toàn bộ pipeline. Từ ô này có hai nhánh song song chạy ra: nhánh trên (màu xanh nhạt) là ô "**Vision attributes extractor (Llama MLLM)**" với mũi tên ghi "generate" dẫn tới ô "**vision design methodology + brief reasoning**" (kết quả văn bản mô tả phương pháp thiết kế và lý giải ngắn gọn), rồi tiếp tục sang ô màu cam "**Topic modeling (BERTopic)**" để gom các mô tả văn bản thành các chủ đề (topic) cấp cao; nhánh dưới (màu xanh lá nhạt) là ô "**Audio attributes extractor (Librosa)**" với mũi tên ghi "extract" dẫn tới ô "**Acoustic features**" (các đặc trưng âm thanh). Ở giữa còn có một nhánh thứ ba độc lập, không qua trích xuất từ MLLM: ô "**Ads targeting features**" (các đặc trưng nhắm mục tiêu quảng cáo tổng hợp, ví dụ giới tính, độ tuổi...). Ba luồng đặc trưng này (chủ đề từ BERTopic, đặc trưng nhắm mục tiêu, đặc trưng âm thanh) đều hội tụ vào một ký hiệu dấu cộng (⊕), biểu thị bước ghép nối (concatenate) tất cả đặc trưng thành một tập duy nhất. Từ dấu cộng, mũi tên dẫn tới ô đen "**Predictor (GBDT)**" (mô hình Gradient Boosting Decision Tree). Từ ô Predictor có ba mũi tên tỏa ra phía dưới dẫn tới ba đầu ra: "**prediction**" (dự đoán CPI), "**feature importance**" (mức độ quan trọng của đặc trưng), và "**PDP**" (partial dependence plot — biểu đồ phụ thuộc riêng phần). Sơ đồ tóm tắt trực quan toàn bộ kiến trúc: từ một video quảng cáo, hệ thống tách riêng phân tích hình ảnh (qua Llama MLLM + BERTopic) và phân tích âm thanh (qua Librosa), kết hợp với dữ liệu nhắm mục tiêu quảng cáo, rồi đưa tất cả vào mô hình GBDT để dự đoán CPI và giải thích được nguyên nhân.

### 3.3 Prompt-based Vision Insights Extractor

To extract nuanced insights from each video advertisement, we employ prompt-based multimodal large language models (MLLMs). Specifically, we designed an extractor: vision design methodology extractor.

**Vision Design Methodology Extractor.** This employs Llama Multimodal Model[^1], which leverages the advanced capabilities of transformer-based architectures to interpret and analyze the complex interplay among a sequence of selected image frames within the hooking period of video ads. By designing tailored prompts, we guide the model to assess the primary engagement strategies employed in each advertisement, thereby facilitating a deeper understanding of the factors that drive ad performance.

The effectiveness of MLLMs in extracting meaningful insights heavily relies on the design of the input prompts. Our prompts are meticulously crafted to include both the title and a detailed textual description of the video ad, providing comprehensive context for the model. The prompt is specifically tailored to elicit the model's assessment of the primary engagement strategy used as the hook in the first three seconds of the ad. The prompt we used is below.

> After examining the video and text advertisement titled "{ad title text}" with the body texts "{ad body text}", determine the primary method used by the advertiser to engage the audience. Base your selection on the actual content of the advertisement without making assumptions or interpretations.
>
> Respond using the JSON format.
> **JSON Response Format:**
> ```json
> {{
> "methodology": "Methodology chosen by the advertiser",
> "rationale": "Provide a concise explanation based on specific elements observed in the advertisement that supports why this option best represents the primary engagement strategy used."
> }}
> ```

This prompt structure ensures that the model receives sufficient contextual information to make an informed assessment. By explicitly asking for the identification of engagement strategies and a corresponding rationale, we obtain both categorical and explanatory outputs that enrich the feature set used for predictive modeling. Upon processing the crafted prompt, MLLM generates a structured output that includes both the assessment of the primary engagement strategy and a textual rationale explaining the reasoning behind the assessment. This dual-output mechanism provides a clear and interpretable understanding of the strategies used in the hooking period, allowing for more granular analysis and feature extraction.

Employing MLLM for feature extraction offers several distinct advantages over traditional methods. First, the adaptability of prompt-based interactions allows for enhanced contextual understanding, because LLMs, by design, are trained on vast corpora of data encompassing diverse contexts and can interpret image frames through a lens that incorporates not only visual features but also contextual and semantic information. Second, LLMs offer unparalleled flexibility through prompt-based interactions, allowing for the extraction of a wide array of features without the need for retraining or extensive reconfiguration. By designing specific prompts, researchers can tailor the feature extraction process to focus on particular aspects of the image that are hypothesized to influence advertisement performance. Third, traditional ML approaches often necessitate significant manual effort in feature engineering, involving the selection, transformation, and combination of various visual attributes to create meaningful features. This process is not only time-consuming but also prone to human bias and may miss subtle yet impactful features. LLM-based feature extraction automates much of this process by leveraging the model's inherent ability to understand and synthesize information based on the prompts provided.

To further distill the rich textual rationales generated by Llama, we employ BERTopic, a topic modeling technique that leverages transformer-based embeddings to identify coherent topics within large text corpora. This step transforms the qualitative rationales into a structured set of latent topics, facilitating their integration into subsequent predictive models. The latent topics derived from BERTopic are integrated with other multimodal features such as audio attributes and aggregated ad information. This comprehensive feature set encapsulates both the qualitative insights from the engagement strategies and the quantitative aspects of the video content.

Overall, employing prompt-based MLLMs in conjunction with BERTopic offers several advantages:
(i) **Contextual Understanding:** The ability to process and interpret multimodal inputs allows for a more nuanced analysis of video content compared to traditional feature extraction methods.
(ii) **Detailed Insights:** The generation of both categorical assessments and rationales, followed by topic modeling, provides a layered understanding of the underlying engagement strategies.
(iii) **Scalability:** Automated prompt-based analysis and topic modeling enable the processing of large-scale video datasets efficiently.
(iv) **Enhanced Interpretability:** Latent topics summarize complex rationales into coherent themes, facilitating easier interpretation and integration into predictive models.

[^1]: https://www.llama.com/

### 3.4 Audio Attributes Extractor

Beyond visual stimuli, acoustic elements also play a pivotal role in shaping the viewer's perception and emotional response. This study emphasizes the extraction and analysis of specific acoustic features during this hooking period to enhance the predictive accuracy of advertisement performance models. The acoustic features we focus on include decibels (dB), jitter, tempo, degree of dynamic pitch (DDP), pitch (maximum, minimum, mean), power, peak, and shimmer. These features collectively provide a comprehensive understanding of the audio dynamics that contribute to an advertisement's effectiveness. Details about each acoustic feature are below.

- **Decibels (dB):** Decibels measure the loudness of the audio signal. In the context of advertisements, variations in volume can influence attention and emotional intensity. A sudden increase in dB may be used to highlight key moments or transitions, thereby enhancing the memorability of the ad.
- **Jitter:** Jitter refers to the frequency variation or instability in the audio signal. High jitter levels can indicate a more dynamic or erratic audio pattern, which may be used to convey excitement or urgency. Conversely, low jitter can create a sense of calmness and stability, aligning with the intended message of the advertisement.
- **Tempo:** Tempo denotes the speed or pace of the audio track. A faster tempo can energize viewers and create a sense of urgency, while a slower tempo may evoke relaxation and contemplation. Understanding the tempo during the hooking period helps in assessing how the audio pace aligns with the visual content to engage viewers effectively.
- **Degree of Dynamic Pitch (DDP):** DDP captures the variability and changes in pitch over time. This feature helps identify tonal shifts that can signal different emotional states or transitions within the advertisement. By analyzing DDP, we can better understand how pitch variations contribute to maintaining viewer interest during the initial moments.
- **Pitch (Maximum, Minimum, Mean):** Pitch analysis provides insights into the fundamental frequency of the audio. The maximum and minimum pitch values, along with the mean pitch, help in characterizing the overall tonal range and emotional tone of the advertisement. For instance, higher pitches may be associated with excitement or positivity, while lower pitches might convey seriousness or authority.
- **Power:** Power measures the energy of the audio signal, reflecting its overall strength and presence. High power levels can make an advertisement more impactful and memorable, whereas lower power may be used to create subtlety or intimacy. Analyzing power during the hooking period helps in understanding how audio intensity influences viewer engagement.
- **Peak:** Peak detection identifies the highest amplitude points in the audio signal. Peaks often correspond to key moments or emphases in the advertisement, such as a dramatic sound effect or a vocal highlight. Recognizing these peaks is essential for assessing how audio cues are used to draw attention and reinforce the advertisement's message.
- **Shimmer:** Shimmer quantifies the amplitude variation or instability in the audio signal. This feature is indicative of subtle fluctuations in volume that can add expressiveness and nuance to the audio track. Shimmer analysis helps in evaluating how these subtle variations contribute to the overall emotional and psychological impact of the advertisement.

### 3.5 Predictor

To understand ad performance, we integrate the rich features extracted from the hooking period of video ads (e.g., those discussed above) with ad characteristics. The hooking period features include visual design methodology regarding engaging audiences derived from MLLM, and acoustic characteristics, while the aggregated user data are gender, age bucket, advertiser size, zip code, and others. We then link these features to the ad performance metric, conversion per investment (CPI), using Gradient Boosting Decision Tree (GBDT) [10, 25]. By training on historical ad performance data, we are able to identify and quantify the correlations between specific features and performance metrics. This not only enhances the predictive accuracy but also provides valuable insights into which aspects of the hooking period – be it certain visual compositions or acoustic dynamics — are most influential in driving successful ad engagements. Ultimately, this approach enables advertisers to optimize their content strategically, leveraging data-driven insights to enhance the effectiveness and impact of their campaigns.

---

## 4 Experiments and Results

In this section, we first introduce the data and experimental setup (see Sec. 4.1). Then we show the performance comparison results of our method with two baselines: one strongly designed one and one intuitively simple one in Sec 4.2. Major findings are detailed in Sec. 4.3, including the topics summarizing the hook responses into different categories, overall important features that affect the CPI, and the partial dependency plots. Finally, we showcase several examples to reinforce the practical values of our study in the Appendix.

### 4.1 Data and Experimental Settings

In this study, we focus on advertisers whose ads with one video have a minimum spend of a certain amount for the first day and for the 56 days since their launch. The descriptive statistics of our final dataset are described in Table 1. All videos are in the format of MP4. The median video length is 29 seconds.

**Table 1: Descriptive statistics of datasets.** Note that "CPG" refers to "Consumer Packaged Goods".

| Category | # of videos (Binned) | CPI [min, max, mean] | % of videos w/ audios |
|---|---|---|---|
| Ecommerce | 100k–150k | [0, 52.60, 0.028] | 94.72 |
| Healthcare | 25k–50k | [0, 33.20, 0.045] | 87.11 |
| CPG | 75k–100k | [0, 37.25, 0.092] | 91.87 |
| Automobile | 10k–25k | [0, 56.25, 0.219] | 87.43 |
| Entertainment | 10k–25k | [0, 13.31, 0.048] | 95.43 |

**Implementation Details.**[^2] We use the Llama MLLM as the vision design methodology extractor. For the GBDT model, we use grid search to tune the hyperparameters. The final optimal setting is: # of trees=740, tree depth=12, learning rate=0.0764, minimum number of data points in a node required for the node to be split further=50, sample size = 0.86 (the proportion of data exposed to the fitting routine), and the others are default values.

The acoustic features are extracted using the Python package librosa.[^3] Note that all experiments can be done within a few hours (e.g., about 20 hours for Ecommerce) in total, including feature extraction, training, and testing.

[^2]: Sample data and all code can be provided upon request.
[^3]: https://librosa.org/doc/latest/index.html

**Benchmark and Metrics.** To validate our method, we evaluate its performance and compare it with a strong, carefully designed baseline widely adopted in video analytics — ViViT[^4] and X-CLIP[^5]. ViViT is a transformer-based neural network model designed for video analysis that extends Vision Transformers (ViT [9]) by incorporating spatiotemporal attention to effectively capture both spatial and temporal information in video sequences. X-CLIP is a straightforward yet powerful architecture designed to adapt pretrained language-image models for direct video recognition. It comprehends video clips by employing a cross-frame attention mechanism, which explicitly facilitates information exchange across multiple frames. For efficiency purposes, we uniformly sample 8 frames from the hooking period. We use ViViT/X-CLIP to obtain the embedding of a video, which is fed into a GBDT model for CPI prediction along with the same set of variables related to ads targeting. We also benchmark against a simple baseline, which we refer to as a "junk" predictor. It converts each video hook into a vector by aggregating the pixel values of each frame, upon which the CPI is predicted along with other targeting variables. We use standard evaluation metrics: R-squared value ($R^2$) and mean square error (MSE) to demonstrate the model fit and the magnitude of the difference between truth and prediction, respectively.

[^4]: https://huggingface.co/docs/transformers/en/model_doc/vivit
[^5]: https://huggingface.co/docs/transformers/en/model_doc/xclip

### 4.2 Performance Comparison

The comparison results are shown in Table 2. From the table, we have the following observations. First, our method outperforms both the strong and the weak baselines for Ecommerce, CPG, and Automobile on both $R^2$ and MSE. Second, ViViT achieves the best performance for videos in the vertical of Entertainment. One possible reason is that each entertainment video has a lot more than the fixed number of key frames that are sampled and processed by the Llama MLLM model. ViViT uses all frames in the hooking period, which prevents losing much information. However, it is worth noting that ViViT is a black-box model and cannot provide any actionable insights to advertisers. Third, the "Junk" benchmark does perform the best for the Healthcare category in terms of $R^2$, but is comparable to our method regarding MSE. This could be due to the fact that salient features of videos in this category are primarily demo/products (see Table 3). This indicates that raw pixels of image frames in the hooking period for this vertical might be enough. Finally, X-CLIP does not perform well, due to two possible reasons. (i) Many CLIP-based approaches, including X-CLIP, often process videos by extracting frame-level features and then averaging them. This can miss important temporal dynamics, such as motion or action sequences, which are crucial for understanding video content beyond static scenes. (ii) CLIP and similar models are pretrained on large-scale image-text pairs, not video data. This means they may lack the ability to model temporal relationships and actions that are unique to videos.

**Table 2: Performance comparison results.** Note: The best performance in each column is highlighted in bold.

| Vertical | R² Ours | R² ViViT [2] | R² X-CLIP [23] | R² "Junk" | MSE Ours | MSE ViViT | MSE X-CLIP | MSE "Junk" |
|---|---|---|---|---|---|---|---|---|
| Ecommerce | **0.21** | 0.08 | 0.20 | 0.08 | **0.18** | 0.23 | 1.13 | 0.23 |
| Healthcare | 0.33 | 0.28 | 0.27 | **0.42** | 0.17 | 0.22 | 0.18 | **0.15** |
| CPG | **0.50** | 0.34 | 0.07 | 0.27 | **0.21** | 0.21 | 0.39 | 0.21 |
| Automobile | **0.66** | 0.57 | 0.46 | 0.11 | **1.95** | 2.30 | 2.09 | 3.51 |
| Entertainment | 0.25 | **0.69** | -1.18 | 0.07 | 0.12 | **0.02** | 0.36 | 0.15 |

### 4.3 Further Findings

In this section, we present the top 3 visual design methodologies (topics), top 3 acoustic features correlated to CPI, and their partial dependencies to CPI for all five verticals.

**Table 3: Top visual and acoustic features that are correlated with CPI by vertical**

| Vertical | Visual (top topics) | Acoustic (top features) |
|---|---|---|
| Ecommerce | Topic 6: Interactive content; Topic 7: Interaction; Topic 10: Connection | dB; power; maximum pitch |
| Healthcare | Topic 10: Demo / product; Topic 9: Connection; Topic 4: Endorsement / celebrity | power; peak; shimmer |
| CPG | Topic 14: Visual appeals; Topic 16: Humor; Topic 12: Visual aesthetics | power; peak; ddp |
| Automobile | Topic 12: Visual appeals; Topic 15: Realism; Topic 2: Storytelling | maximum pitch; tempo; power |
| Entertainment | Topic 14: Entertainment; Topic 8: Endorsement / celebrity; Topic 16: Humor | dB; average pitch; maximum pitch |

**Feature Importance.** Table 3 presents the top topics and acoustic features of video hooking periods that correlate with CPI. Specifically, "Interactive content" emerges as the most effective design methodology for engaging audiences in Ecommerce video ads, followed by "Interaction" and "Connection." However, effectiveness varies notably across different verticals. For instance, "Demo/Product" is the leading methodology in Healthcare, whereas "Visual appeals" excels in the Consumer Packaged Goods sector. The topics were derived using BERTopic, based on the design methodology and accompanying reasoning illustrations provided by the vision design methodology extractor. Overall, we identified 17 key methods/topics frequently employed by advertisers to engage their audience[^6] (see the Ecommerce topics in Figure 2 for details).

[^6]: The number of topics (e.g., 17) is chosen based on the relatively optimal perplexity score among a few choices.

**Figure 2: Topics of hooking period design methods for videos in Ecommerce.**

> **Mô tả chi tiết:** Đây là một lưới gồm 17 biểu đồ cột ngang nhỏ (mỗi biểu đồ tương ứng một topic do BERTopic tạo ra từ các đoạn văn bản lý giải mà Llama MLLM sinh ra), sắp xếp thành 5 hàng x 4 cột (hàng cuối chỉ có 1 topic). Mỗi biểu đồ con có tiêu đề "Topic 0" đến "Topic 16", trục hoành là điểm số từ khóa (word score, thường trong khoảng 0–0.8), trục tung liệt kê 10 từ khóa đại diện có điểm cao nhất xếp từ trên xuống theo thứ tự giảm dần, mỗi topic có một màu cột riêng biệt (cam, xanh dương, hồng, vàng, xanh lá, xanh ngọc...). Nội dung cụ thể từng topic:
>
> - **Topic 0** (cam): product, showcase, personalization, demonstration, showcasing, advertisement, advertising, features, informative, innovative → chủ đề **giới thiệu/trình diễn sản phẩm**.
> - **Topic 1** (xanh dương đậm): emotional, appeal, emotions, emotion, direct, sentimental, use, fear, based, personal → chủ đề **gợi cảm xúc**.
> - **Topic 2** (hồng): storytelling, narrative, humor, personal, humorous, inspirational, dramatic, entertainment, clever, conversational → chủ đề **kể chuyện**.
> - **Topic 3** (vàng cam): brand, proof, social, viral, entertainment, marketing, lifestyle, slogan, voiceover, inspirational → chủ đề **bằng chứng thương hiệu/lan truyền xã hội**.
> - **Topic 4** (xanh da trời nhạt): visual, appeal, aesthetic, aesthetics, emotional, connection, emotion, auditory, use, humor → chủ đề **thẩm mỹ thị giác**.
> - **Topic 5** (xanh lá): humor, cultural, humorous, personal, intrigue, realism, surprise, inclusivity, innuendo, relevance → chủ đề **hài hước/gây tò mò**.
> - **Topic 6** (vàng): interactive, content, experience, element, display, video, demonstration, elements, time, real → chủ đề **nội dung tương tác** (điểm số cao vượt trội, gần 0.8).
> - **Topic 7** (cam đậm): interaction, informative, direct, reality, augmented, address, simplicity, real, content, life → chủ đề **tương tác trực tiếp**.
> - **Topic 8** (xanh dương đậm): interactive, informative, storytelling, visual, real, scenario, life, elements, engaging, visuals → chủ đề **tương tác kết hợp kể chuyện**.
> - **Topic 9** (hồng phấn): endorsement, celebrity, brand, ambassador, influencer, association, ambassadorship, use, advocacy, social → chủ đề **người nổi tiếng chứng thực (celebrity endorsement)**.
> - **Topic 10** (cam/vàng): connection, emotion, sex, emotional, empathy, emotions, sensual, humor, appeal, evoke → chủ đề **kết nối cảm xúc**.
> - **Topic 11** (xanh da trời): marketing, influencer, advertising, advertisement, lifestyle, audience, based, placement, social, media → chủ đề **marketing qua influencer**.
> - **Topic 12** (xanh lá): visuals, visual, attention, imagery, elements, use, grabbing, catching, presentation, eye → chủ đề **hình ảnh thu hút sự chú ý**.
> - **Topic 13** (vàng): storytelling, narrative, relatable, persuasive, dramatization, humor, intriguing, touch, innovative, visuals → chủ đề **kể chuyện thuyết phục**.
> - **Topic 14** (cam đậm): visual, storytelling, visuals, verbal, elements, innovative, textual, narrative, imagery, clever → chủ đề **kết hợp hình ảnh và lời kể**.
> - **Topic 15** (xanh dương): emotion, storytelling, emotional, emotionally, driven, connection, motivational, narrative, appeal, based → chủ đề **kể chuyện dẫn dắt cảm xúc**.
> - **Topic 16** (hồng tím): sensory, aesthetics, appeal, imagery, aesthetic, appealing, visual, visually, attraction, visuals → chủ đề **hấp dẫn giác quan/thẩm mỹ**.
>
> Hình này minh họa cách 17 chủ đề bao phủ đa dạng các chiến lược thiết kế (từ trình diễn sản phẩm, cảm xúc, hài hước, đến tương tác và người nổi tiếng) mà các nhà quảng cáo dùng trong 3 giây đầu của video ngành Ecommerce.

**Partial Dependence.** To further examine the relationship between a specific feature and the predicted outcome of our model while controlling for the effects of other features, we present partial dependence plots (PDPs) [10]. An upward trend in the PDP line indicates a positive relationship, meaning the prediction increases as the feature value increases. Conversely, a downward trend indicates a negative relationship. Figure 3 displays the PDPs for the top three visual and acoustic features, respectively (similar plots for other verticals are provided in the Appendix).

**Figure 3: PDP for top 3 visual topics (left) and top 3 acoustic features (right) for Ecommerce.**

> **Mô tả chi tiết:** Hình gồm 6 biểu đồ đường nhỏ xếp thành một hàng ngang, chia làm hai nhóm 3 biểu đồ (trái: đặc trưng thị giác; phải: đặc trưng âm thanh), trục tung dùng chung nhãn "Partial dependence".
>
> **Nhóm bên trái — 3 topic thị giác hàng đầu:**
> 1. **Topic 6 (Interactive content):** đường thẳng dốc lên gần như tuyến tính từ 0 đến khoảng 0.0175 khi trục hoành (giá trị topic) đi từ 0 đến 1.0 — cho thấy quan hệ **dương mạnh**, nội dung tương tác càng nhiều thì CPI dự đoán càng tăng rõ rệt.
> 2. **Topic 7 (Interaction):** đường gần như phẳng nằm sát trục 0 trên toàn khoảng giá trị — cho thấy **ảnh hưởng rất yếu/không đáng kể** đến CPI.
> 3. **Topic 10 (Connection):** đường dốc lên nhẹ, tuyến tính nhưng độ dốc thấp hơn Topic 6 — quan hệ **dương nhưng yếu hơn**.
>
> **Nhóm bên phải — 3 đặc trưng âm thanh hàng đầu:**
> 1. **dB (decibel/âm lượng):** đường nằm ngang thấp (khoảng -0.02) ở phần lớn khoảng giá trị âm (từ -30 tới khoảng -15), rồi **tăng vọt đột ngột** lên đỉnh gần 0.008 quanh một khoảng dB nhất định, sau đó giảm nhẹ — thể hiện quan hệ **phi tuyến, có một "vùng tối ưu"** của mức âm lượng giúp CPI cao nhất.
> 2. **power (công suất âm thanh):** đường bắt đầu thấp, có nhiều bậc thang nhỏ tăng dần rồi ổn định ở mức cao hơn — thể hiện rõ **hiệu ứng ngưỡng (threshold effect)**: dưới một mức power nhất định CPI thấp, vượt ngưỡng thì CPI tăng và giữ ổn định.
> 3. **pitch max (cao độ tối đa):** đường dao động phi tuyến — giảm xuống mức âm ở khoảng giữa rồi **tăng vọt lại** ở khoảng giá trị cao hơn (quanh 1000–1500) — cũng thể hiện quan hệ phi tuyến với một điểm uốn.
>
> Phía dưới mỗi cụm 3 biểu đồ nhỏ còn có các vạch tick đen dày đặc sát trục hoành (rug plot) thể hiện phân bố mật độ dữ liệu thực tế.

The visual feature analysis suggests that incorporating more interactive content during the hooking period of Ecommerce videos can effectively increase CPI, exerting a stronger influence compared to interaction and connection design elements. In contrast, the acoustic features from topic 3 demonstrate non-linear relationships. Specifically, an optimal range for decibel levels (dB) and maximum pitch can lead to higher CPI, whereas the power feature shows a threshold effect.

---

## 5 Conclusion

In conclusion, this paper presents a framework for systematically analyzing the hooking period of video advertisements through advanced multimodal large language models. Our framework effectively leverages transformer-based architectures to integrate visual, acoustic, and textual features, enabling a comprehensive understanding of the nuanced interplay among these multimodal elements. The empirical evaluation conducted on large-scale, real-world data demonstrates that our approach can significantly enhance the prediction of advertisement performance metrics, notably the Conversion Per Investment (CPI).

The findings from our analysis provide actionable insights that can guide advertisers in developing more effective and targeted video ad strategies tailored to specific industry verticals. By identifying important features that influence viewer engagement during the initial moments of ads, our method empowers advertisers to optimize content strategically and maximize viewer attention and subsequent performance outcomes. Future research could further expand this framework by incorporating additional data modalities such as viewer emotional responses, gaze tracking, or user interaction metrics, and exploring more sophisticated multimodal fusion techniques to enhance predictive accuracy and generalizability.

Despite the promising results, our study is not without limitations that present opportunities for future research. First, the analysis is confined to the initial three seconds of a video ad, which may not capture the full dynamics of viewer engagement across the entire video. Second, the reliance on pretrained multimodal large language models introduces potential biases and sensitivity to prompt design. Furthermore, the dataset, though extensive, is platform-specific and thus may not generalize to other environments. Addressing these limitations in future work would further strengthen the robustness and applicability of the proposed framework.

Although our system is designed to extract actionable insights from video-based ads using Multimodal Large Language Models (MLLMs), deployment to live users has been blocked due to real-world challenges. Specifically, regulatory constraints around user privacy and ad targeting have prevented us from launching the system at scale. We believe that demonstrating the benefit of this approach can motivate both scholars and practitioners to further explore LLM applications for multimodal data. We provide detailed documentation of our deployment attempts and the key barriers encountered.

---

## References

[1] Anurag Arnab, Mostafa Dehghani, Georg Heigold, Chen Sun, Mario Lučić, and Cordelia Schmid. 2021. ViViT: A Video Vision Transformer. In *IEEE/CVF International Conference on Computer Vision*. 6816–6826.

[2] Anurag Arnab, Mostafa Dehghani, Georg Heigold, Chen Sun, Mario Lučić, and Cordelia Schmid. 2021. ViViT: A Video Vision Transformer. arXiv:2103.15691 [cs.CV]

[3] Tadas Baltrusaitis, Chaitanya Ahuja, and Louis-Philippe Morency. 2019. Multimodal Machine Learning: A Survey and Taxonomy. *IEEE Trans. Pattern Anal. Mach. Intell.* 41, 2 (2019), 423–443.

[4] Gedas Bertasius, Heng Wang, and Lorenzo Torresani. 2021. Is Space-Time Attention All You Need for Video Understanding?. In *Proceedings of the 38th International Conference on Machine Learning* (Proceedings of Machine Learning Research, Vol. 139). 813–824.

[5] Qifeng Cai, Hao Liang, Hejun Dong, Meiyi Qiang, Ruichuan An, Zhaoyang Han, Zhengzhou Zhu, Bin Cui, and Wentao Zhang. 2025. LoVR: A Benchmark for Long Video Retrieval in Multimodal Contexts. arXiv:2505.13928 [cs.CV]

[6] João Carreira and Andrew Zisserman. 2017. Quo Vadis, Action Recognition? A New Model and the Kinetics Dataset. In *2017 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. 4724–4733.

[7] Junxuan Chen, Baigui Sun, Hao Li, Hongtao Lu, and Xian-Sheng Hua. 2016. Deep CTR Prediction in Display Advertising. In *Proceedings of the 24th ACM International Conference on Multimedia*. 811–820.

[8] Kesha Coker, Richard Flight, and Dominic Baima. 2021. Video storytelling ads vs argumentative ads: how hooking viewers enhances consumer engagement. *Journal of Research in Interactive Marketing* ahead-of-print (07 2021).

[9] Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, and Neil Houlsby. 2021. An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. arXiv:2010.11929 [cs.CV]

[10] Jerome H. Friedman. 2001. Greedy function approximation: A gradient boosting machine. *The Annals of Statistics* 29, 5 (2001), 1189–1232.

[11] Valentin Gabeur, Chen Sun, Karteek Alahari, and Cordelia Schmid. 2020. Multimodal Transformer for Video Retrieval. In *ECCV 2020*. 214–229.

[12] Ruohan Gao, Tae-Hyun Oh, Kristen Grauman, and Lorenzo Torresani. 2020. Listen to Look: Action Recognition by Previewing Audio. In *IEEE/CVF Conference on Computer Vision and Pattern Recognition*. 10454–10464.

[13] Zhabiz Gharibshah and Xingquan Zhu. 2021. User Response Prediction in Online Advertising. *ACM Comput. Surv.* 54, 3 (2021).

[14] Maarten Grootendorst. 2022. BERTopic: Neural topic modeling with a class-based TF-IDF procedure. arXiv preprint arXiv:2203.05794 (2022).

[15] Daya Guo and Zhaoyang Zeng. 2021. Multi-modal Representation Learning for Video Advertisement Content Structuring. In *Proceedings of the 29th ACM International Conference on Multimedia*. 4770–4774.

[16] Jun Ikeda, Hiroyuki Seshime, Xueting Wang, and Toshihiko Yamasaki. 2021. Predicting Online Video Advertising Effects with Multimodal Deep Learning. In *2020 25th International Conference on Pattern Recognition (ICPR)*. 2995–3002.

[17] Yizhang Jin, Jian Li, Yexin Liu, Tianjun Gu, Kai Wu, Zhengkai Jiang, Muyang He, Bo Zhao, Xin Tan, Zhenye Gan, Yabiao Wang, Chengjie Wang, and Lizhuang Ma. 2024. Efficient Multimodal Large Language Models: A Survey. arXiv:2405.10739 [cs.CV]

[18] Jin-Ae Kang, Sookyeong Hong, and Glenn Hubbard. 2020. The role of storytelling in advertising: Consumer emotion, narrative engagement level, and word-of-mouth intention. *Journal of Consumer Behaviour* 19 (01 2020), 47–56.

[19] S. Shunmuga Krishnan and Ramesh K. Sitaraman. 2013. Understanding the effectiveness of video ads: a measurement study. In *Proceedings of the 2013 Conference on Internet Measurement Conference*. Association for Computing Machinery, New York, NY, USA, 149–162.

[20] Sangho Lee, Youngjae Yu, Gunhee Kim, Thomas Breuel, Jan Kautz, and Yale Song. 2021. Parameter Efficient Multimodal Transformers for Video Representation Learning. In *ICLR*.

[21] So-Hyun Lee, Sang-Hyeak Yoon, and Hee-Woong Kim. 2021. Prediction of Online Video Advertising Inventory Based on TV Programs: A Deep Learning Approach. In *IEEE Access*, Vol. 9. 22516–22527.

[22] Jie Lei, Linjie Li, Luowei Zhou, Zhe Gan, Tamara L. Berg, Mohit Bansal, and Jingjing Liu. 2021. Less is More: CLIPBERT for Video-and-Language Learning via Sparse Sampling. In *IEEE/CVF Conference on Computer Vision and Pattern Recognition*. 7327–7337.

[23] Bolin Ni, Houwen Peng, Minghao Chen, Songyang Zhang, Gaofeng Meng, Jianlong Fu, Shiming Xiang, and Haibin Ling. 2022. Expanding Language-Image Pretrained Models for General Video Recognition. In *ECCV 2022*. 1–18.

[24] Hitesh Sagtani, Madan Gopal Jhawar, Rishabh Mehrotra, and Olivier Jeunen. 2024. Ad-load Balancing via Off-policy Learning in a Content Marketplace. In *Proceedings of the 17th ACM International Conference on Web Search and Data Mining*. New York, NY, USA, 586–595.

[25] Si Si, Huan Zhang, S. Sathiya Keerthi, Dhruv Mahajan, Inderjit S. Dhillon, and Cho-Jui Hsieh. 2017. Gradient boosted decision trees for high dimensional sparse output. In *Proceedings of the 34th International Conference on Machine Learning*. 3182–3190.

[26] Xi Tang, Jihao Qiu, Lingxi Xie, Yunjie Tian, Jianbin Jiao, and Qixiang Ye. 2025. Adaptive Keyframe Sampling for Long Video Understanding. arXiv:2502.21271 [cs.CV]

[27] Du Tran, Lubomir Bourdev, Rob Fergus, Lorenzo Torresani, and Manohar Paluri. 2015. Learning Spatiotemporal Features with 3D Convolutional Networks. In *Proceedings of the 2015 IEEE International Conference on Computer Vision*. 4489–4497.

[28] Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, and Illia Polosukhin. 2023. Attention Is All You Need. arXiv:1706.03762 [cs.CL]

[29] Nikhita Vedula, Wei Sun, Hyunhwan Lee, Harsh Gupta, Mitsunori Ogihara, Joseph Johnson, Gang Ren, and Srinivasan Parthasarathy. 2017. Multimodal Content Analysis for Effective Advertisements on YouTube. In *2017 IEEE International Conference on Data Mining (ICDM)*. 1123–1128.

[30] Jinhui Ye, Zihan Wang, Haosen Sun, Keshigeyan Chandrasegaran, Zane Durante, Cristobal Eyzaguirre, Yonatan Bisk, Juan Carlos Niebles, Ehsan Adeli, Li Fei-Fei, Jiajun Wu, and Manling Li. 2025. Re-thinking Temporal Search for Long-Form Video Understanding. arXiv:2504.02259 [cs.CV]

[31] Wei Zhang, Dai Li, Chen Liang, Fang Zhou, Zhongke Zhang, Xuewei Wang, Ru Li, Yi Zhou, Yaning Huang, Dong Liang, Kai Wang, Zhangyuan Wang, Zhengxing Chen, Fenggang Wu, Minghai Chen, Huayu Li, Yunnan Wu, Zhan Shu, Mindi Yuan, and Sri Reddy. 2024. Scaling User Modeling: Large-scale Online User Representations for Ads Personalization in Meta. In *Companion Proceedings of the ACM Web Conference*. 47–55.

---

## Appendix: Showcase

We showcase some of the top-performing video ads from our extensive dataset (see Figure 4). These examples are public ads that can be seen via the link provided, and we are showing here mockups to respect the creative rights; these serve to provide face validity for the effectiveness of our method, particularly emphasizing the robustness of our feature extraction process facilitated by MLLM. By analyzing these standout ads, we can better understand the elements that contribute to their success and how our approach successfully identifies and leverages these key features.

- **Example 1** highlights a human action centered around demonstrating a coughing symptom with the product included in the initial hooking period of the advertisement. This relatable activity effectively captures the audience's attention right from the start, establishing an emotional connection that engages viewers and encourages them to continue watching.
- **Example 2** focuses on the use of celebrity endorsement or influencer collaboration, where the featured individual is seen posing in a manner that resonates with the target audience. The presence of a well-known personality not only enhances the ad's credibility but also leverages the influencer's existing fan base to broaden the advertisement's reach and impact. This strategic positioning helps in building trust and persuading viewers through association with a familiar and respected figure.
- **Example 3** revolves around a promotional strategy that incorporates a direct response. This approach is designed to prompt immediate viewer interaction, e.g., making a purchase, or visiting the retailer's website. By clearly communicating the desired action, the ad effectively drives conversions and achieves specific marketing objectives, demonstrating the practical application of persuasive techniques within the promotional content.
- **Example 4** is the ad from P&G, showing some humor (including a message in the first 3 seconds: "hard launch ♥ New Scent of the Year, vanilla Suede") with a visually appealing background (e.g., green plants and wall art decoration).
- **Example 5** features a video introducing a conceptual luxury car through a narrative-driven presentation, telling a story that highlights the car's design philosophy and innovative features.

These examples collectively illustrate the diverse strategies employed in successful video advertisements. They also demonstrate how our method accurately identifies and extracts critical features that contribute to high performance. By leveraging multimodal LLMs for feature extraction, our approach not only validates the effectiveness of these advertising techniques but also provides a scalable framework for analyzing and optimizing future video ad campaigns.

**Figure 4:** Top row: Example 1 (Healthcare, @benylinsa): https://www.instagram.com/benylinsa/reel/C8667kyKkNS, Example 2 (Entertainment, @mayadeluxeuk): https://www.instagram.com/mayadeluxeuk/reel/C7WiUL2tMAv, and Example 3 (Ecommerce, @momglamlife): https://www.facebook.com/reel/644847075355183; Bottom row: Example 4 (Consumer, @proctergamble): https://www.instagram.com/reel/DLCbpbjI55Y and Example 5 (Automobile, @douradoluxurycars): https://www.instagram.com/reel/DEz6LLdtDGw

> **Mô tả chi tiết:** Gồm 5 khung ảnh giao diện video (giả lập giao diện Instagram/Facebook Reels với nút play, thanh tua, biểu tượng HD, loa) xếp thành 2 hàng — hàng trên 3 ảnh, hàng dưới 2 ảnh. Các vùng chứa mặt người hoặc chữ nhạy cảm được che bằng ô trắng để bảo vệ quyền riêng tư/bản quyền sáng tạo:
>
> - **Ví dụ 1 (Healthcare, @benylinsa):** ảnh nền xám, một người mặc áo phản quang cam đứng đưa tay lên (gần cổ/miệng như đang ho), có chữ nổi bật "**BATTLING A COUGH**" (Chống lại cơn ho) phía trên bên trái — minh họa mô-típ **thể hiện triệu chứng bệnh gắn với sản phẩm** để tạo đồng cảm.
> - **Ví dụ 2 (Entertainment, @mayadeluxeuk):** một phụ nữ mặc váy dạ hội xanh xòe rộng, đứng trong không gian nội thất sang trọng, có thanh tua video hiển thị "0:05/0:17" — mô-típ **trình diễn thời trang/phong cách** mang tính giải trí.
> - **Ví dụ 3 (Ecommerce, @momglamlife):** một phụ nữ tóc vàng ngồi trong phòng, tay cầm vật gì đó gần tóc (có vẻ như dụng cụ làm tóc), có biểu tượng nút play tròn ở giữa — mô-típ **người thật trải nghiệm/giới thiệu sản phẩm trực tiếp** (kiểu review cá nhân).
> - **Ví dụ 4 (Consumer/P&G, @proctergamble):** ảnh set bàn ăn picnic với hoa tulip trắng, một chai nước hoa/lọ màu đỏ tía, bánh quy giòn và mứt trên đĩa, nền là khăn trải ca-rô xanh; có dòng chữ "**hard launch ♥ New Scent of the Year, Vanilla Suede**" — mô-típ **hài hước kết hợp bối cảnh thẩm mỹ đẹp mắt** (hoa, đồ ăn) để giới thiệu sản phẩm mùi hương mới.
> - **Ví dụ 5 (Automobile, @douradoluxurycars):** một chiếc xe bán tải màu xanh ngọc đậu giữa bụi cây xanh, quay từ phía sau, thanh tua hiển thị "-0:18" — mô-típ **giới thiệu xe qua khung cảnh tự nhiên, mang tính kể chuyện/thực tế (realism)**.
>
> Hình này minh họa bằng ví dụ thực tế 5 "phương pháp hook" khác nhau mà mô hình MLLM-VAU đã trích xuất và phân loại thành công (liên hệ trọng tâm với xúc cảm, hài hước, người thật, thẩm mỹ, và kể chuyện thực tế đã nêu ở Bảng 3 và Hình 2).