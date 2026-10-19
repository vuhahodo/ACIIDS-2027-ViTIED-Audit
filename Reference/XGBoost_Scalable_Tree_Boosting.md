---
title: XGBoost_Scalable_Tree_Boosting
type: note
permalink: rivf-engagement-benchmark/reference/xgboost-scalable-tree-boosting
---

# XGBoost: A Scalable Tree Boosting System

**Tianqi Chen** — University of Washington — tqchen@cs.washington.edu
**Carlos Guestrin** — University of Washington — guestrin@cs.washington.edu

*KDD '16, August 13–17, 2016, San Francisco, CA, USA*
ACM ISBN 978-1-4503-4232-2/16/08 · DOI: http://dx.doi.org/10.1145/2939672.2939785

---

## Abstract

Tree boosting is a highly effective and widely used machine learning method. In this paper, we describe a scalable end-to-end tree boosting system called XGBoost, which is used widely by data scientists to achieve state-of-the-art results on many machine learning challenges. We propose a novel sparsity-aware algorithm for sparse data and weighted quantile sketch for approximate tree learning. More importantly, we provide insights on cache access patterns, data compression and sharding to build a scalable tree boosting system. By combining these insights, XGBoost scales beyond billions of examples using far fewer resources than existing systems.

**Keywords:** Large-scale Machine Learning

---

## 1. Introduction

Machine learning and data-driven approaches are becoming very important in many areas. Smart spam classifiers protect email by learning from massive amounts of spam data and user feedback; advertising systems learn to match the right ads with the right context; fraud detection systems protect banks from malicious attackers; anomaly event detection systems help experimental physicists find events that lead to new physics. Two important factors drive these successful applications: effective statistical models that capture complex data dependencies, and scalable learning systems that learn the model of interest from large datasets.

Among the machine learning methods used in practice, gradient tree boosting [10]¹ is one technique that shines in many applications. Tree boosting has been shown to give state-of-the-art results on many standard classification benchmarks [16]. LambdaMART [5], a variant of tree boosting for ranking, achieves state-of-the-art results for ranking problems. Besides being used as a stand-alone predictor, it is also incorporated into real-world production pipelines for ad click-through rate prediction [15]. Finally, it is the de-facto choice of ensemble method and is used in challenges such as the Netflix prize [3].

> ¹ Gradient tree boosting is also known as gradient boosting machine (GBM) or gradient boosted regression tree (GBRT)

In this paper, XGBoost is described as a scalable machine learning system for tree boosting, available as an open source package². The impact of the system has been widely recognized in a number of machine learning and data mining challenges. Among the 29 challenge winning solutions³ published at Kaggle's blog during 2015, 17 solutions used XGBoost. Among these solutions, eight solely used XGBoost to train the model, while most others combined XGBoost with neural nets in ensembles. For comparison, the second most popular method, deep neural nets, was used in 11 solutions. The success of the system was also witnessed in KDDCup 2015, where XGBoost was used by every winning team in the top-10. Moreover, the winning teams reported that ensemble methods outperform a well-configured XGBoost by only a small amount [1].

> ² https://github.com/dmlc/xgboost
> ³ Solutions come from the top-3 teams of each competition.

These results demonstrate that the system gives state-of-the-art results on a wide range of problems. Examples of the problems in these winning solutions include: store sales prediction; high energy physics event classification; web text classification; customer behavior prediction; motion detection; ad click-through rate prediction; malware classification; product categorization; hazard risk prediction; massive online course dropout rate prediction. While domain-dependent data analysis and feature engineering play an important role in these solutions, the fact that XGBoost is the consensus choice of learner shows the impact and importance of the system and tree boosting.

The most important factor behind the success of XGBoost is its scalability in all scenarios. The system runs more than ten times faster than existing popular solutions on a single machine and scales to billions of examples in distributed or memory-limited settings. This scalability is due to several important systems and algorithmic optimizations: a novel tree learning algorithm for handling sparse data; a theoretically justified weighted quantile sketch procedure that enables handling instance weights in approximate tree learning; parallel and distributed computing that makes learning faster and enables quicker model exploration; and exploitation of out-of-core computation that enables data scientists to process hundreds of millions of examples on a desktop. Combining these techniques makes an end-to-end system that scales to even larger data with the least amount of cluster resources.

The major contributions of this paper are:

- Designing and building a highly scalable end-to-end tree boosting system.
- Proposing a theoretically justified weighted quantile sketch for efficient proposal calculation.
- Introducing a novel sparsity-aware algorithm for parallel tree learning.
- Proposing an effective cache-aware block structure for out-of-core tree learning.

