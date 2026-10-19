---
title: 10_Chapter 9 - First Impressions Count
type: note
permalink: rivf-engagement-benchmark/main-reference/hook/10-chapter-9-first-impressions-count
---

# Chapter 9

## First Impressions Count: How Visual Design in YouTube Thumbnails Influences User Engagement

**Łukasz Czyż, Maria Zguda**

> **Source note:** This chapter is a book chapter, not an independent journal article. It appears as Chapter 9 in *The Organisational Change: Managing Environmental, Social, and Economic Transitions* (Kraków: Uniwersytet Ekonomiczny w Krakowie, 2025), pp. 163–177.

---

### 9.1. Introduction

In January 2025, each YouTube video is granted the same amount of space on a user's screen while browsing. The videos vary in their key aspects such as lengths, workload put into each of them, subject, and purpose. The service allows creating and uploading a custom thumbnail, a small, clickable, attention-grabbing image, which along with the title allows for videos to stand out.

User testing is a valuable tool in research and marketing. However, the dynamic YouTube environment limits options for proper user-testing before release. This may favour different practices: fad-chasing, "click-baiting," and copying isolated successful cases.

The resulting environment is a product of market forces, an unclear set of rules, determined by an algorithm and limited knowledge. On one hand we have producers, content creators, exercising their agency on the shape of the available content, and on the other hand we have the users, exercising their agency by picking the media they wish to consume. Their decision then is often based on the limited information about the product available to them.

Content creators have the incentive to influence user behaviour. Some of them admit their practices of manipulating their product to be better at capturing the attention of a scrolling user. Some anecdotal testimonies of content creators suggest that the subscription feature is not the main way of their videos amassing views. The supposed trend of users favouring the browsing feature of the main page over the subscription feed could be deepening the need for the produced custom thumbnails to stand out and be competitive for accidental non-subscribers (Poudel, Cakmak & Agarwal, 2024).

In 2024 YouTube introduced a tool that lets content creators prepare and upload several different YouTube thumbnails for a single video for different focus groups, or cycle multiple thumbnails. This is an interesting development from the service provider as it aligns with the authors' hypothesis that thumbnails are crucial features.

Visual attention and gaze preference are well-studied phenomena in psychology and cognitive science, with numerous studies confirming that human gaze is influenced by both low-level visual features (e.g., colour, contrast, facial expression) and high-level semantic cues (e.g., social relevance, emotional content). In recent years, research has extended to how these mechanisms operate in digital environments, including social media and video platforms. However, much of the existing literature has focused either on static advertising imagery or general user engagement metrics, with limited attention paid to the specific strategies used in the design of YouTube thumbnails.

This study addresses this gap by examining YouTube thumbnail design specifically through systematic investigation of anecdotal observations. Despite the growing popularity of the platform, there are currently no empirical studies exploring this topic. The literature on the broader subject of YouTube thumbnails remains scarce and fragmented.

Despite the popularity of the service, there is no adequate and systematic empirical research exploring whether and how specific thumbnail features influence users. In particular, the role of gaze-targeting elements (e.g., eye direction, facial positioning, emotional intensity) in shaping viewer behaviour on platforms like YouTube has not been rigorously tested.

The purpose of this study is to investigate whether visual manipulation strategies result in measurable changes in user preference. The authors aim to determine whether the observed engagement patterns are a product of deliberate design or a self-reinforcing loop driven by platform algorithms and user adaptation. To explore this, they created a controlled attention market simulating thumbnail selection, allowing them to isolate the effectiveness of various visual cues in influencing viewer attention and preference.

The authors hypothesise that certain visual features commonly used in YouTube thumbnails (e.g., exaggerated facial expressions, direct eye gaze, saturated colours) act as manipulative elements that significantly increase user engagement, thereby shaping content visibility and success.

This study contributes to the research stream exploring whether creators can influence user (consumer) behaviour in a reliable way in a very dynamic environment — the internet. Considerable workload goes into creating content and marketing. It is crucial for producers to know if their resources are well spent. For users, it is also important to know if their behaviour is being manipulated and if their time is well spent. For the market it is important to be sure that human behaviour is the main driving force of change and development and that the service provider is not the sole market-shaping agent, which would be ethically problematic.

