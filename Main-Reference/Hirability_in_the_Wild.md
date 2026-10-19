---
title: Hirability_in_the_Wild
type: note
permalink: rivf-engagement-benchmark/main-reference/hirability-in-the-wild
---

# Hirability in the Wild: Analysis of Online Conversational Video Resumes

**Laurent Son Nguyen and Daniel Gatica-Perez**

*IEEE Transactions on Multimedia, Vol. 18, No. 7, July 2016*

---

## Abstract

Online social media is changing the personnel recruitment process. Until now, resumes were among the most widely used tools for the screening of job applicants. The advent of inexpensive sensors combined with the success of online video platforms has enabled the introduction of a new type of resume. Video resumes are short video messages where job applicants present themselves to potential employers. Online video resumes represent an opportunity to study the formation of first impressions in an employment context at a scale never attempted before, and to our knowledge they have not been studied from a behavioral standpoint. We collected a dataset of 939 conversational English-speaking video resumes from YouTube. Annotations of demographics, skills, and first impressions were collected using the Amazon Mechanical Turk crowdsourcing platform. Basic demographics were then analyzed to understand the population who uses video resumes to find a job, and results showed that applicants mainly consisted of young people looking for internship and junior positions. We developed a computational framework for the prediction of organizational first impressions, where the inference and nonverbal cue extraction steps were fully automated. Results demonstrate automatic prediction of first impressions of up to 27% of the variance explained for extraversion, and up to 20% for social and communication skills.

**Index Terms** — Hirability, nonverbal behavior, personality, recruitment social videos, social computing, video resumes, YouTube.

**Manuscript info:** Received February 14, 2015; revised August 26, 2015 and December 29, 2015; accepted March 16, 2016. Date of publication April 20, 2016; date of current version June 15, 2016. This work was supported by the UBIMPRESSED Project of the Sinergia Interdisciplinary Program of the Swiss National Science Foundation. The associate editor coordinating the review of this manuscript and approving it for publication was Dr. Jiebo Luo.

- L. S. Nguyen — Social Computing Group, Idiap Research Institute, Martigny 1920, Switzerland (e-mail: lnguyen@idiap.ch)
- D. Gatica-Perez — École Polytechnique Fédérale de Lausanne, Idiap Research Institute, Martigny CH-1920, Switzerland (e-mail: gatica@idiap.ch)

Digital Object Identifier 10.1109/TMM.2016.2557058

---

## I. Introduction

Social media is changing the landscape of personnel recruitment. Beyond the success of LinkedIn and its 300+ million users from 200 countries [41], video interviews are beginning to modify the way in which applicants get hired. Until now, resumes were among the most widely used tools for the screening of job applicants in the personnel selection process [36]. The advent of inexpensive sensors and the success of online video platforms (e.g., YouTube) has enabled the introduction of the video resume. These are short video-recorded messages where job applicants present themselves to potential employers [23]. In comparison with traditional paper resumes, video resumes offer the possibility for applicants to show their personality and communication skills by displaying behavioral information visually and aurally [23], which makes video resumes similar to other forms of online video (e.g., video blogs) in terms of setting [10]. Video resumes constitute an emerging phenomenon. Related work on video resumes is scarce and has focused on their reception by recruiters [23], [28]. To our knowledge, no study has investigated video resumes from a behavioral standpoint. Video resumes hosted on online video platforms represent a unique opportunity to study the formation of first impressions in an employment context at a scale never achieved before.

In our everyday lives, many decisions or judgments people make about others are made based on inferences arising from brief interactions. Social psychology research has shown that humans are accurate at making inferences about others, even if the information is minimal: short displays of behavior can be predictive of social constructs (e.g., personality, shyness, or competence) and outcomes (e.g., teacher ratings) [4]. In such brief excerpts of social exchanges, nonverbal behavior plays an important role [4]. Nonverbal behavior comprises everything that is transmitted by means other than words and can be perceived aurally (through tone of voice, amount of time spoken, etc.) and visually (through gaze, head gestures, facial expressions, body posture, or hand gestures). It is often the result of unconscious processes, which makes it difficult to fake [29]. Nonverbal behavior has been shown to be a channel through which we reveal our internal states [29] or our personality traits [15].

In this work, we analyze the formation of job-related first impressions in online conversational video resumes. We approach this problem from a nonverbal perspective, where feature extraction and statistical inference are fully automated. We collected a dataset of 939 conversational English-speaking video resumes from YouTube. Annotations of demographics, skills, and first impressions were collected using the Amazon Mechanical Turk (MTurk) crowdsourcing platform.¹ Basic demographics were analyzed to understand the population using video resumes to find a job. The structure of perceived job-related skills was then analyzed in a data-driven clustering experiment. To obtain a feature representation of the video resumes, we extracted nonverbal cues from the audio and visual modalities, hypothesizing that first impressions were at least partly formed based on nonverbal behavior. The linear relationships between nonverbal behavior and the organizational constructs of hirability and personality were examined in a correlation analysis. Finally, we conducted experiments to assess the amount of variance that could be explained by automatically extracted nonverbal features, and analyzed the predictive validity of feature groups. Results showed that most constructs could be inferred significantly more accurately than the baseline-average model, with up to 27% of the variance explained for extraversion, and over 20% for social and communication skills.

The contributions of this work are the following:

1. Ours is the first study examining conversational video resumes, both from the behavioral and computational perspectives. This setting, which is a new trend in social media and personnel recruitment, has not been studied in computing, and only marginally in management and psychology.
2. We have collected a dataset of YouTube videos related to personnel selection, which is over 50 times larger than existing related datasets [32], [33].
3. This study constitutes the first attempt to infer social constructs related to hirability from online videos, and we show that this task can be achieved to a certain extent.
4. We analyze the structure of social skills, and we found that job-related first impressions are mainly formed on a one-dimensional positive/negative basis, and that skills can be clustered into three main factors.
5. We designed a new instrument to assess job-related skills through the use of crowdsourcing.

**Paper structure:** Section II discusses related work. Section III presents the data-collection method for video resumes from YouTube. Section IV presents the crowdsourcing experiments designed to collect annotations of demographics, skills, and first impressions of personality and hirability. Section V analyzes the structure of perceived skills in a clustering experiment. Section VI presents the nonverbal cues extracted from the audio and visual modalities. Section VII investigates the linear relationships between nonverbal cues and personality/hirability in a correlation analysis. Section VIII presents the experiments conducted to infer personality and hirability variables using nonverbal cues as predictors. The paper concludes in Section X.

> ¹ "Amazon Mechanical Turk," [Online]. Available: https://www.mturk.com

---

## II. Related Work

Despite the emergence of video resumes and video interviewing platforms as a new medium for personnel recruitment, publications on this topic are still scarce. The first references to video resumes date from 1992, when Kelly and O'Brien [27] proposed using video resumes as a tool to support deaf college students in developing communication skills to help them secure a job position. Rolls and Strenkowski proposed, in a conceptual study, the use of video resumes as a way to "supply the potential employer with insight into the student's personality and character" [37]. Recently, a doctoral thesis by Hiemstra [23] examined the use of video resumes in the personnel selection process. The main focus of this work was to investigate the fairness and discriminatory effects of paper and video resumes, but it did not investigate the role of nonverbal behavior in the formation of first impressions. Kemp et al. [28] examined the perception of video resumes by sales recruiters. Their study identified general perceptions of video resumes among recruiters and their reactions to this format as a screening tool. To the best of our knowledge, the effect of behavior on first impressions has not been examined in video resumes.

In social media research, Biel and Gatica-Perez [10] investigated the formation of personality impressions in conversational video blogs. To this end, a dataset of 442 conversational video blogs was collected from YouTube, and personality impressions were annotated by naïve judges on Amazon Mechanical Turk. To understand the basis on which personality impressions were made, both nonverbal [10] and verbal [12] behavioral features were automatically extracted from the videos and used to infer personality impressions. The studied data was not related to job search, unlike video resumes.

Employment interviews have been studied by organizational psychologists for decades, and one of the main focuses is to understand the influence of nonverbal behavior on hirability impressions [15], [25]. The applicant's nonverbal behavior was found to have a remarkable impact: applicants who display more smiles, more eye contact, more facial expressions, and have their body oriented more towards the interviewer have been perceived as more hirable, motivated, competent, and successful than applicants who do not [25], [19]. Most psychology studies on employment interviews relied on manual annotations of nonverbal behavior, which prevents analysis at large scale.

The advent of inexpensive audio and video sensors combined with improved perceptual methods has enabled the automatic and accurate extraction of behavioral cues, allowing the development of computational methods for inference of individual and group variables such as personality, dominance, or affect [20]. We developed a computational framework for inference of hirability in employment interviews, and demonstrated that predicting hirability impressions using automatically extracted nonverbal cues in combination with machine learning methods was a promising task [33]. Naim et al. [32] extended our work by incorporating verbal content and facial expressions, as well as sixteen social traits, such as friendliness, excitement, or engagement. Related to video resumes and job interviews, Batrinca et al. [7] used a computational approach to infer Big-Five personality traits in self-presentations, where participants had to introduce themselves in front of a computer in a setting similar to video resumes or video interviews. Similarly, the same authors [6] inferred personality traits in a human-computer collaborative task in a setting similar to video resumes (i.e., a participant facing a computer screen), where subjects had to give instructions to a remote experimenter. However, due to the small size of all previous datasets (N ∈ [45, 138]), the significance and generality of the results were somewhat limited; in this work, we increase the number of subjects by at least one order of magnitude.

We believe that online video resumes constitute a unique setting to study the formation of organizational first impressions at a scale not achieved before. Through Amazon Mechanical Turk, we leverage crowdsourcing mechanisms to obtain inexpensive, fast, reliable, and scalable annotations not only of facts, but also of hirability and personality impressions on online video resumes. We approach the problem of predicting personality and hirability impressions from a computational, nonverbal perspective, where cue extraction and inference are fully automated.

---

## III. Data Collection

