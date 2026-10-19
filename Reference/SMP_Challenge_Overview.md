---
title: SMP_Challenge_Overview
type: note
permalink: rivf-engagement-benchmark/reference/smp-challenge-overview
---

# SMP Challenge: An Overview and Analysis of Social Media Prediction Challenge

**Bo Wu** — MIT-IBM Watson AI Lab
**Peiye Liu** — Beijing University of Posts and Telecommunications
**Wen-Huang Cheng** — National Taiwan University
**Bei Liu** — Microsoft Research Asia
**Zhaoyang Zeng** — International Digital Economy Academy
**Jia Wang** — National Yang Ming Chiao Tung University
**Qiushi Huang** — University of Surrey
**Jiebo Luo** — University of Rochester

*MM '23, October 29–November 3, 2023, Ottawa, ON, Canada*
ACM ISBN 979-8-4007-0108-5/23/10 · https://doi.org/10.1145/3581783.3613853

---

## Abstract

Social Media Popularity Prediction (SMPP) is a crucial task that involves automatically predicting future popularity values of online posts, leveraging vast amounts of multimodal data available on social media platforms. Studying and investigating social media popularity becomes central to various online applications and requires novel methods of comprehensive analysis, multimodal comprehension, and accurate prediction.

SMP Challenge is an annual research activity that has spurred academic exploration in this area. This paper summarizes the challenging task, data, and research progress. As a critical resource for evaluating and benchmarking predictive models, the authors have released a large-scale SMPD benchmark encompassing approximately half a million posts authored by around 70K users. The research progress analysis provides an overall analysis of the solutions and trends in recent years. The SMP Challenge website ([www.smp-challenge.com](http://www.smp-challenge.com)) provides the latest information and news.

**CCS Concepts:** Information systems → Multimedia and multimodal retrieval; Online advertising; Human-centered computing → Social media; Computing methodologies → Computer vision tasks.

**Keywords:** Social Multimedia, Visual Prediction, Popularity Prediction

---

## 1. Introduction

On the ubiquity of social media (e.g., Facebook, Twitter, Flickr, YouTube, etc.), we are able to efficiently explore and share trending news, interesting photos or videos, fresh ideas, and valuable products or services. Social media platforms provide a crucial pathway for understanding and forecasting user preferences or behaviors in the real world. Effectively learning the word-of-mouth of online posts from information oceans is the significant basis for further applications. Notably, Social Media Popularity Prediction (SMPP) is becoming emerging since it focuses on the forecasting task which facilitates various modern digital applications including demand forecasting, personalized advertising, social marketing, and social recommendation, etc. It benefits to enhance user experiences and improve business strategies for the current and future life.

SMP Challenge (Social Media Prediction Challenge) is an annual research challenge that aims to seek novel methods for forecasting problems and improving people's social lives and business scenarios with numerous social multimedia data [29–31]. Meanwhile, the research interests are increased in studying rich social facts and knowledge with multi-modal information (e.g. images, text, video, events, etc.), while social media is now globally ubiquitous and prevalent. Since the activity has been hosted for over 5 years, it attracted lots of participant teams and research explorations. The challenge built up the SMPD (Social Media Prediction Dataset), a large-scale, multimodal social media dataset including about 70K users, 500K online posts with temporal popularity covered over 500 days, user profiles, vision-language metadata, and 756 category tags. In addition, the dataset captured the social media popularity of each online post and records the post timestamps.

Social Media Popularity Prediction aims at predicting the future impact of an online post on a social media [26, 30]. Existing work explored the social media popularity prediction as a time-related prediction problem [16, 25], and formulates popularity by online user attention or interaction (e.g. clicks, visits, reviews). To achieve this goal, the participating teams need to design new algorithms of understanding and learning techniques, and automatically predict by considering post content, future post time, and its multiple multimedia information (as shown in Figure 1) in a time-related dynamic system [17, 23, 36]. So far, the research on social media prediction covered several significant areas of multimedia and artificial intelligence and is closely integrated with computer vision, machine learning, natural language, and human-centered interaction.

---

## 2. Social Media Popularity Prediction

Social Media Popularity Prediction (SMPP), introduced in early-stage works [26, 30], involves analyzing and learning from social media data. In this task, the popularity of online posts, such as photos, videos, or news articles, is influenced by the temporal characteristics of the social media system. These characteristics exhibit complex contexts and patterns, making accurate prediction of temporal popularity more challenging. Considering the changing popularity trends, the objective is to forecast the future impact of social media posts at a particular time before they are shared on the online platform.

The task involves predicting the social media popularity *s* of a new post *v* from a user *u* if it were to be published at a specific time *t*. The popularity score quantifies the level of interactions (such as views, likes, clicks, etc.) the post receives on a social multimedia platform. In this challenge, "viewing count" is considered as a fundamental measure of post popularity, although this definition can be more comprehensive.

### Popularity Normalization

To suppress the large variations among different photos (e.g. view count of different photos varies from zero to millions), a log function [31] is implemented to normalize the value of popularity (distribution shown in Figure 2). The sequence of posts of a user, along with their corresponding timestamps, can be regarded as time-series data. The objective of the SMP Challenge is to create time-series feeds for predicting popularity, using a sequence defined with a specific order of timestamps.

### User-Post Sequence [29]

Suppose there are *n* user-photo pairs and the sharing time of each pair. The user-post sequence can be denoted by:

> S = {(u₁, v₁), (u₂, v₂), ..., (uₙ, vₙ)} with its sharing time order t₁ ≤ t₂ ≤ ... ≤ tₙ.

---

## 3. Social Media Prediction Dataset

Social Media Prediction Dataset (SMPD)¹ is a large-scale benchmark for social multimedia research. The online posts and multimodal information were collected from Flickr, one of the largest photo-sharing social media platforms with over two billion photos monthly [21]. Unlike single-task datasets, SMPD is a multifaceted collection that encompasses diverse contextual information and annotations, supporting multiple research tasks.

It contains over 486K posts from 69K online users. Each social media post has corresponding visual content and textual content information (e.g. posted photos, photo categories, custom tags, temporal and geography information). The post tags were categorized into 756 categories across 11 topics, as shown in Figure 3. The data was collected daily from November 2015 to March 2016, covering a wide range of content types: visual content (e.g. photo and photo categories), textual content (e.g. post title and custom tags), and spatio-temporal content. These settings allow for the exploration of the impact of regions and time zones on online social behavior.

> ¹ http://smp-challenge.com/dataset

### Table 1: SMPD — Statistical Summary of the Dataset

| Metrics | Train | Test |
|---|---|---|
| Number of Posts | 3.05 × 10⁵ | 1.81 × 10⁵ |
| Average Popularity of Posts | 6.41 | 5.12 |
| Popularity STD of Posts | 2.47 | 2.41 |
| Number of users | 3.8 × 10⁴ | 3.1 × 10⁴ |
| **Temporal Coverage of Posts** | 480 days | |
| **Number of custom tags** | 2.5 × 10⁵ | |
| **Number of 1st level categories** | 11 | |
| **Number of 2nd level categories** | 77 | |
| **Number of 3rd level categories** | 668 | |

### 3.1 Visual Content

Users find it easier to reflect their thoughts or emotions through photos/images on social media [2]. The dataset includes 486K posts categorized by 756 selected category keywords via APIs [27]. These keywords are organized into 11 topics ranging from nature, people to animals. Posts sharing the same keyword exhibit visual similarities in their content. Additionally, 668 individual 3rd-level human-crafted categories were generated for the photos of posts, providing detailed and specific categorization for fine-grained classes of posts.

### 3.2 Spatio-temporal Content

**3.2.1 Time.** Popularity prediction of social media posts is a time-sensitive task [10]. The temporal context of posts records user activities, and Flickr provides an uploading time for each submitted post. Most posts in SMPD were uploaded between March 2015 and the creation time of the dataset in 2016. October and December are the most popular months for sharing posts, attributed to the holidays.

**3.2.2 Location.** Location information provides user spatial distribution [35]. About 32K posts include Point of Interest (POI) location information. SMPD offers geo levels ranging from 1 (world-level accuracy) to 16 (street-level accuracy), allowing for a fine-grained understanding of location precision per post.

### 3.3 Textual Content

More than 95% of posts have relative descriptions or titles, providing semantic information for each post.

**Post Title.** Each posted photo has a unique title named by the user. Users utilize an average of 29 words to describe the content of uploaded photos, which helps analyze visual content and relates to popularity.

**Post Tags.** Hashtags help users find relevant content on specific interests or topics, allowing a single post to be labeled with multiple tags — more flexible than traditional topic channel separation. The generated "tag cloud" of collected posts (Figure 4) shows that users prefer to share holiday-related posts.

---

## 4. Evaluation

The combined use of SRC and MAE provides quantitative and objective evaluations of model performance:

- **Ranking Relevance:** measures the ordinal association between ranked predicted popularity scores and actual ones.
- **Prediction Error:** judges the error of the score prediction.

Two metrics are calculated for each submitted model: **Spearman Ranking Correlation (SRC / Spearman's Rho)** and **Mean Absolute Error (MAE)**.

**SRC:**

$$SRC = \frac{1}{k-1}\sum_{i=1}^{k}\left(\frac{P_i - \bar{P}}{\sigma_P}\right)\left(\frac{\hat{P}_i - \bar{\hat{P}}}{\sigma_{\hat{P}}}\right) \tag{1}$$

where *P̄* and *σP* are the mean and variance of the corresponding popularity set.

**MAE:**

$$MAE = \frac{1}{k}\sum_{i=1}^{n}|\hat{P}_i - P_i| \tag{2}$$

The competition's ranking relies on this objective evaluation method: teams are assessed on specific metrics, and their performance on each metric is combined in a balanced manner to determine the final rank.

---

## 5. Methods for the SMP Challenge

Drawing from methodologies implemented by past award-winning teams, the methods used in the competition can be broadly classified into four categories: **Ensemble learning-based**, **Convolutional Neural Network (CNN)-based**, **Recurrent Neural Network (RNN)-based**, and **Attention-based** approaches.

### 5.1 Ensemble Learning

Ensemble learning algorithms combine multiple weak classifiers/sub-classifiers to create a stronger classifier — e.g., bagging, boosting, and bootstrap strategies (SVM [12], LightGBM [15], logistic regression [7], classification trees [19], XGBoost [4]). Most advanced SMP techniques utilize ensemble learning as the final regressor for texture, visual, or fused features. Earlier approaches typically used a single model for fused texture and visual features; more recently, separate texture and visual ensemble models with weighted algorithms have become more prevalent.

### 5.2 Convolutional Neural Networks

CNNs are highly effective for computer vision applications, extracting high-level features from raw input via convolution layers — contributing to achievements in image classification, object detection, and semantic segmentation. Many SMP Challenge works [3, 13, 14, 34] adopted CNNs (notably ResNet-101 [11]) to extract visual information and capture multi-scale visual characteristics from post images.

### 5.3 Recurrent Neural Networks

RNNs are widely used for modeling sequences/time-series data due to their hidden state that retains information from preceding inputs, enabling modeling of intricate temporal dependencies. Some SMP teams [5, 13, 14] leveraged RNN models to capture relevant features from continuous date data, helping predict future post popularity based on historical performance.

### 5.4 Attentions and Transformers

From 2019 to 2023, the SMP Challenge saw active integration of attention algorithms and transformer modules:

- **2019:** Several works used attention-based models — e.g., [9] applied pre-trained BERT to extract 768-dimensional text features, surpassing conventional methods like one-hot encoding and shallow Word2Vec [22] by capturing contextual information.
- **2020:** Early attempts incorporated attention strategies — e.g., [5] combined curriculum learning with transformer models, training on progressively complex samples to extract texture and image features; RoBERTa [20] was employed for textual embeddings.
- **2022:** Most participants leveraged transformer modules for high-dimensional feature extraction — e.g., [6] combined visual and language transformer models with a title-label contrastive learning method to obtain both title-visual and label-visual information.

These approaches increasingly integrate techniques such as aligning visual and textual information and generating additional paired training data, showing promising potential for enhancing accuracy.

As shown in Table 2, the methodology evolution progressed from pre-trained models extracting text features → models extracting both text and image features → fine-tuned models with specialized alignment/contrastive learning. These methods yielded significant performance improvements, with the top-1 team's SRC increasing substantially from 0.59 to an impressive 0.77 — underscoring the effectiveness of attention models in feature extraction for both text and image data.

### Table 2: Baseline Approaches on SMPD

| Method | Regression | SRC | MAE |
|---|---|---|---|
| ResNext-101 [33] | LightGBM | 0.322 | 1.87 |
| BERT (Base) [8] | LightGBM | 0.538 | 1.65 |
| GPT-2 [24] | LightGBM | 0.574 | 1.59 |
| FastText [1] | CatBoost | 0.622 | 1.49 |
| FastText [1] + ResNext [33] | CatBoost | 0.70 | 1.40 |
| Winner2020-A [28] | CatBoost | 0.674 | 1.36 |
| Winner2020-B [18] | CatBoost | 0.704 | 1.37 |
| Winner2022 [32] | CatBoost | 0.71 | 1.24 |

---

## 6. Conclusions

This paper presented an overview of the SMP Challenge and proposed a large-scale social multimedia dataset for real-world prediction challenges. The temporal popularity prediction task was formulated, the proposed dataset was analyzed, and evaluation metrics were defined.

---

## References

1. Piotr Bojanowski, Edouard Grave, Armand Joulin, and Tomas Mikolov. 2017. Enriching word vectors with subword information. *Transactions of the Association for Computational Linguistics* (2017).
2. Spencer Cappallo, Thomas Mensink, and Cees GM Snoek. 2015. Latent Factors of Visual Popularity Prediction. In *Proceedings of ACM International Conference on Multimedia Retrieval*.
3. Junhong Chen, Dayong Liang, Zhanmo Zhu, Xiaojing Zhou, Zihan Ye, and Xiuyun Mo. 2019. Social media popularity prediction based on visual-textual features with xgboost. In *ACM MM*. 2692–2696.
4. Tianqi Chen and Carlos Guestrin. 2016. XGBoost: A Scalable Tree Boosting System. In *ACM SIGKDD*.
5. Weilong Chen, Feng Hong, Chenghao Huang, Shaoliang Zhang, Rui Wang, Ruobing Xie, Feng Xia, Leyu Lin, Yanru Zhang, and Yan Wang. 2020. Curriculum Learning for Wide Multimedia-Based Transformer with Graph Target Detection. In *ACM MM*. 4575–4579.
6. Weilong Chen, Chenghao Huang, Weimin Yuan, Xiaolu Chen, Wenhao Hu, Xinran Zhang, and Yanru Zhang. 2022. Title-and-Tag Contrastive Vision-and-Language Transformer for Social Media Popularity Prediction. In *ACM MM*. 7008–7012.
7. Michael Collins, Robert E Schapire, and Yoram Singer. 2002. Logistic regression, AdaBoost and Bregman distances. *Machine Learning* (2002).
8. Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. 2018. Bert: Pre-training of deep bidirectional transformers for language understanding. *arXiv:1810.04805*.
9. Keyan Ding, Ronggang Wang, and Shiqi Wang. 2019. Social media popularity prediction: A multiple feature fusion approach with deep neural networks. In *ACM MM*. 2682–2686.
10. Nathan Ellering. 2016. What 16 Studies Say About The Best Times To Post On Social Media. [Online].
11. Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. 2016. Deep residual learning for image recognition. In *CVPR*. 770–778.
12. M.A. Hearst, S.T. Dumais, E. Osuna, J. Platt, and B. Scholkopf. 1998. Support vector machines. *IEEE Intelligent Systems and their Applications* (1998).
13. Chih-Chung Hsu, Li-Wei Kang, Chia-Yen Lee, Jun-Yi Lee, Zhong-Xuan Zhang, and Shao-Min Wu. 2019. Popularity prediction of social media based on multi-modal feature mining. In *ACM MM*. 2687–2691.
14. Chih-Chung Hsu, Wen-Hai Tseng, Hao-Ting Yang, Chia-Hsiang Lin, and Chi-Hung Kao. 2020. Rethinking relation between model stacking and recurrent neural networks for social media prediction. In *ACM MM*. 4585–4589.
15. Guolin Ke, Qi Meng, Thomas Finley, Taifeng Wang, Wei Chen, Weidong Ma, Qiwei Ye, and Tie-Yan Liu. 2017. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. In *NeurIPS*.
16. Ryota Kobayashi and Renaud Lambiotte. 2016. TiDeH Time-Dependent Hawkes process for predicting retweet dynamics. *arXiv:1603.09449*.
17. Shoubin Kong, Qiaozhu Mei, Ling Feng, Fei Ye, and Zhe Zhao. 2014. Predicting bursts and popularity of hashtags in real-time. In *ACM SIGIR*. 927–930.
18. Xin Lai, Yihong Zhang, and Wei Zhang. 2020. HyFea: Winning Solution to Social Media Popularity Prediction for Multimedia Grand Challenge 2020. In *ACM MM*. 4565–4569.
19. Andy Liaw, Matthew Wiener, et al. 2002. Classification and regression by randomForest. *R news* (2002), 18–22.
20. Yinhan Liu, Myle Ott, Naman Goyal, Jingfei Du, Mandar Joshi, Danqi Chen, Omer Levy, Mike Lewis, Luke Zettlemoyer, and Veselin Stoyanov. 2019. RoBERTa: A Robustly Optimized BERT Pretraining Approach.
21. Franck Michel. 2019. How many photos are uploaded monthly to Flickr? [Online].
22. Tomas Mikolov, Kai Chen, Greg Corrado, and Jeffrey Dean. 2013. Efficient Estimation of Word Representations in Vector Space.
23. Seth A Myers and Jure Leskovec. 2014. The bursty dynamics of the twitter information network. In *WWW*. 913–924.
24. Alec Radford, Jeffrey Wu, Rewon Child, David Luan, Dario Amodei, Ilya Sutskever, et al. 2019. Language models are unsupervised multitask learners. *OpenAI blog* (2019).
25. Benjamin Shulman, Amit Sharma, and Dan Cosley. 2016. Predictability of Popularity: Gaps between Prediction and Understanding. In *AAAI*.
26. Gabor Szabo and Bernardo A Huberman. 2010. Predicting the popularity of online content. *Commun. ACM* 53, 8 (2010), 80–88.
27. Flickr team. 2019. Flickr API. [Online].
28. Kai Wang, Penghui Wang, Xin Chen, Qiushi Huang, Zhendong Mao, and Yongdong Zhang. 2020. A Feature Generalization Framework for Social Media Popularity Prediction. In *ACM MM*. 4570–4574.
29. Bo Wu, Wen-Huang Cheng, Peiye Liu, Bei Liu, Zhaoyang Zeng, and Jiebo Luo. 2019. SMP Challenge: An Overview of Social Media Prediction Challenge 2019. In *ACM MM*.
30. Bo Wu, Wen-Huang Cheng, Yongdong Zhang, Huang Qiushi, Li Jintao, and Tao Mei. 2017. Sequential Prediction of Social Media Popularity with Deep Temporal Context Networks. In *IJCAI* (Melbourne, Australia).
31. Bo Wu, Tao Mei, Wen-Huang Cheng, and Yongdong Zhang. 2016. Unfolding Temporal Dynamics: Predicting Social Media Popularity Using Multi-scale Temporal Decomposition. In *AAAI* (Phoenix, Arizona).
32. Jianmin Wu, Liming Zhao, Dangwei Li, Chen-Wei Xie, Siyang Sun, and Yun Zheng. 2022. Deeply Exploit Visual and Language Information for Social Media Popularity Prediction. In *ACM MM*.
33. Saining Xie, Ross Girshick, Piotr Dollár, Zhuowen Tu, and Kaiming He. 2017. Aggregated residual transformations for deep neural networks. In *CVPR*.
34. Kele Xu, Zhimin Lin, Jianqiao Zhao, Peicang Shi, Wei Deng, and Huaimin Wang. 2020. Multimodal deep learning for social media popularity prediction with attention mechanism. In *ACM MM*. 4580–4584.
35. Dingqi Yang, Daqing Zhang, and Bingqing Qu. 2016. Participatory Cultural Mapping Based on Collective Behavior Data in Location-Based Social Networks. *ACM Transactions on Intelligent Systems and Technology* 7, 3, Article 30 (Jan. 2016), 30:1–30:23.
36. Jaewon Yang and Jure Leskovec. 2011. Patterns of Temporal Variation in Online Media. In *WSDM*.