While there are some existing works on parallel tree boosting [22, 23, 19], directions such as out-of-core computation, cache-aware, and sparsity-aware learning have not been explored. An end-to-end system that combines all of these aspects gives a novel solution for real-world use-cases, enabling data scientists and researchers to build powerful variants of tree boosting algorithms [7, 8]. Additional improvements are also made in proposing a regularized learning objective, included for completeness.

The remainder of the paper reviews tree boosting and introduces a regularized objective (Sec. 2), describes split finding methods (Sec. 3) and system design (Sec. 4) with relevant experimental results, discusses related work (Sec. 5), presents detailed end-to-end evaluations (Sec. 6), and concludes (Sec. 7).

---

## 2. Tree Boosting in a Nutshell

### 2.1 Regularized Learning Objective

For a given dataset with *n* examples and *m* features 𝒟 = {(xᵢ, yᵢ)} (|𝒟| = n, xᵢ ∈ ℝᵐ, yᵢ ∈ ℝ), a tree ensemble model (Fig. 1) uses *K* additive functions to predict the output:

$$\hat{y}_i = \phi(\mathbf{x}_i) = \sum_{k=1}^{K} f_k(\mathbf{x}_i), \quad f_k \in \mathcal{F} \tag{1}$$

where ℱ = {f(x) = w_{q(x)}} (q: ℝᵐ → T, w ∈ ℝᵀ) is the space of regression trees (CART). Here *q* represents the structure of each tree that maps an example to the corresponding leaf index, *T* is the number of leaves, and each *fₖ* corresponds to an independent tree structure *q* and leaf weights *w*. Unlike decision trees, each regression tree contains a continuous score on each leaf, denoted *wᵢ*.

*Figure 1 (Tree Ensemble Model)* shows the final prediction for a given example is the sum of predictions from each tree.

To learn the set of functions used in the model, the following regularized objective is minimized:

$$\mathcal{L}(\phi) = \sum_i l(\hat{y}_i, y_i) + \sum_k \Omega(f_k), \quad \text{where } \Omega(f) = \gamma T + \frac{1}{2}\lambda\|w\|^2 \tag{2}$$

Here *l* is a differentiable convex loss function measuring the difference between prediction ŷᵢ and target yᵢ. The term Ω penalizes model complexity (i.e., the regression tree functions), helping smooth final learnt weights to avoid overfitting. Intuitively, the regularized objective tends to select simple and predictive functions. A similar regularization technique is used in Regularized Greedy Forest (RGF) [25], but this objective and learning algorithm are simpler and easier to parallelize. When the regularization parameter is set to zero, the objective reduces to traditional gradient tree boosting.

### 2.2 Gradient Tree Boosting

The tree ensemble model in Eq. (2) includes functions as parameters and cannot be optimized using traditional optimization methods in Euclidean space. Instead, the model is trained additively. Let ŷᵢ^(t) be the prediction of the *i*-th instance at the *t*-th iteration; *fₜ* needs to be added to minimize:

$$\mathcal{L}^{(t)} = \sum_{i=1}^n l(y_i, \hat{y}_i^{(t-1)} + f_t(\mathbf{x}_i)) + \Omega(f_t)$$

This means greedily adding the *fₜ* that most improves the model per Eq. (2). A second-order approximation can be used to quickly optimize the objective in the general setting [12]:

$$\mathcal{L}^{(t)} \simeq \sum_{i=1}^n [l(y_i, \hat{y}^{(t-1)}) + g_i f_t(\mathbf{x}_i) + \frac{1}{2}h_i f_t^2(\mathbf{x}_i)] + \Omega(f_t)$$

where gᵢ = ∂_{ŷ^(t-1)} l(yᵢ, ŷ^(t-1)) and hᵢ = ∂²_{ŷ^(t-1)} l(yᵢ, ŷ^(t-1)) are first and second order gradient statistics on the loss function. Removing constant terms gives the simplified objective at step *t*:

$$\tilde{\mathcal{L}}^{(t)} = \sum_{i=1}^n [g_i f_t(\mathbf{x}_i) + \frac{1}{2}h_i f_t^2(\mathbf{x}_i)] + \Omega(f_t) \tag{3}$$

Define Iⱼ = {i | q(xᵢ) = j} as the instance set of leaf *j*. Eq. (3) can be rewritten by expanding Ω:

$$\tilde{\mathcal{L}}^{(t)} = \sum_{j=1}^T \left[\left(\sum_{i \in I_j} g_i\right)w_j + \frac{1}{2}\left(\sum_{i \in I_j} h_i + \lambda\right)w_j^2\right] + \gamma T \tag{4}$$

For a fixed structure q(x), the optimal weight w*ⱼ of leaf *j* is:

$$w_j^* = -\frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda} \tag{5}$$

and the corresponding optimal value:

$$\tilde{\mathcal{L}}^{(t)}(q) = -\frac{1}{2}\sum_{j=1}^T \frac{(\sum_{i \in I_j} g_i)^2}{\sum_{i \in I_j} h_i + \lambda} + \gamma T \tag{6}$$

Eq. (6) can be used as a scoring function to measure the quality of a tree structure *q* — similar to the impurity score for evaluating decision trees, but derived for a wider range of objective functions. *Figure 2* illustrates the structure score calculation: summing gradient and second-order gradient statistics on each leaf, then applying the scoring formula.

Normally it is impossible to enumerate all possible tree structures *q*. A greedy algorithm that starts from a single leaf and iteratively adds branches is used instead. Assuming Iₗ and Iᵣ are the instance sets of left and right nodes after a split, with I = Iₗ ∪ Iᵣ, the loss reduction after the split is:

$$\mathcal{L}_{split} = \frac{1}{2}\left[\frac{(\sum_{i \in I_L} g_i)^2}{\sum_{i \in I_L} h_i + \lambda} + \frac{(\sum_{i \in I_R} g_i)^2}{\sum_{i \in I_R} h_i + \lambda} - \frac{(\sum_{i \in I} g_i)^2}{\sum_{i \in I} h_i + \lambda}\right] - \gamma \tag{7}$$

This formula is usually used in practice for evaluating split candidates.

### 2.3 Shrinkage and Column Subsampling

Besides the regularized objective, two additional techniques further prevent overfitting:

**Shrinkage**, introduced by Friedman [11], scales newly added weights by a factor η after each tree boosting step. Similar to a learning rate in stochastic optimization, shrinkage reduces the influence of each individual tree and leaves space for future trees to improve the model.

**Column (feature) subsampling** — used in RandomForest [4, 13] and implemented in the commercial software TreeNet⁴ for gradient boosting, but not in existing open-source packages. According to user feedback, column subsampling prevents overfitting even more than traditional row subsampling (also supported), and speeds up computations of the parallel algorithm described later.

> ⁴ https://www.salford-systems.com/products/treenet

---

## 3. Split Finding Algorithms

### 3.1 Basic Exact Greedy Algorithm

One of the key problems in tree learning is finding the best split as indicated by Eq. (7). A split finding algorithm enumerates over all possible splits on all features — called the **exact greedy algorithm**. Most existing single-machine tree boosting implementations, such as scikit-learn [20], R's gbm [21], and the single machine version of XGBoost, support the exact greedy algorithm (Algorithm 1). It is computationally demanding to enumerate all possible splits for continuous features; to do so efficiently, the algorithm first sorts the data according to feature values and visits the data in sorted order to accumulate gradient statistics for the structure score in Eq. (7).

**Algorithm 1: Exact Greedy Algorithm for Split Finding**
```
Input: I, instance set of current node
Input: d, feature dimension
gain ← 0
G ← Σ_{i∈I} g_i, H ← Σ_{i∈I} h_i
for k = 1 to m do
    G_L ← 0, H_L ← 0
    for j in sorted(I, by x_jk) do
        G_L ← G_L + g_j, H_L ← H_L + h_j
        G_R ← G − G_L, H_R ← H − H_L
        score ← max(score, G_L²/(H_L+λ) + G_R²/(H_R+λ) − G²/(H+λ))
    end
end
Output: Split with max score
```

### 3.2 Approximate Algorithm

The exact greedy algorithm is very powerful since it enumerates over all possible splitting points greedily, but it is impossible to do so efficiently when data does not fit entirely into memory — the same problem arises in the distributed setting. An approximate algorithm is needed to support effective gradient tree boosting in these settings.

An approximate framework is summarized in Algorithm 2, resembling ideas from past literature [17, 2, 22]. The algorithm first proposes candidate splitting points according to percentiles of feature distribution, then maps continuous features into buckets split by these candidate points, aggregates statistics, and finds the best solution among proposals based on the aggregated statistics.

**Algorithm 2: Approximate Algorithm for Split Finding**
```
for k = 1 to m do
    Propose S_k = {s_k1, s_k2, ..., s_kl} by percentiles on feature k.
    Proposal can be done per tree (global), or per split (local).
end
for k = 1 to m do
    G_kv ← Σ_{j ∈ {j | s_k,v ≥ x_jk > s_k,v−1}} g_j
    H_kv ← Σ_{j ∈ {j | s_k,v ≥ x_jk > s_k,v−1}} h_j
end
Follow same step as in previous section to find max score only among proposed splits.
```

There are two variants of the algorithm, depending on when the proposal is given. The **global** variant proposes all candidate splits during the initial phase of tree construction and uses the same proposals for split finding at all levels. The **local** variant re-proposes after each split. The global method requires fewer proposal steps but usually needs more candidate points since candidates aren't refined after each split; the local proposal refines candidates after splits and can potentially be more appropriate for deeper trees.

