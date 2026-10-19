---
title: Bielski_Trzcinski_markdown
type: note
permalink: rivf-engagement-benchmark/reference/bielski-trzcinski-markdown
---

# Understanding Multimodal Popularity Prediction of Social Media Videos With Self-Attention

**Authors:** Adam Bielski; Tomasz Trzciński

**Published in:** IEEE Access, Volume 6, 2018, pp. 74277–74287

**DOI:** https://doi.org/10.1109/ACCESS.2018.2884831

---

<!-- Page 1 -->

Publikacja / Publication Understanding Multimodal Popularity Prediction of Social Media Videos With Self-Attention Autorzy / authors Bielski Adam, Trzciński Tomasz DOI wersji wydawcy / Published version DOI

https://doi.org/10.1109/ACCESS.2018.2884831

Adres publikacji w Repozytorium URL / Publication address in Repository

https://repo.pw.edu.pl/info/article/WUTdddb8b33f197495883c6b904181f5a08/

Data opublikowania w Repozytorium / Deposited in Repository on 2023-11-14 Cytuj / Cite Bielski A., i Trzciński T., Understanding Multimodal Popularity Prediction of Social Media Videos With Self-Attention, „IEEE Access”, 2018, t.6, s. 74277– 74287 .

<!-- Page 2 -->

Received November 16, 2018, accepted November 26, 2018, date of publication December 4, 2018, date of current version December 27, 2018.

Digital Object Identifier 10.1109/ACCESS.2018.2884831 Understanding Multimodal Popularity Prediction of Social Media Videos With Self-Attention ADAM BIELSKI 1 AND TOMASZ TRZCINSKI 1,2, (Member, IEEE) 1Tooploox, 02-736 Warsaw, Poland 2Institute of Computer Science, Warsaw University of Technology, 00-665 Warsaw, Poland Corresponding author: Tomasz Trzcinski (t.trzcinski@ii.pw.edu.pl) This work was supported by the Dean of the Faculty of Electronics and Information Technology, Warsaw University of Technology, under Project II/2015/GD/1.

ABSTRACT Predicting popularity of social media videos before they are published is a challenging task,

mainly due to the complexity of content distribution network as well as the number of factors that play a part in this process. As solving this task provides tremendous help for media content creators, many successful methods were proposed to solve this problem with machine learning. In this work, we change the viewpoint and postulate that it is not only the predicted popularity that matters but also, maybe even more importantly, understanding of how individual parts inﬂuence the ﬁnal popularity score. To that end, we propose to combine the Grad-CAM visualization method that allows to visualize spatial relevance to popularity with a soft self-attention mechanism to weight the relative importance of frames in time domain.

Our preliminary results show that this approach allows for more intuitive interpretation of the content impact on video popularity while achieving competitive results in terms of prediction accuracy.

INDEX TERMS Computer vision, popularity prediction, social media, machine learning.

## I. Introduction

Multiple factors render popularity prediction of social media content a challenging task, including propagation patterns, social graph of users and interestingness of content. Solving this problem has multiple applications for modern social media video creators and publishers. An accurate prediction of a video’s popularity gives a helpful feedback while creating the video on a given topic and helps choose appropriate ways to promote it. Moreover, it enables more efﬁcient caching and network optimization [1]. Current methods for online content popularity analysis focus mostly on determining its future popularity [2]–[5]. For instance, [2] and [6] use visual cues to predict the popularity of online images. References [7]–[9] use machine learning methods, such as Support Vector Regression and recurrent neural networks, applied to visual and textual cues to predict the popularity of social media videos. Reference [3] combines cues from different modalities for the same purpose. Although popularity prediction is an important problem, we believe that it does not address all the challenges faced by online video creators. More precisely, predicting popularity does not allow to answer the question of many creators: how a given frame or title word contributes to the popularity of the video? Even though correlation does not mean causality, this kind of analysis allows to understand the importance of a given piece of content and prioritize the creation efforts accordingly.

In this paper, we outline a fundamentally different approach to online video popularity analysis that allows social media creators both to predict video popularity as well as to understand the impact of its headline or video frames on the future popularity. To that end, we propose to use a self-attention based model and gradient-weighted class activation maps [10], inspired by the recent successes of the attention mechanism in other domains [11]–[13]. Although some works focused on understanding the inﬂuence of image parts on its popularity [2], [14], our method addresses videos, not images, and exploits the temporal characteristics of video clips through the self-attention mechanism. The main contribution of this paper is improving interpretability of end-toend popularity prediction methods by weighting Grad-CAM results of sequential input (such as frames) with self-attention mechanism. Thanks to this approach we are able to create spatio-temporal heatmaps indicating parts of video frames contributing to popularity, which can be used as a valuable feedback for online video creators.

The remainder of this paper is organized as follows: after a brief overview of the related work, we deﬁne the problem of popularity prediction and describe our architecture that 2169-3536 2018 IEEE. Translations and content mining are permitted for academic research only.

Personal use is also permitted, but republication/redistribution requires IEEE permission.

See http://www.ieee.org/publications_standards/publications/rights/index.html for more information.

<!-- Page 3 -->

