---
title: 7_The_Science_of_the_First_Three_Seconds
type: note
permalink: rivf-engagement-benchmark/main-reference/hook/7-the-science-of-the-first-three-seconds
---

# The Science of the First Three Seconds: An Empirical Analysis of Emotional Tone, Rhetorical Style, and Category Norms in Viral TikTok Hooks

**Shruti Mishra**
Department of Consumer Behavior and Decision Sciences
Harrisburg University of Science and Technology
August 2025

**Author Note**
Shruti Mishra
We have no known conflict of interest to disclose.
Correspondence concerning this paper should be addressed to Shruti Mishra, Department of Consumer Behavior and Decision Sciences, Harrisburg University of Science and Technology. Email: SMishra9@my.harrisburgu.edu

---

## Abstract

In today's attention economy, the first three seconds of a video can determine whether a viewer stays on and watches it or scrolls away. This study analyzes 46,605 TikTok "hooks", the opening line of text or speech in a post, drawn from more than 20 content categories. Using emotion‐richness scoring, rhetorical device flagging, and mixed statistical‐machine-learning models, the analysis compares emotional versus informational hooks and evaluates five persuasion devices (questions, "how to" framing, second-person address, negation, and urgency cues). Emotional hooks are scarce (≈ 3.2% of posts) yet drive proportionally higher comments and shares, suggesting deeper audience resonance, while any advantage to likes is modest. Curiosity gaps and urgency statements outperform direct address or instructional phrasing across most categories, while optimal hook length shifts dramatically based on the niche, ranging from ≈ 9 words in news to ≈ 90 in entertainment. Unsupervised clustering uncovers five stable hook archetypes, with Meta/Community Humor and Fast & CTA-Heavy styles leading the chart as the strongest predictors of engagement. Regression-tree, random-forest, and SHAP analyses connect on content category, hook length, urgency cues, and emotional richness as the most reliable predictors of performance. Collectively, the findings highlight that viral success on short-form video rests on an interplay of tone, rhetorical craft, and category norms rather than any single "magic phrase." Practical guidelines are offered for creators and marketers aiming to design hooks that capture attention in the critical first few seconds.

**Keywords:** TikTok hooks, attention economy, curiosity gap, scarcity effect, digital persuasion, emotional tone, rhetorical devices, virality, short-form video, natural language processing (NLP), machine-learning, regression, SHAP, clustering

---

## The Science of the First Three Seconds: An Empirical Analysis of Emotional Tone, Rhetorical Style, and Category Norms in Viral TikTok Hooks

The landscape of digital media and content consumption has evolved drastically over the last few decades. The way audiences discover, consume, engage with, and trust creative works around them has been totally transformed by today's short-form content platforms and TikTok is top of mind, irrespective of topic, demographic, or any other differentiators. With over one billion monthly active users, TikTok is frequently responsible for "viral" phenomena and significant 'trendsetting' moments. Unlike some platforms that are led by long-form content like YouTube, TikTok uses an algorithmic "For You" feed that presents customized 15–60 second videos to each user. The first three seconds of each post determines whether it will receive a complete view or get swiped over as part of today's doomscrolling-led content consumption (TikTok Marketing Science, 2021).

Cognitive evidence reinforces the above platform metric idea with its functional MRI research which shows that the orbitofrontal cortex's value response to a social media clip peaks within 2–4 seconds, offering biological credibility for the "first three seconds" rule (Tong et al., 2020). In addition to that, some recent TikTok-specific analysis supports the behavioral effect too. Hooks that combine a direct you/your pronoun alongside a high‑arousal verb such as "image" or "stop" yield significantly higher completion rates than hooks with semantically neutral phrasing (Abbas et al., 2021). While the infamous "three-second rule" has been popularized by experts and strategists in the field and has some backing from existing research, there is currently not enough comprehensive, peer-reviewed research on what constitutes a successful hook (Abbas et al., 2021).

As a video-led platform with engaging content from billions who love it, TikTok has soon become a global favorite. Researchers are starting to examine TikTok through the lens of "attention economy", in which every swipe competes for a win in the view vs scroll match with the audience's limited cognitive resources (Woods, 2023). Neuroscience studies show that footage packed with vivid emotion lights up reward pathways almost instantly, speeding up information processing time (Tong et al., 2020). Marketing knowledge points towards a similar tale, showing that ads that strike an emotional chord with the audience and run long enough to develop that feeling can travel farther online than messages that are bone-dry or blink-and-you-miss-them type (Berger & Milkman, 2012; Tellis et al., 2019).

Emotion is only half of the equation in this game, though. Curiosity, or the desire to be in the know and fill the knowledge gap, seems to be crucial too. According to curiosity or informational gap theory, people are enticed and feel a psychological pull towards something when they sense a gap between what they know and what they might learn next (Loewenstein, 1994; Kotamarthi, 2020). In practicality, such logic and theory can be employed by using simple clickbait phrasing, such as "You'll never believe what happened next", to utilize that curiosity gap and nudge viewers to keep watching (Matias & Le Quéré, 2023). Content creators or marketers can also lean on other behavioral and psychological tactics such as urgency or scarcity cues, second-person address phrasing ("You have to see this"), and learning biased "how-to" videos to spark a massive increase in engagement (see Guadagno et al., 2015; Biraglia et al., 2021; Biggers et al., 2023).

TikTok's platform architecture and algorithm design boost the impact of these rhetorical tools even more. Since early audience interaction and engagement feed the respective post back to the recommendation system, the platform has the potential to produce exponentially high reach for successful hooks/posts. While there are some studies exploring post virality on older social platforms such as Twitter, Instagram, and YouTube, only a few target TikTok and isolate the textual hook on it (Berger & Milkman, 2012; Saquete et al., 2022). Most existing work and exploration often looks at video assets from a holistic approach, combining all elements of it in one, such as audio, caption, comments, visual, etc. By directing the approach specifically to the opening line and hook, which is the first message or on-screen text, and relating it to its linguistic features and characteristics, this study attempts to fill that void.

### 1.1 Research Justification

This work is timely because it covers two converging trends: the transition from long-form to short-form content consumption trend and the advancement in technology to allow for analysis of large-scale datasets.

The shift from traditional long-form content to today's bite-sized information has intensified the competition for attention. It is important, more than ever, to understand your audience, niche, offering, and more to stand a chance for a single 'viral' content. Technology, too, has caught up and made detailed analysis of large datasets easier with natural language processing tools and publicly available datasets (e.g., Hook dataset by Social Growth Engineers, n.d.) to study micro-text aspects such as emotional tone, rhetorical structure, and creative style/pattern. Over 46,000 hooks spread across 20+ content categories were examined by leveraging these methods and tools.

Research focused on TikTok is still in the early stages. Ayad (2024) discovered that climate-change TikTok rely primarily on pathos (75%), although this study analyzed the complete video content rather than hooks. Tellis et al. (2019) analyzed the emotional and informational appeals in TikTok advertising but did not use rhetorical tactics like questions or scarcity language. The recent Jung et al. study (2025) conducted a qualitative thematic analysis of audience's experience on TikTok and YouTube and identified six main themes around content length, scrolling algorithm, and attention-satisfaction dynamics, but it did not include quantitative modeling or statistical comparisons between platforms.

This study uses a large dataset, mixed-effects statistics, and machine learning to provide nuanced evidence on how emotional tone, rhetorical device usage, and category DNA or norms influence the engagement and virality of a post.

### 1.2 Research Objectives and Questions

