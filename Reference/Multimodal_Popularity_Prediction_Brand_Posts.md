---
title: Multimodal_Popularity_Prediction_Brand_Posts
type: note
permalink: rivf-engagement-benchmark/reference/multimodal-popularity-prediction-brand-posts
---

# Multimodal Popularity Prediction of Brand-related Social Media Posts

**Masoud Mazloom**† · **Robert Rietveld**⋆ · **Stevan Rudinac**† · **Marcel Worring**†⋆ · **Willemijn van Dolen**⋆

† Informatics Institute, University of Amsterdam
⋆ Amsterdam Business School, University of Amsterdam

*MM '16, October 15–19, 2016, Amsterdam, Netherlands*
ACM ISBN 978-1-4503-3603-1/16/10 · DOI: http://dx.doi.org/10.1145/2964284.2967210

---

## Abstract

Brand-related user posts on social networks are growing at a staggering rate, where users express their opinions about brands by sharing multimodal posts. However, while some posts become popular, others are ignored. This paper presents an approach for identifying what aspects of posts determine their popularity. The hypothesis is that brand-related posts may be popular due to several cues related to factual information, sentiment, vividness, and entertainment parameters about the brand. This ensemble of cues is called **engagement parameters**. The approach proposes using these parameters for predicting brand-related user post popularity. Experiments on a collection of fast food brand-related user posts crawled from Instagram show that: visual and textual features are complementary in predicting the popularity of a post; predicting popularity using the proposed engagement parameters is more accurate than predicting popularity directly from visual and textual features; and the proposed approach makes it possible to understand what drives post popularity in general as well as isolate the brand-specific drivers.

---

## 1. Introduction

More than ever, social media — where people express their opinions through posts — is reshaping the business and marketing landscape. It has become an invaluable source for companies to understand the engagement of people with their brand or product. Instagram in particular, with its focus on self-expression and engagement, might provide an answer to the question of which aspects make some posts about brands more popular than others. Some of the information to answer this question is explicitly captured in parameters such as the number of likes. The bulk of information, however, is hidden in the text and visual content of the post. To benefit from the abundance of data in posts for understanding brand-related user post popularity, it is necessary to leverage both the explicit information in a post as well as the visual and textual content.

*Figure 1* illustrates the proposal for computing popularity of brand-related posts: a **training** pipeline (post → feature extraction → visual & textual features → extracting engagement parameters → training popularity model, using number of likes as ground truth) and a **prediction** pipeline (post → extracting engagement parameters, e.g. Brand, Product, Face, Sentiment → popularity prediction → popularity score).

Explicit parameters and textual content have been studied extensively to understand the popularity of tweets on Twitter [1, 8] and videos on YouTube [15]. Hong et al. [8] show the importance of retweets for predicting message popularity on Twitter. Bae and Lee [1] found a relation between sentiment and popularity of tweets. Szabo et al. [15] study the popularity of YouTube videos by analyzing social cues, comments, and associated tags. All of these works successfully predict popularity using textual data, but visual content, which also holds a lot of information, is not addressed in these methods.

In recent years, various aspects of predicting the popularity of images have been studied by analyzing data from the photo-sharing site Flickr [3, 6, 9, 12]. Cappallo et al. [3] approach popularity prediction as a retrieval problem and learn a ranker that takes into account the distinctive visual cues in popular and unpopular images. Khosla et al. [9] and McParlane et al. [12] model image popularity by learning regressors on both visual and textual context. Gelli et al. [6] study the effect of visual sentiment features as well as contextual features. These methods demonstrate the potential for predicting popularity of image content. Yet, for images from a photo-sharing site, objective information and aesthetic quality are likely the determining factors for popularity. For Instagram, with its high portion of selfies and other forms of self-expression, different factors may determine popularity, and hence other or additional algorithms may be more appropriate.

The hypothesis is that brand-related user posts may be popular due to several visual and textual cues such as the presence of the logo, products, faces, specific objective content descriptors, and sentiment evoked in the user posts. Therefore, a new brand post popularity detection method is proposed by estimating the factual information, sentiment, vividness, and entertainment parameters of the brand-related post. These aspects are based on frameworks from the context-specific field of Marketing. The correlation between each of these parameters and the number of likes of each post (see Figure 1) provides a measure of predictive quality. Making the parameters contributing to brand post popularity explicit contributes to understanding the drivers of post popularity as well as increasing prediction accuracy.