can give interpretable results. We then evaluate our method against the state of the art and present sample visualizations we can obtain with our model. Lastly, we conclude the paper with ﬁnal word and future research.

## II. Related Work

Popularity prediction of online content has gained a lot of attention within the research community due to the ubiquity of Internet and a stunning increase in the number of its users [4], [15], [16]. In the early works, the researchers have mostly focused on analyzing the user-access patterns [17], [18] and their relation to content popularity and the distribution of online video content [18]. With the proliferation of social networks, most notably Facebook, YouTube and Twitter, many works have focused on modeling the life of the content created and shared by network users.

Notwithstanding the differences across different platforms and the speciﬁcity of the content shared there, the popularity evolution patterns remain similar, be it for textual information [19] or video content [5]. For all of these content types, the content popularity, measured in number of tweets, likes or shares, exhibit highly skewed distribution and can be modeled, e.g. with log-normal distribution [20], which justiﬁes the reasoning behind the normalization method used in this paper. More recently, several works have focused on investigating various aspects of online video popularity, such as prediction of the peak popularity time [21] or identifying popularity evolution patterns [15], [22], [23]. Nevertheless, most, if not all, of the proposed approaches emphasize the importance of the early evolution patterns [4], [15], [24] or the characteristics of social network [25] in the task of online content popularity prediction. None of the above works, however, considers using visual information for popularity prediction, while the method proposed in this paper relies on visual and textual cues.

The ﬁrst attempt to use visual cues in the context of popularity prediction is the work of [2], where the authors address the problem of popularity prediction for online images available on Flickr. Using a dataset of over 2 million images, the authors train a set of Support Vector Machines using visual features such as image color histogram or outputs of a penultimate layer of a pre-trained deep neural network and apply them in the context of popularity prediction. Following this methodology, we use recently proposed neural network architectures for the purpose of video popularity prediction based on visual cues only.

Forecasting popularity of news articles was especially well studied in the context of Twitter - a social media platform designed speciﬁcally for sharing textual data [26]–[28]. Not only did the previous works focus on the prediction part, but also on modeling message propagation within the network [29]. However, most of the works were focused on analyzing the social interactions between the users and the characteristics of so-called social graph of users’ connections, rather than on the textual features. The work of [28] fuses information of text content, user and time series. Contrary to

**FIGURE 1. Sample social media video frames and its headline with**

visualized importance of their parts on predicted video popularity. The top row shows 5 consecutive frames of a social media video with their attention weights above. We use those weights to scale the magnitudes of Grad-CAM [10] heatmaps when visualizing the importance of video elements on the popularity score. The bottom row shows the frame with the highest attention weight (left) with its popularity importance visualization (right). For the headline text darker color corresponds to higher importance. those approaches, in this paper we base our predictions using only textual features of the video title and examine how they complement image modality. We also validate our proposed method on one dataset collected using a different social media platform, namely Facebook.

Content-based popularity prediction of social media content has gained a lot of attention due to its constantly increasing consumption. Deza and Parikh [6] predict image virality using low-level image features and relative attributes.

In [7] and [8], they analyze social media video popularity prediction using SVR and recurrent neural networks. Headline alone is used for popularity prediction in [9]. In [3] they use multimodal clues to predict popularity of micro-videos, in [30] multimodal approaches are applied to Flickr images dataset. Almgren et al. [31] exploit social context and textual description of images to predict popularity of Instagram posts. Zhang et al. [32] fuse visual, textual and user information and use attention for multimodal popularity prediction of Flickr images. In the work of [14] saliency maps are produced to localize viral parts of image. In contrast, our model is able to process multiple video frames and a headline and ﬁnd parts contributing to popularity in both image and text modalities.

## III. Method

In this section, we describe our method for popularity prediction of online videos that uses image and text modality.

We ﬁrst deﬁne the popularity prediction problem and then present the details of the deep neural network model that attempts to solve it. Finally, we propose methods to visualize parts of text and image in spatio-temporal domain that help interpret what contributes to video’s popularity, which is our main contribution.

<!-- Page 4 -->

### A. PROBLEM

First we need to deﬁne when the video is considered popular.

We use number of views of a given social media video to obtain a proxy for its popularity. To account for video’s audience and reduce the effect of increased view count of videos published by a more popular publisher, we normalize the number of views by number of followers of a page where the video was published. We then apply a log transform to deal with large variation and skewness of view count distribution; we present details of this process in section IV-B. Our ground truth popularity score for a video is then deﬁned as:

```text
popularity score = log2
```

 viewcount + 1 number of publisher’s followers  (1) We then split the distribution of popularity score in two equal bins based on its median value. For each video we assign a label 0 −unpopular, if its ground truth popularity score is lower than for half of all videos or 1 −popular if it’s popularity score is greater than most, following [33] where the authors analyze the popularity of fashion images and [34], where the goal is to predict popularity of selﬁes.

We then cast the problem of video popularity prediction as a binary classiﬁcation task. We do this to mitigate the negative effect of noisy distribution of views, which is determined by more factors than image and text modalities analyzed in this work. Moreover, prediction of the exact number of views is not necessary for most applications of popularity prediction.

Let us deﬁne a set of N samples {xi, li}N

```text
i=1, where xi is a
```

