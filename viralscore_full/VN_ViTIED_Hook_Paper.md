# Predicting TikTok Viral Score from Vietnamese Short-Form Video Content: A Hook-Centric Study on the VN-ViTIED-Hook Dataset

**Thanh Truong-Cong-Hoang**<sup>1</sup>

<sup>1</sup> Vietnam–Korea University of Information and Communications Technology, The University of Danang, Vietnam

**Email:** thanhtch.22git@vku.udn.vn

## Abstract

Predicting the engagement potential of short-form videos from publicly observable content is valuable for creator analytics, campaign planning, and content strategy. This paper presents a reproducible framework for predicting the TikTok Viral Score using a Vietnamese short-form video dataset, VN-ViTIED-Hook, derived from the publicly available ViTIED corpus. The dataset was refreshed to 2026 by removing videos whose source content is no longer accessible, filtered for negative or harmful content using the Seedance 2.0 multimodal model, and further enriched with a fine-grained, second-by-second multimodal annotation of each video's first five seconds — the "hook" — covering visual, on-screen-text, speech, and audio evidence. The Viral Score is defined as a weighted engagement rate that integrates views, likes, comments, shares, and saves, normalized by video exposure time.

Three progressively enriched, creator-agnostic feature sets are designed to isolate the predictive contribution of different content-level information sources: SetA, consisting of video metadata, posting time, and audio-related features; SetB, which extends SetA with TF-IDF/SVD representations of captions and hashtags; and SetC, which further incorporates fourteen rule-based hook features extracted from the first five seconds of each video. Five machine-learning models — Random Forest, XGBoost, LightGBM, CatBoost, and Linear Regression — are evaluated under all three feature settings (15 experimental configurations in total) using creator-disjoint (GroupKFold) cross-validation to prevent creator-level information leakage.

Experimental results on the test set show that CatBoost with SetC achieves the strongest performance, reaching a Test Spearman correlation of 0.5326 (R2=0.251), consistently outperforming SetA across all five learning algorithms. Grouped SHAP analysis identifies Video/Content Technical features (36.9%) as the dominant predictive group, followed closely by Topic (19.0%) and Hook (18.0%), with Music (15.7%) and Timing (10.4%) contributing smaller shares. Building on the hook annotations, we further construct a hook-type taxonomy grounded in the shot-scale codebook of Ling et al. (WebSci 2022) and analyze which hook type is associated with the highest Viral Score within each of the six content industries in the dataset (beauty, fashion, food, health, mom-and-baby, and tech-and-household). Kruskal–Wallis tests confirm a statistically significant association between hook type and Viral Score in four of the six industries, with the combination of a close-up/medium shot scale and narrated speech performing best in beauty, health, mom-and-baby, and food.

**Keywords:** TikTok engagement prediction; viral score prediction; Vietnamese short-form video; hook analysis; video metadata; SHAP; industry-specific content strategy.

## 1. Introduction

Short-form video platforms have become a dominant channel for online communication, entertainment, and influencer marketing, with TikTok occupying a particularly prominent position due to its recommendation-driven content distribution. Creators, agencies, and brands increasingly require reliable estimates of a video's engagement potential from publicly observable content, particularly during the early stages of a video's lifecycle when creator-history signals may be unavailable, unreliable, or, from a content-strategy standpoint, uninformative about what to actually change in a video. Two broad sources of predictive signal have been considered in prior work: creator-related information, such as follower count and historical performance, and content-level information, such as video metadata, captions, hashtags, and the audiovisual composition of the video itself.