The contributions of this paper are:

- Being the first to study automatic multimodal brand popularity prediction on Instagram.
- Introducing a new layer of *engagement parameters* inspired by marketing research.
- Revealing which *engagement parameters* are most influential in making brand-related user posts popular and how this varies between brands.

---

## 2. The Proposed Method

This section describes the approach to popularity prediction by engagement parameters: first defining the parameters that play an important role in marketing, then showing how to extract and use them for predicting the popularity of brand-related posts.

### 2.1 Defining Engagement Parameters

The goal is to develop an effective predictive model of post popularity in social media. The hypothesis is that brand-related posts may be popular for several reasons — for example, a marketer analyzing the popularity of McDonald's posts may wonder whether a post is popular because it comes from a famous person, the logo is visible, some brand-specific products are present, or it evokes a certain sentiment. The information needed to answer such questions may be implicitly or explicitly captured in the visual and textual channel of user posts. To study popularity, parameters that are context-specific to Marketing and known from that field to influence popularity must first be identified.

This work is inspired by recent research in the marketing community for predicting the popularity of a post [4, 14]. De Vries et al. [4] consider information, entertainment, and vividness as important sources for predicting brand post popularity. Smith et al. [14] investigate popularity by identifying four parameters in each post: promotional self-presentation, brand centrality, factually informative of the brand, and brand sentiment. These parameters are adapted and combined to define **nine parameters**, *engagement parameters*, which potentially impact the popularity of user-generated brand-related posts:

- **Brand** (brand centrality)
- **Product** (factual information about the brand)
- **Sentiment** (brand sentiment)
- **Image aesthetics** (vividness)
- **Concepts** (information and entertainment)
- **Face** (promotional self-presentation)
- **Person-Product** and **People-Product** (combining Product and Face, which might reveal whether a brand may be perceived as more individual or social)
- **Followers** (number of contacts of the given user, considered as a parameter with a direct effect on popularity)

Different from [4, 14], which rely on manual classification for extracting drivers of image popularity, this approach proposes to automatically detect the parameters that drive post popularity and effectively incorporate them into a model for popularity prediction of brand-related posts.

### 2.2 Extracting Engagement Parameters

To detect the existence of engagement parameters in user posts, their visual and text content is analyzed. For detecting the presence of a Brand, Face(s), and Product(s) in the image of each post, the Google Vision API is used.

- **Brand:** Binary indication of the Brand logo presence.
- **Face(s):** The number of detected faces.
- **Product:** To assess whether a Product is present in an image, the top 10 labels extracted by Google Vision API (based on confidence score) are used. Each label corresponds to an entry in Freebase. A label is considered a Product of the fast food restaurant if an entry was found in the food or dish category of Freebase. A Product is considered present in the image if at least one match was found.
- **Person-Product:** Binary indication of the coincidence of exactly one Face and Product.
- **People-Product:** The value of this parameter is 1 if there are 2 or more Faces and Product in the image.
- **Sentiment:** Detected via late fusion of Visual-Sentiment and Textual-Sentiment. Visual-Sentiment is determined similarly to [6], using Sentibank detectors [2]. The ontology consists of a collection of 1,200 Adjective-Noun-Pairs (ANP), so each image is represented with a 1,200-dimensional vector where each dimension shows the probability of the ANP being present in the image. Textual-Sentiment is determined by analyzing text from hashtags, captions, and comments associated with the images; SentiStrength [17] is deployed (for consistency with [2]) to generate positive (ranging from 1 to 5) and negative (ranging from -1 to -5) sentiment scores.
- **Image aesthetics:** There are 42 filters in Instagram which users can apply before sharing images. Information about the filters applied is extracted from the contextual metadata of the post into a 42-dimensional binary vector.
- **Concepts:** Convolutional neural network features, initially proposed in [16] and trained to identify 15,293 ImageNet [5] concept categories (for which at least 200 positive examples are available), are extracted. Similar to [10, 11], the image of each post is represented by the 15,293-dimensional output of the network's softmax layer.
- **Followers:** The number of contacts of the given user.

### 2.3 Post Popularity Measurement

