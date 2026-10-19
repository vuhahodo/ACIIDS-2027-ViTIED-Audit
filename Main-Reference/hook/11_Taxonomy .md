---
title: '11_Taxonomy '
type: note
permalink: rivf-engagement-benchmark/main-reference/hook/11-taxonomy
---

# Slapping Cats, Bopping Heads, and Oreo Shakes: Understanding Indicators of Virality in TikTok Short Videos

**Chen Ling¹, Jeremy Blackburn², Emiliano De Cristofaro³, and Gianluca Stringhini¹**

¹Boston University, ²Binghamton University, ³University College London

*arXiv:2111.02452v1 [cs.CY] 3 Nov 2021*

---

## Abstract

Short videos have become one of the leading media used by younger generations to express themselves online and thus a driving force in shaping online culture. In this context, TikTok has emerged as a platform where viral videos are often posted first. In this paper, we study what elements of short videos posted on TikTok contribute to their virality. We apply a mixed-method approach to develop a codebook and identify important virality features. We do so vis-à-vis three research hypotheses; namely, that: 1) the video content, 2) TikTok's recommendation algorithm, and 3) the popularity of the video creator contribute to virality.

We collect and label a dataset of 400 TikTok videos and train classifiers to help us identify the features that influence virality the most. While the number of followers is the most powerful predictor, close-up and medium-shot scales also play an essential role. So does the lifespan of the video, the presence of text, and the point of view. Our research highlights the characteristics that distinguish viral from non-viral TikTok videos, laying the groundwork for developing additional approaches to create more engaging online content and proactively identify possibly risky content that is likely to reach a large audience.

---

## 1 Introduction

The ubiquity of mobile devices and their increased bandwidth allow larger and larger portions of the population to upload and stream videos anywhere, any time. This also enables short video platforms to become popular, especially among young adults. One such platform is TikTok, a social media app developed in China that allows users to upload short (up to one minute) videos. By early 2021, TikTok attracted 689 million users, with a global penetration estimated at 18% of global Internet users aged 16–64 [67].

Short video sharing platforms provide a completely different user experience than other kinds of social apps, as they no longer require prolonged attention from the viewer. They also allow content creators to express themselves more directly, leaving a stronger impression on the viewer. Consequently, social video-sharing apps have formed a novel ecosystem and have started shaping popular culture. According to TikTok [49], the top 10 most popular videos of 2020 attracted over 120 million likes. These videos feature the creator acting in front of the camera and/or sharing random moments from their life. For example, a video showing a man skateboarding home in the sunset attracted 12.7M likes, while a video making impressions of "that coworker you love to hate" during Zoom meetings, received 1M likes and amassed 2M followers to the account on TikTok. Despite the importance that viral short videos have in shaping popular culture, the research community does not have a good understanding of what elements in a short video may contribute to it going viral.

In this paper, we present the first attempt to fill this gap. We do so vis-à-vis three research hypotheses:

**(RH1) Content Elements.** Video content has an impact on the virality of short videos. For example, TikTok's famous dancing challenge attracts millions of users participating in this trend by recording a clip of their movement with music. Users are also attracted by videos featuring kittens and puppies [52].

**(RH2) Recommendation System.** Adding a trending hashtag in the video description helps short videos go viral. In other words, "exploiting" TikTok's recommendation algorithm might help make videos go viral. (Generic hashtags, including #fyp and #foryou, are added to video descriptions with the goal of featuring in the recommendation video stream.)

**(RH3) Creator's Profile.** The status of the creator affects the chances that a short video will go viral. TikTok provides verified badges for users as a blue checkmark on their profile page [72]. Popular creators on TikTok are also gaining extra visibility as they attract millions of followers.

**Methods.** We use a mixed-methods strategy. First, we gather videos (along with metadata) featuring popular hashtags on TikTok. These videos serve as a starting point to identify indicators that may impact a video's virality. More specifically, we consider the number of likes on a video as a measure of its virality. Then, we develop a codebook to characterize the indicators of virality along with our three research hypotheses and label 400 videos according to them. Finally, we train a classifier on this set of 400 videos to distinguish between viral and non-viral videos.

**Results.** Our analysis yields several interesting results:

1. We build machine learning models based on the features from our codebook and show that they can effectively distinguish between a short video that will go viral and one that will not. The best classifier, Logistic Regression, yields a 0.93 Area Under the ROC Curve (AUC).

2. Our classifiers allow us to identify the most important features that discriminate between viral and non-viral videos. The creator's popularity has the most substantial influence on the video's virality (RH3), while the scale and point of view of a video also play an essential role for virality (RH1); in particular, a close-up or medium-scale in a second-person view video helps in making videos go viral. In contrast to previous studies on image memes, we find that including text captions in videos helps with their virality (RH1). In addition, a video posted including a hashtag while that hashtag is trending has a higher chance to go viral (RH2).

3. Our model generalizes beyond the training dataset; our classifiers help characterize short TikTok videos that are posted on Twitter, as well as those published under the popular hashtag #fyp on TikTok. Classifiers trained on the TikTok platform's trending short videos data correctly predict the virality of random TikTok short videos shared on Twitter and the most viral videos on TikTok.

4. We provide examples to show that our features can help explain why specific short videos become popular while others experience a minimal distribution.

---

## 2 Background & Related Work

In this section, we introduce TikTok's affordances and how they influence how people use the platforms. We then review past research on the virality of online content. Finally, we discuss related work on measuring and characterizing videos posted online.

### 2.1 TikTok

Unlike first-generation social media, TikTok is designed to be mobile-centered. Although users can view videos using a browser, functions are limited, as comments are not accessible, and users cannot create a video through a non-mobile device. TikTok's user interface design is possibly the main driver in increasing user engagement [86]. When opening the app, users are taken to the Home page, where algorithmically selected – "For You" – videos play automatically; see Figure 1a. These are personalized feeds, and past viewing behavior influences the content displayed on the Home page. The user can then switch to the Following Tab to watch feeds from users that they actively follow.

Like other online social services, TikTok encourages creators to use hashtags to describe, categorize, and make their videos easy to find. The most popular hashtags over time represent the platform's most popular topics, which are displayed on the Discover page; see Figure 1b. On the Discover page, users can also search for hashtags and sounds. This page is the same for all TikTok users and is unaffected by their activity on the platform.

Memetic remixes are also encouraged on TikTok, which often become viral. We use a consistent meme definition in images and text as a piece of culture, typically with sarcastic or amusing undertones, which gains influence by being repeated, modified, and shared online [21, 40]. In less than a year, the most popular videos on TikTok have received over 50 million likes. For instance, a 15-second video where a girl just bops her head to Millie B's "M to the B" song, turning it into a TikTok sensation. This song has since been used in more than 5 million videos in a memetic manner.