The ultimate goal is to decode the science of the first three seconds. In particular, this study questions:

- **Informational versus emotional hooks:** Do compelling hooks such as wonder, horror, or joy outperform the engagement of solely informative hooks?
- How do direct address, questions, curiosity gaps, urgency cues, and framing influence likes, comments, and shares?
- How are the effectiveness of emotional vs informative hooks and other rhetorical methods influenced by varied content categories (such as news, entertainment, and education)?

### 1.3 Structure of the Paper

The paper is organized and structured as follows. Section 2 reviews relevant literature from behavioral science, psychology, and communications/marketing studies topics surrounding or related to attention-economy, emotion vs. information, rhetorical devices, category norms, and more. Section 3 outlines the research questions and the hypotheses of the study. Section 4 has information on the data collection, cleaning, processing, predictors, outcome measures, and analytic measures. Section 5 presents the findings and results. Section 6 discusses the theoretical and practical implications, limitations, and further exploration opportunities, and is followed by a summarized conclusion in Section 7.

---

## 2. Literature Review

The review starts by situating the theme within the broader 'attention‑economy' perspective and framework before diving into discussing the three focal themes—emotional vs. informational content, rhetorical device typology, and category DNA.

### 2.1 Attention Economy

Herbert Simon famously stated that "a wealth of information creates a poverty of attention," a principle that underpins the modern attention-economy theory. On algorithmically led feeds like TikTok's 'For You' page, content providers compete intensely for the viewer's initial few seconds of attention. Early user reactions (likes, comments, and rewatches) go back into TikTok's recommendation engine, resulting in a feedback loop in which an engaging hook quickly unlocks exponential reach (Guardian News and Media, 2022). In other words, initial engagement functions as a kind of digital currency that the platform rewards. Neuroscientific data corroborate this temporal pressure. Functional MRI studies indicate that users' reward-related brain activity peaks almost immediately when a clip begins, after which neural responsiveness drops off. During just the first ~4 seconds of viewing, heightened activation in reward centers (e.g. orbitofrontal cortex) predicts a video's eventual popularity online, whereas failure to trigger this early surge – or worse, eliciting an aversive response – foreshadows decreased engagement (Stanford University, 2020). Researchers have noted that TikTok's rapid‑fire, personalized stream essentially "hijacks" these neural reward pathways within seconds of exposure (Montag et al., 2021). Altogether, both platform dynamics and biology confirm the "first three seconds" rule showing that attention must be captured instantly or the viewer will simply swipe away.

Marketing research reiterates these limitations too. Large-scale assessments of viral video content show that emotionally charged messages are considerably more likely to be shared than neutral or purely factual ones (Mukherjee et al., 2022). A study of over 2,000 video ads found that positively valenced, high-arousal content consistently received higher share counts than low-arousal content (Berger & Milkman, 2012; Tellis et al., 2019). In contrast, communications that are highly brand-centric or solely utilitarian do poorly on social sharing metrics (Mukherjee et al., 2022). Curiosity, on the other hand, can capture people's attention. According to information-gap theory, when people see a gap between what they know and what they want to know, it causes a cognitive itch, motivating them to close the gap (Loewenstein, 1994; Mukherjee et al., 2022). Neuroscientific research confirms that curiosity triggers the brain's reward network, making expecting information as appealing as anticipating a monetary reward (Kidd & Hayden, 2015). Creators routinely exploit this effect: teaser hooks that deliberately withhold information (e.g. "You won't believe what happens next") spark an urge to keep watching in order to resolve the mystery (Mukherjee et al., 2022). Field evidence shows that such curiosity-based "clickbait" phrases can boost engagement – up to a point, at least, since audiences may become wary of overblown hype (Mukherjee et al., 2022). The interdisciplinary insights above suggest that successful TikTok hooks must simultaneously ignite an affective jolt or a surge of curiosity and signal enough potential value to convince the viewer that continuing to watch will be worth their time. In an attention-driven economy marked by a plethora of content and a shortage of focus, creators just have seconds, if that, to provide that emotional or cognitive return.

### 2.2 Emotional vs Informational Content

**Emotion in digital persuasion.** Emotional language increases arousal, speeds up cognitive processing, and reinforces memory traces. Viral-ad meta‑analyses show that positively valenced content such as excitement, inspiration, warmth correlates with higher share counts (Tellis et al., 2019; Saquete et al., 2022). Negatively valenced high‑arousal emotions (anger, anxiety) can also boost sharing, particularly when moral outrage is involved (Berger & Milkman, 2012), and a cross-platform study by Abbas et al. (2021) similarly found that high-arousal emotional wording increases engagement.

**Informational value and cognitive load.** According to the dual-process model proposed by Petty & Cacioppo (1986), any messages or information that is processed via the central route, that would entail structured, systematic, and information-rich messages, demand high cognitive effort but also result in long-term learning. High cognitive load in fast-scroll scenarios may reduce engagement (Saquete et al., 2022). The research investigates whether dense informational hooks pay off or if emotion provides a more efficient attentional entry point.

**Curiosity and the information gap.** Loewenstein (1994) argues that perceived information gaps produce a visceral "wanting" state. Field studies confirm that curiosity‑based headlines lift click‑through rates (Kotamarthi, 2020). Yet empirical analysis of curiosity language in TikTok hooks is scarce. Research in cognitive psychology shows that curiosity triggers dopaminergic reward pathways (Matias & Le Quéré, 2023) and is amplified when the headline withholds a numeric or unexpected detail (Kotamarthi, 2020).

**Urgency and scarcity.** According to persuasion research, scarcity is a powerful and effective tool (Guadagno et al., 2015). Field experiments indicate that limited-quantity offers can outperform limited-time offers in driving sharing behavior, and urgency framing in political campaigns significantly increases audience response (Biggers et al., 2023).

### 2.3 Rhetorical Device Typology

Short-form persuasion relies on five devices: inquiries, urgency/scarcity cues, direct second-person address, curiosity gaps, and numbered how-to lists (Guadagno et al., 2015; Biraglia et al., 2021). Scarcity appeals can increase perceived value, but extreme urgency can backfire by signaling manipulation (Biraglia et al., 2021). Prior cross-platform study indicates that curiosity and scarcity wording outperform direct address (Varga, 2024), but device-level evidence on TikTok is sparse.

### 2.4 Contextual Norms and Category DNA

Different content types have varied audience expectations. Comedy and music rely on surprise and narrative building while journalism demands concision and finance values utility (Woods, 2023). A research of TikTok, Instagram, and YouTube indicates that TikTok influencers use scarcity language and direct address more frequently than creators on other platforms (Varga, 2024). The algorithmic distribution on TikTok encourages category-specific biases and patterns and having a good understanding of these conventions is critical to establishing hook effectiveness.

### 2.5 Gaps in the Literature

While previous study emphasizes the relevance of emotion and rhetorical strategies, there are significant gaps:

- **Limited TikTok-specific evidence:** TikTok's short‑form, algorithmic feed, and overlay of text on video create a unique dynamic, and very few academic papers isolate the textual hook as the unit of analysis. This niche remains unexplored.
- **Lack of comparative analysis:** Existing studies on a similar topic often focus on either the emotional content impact or the effectiveness of rhetorical strategies, but not both at once in the same analysis for deeper context. The interaction between tone alongside rhetorical structure remains underexplored.
- **Neglect of category norms:** Studies rarely examine how category influences the effectiveness of different hook strategies. There is little to no guidance on whether motivational language works better in certain niches or informational content.
- **Fragmented integration of trends:** Limited work is available that integrates TikTok's algorithm-driven audio/visual trends (Woods, 2023) with textual hook analysis.