Predicting the popularity of social-media content has been extensively studied across platforms, with prior work examining images, videos, and textual descriptions, and increasingly incorporating creator-level signals such as follower count and historical engagement statistics alongside content features [1–4]. A recurring observation across this literature is that absolute engagement metrics — views, likes, and engagement rates — are strongly influenced by audience size and creator popularity, which can produce misleading comparisons and predictions across creators of different scale [5]. Studies on TikTok specifically have echoed this concern: a large-scale multimodal study organizing TikTok influencers into follower-based tiers (Nano through Mega) found that traditional, profile-level features are among the most impactful factors distinguishing higher-performing tiers from lower ones, alongside video-level content features [4]. Separately, mixed-method content analysis of TikTok videos has shown that, beyond creator popularity, how a video is shot — specifically its shot scale and point of view — is systematically associated with virality [6]. This motivates a complementary research question that this paper focuses on: independent of creator-level signals, which content-level characteristics of a video — and specifically, which properties of its first few seconds — are most associated with strong engagement, and does the answer depend on the content industry?

The first few seconds of a short-form video, commonly referred to as the "hook," have been informally recognized by creators and platform guidance as critical for retaining viewer attention before the recommendation algorithm evaluates completion-rate signals. However, systematic, content-industry-specific analysis of which hook presentation style is most effective remains limited, in part because large-scale datasets with fine-grained, second-by-second hook annotations are not widely available, and even less so for Vietnamese-language short-form video content specifically.

This study addresses this gap using VN-ViTIED-Hook, a Vietnamese short-form video dataset built on top of the publicly available ViTIED corpus [7]. ViTIED was originally collected from more than 400 verified Vietnamese KOL/KOC accounts across six content categories. For this study, the dataset was refreshed to reflect content availability as of 2026 by removing videos whose source pages are no longer accessible, filtered for negative or harmful content using the Seedance 2.0 multimodal model, and further enriched with a dedicated, second-by-second multimodal annotation of each video's first five seconds, covering independently verified visual, on-screen-text, speech, and audio evidence. This hook-level annotation enables both (i) rule-based hook feature engineering for Viral Score prediction and (ii) a hook-type taxonomy, grounded in prior shot-scale research on TikTok virality [6], for industry-specific content-strategy analysis.

The main contributions of this paper are as follows:

- We introduce VN-ViTIED-Hook, a refreshed and content-filtered Vietnamese TikTok dataset enriched with fine-grained, second-by-second multimodal annotation of each video's first five seconds.
- We develop a reproducible framework for predicting TikTok Viral Score from creator-agnostic, content-level features, including a leakage-safe hook-feature extraction pipeline that normalizes inconsistent JSON annotation schemas.
- We perform a controlled comparison of five machine-learning models under three progressively enriched, creator-agnostic feature settings (15 configurations in total), evaluated using creator-disjoint (GroupKFold) cross-validation to prevent creator-level leakage, and interpret model behavior using grouped SHAP importance.
- We construct a hook-type taxonomy grounded in the shot-scale codebook of Ling et al. [6] and analyze, for each of the six content industries in the dataset, which hook type is associated with the strongest Viral Score, providing industry-specific content-strategy guidance grounded in statistical testing.

The remainder of this paper is organized as follows. Section 2 describes the proposed methodology, including dataset construction, Viral Score definition, feature engineering, and the evaluation protocol. Section 3 presents the experimental results, including the full 15-configuration model comparison, SHAP-based interpretation, and the industry-specific hook-type analysis. Finally, Section 4 concludes the paper and discusses future research directions.

## 2. Methodology

### 2.1. Overall Framework

The proposed framework consists of six stages: (1) dataset refreshing and content filtering, (2) hook annotation, (3) Viral Score construction, (4) feature engineering across three nested feature sets, (5) model training and creator-disjoint evaluation, and (6) model interpretation through grouped SHAP importance, followed by a dedicated hook-type-by-industry analysis built on the hook annotations from stage 2.

![Overall workflow of the proposed framework](figures_md/figure1_workflow.png)

*Figure 1. Overall workflow of the proposed framework.*

### 2.2. Dataset: VN-ViTIED-Hook

This study builds on the publicly available ViTIED dataset [7], a Vietnamese TikTok influencer engagement corpus collected from more than 400 verified KOL/KOC accounts across six content categories: beauty, fashion, food, health, mom-and-baby, and tech-and-household. To construct VN-ViTIED-Hook, three additional processing stages were applied to the original ViTIED snapshots:

1. **Availability refresh.** Videos whose source pages were no longer accessible as of 2026 were removed, since engagement figures for deleted or inaccessible content cannot be verified against the live platform.
2. **Content-safety filtering.** The Seedance 2.0 multimodal model was used to screen and remove videos containing negative, harmful, or otherwise unsuitable content, ensuring the dataset is appropriate for downstream academic analysis.
3. **Hook annotation.** Each remaining video's first five seconds were analyzed by an LLM-based multimodal annotation pipeline, using a structured prompt that independently evaluates four modalities — visuals, on-screen text, speech, and audio — across five one-second intervals (`0-1` through `4-5`). The annotation prompt enforces strict evidentiary discipline: modalities are analyzed independently (e.g., speech is never inferred from mouth movement, and sound is never inferred merely because its visual cause is present), uncertain fields are left `null` rather than guessed, and each interval is scored on a fixed, complete JSON schema covering subject, objects, action, setting, shot size, camera movement, on-screen text position and content, transcribed speech with clarity level, and audio descriptors including the presence of voice, music, sound effects, and ambient sound.

**Table 1. Number of video-level records in VN-ViTIED-Hook after processing**

| Dataset | Videos | Creators |
|---|---:|---:|
| Training set | 5,819 | 356 |
| Test set | 1,227 | 324 |
| **Total** | **7,046** | **356 unique** |

Of the 324 creators in the test set, 322 (99.4%) also appear in the training set, while no individual video appears in both splits. This reflects a "predicting a new video from a known creator" scenario rather than a cold-start setting for entirely new creators, a distinction discussed further in Section 4.

#### Viral Score Construction

The Viral Score serves as the supervised-learning target. It is defined as a weighted engagement rate that integrates the five publicly observable interaction signals — views, likes, comments, shares, and saves — normalized by each video's exposure time in hours, with weights intended to reflect the increasing user effort associated with each action type (view: 1.0, like: 3.0, comment: 5.0, share: 7.0, save: 4.0):

$$
VS_i = \ln\left(1 + \frac{\min\left(w_v \cdot \mathrm{view}_i + w_l \cdot \mathrm{like}_i + w_c \cdot \mathrm{comment}_i + w_s \cdot \mathrm{share}_i + w_{sv} \cdot \mathrm{save}_i,\ q_{99}\right)}{\max(\mathrm{existtime}_i,\ 1)}\right). \tag{1}
$$

Here, q99 denotes the 99th-percentile value of the weighted-engagement numerator, estimated on the training split only and applied identically to the test set (Winsorization), which limits the influence of a small number of extreme mega-viral observations while preserving all training samples. The logarithmic transform further reduces the influence of the remaining right-skew in the distribution. A sensitivity check using two alternative weighting schemes — uniform weights (1,1,1,1,1) and a share-dominant scheme (1,2,3,10,3) — produced Spearman-correlation differences of at most 0.004 across schemes, indicating that the reported findings are not sensitive to the specific weight choice within this range.

During target construction, 14.75% of test-set records were found to have a genuinely missing (not zero) value for the share count; these were imputed using the training-set median rather than treated as zero, and flagged for downstream auditing.

### 2.3. Feature Engineering

Three nested, creator-agnostic feature sets were constructed, none of which use any feature derived directly from the engagement columns (views/likes/shares/saves/comments) that constitute the Viral Score target:

- **SetA** (19 features) is the content-metadata baseline, comprising video technical attributes (duration, hashtag count, caption presence and length), audio attributes (background-music usage count and originality), temporal attributes (cyclical posting hour, day of week, weekend indicator), and one-hot-encoded content topic across the six industries in Table 1.
- **SetB** (39 features) extends SetA with 20 truncated-SVD components derived from a TF-IDF representation (500-term vocabulary, minimum document frequency of 3) of cleaned captions and normalized hashtags. The vectorizer and SVD projection are fit exclusively on the training split of each evaluation fold and applied to the corresponding held-out split, preventing vocabulary leakage.
- **SetC** (33 features) extends SetA with 14 rule-based features extracted from the hook annotation described in Section 2.2, detailed below.