Similar to [6, 9], post popularity prediction is treated as a ranking problem. The measure of post popularity used is the number of likes it received. The number of likes follows a power law distribution, where the majority of posts receive little or no likes and a minority receive a high number of likes. To deal with this large variation, a log function is applied to make it resemble a Gaussian distribution.

To predict post popularity, L2 regularized L2 loss Support Vector Regression (SVR) from the LIBLINEAR package is used. A popularity model is trained on the training set and used to predict the popularity of a post at test time (see Figure 1). To find the optimal value of the regularization parameter C of SVM, 5-fold cross-validation is performed for C ∈ {0.001, 0.1, 1, 10, 100}.

---

## 3. Experimental Setup

**Dataset:** The effectiveness of the proposed approach for post popularity prediction is investigated on an Instagram dataset. As mentioned in [7], the fast food category is one of the most popular categories on Instagram. Since the interest is in analyzing brands, the six most popular fast food brands based on annual revenue from 2014 are selected: **McDonald's, Burger King, Culver's, Wendy's, Sonic Drive In,** and **Jack In The Box**. A dataset was created by crawling 75,000 user-posts related to these six categories.

To explore the effect of engagement parameters on all user posts or in a specific brand category, two different settings are defined:

- **Category-mix:** The whole dataset is used to build a general model for popularity prediction.
- **Category-specific:** Training and evaluation are performed independently for each brand category.

In both settings, the data is split randomly into two halves — one for training, one for testing — with performance averaged over 10 random splits to ensure consistency.

**Baseline features:**

*Visual features* — As low-level visual features, CNN-Pool5, the 1024-dimensional features from pooling the last fully connected layer of the Deep Net in [16], is used. Concepts and Visual-Sentiment (explained in Section 2.2) are used as high-level features.

*Textual features* — Three different representations based on tags added to the posts: **Term-based**, a sparse binary representation with a length of 22,110 (equal to the number of unique tags in the dataset), where only elements corresponding to the post's tags are set to one; **W2V**, a state-of-the-art word embedding method — a deep neural network trained on over a billion Google news documents [13] — used to compute a 300-dimensional vector by mapping each tag to its word2vec representation, with average pooling used to obtain the final 300-dimension representation of the post; and **Textual-Sentiment** as explained in Section 2.2.

**Evaluation metric:** After predicting the popularity of each post at test time, Spearman's rank correlation between the prediction and ground truth is computed, returning a value between [-1, 1], where a value close to 1 corresponds to perfect correlation.

### 3.1 Experiments

**Experiment 1: Effect of multimodal features on post popularity.** This experiment evaluates the effect of different baseline features on predicting popularity of a post in Category-mix and Category-specific datasets. In the Category-specific setting, the average rank correlation score of all six brand categories is reported. The effect of combining Visual features (*Visual-Combi*) and Textual features (*Textual-Combi*) by average pooling in a late fusion scenario is also reported, as well as the result of combining Visual-combi and Textual-combi, denoted *Visual-Textual-combi*.

**Experiment 2: Effect of the engagement parameters on post popularity.** This experiment evaluates the post popularity prediction accuracy of the proposed engagement parameters on both settings of the dataset, attempting to quantify the extent to which individual engagement parameters impact popularity. By average pooling the rank of each post at test time, *Late-fusion* results are produced. For a fair comparison with baseline features, the follower parameter is not considered in the rank aggregation.

**Experiment 3: Analysis of the engagement parameters on the popularity of each category.** This experiment analyzes the effect of each engagement parameter on the popularity of brand-related posts in the Category-specific setting, aiming to understand which parameters make a brand more popular and the difference between the popularity of different brand categories. By analyzing the engagement parameters on brand-related posts, brands are divided into four categories: **Brand-based, Product-based, Social-based,** and **Individual-based**, based on which parameter has the highest influence on brand popularity — the presence of Brand identity (e.g., a logo), Product (e.g., fries or burger), People, and Person.

---

## 4. Results

### Experiment 1: Effect of multimodal features on post popularity

### Table 1: Analysis of different visual and textual features on brand-related post popularity prediction

| | **Visual features** | | | Feature fusion | Multimodal fusion |
|---|---|---|---|---|---|
| Datasets | CNN-Pool5 | ConceptVec-15k | Visual-Sentiment | Visual-Combi | Visual-Textual-Combi |
| Category-mix | 0.201 | 0.187 | 0.224 | 0.233 | *see below* |
| Category-specific | 0.220 | 0.196 | 0.264 | 0.270 | *see below* |