*Figure 3* compares different algorithms on a Higgs boson dataset, showing local proposals indeed require fewer candidates, while global proposals can be as accurate as local ones given enough candidates.

Most existing approximate algorithms for distributed tree learning also follow this framework. It is also possible to directly construct approximate histograms of gradient statistics [22], or use other binning strategies instead of quantile [17]. The quantile strategy benefits from being distributable and recomputable. Figure 3 also shows the quantile strategy can achieve the same accuracy as exact greedy given a reasonable approximation level.

The system efficiently supports exact greedy for the single machine setting, as well as approximate algorithms with both local and global proposal methods for all settings.

### 3.3 Weighted Quantile Sketch

One important step in the approximate algorithm is proposing candidate split points. Usually percentiles of a feature are used to distribute candidates evenly on the data. Formally, let multi-set 𝒟ₖ = {(x₁ₖ,h₁), (x₂ₖ,h₂), ..., (xₙₖ,hₙ)} represent the *k*-th feature values and second-order gradient statistics of each training instance. A rank function rₖ: ℝ → [0, +∞) is defined as:

$$r_k(z) = \frac{1}{\sum_{(x,h)\in D_k} h}\sum_{(x,h)\in D_k, x<z} h \tag{8}$$

representing the proportion of instances whose feature value *k* is smaller than *z*. The goal is to find candidate split points {sₖ₁, sₖ₂, ..., sₖₗ} such that:

$$|r_k(s_{k,j}) - r_k(s_{k,j+1})| < \epsilon, \quad s_{k1} = \min_i x_{ik}, \; s_{kl} = \max_i x_{ik} \tag{9}$$

Here ε is an approximation factor, meaning roughly 1/ε candidate points. Each data point is weighted by hᵢ. To see why hᵢ represents the weight, Eq. (3) can be rewritten as:

$$\sum_{i=1}^n \frac{1}{2}h_i(f_t(\mathbf{x}_i) - g_i/h_i)^2 + \Omega(f_t) + \text{constant}$$

which is exactly a weighted squared loss with labels gᵢ/hᵢ and weights hᵢ. For large datasets, finding candidate splits satisfying the criteria is non-trivial. When every instance has equal weights, an existing algorithm called quantile sketch [14, 24] solves the problem — but there is no existing quantile sketch for weighted datasets. Most existing approximate algorithms either resort to sorting on a random subset of data (with a chance of failure) or heuristics without theoretical guarantee.

To solve this, a novel **distributed weighted quantile sketch algorithm** is introduced that can handle weighted data with a provable theoretical guarantee. The general idea is to propose a data structure that supports *merge* and *prune* operations, each proven to maintain a certain accuracy level. A detailed description and proofs are given in the supplementary material⁵.

> ⁵ http://homes.cs.washington.edu/~tqchen/pdf/xgboost-supp.pdf

### 3.4 Sparsity-aware Split Finding

In many real-world problems, it is quite common for input x to be sparse. Possible causes include: 1) missing values in the data; 2) frequent zero entries in the statistics; and 3) artifacts of feature engineering such as one-hot encoding. It's important to make the algorithm aware of the sparsity pattern in the data. A **default direction** is proposed in each tree node (*Figure 4*): when a value is missing in the sparse matrix x, the instance is classified into the default direction. There are two choices of default direction in each branch, and the optimal directions are learnt from the data (Algorithm 3).

**Algorithm 3: Sparsity-aware Split Finding**
```
Input: I, instance set of current node
Input: I_k = {i ∈ I | x_ik ≠ missing}
Input: d, feature dimension
(Also applies to the approximate setting, only collect statistics of non-missing entries into buckets)
gain ← 0
G ← Σ_{i∈I} g_i, H ← Σ_{i∈I} h_i
for k = 1 to m do
    // enumerate missing value goto right
    G_L ← 0, H_L ← 0
    for j in sorted(I_k, ascending order by x_jk) do
        G_L ← G_L + g_j, H_L ← H_L + h_j
        G_R ← G − G_L, H_R ← H − H_L
        score ← max(score, G_L²/(H_L+λ) + G_R²/(H_R+λ) − G²/(H+λ))
    end
    // enumerate missing value goto left
    G_R ← 0, H_R ← 0
    for j in sorted(I_k, descending order by x_jk) do
        G_R ← G_R + g_j, H_R ← H_R + h_j
        G_L ← G − G_R, H_L ← H − H_R
        score ← max(score, G_L²/(H_L+λ) + G_R²/(H_R+λ) − G²/(H+λ))
    end
end
Output: Split and default directions with max gain
```