#### Hook Feature Extraction

The hook annotation JSON exhibited inconsistent field-naming schemas across records — for example, the audio object appeared under at least four different key-naming variants (`has_music`/`music`, `has_sfx`/`sfx`, and similar pairs), and the visual object appeared under two distinct structural variants (`camera`/`shot_size` versus `camera_movement`/`shot_type`). A normalization layer was built to map all schema variants to a single unified representation prior to feature extraction, avoiding silent data loss from key-lookup errors.

From the normalized JSON, twelve base features were extracted by aggregating evidence across the five one-second intervals: the presence of speech, the presence of on-screen text, the presence of background music, sound effects, ambient sound, and voice, the number of scene changes, the number of camera movements, the number of distinct speech segments and on-screen-text segments, and the total word count of transcribed speech and character count of on-screen text. Two derived features — scene-change rate per second and average words per speech segment — bring the total to 14 hook features, all of which describe content presentation rather than creator identity.

### 2.4. Models and Evaluation

Five machine-learning models were evaluated: Linear Regression, Random Forest, XGBoost, LightGBM, and CatBoost. Each model was trained under all three feature settings, resulting in 15 experimental configurations. Two complementary evaluation protocols were used:

1. **GroupKFold cross-validation** (5 folds, grouped by creator user name) on the training set, which ensures that all videos from a given creator fall entirely within a single fold. This is a methodological requirement rather than a preference: because a creator may contribute multiple videos to the training set, a conventional randomly shuffled K-fold split can place videos from the same creator in both the training and validation portions of a given fold, allowing a model to partially learn creator-specific stylistic patterns rather than purely generalizable content signals, which inflates the internal cross-validation score. For SetB specifically, the TF-IDF vectorizer and SVD projection are refit independently within each fold, using only that fold's training partition, rather than reusing a vectorizer fit on the full training set.
2. **Test-set evaluation**, in which each model is trained on the full training set and evaluated on the held-out test set, reported using Spearman correlation, Pearson correlation, R2, and mean absolute error (MAE). The generalization gap (Gap) is reported as the difference between GroupKFold cross-validation Spearman and test Spearman.

## 3. Experimental Results

### 3.1. Model Comparison

Table 2 reports the full set of 15 experimental configurations (5 models × 3 feature sets), ranked within each feature set by test Spearman correlation. CatBoost with SetC achieves the strongest overall test performance, with a Spearman correlation of 0.5326 (R2=0.251), followed by CatBoost with SetB (0.5197). CatBoost ranks first within each of the three feature sets individually, indicating it is the most consistently reliable algorithm across feature-set complexity in this study.

**Table 2. Full 15-configuration model comparison (GroupKFold-evaluated), ranked within each feature set by Test Spearman**

| Feature set | Rank | Model | GroupKFold CV Spearman | Test Spearman | Test Pearson | R2 | Gap | MAE |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| SetA | 1 | CatBoost | 0.4913 | 0.4834 | 0.4805 | 0.188 | 0.008 | 1.703 |
| SetA | 2 | LightGBM | 0.4678 | 0.4531 | 0.4440 | 0.139 | 0.015 | 1.747 |
| SetA | 3 | XGBoost | 0.4569 | 0.4338 | 0.4300 | 0.126 | 0.023 | 1.770 |
| SetA | 4 | Random Forest | 0.4681 | 0.4209 | 0.4078 | 0.073 | 0.047 | 1.799 |
| SetA | 5 | Linear Regression | 0.4192 | 0.4150 | 0.3907 | 0.147 | 0.004 | 1.784 |
| SetB | 1 | CatBoost | 0.4869 | 0.5197 | 0.5243 | 0.182 | -0.033 | 1.706 |
| SetB | 2 | LightGBM | 0.4645 | 0.4773 | 0.4806 | 0.102 | -0.013 | 1.775 |
| SetB | 3 | Random Forest | 0.4696 | 0.4565 | 0.4321 | 0.063 | 0.013 | 1.816 |
| SetB | 4 | XGBoost | 0.4585 | 0.4299 | 0.4400 | 0.056 | 0.029 | 1.823 |
| SetB | 5 | Linear Regression | 0.4349 | 0.4281 | 0.4181 | 0.170 | 0.007 | 1.746 |
| SetC | 1 | CatBoost | 0.5084 | 0.5326 | 0.5343 | 0.251 | -0.024 | 1.637 |
| SetC | 2 | LightGBM | 0.4856 | 0.5093 | 0.5131 | 0.223 | -0.024 | 1.651 |
| SetC | 3 | XGBoost | 0.4808 | 0.5019 | 0.5092 | 0.217 | -0.021 | 1.665 |
| SetC | 4 | Random Forest | 0.4914 | 0.5007 | 0.5040 | 0.193 | -0.009 | 1.666 |
| SetC | 5 | Linear Regression | 0.4256 | 0.4527 | 0.4310 | 0.182 | -0.027 | 1.734 |

