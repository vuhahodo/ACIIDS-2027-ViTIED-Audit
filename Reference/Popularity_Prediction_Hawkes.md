---
title: Popularity_Prediction_Hawkes
type: note
permalink: rivf-engagement-benchmark/reference/popularity-prediction-hawkes
---

# Popularity Prediction for Social Media over Arbitrary Time Horizons

**Daniel Haimovich** — Core Data Science, Meta Platforms — danielha@fb.com
**Dima Karamshuk** — Core Data Science, Meta Platforms — karamshuk@fb.com
**Thomas J. Leeper** — Core Data Science, Meta Platforms — thomasleeper@fb.com
**Evgeniy Riabenko** — Core Data Science, Meta Platforms — riabenko.e@gmail.com
**Milan Vojnovic** — Department of Statistics, LSE — m.vojnovic@lse.ac.uk

> **Note on this conversion:** The source PDF uses a math font whose special symbols (Greek letters, expectation operators, etc.) did not extract cleanly as text. Below, standard notation has been reconstructed from context (e.g., "IE" → **E** for expectation, "_(C)" → **λ(t)**, "V" → **β**, "~" → **γ**, "U" → **α**, "\" → **θ**). Equation numbering and structure follow the original; a few symbol choices are best-effort reconstructions.

*PVLDB Reference Format:* Daniel Haimovich, Dima Karamshuk, Thomas J. Leeper, Evgeniy Riabenko, and Milan Vojnovic. Popularity Prediction for Social Media over Arbitrary Time Horizons. **PVLDB**, 15(4): 841-849, 2022. doi:10.14778/3503585.3503593

This work is licensed under the Creative Commons BY-NC-ND 4.0 International License. Copyright is held by the owner/author(s). Publication rights licensed to the VLDB Endowment. *Proceedings of the VLDB Endowment*, Vol. 15, No. 4, ISSN 2150-8097.

---

## Abstract

Predicting the popularity of social media content in real time requires approaches that efficiently operate at global scale. Popularity prediction is important for many applications, including detection of harmful viral content to enable timely content moderation. The prediction task is difficult because views result from interactions between user interests, content features, resharing, feed ranking, and network structure. We consider the problem of accurately predicting popularity both at any given prediction time since a content item's creation and for arbitrary time horizons into the future. In order to achieve high accuracy for different prediction time horizons, it is essential for models to use static features (of content and user) as well as observed popularity growth up to prediction time.

We propose a feature-based approach based on a self-excited Hawkes point process model, which involves prediction of the content's popularity at one or more reference horizons in tandem with a point predictor of an effective growth parameter that reflects the timescale of popularity growth. This results in a highly scalable method for popularity prediction over arbitrary prediction time horizons that also achieves a high degree of accuracy, compared to several leading baselines, on a dataset of public page content on Facebook over a two-month period, covering billions of content views and hundreds of thousands of distinct content items. The model has shown competitive prediction accuracy against a strong baseline that consists of separately trained models for specific prediction time horizons.

---

## 1. Introduction

Popularity prediction can be a useful system component for management of user-generated content in online platforms. For example, in content moderation platforms, such as the one used by Facebook [46], potentially harmful content items are flagged either by users or machine learning filters. These flagged content items are examined either automatically or are placed into a queue for manual review. To make sure that the most important posts are seen first by the reviewers, a content moderation platform may take into account their virality. Other applications of popularity prediction include optimizing content distribution, e.g. for video streaming [44]. In these applications, popularity prediction is used to prioritize content item processing with the goal to improve the quality of user experience. These applications require accurate and scalable methods for popularity prediction.

State-of-the-art popularity prediction algorithms are accurate but mostly do not scale to handle large-scale social media content workload because they typically have per-content-item computation cost that increases linearly with the number of observed events (see discussion in Sec. 4). While different popularity prediction methods have been proposed, e.g., [10, 12, 39, 51], they do not satisfy at least one of the following design considerations for application at a planetary scale:

(a) prediction of the number of views acquired up to a future time horizon, not just a classification of virality,
(b) prediction method has a low computation and memory complexity,
(c) prediction method can generate accurate predictions for any given time horizon, or
(d) prediction method leverages both static features (e.g. content author and content item features) and temporal features (observed up to given prediction time).

We discuss this further as follows.

**First**, some work in the information cascades literature adopts a classification-based approach to defining virality (e.g., cascades smaller/larger than a given size; cascades doubling in a given time frame); these have limited use for applications that require comparison or prioritization among likely popular items. We focus here on approaches that provide real number predictions of popularity.

**Second**, while low computational costs and memory constraints may not be prohibitive for offline or ad-hoc demonstration, scalability of this sort can be especially relevant when making predictions in real time — particularly when evaluating large numbers of content items in parallel. To the best of our knowledge, only some previous work focused on the design of popularity prediction methods with scalability as the main design goal for large-scale online platforms. Specifically, [44] proposed a method for video popularity prediction that uses a constant state per content item. Some prediction methods, e.g., Reinforced Poisson Process model [40] and SEISMIC [51], may be deemed computationally simple, but they still do not satisfy our target scalability constraints (see Sec. 4 for details). Other methods, such as HIP [39], have scalability issues at prediction time and do not address the requirement of combining static and temporal features.

**Third**, flexibility in prediction time and the prediction time horizon are desirable. A simple approach to popularity prediction might involve a point-based prediction of growth up to a fixed content age based on features observable at a single point in time (e.g., content creation), but that model would not update in response to new information about the content (e.g., temporal features) and is limited in being able to predict for a fixed time horizon. Supporting multiple time horizons by using one model per horizon disallows predictions for previously unseen horizons. Alternatively, many recent approaches to popularity prediction aim to provide estimates of total cascade size (at infinite time), limiting their utility for forecasting the "urgency" of cascade growth. Once again considering the content moderation application, queries about expected popularity may be made at multiple points in the content lifecycle from creation onward. In cases where content is removed — by platforms or by users themselves — cascades are truncated, making the evaluation of prediction accuracy for only a fixed prediction horizon difficult or impossible. Such truncated cascades are also unusable as training data in fixed or infinite horizon models.

**Finally**, the last consideration — to leverage both static and temporal features — is important to ensure high prediction accuracy throughout the content lifecycle. Content views can result from complex interactions between content resharing and engagement, time zone use patterns, feed ranking algorithms, and organic features of the content and social network structure, so predictions benefit from insight into as much of this information as possible to the extent that the signals can be efficiently incorporated into the model. Clearly, any approach that relies only on event histories is likely to be inaccurate or unusable at early content ages. Similarly, approaches that rely only on static features will not adapt to new information provided by content engagement, resharing, and views.

In this paper, we propose a new popularity prediction model that (a) provides real number predictions, (b) has constant computation complexity and uses a small space per content item, (c) can produce predictions for any given prediction time horizon specified at any given prediction time, and (d) leverages both static and temporal features. The model is based on a self-excited Hawkes point process model with exponentially decaying intensity, combined with prediction of model parameters using both static and temporal features. This combination allows us to reduce the computation complexity of making predictions to constant time for any cascade size, while benefiting from analytically tractable estimators of popularity over arbitrary future time horizons.

Specifically, our basic prediction model uses only two point predictors: one for the number of points over a fixed reference time horizon (a hyper-parameter of the model), and one for the effective growth exponent, which reflects the point process growth rate over time. This allows use of any point predictor developed and trained for a specific time horizon, generalized to support predictions for any given prediction time horizon by adding one extra point predictor. We also propose an extension that combines several point predictors of content view counts at different reference time horizons, increasing prediction accuracy while still using only constant space per content item.

We demonstrate the accuracy and feasibility of our prediction method using a large-scale dataset of public Facebook posts over a two-month period. Our results demonstrate that high prediction accuracy can be achieved over different prediction time horizons using a few point predictors, and that our models achieve performance comparable or better than a strong baseline consisting of predictors designed and trained for specific prediction time horizons.

Section 2 discusses related work. Section 3 lays down a framework for making predictions using self-excited point process models, with Section 3.2 defining our prediction models. Section 4 discusses computational considerations. Experimental results are presented in Section 5. Section 6 provides concluding remarks. An appendix is provided in the companion technical report [23].

---

## 2. Related Work

Early work on predicting the popularity of online content considered various classification and regression models for fixed prediction time horizons using different types of features [12, 43]. Much work has been devoted to understanding how information spreads in online social networks [1, 21, 34, 48] and the role of social networks for information diffusion [5, 14]. We refer the reader to surveys on web content popularity prediction [37] and information cascade analysis [52]. Models have been proposed for both popularity prediction (shares, views) and prediction of the number of users reached in an information cascade. We distinguish feature-based models, generative models, and deep learning models.

**Feature-based methods.** Feature-based prediction models use different types of features, including temporal features (observation time, creation time, first view time), structural features (cascade graph), user-item features, and content features. Several works considered prediction of an information cascade size using information observed over an initial time period [2, 6, 7, 15, 22, 28, 33, 45]. Classification models [12, 16, 24, 25, 28] and regression models [4, 28, 43, 45] have been studied for prediction of information cascade sizes and prediction of activity bursts [13, 42, 47]. Temporal features have been found important for prediction of content popularity and information sharing [3, 12, 43]. Using network structural features is often not considered scalable [42].

**Generative models.** Generative models assume events are generated according to a stochastic point process, including simple Poisson processes, survival analysis models, Hawkes point processes, and epidemic models. Different self-excited point process models have been used, including cascades of Poisson processes [41], reinforced Poisson processes [40], and Hawkes point processes and their variations [26, 36, 39, 51]. Another class of models are multi-dimensional Hawkes processes, which model different types of events and their mutual excitation [31, 49, 53, 54]. Epidemic models have also been used for modelling information diffusion [27, 38]. Most similarly, Hawkes point processes with exponentially decaying intensity were used for feature generation fed into a neural network predictor for predicting infinite-horizon watch time of Facebook videos [44]. Our work shares similarities with these previous works in using a generative model and differs in emphasizing both scalability and making popularity predictions for arbitrary time horizons as the main design goals.

**Deep learning models.** Deep learning models use neural networks as prediction models or for learning numerical vector representations (embeddings) of temporal or structural features for popularity prediction. Several works extended self-excited point process models with neural networks, including DeepHawkes [8], NeuralHawkes [35], and SIR-Hawkes [38]. Neural networks have been used for representations of event histories [19], incidence curves [50], information diffusion networks [29, 30], fusion of content and temporal features [32], representations of structural and temporal information [11], and social network interactions [9]. Deep learning-based models for popularity prediction are not scalable for our intended scenarios, as they typically require inputs that grow linearly in the number of past events and are complex or expensive to use for predictions over arbitrary time horizons.

---

## 3. Methodology

In this section, we first present results on self-excited point processes (Section 3.1), which are used to define our prediction method (Section 3.2).

### 3.1 Self-excited point processes

#### 3.1.1 Background

We consider generative models defined as point processes, with points representing occurrence times of view events of a content item. A realization of a point process on ℝ₊ is a sequence of points 0 ≤ t₁ ≤ t₂ ≤ ··· that can be equivalently represented by a counting variable N(t), defined as the number of points in [0,t), i.e.

$$N(t) = \sum_{i \ge 1} \mathbb{1}\{t_i < t\}, \quad \text{for any } t \in \mathbb{R}_+.$$

A stochastic point process has the stochastic intensity function defined by

$$\lambda(t) = \lim_{\varepsilon \downarrow 0} \frac{\mathbb{E}[N(t+\varepsilon) - N(t) \mid \mathcal{F}_t]}{\varepsilon},$$

where $\mathcal{F}_t$ is the history of the point process up to time $t$. Intuitively, we can think of $\lambda(t)$ as the conditional probability that there is a point in $[t, t+\varepsilon)$, conditional on the history $\mathcal{F}_t$, for small $\varepsilon$.

A **Hawkes point process** is defined by the stochastic intensity function

$$\lambda(t) = \lambda_0(t) + \sum_{i \ge 1} \phi_{Y_i}(t - t_i)\,\mathbb{1}\{t_i < t\},$$

where $\lambda_0$ and $\phi_\gamma$ are given functions and $\gamma \in \mathbb{R}_+$. Here $Y_0, Y_1, \dots$ are assumed to be independent and identically distributed random variables (referred to as **marks**) according to distribution $\mathcal{Y}$, independent of the points $t_1, t_2, \dots$. Following standard definition, we assume $\phi_\gamma(x)$ is of the form $\phi_\gamma(x) = \gamma\,\phi(x)$, where $\phi(x)$ is a kernel function. Under this assumption, $Y_i$ is the size of a jump in the stochastic intensity function.

Let $\mu$ be the expected contribution of a point to the value of the stochastic intensity function, defined by

$$\mu = \mathbb{E}_{Y \sim \mathcal{Y}}\left[\int_0^\infty \phi_Y(t)\,dt\right].$$

We assume $\mu < 1$, which ensures stability of the point process.

The framework of self-excited point processes accommodates different instances of stochastic point processes. Here we consider two notable examples.

**Exponentially decaying kernel.** The Hawkes point process with exponentially decaying intensity is defined by the kernel function

$$\phi(x) = e^{-\beta x}, \tag{1}$$

where $\beta > 0$ is a parameter, assuming $\lambda_0(t) = \lambda(0)\,\phi(t)$ for some initial value $\lambda(0) > 0$. In this case,

$$\lambda(t) = \lambda(0)\,e^{-\beta t} + \sum_{i \ge 1} Y_i\, e^{-\beta(t - t_i)}\,\mathbb{1}\{t_i < t\}.$$

We use the change of variable $Y_i = \beta Z_i$ for a random variable $Z_i$ with distribution $G$. We may interpret $Z_i$ as a population size (neighbors of a node in a social network) and $\beta$ as a rate parameter (rate of interactions between nodes in a social network). Let $\rho_r$ denote the $r$-th moment of $Z_i$, i.e. $\rho_r = \int_0^\infty z^r\,dG(z)$. Note that $\mathbb{E}[Y_1] = \beta \rho_1$ and $\mu = \rho_1$.

We later discuss that Hawkes point processes with exponentially decaying intensity have desirable properties for scalable popularity prediction over arbitrary time horizons.

**Power-law decaying kernel.** Another commonly used kernel function is the power-law kernel, defined as

$$\phi(x) = \begin{cases} \phi(0) & \text{if } 0 \le x \le \tau, \\ \phi(0)\left(\dfrac{\tau}{x}\right)^{1+\theta} & \text{if } x > \tau, \end{cases} \tag{2}$$

where $\phi(0) > 0$, $\tau > 0$, and $\theta > 0$ are parameters. This kernel was used, for instance, in [51] and [39] to model information cascades.

The framework presented in this section has the following interpretation in the context of popularity prediction of content items. We may interpret each point as a content view event that excites subsequent content view events. For the Hawkes point process with exponentially decaying kernel, the random variable $Z_i$ can be interpreted as the number of potential users that can be reached resulting from the content view event at time $t_i$. The parameter $\beta$ is the rate at which users consume content. The parameter $\mu$ is the expected number of subsequent content view events triggered by a content view event. The kernel function models the time-decay of the stochastic intensity function components triggered by content view events, capturing their diminishing influence over time.

#### 3.1.2 Counts over future time horizons

For popularity prediction of a content item, we are interested in predicting the number of content view events over a given time horizon at a given prediction time, having observed the history of content views up to the prediction time. Given a prediction time $s$ and a time horizon up to time instance $t > s$, we are interested in predicting the value of $N(t) - N(s)$, having observed the history $\mathcal{F}_s$.

**Infinite time horizon.** For any stable Hawkes point process, the conditional expected number of points over an infinite time horizon originating at a time instance $s \ge 0$, conditional on the history $\mathcal{F}_s$, is given by

$$\lim_{t \to \infty} \mathbb{E}[N(t) - N(s) \mid \mathcal{F}_s] = \frac{1}{1-\mu} \lim_{t \to \infty} \Lambda(s,t) \tag{3}$$

where

$$\Lambda(s,t) = \Lambda_0(t) - \Lambda_0(s) + \sum_{i \ge 1} Y_i\big(\Phi(t-t_i) - \Phi(s-t_i)\big)\,\mathbb{1}\{t_i < s\},$$

and $\Lambda_0$ and $\Phi$ are the primitive functions of $\lambda_0$ and $\phi$, respectively, i.e. $\Lambda_0(x) := \int_0^x \lambda_0(u)\,du$ and $\Phi(x) := \int_0^x \phi(u)\,du$. Here $\Lambda(s,t)$ is the conditional expected number of points in $[s,t]$, induced by the intensity function $\lambda_0$ and the intensity function components excited by points in $[0,s]$, conditional on the history $\mathcal{F}_s$.

For the Hawkes point process with exponentially decaying intensity, expression (3) reduces to

$$\lim_{t \to \infty} \mathbb{E}[N(t) - N(s) \mid \mathcal{F}_s] = \frac{1}{\alpha}\lambda(s) \tag{4}$$

where $\alpha = \beta(1-\rho_1)$. For reasons explained shortly, we refer to $\alpha$ as the **effective growth exponent**. Note that (4) is a function only of the intensity $\lambda(s)$ and the effective growth exponent $\alpha$.

**Arbitrary time horizons.** It is not tractable to have an explicit formula for the conditional expected count over an arbitrary time horizon — our objective — for all Hawkes point processes. However, we offer the following bounds.

> **Proposition 3.1.** For any stable Hawkes point process, for every $0 \le s \le t$,
> $$\Lambda(s,t) \le \mathbb{E}[N(t) - N(s) \mid \mathcal{F}_s] \le \frac{1}{1-\mu}\Lambda(s,t).$$

Proof of this proposition is given in Appendix A.5 [23]. Note that for any fixed value of $\mu < 1$, $\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s]$ is within a constant factor of $\Lambda(s,t)$. Intuitively, the bounds in Proposition 3.1 are tighter the nearer the value of $\mu$ is to zero (small expected number of points excited by a point).