video and li ∈{0, 1} is a corresponding popularity label equal to 1, if a video becomes popular after publication and 0 if not, assigned as described above. We aim to train a classiﬁer C that given a text description and a set of video frames assigns the sample with a predicted score - probability of belonging

```text
to the popular class 1, ˆl = fC(x, θ), where θ is a set of
```

parameters of a classiﬁer C. Our goal is to ﬁnd the solution of the corresponding objective function: min

```text
θ
```

N X

```text
i=1
```

 li log(ˆli) + (1 −li) log(1 −ˆli)  (2) which is a cross-entropy function that can be optimized using various strategies, e.g. deep neural networks as we show next.

### B. FRAME-BASED POPULARITY PREDICTION WITH

SELF-ATTENTION A sequence of frames can be used to represent visual modality of a video. To that end, we extract a set of 18 evenly distributed frames from the ﬁrst 6 seconds of a video for further processing.1 We use a 2048-dimensional output of penultimate layer of the ResNet50 [35] network pretrained on the ImageNet dataset [36] to get a high-level image representation for each frame. To obtain a compact representation 1We use the ﬁrst seconds of a video as this is how Facebook counts views, but we can extend our method to longer videos through sampling. from a sequence of ImageNet feature vectors (xf j )18

```text
j=1, we train
```

a two-layer neural network with self-attention mechanism (similar to [12] and [13]) that allows to learn to focus on the most relevant elements in a sequence, as illustrated in Fig. 2.

The ﬁnal video embedding is a weighted average of frame embeddings, with frame weights obtained with attention.

Thanks to attention the network is able to learn which frames from the sequence contribute the most to the video embedding that is used to predict popularity.

**FIGURE 2. General scheme of a self-attention mechanism applied to a**

sequence of vectors. Each vector in a sequence is processed by the same network, producing coefficients indicating importance.

To be more speciﬁc, video embedding v is computed in the following way. First, a higher level frame representation qi is computed on a sequence of feature vectors.

```text
qi = max (0, Wqxf
```

i + bq) (3) Video embedding is computed as a weighted average of frame representations.

```text
v =
```

N X

```text
i=1
```

```text
αiqi
```

(4)

```text
Weights αi are computed with a self-attention mechanism
```

implemented as a two-layer neural network.

```text
ui = tanh(Wuqi + bu)
```

(5)

```text
ai = Waui + ba
```

(6)

```text
αi =
```

```text
exp(ai)
```

PN

```text
j=1 exp(aj)
```

(7) Values ai are scalars, and Wa can be interpreted as a trainable high level representation of the most informative vector in ui space. Vectors ui that are similar to Wa (resulting

```text
in great dot product value Waui) produce higher weights αi
```

for frame vectors qi.

On top of the video embedding v we add one last fullyconnected layer with one output unit and sigmoid activation

<!-- Page 5 -->

function that outputs probability ˆl of video belonging to the popular class. The model is trained to minimize cross-entropy loss (eq. 2). The architecture for popularity prediction with self-attention is illustrated in Fig. 3.

**FIGURE 3. Network architecture for training video embedding with a**

self-attention mechanism.

### C. HEADLINE POPULARITY PREDICTION WITH

ATTENTION-BASED BI-DIRECTIONAL RECURRENT NETWORK Videos posted on social media are usually posted with a short text description that can be thought of as a variable length sequence of words. We use pretrained GloVe [37] word vectors as word representations. Each text is represented as a sequence of word vectors (wt)N

```text
t=1. To deal with variable
```

length sequences, we use a bidirectional LSTM network to obtain a ﬁxed-sized representation. The choice of features and network architecture is motivated by experiments in [9].

Moreover, we use a self-attention mechanism (Fig. 2) on hidden states to allow the network to learn the importance of each word in a given context, similarly to [12] and [13].

The bidirectional LSTM consists of forward LSTM processing vectors from w1 to wN and backward LSTM processing vectors from wN to w1. −→

```text
ht = −−−→
```

LSTM(xt), t ∈[1, N] (8) ←−

```text
ht = ←−−−
```

LSTM(xt), t ∈[N, 1] (9) Each word is described by concatenated hidden state vectors from both LSTM directions, which describe the word in its context.

```text
ht = [−→
```

ht T , ←− ht T ]T (10) The ﬁnal text representation d is a weighted average of context vectors.

```text
d =
```

N X

```text
t=1
```

```text
βtht
```

(11)

```text
Weights βt are obtained using a self-attention mechanism,
```

```text
similarly to αi for video popularity in section III-B. Similarly
```

to video embedding, we use the text representation d to predict popularity class and train the model to minimize cross-entropy loss (eq. 2) The architecture for obtaining a headline embedding used for popularity prediction is illustrated in Fig. 4.

**FIGURE 4. Network architecture for training text embedding with a**

self-attention mechanism.

### D. MULTIMODAL POPULARITY PREDICTION

Having trained separate models for popularity prediction using video and text modalities, we use them to obtain a multimodal popularity prediction. We explored three different approaches for modality fusion, inspired by works of [38] and [39]: mean of scores, logistic regression on scores and learning joint representation from the concatenation of embeddings, which we describe in details in the following sections.