With its rapid global expansion, TikTok elicits more than just entertainment. On the one hand, TikTok is dedicated to promoting positive outcomes. For instance, during the COVID-19 pandemic, they encouraged the use of masks and provided users with authoritative information and guidelines [24]; they also teamed up with scientists to create the hashtags #scienceathome and #learnonTikTok and promote the platform's educational benefits [84]. On the other hand, TikTok has often been criticized over privacy [50], hate speech [77], censorship [46], and cyberbullying [6] issues. Inappropriate marketing strategies are also allegedly used in promoting e-cigarettes [22], e.g., by portraying underage youth using them [69].

> **[Hình 1 — Mô tả]:** Ba ảnh chụp màn hình giao diện ứng dụng TikTok, mặt người trong ảnh được làm mờ vì lý do riêng tư.
> - **(a) Trang Video:** Hiển thị một video đang phát (một con chuột lang đội mũ sinh nhật), với các nút tương tác (like, bình luận, chia sẻ) ở bên phải, phần mô tả và hashtag (`#stitch with`, `#birthdaycake`, `#beantheguineapig`, v.v.) ở dưới cùng.
> - **(b) Trang Discover (Khám phá):** Hiển thị thanh tìm kiếm ở trên, banner "diverse voices", và danh sách các hashtag thịnh hành (ví dụ `#GiveThanksNotPranks`, `#YesClean`) kèm số lượt xem và ảnh thumbnail video liên quan; thanh điều hướng dưới cùng có các mục Home, Discover, nút quay video, Inbox, Me.
> - **(c) Trang kết quả tìm kiếm hashtag:** Hiển thị hashtag `#GiveThanksNotPranks` với số lượt xem (288.6K views), nút "Add to Favorites", đoạn mô tả ngắn, và lưới các video thumbnail liên quan đến hashtag đó.

### 2.2 Virality

Marketing and psychology studies find that entertainment, socializing, convenience, status, information seeking, and structure are why people like online content [3]. Affiliation, which refers to the human need to belong and form relationships, may promote the sharing of online content [10]. People share different forms of content on social media to encourage others to connect with them and interact with others [25]. Research in psychology finds that a high physiological arousal status, i.e., excitement, panic, etc., makes people more likely to share online information [11]. Marketing studies make a similar finding that virality is partially driven by physiological arousal [12], and that emotions generated by the content of advertisements influence its virality [47].

Researchers find that the characteristics of online virality depend on the type of online content. For textual content, previous studies show that the success of online textual content depends on timing, the social network structure of the account posting it, randomness, and many other factors [18, 78]. Other research finds that textual content might become viral simply because it evokes a higher physiological arousal [12].

For image content, visual elements, including their aesthetic composition and catchy subjects, impact their virality. A close-up of a character's facial expression attracts more attention than those larger-scale images with other subjects [40].

For video content, previous research finds that the popularity of Twitch live streamers improves the prediction of relative growth in viewers [48]. Studies on YouTube find that the recommendation algorithm [83] as well as in-links and fan base [35] contribute to a video's popularity. Broxton et al. [15] show that a higher number of shares does not imply a higher number of views.

Rizoiu et al. [60] use Hawkes Intensity Process (HIP) models to assess videos under promotion in terms of their popularity growth per unit of promotion and the time it takes to launch such effects. Another study [75] finds a link between a high number of views on YouTube and a rapid spread of the video link on Twitter, demonstrating that user engagement in third-party communities has excellent cross-platform prediction capabilities. Researchers also investigate YouTube video view count as an indicator of virality from an epidemiological standpoint, demonstrating that attention dynamics follow similar patterns as infection rates [9]. Finally, Wu et al. [82] find that the average fraction of a YouTube video watched by users is more stable over time than popularity, which varies over time and is influenced by external promotions.

In this paper, we use the number of likes that a video receives compared to all other videos containing the same hashtag as a proxy for its virality. This is mainly because other potential numbers, including the number of shares and views, are not available for every video. In addition, TikTok's swiping design for switching between videos may cause a bias in the number of views, as videos start playing automatically, but users might not watch the video completely.

### 2.3 Understanding Video Content

Previous work has studied video content along multiple axes. Research on YouTube has studied its effectiveness as an educational resource for teachers and students [65]. Online video education achieves positive outcomes not only limited to traditional courses, e.g., STEM teaching [54], music [61], physical education [58], but also for teenager-specific educations, like sex [32] and drug education [42], as well as professional training, including anatomy [31], nursing training [41], etc.

Another line of work has focused on the advertisements implemented in online videos. Previous studies on marketing confirm the prevalence and effectiveness of promotion for products like beauty, fashion [64], tourism [59], and higher education [57]. Research on YouTube Kids shows that advertising is disguised as other content to reach that target audience as one of the marketing strategies [7].

In addition to exploring how online videos are used to pursue educational progress and commercial interests, researchers have examined the social issues and political impact of online videos. Political campaigns migrate from traditional television spots to online video platforms. Prior work suggests that, although the same audience watches online and offline political advertisements, online video advertisements are more likely to be shared [13].

Researchers have studied the use of online videos to promote public health. For example, videos on YouTube represent a vast source to educate the viewer to eat healthier with different emphasize [85]. Studies on vaccination decision-making show that most videos hold a positive stance, but anti-vaccine videos are the most liked and shared [19].

Prior work has also focused on malicious activities by analyzing user and video features to detect content that promotes hate, extremism [1], violence [27], etc., or violating privacy [2].

---

## 3 Dataset

As mentioned, users find interesting videos on the Discover page; this allows them to search and explore the vast amount of content available on TikTok, and more specifically, popular videos, hashtags, creators, and sponsored content [73].

We visit the Discover page daily, between March 11 and April 11, 2021, and collect the 63 hashtags that appear there. As TikTok allows searching for videos with a specific hashtag and viewing the most popular results according to its algorithm, we then collect a list of videos that appear in searches for these 63 hashtags. The hashtag search returns a limited number of videos. This seems to depend on the actual query, but most queries generate around 1,800 videos (it is not clear how this limit is defined [45]). The popularity of the videos may play a role in the stream of videos resulting from the hashtag search; see Figure 1c. The popularity of the hashtags may also impact the number of videos that we are able to retrieve, as TikTok only returns a fixed number of videos per query. The collection process produces 103,587 videos.

As we are interested in finding hashtags that contain both viral and non-viral videos, we remove those that only contain popular videos with 100 likes or more. This yields a dataset of 28,342 videos from 20 hashtags.

Following the same approach as previous work on characterizing virality [40], we label the 10 videos that attract the most likes from a hashtag as viral, and the 10 videos that receive the least likes from a hashtag as non-viral. In total, we consider 400 videos for further analysis. These videos serve as a basis to study our research hypotheses.