**Arbitrary time horizons for exponential kernel.** For the Hawkes point process with exponentially decaying intensity, we can characterize the conditional expected number of points over an arbitrary time horizon, conditional on the observed history up to a time instance, as stated below. This is a key proposition for defining our prediction model in Section 3.2.

> **Proposition 3.2.** For the Hawkes point process with exponentially decaying intensity, for every $0 \le s \le t$,
> $$\mathbb{E}[N(t) - N(s) \mid \mathcal{F}_s] = \frac{1}{\alpha}\left(1 - e^{-\alpha(t-s)}\right)\lambda(s). \tag{5}$$

Proof is given in Appendix A.4 [23]. From (5), observe that the conditional expected count of points converges exponentially to its limit value with rate $\alpha$, which justifies referring to $\alpha$ as the effective growth exponent.

The effective growth exponent $\alpha$ admits the following intuitive interpretation. Note that we can write (5) as

$$\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s] = \mathbb{E}[N(\infty)-N(s)\mid\mathcal{F}_s]\left(1-e^{-\alpha(t-s)}\right).$$

For any given $\gamma \in (0,1)$, let $\tau_\gamma$ be the length of the time horizon at which the conditional expected count equals a factor $\gamma$ of its limit value. It is easy to derive that

$$\tau_\gamma = c_\gamma\cdot\frac{1}{\alpha}, \tag{6}$$