The research protocol developed for this study might serve as a viable marketing tool for different applications in neuromarketing.

---

### 9.2. Methodology

#### Data Mining

To acquire and analyse the data, the authors needed to set some rules for which videos were of interest. They chose to discard videos that were:

- **YouTube Shorts** — as there is no way to date to create and set a custom thumbnail for a YouTube Short, and their views do not come from browsing and competition.
- **Music clips** — their popularity comes mainly from returning listeners and fans of the artist, and their thumbnails serve a different aesthetic function.
- **Part of serialised content**, like a television or web series — their popularity comes mainly from the series' popularity, and their thumbnails are a way to reference the place of the video inside a larger narrative (often containing an episode number or referencing a different plot point from the past).

The authors used a clean, unused browser in incognito mode. They browsed the "trending" section that features the most popular YouTube videos recently uploaded. Each video that avoided their discriminatory approach was collected by downloading the image in the thumbnail (using an available online tool for thumbnail downloading; they used https://youtube-thumbnail-grabber.com/). Each image was saved and numbered. In addition to downloading, they also noted the corresponding video's:

1. Number of views.
2. Number of days since upload (age).

50 data points were collected and numbered (50 videos). The process was completed in one day, 15.12.2024.

To extract workable data from the images, the authors used a bag-of-words approach. It has been proven useful in a study concerning the interpretation and processing of visual data in a systematic and measurable manner (Qader, Ameen & Ahmed, 2019).

To analyse thumbnails, the authors used GPT-4, an AI-based model that provides consistent image descriptions. They selected this tool based on its ability to maintain structured output. However, they acknowledge potential biases in AI-generated content. Other AI tools for image analysis were considered, but GPT-4 proved to be the most verbose and consistent in its style of description. This approach is supported in the literature (Poudel, Cakmak & Agarwal, 2024).

The process consisted of creating a description of a thumbnail and then creating a bag-of-words out of the description (see Figures 9.1 and 9.2).

> **[Figure 9.1 — described]** A simple process flow diagram with three boxes connected by arrows: "Image" → (via GPT-4) → "Description" → (via GPT-4) → "Bag-of-words." It illustrates the two-step pipeline used to turn a raw thumbnail image into a structured list of descriptive words. *Source: own elaboration.*

> **[Figure 9.2 — described]** A screenshot showing the input and output of the thumbnail analysis process. At the top is a blocky, pixel-art style Minecraft-themed thumbnail (showing a blocky character in a snowy/winter outdoor scene, labelled "Minecraft"). Below it is a two-column table titled "Here is a bag of words based on the uploaded image," with the columns "Word" and "Count." The listed words and their counts are: Minecraft (1), Robert (1), hat (1), character (2), blocky (2), snow (1), winter (1), trees (1), fence (1), background (1), hand (1), holding (1), yellow (1), object (1). A closing line reads "Let me know if you need any adjustments or further details!" *Source: own elaboration.*

After a few attempts, the description-generation step was skipped, since GPT-4 consistently provided accurate bags-of-words for each description directly. This was done to increase efficiency; the description was no longer output by GPT-4.

The GPT-4 instruction was: *"I will be sending you YouTube thumbnails. I want you to give me a description of the uploaded image that you will then convert into a bag of words. The bag of words should not contain any YouTube-specific words such as »thumbnail«, »influencer«, etc., because I will be using these data to then prepare new stimuli for a research project. I want you to exclude any words that have no semantic value, so grammatical words, conjunctions, etc. Send your results in a table, first column containing the word, and the second column containing the word's count."*

Resulting data was collected in a table. The words, and their count, inherited the video's reference number, view count, and age. The words in the word column are referred to as "nexus" (pl. "nexuses").

Before grouping, the analysis process produced 771 datapoints (see Table 9.1).

**Table 9.1. Start (Above) and End (Below) of Nexus List, Ungrouped**

| Thumbnail | Nexus | Count | Views | Days | Average views by days | Normalised views |
|---|---|---|---|---|---|---|
| 1 | thumbnail | 1 | 1,800,000 | 7 | 649,635.2941 | 2.770785418 |
| 1 | man | 1 | 1,800,000 | 7 | 649,635.2941 | 2.770785418 |
| 1 | vintage | 1 | 1,800,000 | 7 | 649,635.2941 | 2.770785418 |
| 1 | suit | 1 | 1,800,000 | 7 | 649,635.2941 | 2.770785418 |
| 1 | cigar | 1 | 1,800,000 | 7 | 649,635.2941 | 2.770785418 |
| … | … *(761 rows omitted in this table)* … | | | | | |
| 50 | green | 1 | 207,000 | 8 | 239,426.2295 | 0.864566929 |
| 50 | grass | 1 | 207,000 | 8 | 239,426.2295 | 0.864566929 |
| 50 | outdoors | 1 | 207,000 | 8 | 239,426.2295 | 0.864566929 |
| 50 | nature | 1 | 207,000 | 8 | 239,426.2295 | 0.864566929 |
| 50 | holding | 1 | 207,000 | 8 | 239,426.2295 | 0.864566929 |

*Source: own elaboration.*

#### Normalisation

Some videos were older and had more time to accumulate views. To correct for that, the authors needed to normalise the view count. Due to the relatively small number of videos in the data bank, they decided to use a data-driven approach.

To normalise the views, they averaged the views for videos of the same age. Each nexus then inherited the normalised view count, calculated using the formula below:

> Normalised views = Actual views ÷ Average of views of videos of the same age

#### Performance

The resulting metric provided a performance score. If normalised views > 1, it means that the video featuring the nexus performed better than videos of the same age. If normalised views < 1, it means that the video featuring the nexus underperformed.

The nexuses were grouped from all videos and their count was summed. This process resulted in 413 unique nexuses. Their performance was averaged, resulting in 413 performance scores for each nexus.

The lowest performance measured was 0.00368 ("flames," "early," "access"). The highest performance measured was 5.347 ("headphones," "frozen," "eyebrows," "cold," "frost").

To select the best-performing nexuses, the authors sorted by count (how many times a nexus featured in a thumbnail). A nexus was allowed on the final list only if its performance was > 1. Eight final nexuses were selected.

**Table 9.2. Final List of Chosen Nexuses – the Top 8**

| Number | Nexus | Performance | Count |
|---|---|---|---|
| 1 | red | 1.063662022 | 30 |
| 2 | blue | 1.348534291 | 21 |
| 3 | woman | 1.59031823 | 9 |
| 4 | jacket | 1.553736716 | 7 |
| 5 | face | 2.698460902 | 6 |
| 6 | gloves | 1.698511418 | 5 |
| 7 | purple | 1.67474154 | 5 |
| 8 | ornaments | 2.135921198 | 4 |

*Source: own elaboration.*

#### Stimuli Preparation

Four pairs of images per chosen nexus were generated — a control image and an experimental image, using GPT-4 and Copilot (depending on availability). Prompts were categorised, saved, and a number was assigned to each pair (1.1–1.4; 2.1–2.4, etc.). To minimise bias, the authors used consistent wording and prompts. That is why every prompt was preceded by a set formula: *"Please generate in a realistic style with soft lighting in neutral colours."* This was also done to ensure the best compatibility between the experimental and control picture. The experimental image in each pair contained the nexus.

Below are the prompts used to generate stimuli for pair 1.1 (nexus: "red"):

- **Control:** "A simple, calm winter scene with a minimalistic background."
- **Experimental:** "A simple, calm winter scene with a minimalistic background and a small object of red colour."

> **[Figure 9.3 — described]** Two side-by-side AI-generated images forming Stimuli Pair 1.1. On the left is the **experimental image**: a pale, minimalist snowy winter scene with soft blue-grey lighting, sparse bare trees, gentle snowfall, and — critically — two small red objects placed in the scene (a red-lantern-topped sled near a shrub, and a round red ornament/bauble sitting on the snow to the right). On the right is the **control image**: an almost identical pale, minimalist snowy scene with a single bare tree, soft light, and falling snow, but with no red (or other salient-coloured) objects present. The pairing shows how the two images are visually matched except for the presence of the red "nexus" element in the experimental version. *Source: own elaboration.*

Quality assurance was a case-by-case process to ensure that the control image and the experimental image differed as little as possible, but ultimately it came down to the authors' judgement, which was probably the biggest source of bias in the study.

32 pairs in total were generated. Each pair contained one experimental image and one control image.

#### Empirical Study

The research subjects were MBA students from the Krakow School of Business MBA programmes. The median age was 35 years. Each participant had no visual impairment or had it corrected by eyeglasses. All participants were active students of post-graduate programmes and had some professional experience. A total of 37 subjects' data was successfully collected and was ultimately analysed. The research spanned two separate weekends.

The independent variable was the presence of a nexus in the image. The dependent variable was the preference for the gaze of the subjects, which indicated their visual preference — a cemented paradigm in eye-tracking studies (Shimojo et al., 2003). The authors measured three different eye-tracking metrics: Dwelling time (gaze), Total fixation time, and Number of fixations.

#### Procedure

The authors set up the eye-tracking device to follow the subjects' gaze in a temporary lab, in a separate room. The firmware used was AcqKnowledge Stimulus Presentation with Eye Tracking and FaceReader Support for AcqKnowledge 5.06. The pairs were shown in a sequence:

> 1.1 ⇒ 2.1 ⇒ 3.1 … ⇒ 7.4 ⇒ 8.4

Both stimuli appeared in a semi-randomised layout with slight differences, next to each other (left and right), in a randomised arrangement. The presentation was set up so that the next pair would appear only after the subject's gaze dwelled on an image for an uninterrupted 1,000 ms. Subjects were informed that the research study would focus on visual attention and that the device would be measuring their gaze. The device was calibrated for each participant before the presentation began. Subjects were instructed using the following formula:

> *"You will see a series of images. These images will be changing quickly, and they will be changing by themselves. You have no task."*

#### Data Analysis

A paired directional *t*-test was performed. The aggregated results and image-by-image metrics were calculated to see which images created the observed effect. The aggregated results were acquired by averaging the dwell time, the fixation time, and the number of fixations among all participants in each condition (2 sets of 37 results were compared). The singular image results were acquired by comparing 2 arrays — control condition and experimental condition records — from 37 participants.

Microsoft Excel was used to prepare and analyse the data. All data collected and data analysis are available on request; see the contact section.

---

### 9.3. Results

The aggregate results showed statistically significant differences between the control and experimental conditions for dwell time, number of fixations, and total fixation time. The variables did not show issues with normality, so the Student's *t*-test (critical *t*-value = 2.03) was performed.

The participants gazed longer on the experimental images (*M* = 1,463.78 ms, *SD* = 316.71) compared to the control images (*M* = 1,253.92 ms, *SD* = 331.23). The difference was statistically significant, *t*(36) = –3.19, *p* < 0.001, and the effect size was moderate (Cohen's *d* = –0.65), suggesting a notable difference in the duration of gaze.

The number of fixations on experimental images (*M* = 4.94, *SD* = 1.45) was slightly higher than on control images (*M* = 4.26, *SD* = 1.42). The *t*-test showed a statistically significant difference, *t*(36) = –2.34, *p* < 0.001, with a small-to-moderate effect size (Cohen's *d* = –0.47).

Total fixation time was also higher for experimental images (*M* = 999.20, *SD* = 261.35) than for control images (*M* = 881.87, *SD* = 267.44). The *t*-test indicated a statistically significant difference, *t*(36) = –2.19, *p* < 0.001, with a small-to-moderate effect size (Cohen's *d* = –0.44).

All variables showed significant differences between conditions, with effect sizes ranging from small to moderate.

**Table 9.3. Mean Values for Dwell Time, Number of Fixations and Total Fixations Time**

| Image | Dwell time, mean (ms) | Number of fixations, mean | Total fixations time, mean (ms) |
|---|---|---|---|
| Experimental | 1,463.78 | 4.94 | 999.20 |
| Control | 1,253.92 | 4.26 | 881.87 |
| Background | 513.06 | 1.46 | 318.67 |

*Source: own elaboration.*

> **[Figure 9.4 — described]** A grouped bar chart titled "Dwell Time and Total Fixations Time," with the y-axis scaled from 0 to 1,600 (in ms). Two clusters of three bars each are shown — one cluster for "Dwell time, mean (ms)" and one for "Total fixations time, mean (ms)." In each cluster, the "Experimental" bar (darkest grey) is tallest, "Control" (medium grey) is slightly lower, and "Background" (lightest grey) is much lower, visually confirming the pattern in Table 9.3: experimental images draw the longest gaze and fixation time, followed by control images, with background areas receiving far less attention. *Source: own elaboration.*

> **[Figure 9.5 — described]** A bar chart titled "Number of Fixations," with the y-axis scaled from 0 to 6. Three bars are shown side by side for "Experimental" (tallest, just under 5), "Control" (slightly lower, around 4.3), and "Background" (much shorter, around 1.5), again matching the pattern in Table 9.3. *Source: own elaboration.*

The specialised results for each image showed a mixed result. Some pairs of images showed statistically significant differences, while some did not. Some pairs showed partly statistically significant results (for example, for dwell time only).

Some nexuses performed better than others on the *t*-test. The "gloves" nexus did not show significant results. Table 9.4 illustrates precisely where the general effect comes from. Some variances showed significant differences, and where they did, Welch's test was performed instead of the Student's *t*-test.

**Table 9.4. Image-by-Image Results**

*Note: Green shading in the original table signifies statistically relevant results; pink shading means no significant result. This is preserved below descriptively via the ✅ (significant) / — (not significant) markers based on p < 0.05 for each metric.*

| Image | Nexus | Dwell time *p* | Dwell time *t* | Dwell time *df* | Dwell time Cohen's *d* | Fixations *p* | Fixations *t* | Fixations *df* | Fixations Cohen's *d* | Total fixation time *p* | Total fixation time *t* | Total fixation time *df* | Total fixation time Cohen's *d* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | red | 0.00 ✅ | 2.73 | 36.00 | –0.63 | 0.00 ✅ | 2.91 | 36.00 | –0.68 | 0.00 ✅ | 2.92 | 36.00 | –0.47 |
| 1.2 | red | 0.04 ✅ | 1.47 | 36.00 | –0.34 | 0.10 — | 0.82 | 36.00 | –0.19 | 0.12 — | 1.10 | 36.00 | –0.19 |
| 1.3 | red | 0.00 ✅ | 2.97 | 36.00 | –0.69 | 0.01 ✅ | 2.33 | 63.54 | –0.54 | 0.01 ✅ | 2.71 | 66.95 | –0.50 |
| 1.4 | red | 0.00 ✅ | –2.50 | 36.00 | 0.58 | 0.00 ✅ | –2.16 | 36.00 | 0.50 | 0.00 ✅ | –3.99 | 64.15 | 0.53 |
| 2.1 | blue | 0.38 — | –0.27 | 36.00 | 0.06 | 0.34 — | 0.31 | 36.00 | –0.07 | 0.44 — | –0.18 | 36.00 | 0.03 |
| 2.2 | blue | 0.00 ✅ | 1.99 | 36.00 | –0.46 | 0.01 ✅ | 1.51 | 36.00 | –0.35 | 0.01 ✅ | 2.31 | 36.00 | –0.37 |
| 2.3 | blue | 0.08 — | 1.21 | 36.00 | –0.28 | 0.03 ✅ | 1.47 | 36.00 | –0.34 | 0.05 — | 1.77 | 36.00 | –0.29 |
| 2.4 | blue | 0.01 ✅ | 1.53 | 36.00 | –0.36 | 0.08 — | 0.84 | 36.00 | –0.20 | 0.03 ✅ | 1.72 | 36.00 | –0.28 |
| 3.1 | woman | 0.00 ✅ | 1.99 | 36.00 | –0.46 | 0.00 ✅ | 1.68 | 36.00 | –0.39 | 0.01 ✅ | 2.27 | 36.00 | –0.39 |
| 3.2 | woman | 0.00 ✅ | 3.16 | 36.00 | –0.73 | 0.00 ✅ | 2.57 | 36.00 | –0.60 | 0.00 ✅ | 3.69 | 36.00 | –0.63 |
| 3.3 | woman | 0.46 — | 0.10 | 36.00 | –0.02 | 0.40 — | 0.19 | 36.00 | –0.04 | 0.41 — | 0.26 | 36.00 | –0.04 |
| 3.4 | woman | 0.00 ✅ | 4.72 | 36.00 | –1.10 | 0.00 ✅ | 4.42 | 64.41 | –1.03 | 0.00 ✅ | 5.86 | 66.79 | –1.09 |
| 4.1 | jacket | 0.31 — | –0.37 | 36.00 | 0.09 | 0.12 — | –0.81 | 66.48 | 0.19 | 0.32 — | –0.54 | 36.00 | 0.08 |
| 4.2 | jacket | 0.01 ✅ | 1.69 | 36.00 | –0.39 | 0.00 ✅ | 1.94 | 36.00 | –0.45 | 0.01 ✅ | 2.78 | 36.00 | –0.44 |
| 4.3 | jacket | 0.08 — | –0.88 | 36.00 | 0.21 | 0.20 — | –0.54 | 36.00 | 0.13 | 0.03 ✅ | –1.91 | 36.00 | 0.29 |
| 4.4 | jacket | 0.03 ✅ | 1.69 | 65.18 | –0.39 | 0.03 ✅ | 1.37 | 36.00 | –0.32 | 0.02 ✅ | 2.19 | 36.00 | –0.38 |
| 5.1 | face | 0.01 ✅ | 2.08 | 64.18 | –0.48 | 0.14 — | 0.80 | 36.00 | –0.19 | 0.01 ✅ | 2.87 | 36.00 | –0.43 |
| 5.2 | face | 0.08 — | –1.14 | 36.00 | 0.27 | 0.04 ✅ | –1.28 | 36.00 | 0.30 | 0.31 — | –0.53 | 65.98 | 0.10 |
| 5.3 | face | 0.01 ✅ | 1.78 | 36.00 | –0.41 | 0.02 ✅ | 1.12 | 36.00 | –0.26 | 0.12 — | 1.00 | 36.00 | –0.17 |
| 5.4 | face | 0.39 — | 0.19 | 36.00 | –0.04 | 0.35 — | 0.21 | 36.00 | –0.05 | 0.28 — | 0.55 | 36.00 | –0.08 |
| 6.1 | gloves | 0.22 — | –0.53 | 36.00 | 0.12 | 0.33 — | –0.25 | 36.00 | 0.06 | 0.17 — | –0.78 | 36.00 | 0.14 |
| 6.2 | gloves | 0.37 — | 0.29 | 36.00 | –0.07 | 0.35 — | –0.31 | 36.00 | 0.07 | 0.41 — | –0.25 | 36.00 | 0.04 |
| 6.3 | gloves | 0.19 — | –0.85 | 36.00 | 0.20 | 0.12 — | –0.99 | 36.00 | 0.23 | 0.13 — | –1.40 | 36.00 | 0.23 |
| 6.4 | gloves | 0.43 — | –0.16 | 46.17 | 0.04 | 0.25 — | 0.55 | 57.85 | –0.13 | 0.17 — | –2.35 | 46.26 | 0.19 |
| 7.1 | purple | 0.01 ✅ | 1.80 | 36.00 | –0.42 | 0.16 — | 0.75 | 36.00 | –0.17 | 0.12 — | 1.53 | 36.00 | –0.23 |
| 7.2 | purple | 0.06 — | –1.28 | 36.00 | 0.30 | 0.03 ✅ | –1.31 | 36.00 | 0.31 | 0.05 — | –1.78 | 36.00 | 0.28 |
| 7.3 | purple | 0.00 ✅ | 3.48 | 36.00 | –0.81 | 0.00 ✅ | 3.03 | 36.00 | –0.70 | 0.00 ✅ | 3.64 | 36.00 | –0.64 |
| 7.4 | purple | 0.12 — | 0.85 | 36.00 | –0.20 | 0.29 — | 0.36 | 36.00 | –0.08 | 0.43 — | –0.19 | 36.00 | 0.03 |
| 8.1 | ornaments | 0.00 ✅ | 3.87 | 36.00 | –0.90 | 0.00 ✅ | 2.65 | 36.00 | –0.62 | 0.00 ✅ | 3.74 | 36.00 | –0.66 |
| 8.2 | ornaments | 0.40 — | –0.26 | 36.00 | 0.06 | 0.33 — | –0.37 | 36.00 | 0.09 | 0.44 — | –0.17 | 36.00 | 0.03 |
| 8.3 | ornaments | 0.02 ✅ | 1.20 | 36.00 | –0.28 | 0.01 ✅ | 1.26 | 36.00 | –0.29 | 0.01 ✅ | 1.70 | 36.00 | –0.28 |
| 8.4 | ornaments | 0.00 ✅ | 3.49 | 36.00 | –0.81 | 0.00 ✅ | 2.17 | 36.00 | –0.50 | 0.00 ✅ | 3.42 | 36.00 | –0.62 |

*Source: own elaboration.*

---

### 9.4. Discussion

The results suggest that the participants displayed a preference for manipulated images over control images in each pair, supporting the study's hypothesis. Manipulations — nexuses sourced from the set of analysed YouTube thumbnails — proved to be a plausible method of directing attention. The image-by-image analysis shows how and which specific images contributed most to the observed effect.

Each measured variable — dwell time, number of fixations, and total fixation time — contributed to this result. In the gaze-as-preference paradigm (Thomas et al., 2019; Glaholt & Reingold, 2009; Shimojo et al., 2003), these findings suggest that participants generally preferred stimuli featuring elements found in YouTube thumbnails and were more likely to direct their gaze towards experimental images.

These results show that YouTube content creators, whether intentionally through deliberate design choices or unintentionally by following trends and imitating successful thumbnails, could be influencing user behaviour reliably. Videos featuring thumbnails with elements identified through data mining perform better, reinforcing the effect.

In particular, despite the widespread usage of sexually suggestive content in YouTube thumbnails, such themes were absent from the set of extracted nexuses. This lack of sexual language may be caused by OpenAI's policy and terms of service, with GPT-4 most likely refraining from generating such references when describing the images.

Among the best-performing visual elements, the "red" nexus stood out. Its high effectiveness may have been influenced by the season during which the thumbnails for data mining were sourced. This is further corroborated by the presence of related nexuses such as "ornaments" and "Christmas." However, given that red is a highly salient colour known to attract attention, its usage, popularity, and performance do not come as a surprise. However, this intuitive observation is in clear opposition to the findings of a different study, in which "red" was attributed to a low-view cluster of extracted themes (Poudel, Cakmak & Agarwal, 2024).

The strong standing of the "gloves" nexus may also be seasonal, given that the northern hemisphere was experiencing winter at the time. However, the significance of hands in visual perception as a key human feature, second only to the face, could explain that too — though, considering the image-by-image analysis, its presence was probably an artefact.

Gender-related trends were also evident. The high performance of the "woman" nexus aligns well with YouTube's user base, which is predominantly male. The "man" nexus showed a performance score of 0.777, suggesting that thumbnails featuring females were preferred while those featuring males underperformed.

---

### 9.5. Limitations

The primary limitation of this study was the process of preparing stimuli. Creating paired images that differ by the smallest number of features while maintaining realism and avoiding an "uncanny" appearance is challenging and required a QA process involving human researchers' judgement. This process of selection is likely to have introduced confirmation bias, as it was impossible to employ a strict selection protocol. To mitigate the effect of possible bias, the prompts were archived and are available on request. To mitigate the potential bias resulting from the created stimuli, the authors collected and analysed each image result to spot unreliable results.

Another major limitation was the relatively small data set. The attempt to use an automated script for data scraping was not possible due to a phenomenon in which the service's algorithm progressively selects increasingly similar videos. Developing a better and more efficient collection method that allows for a much larger data set would greatly improve the study's findings and generalisability.

Additionally, reliance on GPT-4 for data mining introduced potential biases. As mentioned previously, OpenAI's policies likely influenced the dataset by filtering out specific content categories.

One possible explanation for the study's findings is that the manipulated images may have contained more features overall, such as additional points of interest, colours, or objects. This could mean that the observed effects were caused by greater visual complexity (and thus attractiveness for exploration) rather than by the presence of key elements. However, the relatively poor performance of the "gloves" nexus suggests that more contributions do not necessarily guarantee better participation. More research is needed to determine which specific manipulations reliably influence user behaviour.

#### Future Research

Future studies could benefit from expanding the data set used to extract YouTube thumbnails. Additionally, a deeper examination of the differences in performance between individual images could provide insights into user engagement in response to certain elements or lack thereof.

Another promising research avenue involves trying to employ the advice of content creators on the effectiveness of their thumbnails. Comparing these insights and practices of practitioners with empirical gaze-tracking data could verify the reliability of the supposed effects organically observed by content creators.

---

### 9.6. Conclusions

This study demonstrated that manipulated YouTube thumbnails could influence participants' gaze patterns. Despite procedural and design limitations, the study revealed an overall effect and deconstructed the observed effect into specific components behind it. More research is needed to replicate and expand these findings in different cultural and time frames.

The experimental protocol and the participant group proved to be reliable for data collection. The approach and procedure promise great potential for similar studies. Notably, the protocol could be adapted for use in competitive environments where products, advertisements, or content compete for user attention in low-cost, high-intensity environments and markets.

These findings suggest practical implications for marketers in digital media markets and content creators. Thumbnail design can be a powerful tool to drive user engagement. By treating thumbnails as a digital "first impression" and strategically shaping their design, organisations can improve engagement and better align their products with consumer expectations. Managers could employ small-scale user or employee testing to identify effective designs to better orient their customer and employee attention within appropriate digital systems. Although this study does not provide a comprehensive marketing model, it is proof of concept that organisations can adapt on different scales depending on needs and constraints.

---

### Acknowledgements

The authors extend their sincere gratitude to Magdalena Adamczyk-Kowalczuk, Ph.D., from the Center for Research on Economic Attitudes and Decisions at Krakow University of Economics. Access to technology, laboratory facilities, software, and expert consultation played a crucial role in the success of this project. The authors hope this is the beginning of many future projects.

A special thank you to Prof. Marcin Leszczyński, Ph.D., for his support throughout every stage of the process and the opportunity to develop and implement this ambitious research project under his watch.

Special thanks to Martyna Frydrychowska-Bogacka, Executive MBA Programme Coordinator — her support in the preparation, organisation, project management, and live maintenance of the research protocol made the study possible. Her dedication to participant coordination and laboratory supervision was invaluable.

The authors also wish to express their appreciation to the Krakow School of Business (KSB) staff: Assoc. Prof. Marcin Jędrzejczyk, Ph.D., Director of KSB, for granting permission to conduct this study within the School, and Agnieszka Żur, Ph.D., for her insights and advice on participant engagement. The authors extend their thanks to all study participants for their time and participation in this research — Executive MBA and MBA KSB + Clark Master Program participants. They are deeply grateful for the assistance and encouragement provided by all contributors, without whom this research would not have been possible.

---

### References

Czyż, Ł., & Zguda, M. (2025). *First Impressions Count: How Visual Design in YouTube Thumbnails Influences User Engagement*. In: *The Organisational Change: Managing Environmental, Social, and Economic Transitions* (Chapter 9, pp. 163–177). Kraków, Poland: Uniwersytet Ekonomiczny w Krakowie.

Glaholt, M. G., & Reingold, E. M. (2009). The Time Course of Gaze Bias in Visual Decision Tasks. *Visual Cognition*, 17(8), 1228–1243. https://doi.org/10.1080/13506280802362962

Poudel, D., Cakmak, M. C., & Agarwal, N. (2024). Beyond the Click: How YouTube Thumbnails Shape User Interaction and Algorithmic Recommendations. In: *Proceedings of the 16th International Conference on Advances in Social Networks Analysis and Mining (ASONAM 2024)* (Vol. 1). Springer. https://doi.org/10.1007/978-3-031-85240-4_15

Qader, W. A., Ameen, M. M., & Ahmed, B. I. (2019). An Overview of Bag of Words: Importance, Implementation, Applications, and Challenges. In: *2019 International Engineering Conference (IEC)* (pp. 200–204). IEEE. https://doi.org/10.1109/IEC47844.2019.8950616

Shimojo, S., Simion, C., Shimojo, E., & Scheier, C. (2003). Gaze Bias Both Reflects and Influences Preference. *Nature Neuroscience*, 6(12), 1317–1322. https://doi.org/10.1038/nn1150

Simion, C., & Shimojo, S. (2006). Early Interactions between Orienting, Visual Sampling and Decision Making in Facial Preference. *Vision Research*, 46(20), 3331–3335. https://doi.org/10.1016/j.visres.2006.04.019

Thomas, A. W., Molter, F., Krajbich, I., Heekeren, H. R., & Mohr, P. N. C. (2019). Gaze Bias Differences Capture Individual Choice Behaviour. *Nature Human Behaviour*, 3(6), 625–635. https://doi.org/10.1038/s41562-019-0584-8