To help address these issues and fill these gaps, this study draws on a large, real-world TikTok dataset and combines insights from rhetorical coding, sentiment analysis, and category-based insights to better understand what drives engagement and virality.

---

## 3. Hypotheses and Research Questions

Following the insights and theories from the literature review, the following hypotheses and research questions were put together to guide the exploration and empirical analysis:

- **Hypothesis 1 (H1): The Primacy of Feeling.** Emotional hooks yield significantly higher engagement rates (like, comment, share) than information-driven hooks. Emotional stimuli such as awe, fear, joy, etc., attract more attention than simple informative messages.

- **Hypothesis 2 (H2): The Strategy of Intrigue.** Rhetorical devices emphasizing curiosity gaps and urgency produce higher engagement than direct address or how‑to framing. Specifically, statements invoking surprise ("You'll never guess…") or scarcity ("Limited time only!") will outperform direct commands ("You need to see this") or instructional hooks ("3 ways to…").

- **Hypothesis 3 (H3): The "Right" Length is Relative.** The optimal hook length varies significantly across different categories. Categories with storytelling or lyrical elements favor longer hooks, while other categories favor more concise hooks. Engagement for TikTok can be maximized when the hook length of the post aligns with the respective category norms.

- **Research Question 1 (RQ1): Decoding a Niche's "Dialect."** What are the dominant rhetorical styles in different categories? Do certain hook types naturally dominate in certain categories than other niches?

- **Research Question 2 (RQ2): Uncovering Latent Hook Archetypes.** What are the latent clusters of hook styles across the dataset, and how do these clusters relate to engagement metrics and content categories?

---

## 4. Method

### 4.1 Data Collection and Description

The TikTok hook dataset used in this study is extracted from the dataset resources of Social Growth Engineers site. It consists of 46,605 datapoints gathered from posts of over 1950 consumer brand accounts between late 2019 to early 2025.

Hooks are the first line of text or message (often overlaid on videos) extracted from publicly available posts across more than 20 categories, including entertainment, education, finance, travel, news, business, and more. Each data row includes:

- Hook text - the first message, caption, or text overlay of the video (first interaction)
- Main category - assigned based on content (e.g., entertainment, finance).
- Views, likes, comments, shares - raw engagement counts.
- Creator username - public account holders.
- Length - number of words in the hook.
- Date - date the post was uploaded to TikTok
- Ad link - link to the respective post on TikTok
- Caption - text description/caption added by the creator to the video (if there is one)

Posts were filtered to remove duplicates and non‑English hooks to maintain relevancy and meaning. The dataset represents a convenience sample of popular consumer apps brand creators, and while comprehensive, it may overrepresent highly followed accounts on the platform.

### 4.2 Data Cleaning and Preprocessing

Several steps were taken to prepare the data for analysis:

- **Removing outliers and missing data.** Hooks with missing engagement metrics or category labels were discarded. While no formal outlier trimming was applied, this was an intentional and deliberate choice to help preserve the real-world variance between viral and low-performing posts. Instead, issues such as potential skew and heteroscedasticity was addressed by normalizing the engagement metrics by views, which helped in reducing the disproportionate impact of creators with large audiences.

- **Normalization of engagement metrics.** Engagement counts vary widely between creators with different follower bases and category types. To solve for that, raw counts of likes, comments, and shares were turned into rates by dividing all of them by views, which resulted in three normalized metrics: like rate, comment rate, and share rate. These rate-based metrics allowed to correct for follower disparity and reduced heteroscedasticity. Like rate ranged from 0 to 1.59, with an average of 0.037. Comment rate ranged from 0 to 0.35, with an average of 0.001 and share rate ranged from 0 to 1.16, with an average of 0.002.

- **Hook length.** To retain the core essence and sentimental meaning of the hooks, hook length was computed using word count instead of character counts because the later could easily introduce some unnecessary and irrelevant elements to the hook length score such as extra spaces, multiple periods, special character usage, etc. The calculated hook length ranged from 1 to 342 words, with a mean of 10.95 words and a median of 8 words. Longer hooks (>150 words) were rare.

- **Classification of emotional versus informational hooks.** Emotions were tagged to each data row and emotional richness, meaning the number of unique emotional words (among eight categories: joy, trust, fear, surprise, sadness, disgust, anger, and anticipation), was computed using the widely accepted NRC Emotion Lexicon. Following prior work, hooks with richness greater than two were labeled emotional, while hooks with two or fewer emotion words were labeled informational. This showed 1,481 emotional hooks (3.2%) and 45,124 informational hooks (96.8%).

- **Rhetorical feature extraction.** Binary flags were defined for five different rhetorical devices: (i) is_question if the hook contained a question mark; (ii) is_howto if it started with a number or the phrase "how to"; (iii) is_dont if it included negative commands like "don't"; (iv) uses_you if it contained second‑person pronouns such as "you", "your" and more; and (v) urgency_flag if it included words or phrases indicating time scarcity such as "limited time", "now", "immediately", and more. Regular expressions were used to detect these patterns, and these were treated as binary indicators in modeling.

- **Category encoding.** The categorical variable, main_category, was one‑hot encoded for modeling purposes. To prevent multicollinearity, one category level was dropped and treated as the reference during modeling, following R's default contrast settings. One category, NA, was removed from some statistical analysis too as the category represented some datapoints with missing category information.

- **Text vectorization and dimensionality reduction.** TF‑IDF vectorization was applied to hook texts to enable clustering analysis. The resulting high-dimensional matrix was reduced using UMAP (Uniform Manifold Approximation and Projection) with n_neighbors = 15 and min_dist = 0.2, allowing the data to be projected in 2D space while preserving semantic structure for improved clustering performance.

### 4.3 Predictors

The explanatory factors in this study include the linguistic and structural characteristics of each TikTok hook, as well as the contextual indications related to content categorization.

**Linguistic tone.** Affective intensity was operationalized using emotion richness, which is defined as the number of various emotional categories detected in the hook using the NRC Emotion Lexicon. Hooks were characterized as emotional (two or more distinct feelings) or informative. Valence, the total sentiment polarity, was also included as a control variable, calculated using the same lexicon's positive and negative ratings.

**Rhetorical devices.** Five binary variables were constructed to capture persuasive patterns commonly observed in high-performing content:

- is_question - indicates the presence of a question mark
- is_howto - flags hooks that begin with "how to" or a number
- is_dont - captures use of direct negation or urgency (e.g., "don't")
- uses_you - detects second-person pronouns such as "you" or "your"
- urgency_flag - identifies urgency-inducing words (e.g., "now," "stop," "wait")

All these rhetorical features were extracted using regular expressions and incorporated as binary indicators in subsequent modeling.

**Length and structure.** The hook length was measured as the total number of words in the opening line of the posts and calculated accordingly. This continuous variable was included to be part of the analysis to assess whether shorter or longer hooks were associated with different engagement outcomes. No higher-order polynomial terms or syntactic structure flags (e.g., verb-first constructions) were implemented.

**Platform context.** The main_category variable initially included 25 unique and distinct topical categories. During modeling, one category was dropped to serve as the reference group, following R's default contrast behavior, resulting in 24 mutually exclusive dummy variables. One category, NA, was removed from some statistical analysis too as the category represented some datapoints with missing category information. Temporal features such as upload year were not included in the final model.

### 4.4 Outcome Measures