with constant $c_\gamma = \log(1/(1-\gamma))$. Hence, the reciprocal value of $\alpha$ can be interpreted as a characteristic time.

A notable property of Hawkes point processes with exponentially decaying intensity is that $\Lambda(s,t)$ and $\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s]$ depend on the history $\mathcal{F}_s$ only through the value of the stochastic intensity $\lambda(s)$ at time instance $s$. This can be leveraged for making scalable predictions by using low-complexity estimators of $\lambda(s)$. This stands in contrast to other Hawkes point processes, which require more expensive computations.

### 3.2 Prediction method

In this section we present our model for predicting popularity of social media items over arbitrary time horizons, designed with scalability as the main requirement. The idea is to use a Hawkes model with parameters determined by a learned mapping between a vector representation of the content features and point process parameters. This reduces the computation complexity of making predictions to constant time with respect to the observed events in the cascade $N(s)$, while benefiting from analytically tractable estimators of popularity over arbitrary future time horizons.

#### 3.2.1 Prediction model

The model is based on the following expression for the conditional expected number of points up to future time $s+\delta$, for given prediction time $s$ and prediction time horizon $\delta \ge 0$, and an arbitrarily fixed reference horizon $\delta^* > 0$:

$$\mathbb{E}[N(s+\delta)\mid\mathcal{F}_s] = N(s) + \frac{1-e^{-\alpha\delta}}{1-e^{-\alpha\delta^*}}\Big(\mathbb{E}[N(s+\delta^*)\mid\mathcal{F}_s] - N(s)\Big)$$

