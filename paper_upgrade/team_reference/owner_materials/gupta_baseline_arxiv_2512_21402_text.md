---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/owner-materials/gupta-baseline-arxiv-2512-21402-text
title: gupta_baseline_arxiv_2512_21402_text
type: note
---

=== p1 ===
Understanding Virality: A Rubric based Vision-Language Model
Framework for Short-Form Edutainment Evaluation
Arnav Gupta1, Gurekas Singh Sahney1, Hardik Rathi1,
Abhishek Chandwani2, Ishaan Gupta2, Pratik Narang1, Dhruv Kumar1
1Birla Institute of Technology and Science, Pilani
2GenimeLabs
Corresponding author: f20221270@pilani.bits-pilani.ac.in
Abstract
Evaluating short-form video content requires
moving beyond surface-level quality metrics
toward human-aligned, multimodal reasoning.
While existing frameworks like VideoScore-2
assess visual and semantic fidelity, they do
not capture how specific audiovisual attributes
drive real audience engagement.
In this
work, we propose a data-driven evaluation
framework that uses Vision-Language Models
(VLMs) to extract unsupervised audiovisual
features,
clusters them into interpretable
factors,
and
trains
a
regression-based
evaluator to predict engagement on short-form
edutainment videos.
Our curated YouTube
Shorts dataset enables systematic analysis of
how VLM-derived features relate to human
engagement behavior.
Experiments show
strong correlations between predicted and
actual engagement, demonstrating that our
lightweight, feature-based evaluator provides
interpretable
and
scalable
assessments
compared
to
traditional
metrics
(e.g.,
SSIM, FID). By grounding evaluation in
both multimodal feature importance and
human-centered
engagement
signals,
our
approach
advances
toward
robust
and
explainable video understanding.
1
Introduction
Recent progress in short-form video platforms has
intensified the need for evaluation frameworks
that capture not only technical fidelity but also
human-centric attributes such as engagement,
retention, and curiosity appeal. Traditional metrics
like SSIM (Wang et al., 2004) and FID (Heusel
et al., 2017), though effective for generative
quality assessment, fail to reflect how real viewers
interact with and respond to content—especially
in short-form edutainment videos where attention
dynamics dominate (Wang and Yang, 2022).
Existing evaluators such as VideoScore-2 (He
et al., 2025) advance explainable video assessment
along visual and semantic dimensions, but they
remain limited in modeling behavioral outcomes
such as viewer engagement. Similarly, broader
multimodal reasoning benchmarks (e.g., GeoChain
(Yerramilli et al., 2025), MaRVL-QA (Pande et al.,
2025)) study structured inference but overlook
factors that influence audience response.
To address this gap, we introduce a multimodal,
data-driven
evaluation
framework
that
uses
Vision-Language Models (VLMs) to extract
unsupervised
audiovisual
features
from
videos.
These features are clustered into
interpretable factors, which are then used to
train a regression-based evaluator capable of
predicting engagement and highlighting influential
attributes. This provides a scalable and explainable
alternative to subjective or rubric-driven scoring,
while still retaining human-aligned reasoning via
interpretable feature importance.
The primary research contributions of this work
are:
1. Large-Scale Curated Dataset: We introduce
a novel dataset of 11,000 manually curated
YouTube Shorts, specifically focused on
edutainment
and
informational
content,
enriched
with
metadata
for
systematic
engagement modeling.
2. Unsupervised Multimodal Framework: We
propose a data-driven evaluation pipeline that
leverages Vision-Language Models (VLMs)
to extract unsupervised audiovisual features,
eliminating the need for handcrafted feature
selection.
3. Explainable Engagement Modeling: We
develop an interpretable, regression-based
evaluator that achieves a strong Spearman
correlation (ρ
=
0.71) with observed
engagement
and
provides
feature-level
1
arXiv:2512.21402v1  [cs.CV]  24 Dec 2025