Views, likes, comments, and shares are the four basic engagement metrics provided by TikTok. In order to account for and adjust variations in audience size amongst creators and ensure comparability across posts, three rate-based outcome variables were calculated (Tellis et al., 2019).

- Like rate = likes ÷ views
- Comment rate = comments ÷ views
- Share rate = shares ÷ views

To correct for data-skewing variables like follower count and viral reach, all engagement metrics were normalized and used as dependent variables for the subsequent regression, statistical, and clustering analyses.

These normalized engagement metrics correct for any heteroscedasticity or data-skewing caused by variables like follower count and viral reach. These rates served as the dependent variables for the subsequent analyses throughout the study such as regression, statistical, and clustering. Each rate points to a different level of participation by users, ranging from passive praise and endorsement with likes to active promotion and distribution with shares, and is examined separately to maintain interpretative clarity.

### 4.5 Analytical Approach

The study employed both statistical tests/inferences and machine learning models to appropriately evaluate the impact of hooks and their characteristics on engagement outcomes on TikTok.

**Descriptive and exploratory analysis.** Summary statistics (means, variances) were computed for engagement rates across rhetorical features and tonal types. Visualizations for these statistics included histograms, bar plots, and smoothed scatterplots (e.g., hook length vs. like rate) to highlight patterns and outliers.

**Hypothesis testing.** To assess differences in engagement by tone and rhetorical devices, these tests and analyses were conducted:

- Welch's t-tests and Cohen's d estimate (emotional vs. informational tone),
- One-way ANOVAs (main category and rhetorical device groups), and
- Tukey HSD post-hoc tests to identify significant pairwise contrasts

**Regression tree modeling.** A regression tree was trained to estimate like rate based on rhetorical features, tone, hook length, and category. The resulting splits revealed interpretable rules on how specific combinations of features predict higher or lower engagement.

**Random forest model.** To capture nonlinear interactions and assess feature importance, a random forest (n = 300 trees) was fitted, and variable importance was quantified using Gini impurity decrease.

**Clustering analysis.** To address RQ2, k-means clustering (k = 5) was applied on UMAP-reduced TF-IDF vectors of hook text. The analysis was repeated across five random seeds to assess stability. Cluster interpretation drew on top bigrams and rhetorical device prevalence.

**Visual diagnostics.** Visual aids were put together to illustrate major findings. For instance, Figure 1 shows dataset distribution based on post views, Figure 2 plots hook-length trends versus average like rate by category, and Figure 3 displays cluster size distribution across all seeds.

**Figure 1**
*Distribution of TikTok Views (using logarithmic scale)*
> **[Mô tả hình]** Biểu đồ histogram (cột màu cam) thể hiện số lượng bài đăng (trục tung "Number of Posts") theo số lượt xem (trục hoành "Views", thang logarit từ 100 đến 100,000,000). Phân bố có dạng hình chuông lệch nhẹ, đỉnh tập trung quanh khoảng 10,000–100,000 lượt xem, với số lượng bài giảm dần về hai đầu.

**Figure 2**
*Hook Length vs. Average Like Rate (by category)*
> **[Mô tả hình]** Lưới gồm 24 biểu đồ đường nhỏ (small multiples), mỗi biểu đồ ứng với một danh mục nội dung (Books, Business, Developer Tools, Education, Entertainment, Finance, Food & Drink, Games, Health & Fitness, Kids, Lifestyle, Medical, Music, Navigation, News, Photo & Video, Productivity, Reference, Shopping, Social Networking, Sports, Travel, Utilities, Weather). Mỗi đường thể hiện mối quan hệ giữa độ dài hook (trục hoành, "Hook Length (words)") và tỷ lệ like trung bình (trục tung, "Average Like Rate"). Các đường dao động không đều, cho thấy mối quan hệ giữa độ dài hook và tỷ lệ thích không tuyến tính và khác nhau rõ rệt giữa các danh mục.

**Figure 3**
*Bar chart based on size for cluster distribution (across all five seeds)*
> **[Mô tả hình]** Năm biểu đồ cột nhỏ, mỗi biểu đồ ứng với một seed ngẫu nhiên (652976, 489914, 731853, 534583, 524775), thể hiện số lượng bài đăng (Count) rơi vào từng trong 5 cụm hook style: Direct & Habitual, Fast & CTA-heavy, Abstract/Emotive, Explainer/Curiosity, Meta/Community Humor. Kích thước các cụm thay đổi khá nhiều giữa các seed (ví dụ seed 652976: Fast & CTA-heavy lớn nhất ~1894; seed 524775: Meta/Community Humor lớn nhất ~2398), cho thấy sự dao động về thành phần cụm giữa các lần chạy.

### 4.6 Validity and Reliability

Multiple strategies were employed throughout the study to support the validity and reliability of our findings. Linguistic tone was computed using the NRC Emotion Lexicon, a widely accepted framework for sentiment analysis (Mohammad & Turney, 2012). The emotion richness of the hooks was defined as the number of distinct emotion categories expressed per post, and the tone of the hooks (emotional vs. informational) was generated accordingly.

A random forest model was trained using hook tone, hook length, category, and emotion richness as predictors of engagement in order to validate this classification. This helped show that tone categories corresponded to important behavioral variations, in turn supporting construct validity.

Clustering analysis was replicated five times using various random seeds, each derived from a common base seed, to evaluate the robustness of latent hook groupings. Cluster labels and interpretations were based on bigram prevalence and rhetorical device patterns and the clusters remained consistent across runs, and the resulting clusters in the groupings demonstrated moderate stability.

Potential biases were addressed by normalizing engagement metrics (likes, comments, shares) by views to account for follower and virality disparities. Still, certain limitations remain there. It is crucial to recognize that the dataset is skewed toward high-visibility creator accounts, and some algorithmic amplification effects (e.g., trending sounds, timing) could partially confound hook-level effects. However, the aim was to mitigate such external noise by focusing strictly on the hook text and isolating the first few seconds of the post.

---

## 5. Results

### 5.1 Descriptive Statistics and Exploratory Analysis

#### 5.1.1 Hook Tone Distribution

Figure 4 visualized the distribution of emotional versus informational hooks in the dataset. Emotional hooks made up about ≈3.2% of the sample, while informational hooks dominated the sample dataset with a whopping ≈96.8%. This noticeably large imbalance suggests that most viral TikTok creators lean heavily on informational formats such as tips and how-to videos, perhaps because tips and how‑to formats are common and easier to work with. Despite their rarity, emotional hooks demonstrated comparable or even slightly better engagement on certain metrics.

**Figure 4**
*Bar chart showing the emotional vs information hook distribution*
> **[Mô tả hình]** Biểu đồ cột đơn giản với hai cột: "emotional" (màu hồng, giá trị 1,481) và "informational" (màu tím/xanh, giá trị 45,124), trục tung là "Number of Hooks", trục hoành là "Hook Tone". Cột informational cao vượt trội, minh họa rõ sự mất cân bằng lớn giữa hai nhóm (≈3.2% vs ≈96.8%).

The mean like rate for emotional hooks was 0.0357, while informational hooks had a slightly higher rate at 0.0372. However, emotional hooks had a higher mean_comment_rate (0.00126 vs. 0.00099) and a higher mean_share_rate (0.00201 vs. 0.00222). Expectedly, emotional hooks were substantially longer, with an average of 47.47 words, compared to just 9.75 words for informational hooks. These results emphasize that while shorter and concise informational hooks remain the norm on TikTok, emotional hooks, though less common or popular, tend to spark more active forms of engagement, particularly comments and shares. Their longer and more expressive nature might help foster a deeper connection with viewers, even if they aren't the go-to strategy for most creators.