**Ethical and Privacy Considerations.** Our study only uses publicly available information and entails no interaction with human subjects. Therefore, this work is not considered human subjects research by the IRB at our institution. Nonetheless, there are important ethical considerations to be made when analyzing social media data. For instance, as human faces appear in our dataset, there might be risks to TikTok users, e.g., attracting unwanted attention. To mitigate this, we blur faces in all video examples. We also apply standard ethical guidelines, including only reporting data in the aggregate and not attempting to deanonymize online users [34].

---

## 4 Codebook

In this section, we develop a codebook to guide the annotation process for our datasets with the goal of understanding indicators to make a short video go viral. We follow a similar methodology as done in recent research on image meme virality [40]. More precisely, we followed three steps: 1) Three researchers independently screened our dataset and produce initial codes using thematic coding [14]. 2) We then discussed these initial codes using a subset of the dataset and agreed on the codebook by comparing agreement, see Table 2. 3) The first author annotated the rest of our dataset.

Inspired by previous research and by the affordances of the TikTok platform (see Section 2), we propose that viral videos should follow similar aesthetic properties as viral image memes [40]. At the same time, we consider the effect of the recommendation system and of the popularity of the creator on the virality of a video. We identify a number of elements (Features) that are potentially characteristic of short video's virality and that can help us answer our three research hypotheses:

**RH1 Content Elements:** Our first hypothesis is that the elements of the video content have an effect on the likelihood of its virality. Research in human vision suggests that the viewer's attention tends to be attracted by faces [16]. In particular, by faces of characters on a close-up scale with less text [40]. Emotions are also found to increase users' engagement in watching a video [37]. In addition, short videos in first-person perspective and various styles (e.g., focusing on characters in medium or small shots, conveying positive or negative emotions, etc.) may receive more likes.

**RH2 Recommendation System:** We argue that users frequently try to promote their videos by utilizing TikTok's recommendation system. To this end, creators publish their videos including the hashtags that are trending on the Discover Page. We also find that creators sometimes also add additional, unrelated hashtags to promote their videos.

**RH3 Creator Profile:** Finally, the creator's profile may influence their videos' virality. TikTok provides a verified badge for users [72], and popular creators have obviously more followers than average users. We hypothesize that the creator's relationship with the platform impacts their video's virality.

### 4.1 RH1: Content Elements

We posit that, to some extent, the content of a short video determines its virality [20, 23, 40]. Viewers may be more engaged when special themes are featured, i.e., disabled people thriving to shine, gorgeous pups roaming around the park, or babies gazing at their parents. Additionally, when making a short video, the way the content is presented, as well as the point of view, are all critical considerations.

**F.1 Type of subject.** The types of subjects that can be depicted in a video include scenes, people, animals, or objects. A new movie genre, desktop film, which uses screen recording to treat the computer screen as both a camera lens and a canvas, is the other popular format in short videos [79], too. TikTok creators record their screen to share live gaming, news podcasts, or their digital life. Looking at the 400 videos in our dataset, we identify four types of subjects appearing in them: object, character, scenes, and screen recording. More precisely, we characterize subjects as follows:

- **"Object"** refers to a material thing that can be seen and touched, like a table, a bottle, a building, or even a celestial body.
- **"Character"** refers to people, animals, or anthropomorphized objects, such as cartoon characters.
- We categorize a subject as **"scene"** when the situation or activity depicted in a video is its main focus, instead of it being on the single characters or objects depicted in it.
- **"Screen recording"** includes screen captures of video games, news, TV shows, etc [53].

Previous research showed that including special characters in online content elicits empathy and engagement in the viewers [5, 52, 63]. As such, we identify the following features representing the characters in a video:

- Young child and infants, who have not matured sufficiently to speak as fluently as creators.
- Person with a disability, i.e., people who have a physical disability, autism spectrum disorder, intellectual disability, mental health conditions, etc.
- Pet, i.e., puppies, kittens, other animals appear as a character in the video.

**F.2 Scale.** Research in human vision showed that the viewer's gaze is biased towards the center of a scene (i.e., center bias) [16, 56, 70]. We hypothesize that a video that is a close up of a subject will facilitate viewer focus on the salient part of the video and therefore catch their attention, while a large scale scene in which it is hard to identify the part to focus on might fail in attracting the viewer's attention. To investigate how these aspects might affect the virality of a video, we consider its scale, which takes into account how the main subject is put in relation to the layout of the remaining elements of the video. Most short videos are consistent in scale. Based on the definitions of shots used in film studies [8, 74], we define three scales for videos: close up, medium shot, and long shot.

**F.3 Point of View.** A first-person perspective provides a more immersive experience while also increasing social presence and entertainment value [43]. First-person view videos on a short video platform, on the other hand, may have shaking cameras, uninteresting, or out-of-focus subjects. By facing directly towards the audience, a second-person view is a more stable and convenient way to create high-quality content as well as promote the personal brand. We consider the following points of view in our codebook:

- **First-person view:** a representation of what the creator sees [71]. For one of the popular subjects on TikTok: pets, we regard most of the videos shot by its owner and label them as the first-person view, unless an explicit clue of other viewpoints, for example, facing the camera with its owner, or being recorded by CCTV.
- **Second-person view:** the character is talking to the viewer in front of the camera [51]. TikTok videos are mostly created by a second-person view, with the creator talking or dancing in front of the audience back on the camera.
- **Third-person view:** The story about "them." The viewer has a limited point of view presents the action from the perspective of an ideal observer [71].

**F.4 Text.** TikTok allows creators to add text on video for guiding viewers. Some creators also add text to attract more followers. We posit that the text on the video helps better illustrate its idea.

**F.5 Emotion Experience.** Humorous and persuasive messages can significantly increase the sense of presence and subsequently facilitate message recall [66, 76]. Past research showed that the effectiveness of amusing video advertisements relates to people's happiness [37]. We propose that videos elicit a stronger emotional response, increasing user engagement and causing them to *like* the video.

> **[Hình 2 — Mô tả]:** Biểu đồ đường thể hiện hàm phân phối tích lũy (CDF) của "thời gian sống" (lifespan) của video, trục hoành là "Date Duration to 2021-04-12" theo thang log (từ 10⁰ đến 10³ ngày), trục tung là CDF từ 0.0 đến 1.0. Đường cong tăng nhanh ở giai đoạn đầu (dưới 10² ngày) rồi tiệm cận 1.0, cho thấy phần lớn video trong tập dữ liệu được tạo trong khoảng thời gian gần đây (85% video được tạo trong vòng chưa đầy 100 ngày).

**F.6 Style.** TikTok is known for videos that include lip-syncing, dance routines, comedy skits, life-sharing shows, and make-up tutorials [29]. There are different styles for users to create a video with a certain hashtag. Style types are listed but not limited as follows:

- **Duets:** duets enable users to remix other people's videos. Someone may, for example, upload a video of them swinging their arms around. Other TikTok users can then take that video and add themselves executing a similar activity.
- **Cringe:** cringe refers to someone performing awkwardly or embarrassingly despite striving to perform seriously. The creator takes the most embarrassing videos and makes reaction videos out of them.
- **Challenges:** challenges refers to the creators who create films aiming to perform the same thing. For example, dancing challenges.