In this section, we describe the method used to collect a dataset of conversational video resumes from YouTube. Conversational videos are videos where the person mostly speaks in front of a camera. We focused on conversational video resumes because they constitute the setting where behavior can play an important role in the formation of first impressions. Additionally, we concentrated on English-speaking video resumes to ensure that raters understand the verbal content of the videos.

Potential video resumes were queried using the public YouTube Data API² to search by keyword and by channels. Keywords were selected by manually browsing through YouTube, and channels found to be specialized in video resumes were also used; **Table I** displays the keywords and channel IDs used. In total, 5,043 unique video IDs were returned by these queries.

**Table I. List of Keywords and Channels Used to Query YouTube for Video IDs**

| Type | Values |
|---|---|
| Keywords | video curriculum, video cv, video curriculum vitae, vatel cv, video internship cv, video internship resume, digital cv, video resume |
| Channels | vatellosangeles, "CURRICULUM VIDEO – votre CV VIDEO en studio", Zookel – video CVs, impressionsDWREC, Video Resume Now |

Videos were downloaded at a maximum of VGA resolution (640 × 480). The videos were manually filtered to only keep conversational video resumes, using a custom-built script to view and keep/discard videos based on keyboard shortcuts. From the 5,043 videos downloaded, 1,805 videos were rated as conversational video resumes. Crowdsourced annotations of language were completed for these videos using Amazon Mechanical Turk (see Section IV); 939 were rated as English-speaking. These 939 video resumes form the dataset used in the rest of the paper.

This dataset constitutes an increase in the number of subjects by over an order of magnitude compared to job interview datasets recorded in controlled environments [32], [33]. This increase of N, however, comes at a cost: in comparison with laboratory settings, where high-resolution cameras and professional microphones are used in a quiet environment with optimal illumination, YouTube video resumes feature a wide variety of challenges. The presence of music, improper illumination, low-quality audio, low video resolution, non-fixed cameras, improper framing, text displays and overlays, highly textured backgrounds, multiple people in the video, and unexpected user behavior count among the challenges present in online video resumes.

The median duration of the video resumes included in the dataset is 123.5 s, and the distribution is long-tailed (min duration = 5.1 s, max duration = 818 s). The median spatial resolution of the videos is 540 × 360 pixels, while the face resolution is 160 × 180 pixels in the best-case scenario, i.e., when the video is high-resolution and the shot includes the shoulders and face of the subject.

Last, this dataset is considered personal data under the Swiss Data Protection Law. For this reason, it cannot be distributed. However, the authors plan to distribute the crowdsourced annotations (Section IV) and the extracted features (Section VI).

> ² "YouTube data API (v3)," [Online]. Available: https://developers.google.com/youtube/v3/

---

## IV. Crowdsourced Annotations of Video Resumes

One of the objectives of this work is to understand the demographics of job-seekers uploading video resumes on YouTube, and what types of jobs they apply to. Such statistics on video resumes have not been reported previously. Another objective is to assess the reliability of unacquainted naïve judges in the formation of first impressions on conversational video resumes, including skills and traits. To address these questions, Amazon Mechanical Turk (MTurk) represents an affordable, fast, and fully scalable method to collect annotations of videos. In this section, the crowdsourced annotations of video resumes collected using MTurk are presented.

### A. Method

Four Human Intelligence Tasks (HITs), i.e., individual tasks that MTurk workers work on, were designed to annotate:

1. Basic facts and demographics (gender, language, audio/video quality)
2. Further demographics (age, ethnicity, seniority level, job categories)
3. Perceived skills
4. First impressions of hirability and personality

To ensure that MTurk workers watched a part of the video (i.e., to prevent spammers), the videos had to be watched for a minimal duration (15 seconds for the Basic Facts HIT, 45 seconds for the other HITs) before being able to start answering the questions. For all HITs, all videos were annotated by 5 MTurk raters, for a price ranging between $0.15 and $0.20 per HIT. To be able to work on the HITs, MTurk workers needed to have over 95% positive feedback in their previous MTurk jobs, and had to be located in the U.S.

Crowdsourced annotations given by each rater were aggregated to obtain one score per video and per variable. For categorical variables, the aggregation was obtained by majority voting. Likert variables were considered continuous (even if strictly speaking this was not the case), and the aggregation was obtained by taking the average value over all judges.

To assess the reliability of each annotated variable in the absence of ground truth, inter-rater agreement measures were used. For categorical variables (e.g., ethnicity, gender), Fleiss' Kappa was used to assess inter-rater reliability — similar to Cohen's Kappa, but designed for any number of raters giving categorical ratings. Fleiss' Kappa can be interpreted as the degree of agreement between raters above the level of agreement expected by chance [18], but is sensitive to unbalanced categories and depends on the number of categories, so its interpretation should be handled with caution. For numerical variables, one of the Intraclass Correlation Coefficients (ICC) was used to assess the level of agreement among judges, as commonly used in psychology for this task [40]. ICC(1,k) assesses the degree of agreement in rating the targets (i.e., video resumes) when ratings are aggregated across judges, with each target assumed to be rated by a different set of judges — making it the most suitable metric for this task. Since ICC(1,k) values can be difficult to interpret (no standard threshold exists between, e.g., moderate and high agreement), results were compared with the literature investigating agreement on related social dimensions, and a threshold of ICC(1,k) = .50 was used as a cut-off between low and high inter-rater agreement.

### B. HIT 1: Basic Facts and Demographics

This HIT was used in Section III for the annotation of English-speaking video resumes. In addition to gender (male vs. female) and language (English vs. other), the HIT verified whether selected videos were conversational video resumes, using two categorical variables: *conversational* (conversational vs. non-conversational vs. not sure) and *video resume* (video resume vs. other vs. not sure). MTurk raters were provided guidelines about what constituted a conversational video and a video resume, with examples and counter-examples. Three questions were asked about the perception of video quality — video quality, audio quality, and overall quality — answered on a 5-point Likert scale. All 1,805 videos saved after the manual filtering step (Section III) were annotated.

The level of agreement was high for gender (κ = .97) and language (κ = .92). Lower values were found for labelings of conversational videos (κ = .11) and video resumes (κ = .13), explained by the fact that the aggregated class distribution was strongly unbalanced (94.5% "yes" for conversational and 99.5% "yes" for video resumes). Moreover, 60.2% and 92.1% of videos had full agreement for conversational and video resume, respectively — showing that agreement on these variables was high despite low κ values. The level of agreement for audio, video, and overall quality was high (ICC(1,k) ∈ [.75, .77]). These results suggest the HITs were conscientiously completed by MTurk workers, and that manual selection of conversational video resumes was consistent with MTurk annotations.

### C. HIT 2: Further Demographics

This HIT collected information beyond gender and language, including seniority level, age, ethnicity, language proficiency, and job category of the job seekers depicted. Nine job categories were used, based on the American Time Use Survey (ATUS) [1], a tool developed by the U.S. Bureau of Labor Statistics to measure time spent on activities such as paid work, childcare, volunteering, and socializing. ATUS reports statistics on over 140,000 U.S. employees based on occupations, making it a reliable categorization system for this task.

**Table II. Descriptions of the Job Categories Annotated in Section IV-C**

| Job category | Description |
|---|---|
| Construction | Construction, installation, maintenance, repair. |
| Creative | Design, advertisement, music, and arts. |
| Healthcare | Nurses, doctors, and personal care. |
| Hospitality | Accommodation, restaurants and bars, travel and tourism. |
| Management | Management, business, and financial occupations. |
| Office | Office and administrative support. |
| Production | Production, transportation, and material moving. |
| Professional | Computer, engineering, or scientific occupations. |
| Sales | Sales-related occupations. |

Each job category was rated on a 5-point Likert scale, with descriptions provided in the HIT. All 939 videos in the dataset were annotated.

The level of agreement among judges was high for age (ICC(1,k) = .87), language proficiency (ICC(1,k) = .89), ethnicity (κ = .66), and seniority (ICC(1,k) = .59).

**Table III. Inter-Rater Agreement for Job Categories, Using ICC(1,k) (N videos = 939, N raters = 5)**

| Category | ICC(1,k) | Mean | STD |
|---|---|---|---|
| Construction | 0.62 | 1.40 | 0.60 |
| Creative | 0.74 | 2.10 | 1.02 |
| Healthcare | 0.70 | 1.32 | 0.57 |
| Hospitality | 0.85 | 2.06 | 1.18 |
| Management | 0.72 | 2.79 | 1.06 |
| Office | 0.44 | 2.44 | 0.82 |
| Production | 0.31 | 1.33 | 0.43 |
| Professional | 0.58 | 3.19 | 0.97 |
| Sales | 0.63 | 2.01 | 0.85 |

Most job categories were reliably annotated with ICC(1,k) values ranging from .58 to .85, with the exception of production (ICC(1,k) = .31) and office (ICC(1,k) = .44). These results suggest that MTurk raters were reliable in the task of annotating the type of position job-seekers were applying to, and that annotating job categories in a crowdsourcing setting is feasible.

### D. HIT 3: Skills

This HIT assessed the reliability of naïve judges in rating work-related skills (an umbrella term including actual skills, traits, and states), rather than job domains. An initial list of 25 skills known to be often assessed in paper resumes and during job interviews [16] was used. MTurk raters were asked to answer the question "I see the person as…" and had to rate the person's skill on a 5-point Likert scale. A subset of 200 randomly sampled videos was annotated.

**Table IV. Descriptions of the Skills Annotated in Section IV-D**