#### 1) LATE FUSION WITH MEAN OF SCORES

Let ˆlV i , ˆlT i be popularity scores of i-th sample obtained from video frames and text models respectively. We perform the simplest non-parametric fusion of scores by taking a mean

<!-- Page 6 -->

value from different modalities. ˆlavg i

```text
= 1
```

2(ˆlV i + ˆlT i ) (12)

#### 2) LATE FUSION WITH LOGISTIC REGRESSION

To take into account an unequal inﬂuence of modalities, we train a logistic regression model on top of scores ˆlV i and ˆlT i using ground truth labels li. A new popularity score is given by ˆlLR i

```text
=
```

1

```text
1 + exp(bLR + wV
```

LRˆlV i + wT LRˆlT i ) (13)

#### 3) FUSION IN EMBEDDING SPACE

High level video and text representations (v and d respectively) can be used to model multimodal video popularity space. We concatenate these embeddings (eq. 14) and use them to train a two layer neural network.

```text
z = [vT , dT ]T
```

(14)

```text
z′ = max(0, Wz′z + bz′)
```

(15)

```text
ˆlmulti = σ(Wlz′ + bl)
```

(16) The intermediate representation z′ (eq. 15) captures information from both image and text modalities that contribute to video popularity score

### E. VISUALIZATIONS

While the popularity prediction score can help decide whether a video is worth publishing or promoting on a social media site, it doesn’t give any clues why such a prediction was made. We propose to use our multimodal model to visualize how each modality contributes to predicted popularity score. Being able to interpret which parts of a video or text description are relevant to popularity can help video editors understand and modify their content to better appeal to make their content more attractive.

For the visual modality, we use Grad-CAM [10] to generate heatmaps indicating the regions that contribute to popularity in each frame. Let A ∈RK×K×F be the output of the last convolutional layer in ResNet50 network for a given frame.

We ﬁrst compute gradient of a popularity score ˆl with respect to the feature maps Af : ∂ˆl ∂Af . After global average-pooling of the gradients we obtain feature map importance coefﬁcients:

```text
γf = 1
```

K 2 K X

```text
i=1
```

K X

```text
j=1
```

∂ˆl ∂Af i,j (17) We perform weighted sum of convolutional feature maps followed by ReLU to obtain the ﬁnal heatmap

```text
H = max(0,
```

F X

```text
f =1
```

```text
γf Af )
```

(18) We then normalize heatmap values to range [0, 1]. In case of ResNet50 network, this results in 7x7 heatmap of relative importance per frame. To take into consideration relative

**FIGURE 5. Illustration of Grad-CAM algorithm. Backpropagated gradients**

of the score of the class that needs to be visualized are used as weighting coefficients of feature maps to create impact heatmap.

**FIGURE 6. Entire pipeline for multimodal popularity prediction and**

visualization. Given raw frames and text as input, popularity score is produced, convolutional outputs and gradients are saved for visualization, along with attention weights for both video and text modality.

```text
temporal relevance, we use attention weights αi (eq. 7) to
```

```text
scale the heatmap for each frame by αi/ max(α).
```

For the textual modality, we make use of attention

```text
weights βt (eq. 11) that contain information about the impact
```

of a given word in its context on the ﬁnal popularity score (Fig. 4).

The results of a Grad-CAM algorithm applied to a single video frame can be seen in Fig. 5. The proposed multimodal network that enables more interpretable visualization takes a sequence of 18 raw frames (sec. III-B) and a textual description of a video (sec. III-C). The ﬁnal model outputs the probability of a video belonging to the popular class as popularity score and a set of values for visualization purposes.

For visualization with Grad-CAM, it returns the output and gradient of last convolutional layer, computed for each video frame. To weight the inﬂuence of each frame in time domain,

<!-- Page 7 -->

**FIGURE 7. Histograms of video views on the dataset of 37’000 Facebook videos before and after normalization. (a) Before**

viewcount normalization. (b) After viewcount normalization.

```text
it returns the relevance weights αi computed with the selfattention mechanism in image domain. Lastly, it outputs the
```

```text
self-attention weights βi to visualize contribution of words in
```

their context. The entire pipeline is illustrated in Fig. 6.

## IV. Evaluation

In this section, we present the evaluation procedure used to analyze the performance of the proposed multimodal method and compare it against the state of the art. We ﬁrst present the dataset of over 37’000 videos published on Facebook, that is used in our experiments, and we describe how the popularity labels of the samples are assigned. We then discuss the evaluation criteria and baseline approaches. Lastly, we present the performance evaluation results and visualization results.

### A. DATASET

Since our work is focused on predicting popularity of video content in social media, we collect the data from the social network with the highest number of users – Facebook – with reported 1.18 billion active everyday users worldwide.2 To collect the dataset of the videos along with their corresponding view counts, we implemented a set of crawlers that use Facebook Graph API3 and ran it on the Facebook pages of over 160 video creators listed on a social media statistics website, TubularLabs.4 To avoid crawling videos whose view counts are still changing, we restricted our crawlers to collect the data about videos that were online for at least 2 weeks. On top of the videos and their view counts, we also collected ﬁrst and preferred thumbnails of the videos, as well as the number of publishers’ followers.