=== p2 ===
insights into audience behavior via SHAP
importance analysis.
4. Human-Centered Rubric Expansion: We
extend the multimodal evaluation space
by introducing quantifiable dimensions for
subjective attributes like virality potential and
emotional impact, moving beyond simple
objective correctness.
By combining automatic feature extraction from
VLMs with supervised engagement modeling, our
approach reveals recurring audiovisual patterns
associated with successful edutainment content.
Compared to traditional quality metrics, our
framework provides a scalable path for predicting
audience response while offering interpretable,
feature-level explanations grounded in real-world
viewer interaction.
2
Related Work
2.1
Dataset Creation, Evaluation
Environment & Rubric Design
VideoScore-2 (He et al., 2025) represents a
major advancement in human-aligned evaluation
of video generation models.
It introduces
a reasoning-based scoring paradigm using a
fine-tuned VLM to evaluate videos along three
dimensions: visual quality, prompt alignment, and
physical plausibility. This framework is supported
by the large-scale VideoFeedback2 dataset, which
pairs videos with human scores and rationales,
enabling interpretable VLM-based evaluation.
These contributions highlight the importance
of
dataset
design
and
rubric
structure
in
multimodal evaluation. Inspired by VideoScore-2
(He
et
al.,
2025),
our
work
extends
the
rubric
space
by
introducing
subjective
yet
quantifiable dimensions such as virality potential,
cross-persona appeal, and emotional impact,
aiming to move beyond objective correctness
toward human-centric engagement understanding.
2.2
Multimodal Reasoning and Engagement
Understanding
Evaluating engagement and virality requires
models to reason over perceptual, emotional,
and narrative cues that emerge from complex
audiovisual compositions. Recent research has
explored multimodal reasoning and interpretability
through structured benchmarks that combine visual
perception with logical inference and explanation
generation (Yerramilli et al., 2025; Pande et al.,
2025; He et al., 2025). These efforts emphasize
not only prediction accuracy but also the reasoning
processes that lead to model decisions, which is
critical for human-aligned evaluation.
GeoChain (Yerramilli et al., 2025) introduces
a large-scale benchmark for chain-of-thought
multimodal reasoning using street-level imagery
and structured question sequences.
While its
primary focus is geographic and spatial inference,
the benchmark demonstrates the value of explicitly
modeling reasoning steps over visual evidence.
This structured reasoning paradigm informs our
approach to evaluating affective and perceptual
judgments, where explanations for engagement or
virality are as important as the final score.
Similarly, MaRVL-QA (Pande et al., 2025)
evaluates mathematical and quantitative reasoning
grounded
in
visual
scenes,
emphasizing
compositional and multi-step inference across
modalities. Although oriented toward objective
correctness,
its methodology highlights how
complex visual contexts can be systematically
decomposed and analyzed. This insight motivates
our
engagement-oriented
evaluation,
which
requires models to reason about why specific
visual patterns, pacing, or narrative elements
contribute to stronger audience response.
While
these
benchmarks
primarily
target
objective reasoning tasks, recent work such as
VideoScore-2 (He et al., 2025) begins to bridge
objective evaluation with subjective judgment by
incorporating interpretable reasoning into video
assessment.
Building on this philosophy, our
work extends multimodal reasoning to explicitly
subjective dimensions—including affective tone,
narrative
coherence,
and
persona-dependent
perception—thereby moving toward a more holistic
understanding of engagement and virality grounded
in human-centered reasoning.
2.3
Multimodal Reasoning, Reward
Modelling and Persona-Based Evaluation
“LLM-as-a-judge” frameworks (Lu et al., 2025)
demonstrate
how
large
models
can
mimic
human evaluators through structured reasoning.
Complementary work explores chain-of-thought
video QA (Jiang and Tan, 2025), preference
modeling (Christiano et al., 2017), and reward- or
persona-aligned evaluation for image/video tasks
(Rodriguez et al., 2025; He et al., 2024).
However, most existing systems focus on static
2