The same style creates memetic effects by linking videos together and allowing them to cross over with one another [4]. We believe that the creator's usage of a different style from the others may harm the virality of the video.

### 4.2 RH2: Recommendation System

We suggest that video creators leverage the recommendation system to make their content go viral. Creators choose the appropriate time to publish their videos. More specifically, creators use hashtags that are currently trending or have proven popular in the category [36]. We go over each feature regarding this RH in detail.

**F.7 Lifespan.** Lifespan refers to the time that has passed since a video was posted on TikTok. Studies in viral information propagation indicate that online events that go viral are likely to do so shortly after they are posted [26].

We suggest the videos created with the majority of other videos originated from the same hashtag search can take advantage of promotion of the hashtag on the Discover page. From the distribution of lifespan on TikTok, see Figure 2, we find 85% of videos in our dataset are created within less than 100 days. We propose videos posted from January 1 until April 11, 2021, are at the prime of their lifespan and can take advantage of video promotion on TikTok.

**F.8 Hashtag.** On TikTok, hashtags are crucial to users to locate videos and join conversations they are interested in. From the analysis of hashtag frequency (see Table 1), we find there are two types of hashtags that are not directly related to videos: 1) generic hashtags that are believed to influence the recommendation algorithm, and 2) unrelated hashtags that are added to exploit trending topics and make the video go viral.

The first type are the most popular generic hashtags on TikTok, including "foryou," "fyp," "xyzbca," etc. [17, 44]. These hashtags have no actual meaning, but are thought to be part of a TikTok curation algorithm, which creator wishes to enhance a video's exposure in the "For You" list, which is where users spend the majority of their time, and that visibility may propel the video to immediate viral fame. The other type are the trending hashtags, which are displayed on the Discover page and appear in our hashtag collection. We consider the creators who "hijack" such hashtags to be looking for a boost in the visibility of their video.

> **[Bảng 1 — Mô tả]:** Bảng hai cột liệt kê các hashtag phổ biến.
> - **Cột trái (Hashtag / Tần suất):** Các hashtag xuất hiện nhiều nhất trong tập dữ liệu (tính đến tháng 3/2021), gồm: `#fyp*` (20K), `#foryou*` (8.5K), `#foryoupage*` (6K), `#defrosting` (5K), `#homebusiness` (4.6K), `#sidetable` (4.6K), `#viral*` (4.5K), `#90saesthetic` (4K), `#colorblast` (4K), `#psychoedelicclown` (3.8K), `#flipcard` (3.7K), `#competitvegaming` (3.7K), `#ufosky` (2.6K), `#parati*` (2.4K). Các hashtag có dấu `*` là hashtag phổ biến chung của TikTok và không nằm trong tập hashtag được thu thập.
> - **Cột phải (Hashtag / Số lượt xem):** Các hashtag được xem nhiều nhất trên TikTok theo báo cáo năm 2021, gồm: `#fyp` (9.2T lượt xem), `#foryou` (7.4T), `#foryoupage` (5.2T), `#viral` (2.7T), `#tiktok` (1.5T), `#funny` (857B), `#tiktokindia` (814B), `#comedy` (792B), `#foryourpage` (572B), `#love` (433B), `#like` (272B), `#dance` (267B), `#viralvideo` (237B), `#featureme` (233B).

### 4.3 RH3: Creator's Profile

We posit that particularly popular accounts are more likely to see their content go viral. This RH, which represents the creator's relationship with the platform and other TikTok users, includes the number of followers and their verified status.

**F.9 Verified creator.** A blue checkmark next to the account's name indicates that TikTok has confirmed that the account belongs to the user it represents [72]. Celebrities, non-profits, or official brand pages are often verified creators on TikTok. According to TikTok, several factors are taken into account to grant a verified badge: authenticity, uniqueness, and engagement are mentioned in the official guidelines [72].

**F.10 Popular creator.** Previous research [28, 39] on TikTok, Instagram, and Twitter used the number of followers and engagement rates as a starting point to identify a Popular creator (for example, at least 10,000 followers and an engagement rate above 10%, which means at least 1,000 likes, comments, or shares per post on average for a Popular creator with 10,000 followers). Based on the distribution of followers and high engagement of the TikTok platform, we define a Popular creator as a creator with at least 10,000 followers. A Popular creator is not always a verified creator.

---

## 5 Labeling

While some of the features from our codebook can be processed automatically (specifically, F.7 Lifespan, F.8 Hashtag, F.9 Verified creator, and F.10 Popular creator), others are more nuanced and require human labeling. Therefore, we manually code the remaining features: F.1 Subject, F.2 Scale, F.3 Point of view, F.4 Text, F.5 Emotion Experience, and F.6 Style. Although computer vision research [33, 55, 81] could in theory help identify subjects in the video, these features are highly subjective; overall, it would be difficult for an automated approach to label them correctly and consistently. All features are coded in a binary way, making it easier for the annotators to agree on, except for F.2 Scale and F.3 Point of view, which include three exclusionary codes.

The labeling was conducted by three authors of this paper who have extensive experience with online communities in general and memetic remixes. A subset of 20 randomly selected videos was used to calculate agreement, more precisely, 10 viral videos and 10 non-viral ones from different hashtag searches.

We reach a generally high score in agreement, as reported in Table 2. The table reports Fleiss' Kappa score, which ranges from 0 to 1 (0 indicates no agreement and 1 perfect agreement). Four of the six labels have an almost perfect agreement (score above 0.8). Only two labels fall below the threshold of perfect agreement and have substantial agreement (score between 0.6 and 0.8); specifically, F.5 Emotion Experience, and F.6 Style. Although our codebook has a definition for it, the perception of emotion is quite subjective, and different annotators can label the same video as emotional or not, and this reduces the agreement between annotators. Similarly, different perceptions of a video's style compared to other videos with the same hashtag create disagreements. After establishing that the features in the codebook achieved high agreement between expert annotators, the first author annotated the rest of the videos.