The Facebook videos missing any of this information were discarded. The resulting dataset consists of 37’042 videos 2http://newsroom.fb.com/company-info/ 3https://developers.facebook.com/docs/graph-api 4http://tubularlabs.com/

**FIGURE 8. Examples of original video frames with their Grad-CAM**

visualization in image domain and attention visualization in text domain.

Our method is able to highlight parts of image and words in text that contribute to popularity. published between June 1st 2016 and September 31st 2016.

It is worth noticing that Facebook increments a viewcount of a video after at least three seconds of watching it and by default turns the autoplay mode on. Therefore, in our experiments, we focus on the beginning of the video and take as input of the evaluated methods representative frames coming from the ﬁrst six seconds of a video.

<!-- Page 8 -->

**FIGURE 9. Sample spatio-temporal popularity relevance visualizations for 18 frames of a video. The number above each frame is a weight αi given**

by attention mechanism that is used to scale maximum heatmap value in frames across time. Frames with better exposure of object of interest are given higher score.

### B. LABELING

Fig. 7a shows the distribution of the view counts across the videos from our dataset exhibits a large variation and skewness, as our dataset contains not only popular videos that were watched millions of times but also those that were watched less than a few hundred times. Similarly to [2], we deal with this variation using log transform. Additionally, to reduce the bias linked to the fact that popular publishers receive more views on their videos irrespectively of their quality, we also include in our normalization procedure the number of followers of publishers’ page. Our normalized popularity score is therefore computed according to the following formula:

```text
popularity score = log2
```

 viewcount + 1 number of publisher’s followers  (19) The additional increment in the numerator prevents from computing logarithm of zero, in case of the videos that did not receive any views. Fig. 7b shows the histogram of popularity scores after normalization.

After the normalization, we divide the dataset into two categories: popular videos and unpopular videos. To obtain an equal distribution of two classes in the training dataset, we split the dataset using median value of the normalized popularity score, following the approach of [33] and [34], as described in section III-A.

Evaluation Criteria: For all methods, we follow the evaluation protocol of [7] and [9] and compute the classiﬁcation accuracy and Spearman correlation between the predicted

**FIGURE 10. Videos from test set with the highest popularity score. Videos**

related to food with warm colors tend to get higher scores. probability of popular label and normalized view count of a video. This indicates how well the model is able to rank the videos in terms of popularity.

For the evaluation purposes, we split the dataset into training, validation and test part. The Facebook dataset described above was split randomly into training (80%),

<!-- Page 9 -->

**FIGURE 11. Videos from test set with the lowest popularity score. Videos**

related to news and interviews with cold colors tend to get lower scores.

**FIGURE 12. Normalized histogram of popularity scores for videos themed**

as food vs rest of the videos. Food-related videos tend to get higher scores. validation (10%) and test (10%) part. The validation set is used for hyper-parameters selection.

To evaluate the performance of the methods, we use classiﬁcation accuracy, computed simply as a ratio of correctly classiﬁed samples on the test set. As a complementary performance metric we use Spearman correlation between video probabilities of belonging to the popular class and their normalized popularity score. This is because one of the goals of the proposed model is to help the creators to make a datadriven decision on which video should be published based on its predicted popularity. Since our model is trained to classify videos only as popular or unpopular, it provides a very granular evaluation. Therefore, we decided to use the probabilities of the popular class generated by the evaluated models as popularity scores and, following the evaluation protocol of [2] report their Spearman rank correlation with the normalized popularity score of the videos.

**FIGURE 13. Sample food-related videos with decreasing popularity score.**

Bird’s-eye view videos with good food exposure get better scores.

### C. BASELINES

We compare our results with other works on popularity prediction of social media videos. In text domain, we compare our proposed method with the results of [9] using bi-directional LSTM networks on pre-trained GloVe word embeddings. For video frames we adapt the PopularityLRCN (Long-term Recurrent Convolutional Network) method from [7]. We also use publicly available API5 implementing work of [2] that uses image cues such as color, gradients and deep features for popularity prediction of Flickr images. We evaluate their solution on our dataset.

Moreover, we evaluate a simple mean of ResNet50 features as a sequence aggregator instead of biLSTM and selfattention, and train a two-layer neural network for popularity prediction.

### D. RESULTS

We evaluate the performance of all the methods using the dataset of Facebook videos. Methods are implemented in Python using scikit-learn6 and Keras7 with Tensorﬂow backend.8 Tab. 1 shows the results. Interestingly, almost equal popularity prediction results can be obtained using either video frames or headline features. Combining both modalities leads to a noticeable improvement of up to 17% for Spearman coefﬁcient and 4 p.p. for accuracy. Adding the self-attention mechanism improves the performance in the multimodal and 5http://popularity.csail.mit.edu/ 6http://scikit-learn.org/ 7https://keras.io/ 8https://www.tensorﬂow.org/

<!-- Page 10 -->

**FIGURE 14. Nearest neighbor search in popularity multimodal embedding space. First video in each row is a query,**