The key improvement is to only visit non-missing entries Iₖ. The algorithm treats non-presence as a missing value and learns the best direction to handle missing values; the same algorithm can also apply when non-presence corresponds to a user-specified value, by limiting enumeration only to consistent solutions.

Most existing tree learning algorithms are either only optimized for dense data or need specific procedures for limited cases like categorical encoding. XGBoost handles all sparsity patterns in a unified way, exploiting sparsity to make computation complexity linear to the number of non-missing entries. *Figure 5* shows the comparison of sparsity-aware vs. naive implementation on an Allstate-10K dataset: the sparsity-aware algorithm runs 50 times faster than the naive version, confirming the importance of the approach.

---

## 4. System Design

### 4.1 Column Block for Parallel Learning

The most time-consuming part of tree learning is getting data into sorted order. To reduce sorting cost, data is stored in in-memory units called **block**. Data in each block is stored in the compressed column (CSC) format, with each column sorted by the corresponding feature value. This input data layout only needs to be computed once before training and can be reused in later iterations (*Figure 6*).

In the exact greedy algorithm, the entire dataset is stored in a single block, and the split search algorithm runs by linearly scanning over the pre-sorted entries — split finding of all leaves is done collectively, so one scan over the block collects statistics for split candidates in all leaf branches.

The block structure also helps with approximate algorithms: multiple blocks can be used, each corresponding to a subset of rows, distributed across machines or stored on disk in the out-of-core setting. Using the sorted structure, the quantile finding step becomes a linear scan over sorted columns — especially valuable for local proposal algorithms where candidates are generated frequently at each branch. Binary search in histogram aggregation also becomes a linear-time merge-style algorithm.

Collecting statistics for each column can be parallelized, giving a parallel algorithm for split finding. The column block structure also supports column subsampling, since it's easy to select a subset of columns in a block.

**Time Complexity Analysis:** Let *d* be the maximum tree depth and *K* the total number of trees. For the exact greedy algorithm, the original sparsity-aware algorithm's time complexity is O(Kd‖x‖₀ log n), where ‖x‖₀ denotes the number of non-missing entries. Tree boosting on the block structure only costs O(Kd‖x‖₀ + ‖x‖₀ log n), where the second term is a one-time preprocessing cost that can be amortized — saving an additional log n factor, significant when n is large. For the approximate algorithm, the original algorithm with binary search is O(Kd‖x‖₀ log q), where q is the number of proposal candidates (usually between 32 and 100). Using the block structure reduces this to O(Kd‖x‖₀ + ‖x‖₀ log B), where B is the maximum number of rows in each block — again saving the additional log q factor.

### 4.2 Cache-aware Access

While the block structure optimizes computation complexity of split finding, it requires indirect fetches of gradient statistics by row index, since values are accessed in order of feature — a non-continuous memory access. A naive implementation introduces immediate read/write dependency between accumulation and non-continuous memory fetch (*Figure 8*), which slows down split finding when gradient statistics don't fit into CPU cache.

For the exact greedy algorithm, this is alleviated with a **cache-aware prefetching algorithm**: an internal buffer is allocated in each thread, gradient statistics are fetched into it, and accumulation is performed in a mini-batch manner. This changes the direct read/write dependency to a longer dependency, reducing runtime overhead when the number of rows is large. *Figure 7* compares cache-aware vs. non-cache-aware algorithms on the Higgs and Allstate datasets — the cache-aware implementation runs twice as fast when the dataset is large.

For approximate algorithms, the problem is solved by choosing a correct **block size** — defined as the maximum number of examples contained in a block, reflecting the cache storage cost of gradient statistics. An overly small block size results in inefficient parallelization; overly large blocks cause cache misses. *Figure 9* compares various block size choices on two datasets, validating that choosing 2¹⁶ examples per block balances cache property and parallelization.

### 4.3 Blocks for Out-of-core Computation

One goal of the system is to fully utilize a machine's resources, including disk space to handle data that doesn't fit into main memory. For out-of-core computation, data is divided into multiple blocks stored on disk, with an independent thread pre-fetching each block into a main memory buffer so computation can happen concurrently with disk reading. Two techniques are mainly used to improve throughput:

**Block Compression:** Blocks are compressed by columns and decompressed on the fly by an independent thread when loading into memory, trading some decompression computation for reduced disk reading cost. A general-purpose compression algorithm is used for feature values; for the row index, the index is offset from the block's beginning index and stored using a 16-bit integer, requiring 2¹⁶ examples per block — confirmed to be a good setting. Across most tested datasets, roughly 26% to 29% compression ratio was achieved.

**Block Sharding:** Data is sharded onto multiple disks in an alternative manner. A pre-fetcher thread is assigned to each disk, fetching data into an in-memory buffer; the training thread alternately reads from each buffer, increasing disk reading throughput when multiple disks are available.