| Skill | Description |
|---|---|
| Clear | Easy to perceive, understand, or interpret. |
| Communicative | Willing, eager, or able to talk or impart information. |
| Competent | Having the necessary ability to do something successfully. |
| Concise | Giving a lot of information clearly in a few words. |
| Confident | Feeling/showing confidence in oneself or one's abilities. |
| Creative | Involving the use of original ideas to create something. |
| Dedicated | Devoted to a task or purpose. |
| Empathic | Able to understand and share the feelings of others. |
| Enthusiastic | Having/showing intense and eager enjoyment or interest. |
| Friendly | Kind and pleasant. |
| Funny | Causing laughter or amusement; humorous. |
| Hard-Working | Tending to work with energy and commitment; diligent. |
| Honest | Free of deceit; truthful and sincere. |
| Independent | Not relying on others for aid and support. |
| Intelligent | Having or showing intelligence, especially of a high level. |
| Leader | A person who has the ability to lead a group/organization. |
| Motivated | Enthusiastic and determined to achieve success. |
| Open-Minded | Willing to consider new ideas; unprejudiced. |
| Organized | Able to plan one's activities efficiently. |
| Persuasive | Good at persuading someone to do or believe something. |
| Positive | Constructive, optimistic, or confident. |
| Professional | Worthy of a professional person; competent, skillful, or assured. |
| Reliable | Consistently good in quality or performance; able to be trusted. |
| Sociable | Willing to talk and engage in activities with other people. |
| Stressed | Mentally tensed and worried. |

For these perceived skills, generally MTurk workers were reliable in rating perceived skills, with 21 out of 25 skills showing ICC(1,k) > .50.

**Table V. Inter-Rater Agreement for Perceived Skills, Using ICC(1,k) (N videos = 192, N raters = 5)**

| Skill | ICC(1,k) | Mean | STD |
|---|---|---|---|
| Clear | 0.74 | 3.50 | 0.82 |
| Communicative | 0.68 | 3.84 | 0.67 |
| Competent | 0.62 | 3.99 | 0.63 |
| Concise | 0.59 | 3.56 | 0.71 |
| Confident | 0.67 | 3.88 | 0.69 |
| Creative | 0.65 | 3.35 | 0.69 |
| Dedicated | 0.51 | 4.00 | 0.55 |
| Empathic* | 0.49 | 3.33 | 0.52 |
| Enthusiastic | 0.68 | 3.64 | 0.72 |
| Friendly | 0.63 | 3.91 | 0.59 |
| Funny | 0.55 | 2.60 | 0.68 |
| Hard-Working | 0.55 | 4.04 | 0.56 |
| Honest* | 0.36 | 4.02 | 0.44 |
| Independent | 0.55 | 4.00 | 0.57 |
| Intelligent | 0.52 | 4.02 | 0.55 |
| Leader | 0.62 | 3.32 | 0.72 |
| Motivated | 0.57 | 4.06 | 0.57 |
| Open-Minded* | 0.38 | 3.73 | 0.48 |
| Organized | 0.63 | 3.81 | 0.62 |
| Persuasive | 0.67 | 3.33 | 0.71 |
| Positive | 0.61 | 3.99 | 0.56 |
| Professional | 0.70 | 3.86 | 0.75 |
| Reliable | 0.60 | 4.00 | 0.56 |
| Sociable | 0.65 | 3.70 | 0.65 |
| Stressed* | 0.25 | 2.05 | 0.54 |

*Skills marked with an asterisk had ICC(1,k) < .50 and were excluded from the clustering analysis in Section V.*

Some skills (persuasive, creative, professional, clear, confident, enthusiastic) had reliabilities greater than .65, comparable to job categories. Honest, open-minded, empathic, and stressed had low inter-rater agreement (ICC(1,k) < .50), suggesting these skills were not evident to rate, or that the setting did not elicit clear displays of them. The low agreement for "stressed" can be explained by the fact that a high value indicated a negative perception (opposite of all other skills), which may have confused raters; stress has also been previously reported as having relatively low inter-rater agreement in social video [39].

### E. HIT 4: First Impressions

MTurk raters gave first impressions on a video resume: two variables for general first impression (overall hirability and overall first impression), three high-level skills derived from the clustering of skills (professional, social, and communication skills — see Section V), and ten items for perceived personality. For personality, the Big-Five model was used, consisting of five factors: extraversion, neuroticism, openness to experience, agreeableness, and conscientiousness [21]. The standard Ten Item Personality Inventory (TIPI) questionnaire (ten items, two per dimension) was used [21], each rated on a five-point Likert scale. All 939 videos were annotated.

**Table VI. Inter-Rater Agreement for Annotations From the First Impression HIT, Using ICC(1,k) (N videos = 939, N raters = 5)**

| Variable | ICC(1,k) | Mean | STD |
|---|---|---|---|
| Overall Impression | 0.59 | 3.70 | 0.62 |
| Overall Hirability | 0.61 | 3.72 | 0.62 |
| Professional Skills | 0.59 | 3.76 | 0.60 |
| Social Skills | 0.57 | 3.67 | 0.63 |
| Communication Skills | 0.64 | 3.71 | 0.69 |
| Extraversion | 0.64 | 3.46 | 0.61 |
| Agreeableness | 0.27 | 3.71 | 0.39 |
| Conscientiousness | 0.38 | 3.91 | 0.46 |
| Neuroticism | 0.18 | 2.21 | 0.40 |
| Openness | 0.46 | 3.51 | 0.51 |

Hirability first impressions (overall hirability, overall impression, and professional/social/communication skills) showed moderate-to-high inter-rater agreement, ICC(1,k) ∈ [.59, .64] — comparable to low-level skills and only somewhat lower than job categories, demonstrating that reliable first impressions of hirability from naïve raters can be obtained from video resumes. For personality, only extraversion was consistently rated (ICC(1,k) = .64); openness to experience showed moderate-to-low agreement (ICC(1,k) = .46); agreeableness, conscientiousness, and neuroticism had low agreement (ICC(1,k) ∈ [.18, .38]).

In comparison with other studies on personality-impression reliability: (1) extraversion achieved the highest agreement, consistent with prior work [10], [22]; (2) overall agreement on personality impressions was lower than for video blogs [10]. A second round of MTurk annotations on a subset (N = 200), rating only personality traits via TIPI, produced results very close to Table VI (not shown in detail). This suggests that, with the exception of extraversion (and to a lesser extent openness), personality impressions were difficult to rate consistently from video resumes — possibly because traits other than extraversion and openness are not strongly expressed in this setting. This hypothesis would need validation in future work.

### F. Demographics of Video Resumes

**Figure 1 (described):** *"Demographics (gender, age, ethnicity, job type, seniority, and video resume duration) of the video resume dataset (N = 939)."* This figure is a panel of charts (likely bar/pie charts) summarizing: the gender split (about two-thirds male, one-third female); the age distribution skewed young (majority under 25, nearly all under 35); the ethnicity breakdown (mostly Caucasian and Indian, with smaller shares of other groups); the distribution across the nine job categories (professional dominant, followed by management, hospitality, and creative); the seniority levels (mostly internship and junior positions); and the duration of the videos (a long-tailed distribution peaking between roughly 50–100 seconds).

The majority of the population was young (59% under 25, 93% under 35) and either looking for an internship position (37%) or a junior position (41%). Gender was unbalanced, with approximately twice as many males (66%) as females (34%). In terms of ethnicity, the dataset was mainly populated by Caucasian (36%) and Indian (32%) job-seekers — possibly biased by the decision to keep only English-speaking video resumes (many Spanish-speaking video resumes were present before this filtering). For job categories, the most represented was professional (computer, engineering, or science occupations) at 39%, followed by management (21%), hospitality (16%), and creative (12%). In terms of duration, 62% of video resumes lasted less than 150 seconds, with the main mode between 50 and 100 seconds; the distribution was long-tailed with a maximum duration of 818 seconds.

Demographics varied across job categories. The professional category was populated by 77% males, 50% Indians, and 26% Caucasians. One missing part of the dataset is the geographic distribution of uploads, which could explain possible biases related to applicants' home location. For hospitality and creative applicants, gender was more balanced (48% and 57% male, respectively), and these categories were dominated by Caucasian applicants (28% and 64%, respectively). In terms of age and seniority, management-category applicants were older and applying for more senior positions; no major difference was observed between the professional, hospitality, and creative categories.

---

## V. Clustering of Skills

To understand the structure of the 25 perceived job-related skills (Table IV), a clustering analysis was conducted on the skills annotated in the Skills HIT (Section IV-D). The values were first pre-processed: skills with low inter-rater agreement (ICC(1,k) < 0.5) were removed, and each variable was standardized to zero mean and unit variance, leaving 21 skills.

Principal component analysis (PCA) was then conducted on the skills variables.

**Figure 2 (described):** *"First three principal components of the PCA on perceived skills (N = 200), accounting for 82% of the variance. Red dots and blue lines are the data points and the original axes projected onto the PCA space, respectively."* This figure consists of two side-by-side scatter/biplot panels. The left panel plots Component 1 (x-axis) against Component 2 (y-axis); the right panel plots Component 2 (x-axis) against Component 3 (y-axis). In both panels, red dots represent the 200 video resumes projected into PCA space, clustered mostly near the origin, and blue vector lines radiate outward representing the original 21 skill variables projected onto the component axes. In the left panel, skills such as "Funny," "Sociable," "Enthusiastic," and "Creative" point toward the upper-left (positive Component 2), while "Professional," "Intelligent," and "Hard-Working" point toward the lower-right (negative Component 2), illustrating the "social" vs. "professional" split along the second component. In the right panel, skills like "Concise," "Clear," "Persuasive," and "Communicative" point toward the upper area (positive Component 3), representing the communication-skill cluster, while most other skills cluster near the center-left.

The first component, accounting for 64% of the variance, was not very distinctive of skills, as all loadings were positive — evocative of the fact that video resumes were rated mainly on a good/bad basis (the "halo effect," where global evaluations induce altered evaluations of other attributes [34]). The second component, accounting for 14% of the variance, encompassed two different social concepts: on one hand, funny, sociable, friendly, enthusiastic, creative, and positive formed a "social" high-level label; on the other hand, professional variables (competent, organized, professional, reliable, hard-working, etc.) formed a cluster. The third component, accounting for 4% of the variance, enclosed "communication" skills: concise, clear, persuasive, and communicative.

*K*-means clustering of the original variables was performed in the principal-component space, using Euclidean distance, with PCA coordinates multiplied by the square root of the eigenvalues corresponding to each component (to account for the standard deviation explained by each component) prior to clustering. Experiments with *K* ∈ [2, 7] were completed, and *K* = 3 appeared to be the subjectively optimal choice.