which follows from Proposition 3.2.

The expression above has two unknown parameters: (a) the conditional expected number of points at the reference time horizon, $\mathbb{E}[N(s+\delta^*)\mid\mathcal{F}_s]$, and (b) the effective growth exponent $\alpha$. These unknown parameters need to be inferred for any given features of a content item using training data.

Let $\hat N(\delta;s)$ denote the predictor of $N(s+\delta)$ given history $\mathcal{F}_s$, and $\hat\alpha$ denote the predictor of $\alpha$. Using a logarithmic transformation of the prediction variable, define $Y(\delta;s) = \log(\hat N(\delta;s) - N(s))$. Then,

$$Y(\delta;s) = Y(\delta^*;s) + \log\left(\frac{1-e^{-\hat\alpha\delta}}{1-e^{-\hat\alpha\delta^*}}\right) \tag{7}$$

with $Y(\delta^*;s)$ and $\hat\alpha$ being values of two predictors defined as follows. The first predictor is for the log-transformed number of points over the reference time horizon,

$$Y(\delta^*;s) = f(x,\tau(\mathcal{F}_s);\theta), \tag{8}$$

where $x$ is the vector of static features, $\tau(\mathcal{F}_s)$ is the vector of temporal features derived from $\mathcal{F}_s$ of the content item, and $\theta$ is the regression model parameter. The second predictor is for the effective growth exponent:

$$\hat\alpha = g(x,\tau(\mathcal{F}_s);\theta'), \tag{9}$$

where $\theta'$ is the regression model parameter. We use temporal features $\tau(\mathcal{F}_s)$ that can be computed in constant time, as required by our scalability requirement.

In summary, our prediction method amounts to predicting popularity of a content item at time $s+\delta$, at prediction time $s$, for any given prediction time horizon $\delta$, using equation (7) with $Y(\delta^*;s)$ and $\hat\alpha$ defined by functions of the static feature vector $x$ and the temporal feature vector $\tau(\mathcal{F}_s)$, as given in (8) and (9), respectively.

#### 3.2.2 Training details

Functions $f$ and $g$ in (8) and (9) can be implemented using standard machine learning algorithms. In our evaluations (Section 5) we used gradient boosted decision trees, trained independently for $f$ and $g$. For training $f$'s parameters, we use $(x_i, y_i)$ as training examples where $x_i$ is the vector of static and temporal features and $y_i$ is the number of points observed over the reference time horizon for training example $i$. Similarly, for training $g$'s parameters, we use $(x_i, y_i)$ with $x_i$ as before and $y_i$ defined as an estimate of the effective growth exponent for content item $i$. We discuss estimators of the effective growth exponent in Section 3.2.4.

A notable property of our prediction model is that it requires only two point predictors while allowing predictions for any given prediction time horizon. With scalability in mind, we consider point predictors that can be computed in constant time with respect to the observed history of the cascade. Notice that the predicted value for prediction horizon $\delta = \delta^*$ equals $Y(\delta^*;s)$. In this case, our predictor is guaranteed to be as accurate as the predictor optimized for the reference time horizon $\delta^*$. For $\delta < \delta^*$, the predictor may have worse accuracy than a predictor optimized for that time horizon. We evaluate this empirically in Section 5, where we show that the proposed method can achieve competitive performance to predictors optimized for specific prediction time horizons.

#### 3.2.3 Combining multiple point predictors

We can extend our prediction method to use one or more point predictors, which may increase prediction accuracy. Let $\hat N(\delta_1^*;s), \dots, \hat N(\delta_m^*;s)$ be point predictors for given reference horizons $\delta_1^* < \delta_2^* < \cdots < \delta_m^*$, for some given $m \ge 1$. The prediction method combines outputs of these point predictors.

We consider two different combining functions.

**Arithmetic mean aggregation.** The first predictor combines outputs of different point predictors by using the arithmetic mean aggregation, which amounts to:

$$Y(\delta;s) = \log\left(\frac{1}{m}\sum_{i=1}^{m}\frac{1}{1-e^{-\hat\alpha\delta_i^*}}e^{Y(\delta_i^*;s)}\right) + \log\left(1-e^{-\hat\alpha\delta}\right).$$

**Geometric mean aggregation.** The second predictor combines outputs of point predictors using the geometric mean aggregation, which amounts to:

$$Y(\delta;s) = \frac{1}{m}\sum_{i=1}^{m}Y(\delta_i^*;s) + \log\left(\frac{1-e^{-\hat\alpha\delta}}{\left(\prod_{i=1}^{m}\left(1-e^{-\hat\alpha\delta_i^*}\right)\right)^{1/m}}\right). \tag{10}$$

We evaluate the accuracy of prediction models with one or more point predictors in Section 5.

#### 3.2.4 Estimating the effective growth exponent

To train the predictor of the effective growth exponent in equation (9), we need training examples with the response variable corresponding to the effective growth exponent. One way to compute the effective growth exponent is to use MLE for given observed data; this is computationally expensive, so we discuss two simpler estimators.

**Mean value based estimator.** By Proposition 3.2, for every $t \ge 0$,

$$\mathbb{E}[N(\infty)-N(t)\mid\mathcal{F}_t] = \frac{\lambda(t)}{\alpha}.$$

It can be shown (Appendix A.9 [23]) that

$$\mathbb{E}\left[\int_s^\infty (N(\infty)-N(t))\,dt \,\Big|\, \mathcal{F}_s\right] = \frac{1}{\alpha}\mathbb{E}[N(\infty)-N(s)\mid\mathcal{F}_s]$$

which leads to the estimator

$$\hat\alpha = \frac{N(\infty)-N(s)}{\int_s^\infty (N(\infty)-N(u))\,du}.$$

Suppose $s=0$, $N(0)=0$, and let $t_1, t_2, \dots, t_n$ denote the observed points. It can be shown (Appendix A.9 [23]) that

$$\int_0^\infty (n - N(t))\,dt = \sum_{i=1}^n t_i,$$

hence

$$\hat\alpha = \frac{1}{\frac{1}{n}\sum_{i=1}^n t_i}.$$

This shows that $\hat\alpha$ is the reciprocal of the mean point time.

**Quantile value based estimator.** An alternative estimator can be defined based on a quantile value. For any fixed $\gamma \in (0,1)$, let

$$t_\gamma = \inf\{t > 0 : N(t) \ge \gamma\,N(\infty)\}.$$

Notice that if $\gamma = 1/2$, then $t_{1/2}$ can be interpreted as the median value of the observed point times. Intuitively, $t_\gamma$ estimates $\tau_\gamma$, defined by $\mathbb{E}[N(\tau_\gamma)\mid\mathcal{F}_0] = \gamma\,\mathbb{E}[N(\infty)\mid\mathcal{F}_0]$. We already noted in (6) that $\tau_\gamma = \log(1/(1-\gamma))/\alpha$. This leads to the estimator $\hat\alpha = 1/t_\gamma$, provided $t_\gamma > 0$.

Appendix A.10 [23] provides a theoretical bound on the bias of the quantile value based estimator. In Section 5, we empirically compare the two estimators on real-world data.

---

## 4. Discussion

In this section we discuss the computation complexity of some previously proposed methods based on point process models, as well as of our prediction method (Section 3.2).

To make predictions using expressions for $\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s]$ or $\Lambda(s,t)$ (Section 3.1) for different point process models, we need to compute these values, which has certain computation cost — both at training time (for computing prediction-variable values used for supervised learning) and at prediction time. Additional computation cost is incurred for estimating unknown model parameters at training time.