the other four are nearest neighbors. The embedding captures both semantic and aesthetic features of a video. visual case. Spearman correlation obtained with [2] is much lower, but their solution was trained for a different domain (Flickr images). For headlines, the performance with attention deteriorates slightly. We speculate that the bi-directional LSTM already learns internal dependencies between hidden states and adding attention cannot help further, while for video frames it enables the network to exploit the temporal dependencies between the frames.

Overall, we see that the evaluated prediction methods with attention achieve competitive results, while thanks to the attention mechanism we can increase the interpretability of our model.

<!-- Page 11 -->

**TABLE 1. Popularity prediction results. Classification accuracy is defined as a proportion of the videos correctly classified as popular or unpopular.**

Spearman correlation serves as a complementary quality evaluation metric and it is computed between the probability of a video belonging to a popular class and true normalized popularity score. (1) is a two-layer neural network on mean ImageNet features across frames, (2) is a bi-directional LSTM on deep features inspired by [7], (3) is a self-attention model on transformed deep features, described in section III-B, (4) is a bi-directional LSTM trained on GloVe vectors, (5) extends (4) with self-attention on hidden states, section III-C. Multimodal models are described in sections III-D.1 (mean), III-D.2 (logistic regression) and III-D.3 (embedding fusion).

### E. VISUALISATION RESULTS

Our method allows visualizing parts of image that contribute to predicted popularity score using Grad-CAM algorithm.

Attention weights for words enable visualization of the impact of words in a given context in text domain. Examples of such visualizations are shown in Fig. 8. The parts of the image with the highest relevance to the ﬁnal popularity score are selected.

As Fig. 1 shows, extending standard Grad-CAM visualization with the attention mechanism allows us to interpret the inﬂuence of each video frame. Fig. 9 presents entire visualizations that we can produce for a video in image and text domain. While Grad-CAM indicates regions in frames that impact popularity, attention mechanism is able to pick frames that contribute more to ﬁnal popularity score. The examples show how frames that are better exposed or show more interactions (e.g. hands visible while cooking) can get better scores from attention mechanism.

Fig. 10 and 11 present the frame with the highest attention score extracted from the videos with the highest and the lowest popularity scores. We can notice how popular videos tend to have warmer colors than videos with low scores. The content of videos seems to have an impact on the popularity score as well, since many of the top rated videos contain food and recipes, while videos with the lowest scores present interviews and news. To test this hypothesis and check what the model learns within a given category, we performed semi-automatic classiﬁcation to ﬁnd videos containing food and recipes. To this end, we ran classiﬁcation with ResNet50 network trained on ImageNet [36] and used WordNet [40] hierarchy to ﬁnd ImageNet categories that are hyponyms of WordNet’s synsets food, edible_fruit, kitchen_utensils, container. Distribution of popularity scores for food-related videos vs other videos (Fig. 12) conﬁrms tendency to assign higher scores to the former. In Fig. 13 we show examples of food-related videos with different predicted popularity scores. We can notice how videos with bird’s-eye view and with good food exposure tend to get higher scores assigned.

We also analyzed video retrieval in multimodal embedding space trained for popularity prediction. Fig. 14 show nearest neighbor search for sample videos. The results show how the multimodal embedding captures both semantic content of a video and aesthetic features, like exposure or subtitle bars added in post-processing.

## V. Conclusions

In this paper we presented new approaches for popularity prediction of social media videos using self-attention mechanism in video frames, textual and multimodal domain. We showed how using both visual and textual features allows to obtain more accurate predictions. More importantly, we proposed a method that combines Grad-CAM with soft attention mechanism to visualize which parts of a video contribute to its popularity in both spatial and temporal domain, which is our main contribution. Along with using attention to visualize inﬂuence of words in video description, we showed an entire system that increases interpretability of popularity prediction methods for social media videos. Future research includes more ﬁne-grained visualizations using attention on convolutional feature maps, learning coordinated modality representations, headline generation based on a video.

## References

[1] M. Zeng et al., ‘‘Temporal-spatial mobile application usage understanding and popularity prediction for edge caching,’’ IEEE Wireless Commun., vol. 25, no. 3, pp. 36–42, Jun. 2018. [2] A. Khosla, A. D. Sarma, and R. Hamid, ‘‘What makes an image popular?’’ in Proc. Int. World Wide Web Conf. (WWW), 2014, pp. 867–876. [3] J. Chen, X. Song, L. Nie, X. Wang, H. Zhang, and T.-S. Chua, ‘‘Micro tells macro: Predicting the popularity of micro-videos via a transductive model,’’ in Proc. ACM Multimedia Conf., 2016, pp. 898–907. [4] H. Pinto, J. M. Almeida, and M. Gonçalves, ‘‘Using early view patterns to predict the popularity of YouTube videos,’’ in Proc. WSDM, 2013, pp. 365–374. [5] A. Tatar, M. D. de Amorim, S. Fdida, and P. Antoniadis, ‘‘A survey on predicting the popularity of Web content,’’ J. Internet Services Appl., vol. 5, p. 8, Dec. 2014. [6] A. Deza and D. Parikh, ‘‘Understanding image virality,’’ in Proc.

IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), Jun. 2015, pp. 1818–1826.

<!-- Page 12 -->