**Figure 3 (described):** *"K-means clustering on skills (N = 200), with K = 3. Warm and cold colors denote positive and negative correlation coefficients, respectively."* This figure is a 21×21 color-coded correlation matrix (heatmap) of the skill variables, reordered so that the three clusters appear as contiguous blocks along the diagonal, each outlined with a black square. The first (largest) block groups organized, motivated, independent, dedicated, intelligent, competent, professional, hard-working, leader, and reliable, shown in warm (red/orange) tones indicating strong positive intercorrelation — the "professional skills" cluster. The second block groups creative, friendly, enthusiastic, positive, funny, and sociable — the "social skills" cluster. The third, smaller block groups persuasive, clear, concise, communicative, and confident — the "communication skills" cluster. Off-diagonal cells between blocks appear in cooler (blue) tones, indicating weaker or negative correlation between skills belonging to different clusters.

Three obtained clusters of perceived skills were identified: a first, dense cluster including organized, motivated, independent, dedicated, intelligent, competent, professional, hard-working, leader, and reliable, labeled *professional skills*; a second cluster encompassing creative, friendly, enthusiastic, positive, funny, and sociable, labeled *social skills*; and a third cluster including persuasive, clear, concise, communicative, and confident, labeled *communication skills*. As a verification step, factor analysis was also completed on the skills, and similar clusters were found.

The three obtained high-level skills from this section were then annotated (as discussed in Section IV-E) for all video resumes and used as hirability variables for the correlation and inference analyses (Sections VII and VIII).

---

## VI. Extraction of Behavioral Cues

One objective of this work is to investigate the use of automatically extracted behavioral cues for the inference of first impressions in conversational video resumes. Existing methods were used to extract features from both the audio and visual modalities. The choice of nonverbal cues was based on the nonverbal communication literature [29] and the existence of available processing methods. Because job-seekers do not present themselves in front of another person, conversational video resumes cannot be considered face-to-face social interaction as such. Nevertheless, they consist of a person delivering a message in a natural manner, and it was hypothesized that findings in social psychology stating that nonverbal behavior influences perception still apply [29]. Related work in social computing has observed that nonverbal cues can be predictive of social constructs in non-face-to-face interactions such as video blogs [10] or human-computer interfaces [7].

Compared to laboratory-recorded datasets using high-end sensors and optimal illumination, user-generated online videos are challenging to process, due to music, improper illumination, low-quality audio, high compression rates, low video resolution, non-fixed cameras, text overlays, multiple people, and unexpected user behavior. As a result, simple and robust extraction methods were preferred over fine-grained but more error-prone algorithms, and the extracted features were assumed to be inherently noisy given the challenging nature of online video resumes. The terms "behavioral cues," "nonverbal cues," and "features" are used interchangeably to designate the numerical representation of video resumes.

### A. Audio Cues

Audio nonverbal cues are associated with a broad array of social constructs in social psychology [29], and have been successfully used in computational applications for automated inference of constructs as diverse as dominance [26], emergent leadership [38], personality traits [35], negotiation outcomes [14], or hirability ratings [33] in face-to-face settings. Audio cues have also been successfully used for inference of personality traits in settings similar to video resumes, such as human-computer interfaces [7] or video blogs [10], even without a conversational partner.

Nonverbal cues based on speaking activity and prosody were extracted using the MIT Media Lab Speech Extraction Code [2] — an open-source package using a two-step hidden Markov model (HMM) to segment the speech signal into speech/non-speech and voiced/non-voiced regions at a frame rate of 62.5 Hz [5]. As a second step, the fundamental frequency of the audio signal is tracked over voiced regions using a probabilistic method [5]. No validation of the speech-activity extraction step was performed, but the histogram of the detected speech-activity ratio (ratio of frames labeled speech to total frames) showed that most video resumes had over 50% of frames labeled as speech.

**Figure 4 (described):** *"Histograms of detected speech activity (left) and detected frontal face ratios (right)."* This figure shows two side-by-side histograms/bar charts. The left histogram plots the distribution of the "speech activity ratio" (fraction of audio frames classified as speech) across the 939 video resumes, with the bulk of the mass concentrated at ratios above 0.5 (i.e., most videos have more than half of their frames labeled as speech), and a tail extending toward lower ratios. The right histogram plots the distribution of the "frontal face ratio" (fraction of video frames with a detected frontal face) across videos, again showing that most video resumes have a high frontal-face-detection ratio, with a smaller tail of videos having low ratios (indicating poor framing, illumination, or detection failures).

**1) Speaking Activity:** A speaking-activity event was defined as a sequence of audio frames where speech was detected. Statistics on speaking-activity event durations were computed per video resume: mean, median, standard deviation, minimum, maximum, and quartiles, as well as the number of turns and the ratio of speaking time.

**2) Prosody:** Prosody describes variations accompanying speech in vocal delivery, composed of three fundamental acoustic properties: speech rate (voiced segments per unit time), pitch (fundamental frequency), and intensity (energy of the speech sound, perceived as loudness) [29].

- **Voiced rate.** Derived from voiced/non-voiced segmentations. Voiced events were sequences of frames classified as voiced, characterized by start/end times. Statistics computed: mean, median, standard deviation, minimum, maximum, quartiles, entropy, and ratio of voiced time to speaking time.
- **Speech energy.** Obtained by squaring each audio sample classified as speaking. Statistics computed over the time series: mean, median, standard deviation, minimum, maximum, quartiles, entropy.
- **Pitch.** Derived from pitch values from the Speech Feature Extraction Code. Statistics computed: mean, median, standard deviation, minimum, maximum, quartiles, entropy.

### B. Visual Cues

The visual modality was characterized by nonverbal cues capturing proximity, frontal-face events, head motion, and body activity — cues successfully used in a similar setting (video blogs [10]) and easy to extract.

**1) Proximity, Frontal Face Events, and Head Motion:** Because accurate tracking of proximity, gaze, and head motion was not feasible, a standard frontal-face detection system based on the Viola-Jones object detection method [43] was used as a surrogate — robust, simple, and requiring no initialization or parameter tuning. For each frame, the bounding box (position and size) of each detected frontal face was extracted. The method was not systematically evaluated, but manually inspected on 100 randomly sampled videos, with faces correctly detected overall in over 85 videos. The histogram of the ratio of detected frontal faces to total frames (Fig. 4, right) showed a high ratio for most videos, indicating generally correct detection. Observed errors included intermittent detection and short-duration false positives; in rare cases, no face was detected for the whole video, generally due to improper framing or poor illumination/quality. To handle multiple face detections (e.g., due to pictures with faces or face-like objects), the job seeker's face was hypothesized to correspond to the largest and highest bounding box, and other detections were discarded via a simple cost function. Intermittent detections were smoothed by removing sequences of detected faces lasting less than half a second, and assigning short non-detection sequences to the closest detected bounding box.

- **Proximity.** Face bounding-box size (normalized by overall video resolution) used as a proxy for distance between the face and camera. Statistics computed: mean, median, standard deviation, minimum, maximum, quartiles, entropy.
- **Head motion.** Displacement of detected bounding-box centers between consecutive frames, used as a proxy for head motion. Statistics computed for horizontal and vertical displacement and for magnitude: mean, median, standard deviation, minimum, maximum, quartiles, entropy.
- **Frontal face events.** Sequences of frames with a detected frontal face, used as a proxy for looking at the camera. Statistics computed on event durations: mean, median, standard deviation, minimum, maximum, quartiles, plus the ratio of frontal-face frames to total frames.

**2) Overall Visual Motion:** The overall visual motion of a job-seeker can indicate their level of kinetic expressiveness. The Weighted Motion Energy Image (WMEI) descriptor [10] — a modified motion energy image summarizing motion throughout a video as a single grayscale image, where pixel intensity indicates visual activity at that position — was used. Statistics computed on WMEIs: mean, median, standard deviation, minimum, maximum, entropy, quartiles, and center of gravity.

### C. Video Statistics

To obtain indicators of overall video-resume quality, basic video statistics were extracted using ffmpeg³: size, duration, bitrate, audio sampling rate, horizontal/vertical/overall resolution, and framerate. Although not behavioral, these features are simple to extract and can indicate the effort put into recording the video resume.

### D. Feature Pre-Processing

Prior to further analysis, nonverbal cues were pre-processed. Data for which no face or no speech was detected were discarded, leaving 882 videos for analysis (57 removed). Highly skewed features (skew > 1) were log-transformed (x′ = log(1 + x), where x′ and x denote the transformed and original features, respectively). Finally, all nonverbal cues were standardized to zero mean and unit variance.

> ³ "FFmpeg: A complete, cross-platform solution to record, convert and stream audio and video," [Online]. Available: https://www.ffmpeg.org/

---

## VII. Correlation Analysis

### A. Personality and Hirability

**Table VII. Pairwise Correlations Between the Personality and Hirability Variables, Using Pearson's Correlation Coefficient (N = 939, all values p < 10⁻¹²)**

| # | Variable | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Extraversion | 0.27 | 0.25 | −0.33 | 0.69 | 0.55 | 0.51 | 0.31 | 0.66 | 0.62 |
| 2 | Agreeableness | | 0.39 | −0.43 | 0.43 | 0.35 | 0.35 | 0.24 | 0.40 | 0.32 |
| 3 | Conscientiousness | | | −0.65 | 0.40 | 0.58 | 0.63 | 0.62 | 0.46 | 0.45 |
| 4 | Neuroticism | | | | −0.45 | −0.49 | −0.51 | −0.45 | −0.47 | −0.46 |
| 5 | Openness | | | | | 0.58 | 0.54 | 0.37 | 0.66 | 0.63 |
| 6 | Overall Impression | | | | | | 0.87 | 0.75 | 0.79 | 0.81 |
| 7 | Overall Hirability | | | | | | | 0.80 | 0.77 | 0.78 |
| 8 | Professional Skills | | | | | | | | 0.59 | 0.63 |
| 9 | Social Skills | | | | | | | | | 0.84 |
| 10 | Communication Skills | | | | | | | | | |