A notable pattern is the improvement in test-set ranking performance when moving from SetA to SetC. For four of the five algorithms — CatBoost, LightGBM, Linear Regression, and Random Forest — test Spearman follows the monotonic ordering SetA < SetB < SetC. XGBoost is the sole exception, where SetB (0.4299) performs marginally below SetA (0.4338); SetC nonetheless remains its best-performing configuration (0.5019). Across all five algorithms, the improvement from SetA to SetC ranges from approximately 0.02 (Random Forest, 0.4209 to 0.5007) to 0.09 (CatBoost, 0.4834 to 0.5326), indicating that hook features contribute a measurable and broadly consistent predictive signal beyond metadata alone, even though the intermediate textual features in SetB do not improve every individual algorithm.

Across all five algorithms, tree-ensemble models (Random Forest, XGBoost, LightGBM, CatBoost) outperform Linear Regression on SetA and SetC, confirming meaningful non-linear structure in the relationship between content-level features and Viral Score. The generalization gap is notably small and, for the majority of SetB and SetC configurations, negative, meaning test performance slightly exceeds GroupKFold cross-validation performance. This is consistent with the fact that although GroupKFold strictly separates creators within the training set's internal folds, 99.4% of test-set creators were already observed during training (Section 2.2), giving the test evaluation a mild advantage that GroupKFold's creator-disjoint internal folds do not share.

### 3.2. SHAP-Based Model Interpretation

Grouped SHAP importance was computed for CatBoost trained on SetC, the best-performing configuration, on the test set, aggregating individual feature attributions into five content-level groups: Video/Content Technical (duration, hashtag count, caption length, caption presence), Topic (one-hot content category), Hook (the 14 hook-derived features), Music (background-music usage and originality), and Timing (posting hour and day-of-week features).

**Table 3. Grouped SHAP importance for the CatBoost + SetC configuration**

| Feature group | SHAP contribution (%) |
|---|---:|
| Video/Content Technical | 36.9 |
| Topic | 19.0 |
| Hook | 18.0 |
| Music | 15.7 |
| Timing | 10.4 |

Video/Content Technical dominates the grouped SHAP importance, led individually by video duration and hashtag count. Topic and Hook contribute nearly equal shares, at 19.0% and 18.0% respectively, positioning the hook-derived features as one of the most informative content-level signal groups evaluated, comparable in magnitude to the six-way content-industry classification itself. Among individual hook features, the total character count of on-screen text within the first five seconds (hook_text_char_count) is the single most influential hook feature, appearing among the top-15 individually ranked features overall.

### 3.3. Hook-Type Analysis by Content Industry

#### Taxonomy Construction

The hook-type taxonomy used in this analysis is grounded in the codebook developed by Ling et al. [6], who manually annotated 400 TikTok videos and empirically identified two production-level attributes systematically associated with virality: (F.2) shot scale, following shot-type definitions from film-studies literature [8,9], videos were coded as close-up, medium shot, or long/wide shot, with close-up and medium shots found in a larger proportion of viral videos than long/wide shots; and (F.3) point of view, first-, second-, or third-person, with second-person view (the subject speaking directly to the viewer in front of the camera) found in 70% of viral videos in their sample compared to 60% of non-viral videos.