| | **Textual features** | | | Feature fusion | Multimodal fusion |
|---|---|---|---|---|---|
| Datasets | W2V | Textual-Sentiment | Term-based | Textual-Combi | Visual-Textual-Combi |
| Category-mix | 0.184 | 0.206 | 0.191 | 0.231 | 0.252 |
| Category-specific | 0.217 | 0.241 | 0.220 | 0.250 | 0.290 |

The rank correlation performance using Visual-Combi reaches 0.233 and 0.270 in Category-mix and Category-specific respectively. In both settings, the best visual feature is Visual-Sentiment, demonstrating that sentiment captured in the visual content of an image has a high impact on post popularity. Using Textual-Combi, results reach 0.231 and 0.250 on Category-mix and Category-specific respectively. To investigate whether visual and textual features are complementary, Visual-Combi and Textual-Combi were also combined in a late fusion fashion — the result shows they are indeed complementary, reaching 0.252 and 0.290 rank correlation accuracy on Category-mix and Category-specific.

The results of Experiment 1, in general, confirm the importance of using both visual and textual features for predicting the popularity of a post in social media.

### Experiment 2: Effect of the engagement parameters on post popularity

### Table 2: The result of the proposal for post popularity detection

| Datasets | Brand | Product | Sentiment | Face | Concepts | Image aesthetics | Person-Product | People-Product | Follower | Late-fusion without Follower |
|---|---|---|---|---|---|---|---|---|---|---|
| Category-mix | 0.322 | 0.263 | 0.305 | 0.321 | 0.187 | 0.192 | 0.382 | 0.401 | 0.542 | 0.441 |
| Category-specific | 0.361 | 0.293 | 0.335 | 0.375 | 0.196 | 0.203 | 0.414 | 0.425 | 0.555 | 0.462 |

The results demonstrate that the proposed approach has a positive effect on predicting popularity of posts: using the existence of a Brand results in 0.322 and 0.361 rank correlation accuracy on Category-mix and Category-specific respectively. Considering only the existence of a Face results in 0.321 and 0.375 in both settings. Post popularity prediction by Person-Product and People-Product in both settings show the effectiveness of these variables compared to considering Face and Product separately — fast food brand-related posts showing one person or people with products are more attractive and will likely get a higher number of likes. Fusing the rank correlation scores of the engagement parameters on each post by the average operator, the result reaches 0.441 and 0.462 popularity detection accuracy in Category-mix and Category-specific settings.

The results show a significant improvement in post popularity prediction against the baseline features — improving by a factor of two: 0.441 versus 0.252 on Category-mix, and 0.462 versus 0.290 on Category-specific (compared against Visual-Textual-combi, the best performing baseline from Experiment 1). This shows that for predicting the popularity of brand-related posts, considering visual and textual features alone is not sufficient — post popularity prediction accuracy profits from using engagement parameters, which incorporate the correlation of different parameters with the popularity of posts.

### Experiment 3: Analysis of the engagement parameters on the popularity of each category