=== p3 ===
images or task-specific correctness.
Our work
extends these ideas to full video sequences with
custom rubrics (e.g., virality, persona appeal) and
deploys VLMs as scalable evaluators aligned with
human-centered judgments.
3
Methodology
Our approach aims to identify the audiovisual
attributes that most strongly influence engagement
in short-form videos, measured through likes and
views.
We adopt a fully data-driven pipeline
that combines multimodal feature extraction,
unsupervised clustering, and regression-based
feature importance analysis to construct an
interpretable engagement evaluator.
3.1
Problem Setup and Dataset
We curate a dataset of 11,000 YouTube Shorts,
each under 90 seconds in duration.
Video
metadata is collected using the YouTube Data
API (Developers, 2020), including view count,
like count, upload date, category tags, and
descriptions as shown in Fig 1. It summarizes the
statistical properties of the curated YouTube Shorts
dataset. The view-count distribution exhibits a
long-tail pattern, reflecting real-world engagement
dynamics where a small subset of videos attains
very high visibility while most receive moderate
attention. Engagement is computed as a normalized
combination of likes and views to reduce scale bias
across videos.
3.2
Overall Pipeline
Given a video, we first extract salient audio
and visual descriptors using a Vision-Language
Model (Gemini). These descriptors are clustered
to identify recurring audiovisual patterns across
the dataset. A regression model is then trained
to estimate the contribution of each cluster to
engagement, yielding a weighted evaluator capable
of predicting engagement from audiovisual content
alone as shown in Fig 2.
3.3
Audiovisual Feature Extraction
For each video, we query Gemini to extract a rich
set of audiovisual descriptors, including objects,
scene composition, motion dynamics, transitions,
background music characteristics, pacing, and
speaker tone (exact prompts in Appendix B).
Gemini produces approximately 12-20 candidate
visual features and 8-12 candidate audio features
per video.
To ensure scalability and reduce noise, we apply
unsupervised frequency-based filtering across the
dataset and retain the top 5 audio and top 5
visual features that appear most frequently. This
avoids handcrafted feature selection and focuses
the evaluator on globally dominant audiovisual
cues.
3.4
Feature Representation and Analysis
Since
extracted
features
are
textual,
we
embed them using the Sentence Transformer
all-mpnet-base-v2, producing 768-dimensional
embeddings.
Audio and visual features are
clustered independently using K-Means (K=10 for
each modality), resulting in 20 cluster centroids
that represent recurring audiovisual motifs such
as energetic music, fast-paced cuts, or informative
text overlays.
Each video is represented by the cluster
memberships of its extracted features, yielding a
structured and comparable feature representation
across the dataset.
To validate the semantic
coherence of these clusters, we analyzed the
centroids of the resulting feature groups. Table
1 presents a qualitative breakdown of the most
distinct clusters identified by the model.
Cluster
ID
Representative description / keywords
C1
High-energy background music; strong bass;
quick beat (“energetic music”, “upbeat”)
C2
Fast-paced cuts; frequent scene transitions; rapid
jump-cuts (“fast cuts”, “rhythmic edits”)
C3
Clear
voice
narration;
presenter’s
face;
instructional tone (“voiceover”, “explanatory”)
C4
On-screen text overlays summarizing steps;
captions;
callouts (“text overlay”,
“bullet
overlays”)
C5
Bright scenes; high color saturation; consistent
lighting (“bright’, ’high-contrast’)
C6
Low-motion / static shots; long takes; slow
pacing (“static’, ’slow’)
C7
Sound effects / SFX (“whoosh”, ’ding’)
C8
Close-up shots; facial expressions (“close-up’,
’reaction’)
C9
Background music low / absent; ambient sound
(“ambient”)
C10
Trend-oriented assets (memes / trending audio
samples)
Table 1: Short descriptions for K-Means clusters.
3.5
Engagement Modeling via Regression
To quantify the influence of each audiovisual
cluster on engagement, we train an XGBoost
regression model (Chen and Guestrin, 2016). The
input consists of cluster-level feature indicators and
3