VN-ViTIED-Hook does not include manually annotated point-of-view labels comparable to those in Ling et al. [6]. We therefore approximate the point-of-view dimension using the presence of transcribed speech within the hook (hook_has_speech) as a proxy for second-person, direct-address delivery, consistent with Ling et al.'s own definition of second-person view as "the character is talking to the viewer in front of the camera." This is an approximation, not a manually verified point-of-view label, and is reported as a limitation of this analysis. The shot-scale dimension is derived directly from the shot_size field recorded in the hook annotation (Section 2.2), normalized to four categories (close, medium, wide, pov) and aggregated to a single dominant scale per video across its five one-second intervals; videos for which no single dominant scale could be determined (1.1% of the training set, typically due to rapid scale changes within the hook) were excluded from this analysis only, while remaining part of the hook features used in Sections 3.1 to 3.2.

Crossing the two dimensions yields four hook types: close/medium + narrated (favorable shot scale per Ling et al., combined with speech-based direct address), close/medium + silent (favorable shot scale without speech), wide/mixed + narrated (speech present but with a less favorable shot scale), and wide/mixed + silent (neither factor present). Full classification code is provided in the accompanying script.

#### Industry-Level Results

All 5,819 training-set videos carry a valid content-industry label across the six industries in Table 1; none were excluded as unclassified. Of these, 5,756 (98.9%) had a determinable dominant shot scale and were retained for this analysis. The resulting distribution is heavily weighted toward close/medium shot scales (97.9% of classified videos), consistent with the general prevalence of close-up and medium framing in short-form vertical video and with Ling et al.'s finding that close-up/medium framing is common among both viral and non-viral TikTok content [6].

**Table 4. Best-performing hook type per content industry (training set, minimum 30 videos per hook type/industry cell)**

| Industry | Best hook type | Mean Viral Score (best) | n | Industry-average Viral Score | Uplift vs. industry average |
|---|---|---:|---:|---:|---:|
| Food | Close/medium + narrated | 3.087 | 162 | 2.802 | +0.285 |
| Beauty | Close/medium + narrated | 4.940 | 1,043 | 4.715 | +0.224 |
| Mom-and-baby | Close/medium + narrated | 4.333 | 610 | 4.109 | +0.224 |
| Health | Close/medium + narrated | 4.601 | 828 | 4.459 | +0.142 |
| Tech-and-household | Close/medium + silent | 3.258 | 132 | 3.171 | +0.087 |
| Fashion | Close/medium + narrated | 5.331 | 821 | 5.287 | +0.044 |

A Kruskal-Wallis test was conducted within each industry to assess whether hook type is significantly associated with Viral Score. The association is statistically significant (p<0.05) in four of the six industries: mom-and-baby (p=2.21e-10), beauty (p=6.81e-6), health (p=5.65e-5), and food (p=2.55e-3), but not in tech-and-household (p=0.604) or fashion (p=0.234), and this non-significance is reported explicitly rather than obscured by the ranking in Table 4.

**Table 5. Kruskal-Wallis test for hook-type association with Viral Score, by industry**

| Industry | H-statistic | p-value | Significant at 0.05 |
|---|---:|---:|---|
| Mom-and-baby | 40.268 | 2.21e-10 | Yes |
| Beauty | 20.247 | 6.81e-6 | Yes |
| Health | 16.216 | 5.65e-5 | Yes |
| Food | 9.106 | 2.55e-3 | Yes |
| Tech-and-household | 0.268 | 0.604 | No |
| Fashion | 1.418 | 0.234 | No |