[7] T. Trzciński, P. Andruszkiewicz, T. Bocheński, and P. Rokita, ‘‘Recurrent neural networks for online video popularity prediction,’’ in Proc. ISMIS, 2017, pp. 146–153. [8] T. Trzciński and P. Rokita, ‘‘Predicting popularity of online videos using support vector regression,’’ IEEE Trans. Multimedia, vol. 19, no. 11, pp. 2561–2570, Nov. 2017. [Online]. Available: http://arxiv.org/ abs/1510.06223 [9] W. Stokowiec, T. Trzciński, K. Wołk, K. Marasek, and P. Rokita, ‘‘Shallow reading with deep learning: Predicting popularity of online content using only its title,’’ in Proc. ISMIS, 2017, pp. 136–145. [10] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and

D. Batra, ‘‘Grad-CAM: Visual explanations from deep networks

via gradient-based localization,’’ in Proc. IEEE Int. Conf. Comput.

Vis. (ICCV), Oct. 2017, pp. 618–626. [11] K. Xu et al., ‘‘Show, attend and tell: Neural image caption generation with visual attention,’’ in Proc. 32nd Int. Conf. Mach. Learn. (ICML), 2015, pp. 2048–2057. [Online]. Available: http://jmlr.org/ proceedings/papers/v37/xuc15.pdf [12] Z. Yang, D. Yang, C. Dyer, X. He, A. Smola, and E. Hovy, ‘‘Hierarchical attention networks for document classiﬁcation,’’ in Proc. HLT-NAACL, 2016, pp. 1480–1489. [13] Z. Lin et al., ‘‘A structured self-attentive sentence embedding,’’ in Proc. 5th Int. Conf. Learn. Represent. (ICLR), 2017. [14] X. Alameda-Pineda, A. Pilzer, D. Xu, N. Sebe, and E. Ricci, ‘‘Viraliency:

Pooling local virality,’’ in Proc. CVPR, Jul. 2017, pp. 484–492. [15] G. Szabo and B. A. Huberman, ‘‘Predicting the popularity of online content,’’ Commun. ACM, vol. 53, no. 8, pp. 80–88, 2010. [16] A. Ramisa, F. Yan, F. Moreno-Noguer, and K. Mikolajczyk, ‘‘BreakingNews: Article annotation by image and text processing,’’ IEEE Trans.

Pattern Anal. Mach. Intell., vol. 40, no. 5, pp. 1072–1085, May 2018, doi: 10.1109/TPAMI.2017.2721945. [17] V. Almeida, A. Bestavros, M. Crovella, and A. de Oliveira, ‘‘Characterizing reference locality in the WWW,’’ in Proc. 4th Int. Conf. Parallel Distrib.

Inf. Syst., Dec. 1996, pp. 92–103. [18] M. Chesire, A. Wolman, G. M. Voelker, and H. M. Levy, ‘‘Measurement and analysis of a streaming media workload,’’ in Proc. USENIX Symp.

Internet Technol. Syst., 2001, p. 1. [19] C. Castillo, M. El-Haddad, J. Pfeffer, and M. Stempeck, ‘‘Characterizing the life cycle of online news stories using social media reactions,’’ in Proc.

ACM Conf. Comput. Supported Cooperat. Work Social Comput., 2014, pp. 211–223. [20] M. Tsagkias, W. Weerkamp, and M. de Rijke, ‘‘News comments: Exploring, modeling, and online prediction,’’ in Proc. Eur. Conf. Inf. Retr., 2010, pp. 191–203. [21] L. Jiang, Y. Miao, Y. Yang, Z. Lan, and A. G. Hauptmann, ‘‘Viral video style: A closer look at viral videos on YouTube,’’ in Proc. ACM Int. Conf.

Multimedia Retr., 2014, p. 193. [22] R. Crane and D. Sornette, ‘‘Robust dynamic classes revealed by measuring the response function of a social system,’’ Proc. Nat. Acad. Sci. USA, vol. 105, no. 41, pp. 15649–15653, 2008. [23] Q. Kong, W. Mao, G. Chen, and D. Zeng, ‘‘Exploring trends and patterns of popularity stage evolution in social media,’’ IEEE Trans.

Syst., Man, Cybern., Syst., to be published. [Online].

Available:

https://ieeexplore.ieee.org/document/8428538,

doi: 10.1109/TSMC.2018.2855806. [24] Z. Tan and Y. Zhang, ‘‘Predicting the top-N popular videos via a cross-domain hybrid model,’’ IEEE Trans. Multimedia, to be published. [Online]. Available: https://ieeexplore.ieee.org/document/8382331, doi: 10.1109/TMM.2018.2845688. [25] J. Xu, M. van der Schaar, J. Liu, and H. Li, ‘‘Forecasting popularity of videos using social media,’’ IEEE J. Sel. Topics Signal Process., vol. 9, no. 2, pp. 330–343, Mar. 2015, doi: 10.1109/JSTSP.2014.2370942. [26] R. Bandari, S. Asur, and B. A. Huberman, ‘‘The pulse of news in social media: Forecasting popularity,’’ in Proc. ICWSM, vol. 12, 2012, pp. 26–33. [27] L. Hong, O. Dan, and B. D. Davison, ‘‘Predicting popular messages in Twitter,’’ in Proc. Int. Conf. Companion World Wide Web, 2011, pp. 57–58. [28] G. Chen, Q. Kong, and W. Mao, ‘‘An attention-based neural popularity prediction model for social media events,’’ in Proc. IEEE Int. Conf. Intell.