High correlation (r = .69) was observed between extraversion and openness to experience, suggesting that job seekers rated high on extraversion were likely to score high on openness too. Neuroticism was negatively correlated with all other variables, particularly with conscientiousness (r = −.65). Other correlations among personality impressions were lower, |r| ∈ [.25, .45].

Hirability variables were strongly inter-correlated (r ∈ [.59, .81]); the strongest relationship was between overall impression and overall hirability (r = .87). Social and communication skills were also strongly correlated (r = .84), and were highly correlated with extraversion and openness to experience (r ∈ [.62, .66]). Professional skills were associated with conscientiousness (r = .62).

### B. Nonverbal Behavior and Personality

**Table VIII. Nonverbal Cues Significantly Correlated With at Least One Personality Variable, Using Pearson's Correlation Coefficient (p < 10⁻³, *p < 10⁻⁴, †p < 10⁻⁵)**

| NVB cue | Extra. | Agree. | Consc. | Neuro. | Open. |
|---|---|---|---|---|---|
| **Vocal cues** | | | | | |
| Spk ratio | 0.12 | | | | 0.13* |
| STD of spk turn dur. | 0.11 | | | | |
| Med. spk turn dur. | 0.11 | | | −0.11 | |
| Max. spk turn dur. | 0.13* | | | | 0.16† |
| STD of pitch | | | | | −0.12 |
| Entr. of pitch | 0.15† | | | | 0.14* |
| Max. voiced dur. | 0.12 | | | | 0.11 |
| **Frontal face events (FFE)** | | | | | |
| # of FFE | 0.16† | | | | 0.18† |
| Mean FFE dur. | −0.20† | | | | −0.19† |
| Med. FFE dur. | −0.20† | | | | −0.19† |
| STD of FFE dur. | 0.13 | | | | |
| Min. FFE dur. | −0.21† | | | | −0.20† |
| Max. FFE dur. | −0.16† | | | | −0.15† |
| FFE dur. Q25 | −0.21† | | | | −0.20† |
| FFE dur. Q75 | −0.18† | | | | −0.17† |
| Frontal face ratio | −0.14* | | | | −0.17† |
| **Proximity cues** | | | | | |
| Mean bbox size | | | | | −0.12 |
| STD of bbox size | 0.16† | | | | 0.20† |
| Med. bbox size | | | | | −0.13 |
| Min. bbox size | −0.23† | | | | −0.18† |
| Bbox size Q25 | −0.15† | | | | |
| **Head motion (HM)** | | | | | |
| Mean h. HM | 0.25† | | | | 0.23† |
| STD of h. HM | 0.24† | | | | 0.24† |
| Med. h. HM | 0.18† | | | | 0.15† |
| Max. h. HM | 0.29† | | | | 0.30† |
| H. HM Q25 | 0.21† | | | | 0.16† |
| H. HM Q75 | 0.19† | | | | 0.19† |
| H. HM entropy | −0.13 | | | | −0.13* |
| Mean v. HM | 0.20† | | | | 0.22† |
| STD of v. HM | 0.18† | | | | 0.20† |
| Med. v. HM | 0.16† | | | | 0.16† |
| Max. v. HM | 0.25† | | | | 0.26† |
| V. HM Q25 | 0.18† | | | | 0.15† |
| V. HM Q75 | 0.18† | | | | 0.20† |
| Mean HM | 0.25† | | | | 0.25† |
| STD of HM | 0.24† | | | | 0.25† |
| Med. HM | 0.20† | | | | 0.19† |
| Max. HM | 0.30† | | | | 0.31† |
| HM Q75 | 0.21† | | | | 0.21† |
| HM entropy | −0.13* | | | | −0.14* |
| **Overall motion** | | | | | |
| Mean WMEI | 0.20† | | | | 0.19† |
| Med. WMEI | 0.20† | | | | 0.18† |
| Min. WMEI | 0.15† | | | | 0.17† |
| WMEI Q25 | 0.22† | | | | 0.23† |
| WMEI Q75 | 0.19† | | | | 0.17† |
| WMEI entropy | 0.25† | | | | 0.20† |
| **Video stats** | | | | | |
| Video size | 0.13* | | | | |
| Bitrate | 0.18† | | | | 0.17† |

Extraversion and openness to experience were the only personality variables with a large number of low-to-moderate correlated cues — also the two traits with acceptable inter-rater agreement (ICC = .64 and .46, respectively). The sets of nonverbal cues correlated with extraversion and openness were very similar and had comparable coefficients, explained by their high mutual correlation (r = .69).

Surprisingly, only a few vocal cues were correlated with extraversion and openness — apparently contradicting prior studies where vocal cues predicted personality traits, particularly extraversion, independent of setting [10], [30]. The literature establishes that extraverted individuals are mainly characterized by a large amount of speech, voice modulation, and energy [29]; one hypothesis is that noisy vocal-cue extraction from online video degraded the signal — to be investigated in future work.

Frontal face events correlated with extraversion and openness: the number of events was positively correlated, while event durations were negatively correlated — also observed in video blogs [10]. This could suggest job-seekers who did not consistently keep their face fronting the camera were perceived as more extraverted and open, which appears to contradict the nonverbal-behavior literature linking gaze with extraversion [29] — though frontal-face turn breaks could result from head movements, inserted non-conversational snippets, or detection failures rather than genuine gaze avoidance.

To a lesser degree, proximity cues correlated with extraversion and openness: larger variation in face proximity and smaller bounding boxes were associated with higher ratings — differing from, but not contradicting, prior work where proximity was not significant in video blogs [10].

For head motion, many cues correlated significantly with extraversion and openness (up to r = .30), mainly positively — larger head motions associated with higher extraversion/openness ratings, confirmed by the nonverbal-communication literature regarding extraversion and kinetic expressiveness [29] (the relationship with openness was not previously established but may follow from the strong extraversion–openness correlation). For overall body motion (WMEI statistics), larger and more diverse visual activity was associated with higher extraversion/openness — again consistent with the literature [29] and with prior video-blog findings [10]. Finally, basic video statistics (bitrate and video size) were positively correlated with extraversion and openness, suggesting high-definition video resumes earned higher ratings on these traits.

### C. Nonverbal Behavior and Hirability

**Table IX. Nonverbal Cues Significantly Correlated With at Least One Hirability Variable, Using Pearson's Correlation Coefficient (p < 10⁻³, *p < 10⁻⁴, †p < 10⁻⁵)**

| NVB cue | Ov. Impr. | Ov. Hira. | Pro. Sk. | Soci. Sk. | Comm. Sk. |
|---|---|---|---|---|---|
| **Vocal cues** | | | | | |
| Spk ratio | 0.12 | | | | |
| Mean energy | −0.11 | | −0.13 | | −0.17† |
| STD of energy | −0.11 | | −0.13 | | −0.17† |
| Med. energy | −0.11 | | | | −0.14* |
| Max. energy | −0.12 | | | | |
| Energy Q25 | | | | | −0.13* |
| Energy Q75 | −0.11 | | −0.13 | | −0.16† |
| **Frontal face events (FFE)** | | | | | |
| Mean FFE dur. | −0.13* | | | | −0.13 |
| Med. FFE dur. | −0.14* | | | | −0.13* |
| Min. FFE dur. | −0.14* | | | | −0.14* |
| Max. FFE dur. | −0.11 | | | | |
| FFE dur. Q25 | −0.14* | | | | −0.14* |
| FFE dur. Q75 | −0.12 | | | | −0.11 |
| **Proximity cues** | | | | | |
| Mean bbox size | −0.11 | | | | |
| Med. bbox size | −0.11 | | | | |
| Min. bbox size | −0.16† | −0.12 | −0.11 | −0.15† | −0.11 |
| Bbox size Q25 | −0.12 | | | | |
| **Head motion (HM)** | | | | | |
| Mean h. HM | | | 0.11 | 0.16† | 0.16† |
| STD of h. HM | | | 0.13* | 0.16† | 0.16† |
| Med. h. HM | | | 0.12 | 0.14* | 0.13* |
| Max. h. HM | 0.19† | 0.15† | 0.12 | 0.21† | 0.20† |
| H. HM Q25 | 0.18† | 0.16† | | 0.19† | 0.20† |
| H. HM Q75 | 0.13 | | | 0.12 | |
| Mean v. HM | | | 0.11 | 0.14* | 0.14* |
| STD of v. HM | | | 0.12 | 0.11 | |
| Med. v. HM | 0.15† | | 0.12 | 0.14* | 0.14* |
| Max. v. HM | | | 0.14* | 0.17† | 0.16† |
| V. HM Q25 | 0.16† | | 0.14* | 0.17† | 0.16† |
| V. HM Q75 | 0.14* | | 0.12 | 0.16† | 0.15† |
| Mean HM | | | 0.12 | 0.17† | 0.16† |
| STD of HM | | | 0.13* | 0.16† | 0.16† |
| Med. HM | | | 0.14* | 0.15† | 0.15† |
| Max. HM | 0.19† | 0.15† | 0.12 | 0.21† | 0.20† |
| HM Q25 | 0.15† | | 0.12 | 0.11 | |
| HM Q75 | 0.14* | | | 0.13* | |
| **Overall motion** | | | | | |
| Mean WMEI | | | 0.13* | | |
| Med. WMEI | | | 0.12 | | |
| Min. WMEI | | | 0.11 | | |
| Max. WMEI | | | 0.11 | | |
| WMEI Q25 | 0.15† | | 0.11 | | |
| WMEI entropy | | | 0.11 | | |
| **Video stats** | | | | | |
| Bitrate | 0.12 | 0.12 | | 0.17† | 0.17† |

