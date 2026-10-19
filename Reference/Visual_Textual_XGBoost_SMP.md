---
title: Visual_Textual_XGBoost_SMP
type: note
permalink: rivf-engagement-benchmark/reference/visual-textual-xgboost-smp
---

# Social Media Popularity Prediction Based on Visual-Textual Features with XGBoost

**Junhong Chen*** · **Dayong Liang** · **Zhanmo Zhu** · **Xiaojing Zhou** · **Zihan Ye** · **Xiuyun Mo**
School of Computer Science and Technology, Guangdong University of Technology, China
CSChenJunhong@hotmail.com · 18826411403dy@gmail.com · zhanmozhu@gmail.com · juleenchou@gmail.com · yezh2170@gmail.com · xiuymo@gmail.com

*\* Corresponding author*

*Grand Challenge: Social Media Prediction — MM '19, October 21–25, 2019, Nice, France*
ACM ISBN 978-1-4503-6889-6/19/10 · https://doi.org/10.1145/3343031.3356072

---

## Abstract

Popularity prediction for social media is an efficient way for scientists to explore advanced predictive trends and make better strategic decisions for the future. In this paper, a framework is proposed that uses visual-textual features combined with XGBoost for popularity prediction. More specifically, the framework contains three procedures: visual-textual features extraction, features fusion, and XGBoost regression. To extract the visual-textual data, a one-hot encoder is first adopted to encode the metadata of the posts, and then a word2vec model is applied to produce word embeddings. For the images, a shape descriptor called Hu moment is used to extract visual features. Additionally, user information — e.g. users' followings and users' followers — is exploited to provide extra social features to the regression. After that, the multi-modal features are fused and input directly to XGBoost for popularity prediction. Extensive experiments conducted on the SMPD2019 dataset manifest the effectiveness of the system. Furthermore, the approach achieves 3rd place on the leaderboard of the Grand Challenge in ACM Multimedia 2019.

**Keywords:** Social Media; Visual-Textual Features; XGBoost Regression

---

## 1. Introduction

The task of predicting popularity from social media is a well-studied and challenging problem, which has attracted extensive attention from the multimedia society [1, 2, 3, 4, 5]. By predicting popularity from social media, researchers could better analyze various problems [6, 7] and develop a broad range of applications, such as information retrieval [8, 9], recommendation systems [10, 11], and event detection [12, 13]. On the other hand, analysis of social media (e.g., Flickr, Facebook, Twitter, and Microblog) is conducive to revealing individual preference [14, 15, 16] and public attention, which has great benefit for predicting social trends and making better strategic decisions for the future.

In recent years, quite a few researchers have focused on exploring the correlation between popularity and multimedia. Huang et al. [2] proposed a method that exploits user-related and post-related features for predicting popularity. Cappallo et al. [17] introduced a latent ranking method that considers not only distinctive visual cues in popular images, but also those in unpopular images. Although these approaches have achieved promising results, they bring some restrictions: the first primarily considers metadata of posts and users' information without taking images into account, which cannot effectively predict marvelous pictures with tremendous popularity taken by noteless photographers. The latter method basically predicts popularity by finding visual cues from images, neglecting an important phenomenon — that pictures from famous people always lead to high popularity.

In this paper, a framework is proposed that extracts visual-textual features from social media to predict popularity. The framework contains three procedures: visual-textual features extraction, features fusion, and XGBoost regression. Compared with those who primarily used images, metadata of posts, or users' information alone, the input here is a set of multi-modal data covering images, metadata of posts, and users' information. To extract the textual data, a one-hot encoder is adopted to encode the metadata of posts, and a word2vec model pre-trained on the Google News corpus is applied to produce word embeddings. For images, an effective descriptor called Hu moment is applied to extract invariant moment features.

In addition, user information — e.g. users' followings and users' followers — is exploited to provide extra social features to the regression. After that, the multi-modal features are fused and input to XGBoost for popularity prediction.

The main contributions of this work are summarized as follows:

- A multi-modal approach for predicting social media popularity is proposed, jointly integrating features extraction, features fusion, and XGBoost regression to optimize the entire framework.
- Images and metadata of posts, as well as users' information, are combined to obtain more diverse features, which significantly improves prediction performance.
- Extensive experiments conducted on the Social Media Prediction Dataset manifest that the approach is able to predict social media popularity with high accuracy.