#### 5.1.2 Category Distribution and Hook Length

The dataset covered over 20 categories. Health and fitness (17.3%), education (13.7%), social networking (11.4%), travel (6.1%), and finance (5.9%) were some of the top categories in the dataset by post count. Figure 5 visualized the above information in a bar chart. Hook length varied dramatically across niches. The optimal hook length, defined as the mode of the length distribution among posts with above‑average like rate, for entertainment category was about 91 words, while for news that length was only ~9 words. Figure 6 showed the optimal hook length for all main category. The figure revealed some striking differences: shopping content performed best with about 65‑word hooks, entertainment with 91 words, business with 45 words, and education with ~0 (indicating that extremely short, often one‑word hooks like "Stop!" could still perform well). These results confirm that audience expects different pacing and levels of detail from brands and content creators across varied category niches.

**Figure 5**
*Bar chart showing top 10 main categories of the dataset*
> **[Mô tả hình]** Biểu đồ cột ngang thể hiện 10 danh mục có số lượng bài đăng nhiều nhất (trục hoành "Post Count", trục tung liệt kê tên danh mục), sắp xếp giảm dần: Health & Fitness (17.3%), Education (13.7%), Photo & Video (13.7%), Social Networking (11.4%), Lifestyle (10.8%), Entertainment (10.5%), Travel (6.1%), Shopping (5.9%), Finance (5.9%), Productivity (4.9%).

**Figure 6**
*Bar chart showing optimal hook length by category*
> **[Mô tả hình]** Biểu đồ cột ngang thể hiện độ dài hook tối ưu (trục hoành "Optimal Hook Length (words)") cho từng danh mục (trục tung), sắp xếp giảm dần: Music (113 từ), Entertainment (91), Social Networking (89), Travel (81), Health & Fitness (77), Shopping (65), Food & Drink (54), Medical (49), Photo & Video (47), Games (47), Lifestyle (45), Business (45), Sports (37), Finance (37), Productivity (35), Reference (21), Books (17), Kids (10), Weather (9), News (9), Navigation (7), Developer Tools (4), Utilities (0), Education (0).

### 5.2 Hypothesis 1

To evaluate Hypothesis 1, engagement rates between emotional and informational hooks were compared using Welch's t-tests and Cohen's d effect size was calculated to assess the size of these differences.

- The like rate difference was not statistically significant (p = 0.1278), and Cohen's d of -0.038 suggests a negligible effect size.
- The comment rate difference was also non-significant (p = 0.2673, d = 0.059).
- The share rate difference approached significance (p = 0.0537, d = -0.025), but still indicated a negligible effect.
- The hook length difference, however, was highly significant (p < 0.001) with a very large effect size (d = 2.884), confirming that emotional hooks are considerably longer than informational ones.

These findings partially supported Hypothesis 1. While emotional hooks were more elaborative and shareable, the variations in raw engagement rates (likes, comments, and shares) were neither statistical nor practically significant. Thus, although emotional content correlated with previous literature on shareability, informative content remained equally, if not more, effective on platforms like TikTok, where brevity and clarity are frequently rewarded.

### 5.3 Hypothesis 2

To explore Hypothesis 2, rhetorical devices were tested to see if different strategies around it led to varying levels of engagement. Focus was on five features, namely the presence of a question, the use of second-person pronouns ("you"), inclusion of "how to" in hooks, urgency expressions such as "wait" and "limited time", and negative commands such as "don't".

Differences in like rate were tested across rhetorical devices using a one-way ANOVA and the results revealed a statistically significant difference between device types (F(4, 16801) = 25.61, p < 0.001). Post-hoc Tukey HSD comparisons confirmed that hooks using how-to phrasing (mean_like_rate = 0.029) significantly underperformed compared to those using urgency cues (mean_like_rate = 0.041), questions (mean = 0.036), and direct address using "you" (mean = 0.039). The hooks using negative commands (is_dont) also performed significantly well (mean_like_rate = 0.041), though the difference between it and urgency hooks was not statistically significant when analyzed through pairwise difference. The pairwise difference between urgency_flag and is_howto was especially strong (p < 0.001), as was the contrast between uses_you and is_howto (p < 0.001).

These results supported H2. Rhetorical devices and strategies that activate scarcity (urgency) and curiosity (questions) tend to be more effective than those relying on instructional phrasing or direct address. These findings about the different rhetorical devices align with persuasion theory, particularly Cialdini's (2009) principles, which identifies urgency and curiosity as powerful psychological triggers in digital communication.

### 5.4 Hypothesis 3

Hypothesis 3 examined the influence of content category (main category) on engagement levels and whether optimal hook length varied by category.

A one-way ANOVA confirmed that like rate differed significantly across content categories (F = (23, 46206) = 46206, p < .001). This indicated that content/category type has a meaningful impact on engagement. Post-hoc Tukey HSD tests revealed statistically significant pairwise differences, with categories such as entertainment, education, social networking, and health & fitness consistently achieving higher mean like rates than categories like photo & video, productivity, and travel. These differences were confirmed by the non-overlapping 95% confidence intervals visualized in Figure 7 and the pairwise contrasts in Figure 8.

**Figure 7**
*Point plot showing mean like rate per category with 95% confidence intervals (CI)*
> **[Mô tả hình]** Biểu đồ điểm (point plot) với thanh sai số 95% CI, trục tung "Mean Like Rate", trục hoành liệt kê 10 danh mục (Entertainment, Education, Social Networking, Health & Fitness, Finance, Lifestyle, Shopping, Travel, Photo & Video, Productivity), sắp xếp giảm dần từ ~0.050 (Entertainment) xuống ~0.026 (Productivity). Entertainment và Education có khoảng tin cậy không chồng lấn với nhóm cuối (Travel, Photo & Video, Productivity), xác nhận khác biệt có ý nghĩa thống kê.

**Figure 8**
*Pairwise comparison between categories using Tukey HSD Difference*
> **[Mô tả hình]** Biểu đồ rừng (forest plot) hiển thị chênh lệch trung bình về like rate (trục hoành "Mean Difference in Like Rate", từ -0.04 đến 0.04) giữa các cặp danh mục (trục tung, ví dụ: News-Medical, Sports-Reference, Reference-News, Reference-Entertainment...), mỗi điểm kèm khoảng tin cậy. Các cặp phía trên (như News-Medical, Sports-Reference) có chênh lệch dương; các cặp phía dưới (như Reference-News, Reference-Entertainment) có chênh lệch âm mạnh, thể hiện sự khác biệt rõ rệt về hiệu suất giữa các danh mục.

To explore the role of structure, the optimal hook length for each category, defined as the most frequent length among high-performing posts, specifically, those exceeding the median like rate, was calculated and analyzed. Results indicated that categories with longer optimal hook lengths (e.g., entertainment ≈ 91 words, shopping ≈ 65 words) were generally more engaging. In contrast, categories such as news and education, where optimal lengths clustered around 0–9 words, performed less favorably.

These findings supported Hypothesis 3 and suggested that engagement effectiveness is shaped by both content category and structural expectations. Categories favoring storytelling or visual immersion (e.g., entertainment, shopping) appeared to benefit from longer hooks, while more utilitarian or time-sensitive categories (e.g., news, education) tended to perform better with brief and direct opening lines. This highlighted the importance of customizing the hook design to the communicative norms and expectations within each content niche.