=== p4 ===
Figure 1: Dataset Distribution Graphic: Analysis of views, duration, and categories.
frequency-weighted cluster counts, while the target
variable is normalized engagement.
The dataset is split into 70% training, 15%
validation, and 15% testing sets. After training,
the model produces a ranked list of feature
importances, which are normalized to obtain
interpretable cluster-level weights.
3.6
Evaluator Construction
Using the learned feature weights, we construct
a
feature-weighted
evaluator
that
predicts
engagement as:
E =
n
X
i=1
wifi,
where wi denotes the normalized importance
of cluster i and fi denotes the corresponding
cluster-level feature score for a video.
During
inference, the evaluator extracts features, maps
them to clusters, and applies the learned weights to
estimate engagement.
3.7
Implementation and Training Details
Hyperparameters for XGBoost are optimized using
50 rounds of Bayesian optimization based on
validation RMSE (Snoek et al., 2012).
Table
2 outlines the specific model configurations and
data splits used to ensure reproducibility. Feature
importance estimates are validated using SHAP
analysis. All experiments use the same fixed data
splits to ensure reproducibility.The top-five clusters
were chosen as those with the highest mean SHAP
importance across validation folds (averaged over
the Bayesian tuning runs).
Component
Hyperparameter / Setting
Sentence Transformer
all-mpnet-base-v2;
embedding
dim = 768
Embedding reduction
PCA to 128 dims for clustering
(optional 32D for viz)
Clustering
K-Means
(audio
K=10,
visual
K=10); init=k-means++
XGBoost
n_estimators = 500; max_depth = 6;
learning_rate = 0.05
XGBoost reg. loss
objective = reg:squarederror
Train/Val/Test split
70% / 15% / 15% (1,650 videos test)
Bayesian search
50 trials (validation RMSE)
SHAP analysis
TreeExplainer (XGBoost)
Table 2: Key hyperparameters and data splits used in
experiments.
4
Evaluation & Results
We evaluate the effectiveness of our feature-based
engagement evaluator by comparing predicted
engagement
scores
against
ground-truth
engagement (normalized likes-to-views ratio)
on a held-out test set of 1,650 YouTube Shorts.
Performance is assessed using regression accuracy
metrics, rank correlation, interpretability analyses,
and cross-domain generalization.
4

=== p5 ===
Figure 2: Overall pipeline: audiovisual feature extraction, clustering, regression-based feature importance modeling,
and weighted engagement prediction.
4.1
Quantitative Performance and Baseline
Comparison
Table 3 summarizes regression performance on
the 15% held-out test split. The XGBoost-based
evaluator outperforms linear and random forest
baselines, achieving the lowest prediction error and
the highest Spearman correlation, indicating strong
alignment with observed engagement rankings.
The model attains an R2 score of 0.61, showing that
clustered audiovisual features explain a substantial
portion of engagement variability and validating
the effectiveness of the proposed feature-based
design.
Model
MAE ↓
RMSE ↓
Spearman ↑
Linear Regression
0.214
0.281
0.42
Random Forest
0.167
0.239
0.57
XGBoost (ours)
0.131
0.191
0.71
Table 3:
Regression performance on normalized
engagement (views-per-impression).
4.2
Modality Contributions
To verify the necessity of multimodal features,
we conducted an ablation study comparing the
performance of models trained on audio features
only, visual features only, and the combined set.
Table 4 summarizes the impact of each modality
on predictive performance.
Setting
MAE
RMSE
Spearman
Audio+Visual (K=10)
0.131
0.191
0.71
Visual-only (K=10)
0.157
0.213
0.62
Audio-only (K=10)
0.173
0.229
0.59
XGBoost (tuned)
0.131
0.191
0.71
Random Forest (tuned)
0.167
0.239
0.57
Table 4: Ablation results.
4.3
Rank-Based Agreement with Engagement
Beyond
point-wise
accuracy,
our
evaluator
demonstrates strong rank alignment with human
engagement behavior. On the held-out test set,
it achieves a Spearman correlation of 0.71, a
Kendall’s τ of 0.51, and a pairwise ranking
accuracy of 76.3%. These results indicate that
the model reliably preserves relative engagement
ordering
between
videos,
which
is
critical
for downstream ranking and recommendation
scenarios.
4.4
Feature Importance and Interpretability
Using SHAP analysis on the trained XGBoost
model, we identify the most influential cluster-level
multimodal factors contributing to engagement.
Although each video contributes five audio and
five visual descriptors, these raw features are
embedded and aggregated into a fixed set of
latent audiovisual clusters across the dataset. The
regression model operates on these cluster-level
representations rather than individual descriptors,
and SHAP highlights the most influential clusters
5