The rest of this paper is organized as follows: Section 2 reviews related work; Section 3 introduces the proposed methods in detail; Section 4 reports experiments; Section 5 draws conclusions.

---

## 2. Related Work

Quite a few studies focus on predicting social media popularity from text-based [18, 19, 20], photo-based [21, 22], and video-based [23, 24] social media platforms. Authors in [25] developed a probabilistic model exploiting a Self-Excited Hawkes Process (SEHP) to characterize and predict the popularity of microblogs. Lin et al. [22] proposed a layer-wise deep stacking (LDS) framework to predict the popularity of posts on a Flickr-like social platform. Zohourian et al. [26] designed a series of experiments using several machine learning algorithms (K-Nearest Neighbor, C4.5, Decision Tree, Random Forest, and Naive Bayes) to predict popularity on an Iranian Instagram dataset. Similarly, Zhu et al. [27] applied random forest and gradient boosting decision tree (GBDT) to predict the popularity of broadcast TV industries based on trend detection. Trzciński et al. [28] used support vector regression with Gaussian radial basis functions to predict the popularity of online videos collected from YouTube and Facebook. However, most of these studies rely on single-modal input, which limits prediction performance to a certain extent.

To improve popularity prediction performance, a majority of works concentrate on extracting effective features. Authors in [29] and [30] investigated that social context and user information benefit popularity prediction. Khosla et al. [31] provided evidence that both low-level image features (e.g., color, LBP, GIST) and content features could better enhance popularity prediction. Gelli et al. [32] captured visual sentiment features to predict a concise popularity score of social images. Wu et al. [21] proposed a time-dynamic approach called Multi-scale Temporal Decomposition (MTD) to automatically learn temporal patterns. Although these methods extracted a variety of distinctive features, few of them proposed combining different modal features for predicting popularity.

---

## 3. Method

An overview of the proposed method is shown in Figure 1. This section first introduces the details of extracting visual-textual features from multi-modal data, then describes fusing the multi-modal features and inputting them into XGBoost regression for predicting popularity.