---

## 5. Related Works

The system implements gradient boosting [10], performing additive optimization in functional space. Gradient tree boosting has been successfully used in classification [12], learning to rank [5], structured prediction [8], and other fields. XGBoost incorporates a regularized model to prevent overfitting, resembling previous work on regularized greedy forest [25] but with a simplified objective and algorithm for parallelization. Column sampling is a simple but effective technique borrowed from RandomForest [4]. While sparsity-aware learning is essential in other model types such as linear models [9], few works on tree learning have considered this topic in a principled way — the algorithm proposed here is the first unified approach to handle all kinds of sparsity patterns.

Several existing works parallelize tree learning [22, 19], most falling into the approximate framework described in this paper. It's also possible to partition data by columns [23] and apply the exact greedy algorithm — also supported in this framework, along with cache-aware pre-fetching techniques. While most existing works focus on the algorithmic aspect of parallelization, this work improves in two unexplored system directions: out-of-core computation and cache-aware learning, providing an end-to-end system for large-scale problems with very limited computing resources. Table 1 summarizes the comparison between this system and existing open-source implementations.

### Table 1: Comparison of major tree boosting systems

| System | exact greedy | approximate global | approximate local | out-of-core | sparsity-aware | parallel |
|---|---|---|---|---|---|---|
| **XGBoost** | yes | yes | yes | yes | yes | yes |
| pGBRT | no | no | yes | no | no | yes |
| Spark MLLib | no | yes | no | no | partially | yes |
| H2O | no | yes | no | no | partially | yes |
| scikit-learn | yes | no | no | no | no | no |
| R GBM | yes | no | no | no | partially | no |

Quantile summary (without weights) is a classical problem in the database community [14, 24]. However, the approximate tree boosting algorithm reveals a more general problem — finding quantiles on weighted data. To the best of the authors' knowledge, the weighted quantile sketch proposed in this paper is the first method to solve this problem, and it is not specific to tree learning — it can benefit other applications in data science and machine learning.

---

## 6. End to End Evaluations

### 6.1 System Implementation

XGBoost is implemented as a portable and reusable open source package⁶. It supports various weighted classification and rank objective functions, as well as user-defined objective functions. It's available in popular languages such as Python, R, and Julia, and integrates naturally with language-native data science pipelines such as scikit-learn. The distributed version is built on top of the rabit library⁷ for allreduce, running natively on Hadoop, MPI Sun Grid Engine, and enabling distributed XGBoost on JVM big-data stacks such as Flink and Spark. It has also been integrated into Alibaba's cloud platform Tianchi⁸.

> ⁶ https://github.com/dmlc/xgboost
> ⁷ https://github.com/dmlc/rabit
> ⁸ https://tianchi.aliyun.com

### 6.2 Dataset and Setup

Four datasets were used in the experiments (Table 2), sometimes as randomly selected subsets denoted with a suffix (e.g., Allstate-10K).

### Table 2: Datasets used in the experiments

| Dataset | n | m | Task |
|---|---|---|---|
| Allstate | 10 M | 4227 | Insurance claim classification |
| Higgs Boson | 10 M | 28 | Event classification |
| Yahoo LTRC | 473K | 700 | Learning to Rank |
| Criteo | 1.7 B | 67 | Click through rate prediction |

- **Allstate insurance claim dataset⁹:** predicting the likelihood and cost of an insurance claim given different risk factors (simplified to predicting likelihood only); used to evaluate the sparsity-aware algorithm (Sec. 3.4), with sparse features mostly from one-hot encoding. 10M instances used as training set.
- **Higgs boson dataset¹⁰:** from high energy physics, produced using Monte Carlo simulations, containing 21 kinematic properties plus 7 derived physics quantities. Task: classify whether an event corresponds to the Higgs boson. 10M instances used as training set.
- **Yahoo! learning to rank challenge dataset [6]:** one of the most commonly used learning-to-rank benchmarks, with 20K web search queries each corresponding to ~22 documents. Official train/test split used.
- **Criteo terabyte click log dataset¹¹:** used to evaluate scaling in out-of-core and distributed settings. Contains 13 integer features and 26 ID features; preprocessed by calculating average CTR and count statistics of ID features on the first ten days, replacing ID features with count statistics for the next ten days of training. The training set after preprocessing contains 1.7 billion instances with 67 features, totaling more than one terabyte in LibSVM format.

> ⁹ https://www.kaggle.com/c/ClaimPredictionChallenge
> ¹⁰ https://archive.ics.uci.edu/ml/datasets/HIGGS
> ¹¹ http://labs.criteo.com/downloads/download-terabyte-click-logs/