=== p6 ===
globally, as summarized in Table 5.
Cluster-Level Factor
SHAP Importance (%)
Audio energy dynamics
12.4
Frame variance and motion strength
10.7
Text-from-speech contrast
9.1
Scene change frequency
7.6
Embedding cluster membership
6.9
Table 5: Top five most influential audiovisual clusters
identified via SHAP analysis,
ranked by global
importance in engagement prediction.
Note: values are SHAP percentages for the top five clusters;
the remaining clusters together account for the remaining
∼53% of model importance.
At the cluster level, high-engagement videos
tend to exhibit energetic background music, rapid
cuts, expressive narration, and strong narrative
hooks, whereas low-engagement clusters are
dominated by static shots,
slow pacing,
or
low-contrast visuals. These findings demonstrate
that the evaluator captures interpretable audiovisual
patterns aligned with intuitive notions of virality.
4.5
Error Analysis
We observe that the evaluator performs best
on educational content with structured pacing,
cinematic B-roll style reels, and videos featuring
consistent voice narration. In contrast, prediction
errors are higher for meme-style videos with
unpredictable humor, content driven by external
trends or platform-specific virality, and videos
containing music or visual assets that are difficult
for the VLM to reliably identify.
These
failure cases highlight the limits of purely
audiovisual modeling when cultural, temporal, or
platform-dependent factors drive engagement.
4.6
Generalization to Out-of-Domain Videos
To assess robustness, we evaluate the trained
evaluator on an additional set of 400 Instagram
Reels from unseen domains (dance, cooking,
comedy), without retraining. The model retains a
pairwise ranking accuracy of 64%, with Spearman
correlation decreasing by only 0.09, while cluster
assignments remain semantically coherent. This
demonstrates that the learned audiovisual structure
generalizes across platforms and content domains,
despite differences in style and audience behavior.
4.7
VLM-as-a-Judge: Weighted Engagement
Scoring on Unseen Videos
To complement quantitative evaluation, we deploy
a VLM-as-a-Judge module that produces an
interpretable engagement score for previously
unseen videos. Given a new short-form video, the
evaluator extracts audiovisual descriptors using the
same pipeline described in Section 3 and maps
them to the learned audiovisual clusters.
The judge focuses on the top five most
influential cluster-level factors identified via
SHAP analysis (e.g., audio energy dynamics,
motion strength, narration clarity). For each cluster,
the VLM assigns a score on a 0–10 scale based
on the strength of the corresponding audiovisual
pattern in the video.
The final engagement score is computed as
a weighted aggregation of these cluster-level
scores, with weights proportional to their learned
global importance (e.g., 12.4% for audio energy
dynamics). This yields a single engagement rating
out of 10, accompanied by per-cluster sub-scores
that explain individual contributions.
S = 10 ×
P5
i=1 wi si
P5
i=1 wi
,
By grounding judgment in empirically learned
feature
importance,
this
VLM-as-a-Judge
formulation
provides
transparent,
human-interpretable explanations for engagement
without access to engagement metadata, making
it suitable for real-world, cold-start evaluation
scenarios.
5
Conclusion & Future Work
We presented a modular, data-driven framework
for analyzing engagement dynamics in short-form
video content using multimodal feature extraction
and interpretable evaluation.
By curating a
large-scale YouTube Shorts dataset and grounding
evaluation in audiovisual feature importance,
our approach moves beyond traditional quality
metrics
toward
human-centered
engagement
understanding.
Our results demonstrate that interpretable
audiovisual
features
can
effectively
predict
and explain engagement behavior, offering a
scalable
alternative
to
purely
subjective
or
rubric-driven evaluation methods.
This work
advances automated video assessment by aligning
6