### 5.5 Clustering Analysis (RQ2)

To identify underlying patterns in hook styles, TF-IDF vectorization, followed by UMAP dimensionality reduction, was used, and finally k-means clustering (k = 5) was applied. This uncovered five distinct latent hook clusters:

- **Direct & Habitual** - Short, action-based commands (e.g., "Stop scrolling")
- **Fast & CTA-Heavy** - Multiple calls to action with urgency cues
- **Abstract/Emotive** - Metaphorical and emotionally rich language.
- **Explainer/Curiosity** - Includes questions and explanatory phrases
- **Meta/Community Humor** - Self-referential, community-centered humor

Figure 9 visualized the UMAP projection of post embeddings, clustered via k-means (k = 5). Each color represented a distinct hook style cluster. The plot shows meaningful spatial separation between clusters, suggesting strong underlying stylistic differences.

**Figure 9**
*UMAP cluster visualization across all five seeds*
> **[Mô tả hình]** Năm biểu đồ phân tán (scatter plot) nhỏ, mỗi biểu đồ ứng với một seed, trục V1/V2 là tọa độ UMAP 2 chiều. Các điểm dữ liệu được tô màu theo 5 cụm hook style (Direct & Habitual, Fast & CTA-heavy, Abstract/Emotive, Explainer/Curiosity, Meta/Community Humor). Phần lớn điểm dữ liệu tập trung dày đặc gần gốc tọa độ, với một số điểm ngoại lệ (outlier) rải rác xa hơn, cho thấy có sự tách biệt không gian giữa các cụm nhưng với mật độ không đồng đều.

Clustering was repeated across five random seeds to assess stability and ensure robustness. Figure 10 showed cluster sizes across five random seeds while Figure 11 visualized the cluster assignments using heatmap. Results from these charts, combined with the stability summary, showed that while Meta/Community Humor cluster had high consistency, suggesting strong thematic cohesion, Fast & CTA-Heavy cluster fluctuated in size and composition.

**Figure 10**
*Different cluster sizes across all five seeds*
> **[Mô tả hình]** Biểu đồ cột nhóm (grouped bar chart), trục hoành là 5 cụm hook style (Direct & Habitual, Fast & CTA-heavy, Abstract/Emotive, Explainer/Curiosity, Meta/Community Humor), trục tung là "Number of Posts", với các cột màu khác nhau đại diện cho 5 seed khác nhau. Chiều cao cột dao động mạnh giữa các seed cho từng cụm, minh họa tính không ổn định về kích thước cụm.

**Figure 11**
*Clustering assignment heatmap (across all seeds)*
> **[Mô tả hình]** Bản đồ nhiệt (heatmap) kèm dendrogram phân cấp bên trái, trục hoành là 5 seed (Seed_652976, Seed_489914, Seed_731853, Seed_534583, Seed_524775), trục tung là các bài đăng chung giữa các seed (Shared Post IDs). Màu sắc (thang màu tối-vàng, giá trị 1–5) thể hiện nhãn cụm được gán cho từng bài ở mỗi seed. Các dải màu không hoàn toàn đồng nhất theo hàng ngang, cho thấy một số bài đăng bị gán vào cụm khác nhau tùy theo seed — phản ánh mức ổn định cụm ở mức trung bình.

Overlaying engagement data on this clustering information revealed more nuanced and interesting patterns, showcased in Figures 12 and 13. Meta/Community Humor and Fast & CTA-heavy clusters achieved the highest average like rate, suggesting that humor and direct calls to action are especially effective at grabbing attention. In contrast, Explainer/Curiosity and Abstract/Emotive clusters, while conceptually rich, trailed slightly behind, possibly due to longer cognitive processing time or audience saturation.

**Figure 12**
*Average like rate for all five clusters*
> **[Mô tả hình]** Biểu đồ cột đơn, trục tung "Avg Like Rate" (0 đến 0.08), trục hoành là 5 cụm sắp xếp giảm dần: Meta/Community Humor (~0.084, cao nhất), Fast & CTA-heavy (~0.081), Direct & Habitual (~0.076), Abstract/Emotive (~0.075), Explainer/Curiosity (~0.073, thấp nhất).

**Figure 13**
*Proportion of Main Categories in each cluster type*
> **[Mô tả hình]** Biểu đồ cột chồng (stacked bar chart) theo tỷ lệ phần trăm (trục tung "Proportion", 0–100%), trục hoành là 5 cụm hook style. Mỗi cột thể hiện tỷ trọng của 4 danh mục chính (Education, Entertainment, Health & Fitness, Social Networking) trong cụm đó. Tỷ lệ phân bổ tương đối đồng đều giữa các cụm (khoảng 1/3 mỗi danh mục), ngoại trừ cụm Abstract/Emotive có tỷ trọng Social Networking cao hơn hẳn.

This clustering analysis confirmed that engagement is influenced by elements beyond explicit tone or rhetorical features. Latent stylistic groupings in hook design can meaningfully influence audience engagement, too. The analysis reinforced the importance and power of emotional richness and curiosity-driven structures while predicting creative performance.

### 5.6 Regression Tree and Random Forest

To explore the predictive structure of the dataset, a regression tree and a random forest model were built, with engagement metrics (like rate) as the outcome variables and linguistic and contextual features as predictors.

**Figure 14**
*Regression tree showing drivers of like rate*
> **[Mô tả hình]** Sơ đồ cây hồi quy (regression tree) phân nhánh từ gốc xuống các lá. Nút gốc thể hiện like rate trung bình toàn bộ (0.037, n=100%). Nhánh chia đầu tiên dựa trên main_category (tách nhóm Books/Developer Tools/Education/Entertainment/Finance/Food & Drink/Games/Health & Fitness/Lifestyle/Music/News/Social Networking/Sports khỏi nhóm còn lại). Nhánh chia thứ hai dựa trên hook_length (ngưỡng 34 từ và 8 từ). Các nhánh sâu hơn dựa trên emotion_richness và uses_you. Các nút lá (hình bầu dục xanh) hiển thị like rate dự đoán và tỷ lệ phần trăm dữ liệu rơi vào mỗi nhánh, dao động từ ~0.025 đến ~0.245.

The regression tree revealed that:

- The first and most important split was on main category, staying consistent with the earlier findings that some content types consistently perform better than others.
- The next crucial split was based on hook length, where the results diverged from initial assumptions. Contrary to the earlier assumptions, shorter hooks performed better. Posts with fewer than 8 words achieved the highest average like rate (~0.050), whereas longer hooks over 34 words dropped to an average like rate of ~0.028. This suggests that concise, punchy openings may outperform extended ones in fast-paced feed environments.
- Further branches included emotional richness and the use of second-person pronouns ("you"), but their impact on engagement was less pronounced.

The random forest model confirmed these patterns. According to the feature importance plot based on the Gini index (Figure 15), the most influential and important predictors were main category, hook length, urgency flag, and emotion richness. Rhetorical features like "is_question" or "is_howto" had a much smaller impact than the others on the list.

**Figure 15**
*Feature importance plot based on Gini Index*
> **[Mô tả hình]** Biểu đồ điểm (dot plot) ngang, trục hoành "IncNodePurity" (0 đến 1.5), trục tung liệt kê 4 biến dự đoán: main_category (điểm cao nhất, ~1.5), hook_length (~0.35), emotion_richness (~0.15), hook_tone (gần 0, thấp nhất). Thứ tự này xác nhận main_category là yếu tố dự đoán quan trọng nhất.