The first three datasets were used for the single-machine parallel setting, and the last for distributed and out-of-core settings. Single-machine experiments were conducted on a Dell PowerEdge R420 with two eight-core Intel Xeon (E5-2470) (2.3GHz) and 64GB of memory, using all available cores unless otherwise specified. In all experiments, trees were boosted with maximum depth 8, shrinkage 0.1, and no column subsampling unless explicitly specified.

### 6.3 Classification

XGBoost's performance was evaluated on a single machine using the exact greedy algorithm on Higgs-1M data, compared against scikit-learn and R's GBM. Since scikit-learn only handles non-sparse input, the dense Higgs dataset was chosen, using the 1M subset so scikit-learn finishes in reasonable time.

### Table 3: Comparison of Exact Greedy Methods with 500 trees on Higgs-1M data

| Method | Time per Tree (sec) | Test AUC |
|---|---|---|
| XGBoost | 0.6841 | 0.8304 |
| XGBoost (colsample=0.5) | 0.6401 | 0.8245 |
| scikit-learn | 28.51 | 0.8302 |
| R.gbm | 1.032 | 0.6224 |

R's GBM uses a greedy approach that only expands one branch of a tree, making it faster but resulting in lower accuracy, while both scikit-learn and XGBoost learn a full tree. Both XGBoost and scikit-learn outperform R's GBM, while XGBoost runs more than 10x faster than scikit-learn. Column subsampling gave slightly worse performance than using all features in this experiment, likely because there are few important features in this dataset.

### 6.4 Learning to Rank

XGBoost's performance was evaluated against pGBRT [22], the best previously published system for this task.

### Table 4: Comparison of Learning to Rank with 500 trees on Yahoo! LTRC Dataset

| Method | Time per Tree (sec) | NDCG@10 |
|---|---|---|
| XGBoost | 0.826 | 0.7892 |
| XGBoost (colsample=0.5) | 0.506 | 0.7913 |
| pGBRT [22] | 2.576 | 0.7915 |

XGBoost runs exact greedy algorithm, while pGBRT only supports an approximate algorithm. XGBoost runs faster (Fig. 10); subsampling columns not only reduces running time but also gives slightly higher performance for this problem, likely because subsampling helps prevent overfitting.

### 6.5 Out-of-core Experiment

The system was evaluated in the out-of-core setting on the criteo data, using one AWS c3.8xlarge machine (32 vcores, two 320 GB SSD, 60 GB RAM). Results (*Figure 11*) show that compression speeds up computation by a factor of three, and sharding into two disks gives another 2x speedup. Using a very large dataset to drain the system file cache reveals a transition point when the system runs out of file cache; the transition in the final (compression+shard) method is less dramatic due to larger disk throughput and better resource utilization. The final method processes 1.7 billion examples on a single machine.

### 6.6 Distributed Experiment

The system was evaluated in the distributed setting using a YARN cluster on EC2 with m3.2xlarge machines (8 virtual cores, 30GB RAM, two 80GB SSD local disks each), with the dataset stored on AWS S3 instead of HDFS.

Compared against two production-level distributed systems, Spark MLLib [18] and H2O¹², on 32 m3.2xlarge machines with varying input sizes: both baseline systems are in-memory analytics frameworks needing to store data in RAM, while XGBoost can switch to out-of-core settings when running out of memory. XGBoost runs faster than the baseline systems and is able to scale smoothly to all 1.7 billion examples with the given limited computing resources, while the baseline systems can only handle a subset of the data with the given resources (*Figure 12*). XGBoost runs more than 10x faster than Spark per iteration and 2.2x as fast as H2O's optimized version (though H2O is slow in loading data, giving worse end-to-end time); Spark suffers from a drastic slowdown when running out of memory.

> ¹² www.h2o.ai

XGBoost's scaling property was also evaluated by varying the number of machines (*Figure 13*): performance scales linearly (slightly super-linear, since more machines result in more file cache) as more machines are added. XGBoost can process the entire 1.7 billion dataset using as little as four machines.

---

## 7. Conclusion

This paper described the lessons learnt when building XGBoost, a scalable tree boosting system widely used by data scientists that provides state-of-the-art results on many problems. A novel sparsity-aware algorithm for handling sparse data was proposed, along with a theoretically justified weighted quantile sketch for approximate learning. The experience shows that cache access patterns, data compression, and sharding are essential elements for building a scalable end-to-end system for tree boosting — lessons that can be applied to other machine learning systems as well. By combining these insights, XGBoost is able to solve real-world scale problems using a minimal amount of resources.

---

## Acknowledgments