For general Hawkes point processes, computing $\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s]$ or $\Lambda(s,t)$ can be prohibitively expensive for implementation in large-scale online platforms: evaluation of these quantities has $\Omega(N(s))$ computation complexity — at least linear in the number of points in the observed history. For popularity prediction in social media platforms, this number can be large, in the order of millions and possibly larger.

We next discuss the computation complexity of these evaluations for several well-known methods (Reinforced Poisson Process, SEISMIC, Hawkes Intensity Process, and Hawkes with exponential kernel). We do not discuss the computation complexity of deep learning extensions of these models, as they have the same or higher complexity.

**Reinforced Poisson Processes.** The RPP model [40] has stochastic intensity function $\lambda(t) = p\, f(t)\, N(t)$, where $p$ is a positive-valued infection-rate parameter and $f(t)$ is a probability density function (assumed log-normal, with two parameters). This model does not exactly fall in the Hawkes point process framework but is a self-excited point process model. The conditional expected number of points over an arbitrary time horizon is given by

$$\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s] = N(s)\left(e^{p(F(t)-F(s))}-1\right).$$

The model requires tracking the total number of points observed by any given time, which can be efficiently tracked in a streaming computation setting. However, the model is computationally expensive, as it requires fitting model parameters for each content item using an MLE, which requires an iterative optimization method. Specifically, the time complexity is $\Omega(M \times N(s))$, proportional to the number of optimization iterations $M$ (which can be considerably large in practice) times the number of points in the history $N(s)$.

**SEISMIC.** This model [51] is a Hawkes point process model with a power-law kernel $p\,\phi(x)$, where $\phi(x)$ is given in (2). Marks $Y_i$ are defined as the degrees $d_i$ of nodes re-sharing information in an online social network. The two parameters of $\phi(x)$ are hyper-parameters, and an MLE is used to estimate parameter $p$ from the observed part of a cascade. This estimator has closed form:

$$\hat p = \frac{N(s)}{\sum_{i=1}^{N(s)} d_i(s-t_i)}.$$

The original paper [51] uses a smoothed variant of this estimator. The computation complexity for evaluating $\hat p$ is $\Omega(N(s))$.

**Hawkes Intensity Process.** The HIP method [39] assumes a Hawkes point process with a power-law kernel function, estimating model parameters by fitting the expected value of the stochastic intensity function to observed data at fixed time instances. For general Hawkes point processes, the expected value of the stochastic intensity function obeys a convolutional equation, which is leveraged by this approach. It still requires an iterative optimization method and has time complexity comparable to RPP.

**Hawkes with exponential kernel.** For the Hawkes point process with exponentially decaying intensity, by Proposition 3.2, we need only evaluate the stochastic intensity $\lambda(s)$ to compute $\mathbb{E}[N(t)-N(s)\mid\mathcal{F}_s]$. The stochastic intensity $\lambda(s)$ can be approximated by a velocity statistic measuring the local rate of points at time $s$ — e.g., the rate of points observed over $[s-d, s]$ for some fixed $d>0$. Velocity can be efficiently tracked and queried in constant time using a sliding-window algorithm over the stream of observed points [18]. For estimating the other two model parameters, $\rho_1$ and $\beta$, one may use an MLE optimization method, which — as with the methods above — may induce significant computation cost. An alternative is to use an estimator for the effective growth exponent $\alpha$, which is both sufficient for prediction purposes (Proposition 3.2) and can be efficiently estimated (Section 3.2.4).

---

## 5. Experimental Results

### 5.1 Datasets, models and evaluation metrics

**Datasets.** We used datasets containing de-identified public Facebook posts created by pages (Facebook accounts of companies, brands, celebrities, and other public entities) collected over different time periods. These datasets cover a large number of view and reshare events — in the order of billions — and hundreds of thousands of posts. Specifically, we used a dataset of 100 thousand public page posts which were reviewed by moderators but deemed not to violate Facebook Community Standards, created within 2 weeks in October 2020, tracking reshares and views for up to 2 months after creation (with total recorded views in the order of hundreds of billions). We also used a second dataset of 200 thousand randomly sampled public page posts created within 1 week in November 2019, similarly tracked for up to 2 months, collecting timestamps of several billions of events. We used the first dataset to evaluate prediction accuracy for infinite horizons. For validating performance on varied prediction horizons, we used both datasets and obtained similar results; hence for varied prediction horizons we present results only on the second dataset. We believe these datasets are typical and that the claims made would generalize to other datasets.

