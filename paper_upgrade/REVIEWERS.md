---
title: REVIEWERS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/reviewers
---

# CSoNet 2026 -- AI-TECH Workshop

## Paper Decision Notification

**Paper:** *Predicting TikTok Viral Score from Public Video Snapshots: A
Controlled Study of Metadata, Caption--Hashtag, and Creator Signals*

**Decision:** **Not accepted for presentation at the AI-TECH Workshop**

**Notification date:** September 27, 2026

------------------------------------------------------------------------

Dear Authors,

On behalf of the Organizing Committee and the Program Committee of the
**AI-TECH Workshop at CSoNet 2026**, we regret to inform you that your
paper *Predicting TikTok Viral Score from Public Video Snapshots: A
Controlled Study of Metadata, Caption--Hashtag, and Creator Signals* has
**not been accepted for presentation at the AI-TECH Workshop**.

We sincerely appreciate the time and effort you invested in preparing
and submitting your work to the workshop.

Please find the reviewers' comments below. We hope that their feedback
will be helpful in further improving the manuscript.

------------------------------------------------------------------------

## Review 1 --- Revision

The authors should state whether train/validation/test splits are
creator-disjoint. This single unspecified detail determines whether the
paper's central conclusion is valid.

The Conclusion states:

> "Enriching the TF-IDF/SVD representations with bigrams and
> higher-dimensional embeddings consistently improved the global ranking
> performance of SetB across most models without evidence of
> overfitting."

No such experiment appears anywhere in Section 3.

-   Page 3: "grouped SHAP importanc"
-   Page 6: Vietnamese word left in English text:
    `"TARGET_LOWER_Q = 0.00 và TARGET_UPPER_Q = 0.99"`

------------------------------------------------------------------------

## Review 2 --- Revision

### 1. Introduction --- Statement of Novelty and Contributions (pp. 2--3)

Revise the paragraphs beginning with "Despite these advances...", "This
study addresses...", "Unlike previous studies...", and the bullet list
under "The main contributions of this paper are summarized as follows".

These passages currently do not sufficiently distinguish the
methodological/scientific contribution from the original ViTIED study
and prior popularity-prediction work.

### 2. Section 2.2 --- Feature-Set Definitions (p. 5)

Revise the descriptions of SetA, SetB, and SetC, especially the passages
describing TF-IDF/SVD representations and creator-profile/history
features. The current descriptions are too general for reproducibility.

Also revise Section 2.3 --- Training Models and Evaluation (p. 7), where
the five models and experimental configurations are introduced without
sufficient implementation/model-configuration details.

### 3. Section 2.2 --- Creator-History Construction and Dataset Splits (pp. 4--5)

Revise the sentence:

> "the time-aware creator-history statistics summarize each creator's
> recent historical performance using only videos published prior to the
> target video, thereby preventing information leakage during model
> training."

The manuscript does not establish whether creators overlap across train,
validation, and test sets, so the claim that leakage is prevented is
currently too strong.

The train/validation/test description in Table 1 should also be
revisited in connection with this issue.

### 4. Section 2.2 --- Viral Score Construction (pp. 5--6)

Revise the definition and terminology surrounding "Viral Score",
particularly the passage defining it from likes, comments, shares, and
saves normalized by views, followed by Winsorization and min--max
normalization.

Equations (1)--(3) and the accompanying explanation of the resulting
score also require revision in relation to what the score actually
represents.

### 5. Section 2.2 --- Target-Age Analysis and Section 3.2(b) --- Robustness under Target-Age Normalization (pp. 6--10)

Revise the methodological description of target-age normalization. The
manuscript explains the target-age distribution shift but does not
define the normalization transformation itself.

The introductory paragraph and interpretation surrounding Table 5 also
need revision because they refer to results "after target-age
normalization" without sufficiently specifying the underlying procedure.

### 6. Section 3.1 --- Global Ranking and Top-K Ranking Performance (pp. 8--9)

Revise the interpretation of differences among SetA, SetB, and SetC,
particularly statements such as:

> "the additional feature groups enhance generalization"

and the comparison of SetB and SetC for Top-K performance.

The reported results contain only point estimates and do not establish
statistical significance or uncertainty.

### 7. Section 3.2(a) --- Table 4 and Its Interpretation (p. 9)

Revise Table 4: "Five-fold cross-validation performance summarized by
feature set" and the paragraphs immediately below it.

The table aggregates results across five different learning algorithms,
making the reported variability difficult to interpret specifically as
cross-validation variability.

### 8. Section 3.3 --- SHAP-Based Model Interpretation and Figure 2 (pp. 10--11)

Revise the comparison of SHAP magnitudes across SetA, SetB, and SetC.
The manuscript explicitly uses LightGBM for SetA and SetB but Random
Forest for SetC, yet Figure 2 visually compares their absolute grouped
SHAP values as though they were directly comparable.

In particular, revise statements such as:

> "creator-history consistently dominates the grouped SHAP importance in
> SetC"

and comparisons of creator-history magnitude with caption--hashtag
features across the different configurations.

### 9. Section 2.3, Figure 1, and Conclusion --- Claims Concerning Ablation Experiments (pp. 4, 7, 12)

Revise the statement in Section 2.3 that "feature ablation analysis was
conducted on SetB and SetC", because the corresponding detailed results
are not subsequently reported.

The "Explainability & Ablation" block in Figure 1 on page 4, especially
the references to feature ablation and TF-IDF/SVD capacity ablation,
also needs revision because these experiments are not clearly presented
in the results section.

Most importantly, revise the conclusion statement:

> "Enriching the TF-IDF/SVD representations with bigrams and
> higher-dimensional embeddings consistently improved the global ranking
> performance of SetB across most models without evidence of
> overfitting."

This conclusion is not adequately supported by the experiments presented
in the main results.

### 10. Section 3.2(b) --- Interpretation after Target-Age Normalization (p. 10)

Revise the sentence:

> "Notably, all five SetC configurations remain the top-performing
> models, preserving the same ordering observed before normalization."

This statement is inconsistent with the reported model rankings.

**Before normalization:**

`Random Forest → LightGBM → CatBoost → XGBoost → Linear Regression`

**After normalization:**

`LightGBM → Random Forest → XGBoost → CatBoost → Linear Regression`

------------------------------------------------------------------------

## Review 3 --- Rejection

This paper offers a systematic empirical investigation of TikTok Viral
Score prediction, incorporating analyses of metadata, textual, and
creator-related features. However, the methodological innovation is
limited, as the framework primarily integrates conventional feature
engineering with established machine learning models.

Notably, the most significant predictive power comes from
creator-history features, suggesting that the model may be capturing
creator-specific engagement patterns rather than the inherent viral
potential of individual videos. Implementing a creator-disjoint
evaluation would be essential to demonstrate the model's ability to
generalize to previously unseen creators.

Additionally, there is a discrepancy between the stated objective of
predicting outcomes "before or shortly after publication" and the
dataset characteristics. Specifically, the median target age is
approximately **542 hours for training** and **877 hours for testing**,
indicating that many videos have already accumulated engagement over
several weeks.

In summary, the experimental analysis is reasonably comprehensive, but
the methodological contribution is limited. Therefore, the paper cannot
be accepted in its current form. I recommend a **weak reject**.

------------------------------------------------------------------------

Once again, we thank you for your interest in the **AI-TECH Workshop**
and for contributing to the workshop review process.

Best regards,

**AI-TECH Workshop Organizing Committee**\
**CSoNet 2026**