The authors thank Tyler B. Johnson, Marco Tulio Ribeiro, Sameer Singh, and Arvind Krishnamurthy for their valuable feedback, and Tong He, Bing Xu, Michael Benesty, Yuan Tang, Hongliang Liu, Qiang Kou, Nan Zhu, and all other contributors in the XGBoost community. This work was supported in part by ONR (PECASE) N000141010672, NSF IIS 1258741, and the TerraSwarm Research Center sponsored by MARCO and DARPA.

---

## References

1. R. Bekkerman. The present and the future of the KDD Cup competition: an outsider's perspective.
2. R. Bekkerman, M. Bilenko, and J. Langford. *Scaling Up Machine Learning: Parallel and Distributed Approaches.* Cambridge University Press, New York, NY, USA, 2011.
3. J. Bennett and S. Lanning. The Netflix prize. In *Proceedings of the KDD Cup Workshop 2007*, pages 3–6, New York, Aug. 2007.
4. L. Breiman. Random forests. *Machine Learning*, 45(1):5–32, Oct. 2001.
5. C. Burges. From ranknet to lambdarank to lambdamart: An overview. *Learning*, 11:23–581, 2010.
6. O. Chapelle and Y. Chang. Yahoo! Learning to Rank Challenge Overview. *Journal of Machine Learning Research - W & CP*, 14:1–24, 2011.
7. T. Chen, H. Li, Q. Yang, and Y. Yu. General functional matrix factorization using gradient boosting. In *ICML'13*, volume 1, pages 436–444, 2013.
8. T. Chen, S. Singh, B. Taskar, and C. Guestrin. Efficient second-order gradient boosting for conditional random fields. In *AISTATS'15*, volume 1, 2015.
9. R.-E. Fan, K.-W. Chang, C.-J. Hsieh, X.-R. Wang, and C.-J. Lin. LIBLINEAR: A library for large linear classification. *Journal of Machine Learning Research*, 9:1871–1874, 2008.
10. J. Friedman. Greedy function approximation: a gradient boosting machine. *Annals of Statistics*, 29(5):1189–1232, 2001.
11. J. Friedman. Stochastic gradient boosting. *Computational Statistics & Data Analysis*, 38(4):367–378, 2002.
12. J. Friedman, T. Hastie, and R. Tibshirani. Additive logistic regression: a statistical view of boosting. *Annals of Statistics*, 28(2):337–407, 2000.
13. J. H. Friedman and B. E. Popescu. Importance sampled learning ensembles, 2003.
14. M. Greenwald and S. Khanna. Space-efficient online computation of quantile summaries. In *ACM SIGMOD 2001*, pages 58–66, 2001.
15. X. He, J. Pan, O. Jin, T. Xu, B. Liu, T. Xu, Y. Shi, A. Atallah, R. Herbrich, S. Bowers, and J. Q. n. Candela. Practical lessons from predicting clicks on ads at Facebook. In *ADKDD'14*, 2014.
16. P. Li. Robust Logitboost and adaptive base class (ABC) Logitboost. In *UAI'10*, pages 302–311, 2010.
17. P. Li, Q. Wu, and C. J. Burges. Mcrank: Learning to rank using multiple classification and gradient boosting. In *NeurIPS 20*, pages 897–904, 2008.
18. X. Meng, J. Bradley, B. Yavuz, E. Sparks, S. Venkataraman, D. Liu, J. Freeman, D. Tsai, M. Amde, S. Owen, D. Xin, R. Xin, M. J. Franklin, R. Zadeh, M. Zaharia, and A. Talwalkar. MLlib: Machine learning in Apache Spark. *Journal of Machine Learning Research*, 17(34):1–7, 2016.
19. B. Panda, J. S. Herbach, S. Basu, and R. J. Bayardo. Planet: Massively parallel learning of tree ensembles with MapReduce. *Proceedings of VLDB Endowment*, 2(2):1426–1437, Aug. 2009.
20. F. Pedregosa, G. Varoquaux, A. Gramfort, V. Michel, B. Thirion, O. Grisel, M. Blondel, P. Prettenhofer, R. Weiss, V. Dubourg, J. Vanderplas, A. Passos, D. Cournapeau, M. Brucher, M. Perrot, and E. Duchesnay. Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12:2825–2830, 2011.
21. G. Ridgeway. Generalized Boosted Models: A guide to the gbm package.
22. S. Tyree, K. Weinberger, K. Agrawal, and J. Paykin. Parallel boosted regression trees for web search ranking. In *WWW 2011*, pages 387–396. ACM, 2011.
23. J. Ye, J.-H. Chow, J. Chen, and Z. Zheng. Stochastic gradient boosted distributed decision trees. In *CIKM '09*.
24. Q. Zhang and W. Wang. A fast algorithm for approximate quantiles in high speed data streams. In *SSDBM 2007*.
25. T. Zhang and R. Johnson. Learning nonlinear functions using regularized greedy forest. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 36(5), 2014.