This highlighted that contextual and structural variable such as category, hook length, and rhetorical devices are all influential in predicting success instead of solely relying on isolated rhetorical features.

### 5.7 SHAP Value Distribution

SHAP (SHapley Additive exPlanations) values were calculated on three 3,000-row of data selected randomly from the sample using the trained random forest model to explore how each feature contributed to predicting like rate (one SHAP Distribution added as Figure 16).

**Figure 16**
*SHAP Distribution using 3000 random rows (1 of 3)*
> **[Mô tả hình]** Biểu đồ phân tán dạng "beeswarm/strip" thể hiện phân bố giá trị SHAP (trục tung "SHAP Value (phi)", từ -0.010 đến 0.010) cho 4 đặc trưng (trục hoành: emotion_richness, hook_length, hook_tone, main_category). Mỗi chấm là một quan sát trong mẫu 3,000 dòng. hook_length và main_category có độ phân tán lớn nhất (cả giá trị dương và âm), trong khi hook_tone có độ phân tán hẹp nhất, tập trung gần 0 — phù hợp với nhận định hook_tone có ảnh hưởng dự đoán yếu và ổn định thấp nhất.

- Main category emerged as the most consistent and stable driver of engagement. The SHAP plots show that category-related differences have a broad, predictable impact, supporting earlier results from both regression trees and feature importance rankings.
- Hook Length and Emotion Richness exhibited both positive and negative SHAP values depending on the instance, suggesting a nonlinear or interaction-based effect. In other words, a longer hook or emotionally rich phrase won't always improve performance; the success of TikTok posts depends on context and content type too.
- Hook Tone (emotional vs. informational) showed the least variability and lowest magnitude of SHAP contribution across all samples, reinforcing the earlier finding that tone alone isn't a strong standalone predictor.

The SHAP analysis confirmed that no single feature dominates engagement prediction and that performance is shaped by a combinatorial effect of multiple creative elements such as content category, structure, and language, and more, highlighting the value of more nuanced, data-driven strategies rather than a one-size-fits-all rule of marketing and content creation.

---

## 6. Discussion

### 6.1 Key Findings and Theoretical Implications

This study offers several contributions to the understanding and knowledge of virality on short‑form video platforms, especially TikTok.

- **Emotion is valuable but nuanced.** Emotional hooks made up only 3.2% of the dataset. While the average like rate of emotional hooks was slightly lower than that of informational hooks, they showed higher engagement on some metrics such as comment rate, hinting at an even deeper audience resonance. This suggests that emotion still holds strategic value when it comes to fostering interaction and affective response. Thus, rather than replacing information, emotion may work best when it is layered with it, a concept aligned with dual-process theories of persuasion and other existing research on emotional contagion in media.

- **Curiosity and scarcity outperform direct address.** Hooks leveraging curiosity gaps and activating an urgency response proved to be more effective than direct-address formats. This goes hand-in-hand with Cialdini's scarcity principle and Loewenstein's information gaps theory, which states that an information gap often leads to exploration. In contrast, rhetorical features such as the use of "you" or "how to" in hooks yielded weaker performance. These might have been a good strategy at the beginning of the platform, but over time, they may have been overused, losing their novelty and authenticity.

- **Category context is the strongest predictor.** Both the regression tree and SHAP analysis identified the main category variable as the most important driver of engagement. This supports H3 and confirms that audiences interact with content differently across varied niches. For example, entertainment and music posts performed better with longer, storytelling-style hooks, while news and education preferred concise hooks and brevity. Such category-specific optimization aligns with media schema theory, where audiences develop expectations based on genre conventions.

- **Hook styles cluster into meaningful strategies.** Our unsupervised clustering revealed five latent hook styles, ranging from Meta/Community Humor to Fast & CTA-heavy. Interestingly, Meta/Community Humor had the highest average like rate, followed by Fast & CTA-heavy, suggesting that casual, self-aware content and rapid, urgent CTAs can outperform more polished or abstract hook styles in short-form content. The stability across seeds further supports and reinforces the idea that there's no single "viral" formula or recipe out there to use as a plug-and-play method for content creation.

### 6.2 Practical Implications

The study offers numerous actionable takeaways for content creators, marketers, strategists, platform designers, and other related professionals to optimize short-form video performance using the following pointers:

- **Use emotion strategically, not excessively.** While emotional hooks didn't outperform informational ones in like rate, they did draw more comments, suggesting emotional language still drives connection and dialogue. Creators can enhance their informational hooks with emotional framing as long as they are avoiding forced sentiment. Irrespective of the tone, authenticity matters to the audience, and while manufactured drama may increase views in a few instances, it erodes trust over time.

- **Prioritize curiosity and urgency cues.** Hooks that tease outcomes ("What happened next…") or emphasize scarcity ("Limited time…") consistently produced higher engagement across different categories. These relate to and align with established psychological and behavioral principles like information-gap theory and the scarcity effect. However, the creator must always follow through with their hook's promise and goal to avoid any clickbait flagging.

- **Match hook structure to category norms.** Regression models of the study highlighted the main category as the top predictor of engagement. Creators should aim to tailor their hook length and style according to their content category. For example:
  - Posts in the entertainment and music category would benefit from longer, playful, or humorous intros.
  - The news and education category would perform best with shorter, high-density information.

- **Rotate between proven hook styles.** Clustering analysis revealed multiple effective hook types, such as Meta/Community Humor and Fast & CTA-heavy styles. Instead of relying on a single approach, creators should experiment across a few hook styles by mixing humor, CTA, curiosity, and story-driven formats and stick to a few that work best for them. Such variety in hook style could reduce audience fatigue and broaden appeal.

- **Design smarter feedback loops for creators.** Some enhancements could be led by the platforms themselves. For instance, analytics dashboards could report which rhetorical devices or tones are driving higher engagement within a niche to encourage more experimentation amongst creators and nudge them toward strategies led by psychology and behavioral data.

### 6.3 Limitations

Some limitations must also be acknowledged in this study based on the methods and findings:

- The dataset used in the study focuses on established brand-specific accounts on TikTok only, overlooking patterns of the majority of content-creator-specific accounts.
- The assumption that the first line of text or messaging functions as the hook excludes some non-textual cues such as visuals or audio, which are often equally, if not more, crucial for success on platforms like TikTok.
- Classifying emotions using the NRC lexicon, while popular and scalable, may still introduce vulnerabilities around nuanced slang or mixed-emotional expressions.
- The binary emotional/informational split attempts to simplify and bundle up a more complex spectrum in only two branches.
- External variables of the media, such as any algorithmic boosts, trending sounds, collaboration fame, or influencer partnerships preference, are all elements that are difficult to account for, making the results correlational rather than causal.
- The absence of demographic data for creators and audiences in the dataset limits the exploration around how audience identity and creative context shape engagement outcomes.

### 6.4 Future Research Opportunities

This study opens multiple avenues for further research. Cross-platform research comparing TikTok with other short-form content platforms, such as Instagram Reels or YouTube Shorts, could uncover universal and platform-specific insights around hook strategies. Another possibility is studying hook styles over time through a longitudinal lens to understand the impact on them in response to algorithmic changes and shifts in audience preferences. A/B testing different hooks within creator audiences could help establish and strengthen the causal effects of specific rhetorical choices. Also, supplementing the study by incorporating some demographic data in the mix could reveal unique engagement pattern variations based on gender, age, or region of the audience, making it rich from a sociocultural perspective. Finally, a multimodal approach combining hook text with audio and visuals such as music, on-screen captions, facial expressions, and more would offer a much more realistic, practical, and holistic understanding of what truly captures attention in those critical first three seconds.