*Figure 1 (An overview of the framework)* shows the pipeline: Flickr Posts → Textual Feature Extraction (metadata of posts → Word2vec → Semantic features; user's information → Social features) and Visual Feature Extraction (images → Hu Moments → Image features) → Feature Fusion (combining semantic, social, and image features into visual-textual features) → XGBoost Regression → Popularity score.

### 3.1 Visual Features Extraction

Considering that images posted by Flickr's users have a variety of styles and colors, a descriptor called Hu Moments [33] is integrated to extract general features from the images. The descriptor first defines the (p+q) order moment as follows:

$$m_{pq} = \int_{-\infty}^{\infty}\int_{-\infty}^{\infty} x^p y^q f(x,y)\,dx\,dy \quad p,q = 0,1,2,\cdots \tag{1}$$

where *p* and *q* are the orders of the moment. *f(x,y)* is uniquely determined by the moment sequence {mₚq}. Since the moment in Equation 1 may not be invariant when *f(x,y)* changes, central moments and normalized central moments are proposed and defined as follows:

$$\mu_{pq} = \int_{-\infty}^{\infty}\int_{-\infty}^{\infty} (x-\bar{x})^p (y-\bar{y})^q f(x,y)\,dx\,dy \quad p,q = 0,1,2,\cdots \tag{2}$$

where

$$\bar{x} = \frac{m_{10}}{m_{00}}, \quad \bar{y} = \frac{m_{01}}{m_{00}} \tag{3}$$

The normalized central moments are defined as follows:

$$\eta_{pq} = \frac{\mu_{pq}}{\mu_{00}^\gamma} \tag{4}$$

where

$$\gamma = (p+q+2)/2 \quad p+q = 2,3,\cdots \tag{5}$$

Based on the normalized central moments, Hu introduces seven moment invariants, defined as follows:

$$\phi_1 = \eta_{20} + \eta_{02} \tag{6}$$

$$\phi_2 = (\eta_{20} - \eta_{02})^2 + 4\eta_{11}^2 \tag{7}$$

$$\phi_3 = (\eta_{30} - 3\eta_{12})^2 + (3\eta_{21} - \mu_{03})^2 \tag{8}$$

$$\phi_4 = (\eta_{30} + \eta_{12})^2 + (\eta_{21} + \mu_{03})^2 \tag{9}$$

$$\begin{aligned}
\phi_5 = {}&(\eta_{30} - 3\eta_{12})(\eta_{30}+\eta_{12})[(\eta_{30}+\eta_{12})^2 - 3(\eta_{21}+\eta_{03})^2] \\
&+ (3\eta_{21}-\eta_{03})(\eta_{21}+\eta_{03})[3(\eta_{30}+\eta_{12})^2 - (\eta_{21}+\eta_{03})^2]
\end{aligned} \tag{10}$$

$$\begin{aligned}
\phi_6 = {}&(\eta_{20}-\eta_{02})[(\eta_{30}+\eta_{12})^2 - (\eta_{21}+\eta_{03})^2] \\
&+ 4\eta_{11}(\eta_{30}+\eta_{12})(\eta_{21}+\eta_{03})
\end{aligned} \tag{11}$$

$$\begin{aligned}
\phi_7 = {}&(3\eta_{21}-\eta_{03})(\eta_{30}+\eta_{12})[(\eta_{30}+\eta_{12})^2 - 3(\eta_{21}+\eta_{03})^2] \\
&- (\eta_{30}-3\eta_{12})(\eta_{21}+\eta_{03})[3(\eta_{30}+\eta_{12})^2 - (\eta_{21}+\eta_{03})^2]
\end{aligned} \tag{12}$$

The seven moment invariants have the useful property of being unchanged under image rotation, translation, and scaling. Finally, the seven moment invariants are used to represent each of the image features, which are better and faster than using deep neural networks [34].

### 3.2 Textual Features Extraction

The textual features consist of two parts: the metadata of the posts and the user's information. The metadata of the posts contains a mass of feature modalities, including category (e.g., *Uid*, *Pid*, *Category*, *Subcategory*, and *Concept*), tag (e.g., *Title*, *Mediatype*, and *Alltags*), temporal-spatial information (e.g., *Postdate*, *Latitude*, *Longitude*, and *Geoaccuracy*), and supplemental information (e.g., *Pathalias*, *Ispublic*, and *Mediastatus*). The user's information basically consists of two features — users' followings and users' followers — which provide extra social features to the regression. Dealing with this variety of modalities, four strategies are proposed to extract features:

- **Numerical encoding:** directly use the values of the features. Applied to *users' followings* and *users' followers*.
- **Label encoding:** directly convert the label into an integer. Applied to the feature *Uid*.
- **One-hot encoding:** use 1 or 0 to indicate presence or absence of a feature. Applied to *Category*, *Subcategory*, *Concept*, *Ispublic*, *Mediastatus*, and *Mediatype*.
- **Word2vec:** the feature *Alltag* is first encoded via one-hot encoding, and then a word2vec model pre-trained on the Google News corpus [35] is applied to produce word embeddings.

### 3.3 XGBoost Regression

After getting features from images and text respectively, the features are fused by concatenating visual features and textual features into one matrix. After that, XGBoost [36] is adopted to regress the popularity of the social media. XGBoost is a tree ensemble method widely used in classification and regression. Given data:

$$D = \{(x_i, y_i) \mid i = 1, 2, \dots, n, x_i \in \mathbb{R}^m, y_i \in \mathbb{R}\} \tag{13}$$

with *n* labeled examples and *m* features, a tree ensemble method uses *K* additive functions to predict the label, with the result represented by ŷᵢ:

$$\hat{y}_i = \phi(x_i) = \sum_{k=1}^{K} f_k(x_i), \quad \hat{y}_i \in \mathcal{F} \tag{14}$$

where ℱ is the space of regression trees, defined as follows:

$$\mathcal{F} = \{f(x) = \omega_{q(x)}\} \quad (q: \mathbb{R}^m \to T, \; \omega \in \mathbb{R}^T) \tag{15}$$

where *q* represents the structure of each tree with *T* leaves. Each *fₖ* is a regression tree corresponding to an independent tree structure *q* and leaf weights *ω*. To learn the set of functions in the model, XGBoost minimizes the objective function defined in Equation (16):

$$\mathcal{L}(\phi) = \sum_i l(y_i, \hat{y}_i) + \sum_k \Omega(f_k) \tag{16}$$

$$\Omega(f) = \gamma T + \frac{1}{2}\lambda\|\omega\|^2 \tag{17}$$

where *l* is the loss function and Ω(f) is the regularized term used to prevent overfitting and simplify the models. To minimize the objective function, an iterative method is used. Formally, let ŷᵢ^(t) be the prediction of the *i*-th instance at the *t*-th iteration; *fₜ* is added to minimize the following objective function:

$$\mathcal{L}^{(t)} = \sum_{i=1}^n l(y_i, \hat{y}_i^{(t-1)} + f_t(x_i)) + \Omega(f_t) \tag{18}$$

For speeding up the optimization procedure, a second-order approximation is used, and the objective function is changed as follows:

$$\mathcal{L}^{(t)} \simeq \sum_{i=1}^n \left[l(y_i, \hat{y}_i^{(t-1)}) + g_i f_t(x_i) + \frac{1}{2}h_i f_t^2(x_i)\right] + \Omega(f_t) \tag{19}$$

$$g_i = \partial_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)}) \tag{20}$$