*Figure 2 (Result of engagement parameters in prediction of brand post popularity for all six categories)* — a scatter plot showing rank correlation values across engagement parameters (Brand, Product, Face, Sentiment, Person-Product, People-Product, Image aesthetics, Concepts, Late-fusion) for six brands (Burger King, Culver's, Jack In The Box, Sonic Drive In, Wendy's, McDonald's).

The rank correlation of late fusion over all engagement parameters reaches 0.520, 0.450, 0.424, 0.451, 0.421, and 0.511 for brand categories Burger King, Culver's, Jack In The Box, Sonic Drive In, Wendy's, and McDonald's respectively. Focusing on the correlation of the Brand parameter with the popularity of each category, for McDonald's and Burger King the existence of the brand logo in user posts is more important compared to the other brands — suggesting these two categories are more Brand-based, compared with Culver's and Jack In The Box, which are Product-based. The existence of Face in all brand categories has a high impact on post popularity, particularly high when combined with the Product parameter. The correlation score between the People-Product parameter and the popularity of Burger King, Culver's, Jack In The Box, Wendy's, and McDonald's shows the value of the social and cultural aspects of the brands — posts for these brands show that users tend to enthusiastically socialize while consuming their product. On the other hand, the comparison of the rank correlation score of Person-Product and People-Product on Sonic Drive In shows the user's individual relationship with the product.

The results show that this approach is able to differentiate between the popularity of brands by analyzing the effect of engagement parameters on brand-related user posts.

---

## 5. Conclusion

This paper studies the drivers behind popularity of brand-related social media posts. Different from existing work, which simply models the popularity of a post directly from visual and text features, this approach extracts a set of parameters known to influence post popularity based on research frameworks in the field of Marketing, and directly embeds them into the post popularity prediction model. The proposed engagement parameters capture a number of factors of critical importance for studying the popularity of multimodal posts in a marketing setting. The performance of this proposal is evaluated by conducting a set of experiments on a collection of brand-related Instagram posts. The results show that popularity prediction using the engagement parameters outperforms direct modelling of popularity using visual and text features by up to a factor of two. The engagement parameters — such as the existence of brand logo, sentiment, and image aesthetics — all play an important role in predicting post popularity. Moreover, the results show that utilizing the engagement parameters gives the ability not only to better predict the popularity of a post, but also to highlight the properties specific to each brand category.

---

## Acknowledgments

This research is supported by the Amsterdam Academic Alliance Data Science (AAA-DS) Program Award to the UvA and VU Universities.

---

## References

1. Y. Bae and H. Lee. Sentiment analysis of twitter audiences: Measuring the positive or negative influence of popular twitterers. *J. Am. Soc. Inf. Sci. Technol.*, 63(12):2521–2535, 2012.
2. D. Borth, R. Ji, T. Chen, T. Breuel, and S.-F. Chang. Large-scale visual sentiment ontology and detectors using adjective noun pairs. In *MM*, 2013.
3. S. Cappallo, T. Mensink, and C. Snoek. Latent factors of visual popularity prediction. In *ICMR*, 2015.
4. L. de Vries, S. Gensler, and P. S. H. Leeflang. Popularity of brand posts on brand fan pages: An investigation of the effects of social media marketing. *Journal of Interactive Marketing*, 26(2), 2012.
5. J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and L. Fei-Fei. ImageNet: A Large-Scale Hierarchical Image Database. In *CVPR*, 2009.
6. F. Gelli, T. Uricchio, M. Bertini, A. Del Bimbo, and S.-F. Chang. Image popularity prediction in social media using sentiment and context features. In *MM*, 2015.
7. K. Ginsberg. Instabranding: Shaping the personalities of the top food brands on instagram. *EJURC*, 6(1):78–91, 2015.
8. L. Hong, O. Dan, and B. D. Davison. Predicting popular messages in twitter. In *WWW*, 2011.
9. A. Khosla, A. Das Sarma, and R. Hamid. What makes an image popular? In *WWW*, 2014.
10. M. Mazloom, A. Habibian, D. Liu, C. G. M. Snoek, and S.-F. Chang. Encoding concept prototypes for video event detection and summarization. In *ICMR*, 2015.
11. M. Mazloom, X. Li, and C. G. M. Snoek. Tagbook: A semantic video representation without supervision for event detection. *TMM*, 18(7):1378–1388, 2016.
12. P. J. McParlane, Y. Moshfeghi, and J. M. Jose. Nobody comes here anymore, it's too crowded; predicting image popularity on flickr. In *ICMR*, 2014.
13. T. Mikolov, I. Sutskever, K. Chen, G. S. Corrado, and J. Dean. Distributed representations of words and phrases and their compositionality. In *NIPS*, 2013.
14. A. Smith, E. Fischer, and C. Yongjian. How does brand-related user-generated content differ across youtube, facebook, and twitter? *Journal of Interactive Marketing*, 26(2), 2012.
15. G. Szabo and B. A. Huberman. Predicting the popularity of online content. *Commun. ACM*, 53(8):80–88, 2010.
16. C. Szegedy, W. Liu, Y. Jia, P. Sermanet, S. Reed, D. Anguelov, D. Erhan, V. Vanhoucke, and A. Rabinovich. Going deeper with convolutions. In *CVPR*, 2015.
17. M. Thelwall, K. Buckley, G. Paltoglou, D. Cai, and A. Kappas. Sentiment in short strength detection informal text. *J. Am. Soc. Inf. Sci. Technol.*, 61(12), 2010.