Overall, low-to-moderate but statistically significant effects were observed. No vocal cue was correlated with overall hirability, and only three vocal cues were correlated with overall impression — surprising, given prior results on employment interviews [33], where hirability correlated with speaking-turn-based and prosodic cues. Two setting differences likely explain this: (1) laboratory interviews provide ideal conditions for clean vocal-cue extraction (no background noise, microphone arrays for speaker segmentation), while video resumes have unguaranteed audio quality; (2) the structured nature of the job-interview dataset [33] enabled objective behavioral comparison across applicants, particularly for turn-based cues, whereas video resumes have no such structure. Head-motion cues correlated positively with overall impression, and to a lesser degree with overall hirability, suggesting kinetic head expression was positively rated. No WMEI (overall-motion) cue correlated with impression or hirability — consistent with results in employment interviews [33]. Bitrate correlated positively with all hirability variables except professional skills, indicating higher-definition videos made a better impression.

For social and communication skills, correlated cue sets and values were very similar, explained by their high mutual correlation (r = .84) and by their shared correlation pattern with extraversion and openness (r ∈ [.62, .66]). Communication skills were correlated with a relatively large number of vocal cues: job-seekers who spoke much, and with low energy, were perceived as more communicative — similarly, to a lesser degree, for social skills — plausibly because these skills inherently require speech abilities. Professional skills had few correlated cues, possibly because extracted nonverbal cues were too noisy to hold relevant information, or because professional skills were rated based on other cues (e.g., verbal content) — to be investigated further.

---

## VIII. Inference

One objective of this work is to investigate the use of automatically extracted nonverbal cues for predicting personality and hirability impressions. The inference task was defined as a regression task, predicting the exact scores of the personality and hirability variables collected in the first-impression HIT (Section IV-E). Two experiments were conducted: (1) performance comparison of several regression and dimensionality-reduction methods (Section VIII-A); (2) predictive-validity analysis of feature groups (Section VIII-B). A 10-fold cross-validation approach was used for training and testing (90% training / 10% testing), with model parameters estimated via a 10-fold inner cross-validation. Performance was measured using root-mean-square error (RMSE) and coefficient of determination (R²). The baseline model predicted the average score.

### A. Comparison of Regression Methods

Dimensionality-reduction techniques tested:

- **Low p-value features (pval):** cues significantly correlated (p < .05) with the variable of interest.
- **PCA:** projecting data onto an orthogonal lower-dimensional space, with the number of components set so that 99.9% of variance was explained.
- **All features (all):** using all features as predictors, without dimensionality reduction.

Regression techniques used:

- **Ridge regression:** minimizes the sum of squared errors with an ℓ2-norm regularization term, shrinking estimates toward zero to prevent overfitting.
- **LASSO regression:** minimizes the same cost function but with an ℓ1-norm regularization term, producing sparse coefficients and preventing overfitting [42].
- **Random forest (RF):** bootstrap aggregation of many decision trees that split the feature space into regions [13]; RF averages the predictions of individual trees, is robust to overfitting, and makes no strong assumptions about input features.

**Table X. Performance (R² and RMSE) for the Inference of Personality and Hirability Impressions Using Different Dimensionality-Reduction and Regression Methods (*p < 10⁻³, †p < 10⁻⁴ for RMSE, p > 10⁻³ for values with no symbol; N = 882)**

*Personality variables:*

| Method | Extra. R² | Extra. RMSE | Agree. R² | Agree. RMSE | Consc. R² | Consc. RMSE | Neuro. R² | Neuro. RMSE | Open. R² | Open. RMSE |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline-Avg | 0.00 | 0.61 | 0.00 | 0.39 | 0.00 | 0.45 | 0.00 | 0.39 | 0.00 | 0.51 |
| All-Lasso | 0.23 | 0.54† | 0.01 | 0.39 | 0.00 | 0.45 | −0.06 | 0.40 | 0.14 | 0.48† |
| All-Ridge | 0.24 | 0.53† | 0.03 | 0.38 | 0.02 | 0.45 | 0.00 | 0.39 | 0.17 | 0.47† |
| **All-RF** | **0.27** | **0.52†** | 0.06 | 0.38 | 0.03 | 0.44 | 0.00 | 0.39 | **0.20** | **0.46†** |
| Pval-Ridge | 0.23 | 0.53† | 0.04 | 0.38 | 0.00 | 0.45 | −0.01 | 0.39 | 0.18 | 0.47† |
| Pval-Lasso | 0.22 | 0.54† | 0.04 | 0.38 | −0.01 | 0.46 | −0.03 | 0.40 | 0.17 | 0.47† |
| Pval-RF | 0.25 | 0.53† | 0.04 | 0.38 | 0.00 | 0.45 | −0.06 | 0.40 | 0.18 | 0.46† |
| PCA-Ridge | 0.23 | 0.53† | 0.03 | 0.38 | 0.02 | 0.45 | 0.00 | 0.39 | 0.17 | 0.47† |
| PCA-Lasso | 0.22 | 0.54† | −0.01 | 0.39 | −0.00 | 0.45 | −0.05 | 0.40 | 0.13 | 0.48* |
| PCA-RF | 0.23 | 0.54† | 0.04 | 0.38 | 0.02 | 0.45 | 0.01 | 0.39 | 0.17 | 0.47† |

*Hirability variables:*

| Method | Ov.Impr. R² | Ov.Impr. RMSE | Ov.Hira. R² | Ov.Hira. RMSE | Pro.Sk. R² | Pro.Sk. RMSE | Soc.Sk. R² | Soc.Sk. RMSE | Comm.Sk. R² | Comm.Sk. RMSE |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline-Avg | 0.00 | 0.62 | 0.00 | 0.62 | 0.00 | 0.59 | 0.00 | 0.63 | 0.00 | 0.70 |
| All-Lasso | 0.12 | 0.58 | 0.09 | 0.59 | 0.08 | 0.56 | 0.11 | 0.59 | 0.09 | 0.66 |
| All-Ridge | 0.11 | 0.59* | 0.09 | 0.60* | 0.09 | 0.56* | 0.12 | 0.59† | 0.14 | 0.65† |
| **All-RF** | **0.18** | **0.56†** | **0.15** | **0.57†** | **0.12** | **0.55†** | **0.21** | **0.56†** | **0.20** | **0.62†** |
| Pval-Ridge | 0.13 | 0.58† | 0.09 | 0.60* | 0.09 | 0.56* | 0.12 | 0.59† | 0.13 | 0.65† |
| Pval-Lasso | 0.14 | 0.57† | 0.11 | 0.59* | 0.10 | 0.56 | 0.09 | 0.60 | 0.08 | 0.67 |
| Pval-RF | 0.17 | 0.57† | 0.14 | 0.58† | 0.11 | 0.56† | 0.20 | 0.56† | 0.18 | 0.63† |
| PCA-Ridge | 0.12 | 0.58† | 0.09 | 0.60* | 0.09 | 0.56* | 0.12 | 0.59† | 0.14 | 0.65† |
| PCA-Lasso | 0.10 | 0.59 | 0.08 | 0.60 | 0.05 | 0.57 | 0.08 | 0.60 | 0.08 | 0.67 |
| PCA-RF | 0.14 | 0.57† | 0.10 | 0.59† | 0.10 | 0.56† | 0.13 | 0.59† | 0.15 | 0.64† |

*(Best result per variable shown in bold.)*

For personality variables, only extraversion and openness to experience were inferred significantly more accurately than the baseline-average model, with R² up to 0.27 for extraversion and 0.20 for openness — unsurprising given these were the personality variables with the highest inter-rater agreement and the most correlated nonverbal cues (Sections IV-E and VII). For context, Biel et al. obtained R² = 0.36 for extraversion and R² = 0.10 for openness in a video-blog dataset [10] — suggesting video blogs may be better suited for predicting extraversion, while video resumes achieved more accurate results for openness.

For hirability, all variables were inferred significantly more accurately than baseline, with R² up to 0.19 (overall impression), 0.15 (overall hirability), 0.12 (professional skills), 0.21 (social skills), and 0.20 (communication skills). Social and communication skills had the most accurate predictions and also the largest number of correlated cues (Section VII). Compared to hirability inference in employment interviews [33], R² values here were lower, but more statistically significant due to the much larger dataset — showcasing the benefit of large-scale data.

Random forest with no dimensionality reduction consistently yielded the most accurate results across methods; dimensionality reduction did not improve accuracy, explained by the relatively low original feature dimensionality (D = 92) compared to the number of data points.

Overall, results demonstrate the feasibility of automatically inferring social impressions from video resumes to a moderate degree, supporting the hypothesis that nonverbal behavior can be used to infer personality and hirability variables, despite high variance in quality and noisy features due to the error-prone extraction process. Some results align with recent literature on nonverbal analysis of social videos [10].

### B. Feature Group Analysis

To understand which cues were predictive of personality and hirability beyond the correlation analysis (Section VII), a feature-group analysis was conducted. Six feature groups were defined by nonverbal-behavior type: vocal, frontal face events, proximity, head motion, overall motion (WMEI), and video statistics. Each group was used individually as predictors in a regression task, using random forest with no dimensionality reduction (the consistently most accurate method from Section VIII-A).

**Table XI. Performance (R² and RMSE) for the Inference of Personality and Hirability Scores Using Different Feature Groups and Random Forest With No Dimensionality Reduction (*p < 10⁻³, †p < 10⁻⁴ for RMSE, p > 10⁻³ for values with no symbol; N = 882)**

*Personality variables (D = number of cues per group):*