$$h_i = \partial^2_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)}) \tag{21}$$

where Equations (20) and (21) are the first and second order gradient statistics on the loss function. Finally, XGBoost minimizes the objective function and outputs the popularity score.

---

## 4. Experiments

### 4.1 Dataset

The Social Media Prediction Dataset (SMPD) is a large social multimedia dataset, containing over 486K social multimedia posts with images, text, contextual data, and rich annotations from 69K users. For the prediction task, the SMP Challenge divides the dataset into training and test sets with a ratio of 2:1. Since the labels of the test set have not been released, 80% of the training set was randomly selected for training and 20% for testing the performance of the framework. In addition, to accurately evaluate performance on the test set, Spearman ranking correlation (Spearman's Rho) and mean absolute error (MAE) are used to verify the experiments.

### 4.2 Comparing with Regression Models

As shown in Table 1, compared with other regression models — Lasso [3], linear regression [37], LightGBM [38], support vector regression [26], random forest [2], and XGBoost [17] — the proposed approach achieves the best performance across all methods. From the experiment results, linear models such as Lasso and LR could not predict popularity accurately. However, tree models like LightGBM and XGBoost achieved remarkable performance on the SMPD, with LightGBM notably achieving competitive performance on the test set.

### Table 1: Experiment results

| Methods | MAE | Spearman's Rho |
|---|---|---|
| SVR | 1.672 | 0.5731 |
| Linear Regression | 1.656 | 0.5815 |
| Lasso | 1.632 | 0.5769 |
| Random Forest | 1.225 | 0.7478 |
| LightGBM | 1.210 | 0.7602 |
| **XGBoost** | **1.195** | **0.7630** |

### 4.3 Effectiveness of Different Features

*Figure 2 (Importance of different features)* — a pie chart breaking down feature importance across: Category, Subcategory, Concept, Alltags, Title, Image, and User.

To reveal the effectiveness of different features extracted from multi-modal data, the importance of the different features is visualized. As shown in Figure 2, the features of *Concept* and *Alltags* are the most important features for predicting popularity, which manifests that the word2vec strategy for processing data is effective.

### 4.4 Performance on Different Combination of Features

As shown in Table 2, a concrete comparison is made with different combinations of features. From the table, it can be observed that user's information has a critical impact on performance, greatly increasing Spearman's Rho up to 0.7598 and reducing MAE to 1.214, compared with metadata of the post alone. The image also plays a certain importance in both Spearman's Rho and MAE. Finally, the combination of visual features and textual features achieves the best result compared to using a single feature type.

### Table 2: Performance on different combination of features

| | Combo 1 | Combo 2 | Combo 3 | Combo 4 |
|---|---|---|---|---|
| Metadata of the post | ✓ | ✓ | ✓ | ✓ |
| Image | | ✓ | | ✓ |
| User's information | | | ✓ | ✓ |
| **MAE** | 1.555 | 1.497 | 1.214 | **1.195** |
| **Spearman's Rho** | 0.5991 | 0.6352 | 0.7598 | **0.7630** |

---

## 5. Conclusions

In this paper, a multi-modal framework is proposed which extracts visual-textual features from social media to predict popularity. The framework first extracts visual features from the images and textual features from the metadata of the post as well as user's information respectively. After that, the multi-modal features are fused and sent to XGBoost for predicting popularity. Extensive experiments conducted on the SMPD2019 dataset achieve the best performance in Spearman's Rho, manifesting the effectiveness of the framework.

---

## Acknowledgments

This work is supported by the National Natural Science Foundation of China (No. 91748107, No. 61703109), and the Guangdong Innovative Research Team Program (No. 2014ZT05G157).

---

## References

1. B. Wu, W. Cheng, Y. Zhang, Q. Huang, J. Li and T. Mei. 2017. Sequential Prediction of Social Media Popularity with Deep Temporal Context Networks. In *IJCAI*, 2017, Melbourne, Australia.
2. F. Huang, J. Chen, Z. Lin, P. Kang and Z. Yang. 2018. Random Forest Exploiting Post-related and User-related Features for Social Media Popularity Prediction. In *ACM MM*, 2018, Seoul, Republic of Korea.
3. Z. Lin, F. Huang, Y. Li, Z. Yang and W. Liu. 2018. A layer-wise deep stacking model for social image popularity prediction. In *World Wide Web-internet & Web Information Systems*, 2018: 1–17.
4. R. Garroppo, A. Mohamed, N. Saverio and D. Maurizio. 2018. A Vocabulary for Growth: Topic Modeling of Content Popularity Evolution. *IEEE Transactions on Multimedia*, 2018, 2683–2692.
5. Gijs, M. Masoud, W. Marcel, R. Robert and V. Willemijn. 2017. A spatio-temporal category representation for brand popularity prediction. In *ICMR*, 2017, 233–241.
6. Z. Yang, Q. Li, W. Liu, Y. Ma and M. Cheng. 2017. Dual Graph Regularized NMF Model for Social Event Detection from Flickr Data. In *WWW Journal*, 2017.
7. Z. Yang, Q. Li, Z. Lu, Y. Ma, Z. Gong and W. Liu. 2017. Dual Structure Constrained Multimodal Feature Coding for Social Event Detection from Flickr Data. *ACM TOIT*, 2017.
8. C. Gan, C. Sun, L. Duan, and B. Gong. 2016. Webly-supervised video recognition by mutually voting for relevant web images and web video frames. In *European Conference on Computer Vision*, 2016, 849–866. Springer, Cham.
9. J. Rao, W. Yang, Y. Zhang, F. Ture, and J. Lin. 2019. Multi-perspective relevance matching with hierarchical convnets for social media search. In *AAAI*, 2019.
10. A. Chakraborty. 2018. Enhanced Contextual Recommendation using Social Media Data. In *International ACM SIGIR Conference on Research & Development in Information Retrieval*, 2018, 1455–1455.
11. S. Madisetty. 2019. Event Recommendation using Social Media. In *IEEE International Conference on Data Engineering*, 2019, 2106–2110.
12. P. Huang, J. Liang, J. Lamare and A. Hauptmann. 2018. Multimodal Filtering of Social Media for Temporal Monitoring and Event Analysis. In *ICMR*, 2018.
13. S. Zhao, Y. Gao, G. Ding and T. Chua. 2018. Real-Time Multimedia Social Event Detection in Microblog. *IEEE Transactions on Cybernetics* 48, 2018, 3218–3231.
14. P. Zhao, J. Jia, Y. An, J. Liang, L. Xie and J. Luo. 2018. Analyzing and Predicting Emoji Usages in Social Media. In *WWW*, 2018.
15. Z. Yu, M. Tian, Z. Wang, B. Guo and T. Mei. 2016. Shop-Type Recommendation Leveraging the Data from Social Media and Location-Based Services. *TKDD*, 2016, 1:1–1:21.
16. M. Mazloom, B. Hendriks and M. Worring. 2017. Multimodal Context-Aware Recommender for Post Popularity Prediction in Social Media. In *Proceedings of the Thematic Workshops of ACM Multimedia 2017*, Oct. 2017.
17. S. Cappallo, T. Mensink and C. Snoek. 2015. Latent Factors of Visual Popularity Prediction. In *ICMR*, 2015.
18. B. Wu, W. Cheng, Y. Zhang and T. Mei. 2016. Time Matters: Multi-scale Temporalization of Social Media Popularity. In *ACM MM*, 2016, Amsterdam, Netherlands.
19. M. Mazloom, I. Pappi and M. Worring. 2018. Category Specific Post Popularity Prediction. In *MMM*, 2018.
20. D. Vilares, M. Alonso and C. Gómez-Rodríguez. 2015. On the usefulness of lexical and syntactic processing in polarity classification of Twitter messages. *JASIST* 66, 2015, 1799–1816.
21. B. Wu, T. Mei, W. Cheng and Y. Zhang. 2016. Unfolding Temporal Dynamics: Predicting Social Media Popularity Using Multi-scale Temporal Decomposition. In *AAAI*, 2016, 272–278.
22. L. Li, R. Situ, J. Gao, Z. Yang and W. Liu. 2017. A Hybrid Model Combining Convolutional Neural Network with XGBoost for Predicting Social Media Popularity. In *ACM Multimedia*, 2017.
23. A. Bielski and T. Trzcinski. 2018. Pay Attention to Virality: Understanding Popularity of Social Media Videos with the Attention Mechanism. In *IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops*, 2018, 2398–23982.
24. P. Jing, Y. Su, L. Nie, X. Bai, J. Liu and M. Wang. 2018. Low-Rank Multi-View Embedding Learning for Micro-Video Popularity Prediction. *IEEE Transactions on Knowledge and Data Engineering* 30, 2018, 1519–1532.
25. P. Bao, H. Shen, X. Jin and X. Cheng. Modeling and Predicting Popularity Dynamics of Microblogs using Self-Excited Hawkes Processes. In *WWW*, 2015.
26. A. Zohourian, H. Sajedi and A. Yavary. 2018. Popularity prediction of images and videos on Instagram. In *International Conference on Web Research*, 2018, 111–117.
27. B. Zhu, G. Cheng and K. Wang. 2017. Big Data Analytics for Program Popularity Prediction in Broadcast TV Industries. *IEEE Access* 5, 2017, 24593–24601.
28. T. Trzciński, and P. Rokita. 2017. Predicting Popularity of Online Videos Using Support Vector Regression. *IEEE Transactions on Multimedia* 19, 2017, 2561–2570.
29. M. Meghawat, S. Yadav, D. Mahata, Y. Yin, R. Shah and R. Zimmermann. 2018. A Multimodal Approach to Predict Social Media Popularity. In *IEEE Conference on Multimedia Information Processing and Retrieval*, 2018, 190–195.
30. K. Wang, M. Bansal and J. Frahm. 2018. Retweet Wars: Tweet Popularity Prediction via Dynamic Multimodal Regression. In *IEEE Winter Conference on Applications of Computer Vision*, 2018, 1842–1851.
31. A. Khosla, A. Sarma and R. Hamid. 2014. What makes an image popular? In *WWW*, 2014.
32. F. Gelli, T. Uricchio, M. Bertini, A. Bimbo and S. Chang. 2015. Image Popularity Prediction in Social Media Using Sentiment and Context Features. In *ACM Multimedia*, 2015.
33. M. Hu. 1962. Visual pattern recognition by moment invariants. *IRE Trans. Information Theory* 8, 1962, 179–187.
34. C. Li, Y. Lu, Q. Mei, D. Wang and S. Pandey. 2015. Click-through Prediction for Advertising in Twitter Timeline. In *KDD*, 2015.
35. T. Mikolov, I. Sutskever, K. Chen, G. Corrado and J. Dean. 2013. Distributed Representations of Words and Phrases and their Compositionality. In *NIPS*, 2013.
36. T. Chen and C. Guestrin. 2016. XGBoost: A Scalable Tree Boosting System. In *KDD*, 2016.
37. J. Lv, W. Liu, M. Zhang, H. Gong, B. Wu and H. Ma. 2017. Multi-feature fusion for predicting social media popularity. In *ACM MM*, 2017, 1883–1888.
38. G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye and T. Liu. 2017. LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems*, 2017, 3149–3157.