=== p7 ===
multimodal reasoning with real-world audience
response.
Future extensions will focus on enriching
the evaluator with structured qualitative signals.
Specifically, we plan to introduce a modular
rubric that captures subjective dimensions such
as creativity and emotional impact, alongside
controlled persona-based prompts to model diverse
audience preferences. These components will be
integrated into a unified benchmarking framework
for holistic engagement evaluation.
Figure 3: Rubric design framework for persona-based
evaluation pipeline (reserved for future work).
6
Limitations
Despite promising results, several limitations
remain. First, multimodal large language models
(MLLMs) are computationally intensive, posing
challenges for scalability and accessibility. Second,
engagement evaluation is inherently subjective;
attributes such as creativity and emotional impact
lack standardized quantitative definitions, limiting
reproducibility. Third, the use of a custom dataset
introduces manual effort and potential annotation
bias due to the absence of publicly available
benchmarks. Finally, while VLM/LLM-as-a-Judge
frameworks (prior work) (Lu et al., 2025) enable
scalable evaluation, they remain sensitive to model
biases and inconsistencies.
7
Ethical Considerations
Our research adheres to standard ethical guidelines
regarding data usage and privacy. Videos were
collected from public YouTube Shorts using the
platform API or public scraping of metadata.
We strictly adhere to the platform’s Terms of
Service (TOS) and limit our data sharing to derived,
non-copyrighted metadata rather than distributing
raw video files. Regarding privacy, no personally
identifying information (PII) was explicitly stored;
while faces remain visible in the original clips, our
usage aligns with standard academic practices for
publicly posted content.
Furthermore,
we
acknowledge
potential
biases inherent in social media data.
Our
models may reflect biases in platform popularity,
demographics, and algorithmic recommendation
systems. Consequently, the engagement predictors
developed here should be viewed as analytical tools
for understanding content dynamics and should
not be used to target or manipulate vulnerable
audiences.
Acknowledgments
This work was carried out as part of the
Introduction to Large Language Models course
(BITS F471) under the guidance of Dr. Dhruv
Kumar, Department of Computer Science, BITS
Pilani. We sincerely thank him for his constant
academic supervision and valuable feedback. We
also express our deep gratitude to our project
mentors, Mr.
Ishan Gupta & Mr.
Abhishek
Chandwani from Genime Labs, for their continuous
guidance throughout the ideation, design, and
implementation phases.
Their expert industry
insights and mentorship have been instrumental
in shaping the direction and scope of this
work.
We would like to thank our mentors
for providing credits to PrimeIntellect-ai (GPU
resources), credits for the genime.ai product (Video
generation models), and credits to run MLLMs,
which proved essential to this project.
References
Tianqi Chen and Carlos Guestrin. 2016. Xgboost: A
scalable tree boosting system. In Proceedings of
the 22nd ACM SIGKDD International Conference
on Knowledge Discovery and Data Mining, pages
785–794. ACM.
Paul Christiano, Jan Leike, Tom B. Brown, and 1
others. 2017.
Deep reinforcement learning from
human preferences. Advances in Neural Information
Processing Systems.
Google Developers. 2020. Youtube data api. https://
developers.google.com/youtube/v3. Accessed:
2025-12-16.
Xuan He, Dongfu Jiang, Ping Nie, Minghao Liu,
Zhengxuan Jiang, Mingyi Su, Wentao Ma, Junru Lin,
Chun Ye, Yi Lu, Keming Wu, Benjamin Schneider,
Quy Duc Do, Zhuofeng Li, Yiming Jia, Yuxuan
Zhang, Guo Cheng, Haozhe Wang, Wangchunshu
Zhou, and 5 others. 2025. Videoscore2: Think before
7