| Feature group | D | Extra. R² | Extra. RMSE | Agree. R² | Agree. RMSE | Consc. R² | Consc. RMSE | Neuro. R² | Neuro. RMSE | Open. R² | Open. RMSE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline-Avg | – | 0.00 | 0.61 | 0.00 | 0.39 | 0.00 | 0.45 | 0.00 | 0.39 | 0.00 | 0.51 |
| Vocal | 33 | 0.17 | 0.56† | 0.02 | 0.39 | 0.03 | 0.44 | −0.02 | 0.40 | 0.10 | 0.49† |
| Frontal face events | 9 | 0.02 | 0.60 | −0.10 | 0.41 | −0.17 | 0.49 | −0.19 | 0.43 | −0.01 | 0.52 |
| Proximity | 8 | 0.11 | 0.58* | −0.09 | 0.41 | −0.08 | 0.47 | −0.10 | 0.41 | 0.06 | 0.50 |
| Head Motion | 24 | 0.08 | 0.59 | −0.05 | 0.40 | −0.07 | 0.47 | −0.06 | 0.40 | 0.08 | 0.49 |
| Ov. motion | 10 | 0.14 | 0.56† | −0.02 | 0.40 | −0.02 | 0.46 | −0.04 | 0.40 | 0.08 | 0.49 |
| Video Stats | 8 | 0.11 | 0.58† | −0.04 | 0.40 | −0.04 | 0.46 | −0.04 | 0.40 | 0.08 | 0.49 |
| **All-NVB** | 92 | **0.28** | **0.52†** | 0.05 | 0.38 | 0.03 | 0.44 | 0.00 | 0.39 | **0.20** | **0.46†** |

*Hirability variables:*

| Feature group | D | Ov.Impr. R² | Ov.Impr. RMSE | Ov.Hira. R² | Ov.Hira. RMSE | Pro.Sk. R² | Pro.Sk. RMSE | Soc.Sk. R² | Soc.Sk. RMSE | Comm.Sk. R² | Comm.Sk. RMSE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline-Avg | – | 0.00 | 0.62 | 0.00 | 0.62 | 0.00 | 0.59 | 0.00 | 0.63 | 0.00 | 0.70 |
| Vocal | 33 | 0.10 | 0.59† | 0.07 | 0.60 | 0.06 | 0.57 | 0.09 | 0.60* | 0.13 | 0.65† |
| Frontal face events | 9 | −0.08 | 0.65 | −0.08 | 0.65 | −0.06 | 0.61 | −0.03 | 0.64 | −0.06 | 0.72 |
| Proximity | 8 | −0.00 | 0.62 | −0.03 | 0.63 | −0.07 | 0.61 | 0.01 | 0.62 | −0.02 | 0.70 |
| Head Motion | 24 | 0.03 | 0.61 | 0.02 | 0.62 | −0.01 | 0.59 | 0.06 | 0.61 | 0.04 | 0.68 |
| Ov. motion | 10 | 0.04 | 0.61 | 0.03 | 0.61 | 0.03 | 0.58 | 0.09 | 0.60 | 0.04 | 0.68 |
| Video stats | 8 | 0.07 | 0.60 | 0.06 | 0.60 | 0.02 | 0.58 | 0.08 | 0.60 | 0.07 | 0.67 |
| **All-NVB** | 92 | **0.17** | **0.56†** | **0.15** | **0.57†** | **0.11** | **0.56†** | **0.20** | **0.56†** | **0.20** | **0.62†** |

Despite the low number of vocal cues correlated with personality/hirability variables (Section VII), the vocal feature group showed the highest predictive validity for all hirability variables and for extraversion and openness to experience — explaining 17% of the variance of extraversion alone (marginal for other variables). Similar results were previously found for video blogs, where vocal cues explained 31% of extraversion's variance [10]. The relatively large number of cues in the vocal group (D = 33) does not fully explain this: head motion (D = 24) had more cues correlated with most variables but showed poorer predictive validity. PCA on the feature groups showed that only 5 components were needed to explain 90% of variance for head motion, while 11 were needed for vocal cues — indicating greater intrinsic variety in the vocal group, which likely partly explains its higher predictive validity. Overall motion (WMEI) and basic video statistics also showed marginally good predictive validity (except for extraversion, where it was more significant).

Overall, combining all nonverbal cue groups yielded the best inference results for both personality and hirability variables — suggesting each feature group explains a different part of the variance, which adds up in combination.

---

## IX. Discussion

This section contextualizes the findings in relation to related work: Section IX-A compares online video resumes to face-to-face job interviews; Section IX-B compares results to those obtained on video blogs; Section IX-C discusses limitations and future work.

### A. Video Resumes Versus Job Interviews

From the job-seeker's standpoint, online video resumes and face-to-face employment interviews share the objective of making a good first impression to ultimately get hired. In both settings, the social constructs that matter most are those related to hirability, as they determine the outcome. Despite these similarities, video resumes differ from job interviews on three levels:

1. **No conversational partner.** Video resumes are not interactions as such. This lack of a partner affected results compared to job interviews [33], where speaking-turn-based cues were predictive of hirability ratings; here, speaking-activity cues had relatively low predictive validity, at least partly because of the absence of an interlocutor. Interviewer visual cues, found predictive in [33], could not be used at all in video resumes.
2. **Data quality.** Job-interview datasets [32], [33] were recorded in optimal laboratory settings, while online video resumes can include music, poor illumination, low-quality audio, high compression, low resolution, non-fixed cameras, poor framing, text overlays, textured backgrounds, multiple people, and unexpected behavior — likely affecting feature extraction and, in turn, inference results.
3. **Job-type diversity.** Unlike related datasets where all subjects applied for the same job (e.g., marketing [33]), online video resumes span many job types. This may affect the relationship between behavioral cues and hirability scores — expected behavior for a sales position differs from that of an engineering position. Such differences have been addressed via meta-analytic studies in psychology [24], but not, to the authors' knowledge, in computing. If the cue–construct relationship is conditioned by job type, aggregating multiple job types could level out some relationships; this deserves future investigation using the crowdsourced job-type annotations.

### B. Video Resumes Versus Video Blogs

Video resumes and conversational video blogs [10] share a similar setting: user-generated, one person delivering a spoken message in front of a camera, posted on platforms like YouTube — facing similar audio/video processing challenges and containing behavioral information. However, major differences exist in objectives, content, and communicator behavior. In video resumes, job-seekers aim clearly to make a good first impression to secure a face-to-face interview; video blogs have a broader scope (life documentary, daily interaction, e-learning, entertainment, marketing [10]). These differences likely affect the social constructs that come to viewers' minds.

Results show that obtaining good inter-rater agreement is less straightforward than in video blogs, for all personality dimensions except extraversion. It is well known in psychology that specific situations affect which traits and behaviors are elicited and/or visible to others [29]; one hypothesis for the low ICC values is that video resumes do not elicit the expression of several personality traits.

### C. Limitations and Future Work

One main limitation is the simplicity of the visual features used. A frontal-face detector was used as a proxy for looking at the camera, but this is a rather noisy estimate of visual attention, dependent on head positioning. Head-pose or gaze-estimation methods could address this, but applying such techniques to this type of video is a research problem beyond the scope of this paper — the potentially low overall quality of some video resumes (framing, resolution, lighting) is the main challenge for automated gaze/head-pose analysis.

Emotions, largely communicated through facial expressions [17], have been shown to play a role in first impressions in both job interviews [32] and video blogs [11]. Future work could analyze the predictive validity of facial expressions in video resumes, though low video quality and the fact that people are mostly speaking add complexity to extracting facial features such as smiles.

Another limitation is the low inter-rater agreement on some social dimensions from crowdsourced annotations (agreeableness, conscientiousness, neuroticism), limiting the validity of subsequent analyses. One option to address this would be to have human-resources professionals re-annotate a subset of the video resumes.

---

## X. Conclusion

This work analyzed the formation of personality and hirability impressions on conversational video resumes — to the authors' knowledge, the first computational study on video resumes, and the first to investigate them from a nonverbal standpoint.

A dataset of 939 conversational English-speaking video resumes hosted on YouTube was collected. Crowdsourced annotations of basic facts, demographics, perceived skills, and first impressions of hirability and personality were collected via Amazon Mechanical Turk; most variables were found reliable upon inter-rater agreement analysis — suggesting that HITs were conscientiously completed, and that annotating first impressions of job-related skills, hirability, and the personality traits of extraversion and openness to experience by unacquainted naïve judges is feasible. This is itself a positive result regarding the use of crowdsourcing to obtain impressions at scale. The personality variables of agreeableness, conscientiousness, and neuroticism had low inter-rater agreement, suggesting these traits were harder to rate in this setting. Demographic analysis showed job-seekers in the dataset were mainly young and applying for internship or junior positions, with demographics varying across job categories: the professional category was mainly young Indian males, while hospitality was dominated by Caucasians with an equal gender split — likely biased by the geographic origin of posts, to which YouTube does not give access.

A clustering analysis showed that perceived skills could be grouped into three high-level clusters: professional skills, communication skills, and social skills. Nonverbal cues were automatically extracted from the visual and audio modalities to obtain a feature representation of the video resumes. A correlation analysis between nonverbal cues and personality/hirability constructs found that head motion, looking turns, proximity, and overall motion were correlated with extraversion, openness to experience, social skills, and communication skills, whereas only proximity and head-motion cues were associated with overall hirability and overall impression. Several regression methods were then evaluated for inference of personality and hirability, demonstrating the feasibility of inferring hirability variables as well as extraversion and openness to experience, achieving R² results up to 27% in a proper cross-validation setting.

Several directions are proposed for future work:

1. Improving the accuracy of the nonverbal-cue extraction process despite the challenging nature of the video resumes.
2. Extracting more behavioral cues, such as facial expressions, true gaze, head nods, or verbal content, as well as non-behavioral cues such as the presence of music or changes of shots.
3. Performing other inference tasks, such as classification of job categories, or inference of hirability/personality conditioned on job category.
4. Comparing crowdsourced (naïve-rater) annotations with expert annotations (e.g., human-resources professionals) — such gold-standard annotations would allow assessment and comparison of the predictive validity of automatically extracted nonverbal cues versus crowdsourced annotations.

---

## Acknowledgment

The authors would like to thank Dr. Biel for the help he gave to the design and analysis of the experiment, as well as the crowdworkers for contributing their impressions.

---

## References

[1] "American Time Use Survey," U.S. Bureau Labor Statist., Washington, DC, USA, 2012. [Online]. Available: http://www.bls.gov/tus/tables/a4_1112.pdf

[2] "MIT speech feature extraction code," Media Lab, Massachusetts Inst. Technol., Cambridge, MA, USA, 2005. [Online]. Available: http://groupmedia.media.mit.edu/data.php