Secur. Inform. (ISI), Jul. 2017, pp. 161–163. [29] S. Petrovic, M. Osborne, and V. Lavrenko, ‘‘Rt to win! predicting message propagation in Twitter,’’ in Proc. ICWSM, vol. 11, 2011, pp. 586–589. [30] M. Meghawat, S. Yadav, D. Mahata, Y. Yin, R. R. Shah, and R. Zimmermann, ‘‘A multimodal approach to predict social media popularity,’’ in Proc. IEEE Conf. Multimedia Inf. Process. Retr. (MIPR), Apr. 2018, pp. 190–195. [31] K. Almgren, M. Kim, and J. Lee, ‘‘Extracting knowledge from the geometric shape of social network data using topological data analysis,’’ Entropy, vol. 19, no. 7, p. 360, 2017. [Online]. Available:

http://www.mdpi.com/1099-4300/19/7/360

[32] W. Zhang, W. Wang, J. Wang, and H. Zha, ‘‘User-guided hierarchical attention network for multi-modal social image popularity prediction,’’ in Proc. World Wide Web Conf. Geneva, Switzerland: International World Wide Web Conferences Steering Committee, 2018, pp. 1277–1286, doi: 10.1145/3178876.3186026. [33] E. Simo-Serra, S. Fidler, F. Moreno-Noguer, and R. Urtasun, ‘‘Neuroaesthetics in fashion: Modeling the perception of fashionability,’’ in Proc.

CVPR, Jun. 2015, pp. 869–877. [34] A. Karpathy. (2015). What a Deep Neural Network Thinks About Your Selﬁe. [Online]. Available: http://karpathy.github.io/2015/10/25/selﬁe [35] K. He, X. Zhang, S. Ren, and J. Sun. (2015). ‘‘Deep residual learning for image recognition.’’ [Online]. Available: https://arxiv.org/abs/1512.03385 [36] J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and L. Fei-Fei, ‘‘ImageNet:

A large-scale hierarchical image database,’’ in Proc. IEEE Conf. Comput.

Vis. Pattern Recognit. (CVPR), Jun. 2009, pp. 248–255. [37] J. Pennington, R. Socher, and C. Manning, ‘‘Glove: Global vectors for word representation,’’ in Proc. Empirical Methods Natural Lang. Process. (EMNLP), 2014, pp. 1532–1543. [38] C. G. M. Snoek, M. Worring, and A. W. M. Smeulders, ‘‘Early versus late fusion in semantic video analysis,’’ in Proc. 13th Annu. ACM Int. Conf.

Multimedia, New York, NY, USA, 2005, pp. 399–402. [Online]. Available:

http://doi.acm.org/10.1145/1101149.1101236

[39] T. Baltrušaitis, C. Ahuja, and L.-P. Morency, ‘‘Multimodal machine learning: A survey and taxonomy,’’ IEEE Trans. Pattern Anal. Mach.

Intell., to be published. [Online]. Available: https://ieeexplore.ieee.org/ document/8269806 [40] G. A. Miller, ‘‘WordNet: A lexical database for English,’’ Commun. ACM, vol. 38, no. 11, pp. 39–41, 1995, [Online]. Available: http://doi.acm.org/ 10.1145/219717.219748 ADAM BIELSKI was born in Działdowo, Poland, in 1990. He received the B.Sc.Eng. degree in electrical and computer engineering and the M.Sc.Eng. degree in telecommunications from the Warsaw University of Technology, Poland, in 2013 and 2015, respectively. His theses was on speaker recognition.

He was an AI Engineer with the Artiﬁcial Intelligence Group, Samsung R&D, Poland, from 2013 to 2015. Since 2017, he has been an AI Researcher with Tooploox, Poland. His research interest is focused on machine learning and deep learning, mainly applied to computer vision.

TOMASZ TRZCINSKI received the M.Sc. degree in research on information and communication technologies from the Universitat Politècnica de Catalunya, the M.Sc. degree in electronics engineering from the Politecnico di Torino in 2010, and the Ph.D. degree in computer vision from the École Polytechnique Fédérale de Lausanne in 2014. His professional appointments include work with Telefónica R&D in 2010, Qualcomm Corporate R&D in 2012, and Google in 2013. In 2017, he was appointed as a Visiting Scholar at Stanford University. He is currently an Assistant Professor with the Warsaw University of Technology and the Chief Scientist with Tooploox. He has (co)-authored more than 30 papers in top-tier computer science conferences, including CVPR, ECCV, and NIPS, and high impact factor journals, including TPAMI, TIP, TMM, and PRL.

He frequently serves as a Reviewer in major computer vision conferences, including CVPR, ICCV, ECCV, and BMVC, and journals, including TPAMI, VISI, CVIU, and TCSVT. In 2016, he was named the New Europe 100 Innovator as one of the 100 outstanding challengers who are leading world-class innovation from Central and Eastern Europe. He is currently an Associate Editor of the IEEE ACCESS.