The combination of a close-up or medium shot scale with narrated (speech-present) delivery is the top-ranked hook type in five of the six industries, and this association is statistically significant in four of them: beauty, health, mom-and-baby, and food. This is directionally consistent with both attributes identified by Ling et al. [6] as favorable for virality, close/medium scale and (as approximated here) direct address to the viewer, now observed within a Vietnamese, industry-segmented dataset rather than the mixed-hashtag, mixed-language dataset originally studied. Tech-and-household is the only industry where a silent, non-narrated hook type ranks best, though the association is not statistically significant in this industry, so this ranking should not be over-interpreted. Fashion shows the smallest uplift and is also not statistically significant, suggesting hook type may matter less for this industry relative to other content-level factors not captured in this taxonomy.

### 3.4. Cold-Start Sensitivity: Creator-Disjoint Holdout

As noted in Section 2.2, 99.4% of test-set creators in the primary evaluation also appear in the training set, meaning the test Spearman values reported in Table 2 measure the ability to predict a new video from an already-observed creator rather than performance on entirely unseen creators. To quantify how much this overlap inflates the reported scores, we constructed a genuinely creator-disjoint holdout: the training and test splits were pooled and re-partitioned at the creator level (80% of the 358 unique creators for training, 20% for testing, GroupShuffleSplit), guaranteeing zero creator overlap between the two sides. This was repeated over five random creator partitions (seeds 42-46) to avoid drawing conclusions from a single, possibly favorable, split, and evaluated using the same SetC feature set and model configurations as Table 2.

**Table 6. Test Spearman under the original (creator-overlap) setup versus a genuinely creator-disjoint cold-start holdout (SetC, mean over 5 creator partitions)**

| Model | Original setup (creator-overlap) | Cold-start (creator-disjoint), mean ± std | Absolute drop | Relative drop |
|---|---:|---:|---:|---:|
| CatBoost | 0.5326 | 0.4895 ± 0.0209 | 0.0431 | 8.1% |
| LightGBM | 0.5093 | 0.4615 ± 0.0330 | 0.0478 | 9.4% |
| XGBoost | 0.5019 | 0.4624 ± 0.0303 | 0.0395 | 7.9% |
| Random Forest | 0.5009 | 0.4771 ± 0.0359 | 0.0238 | 4.7% |
| Linear Regression | 0.3722 | 0.3999 ± 0.0593 | -0.0277 | -7.4% |

For CatBoost, the best-performing configuration, test Spearman drops from 0.5326 to 0.4895 (an 8.1% relative decrease) when creators are strictly disjoint between training and test. The three other tree-ensemble models show a similar 4.7-9.4% relative drop, while Linear Regression's non-tree, non-ensemble nature makes it noisier and, in this sample, slightly favored under the disjoint split rather than penalized. The moderate but consistent std across creator partitions (0.02-0.06 Spearman) further indicates that a single random creator split can itself shift the estimate by a non-trivial amount, reinforcing the value of repeating the split rather than reporting one holdout.

This confirms that the headline result in Table 2 is measuring a somewhat easier task than fully cold-start prediction, though the degradation is moderate (under 10% relative for all tree-ensemble models) rather than severe, and CatBoost with SetC remains the strongest model under both evaluation regimes. We report this as an explicit, quantified limitation rather than only a qualitative caveat, and recommend that Table 6, not Table 2 alone, be used when estimating expected performance on content from creators the model has not previously observed.

## 4. Conclusion

This paper presented a reproducible framework for predicting TikTok Viral Score from a refreshed, content-filtered, and hook-annotated Vietnamese short-form video dataset, VN-ViTIED-Hook, built on top of the publicly available ViTIED corpus. Using three nested, creator-agnostic feature sets evaluated under creator-disjoint (GroupKFold) cross-validation across 15 experimental configurations, CatBoost with the full content-plus-hook feature set (SetC) achieved the strongest test performance (Spearman = 0.5326), ranking first within each of the three feature sets and showing the SetA<SetB<SetC monotonic improvement pattern in four of the five algorithms evaluated. Because 99.4% of test-set creators were already observed during training, we additionally quantified performance under a genuinely creator-disjoint cold-start holdout (Section 3.4): test Spearman for CatBoost drops by 8.1% (0.5326 to 0.4895) when creator overlap is eliminated, a moderate but non-negligible degradation that should be used, rather than the headline number alone, when estimating expected performance on entirely new creators. Grouped SHAP analysis identified Video/Content Technical features as the dominant predictive group (36.9%), with Topic and Hook contributing nearly equal, substantial shares (19.0% and 18.0% respectively).