> **[Bảng 2 — Mô tả]:** Bảng "Agreement between annotators" (Độ đồng thuận giữa các người gán nhãn), gồm 2 cột: Feature (Đặc trưng) và Kappa (chỉ số Fleiss' Kappa).
> | Feature | Kappa |
> |---|---|
> | F.1 Subject | 0.89 |
> | F.2 Scale | 0.89 |
> | F.3 Point of View | 0.81 |
> | F.4 Text | 0.89 |
> | F.5 Emotion Experience | 0.69 |
> | F.6 Style | 0.63 |

---

## 6 Modeling Indicators of (Short Videos) Virality

After identifying potential indicators of virality in short videos, we are interested in understanding if the features in our codebook are indeed able to discriminate between viral and non-viral TikTok videos. To this end, we train several classifiers and find that the trained models can achieve high performance (up to 0.93 AUC). We then analyze the most important features in our models, with the goal of understanding which elements in a video contribute the most to its virality. Finally, we investigate whether the models trained on our label dataset generalize to other types of TikTok videos, like the ones posted on Twitter or that appear on the Home page as selected "For You" videos.

### 6.1 Classification

To build the machine learning models, we use the ten features described in Section 4. We experiment with five different classifiers: Random Forest [38], Support Vector Machines (SVM) [68], Logistic Regression [30], Gaussian Bayesian [80], and Decision Trees [62].

For each classifier, we take the annotated set of 400 short videos and perform 10-fold cross-validation; i.e., we randomly divide the dataset into ten sets and use nine for training and one for testing. We repeat this process 10 times and calculate the average Area Under the ROC Curve (AUC) as well as precision, recall, and F1-score. The results are reported in Table 3. Overall, all classifiers achieve good results on our labeled dataset, with Logistic Regression achieving the best performance (AUC=0.93).

We also look at the impact of each RH in isolation; see the last three rows in Table 3. The features in RH3 (Creator's profile) have the best performance. The Random Forest classifier achieves an AUC of 0.86, suggesting that the popularity of a user on TikTok has an impact on their video's virality. The features in RH1 (Content element) also lead to good prediction. Decision Tree yields an AUC of 0.81, confirming that the content of a video can influence a video's virality. The features in RH2 (Recommendation System) have the lowest AUC among the three RHs, as low as 0.71. In fact, the accuracy obtained on these features is also quite low (0.56), suggesting that they are not a good predictor of a video's virality.

> **[Bảng 3 — Mô tả]:** Bảng "Performance of all classifiers and best performance classifiers for each Research Hypothesis" (Hiệu năng của tất cả các bộ phân loại, và bộ phân loại tốt nhất cho mỗi giả thuyết nghiên cứu), gồm các cột: Classifier, AUC, F1-score, Precision, Recall, Accuracy.
> | Classifier | AUC | F1-score | Precision | Recall | Accuracy |
> |---|---|---|---|---|---|
> | Logistic Regression | 0.93 | 0.88 | 0.88 | 0.88 | 0.83 |
> | SVM | 0.92 | 0.90 | 0.90 | 0.90 | 0.83 |
> | Decision tree | 0.90 | 0.88 | 0.88 | 0.88 | 0.84 |
> | Gaussian Bayesian | 0.89 | 0.80 | 0.80 | 0.80 | 0.77 |
> | Random Forest | 0.89 | 0.85 | 0.85 | 0.85 | 0.79 |
> | Decision Tree (RH1) | 0.81 | 0.65 | 0.78 | 0.78 | 0.78 |
> | Random Forest (RH2) | 0.71 | 0.56 | 0.68 | 0.68 | 0.68 |
> | Random Forest (RH3) | 0.86 | 0.83 | 0.85 | 0.85 | 0.85 |

### 6.2 Feature Analysis

Next, we analyze what features contribute the most to determine if a TikTok video will go viral or not. To this end, we perform a feature analysis of the best-performing classifier (Logistic Regression) to identify indicators of virality (or non-virality). The top five features discovered by this model are discussed below.

1. **Popular creator:** The most important feature is whether or not its creator is popular. Short videos uploaded by a creator with 10,000 or more followers have a higher chance of going viral. This trait is found in 90% of viral short videos in our dataset, but just 24% of non-viral ones.

2. **Scale:** The second most significant element is the scale of the video. While a close-up or a medium-shot scale does not seem to affect virality in either direction (with 64% and 54% of the viral and non-viral videos in our dataset presenting a close-up scale, 35% of the viral videos in our dataset present this feature, while only 29% of the non-viral ones), we find that videos that use a large shot scale are less likely to be viral (17% of the non-viral memes present this feature, while only 1% of the viral ones). This matches previous studies on image memes [40] suggesting that highly viral memes are more likely to use a close-up or medium-shot scale.

3. **Lifespan:** The Logistic Regression classifier recognizes the lifespan in which a video stays on the platform as a key attribute. Though the majority of TikTok videos are created recently, 98% of viral short videos are at the prime of their lifespan, while 85% of non-viral ones are too old to be seen.

4. **Text:** Whether or not the video contains text also has an impact on its virality. In comparison to 67% of viral videos, 30% of non-viral videos have text to guide viewers. This is in contrast with the conclusion of previous studies, which found that text impedes virality in image memes [40].

5. **Point of View:** We find that the point of view of a video impacts its chances to go viral. 70% of viral short videos are shot in the second point of view, whereas only 21% are shot in the first point of view; for non-viral short videos, these percentages are 60% and 28%, respectively.

### 6.3 Short Videos on Twitter and #fyp

Our findings show that our codebook can characterize indicators of virality on a dataset of trending short videos that appeared on TikTok's Discover page. A key question is whether these results generalize beyond the Discover page to other videos posted on the platform. To answer this question, we look at whether the indicators discovered by our model can predict the virality of random TikTok videos uploaded on Twitter and the most popular TikTok videos.

To this end, we collect TikTok videos from two sources. First, we collect 50 TikTok videos posted on Twitter between March 11th and April 11th, 2021. These videos are randomly sampled from the TikTok links that appeared in the 1% Twitter Streaming API during that period. Next, we collect the top 20 viral short videos that appeared when querying the #fyp hashtag on April 11, 2021. According to TikTok, this hashtag drew over 10 trillion views in total, see Table 1. #fyp is an abbreviation for "For Your Page," which refers to the personalized Home page (based on user activity). We then apply the same criterion discussed in Section 3 to determine the virality of these videos. In total, we have 48 viral videos and 22 non-viral videos.

We then follow the same annotation process that we used for our ground truth of 400 videos on these 70 videos. Note that we are unable to annotate F.6 Style based on Twitter-sourced TikTok videos because, as discussed in Section 5, we need to compare the video with the other videos with the same hashtag. Finally, we run the classifiers trained on our ground truth on this new dataset of 70 videos. Our classifiers correctly predict all viral and non-viral TikTok short videos. This suggests that our indicators can generalize beyond our training dataset and can indeed characterize the virality of any TikTok video.

---

## 7 Case Studies

In this section we provide an analysis of a viral and non-viral TikTok video identified by our approach.

### 7.1 A viral video example

On March 12th, 2021, a popular pet account with 6.9 million followers posted a brief video of the owner and her cat. In the video, a lady raises her cat, facing the camera in a second-person view, and tries to teach her cat to say syllables like "Mom." This video received 6.8 million likes on TikTok, making it viral. It is shot in the second person perspective, with the character's face tightly framed in a close-up scale. The creator added text on the video to guide viewers to follow the conversation. This video was created during the period when some of the hashtags attached with the video were promoted on the "Discover" page, i.e., #AthletesofTikTok, #Defrosting, etc. Other popular generic hashtags, like "#fyp," "#foryou," "#foryoupage," "#trending," are included, possibly to increase visibility of the video. Although the account has a large number of followers, the account is unverified by TikTok. However, this large follower base constitutes a substantial potential reach for the video. At the time we collected this video, it was ranked first under the hashtag event #AthletesofTikTok.

This viral video meets all the top five features in predicting a video's virality as discussed in Section 6.2. First, the video is created by a popular creator with 6.9 million followers. Second, the subject of the video is tightly framed in the video in a small scale shot. Third, the video includes several hashtags while those hashtags were trending, including #AthletesofTikTok and #Defrosting. Fourth, the creator added text on the video to guide viewers to understand what she is saying to her cat. Fifth, the video is in a second point of view, where the creator and her cat are facing the camera, talking to the viewers. Our approach correctly models these indicators of virality.

### 7.2 A non-viral video example

A 15-second video of defrosting a truck posted on February 12th, 2019 received 28 likes over two years until we collected its metadata. The video was created by an account with 1,799 followers. In comparison to popular accounts with over 10,000 followers, this account has a limited impact and cannot reach a large number of TikTok users. The creator put several related hashtags in the description, for example "#ifyourcoldtherecold," "#defrosting," "#lovemyheatedshop," etc. None of these hashtags were promoted on the "Discover" page at the time the video was published. In the video, the creator shot his truck from the rear to the front; more precisely, on a chilly winter day, the video shows the creator's truck while defrosting. The video is only 15 seconds long and the video quality is low. The camera moves in such a quick way that viewers can hardly get a good look at the truck on the screen. No text is guiding the viewers to understand the video's subject, too.

This video is categorized as a non-viral video for receiving only a small number of likes. It does not possess four out of five top features identified by our model, which help promote virality. First, the creator of this video does not have enough followers to qualify as a popular creator. Second, this video was published in 2019, and none of its hashtags were trending at that time. Third, there is no text attached to lead viewers to follow the video's subject. Though this video is shot on a medium scale from the first point of view, the shaking camera makes the video very vague. Our model correctly predicts this video as non-viral.

---

## 8 Discussion & Conclusion

In this paper, we studied what elements in short videos posted on TikTok contribute to their virality. We focused on different elements of the videos, based both on previous studies in viral content and TikTok's platform design, and identified several elements as features that may impact the video's virality.

We focused on the videos that received the most and least likes from the result of the hashtag search, and used the likes that a video receives as a proxy for its virality. We then relied on a mixed-method approach to develop a codebook that depicts the indicators of virality in short videos, and trained classifiers to investigate whether these indicators can successfully predict if a video will go viral. The best performance classifier, Logistic Regression, achieves an AUC of 0.93, indicating that it can successfully distinguish between viral and non-viral videos. We also generalized our model to the #fyp hashtag and short videos on Twitter, and showed that our classifiers correctly predict all videos.

Overall, our results show that the number of followers is the most reliable indicator of a video's virality; a creator with over 10,000 followers is more likely to make a viral video than the others. Moreover, close-up or medium-shot videos using a second point of view are more common among viral videos. In contrast to previous studies on image memes, text does not impede video's virality but rather facilitates it. Finally, videos created recently are more likely to go viral.

**Design Implications.** Our work provides a first look at what indicators contribute to the virality of short videos on TikTok. These findings have clear implications with respect to marketing and campaigning and could be used by activists or advertisers to deliver more effective messaging. In recent years, traditional marketing methods are being phased out in favor of creator-centric strategies; not only on TikTok, but on other media-oriented services like Instagram and YouTube as well.

Our work sheds light on the indicators of virality in TikTok videos. It should come as no surprise that a creator's number of followers is the most important factor in making a video viral. However, how a video is shot also influences its chances of going viral. From the second point of view, it is easier to get a clean, steady shot.

We also found that emotion has little bearing on the virality of a video, which is consistent with marketing research: basic emotions (sadness, anger, surprise, fear, and disgust) do not predict the viewer's reaction to an ad or its effectiveness [37]. Another interesting finding is that common practices thought to improve the chances of content going viral, like hashtag stuffing, do not seem to have much of an effect on virality on TikTok.

Alas, the observations made in this paper could be used by malicious actors to make unwanted content become more convincing and spread further (e.g., spam, fraud, conspiracies). On the other hand, online services like TikTok could also use our insights to develop more effective moderation techniques. For example, an automated system could rank videos by their likelihood of going viral, and allow TikTok to direct moderation resources to these videos first. After all, the videos that are likely to reach a wider audience are the ones that have the potential of causing the most harm, especially when dealing with fraud or misinformation.

As for hashtag stuffing, which is often used by content creators to increase the popularity of their videos, we note that simple heuristics could be used to detect and limit this phenomenon, even though it does not seem to have a particular effect on virality.

**Limitations & Future Work.** Naturally, our work is not without limitations. First, since TikTok does not expose an API to allow researchers to access their content, we had to rely on their search functionality to identify suitable videos for our study. This might potentially lead to a bias, in the sense that mostly popular videos are returned, in particular in relation to popular hashtags. Since TikTok does not release details on how their recommendation algorithm works, it is not possible to quantify this bias.

Second, while we identify viral and non-viral videos based on thresholds of their number of likes, virality is a spectrum. While our results work well in characterizing videos that go viral from those almost never shared, they may not be as clear-cut in determining indicators of virality for videos that somewhat fall in the middle.

In future work, we plan to investigate how users engage with viral and non-viral videos. For example, how are viral videos discussed on social media when they are re-shared? What kind of comments do viral and non-viral videos attract? Can we predict what videos will receive positive comments, and which ones will be targeted by hate speech? Answering these questions will require both advancements in the theoretical framework developed for this paper as well as overcoming the engineering challenges involved with automated large-scale data collection on TikTok.

**Acknowledgments.** This work was supported by the National Science Foundation under grants CNS-1942610, IIS-2046590, CNS-2114407, and CNS-2114411, and by the Hariri Institute for Computing at Boston University.

---

## References

[1] S. Agarwal and A. Sureka. A focused crawler for mining hate and extremism promoting videos on YouTube. In *HyperText*, 2014.

[2] N. Aggarwal, S. Agrawal, and A. Sureka. Mining YouTube metadata for detecting privacy invading harassment and misdemeanor videos. In *PST*, 2014.

[3] J. Ahlse, F. Nilsson, and N. Sandström. It's time to TikTok: Exploring Generation Z's motivations to participate in #Challenges, 2020.

[4] J. Alexander. Your guide to using tiktok. https://www.theverge.com/2019/4/2/18201898/tiktok-guide-for-you-challenge-creator-trend-algorithm-privacy, 2019.

[5] T. Alloway, R. Runac, M. Quershi, and G. Kemp. Is Facebook linked to selfishness? Investigating the relationships among social media use, empathy, and narcissism. *Social Networking*, 2014, 2014.

[6] K. E. Anderson. Getting acquainted with social networks and apps: it is time to talk about TikTok. *Library Hi Tech News*, 2020.

[7] C. S. Araújo, G. Magno, W. Meira, V. Almeida, P. Hartung, and D. Doneda. Characterizing videos, audience and advertising in YouTube channels for kids. In *SocInfo*, 2017.

[8] D. Arijon. *Grammar of the film language*. Silman-James Press, 1991.

[9] C. Bauckhage, F. Hadiji, and K. Kersting. How viral are viral videos? In *ICWSM*, 2015.

[10] R. F. Baumeister and M. R. Leary. The need to belong: desire for interpersonal attachments as a fundamental human motivation. *Psychological Bulletin*, 117(3), 1995.

[11] J. Berger. Arousal increases social transmission of information. *Psychological Science*, 22(7), 2011.

[12] J. Berger and K. L. Milkman. What makes online content viral? *Journal of marketing research*, 49(2), 2012.

[13] P. Borah, E. Fowler, and T. N. Ridout. Television vs. YouTube: political advertising in the 2012 presidential election. *Journal of Information Technology & Politics*, 15(3), 2018.

[14] V. Braun and V. Clarke. Using thematic analysis in psychology. *Qualitative Research in Psychology*, 3(2), 2006.

[15] T. Broxton, Y. Interian, J. Vaver, and M. Wattenhofer. Catching a viral video. *Journal of Intelligent Information Systems*, 40(2), 2013.

[16] G. T. Buswell. *How people look at pictures: a study of the psychology and perception in art*. Univ. Chicago Press, 1935.

[17] Capital FM. Why Do People Comment 'FYP' On TikTok & What Does It Mean? https://www.capitalfm.com/features/tiktok-why-does-fyp-for-your-page-mean-do/, 2020.

[18] D. Centola. The spread of behavior in an online social network experiment. *Science*, 329(5996), 2010.

[19] L. Covolo, E. Ceretti, C. Passeri, M. Boletti, and U. Gelatti. What arguments on vaccinations run through YouTube videos in Italy? A content analysis. *Human vaccines & immunotherapeutics*, 13(7), 2017.

[20] D. Crovitz and C. Moran. Analyzing Disruptive Memes in an Age of International Interference. *English Journal*, 109(4), 2020.

[21] P. Davison. The language of internet memes. *The Social Media Reader*, 2012.

[22] C. Delnevo, D. P. Giovenco, and M. Hrywna. Rapid proliferation of illegal pod-mod disposable e-cigarettes. *Tobacco control*, 29(e1), 2020.

[23] M. J. Dupuis and A. Williams. The Spread of Disinformation on the Web: An Examination of Memes on Social Networking. In *IEEE SmartWorld*, 2019.

[24] M. Eghtesadi and A. Florea. Facebook, Instagram, Reddit and TikTok: a proposal for health authorities to integrate popular social media platforms in contingency planning amid a global pandemic outbreak. *Canadian Journal of Public Health*, 111, 2020.

[25] N. B. Ellison, C. Steinfield, and C. Lampe. The benefits of Facebook "friends:" Social capital and college students' use of online social network sites. *Journal of Computer-Mediated Communication*, 12(4), 2007.

[26] M. Freeman, J. McVittie, I. Sivak, and J. Wu. Viral information propagation in the Digg online social network. *Physica A: Statistical Mechanics and its Applications*, 415, 2014.

[27] T. Giannakopoulos, A. Pikrakis, and S. Theodoridis. A multimodal approach to violence detection in video sharing sites. In *CVPR*, 2010.

[28] M. Haenlein, E. Anadol, T. Farnsworth, H. Hugo, J. Hunichen, and D. Welte. Navigating the New Era of Influencer Marketing: How to be Successful on Instagram, TikTok, & Co. *California Management Review*, 63(1), 2020.

[29] C. Hayes, K. Stott, K. J. Lamb, and G. A. Hurst. "Making Every Second Count": Utilizing TikTok and Systems Thinking to Facilitate Scientific Public Engagement and Contextualization of Chemistry at Home, 2020.

[30] D. W. Hosmer Jr, S. Lemeshow, and R. X. Sturdivant. *Applied Logistic Regression*. John Wiley & Sons, 2013.

[31] A. A. Jaffar. YouTube: An emerging tool in anatomy education. *Anatomical sciences education*, 5(3), 2012.

[32] J. Johnston. Subscribing to sex edutainment: Sex education, online video, and the YouTube star. *Television & New Media*, 18(1), 2017.

[33] K. Kavukcuoglu, P. Sermanet, Y.-L. Boureau, K. Gregor, M. Mathieu, Y. Cun, et al. Learning convolutional feature hierarchies for visual recognition. *Advances in neural information processing systems*, 23, 2010.

[34] E. Kenneally and D. Dittrich. The menlo report: Ethical principles guiding information and communication technology research. *SSRN 2445102*, 2012.

[35] G. F. Khan and S. Vong. Virality over YouTube: an empirical analysis. *Internet research*, 2014.

[36] V. I. Knowledge. *The TikTok Strategy: Using AI Platforms to Take Over the World*. 2019.

[37] P. Lewinski, M. L. Fransen, and E. S. Tan. Predicting advertising effectiveness by facial expressions in response to amusing persuasive stimuli. *Journal of Neuroscience, Psychology, and Economics*, 7(1), 2014.

[38] A. Liaw, M. Wiener, et al. Classification and regression by randomForest. *R news*, 2(3), 2002.

[39] K. H. Lim and A. Datta. Following the follower: Detecting communities with common interests on twitter. In *Proceedings of the 23rd ACM conference on Hypertext and social media*, pages 317–318, 2012.

[40] C. Ling, I. AbuHilal, J. Blackburn, E. De Cristofaro, S. Zannettou, and G. Stringhini. Dissecting the Meme Magic: Understanding Indicators of Virality in Image Memes. *CSCW*, 2021.

[41] R. Logan. Using YouTube in perioperative nursing education. *AORN journal*, 95(4), 2012.

[42] P. Manning. YouTube, 'drug videos' and drugs education. *Drugs: education, prevention and policy*, 20(2), 2013.

[43] M. K. Maredia, B. Reyes, M. N. Ba, C. L. Dabire, B. Pittendrigh, and J. Bello-Bravo. Can mobile phone-based animated videos induce learning and technology adoption among low-literate farmers? A field experiment in Burkina Faso. *Information Technology for Development*, 24(3), 2018.

[44] Mau. THE MOST POPULAR 33 TIKTOK HASHTAGS 2021. https://www.edigitalagency.com.au/tiktok/the-most-popular-tiktok-hashtags/, 2021.

[45] J. C. Medina Serrano, O. Papakyriakopoulos, and S. Hegelich. Dancing to the partisan beat: a first analysis of political communication on TikTok. In *WebSci*, 2020.

[46] E. Melin. China's sharp power through TikTok: A case study of how China can use sharp power through TikTok. Master's thesis, Linnaeus University, 2021.

[47] K. Nelson-Field, E. Riebe, and K. Newstead. The emotions that drive viral video. *Australasian Marketing Journal*, 21(4), 2013.

[48] R. Netzorg, L. Arnett, A. Chaintreau, and E. Wu. PopFactor: Live-Streamer Behavior and Popularity. *arXiv:1812.03379*, 2018.

[49] T. Newsroom. The Year on TikTok: Top 100. https://newsroom.tiktok.com/en-us/the-year-on-tiktok-top-100, 2020.

[50] A. Neyaz, A. Kumar, S. Krishnan, J. Placker, and Q. Liu. Security, privacy and steganographic analysis of FaceApp and TikTok. *International Journal of Computer Science and Security*, 14(2), 2020.

[51] E. Ng, D. Xiang, H. Joo, and K. Grauman. You2me: Inferring body pose in egocentric video via first and second person interactions. In *CVPR*, 2020.

[52] R. O'Meara. Do cats know they rule YouTube? Surveillance and the pleasures of cat videos. *M/C Journal*, 17(2), 2014.

[53] J. E. Opfer and S. A. Gelman. Development of the animate-inanimate distinction. *The Wiley-Blackwell handbook of childhood cognitive development*, 2, 2011.

[54] W. O. Otchie, M. Pedaste, E. Bardone, and I.-A. Chounta. Can YouTube videos facilitate teaching and learning of STEM subjects in high schools? *Bulletin of the Technical Committee on Learning Technology*, 20(1), 2020.

[55] S. N. Parizi, J. G. Oberlin, and P. F. Felzenszwalb. Reconfigurable models for scene recognition. In *CVPR*, 2012.

[56] D. Parkhurst and E. Niebur. Scene content selected by active vision. *Spatial vision*, 16(2), 2003.

[57] H.-H. Pham, K. Farrell, H.-M. Vu, and Q. H. Vuong. Using YouTube videos to promote universities: a content analysis. *Technics Technologies Education Management*, 12(1), 2017.

[58] M. Quennerstedt. PE on YouTube–investigating participation in physical education practice. *Physical Education and Sport Pedagogy*, 18(1), 2013.

[59] S. Reino and B. Hay. The use of YouTube as a tourism marketing tool. In *Annual Travel & Tourism Research Association Conference*, 2011.

[60] M.-A. Rizoiu and L. X. Xie. Online popularity under promotion: Viral potential, forecasting, and the economics of time. In *ICWSM*, 2017.

[61] T. E. Rudolph and J. Frankel. *YouTube in music education*. Hal Leonard Corporation, 2009.

[62] S. R. Safavian and D. Landgrebe. A survey of decision tree classifier methodology. *IEEE transactions on systems, man, and cybernetics*, 21(3), 1991.

[63] A. D. Santoso. Social media campaigns on disability awareness: A content analysis of official government Twitter accounts. *Life Span and Disability*, 22, 2019.

[64] C. Schwemmer and S. Ziewiecki. Social media sellout: The increasing role of product promotion on YouTube. *Social Media+Society*, 4(3), 2018.

[65] P. Sherer and T. Shea. Using online video to support student learning and engagement. *College Teaching*, 59(2), 2011.

[66] P. Skalski, R. Tamborini, E. Glazer, and S. Smith. Effects of humor on presence and recall of persuasive messages. *Communication Quarterly*, 57(2), 2009.

[67] L. Sun, H. Zhang, S. Zhang, and J. Luo. Content-based Analysis of the Cultural Differences between TikTok and Douyin. *arXiv:2011.01414*, 2020.

[68] J. A. Suykens and J. Vandewalle. Least squares support vector machine classifiers. *Neural processing letters*, 9(3), 1999.

[69] A. S. Tan and E. Weinreich. #PuffBar: how do top videos on TikTok portray Puff Bars? *Tobacco Control*, 2020.

[70] B. W. Tatler. The central fixation bias in scene viewing: Selecting an optimal viewing position independently of motor biases and image feature distributions. *Journal of vision*, 7(14), 2007.

[71] L. N. Taylor, L. N. Taylor, and T. P. Acknowledgments. Video games: Perspective, point-of-view, and immersion. Technical report, University of Florida, 2002.

[72] TikTok. How to tell if an account is verified on TikTok. https://newsroom.tiktok.com/en-us/how-to-tell-if-an-account-is-verified-on-tiktok, 2019.

[73] TikTok. TikTok's discover and search. https://support.tiktok.com/en/using-tiktok/exploring-videos/discover-and-search, 2021.

[74] I. Tsingalis, N. Vretos, N. Nikolaidis, and I. Pitas. Svm-based shot type classification of movie content. In *Mediterranean Electrotechnical Conference*, 2012.

[75] D. Vallet, S. Berkovsky, S. Ardon, A. Mahanti, and M. A. Kafaar. Characterizing and predicting viral-and-popular video content. In *CIKM*, 2015.

[76] Y. Wang. Humor and camera view on mobile short-form video apps influence user experience and technology-adoption intent, an example of TikTok (DouYin). *Computers in Human Behavior*, 110, 2020.

[77] G. Weimann and N. Masri. Research note: spreading hate on TikTok. *Studies in Conflict & Terrorism*, 2020.

[78] L. Weng, A. Flammini, A. Vespignani, and F. Menczer. Competition among memes in a world with limited attention. *Scientific reports*, 2(1), 2012.

[79] Wikipedia. Computer screen film. https://en.wikipedia.org/wiki/Computer_screen_film, 2021.

[80] C. K. Williams and D. Barber. Bayesian classification with Gaussian processes. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 20(12), 1998.

[81] J. Wu, Y. Yu, C. Huang, and K. Yu. Deep multiple instance learning for image classification and auto-annotation. In *CVPR*, 2015.

[82] S. Wu, M.-A. Rizoiu, and L. Xie. Beyond views: Measuring and predicting engagement in online videos. In *ICWSM*, 2018.

[83] S. Wu, M.-A. Rizoiu, and L. Xie. Estimating attention flow in online video networks. *CSCW*, 3, 2019.

[84] J. Zeng, M. S. Schäfer, and J. Allgaier. Reposting "Till Albert Einstein Is TikTok Famous": The Memetic Construction of Science on TikTok. *International Journal of Communication*, 15:32, 2021.

[85] X. Zhang, K. Baker, S. Pember, and K. Bissell. Persuading me to eat healthy: a content analysis of YouTube public service announcements grounded in the health belief model. *Southern Communication Journal*, 82(1), 2017.

[86] D. Zulli and D. J. Zulli. Extending the Internet meme: Conceptualizing technological mimesis and imitation publics on the TikTok platform. *New Media & Society*, 2020.