=== p8 ===
you score in generative video evaluation.
ArXiv
preprint arXiv:2509.22799.
Xuan He, Dongfu Jiang, Ge Zhang, Max Ku, Achint
Soni, Sherman Siu, Haonan Chen, Abhranil Chandra,
Ziyan Jiang, Aaran Arulraj, Kai Wang, Quy Duc
Do, Yuansheng Ni, Bohan Lyu, Yaswanth Narsupalli,
Rongqi Fan, Zhiheng Lyu, Yuchen Lin, and Wenhu
Chen. 2024.
Videoscore:
Building automatic
metrics to simulate fine-grained human feedback
for video generation.
In Proceedings of the
2024 Conference on Empirical Methods in Natural
Language Processing (EMNLP), pages 2105–2123.
Martin Heusel, Hubert Ramsauer, Thomas Unterthiner,
Bernhard Nessler, and Sepp Hochreiter. 2017. Gans
trained by a two time-scale update rule converge to
a local nash equilibrium. In Advances in Neural
Information Processing Systems.
Wei Jiang and Hui Tan. 2025.
Chain-of-thought
videoqa:
Multimodal reasoning with structured
prompts
and
evaluators.
arXiv
preprint
arXiv:2509.19736.
Sining Lu, Guan Chen, Nam Anh Dinh, Itai Lang,
Ari Holtzman, and Rana Hanocka. 2025.
Ll3m:
Large language 3d modelers.
arXiv preprint
arXiv:2508.08228.
Nilay
Pande,
Sahiti
Yerramilli,
Jayant
Sravan
Tamarapalli, and Rynaa Grover. 2025. Marvl-qa:
A benchmark for mathematical reasoning over visual
landscapes. ArXiv preprint arXiv:2508.17180.
Juan A. Rodriguez, Haotian Zhang, Abhay Puri, Aarash
Feizi, Rishav Pramanik, Pascal Wichmann, Arnab
Mondal, Mohammad Reza Samsami, Rabiul Awal,
Perouz Taslakian, Spandana Gella, Sai Rajeswar,
David Vazquez,
Christopher Pal,
and Marco
Pedersoli. 2025.
Rendering-aware reinforcement
learning for vector graphics generation.
arXiv
preprint arXiv:2505.20793.
Jasper Snoek, Hugo Larochelle, and Ryan P. Adams.
2012. Practical bayesian optimization of machine
learning algorithms.
In Advances in Neural
Information Processing Systems.
Yilin Wang and Feng Yang. 2022. Uvq: Measuring
youtube’s perceptual video quality.
Zhou Wang, Alan C Bovik, Hamid R Sheikh, and
Eero P Simoncelli. 2004. Image quality assessment:
From error visibility to structural similarity. IEEE
Transactions on Image Processing, 13(4):600–612.
Sahiti Yerramilli, Nilay Pande, Rynaa Grover, and
Jayant Sravan Tamarapalli. 2025.
Geochain:
Multimodal
chain-of-thought
for
geographic
reasoning. ArXiv preprint arXiv:2506.00785.
8

=== p9 ===
Appendix
A
Additional Figures
Figure 4: Legacy rubric used during early prototyping,
included in full resolution for reference. This rubric was
later deprecated in favor of the feature-based approach
described in Section 3.
B
Gemini prompts and sample responses
Below we give the exact prompt templates used to
query the Gemini Vision-Language Model (VLM)
for audiovisual feature extraction, followed by
representative sample responses returned by the
model during preprocessing. These samples are
shown verbatim (model outputs were not edited
except for light redaction of long URLs when
necessary).
B.1
Prompt template used for Gemini
"Give the 5 most impactful video elements
and 5 impactful audio elements that impact
the engagement for the given video.
An element should be described in a few
words. Return in a JSON format as per the
following example:
{'audio': ['', '', '', '', ''],
'video': ['', '', '', '', '']}.
Make sure to return exactly 5 video and
5 audio elements, and the output matches
the JSON formatting."
Notes:
• The prompt enforces exact JSON structure to
simplify downstream parsing.
• We
requested
short
phrase
descriptors
(“energetic music”, “fast cuts”, etc.)
so
clustering and embedding are consistent.
• In practice we passed the prompt plus a short
metadata header (title + URL) to help Gemini
ground the response.
B.2
Representative sample responses
(verbatim)
Example 1
(video: The Infographics Show)
{
"audio": [
"Clear, informative narration",
"Sound of cracking/collapsing buildings",
"Upbeat but solemn background music",
"Sounds of ambulances/distress",
"Construction sound effects"
],
"video": [
"Destroyed city with cracked roads",
"Animated map with earthquake epicenters",
"Buildings collapsing like pancakes",
"Rescue workers amidst rubble",
"Construction of earthquake-resistant
buildings"
]
}
Example 2
(video: Zack D. Films)
{
"audio": [
"Clear, Concise Narration",
"Realistic Wind Sound Effects",
"Umbrella Flipping Sound Effect",
"Impact/Crash Sound Effect",
"Engaging Background Music"
],
"video": [
"Dynamic 3D Animation",
"Clear Text Overlays",
"Umbrella Flipping Inside Out",
"Visual Air Resistance Graphics",
"Varied Camera Angles"
]
}
Important reproducibility notes:
• We stored Gemini outputs as canonical JSON
files per video; the ‘verbatim‘ blocks above
are direct examples.
• Before
clustering,
we
normalized
text
(lowercasing,
punctuation
trimming)
to
improve embedding consistency.
• When sharing data, we were mindful of
YouTube TOS — we share only derived
features
and
anonymized
metadata
as
described in Section 7.
9