Building on the fine-grained hook annotations, we further constructed a hook-type taxonomy grounded in the shot-scale and point-of-view codebook of Ling et al. [6] and analyzed, for each of the six content industries in the dataset, which hook type is associated with the strongest Viral Score. The combination of close/medium shot scale and narrated delivery, the two attributes Ling et al. found favorable for virality in a general TikTok sample, was the top-ranked and statistically significant hook type in beauty, health, mom-and-baby, and food, while showing no significant association in fashion and tech-and-household. These findings suggest that hook-presentation strategy is not universally optimal across content categories and that industry-specific guidance may be more actionable for creators than a single platform-wide recommendation.

Future work will investigate semantic encoding of the full natural-language hook descriptions rather than rule-based counts alone, replace the speech-based point-of-view proxy with manually or automatically verified point-of-view labels consistent with Ling et al.'s original codebook, extend the taxonomy to a full crossing of scale, point-of-view, and text-presence following the complete original codebook, narrow the cold-start gap identified in Section 3.4 (e.g., via creator-agnostic pretraining or meta-learning), and examine whether the industry-specific patterns identified here generalize to non-Vietnamese short-form video corpora.

## Acknowledgments

This paper was supported by The University of Danang, Vietnam-Korea University of Information and Communication Technology.

## References

1. Purba, K. R., Asirvatham, D., & Murugesan, R. K. (2021). Instagram post popularity trend analysis and prediction using hashtag, image assessment, and user history features. The International Arab Journal of Information Technology, 18(1), 85-94.
2. Mazloom, M., Rietveld, R., Rudinac, S., Worring, M., & van Dolen, W. (2016). Multimodal popularity prediction of brand-related social media posts. In Proceedings of the 24th ACM International Conference on Multimedia (MM 2016) (pp. 197-201). ACM.
3. Chen, X., Chen, J., Ma, L., Yao, J., Liu, W., Luo, J., & Zhang, T. (2018). Fine-grained video attractiveness prediction using multimodal deep learning on a large real-world dataset. In Companion Proceedings of the Web Conference 2018.
4. Tricomi, P. P., Kumar, S., Conti, M., & Subrahmanian, V. S. (2024). Climbing the influence tiers on TikTok: A multimodal study. Proceedings of the International AAAI Conference on Web and Social Media, 18(1), 1503-1516.
5. Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. ACM Transactions on Knowledge Discovery from Data, 6(4), Article 15.
6. Ling, C., Blackburn, J., De Cristofaro, E., & Stringhini, G. (2022). Slapping cats, bopping heads, and Oreo shakes: Understanding indicators of virality in TikTok short videos. In Proceedings of the 14th ACM Web Science Conference 2022 (WebSci '22) (pp. 164-173). ACM.
7. Ho, M. N., Duong, N. T.-H., Le, P. N.-T., Nguyen, A. T.-H., & Do, T.-H. (2025). ViTIED: A Vietnamese TikTok influencer engagement dataset and big data-driven predictive framework. In 2025 RIVF International Conference on Computing and Communication Technologies (RIVF).
8. Arijon, D. (1991). Grammar of the Film Language. Silman-James Press.
9. Tsingalis, I., Vretos, N., Nikolaidis, N., & Pitas, I. (2012). SVM-based shot type classification of movie content. In Proceedings of the 2012 Mediterranean Electrotechnical Conference (MELECON).
10. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In Advances in Neural Information Processing Systems 30.
11. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785-794).
12. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In Advances in Neural Information Processing Systems 30.
13. Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. In Advances in Neural Information Processing Systems 31.
14. Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32.
15. Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. Journal of the American Statistical Association, 47(260), 583-621.