---

## 7. Conclusion

In a digital-first world filled with millions of stimuli competing for attention, captivating the interest of the audience is no small task. This study set out to understand what makes those first three seconds count, using a large dataset of real TikTok content and a range of advanced computational tools to help unpack how emotional tone, rhetorical framing, and category context can influence engagement.

The findings uncover a few nuanced insights and patterns. Emotional hooks, while relatively uncommon and rare amongst brands on TikTok, tended to perform slightly better than purely informational content in some measures. Rhetorical devices and strategies led by the sense of curiosity or urgency saw better results than simple, straightforward commands or direct addresses. Lastly, the "ideal" hook length for posts varied based on category, meaning what works for entertainment may, and will most likely, fall flat in education, and vice versa.

It is more crucial to stress the significance of context than to chase and focus on a single formula or recipe for virality. What is being said, how it is being said, and in what thematic context are all important in influencing the audience's response. Thus, marketers, creators, strategists, and anyone else on the path of producing content on short-form content platforms, especially TikTok, should understand that success is more about truly knowing your niche, your audience, and their motivations/triggers to nudge and influence them than it is about following the ever-changing trends.

Data-informed storytelling will continue to be essential as short-form platforms develop. Content creators may more effectively traverse the congested attention economy and establish meaningful connections with their consumers by combining emotion and knowledge, matching form to category, and experimenting with a variety of hook approaches.

---

## References

Abbas, M. J., Khalil, L. S., Haikal, A., Dash, M. E., Dongmo, G., & Okoroha, K. R. (2021). Eliciting emotion and action increases social media engagement: An analysis of influential orthopaedic surgeons. *Arthroscopy, Sports Medicine and Rehabilitation, 3*(5), e1301–e1308. https://doi.org/10.1016/j.asmr.2021.05.011

Ayad, S. (2024). *Green fame on TikTok: Analyzing digital persuasion appeals on climate-change discourse among the public and youth* (Master's thesis, The American University in Cairo). AUC Knowledge Fountain. https://fount.aucegypt.edu/etds/2271

Berger, J., & Milkman, K. L. (2012). What makes online content viral? *Journal of Marketing Research, 49*(2), 192–205. https://doi.org/10.1509/jmr.10.0353

Biggers, D. R., Hendry, D. J., & Huber, G. A. (2023). Messages designed to increase perceived electoral closeness increase turnout. *American Politics Research, 52*(1), 11–22. https://doi.org/10.1177/1532673X231206139

Biraglia, A., Usrey, B., & Ulqinaku, A. (2021). The downside of scarcity: Scarcity appeals can trigger consumer anger and brand switching. *Psychology & Marketing, 38*(8), 1314–1322. https://doi.org/10.1002/mar.21489

Cialdini, R. B. (2009). *Influence: Science and practice* (5th ed.). Allyn & Bacon.

Guadagno, R. E., Ewell, P. J., & Cialdini, R. B. (2015). Influence. In C. L. Cooper (Ed.), *Wiley Encyclopedia of Management* (Organizational Behavior, Vol. 11, pp. 1–3). John Wiley & Sons. https://doi.org/10.1002/9781118785317.weom110058

Guardian News and Media. (2022, October 24). How TikTok's algorithm made it a success: 'It pushes the boundaries.' *The Guardian*. https://www.theguardian.com/technology/2022/oct/23/tiktok-rise-algorithm-popularity

Jung, J., Yoon, S.-H., Kengesbay, D., & Lee, S. K. (2025). Qualitative Comparison between TikTok and YouTube. *International Journal of Contents, 21*(1), 23-36. https://doi.org/10.5392/IJoC.2025.21.1.023

Kidd, C., & Hayden, B. Y. (2015). The Psychology and Neuroscience of Curiosity. *Neuron, 88*(3), 449–460. https://doi.org/10.1016/j.neuron.2015.09.010

Kotamarthi, P. (2020, September 1). *The science behind curiosity.* The Decision Lab. Retrieved August 6, 2025, from https://thedecisionlab.com/insights/society/the-science-behind-curiosity

Loewenstein, G. (1994). The psychology of curiosity: A review and reinterpretation. *Psychological Bulletin, 116*(1), 75–98. https://doi.org/10.1037/0033-2909.116.1.75

Matias, J. N., & Le Quéré, M. A. (2023). *When curiosity gaps backfire: Effects of headline concreteness on information selection decisions.* OSF Preprints. https://doi.org/10.17605/OSF.IO/TSQFX

Mohammad, S. M., & Turney, P. D. (2012). Crowdsourcing a word‑emotion association lexicon. *Computational Intelligence, 29*(3), 436–465. https://doi.org/10.1111/j.1467-8640.2012.00460.x

Montag, C., Yang, H., & Elhai, J. D. (2021). On the psychology of TikTok use: A first glimpse from empirical findings. *Frontiers in Public Health, 9*, 641673. https://doi.org/10.3389/fpubh.2021.641673

Mukherjee, P., Dutta, S., & De Bruyn, A. (2022). Did clickbait crack the code on virality? *Journal of the Academy of Marketing Science, 50*(3), 482–502. https://doi.org/10.1007/s11747-021-00830-x

Petty, R. E., & Cacioppo, J. T. (1986). *Communication and persuasion: Central and peripheral routes to attitude change.* Springer. https://doi.org/10.1007/978-1-4612-4964-1

Saquete, E., Martínez-Barco, P., Zubcoff, J., Gutiérrez Vázquez, Y., & Fernández, J. (2022). Why are some social-media contents more popular than others? Opinion and association rule mining applied to virality patterns discovery. *Expert Systems with Applications, 197*, 116676. https://doi.org/10.1016/j.eswa.2022.116676

Stanford University. (2020, March 10). *Our brains are powerful – but secretive – forecasters of video virality* (Taylor Kubota) [Press release]. Retrieved from ScienceDaily: https://www.sciencedaily.com/releases/2020/03/200309152056.htm

Social Growth Engineers. (n.d.). *Hooks dataset* [Dataset]. Social Growth Engineers. Retrieved July 9, 2025, from https://www.socialgrowthengineers.com/resources/hooks

Tellis, G. J., MacInnis, D. J., Tirunillai, S., & Zhang, Y. (2019). What drives virality (sharing) of online digital content? The critical role of information, emotion, and brand prominence. *Journal of Marketing, 83*(4), 1–20. https://doi.org/10.1177/0022242919841034

TikTok Marketing Science. (2021). *SMB creative playbook: Global community and self-expression study.* TikTok. https://ads.tiktok.com/business/library/Global_SMB_Creative_Playbook.pdf

Tong, L. C., Acikalin, M. Y., Genevsky, A., Shiv, B., & Knutson, B. (2020). Brain activity forecasts video engagement in an internet attention market. *Proceedings of the National Academy of Sciences, 117*(12), 6936–6941. https://doi.org/10.1073/pnas.1905178117

Varga, S. (2024, July 10). *TikTok vs. Reels vs. Shorts: Key differences between short-form video platforms.* Socialinsider. https://www.socialinsider.io/blog/tiktok-vs-reels-vs-shorts

Woods, B. (2023, September 13). *Cannibalisation is inevitable for YouTube as the attention economy bites.* MIDiA Research. https://www.midiaresearch.com/blog/cannibalisation-is-inevitable-for-youtube-as-the-attention-economy-bites