**Our prediction model.** The Hawkes model is defined in Section 3.2. We use gradient boosted decision trees from the scikit-learn library [20] for point predictors of view counts at given reference horizons and for the effective growth parameter. We use a set of 1,889 features, categorized into content features (properties of the post), page features (properties of the account that created the post), and engagement features (patterns of users' interactions with the post and the page). Appendix A.16 [23] details these feature groups and their cumulative importance for both regressors. As expected, engagement features have the highest importance scores for both regressors. However, long-term patterns of a cascade's growth — as in predicting the effective growth exponent $\alpha$ — are better explained by page characteristics and page-level engagement features. In contrast, content engagement features are by far the most important for popularity prediction over shorter horizons.

**Baselines.** We compare prediction accuracy against several baselines drawn from relevant literature. Our first set of baselines are generative models based on self-excited point processes: a variant of SEISMIC [51] adapted for predicting popularity of Facebook posts following [44], and the RPP model [40]. We used the original source code for SEISMIC¹; for RPP we could not find original source code and reproduced it in Python. These baselines are representative of generative models based on self-excited point processes with manageable computation complexity (in contrast to more complex models combining deep learning with self-excited processes). Our second set of baselines consists of prediction models separately trained for specific reference prediction horizons ("PB"), and a prediction model that uses the horizon as an input feature ("HF"). Further discussion of the baselines follows.

**Evaluation metrics.** Following [51], we evaluate prediction accuracy using Median Absolute Percentage Error (MAPE) and Kendall's τ Rank Correlation; we also report Root Mean Squared Error (RMSE).

¹ http://snap.stanford.edu/seismic/

### 5.2 Predictions for infinite horizons

Here we present numerical results on prediction accuracy of our model compared with two baselines: a variant of SEISMIC and the RPP model (introduced in Section 4). Results demonstrate that our model achieves superior prediction accuracy compared to these baselines by leveraging static features, at a much smaller computation time cost.

We compare against a SEISMIC-CF variant of the model proposed for Facebook cascades in [44], using default values for the constant node degree parameter and kernel function parameters (other settings gave similar results). As shown in Table 1, our model outperforms SEISMIC-CF on both Median APE and Rank Correlation by margins of 13% and 5% respectively. This holds across different splits tested — low vs. high popularity items (less or more than 1,000 views) and early vs. late predictions relative to content age at prediction time (less or more than 24 hours since creation). The performance gap is especially striking under the RMSE metric, where for low popularity items and early predictions, our model is orders of magnitude more accurate than SEISMIC-CF.

**Table 1. Prediction performance for the proposed Hawkes model vs. SEISMIC-CF, overall, and conditional on content popularity (Low, High) or prediction time (Early, Late).**

| Dataset | Hawkes MAPE | Hawkes τ | Hawkes RMSE | SEISMIC-CF MAPE | SEISMIC-CF τ | SEISMIC-CF RMSE |
|---|---|---|---|---|---|---|
| Overall | 0.565 | 0.821 | 2.0e6 | 0.698 | 0.769 | 6.5e6 |
| Low | 0.651 | 0.713 | 9.8e4 | 0.802 | 0.633 | 1.6e7 |
| High | 0.552 | 0.796 | 2.2e6 | 0.685 | 0.744 | 2.4e7 |
| Early | 0.451 | 0.824 | 1.4e6 | 0.667 | 0.752 | 9.9e7 |
| Late | 0.573 | 0.821 | 2.3e6 | 0.737 | 0.762 | 2.8e7 |

We also compared against RPP (Section 4). As discussed, the computation complexity of fitting RPP for each content item is proportional to the product of the number of MLE optimization steps and the number of points in the observed history. In our settings, this took on the order of minutes for high-popularity content items, compared to less than a second for our proposed model. We evaluated RPP on a small subset of content items and achieved a MAPE of 4.1, significantly worse than our model.

### 5.3 Predictions over arbitrary horizons

Here we compare prediction performance against two baseline model types: models separately trained for specific prediction time horizons, and models that use the prediction time horizon as an input feature. Specifically:

**(a) Point-based (PB) models** trained separately for every given prediction time horizon. Although maintaining a family of models for potentially infinite horizons may not be feasible in practice, this approach provides a good estimate of upper-bound performance when a dedicated model is trained for each horizon.

**(b) Horizon-as-feature (HF) models** for popularity prediction that use the prediction time horizon as an input feature. This requires training examples sampled at a multitude of horizons $\delta$, i.e. $Y(\delta;s) = h(\delta, x, \tau(\mathcal{F}_s);\theta)$, with an additional independent variable $\delta$.

PB models are a strong baseline for specific prediction time horizons since they are trained for those specific horizons. HF models are a natural class of prediction models. For training HF models, we sample prediction time horizons between 1h and 7d for each content item, synthetically increasing the training set size — eight-fold for a variant trained on all considered horizons in the range (HF (1h-7d)) and four-fold for a variant trained only on a subset (HF (1h,6h,1d,4d)).

We compare our model, denoted HWK($\delta_1^*,\dots,\delta_m^*$) for given reference prediction time horizons, against these baselines for different reference horizons.

As seen in Figure 1, all considered Hawkes models outperform the HF baselines on longer horizons ($\delta > 24h$), with the best (HWK (6h,1d,4d)) achieving an average decrease of 7% in Median APE and an average increase of 2% in Rank Correlation. The HF model struggles to generalize beyond the horizons it was trained on, as seen from sharp drops in HF (1h,6h,1d,4d)'s performance at $\delta = 3h, 12h, 2d$ compared to the HF (1h-7d) variant trained on the full range. Our model also reaches parity in performance with PB models for $\delta > 24h$, suggesting good generalization capability for long prediction horizons.

*[Figure 1 — Prediction performance for different horizons: median absolute prediction error (left) and rank correlation (right), comparing HWK models with one, two, and three reference time horizons against point-based (PB) and horizon-as-feature (HF) models.]*

Tuning of the reference horizon parameters $\delta$ and performance on cascades of different sizes are further discussed in Appendix A.17 and A.18 [23], respectively.

### 5.4 Computation cost of different methods

We evaluate computation cost by measuring clock time required to predict final cascade size on the testing set, run on a server with 24 Intel Core Processor (Broadwell) CPUs and 114GB RAM. Figure 2 reports mean clock time (ms) for generating predictions on cascades of different observed sizes (normalized by the average value) for SEISMIC-CF and Hawkes models.

As anticipated in Section 4, computational cost for SEISMIC-CF scales linearly with the observed cascade size $N(s)$ — varying up to 4000x between predictions on cascades with a handful of observed events versus millions of events, since SEISMIC-CF requires a pass through all events in the cascade history to yield a prediction. Other considered models require multiple passes through the observed history, so their computation complexity increases even faster.

In contrast, our proposed Hawkes model has constant computation time for making predictions regardless of observed cascade size, since it only requires inference from a few gradient boosted decision tree models. The static and temporal features used (detailed in Appendix A.16 [23]) can be computed efficiently at prediction time — e.g., temporal features are simple counters of events in the observed history, trackable efficiently with a dedicated data structure and fetched in constant time with respect to cascade history size [18].

*[Figure 2 — Computation cost of Hawkes and SEISMIC-CF models as a function of the normalized observed cascade size, showing near-constant clock time for Hawkes vs. linear scaling for SEISMIC-CF.]*

This result confirms the theoretical findings and suggests that our proposed model can effectively operate at Facebook scale.

---

## 6. Conclusion

We proposed a model for popularity prediction of social media items that satisfies a set of design considerations arising in large-scale online platforms: accurate predictions for any given prediction time and horizon, constant-time computation complexity at prediction time, and leveraging both static and temporal features to ensure accurate predictions. The model requires combining only a few point predictors — prediction of the view count acquired up to one or more fixed reference time horizons, and a predictor of the effective popularity growth rate. Prediction accuracy is shown to be competitive with separately trained models for specific prediction time horizons, using a large collection of post sharing data from Facebook. Future work may further explore the space of scalable popularity prediction methods and study the trade-off between computation complexity and prediction accuracy.

---

## References

1. Mohamed Ahmed, Stella Spagna, Felipe Huici, and Saverio Niccolini. 2013. A Peek into the Future: Predicting the Evolution of Popularity in User Generated Content. In *Proc. of ACM WSDM '13*.
2. Sitaram Asur and Bernardo A. Huberman. 2010. Predicting the Future with Social Media. In *Proc. of IEEE/WIC/ACM WI-IAT '10*.
3. Lars Backstrom, Jon Kleinberg, Lillian Lee, and Cristian Danescu-Niculescu-Mizil. 2013. Characterizing and Curating Conversation Threads: Expansion, Focus, Volume, Re-entry. In *Proc. of ACM WSDM '13*.
4. Eytan Bakshy, Brian Karrer, and Lada A. Adamic. 2009. Social Influence and the Diffusion of User-created Content. In *Proc. of ACM EC '09*. 325–334.
5. Eytan Bakshy, Itamar Rosenn, Cameron Marlow, and Lada Adamic. 2012. The Role of Social Networks in Information Diffusion. In *Proc. of WWW '12*. 519–528.
6. Christian Bauckhage, Fabian Hadiji, and Kristian Kersting. 2015. How Viral Are Viral Videos?. In *Proc. of AAAI ICWSM '15*.
7. Christian Bauckhage, Kristian Kersting, and Fabian Hadiji. 2013. Mathematical Models of Fads Explain the Temporal Dynamics of Internet Memes. In *Proc. of AAAI ICWSM '13*.
8. Qi Cao, Huawei Shen, Keting Cen, Wentao Ouyang, and Xueqi Cheng. 2017. DeepHawkes: Bridging the Gap Between Prediction and Understanding of Information Cascades. In *Proc. of ACM CIKM '17*.
9. Qi Cao, Huawei Shen, Jinhua Gao, Bingzheng Wei, and Xueqi Cheng. 2020. Popularity Prediction on Social Platforms with Coupled Graph Neural Networks. In *Proc. of ACM WSDM '20*.
10. George H. Chen, Stanislav Nikolov, and Devavrat Shah. 2013. A Latent Source Model for Nonparametric Time Series Classification. In *Proc. of NIPS '13*.
11. X. Chen, F. Zhou, K. Zhang, G. Trajcevski, T. Zhong, and F. Zhang. 2019. Information Diffusion Prediction via Recurrent Cascades Convolution. In *Proc. of IEEE ICDE '19*.
12. Justin Cheng, Lada Adamic, P. Alex Dow, Jon Michael Kleinberg, and Jure Leskovec. 2014. Can Cascades Be Predicted?. In *Proc. of WWW '14*.
13. Justin Cheng, Lada A. Adamic, Jon M. Kleinberg, and Jure Leskovec. 2016. Do Cascades Recur?. In *Proc. of WWW '16*.
14. Justin Cheng, Jon Kleinberg, Jure Leskovec, David Liben-Nowell, Bogdan State, Karthik Subbian, and Lada Adamic. 2018. Do Diffusion Protocols Govern Cascade Growth?. In *Proc. of AAAI ICWSM '18*.
15. Hyunyoung Choi and Hal Varian. 2012. Predicting the Present with Google Trends. *Economic Record* 88, s1 (2012), 2–9.
16. Peng Cui, Shifei Jin, Linyun Yu, Fei Wang, Wenwu Zhu, and Shiqiang Yang. 2013. Cascading Outbreak Prediction in Networks: A Data-driven Approach. In *Proc. of ACM KDD '13*.
17. Angelos Dassios and Hongbiao Zhao. 2011. A dynamic contagion process. *Advances in Applied Probability* 43, 3 (2011), 814–846.
18. Mayur Datar, Aristides Gionis, Piotr Indyk, and Rajeev Motwani. 2002. Maintaining stream statistics over sliding windows. *SIAM J. Comput.* 31, 6 (2002), 1794–1813.
19. Nan Du, Hanjun Dai, Rakshit Trivedi, Utkarsh Upadhyay, Manuel Gomez-Rodriguez, and Le Song. 2016. Recurrent Marked Temporal Point Processes: Embedding Event History to Vector. In *Proc. of ACM KDD '16*.
20. Jerome H Friedman. 2002. Stochastic gradient boosting. *Computational statistics & data analysis* 38, 4 (2002), 367–378.
21. Daniel Gruhl, R. Guha, David Liben-Nowell, and Andrew Tomkins. 2004. Information Diffusion Through Blogspace. In *Proc. of WWW '04*.
22. Adrien Guille and Hakim Hacid. 2012. A Predictive Model for the Temporal Dynamics of Information Diffusion in Online Social Networks. In *Proc. of WWW '12*.
23. Daniel Haimovich, Dima Karamshuk, Thomas J. Leeper, Evgeniy Riabenko, and Milan Vojnovic. 2021. Scalable Prediction of Information Cascades over Arbitrary Time Horizons. Technical report, https://arxiv.org/abs/2009.02092 (2021).
24. Liangjie Hong, Ovidiu Dan, and Brian D. Davison. 2011. Predicting Popular Messages in Twitter. In *Proc. of WWW '11*.
25. Maximilian Jenders, Gjergji Kasneci, and Felix Naumann. 2013. Analyzing and Predicting Viral Tweets. In *Proc. of WWW '13*.
26. Ryota Kobayashi and Renaud Lambiotte. 2016. TiDeH: Time-Dependent Hawkes Process for Predicting Retweet Dynamics. In *Proc. of AAAI ICWSM '16*.
27. Quyu Kong, Marian-Andrei Rizoiu, and Lexing Xie. 2020. Modeling Information Cascades with Self-Exciting Processes via Generalized Epidemic Models. In *Proc. of ACM WSDM '20*.
28. Andrey Kupavskii, Liudmila Ostroumova, Alexey Umnov, Svyatoslav Usachev, Pavel Serdyukov, Gleb Gusev, and Andrey Kustarev. 2012. Prediction of Retweet Cascade Size over Time. In *Proc. of CIKM '12*.
29. Sylvain Lamprier. 2019. A Recurrent Neural Cascade-based Model for Continuous-Time Diffusion. In *Proc. of ICML '19*.
30. Cheng Li, Jiaqi Ma, Xiaoxiao Guo, and Qiaozhu Mei. 2017. DeepCas: An End-to-end Predictor of Information Cascades. In *Proc. of WWW '17*.
31. Hui Li, Hui Li, and Sourav S. Bhowmick. 2020. CHASSIS: Conformity Meets Online Information Diffusion. In *Proc. of SIGMOD '20*.
32. Dongliang Liao, Jin Xu, Gongfu Li, Weijie Huang, Weiqing Liu, and Jing Li. 2019. Popularity Prediction on Online Articles with Deep Fusion of Temporal Process and Content Features. In *Proc. of the AAAI '19*.
33. Zongyang Ma, Aixin Sun, and Gao Cong. 2013. On predicting the popularity of newly emerging hashtags in Twitter. *Journal of the American Society for Information Science and Technology* 64, 7 (2013), 1399–1410.
34. Yasuko Matsubara, Yasushi Sakurai, B. Aditya Prakash, Lei Li, and Christos Faloutsos. 2012. Rise and Fall Patterns of Information Diffusion: Model and Implications. In *Proc. of ACM KDD '12*.
35. Hongyuan Mei and Jason Eisner. 2017. The Neural Hawkes Process: A Neurally Self-modulating Multivariate Point Process. In *Proc. of NIPS '17*.
36. Swapnil Mishra, Marian-Andrei Rizoiu, and Lexing Xie. 2016. Feature Driven and Point Process Approaches for Popularity Prediction. In *Proc. of ACM CIKM '16*.
37. Nuno Moniz and Luís Torgo. 2019. A review on web content popularity prediction: Issues and open challenges. *Online Social Networks and Media* 12 (2019), 1–20.
38. Marian-Andrei Rizoiu, Swapnil Mishra, Quyu Kong, Mark Carman, and Lexing Xie. 2018. SIR-Hawkes: Linking Epidemic Models and Hawkes Processes to Model Diffusions in Finite Populations. In *Proc. of WWW '18*.
39. Marian-Andrei Rizoiu, Lexing Xie, Scott Sanner, Manuel Cebrian, Honglin Yu, and Pascal Van Hentenryck. 2017. Expecting to Be HIP: Hawkes Intensity Processes for Social Media Popularity. In *Proc. of WWW '17*.
40. Huawei Shen, Dashun Wang, Chaoming Song, and Albert-László Barabási. 2014. Modeling and Predicting Popularity Dynamics via Reinforced Poisson Processes. In *Proc. of AAAI '14*.
41. Aleksandr Simma and Michael I. Jordan. 2010. Modeling Events with Cascades of Poisson Processes. In *Proc. of UAI '10*.
42. Karthik Subbian, B. Aditya Prakash, and Lada Adamic. 2017. Detecting Large Reshare Cascades in Social Networks. In *Proc. of WWW '17*.
43. Gabor Szabo and Bernardo A. Huberman. 2010. Predicting the Popularity of Online Content. *Commun. ACM* 53, 8 (2010), 80–88.
44. Linpeng Tang, Qi Huang, Amit Puntambekar, Ymir Vigfusson, Wyatt Lloyd, and Kai Li. 2017. Popularity Prediction of Facebook Videos for Higher Quality Streaming. In *Proc. of USENIX ATC '17*.
45. Oren Tsur and Ari Rappoport. 2012. What's in a Hashtag?: Content Based Prediction of the Spread of Ideas in Microblogging Communities. In *Proc. of ACM WSDM '12*.
46. James Vincent. 2020. Facebook is now using AI to sort content for quicker moderation. *The Verge* — https://www.theverge.com/2020/11/13/21562596/facebook-ai-moderation.
47. Senzhang Wang, Zhao Yan, Xia Hu, Philip S. Yu, and Zhoujun Li. 2015. Burst Time Prediction in Cascades. In *Proc. of AAAI '15*.
48. Jaewon Yang and Jure Leskovec. 2011. Patterns of Temporal Variation in Online Media. In *Proc. of ACM WSDM '11*.
49. Shuang-Hong Yang and Hongyuan Zha. 2013. Mixture of Mutually Exciting Processes for Viral Diffusion. In *Proc. of ICML '13*.
50. Bowen Zhang and Wing Cheong Lau. 2018. Temporal Modeling of Information Diffusion Using MASEP: Multi-Actor Self-Exciting Processes. In *Proc. of WWW '18*.
51. Qingyuan Zhao, Murat A. Erdogdu, Hera Y. He, Anand Rajaraman, and Jure Leskovec. 2015. SEISMIC: A Self-Exciting Point Process Model for Predicting Tweet Popularity. In *Proc. of ACM KDD '15*.
52. Fan Zhou, Xovee Xu, Goce Trajcevski, and Kunpeng Zhang. 2021. A Survey of Information Cascade Analysis: Models, Predictions, and Recent Advances. *Comput. Surveys* 54, 2 (March 2021).
53. Ke Zhou, Hongyuan Zha, and Le Song. 2013. Learning Social Infectivity in Sparse Low-rank Networks Using Multi-dimensional Hawkes Processes. In *Proc. of AISTATS '13*.
54. Ke Zhou, Hongyuan Zha, and Le Song. 2013. Learning Triggering Kernels for Multi-Dimensional Hawkes Processes. In *Proc. of ICML '13*.