[3] "YouTube data API (v3)," [Online]. Available: https://developers.google.com/youtube/v3/

[4] N. Ambady and R. Rosenthal, "Thin slices of expressive behavior as predictors of interpersonal consequences: A meta-analysis," *Psychological Bull.*, vol. 111, no. 2, pp. 256–274, 1992.

[5] S. Basu, "Conversational scene analysis," Ph.D. dissertation, Dept. Elect. Eng. Comput. Sci., Massachusetts Inst. Technol., Cambridge, MA, USA, 2002.

[6] L. M. Batrinca, B. Lepri, N. Mana, and F. Pianesi, "Multimodal recognition of personality traits in human-computer collaborative tasks," in *Proc. 14th ACM Int. Conf. Multimodal Interaction*, 2012, pp. 39–46.

[7] L. M. Batrinca, N. Mana, B. Lepri, F. Pianesi, and N. Sebe, "Please, tell me about yourself: Automatic personality assessment using short self-presentations," in *Proc. 13th Int. Conf. Multimodal Interaction*, 2011, pp. 255–262.

[8] J.-I. Biel, O. Aran, and D. Gatica-Perez, "You are known by how you Vlog: Personality impressions and nonverbal behavior in YouTube," in *Proc. Int. Conf. Web Soc. Media*, 2011, pp. 446–449.

[9] J.-I. Biel and D. Gatica-Perez, "VlogSense: Conversational behavior and social attention in YouTube," *ACM Trans. Multimedia Comput., Commun. Appl.*, vol. 2, no. 3, pp. 1–20, 2010.

[10] J.-I. Biel and D. Gatica-Perez, "The YouTube lens: Crowdsourced personality impressions and audiovisual analysis of Vlogs," *IEEE Trans. Multimedia*, vol. 15, no. 1, pp. 41–55, Jan. 2013.

[11] J.-I. Biel, L. Teijeiro-Mosquera, and D. Gatica-Perez, "FaceTube: Predicting personality from facial expressions of emotion in online conversational video," in *Proc. 14th ACM Int. Conf. Multimodal Interaction*, 2012, pp. 53–56.

[12] J.-I. Biel, V. Tsiminaki, J. Dines, and D. Gatica-Perez, "Hi YouTube! Personality impressions and verbal content in social video," in *Proc. 15th ACM Int. Conf. Multimodal Interaction*, 2013, pp. 119–126.

[13] L. Breiman, "Random forests," *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001.

[14] J. R. Curhan and A. Pentland, "Thin slices of negotiation: Predicting outcomes from conversational dynamics within the first 5 minutes," *J. Appl. Psychol.*, vol. 92, no. 3, pp. 802–811, 2007.

[15] T. DeGroot and J. Gooty, "Can nonverbal cues be used to make meaningful personality attributions in employment interviews?" *Bus. Psychol.*, vol. 24, no. 2, pp. 179–192, 2009.

[16] A. Doyle, "Skills list for resumes," 2016. [Online]. Available: http://jobsearch.about.com/od/list/fl/list-of-skills-resume.htm

[17] P. Ekman, *Emotion in the Human Face*, 2nd ed. Cambridge, U.K.: Cambridge Univ. Press, 1982.

[18] J. L. Fleiss, B. Levin, and M. C. Paik, "The measurement of interrater agreement," in *Statistical Methods for Rates and Proportions*, 3rd ed. Hoboken, NJ, USA: Wiley, 2003, pp. 598–626.

[19] R. J. Forbes and P. R. Jackson, "Non-verbal behaviour and the outcome of selection interviews," *Occupational Psychol.*, vol. 53, no. 1, pp. 65–72, 1980.

[20] D. Gatica-Perez, "Automatic nonverbal analysis of social interaction in small groups: A review," *Image Vis. Comput.*, vol. 27, no. 12, pp. 1775–1787, 2009.

[21] S. Gosling, "A very brief measure of the big-five personality domains," *Res. Personality*, vol. 37, no. 6, pp. 504–528, 2003.

[22] S. D. Gosling, S. Gaddis, and S. Vazire, "Personality impressions based on facebook profiles," in *Proc. Int. Conf. Web Soc. Media*, 2007, pp. 1–4.

[23] A. M. F. Hiemstra, "Fairness in Paper and Video Resume Screening," Ph.D. dissertation, Dept. Org. Psychol., Erasmus Univ. Rotterdam, Rotterdam, Netherlands, 2013.

[24] A. I. Huffcut, J. M. Conway, P. L. Roth, and N. J. Stone, "Identification and meta-analytic assessment of psychological constructs measured in employment interviews," *J. Appl. Psychol.*, vol. 86, no. 5, pp. 897–913, 2001.

[25] A. S. Imada and M. D. Hakel, "Influence of nonverbal communication and rater proximity on impressions and decisions in simulated employment interviews," *Appl. Psychol.*, vol. 62, no. 3, pp. 295–300, 1977.

[26] D. B. Jayagopi, H. Hung, C. Yeo, and D. Gatica-Perez, "Modeling dominance in group conversations using nonverbal activity cues," *IEEE Trans. Audio, Speech, Language Process.*, vol. 17, no. 3, pp. 501–513, Mar. 2009.

[27] J. F. Kelly and E. H. O'Brien, "Using video resumes to teach deaf college students job search skills and improve their communication," *Amer. Ann. Deaf*, vol. 137, no. 5, pp. 404–410, 1992.

[28] K. J. Kemp, L. M. Bobbitt, M. B. Beauchamp, and E. A. Peyton, "Using one-minute video résumés as a screening tool for sales applicants," *Marketing Develop. Competitiveness*, vol. 7, no. 1, pp. 84–92, 2013.

[29] M. L. Knapp and J. A. Hall, *Nonverbal Communication in Human Interaction*, 7th ed. Belmont, CA, USA: Wadsworth, 2009.

[30] B. Lepri et al., "Connecting meeting behavior with extraversion—A systematic study," *IEEE Trans. Affective Comput.*, vol. 3, no. 4, pp. 443–455, Jan. 2012.

[31] S. P. Levine and R. S. Feldman, "Women and men's nonverbal behavior and self-monitoring in a job interview setting," *Appl. Human Resource Manage. Res.*, vol. 7, no. 1, pp. 1–14, 2002.

[32] I. Naim, M. I. Tanveer, D. Gildea, and M. E. Hoque, "Automated prediction and analysis of job interview performance: The role of what you say and how you say it," in *Proc. Int. Conf. Autom. Face Gesture Recog.*, 2015, pp. 1–6.

[33] L. S. Nguyen, D. Frauendorfer, M. S. Mast, and D. Gatica-Perez, "Hire me: Computational inference of hirability in employment interviews based on nonverbal behavior," *IEEE Trans. Multimedia*, vol. 16, no. 4, pp. 1018–1031, Jun. 2014.

[34] R. E. Nisbett and T. D. Wilson, "The halo effect: Evidence for unconscious alteration of judgments," *Personality Soc. Psychol.*, vol. 35, no. 4, pp. 250–256, 1977.

[35] F. Pianesi, N. Mana, A. Cappelletti, B. Lepri, and M. Zancanaro, "Multimodal recognition of personality traits in social interactions," in *Proc. 10th Int. Conf. Multimodal Interfaces*, 2008, pp. 53–60.

[36] C. Piotrowski and T. Armstrong, "Current recruitment and selection practices: A national survey of fortune 1000 firms," *North Amer. J. Psychol.*, vol. 8, no. 3, pp. 489–496, 2006.

[37] J. A. Rolls and M. Strenkowski, "Video technology: Resumes of the future," in *Proc. World Conf. Cooperative Edu.*, 1993, pp. 1–13.

[38] D. Sanchez-Cortes, O. Aran, M. S. Mast, and D. Gatica-Perez, "A nonverbal behavior approach to identify emergent leaders in small groups," *IEEE Trans. Multimedia*, vol. 14, no. 3, pp. 816–832, Jun. 2012.

[39] D. Sanchez-Cortes et al., "Inferring mood in ubiquitous conversational video," in *Proc. 12th Int. Conf. Mobile Ubiquitous Multimedia*, 2013, pp. 22–30.

[40] P. E. Shrout and J. L. Fleiss, "Intraclass correlations: Uses in assessing rater reliability," *Psychological Bull.*, vol. 86, no. 2, pp. 420–428, 1979.

[41] C. Smith, "By the numbers: 120 amazing LinkedIn statistics," 2016. [Online]. Available: http://expandedramblings.com/index.php/by-the-numbers-a-few-important-linkedin-stats/

[42] R. Tibshirani, "Regression shrinkage and selection via the lasso," *Roy. Statist. Soc.*, vol. 58, no. 1, pp. 267–288, 1996.

[43] P. Viola and M. Jones, "Rapid object detection using a boosted cascade of simple features," in *Proc. IEEE Comput. Soc. Conf. Comput. Vis. Pattern Recog.*, Dec. 2001, vol. 1, pp. I-511–I-518.

---

## Author Biographies

**Laurent Son Nguyen** *(photo description: a headshot of a young man with short dark hair and glasses, smiling, in a collared shirt)* received the Ph.D. degree in the automated analysis of human behavior in job interviews from École Polytechnique Fédérale de Lausanne, Lausanne, Switzerland, in 2015. He is a Postdoctoral Researcher with the Social Computing Group, Idiap Research Institute, Martigny, Switzerland. His research interests include using computational approaches to understand the formation of first impressions in face-to-face interactions, online videos, and social media images.

**Daniel Gatica-Perez** *(photo description: a headshot of a man with short dark hair and a beard/mustache, wearing glasses and a dark jacket)* is the Head of the Social Computing Group at the Idiap Research Institute, Martigny, Switzerland, and a Professeur Titulaire with the École Polytechnique Fédérale de Lausanne, Lausanne, Switzerland. His research interests include social computing, social media, ubiquitous computing, and crowdsourcing. Prof. Gatica-Perez has served as an Associate Editor of the *IEEE Transactions on Multimedia*.