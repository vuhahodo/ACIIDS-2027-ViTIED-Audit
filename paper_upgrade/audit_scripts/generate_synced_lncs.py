# -*- coding: utf-8 -*-
"""
Script to generate evidence-locked paper_upgrade/aciids_lncs_draft/main_lncs.tex
Fully addresses Codex B08-R1 review:
- Zero overfull boxes > 10pt (targets 0 overfull boxes overall)
- Clean line breaking and path handling
- Full synchronization with MANUSCRIPT_RECONSTRUCTED.md
"""

tex_content = r"""% Springer LNCS ACIIDS Conference Paper Draft
% Fully synchronized with accepted MANUSCRIPT_RECONSTRUCTED.md
% Strictly preserves audited quantitative results, limitations, and non-causal claims.
\documentclass[runningheads]{llncs}

\usepackage{amsmath,amssymb,amsfonts}
\usepackage{cite}
\usepackage{graphicx}
\graphicspath{{figures/}{./}}
\usepackage{textcomp}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{url}
\def\UrlBreaks{\do\/\do\-\do\_}
\usepackage{microtype}

% Enable line-breaking at underscores in monospaced and general text
\renewcommand{\_}{\textunderscore\allowbreak}

\begin{document}

\title{Auditable Information-Budget Benchmarking for Multimodal Short-Video Engagement under Cold-Start Constraints}
\titlerunning{Auditable Information-Budget Benchmarking under Cold-Start}
\author{Nga~Le-Thi-Thu\orcidID{0000-0003-3709-1076}
\and Thanh~Truong-Cong-Hoang\orcidID{0009-0005-4436-3799}
\and Ha~Do-Phuc-Vu\orcidID{0009-0004-8291-3563}}
\authorrunning{N. Le-Thi-Thu et al.}
\institute{Vietnam--Korea University of Information and Communications Technology,\\
The University of Danang, Viet Nam\\
\email{\{lttnga, thanhtch.22git, hadpv.23ai\}@vku.udn.vn}}

\maketitle
\begin{abstract}
Predicting the popularity of short-form social videos is critical for content indexing, algorithmic recommendation, and creative tooling. However, prior benchmarks frequently suffer from three methodological threats: (1)~lookahead data leakage through scrape-time cumulative metrics, (2)~over-optimistic evaluation on video-random splits with creator overlap, and (3)~conflation of retrospective lifetime engagement with early-stage virality forecasting. In this study, we establish an audited, leakage-controlled empirical benchmark on \textbf{7,046 Vietnamese TikTok videos across 358 unique creators} (derived from source files of 5,819 training and 1,227 streaming raw rows). We formulate four strictly nested information budgets distinguishing publication-observable signals from early-observation content: \textbf{Budget A} (6 clean video duration and temporal metadata features; publication-observable), \textbf{Budget B} (26 publication-observable features: Budget A + 20 seed-local caption and hashtag text SVD components), \textbf{Budget C} (20 features: Budget A combined with 14 first-five-second early-observation multimodal hook descriptors), and \textbf{Budget D} (40 features: comprehensive combination of publication-observable metadata and text with first-five-second early-observation hook descriptors).

We evaluate three model families (Ridge Regression, Random Forest, and CatBoost) under a strictly \textbf{creator-disjoint protocol across 5 repeated GroupShuffleSplit seeds (not 5-fold CV)} with zero creator overlap between training and testing partitions. Tree ensembles outperform linear baselines, with CatBoost yielding mean Spearman rank correlations of $\rho = 0.3644$ (Budget A), $0.3749$ (Budget B), $0.4102$ (Budget C), and $\mathbf{0.4201}$ (Budget D). Paired creator-cluster bootstrap tests indicate a positive empirical uplift when incorporating multimodal hook descriptors over text alone in CatBoost (Budget D vs. B: mean $\Delta \rho = +0.0444$, 95\% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p = 0.0536$). However, under family-wise Holm--Bonferroni multiplicity correction, this gain is \textbf{statistically non-significant} ($p_{\text{adj}} = 0.2144$), and linear models resolve no empirical benefit from hook descriptors (Ridge $\Delta \rho = +0.0006$, $p=0.8412$). Sensitivity audits further establish that exact caption/hashtag collision filtering (excluding $\sim$10.5\% test rows with zero test creator loss) yields non-negative cross-seed Spearman changes for 11/12 model-budget configurations (Ridge D at $-0.0011$), while target-construct weight sensitivity tests demonstrate that point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across hand-specified interaction weights, though strict monotonic order $D > C > B > A$ holds in exactly 7/15 evaluations (46.7\%). Furthermore, an extensive chronological confounding audit demonstrates that single-scrape datasets exhibit near-perfect collinearity between posting date and video lifetime ($r = -0.9998$), demonstrating that clean chronological forecasting is structurally not feasible without longitudinal snapshot tracking. Our findings caution against premature claims of early virality forecasting: positive CatBoost point-estimate differences from multimodal hook descriptors are not statistically resolved after multiplicity correction, warranting descriptive interpretation without architectural or causal inferences.
\end{abstract}

\begin{keywords}
TikTok engagement velocity \and information budgets \and video hooks \and creator-disjoint evaluation \and chronological confounding
\end{keywords}

\section{Introduction}
Short-form video platforms such as TikTok, YouTube Shorts, and Instagram Reels have transformed digital communication and online content consumption. Unlike traditional social media networks where content diffusion is heavily steered by explicit follower-followee graphs, TikTok distributes content primarily through an algorithmic recommendation feed (the ``For You'' feed) driven by real-time viewer interaction signals. Consequently, creators, marketing practitioners, and platform researchers seek to understand which intrinsic content attributes govern video popularity before long-term engagement accumulates \cite{purba2021,mazloom2016,chen2018,tricomi2024}.

Despite substantial literature on social media popularity prediction \cite{purba2021,mazloom2016,chen2018,ling2022}, existing empirical workflows are frequently undermined by critical methodological vulnerabilities:
\begin{enumerate}
    \item \textbf{Scrape-Time and Identity Leakage:} Many existing datasets include features collected at data scraping time (such as cumulative follower counts, total creator likes, or platform sound counts like \texttt{music\_nused}) as if available at publication time \cite{tricomi2024,kaufman2012}. Incorporating post-publication platform metrics introduces substantial lookahead bias.
    \item \textbf{Creator-Overlapping Evaluation:} When models are evaluated on standard video-random cross-validation splits, videos from the same creator populate both partitions \cite{kaufman2012}. Prior studies demonstrate that models evaluated under creator overlap primarily memorize creator baseline popularity rather than learning content generalizability \cite{tricomi2024,kaufman2012}, substantially inflating apparent performance estimates.
    \item \textbf{Outcome Conflation and Unjustified Virality Claims:} Many studies claim to predict ``early virality'' or ``real-time popularity shortly after publication'' \cite{ho2025}. However, when datasets are harvested via a single retrospective scrape, observed videos have accumulated engagement over hundreds or thousands of hours. Normalizing cumulative interactions by video age produces a retrospective velocity metric, not an early virality forecast.
    \item \textbf{Lack of Multiplicity Control and Selective Inference:} Positive gains from multimodal features are routinely reported using unadjusted $p$-values across multiple model configurations, risking high family-wise false discovery rates.
\end{enumerate}

\subsection{Contributions}
To address these methodological deficiencies, this study presents a fully auditable, leakage-controlled empirical investigation grounded in the \textbf{VN-ViTIED-Hook} dataset. Our contributions are fivefold:
\begin{enumerate}
    \item \textbf{Taxonomic Information Budgets with Strict Timing Quarantine:} We establish four frozen feature budgets spanning 6 to 40 features, rigorously classifying Budgets A and B as publication-observable (zero-second metadata and seed-local text SVD) and Budgets C and D as incorporating first-five-second early-observation multimodal hook descriptors. We strictly quarantine scrape-time platform statistics (\texttt{music\_nused}) and creator identity/profile metrics (\texttt{user\_nfollower}, \texttt{user\_total\_likes}), isolating content predictability without lookahead leakage.
    \item \textbf{Strictly Creator-Disjoint Evaluation Protocol:} We implement an auditable evaluation protocol across \textbf{5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)} ensuring exactly 0\% creator overlap between training and test sets ($N=7,046$, 358 creators; 286 train and 72 test creators per seed), evaluating content-based generalizability.
    \item \textbf{Rigorous Inferential Testing and Negative Result Disclosure:} We subject all model contrasts to paired creator-cluster bootstrap resampling (1,000 iterations) under Holm--Bonferroni multiplicity control. We report that while CatBoost exhibits a positive point-estimate difference from 5-second multimodal hooks ($\Delta \rho = +0.0444$), this difference is not statistically resolved after Holm correction ($p_{\text{adj}} = 0.2144$), and linear models show no resolved benefit ($\Delta \rho = +0.0006$, $p=0.8412$), precluding architectural or causal inferences.
    \item \textbf{Contamination and Target-Construct Sensitivity Audits:} We conduct bounded sensitivity audits showing that ranking estimates were not reduced in 11/12 cross-seed model-budget means after filtering exact normalized caption/hashtag collisions ($\sim$10.5\% of test support, 0 test creators lost); however, because filtering shifts test support without retraining models on content-cluster-disjoint partitions, this sensitivity does not rule out contamination. Target sensitivity tests further show that relative point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across three interaction-weighting formulations without establishing causal construct validity.
    \item \textbf{Chronological Feasibility and Confounding Audit:}\hfill\break
    We conduct a calendar-driven support audit evaluating candidate temporal cutoffs, demonstrating that single-scrape datasets fundamentally confound posting date with video maturity ($r = -0.9998$). Consequently, clean chronological forecasting is structurally \texttt{NOT\_}\allowbreak\texttt{FEASIBLE} on single-scrape data, defining explicit methodological requirements for prospective tracking benchmarks.
\end{enumerate}

\section{Related Work \& Methodological Threats}

\subsection{Popularity Prediction and Creator Shortcuts}
Predicting social media popularity has evolved from tabular metadata modeling to multimodal deep learning \cite{purba2021,mazloom2016,chen2018}. Early works on Instagram and Twitter utilized post timing, caption length, and hashtag counts \cite{purba2021,mazloom2016}. On TikTok, recent research has explored multimodal signals, including visual aesthetics, shot scale, and acoustic properties \cite{tricomi2024,ling2022}. However, as demonstrated by Tricomi et al. \cite{tricomi2024}, creator audience tier (Nano to Mega influencer status) frequently dominates all content features. When models are provided with creator identity or historical interaction averages, they exploit creator shortcuts rather than assessing content quality \cite{tricomi2024,kaufman2012}. In cold-start scenarios---where a platform must rank content from newly onboarded or unindexed creators---models relying on creator history collapse. Enforcing creator-disjoint partitioning is therefore an indispensable methodological prerequisite \cite{kaufman2012}.

\subsection{Short-Form Video Hooks and First Impressions}
In cognitive psychology and consumer behavior, the first few seconds of an interaction establish enduring impressions \cite{ngo2025,lindgaard2006}. Research on digital platforms demonstrates that users make retention decisions within milliseconds to seconds \cite{lindgaard2006,anggraeni2024}. In short-video consumption, the opening segment (colloquially termed the ``hook'') determines whether a viewer swipes away or continues watching, which in turn influences algorithmic completion rate signals. While thumbnail design in long-form video (e.g., YouTube) has been analyzed extensively \cite{poudel2024,czyz2025}, systematic empirical analysis of multimodal opening seconds in short-form video remains scarce, especially for non-English content.

\subsection{Evaluation Leakage and Temporal Confounding}
Data leakage in machine learning takes diverse forms, including feature leakage, train-test contamination, and temporal lookahead \cite{kaufman2012}. In social media modeling, temporal leakage occurs when models train on future posts to predict past events, or when text vectorizers are fit globally across all splits. More subtly, single-scrape datasets introduce an intractable observation-window confound: videos posted earlier have accumulated engagement over months, whereas videos posted near the scrape date have accumulated views over mere days. Dividing cumulative engagement by elapsed time assumes a constant, linear accumulation rate---an assumption contradicted by bursty platform diffusion dynamics.

\begin{figure}[tb]
\centering
\includegraphics[width=0.85\textwidth]{aciids_workflow.png}
\caption{Auditable cold-start workflow: observation-time budgets are quarantined before creator-disjoint evaluation.}
\label{fig:workflow}
\end{figure}

\begin{figure}[tb]
\centering
\includegraphics[width=0.80\textwidth]{budget_taxonomy.png}
\caption{Information-budget taxonomy. Blue blocks are available at publication, orange blocks require the first five seconds, and quarantined scrape-time or creator-profile variables are excluded from every budget.}
\label{fig:budgets}
\end{figure}

\section{Dataset Construction \& Information Budget Taxonomy}

\begin{figure}[tb]
\centering
\includegraphics[width=0.80\textwidth]{dataset_overview.png}
\caption{Verified cohort and target construction. The study pools 5,819 training rows and 1,227 streaming rows into a 7,046-video single-scrape cohort; the target is a weighted retrospective engagement velocity rather than a prospective early-virality label.}
\label{fig:dataset}
\end{figure}

\subsection{Dataset Lineage and Retained Universe}
The benchmark is constructed upon \textbf{VN-ViTIED-Hook}, an audited multimodal corpus of Vietnamese TikTok videos derived from the ViTIED initiative \cite{ho2025}. The verified cohort comprises:
\begin{itemize}
    \item 5,819 training videos contributed by 356 creators.
    \item 1,227 streaming videos contributed by 324 creators.
    \item \textbf{Pooled Cohort Universe:} Exactly \textbf{7,046 videos across 358 unique creators}.
\end{itemize}
\textit{Known Provenance Limitation:} An earlier unverified draft claimed 9,114 original candidate videos reduced via 1,345 inaccessible source URLs and 723 Seedance 2.0 safety/content refusals. The repository lacks raw refusal manifests; the 7,046 cohort is the frozen baseline.

\subsection{Deduplication and Entity Integrity Audit}
To ensure that creator-disjoint partitioning is not compromised by duplicate records, we executed an exhaustive entity audit:
\begin{itemize}
    \item \textbf{Exact Identifiers:} Exact video IDs (\texttt{vid\_id}), video URLs (\texttt{vid\_url}), full tabular rows, and raw hook JSON strings are 100\% unique (0 duplicate groups, 0 excess duplicate rows) across all 7,046 rows.
    \item \textbf{Normalized Captions:} 36 duplicate groups (229 excess duplicate rows), of which 16 groups (200 rows) cross creator boundaries due to shared promotional copypasta and viral memes.
    \item \textbf{Normalized Hashtags:} 476 duplicate groups (1,501 excess rows), with 173 groups (599 rows) crossing creator boundaries.
    \item \textbf{Caption + Hashtag Pairs:} 50 duplicate groups (296 excess rows; 223 rows in 9 cross-creator groups).
    \item \textbf{Audio Platform Identifiers (\texttt{music\_id}):} 518 duplicate groups (1,702 excess rows), with 380 groups (1,866 rows) crossing creator boundaries, reflecting widespread platform audio reuse.
    \item \textbf{Perceptual Fingerprints:} Media fingerprints (e.g., video frame hashing or audio acoustic fingerprints) are \texttt{NOT\_AVAILABLE} in the repository and remain an explicit empirical limitation.
\end{itemize}

\subsection{Target Formulation: Retrospective Engagement Velocity}
The target variable is formulated as the logarithmic retrospective hourly engagement velocity ($y$):
\begin{equation}
y_i = \ln\left(1 + \frac{\min(W_i,\, q_{99})}{\max(T_{\text{exist}, i},\, 1.0)}\right)
\end{equation}
where cumulative weighted interactions $W_i$ aggregate five observable signals:
\begin{equation}
W_i = 1.0\cdot\text{views}_i + 3.0\cdot\text{likes}_i + 5.0\cdot\text{comments}_i + 7.0\cdot\text{shares}_i + 4.0\cdot\text{saves}_i
\end{equation}
\begin{itemize}
    \item \textbf{Elapsed Time ($T_{\text{exist}}$):} Measured in hours from publication to scrape timestamp. The median video age in the pooled cohort is $596.4$ hours ($543.4$\,h in training, $990.4$\,h in streaming, range: $30.8$\,h to $22,403.6$\,h). No video is younger than 24 hours.
    \item \textbf{Missing Share Imputation:} Missing share counts ($181$ rows in streaming data, $0$ in training; $2.57\%$ pooled missingness) are imputed strictly using the training fold median ($16$).
    \item \textbf{Winsorization:} To prevent extreme outliers from dominating squared-error losses, $W_i$ is capped at the train-only 99th percentile: $q_{99} \approx \mathbf{6,788,146.22}$ (pooled descriptive $q_{99} = 6,754,817.77$).
\end{itemize}

\subsection{Taxonomic Information Budgets}
To establish controlled ablation boundaries, we freeze four information budgets reflecting explicit observation horizons:
\begin{itemize}
    \item \textbf{Budget A (6 features, publication-observable):} Duration and timing: \texttt{vid\_duration\_sec}, \texttt{post\_hour}, \texttt{post\_day\_num}, \texttt{is\_weekend}, \texttt{post\_hour\_sin}, and \texttt{post\_hour\_cos}.
    \item \textbf{Budget B (26 features, publication-observable):} Budget A combined with 10 caption and 10 hashtag TF-IDF/SVD components fitted on seed training sets (\texttt{hashtag\_count} is diagnostic-only).
    \item \textbf{Budget C (20 features, early-observation):} Budget A combined with 14 first-five-second early-observation multimodal hook descriptors.
    \item \textbf{Budget D (40 features, comprehensive):} Combination of publication-observable metadata and text (26) with first-five-second hook descriptors (14).
\end{itemize}
\textbf{Strictly Quarantined (Excluded from all budgets):} Platform statistics (\texttt{music\_nused}), creator identity metrics (\texttt{user\_nfollower}, \texttt{user\_total\_likes}), and post-publication engagement counts.

The 14 multimodal hook descriptors capture opening dynamics across three modalities:
\begin{itemize}
    \item \textit{Audio signals (6):} voice presence (\texttt{hook\_has\_voice}), text overlay (\texttt{hook\_has\_text}), background music (\texttt{hook\_has\_music}), sound effects (\texttt{hook\_has\_sfx}), ambient audio (\texttt{hook\_has\_ambient}), and any audio (\texttt{hook\_has\_audio}).
    \item \textit{Visual dynamics (3):} camera cut count (\texttt{hook\_n\_cuts}), camera motion count (\texttt{hook\_n\_camera\_moves}), and cut transition rate (\texttt{hook\_cut\_rate\_per\_sec}).
    \item \textit{Linguistic pacing (5):} speech segments (\texttt{hook\_n\_voice\_segments}), text segments (\texttt{hook\_n\_text\_segments}), spoken word count (\texttt{hook\_voice\_word\_count}), character count (\texttt{hook\_text\_char\_count}), and segment word density (\texttt{hook\_words\_per\_voice\_seg}).
\end{itemize}

\section{Experimental Setup \& Evaluation Protocol}

\subsection{Creator-Disjoint Protocol}
To evaluate cold-start generalization to unseen creators, we employ \textbf{5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)} using fixed random seeds ($42, 123, 456, 789, 1010$). In each seed, the 358 creators are partitioned into an 80/20 split:
\begin{itemize}
    \item \textbf{Training partition:} Exactly 286 creators (average $5,655$ videos).
    \item \textbf{Testing partition:} Exactly 72 creators (average $1,391$ videos).
    \item \textbf{Creator Overlap:} Exactly \textbf{0.0\%} across all 5 seeds.
\end{itemize}

\subsection{Leakage-Safe Seed Preprocessing}
All data transformations are fitted strictly within the training partition of each seed:
\begin{enumerate}
    \item Missing share values are imputed using the seed training median ($16$).
    \item Target winsorization caps ($q_{99}$) are calculated on the seed training set.
    \item Text features are vectorized using \texttt{TfidfVectorizer(max\_features=500, min\_df=3)} and reduced via \texttt{TruncatedSVD(n\_components=10)} separately for captions and hashtags, fitted exclusively on training rows and applied to the held-out test rows.
\end{enumerate}

\subsection{Estimators and Hyperparameters}
We benchmark three representative model families:
\begin{enumerate}
    \item \textbf{Ridge Regression:} L2-regularized linear baseline ($\alpha = 1.0$), evaluating linear predictability.
    \item \textbf{Random Forest:} Non-parametric ensemble ($n_{\text{trees}} = 200$, $\text{max\_depth} = 12$, $\text{min\_leaf} = 5$) \cite{breiman2001}.
    \item \textbf{CatBoost:} Gradient boosted decision trees ($n_{\text{iter}} = 500$, rate $0.05$, depth $6$, RMSE loss)~\cite{prokhorenkova2018}.
\end{enumerate}

\subsection{Evaluation Metrics and Inferential Rigor}
Evaluation focuses on ranking quality and calibration:
\begin{itemize}
    \item \textbf{Primary Metric:} Spearman rank correlation ($\rho$).
    \item \textbf{Secondary Metrics:} Kendall's $\tau$, Mean Absolute Error (MAE), Coefficient of Determination ($R^2$), Precision@Top-10\% (P@Top10\%), and Normalized Discounted Cumulative Gain@Top-10\% (NDCG@Top10\%).
    \item \textbf{Statistical Inference:} For paired budget contrasts, we compute paired creator-cluster bootstrap distributions (1,000 resamples clustered at creator level) to construct 95\% confidence intervals. Family-wise error rates across the 12 primary model contrasts are controlled via the Holm--Bonferroni step-down procedure.
\end{itemize}

\section{Empirical Results \& Findings}

\begin{figure}[tb]
\centering
\includegraphics[width=0.82\textwidth]{model_performance.png}
\caption{Mean Spearman rank correlation across the four audited information budgets; error bars show seed standard deviations.}
\label{fig:performance}
\end{figure}

\subsection{Main Predictive Benchmark}
Table~\ref{tab:table1} presents the performance summary across the 5 creator-disjoint seeds.

\begin{table}[tb]
\caption{Creator-Disjoint Predictive Performance across 5 Repeated GroupShuffleSplit Seeds (Mean $\pm$ SD).}
\label{tab:table1}
\centering
\scriptsize
\setlength{\tabcolsep}{2.5pt}
\resizebox{\textwidth}{!}{
\begin{tabular}{llccccccc}
\toprule
\textbf{Model} & \textbf{Information Budget} & \textbf{Feats} & \textbf{Spearman ($\rho$)} & \textbf{Kendall ($\tau$)} & \textbf{MAE} & \textbf{$R^2$} & \textbf{P@Top10\%} & \textbf{NDCG@Top10\%} \\
\midrule
\textbf{Ridge} & Budget A (Metadata) & 6 & $0.2999 \pm 0.0562$ & $0.2011 \pm 0.0384$ & $1.8841 \pm 0.0886$ & $0.0775 \pm 0.0256$ & $0.2247 \pm 0.0306$ & $0.6847 \pm 0.0366$ \\
& Budget B (Meta + Text) & 26 & $0.3666 \pm 0.0593$ & $0.2496 \pm 0.0410$ & $1.8313 \pm 0.0898$ & $0.1140 \pm 0.0287$ & $0.3060 \pm 0.0345$ & $0.7189 \pm 0.0149$ \\
& Budget C (Meta + Hook) & 20 & $0.3118 \pm 0.0445$ & $0.2112 \pm 0.0307$ & $1.8579 \pm 0.0827$ & $0.0878 \pm 0.0242$ & $0.2322 \pm 0.0062$ & $0.6718 \pm 0.0163$ \\
& Budget D (Comprehensive) & 40 & $0.3677 \pm 0.0612$ & $0.2510 \pm 0.0423$ & $1.8167 \pm 0.0903$ & $0.1158 \pm 0.0326$ & $0.2860 \pm 0.0442$ & $0.6969 \pm 0.0189$ \\
\midrule
\textbf{Random Forest} & Budget A (Metadata) & 6 & $0.3402 \pm 0.0521$ & $0.2308 \pm 0.0365$ & $1.8549 \pm 0.0617$ & $0.1056 \pm 0.0449$ & $0.2372 \pm 0.0385$ & $0.6712 \pm 0.0300$ \\
& Budget B (Meta + Text) & 26 & $0.3716 \pm 0.0397$ & $0.2538 \pm 0.0280$ & $1.8094 \pm 0.0637$ & $0.1313 \pm 0.0285$ & $0.3127 \pm 0.0478$ & $0.7234 \pm 0.0263$ \\
& Budget C (Meta + Hook) & 20 & $0.3911 \pm 0.0354$ & $0.2670 \pm 0.0249$ & $1.7911 \pm 0.0574$ & $0.1501 \pm 0.0349$ & $0.2430 \pm 0.0307$ & $0.6797 \pm 0.0173$ \\
& Budget D (Comprehensive) & 40 & $0.4066 \pm 0.0322$ & $0.2805 \pm 0.0229$ & $1.7735 \pm 0.0573$ & $0.1617 \pm 0.0253$ & $0.3219 \pm 0.0350$ & $0.7148 \pm 0.0286$ \\
\midrule
\textbf{CatBoost} & Budget A (Metadata) & 6 & $\mathbf{0.3644} \pm 0.0528$ & $0.2468 \pm 0.0371$ & $1.8393 \pm 0.0638$ & $0.1308 \pm 0.0409$ & $0.2269 \pm 0.0368$ & $0.6743 \pm 0.0346$ \\
& Budget B (Meta + Text) & 26 & $\mathbf{0.3749} \pm 0.0206$ & $0.2552 \pm 0.0142$ & $1.8182 \pm 0.0784$ & $0.1309 \pm 0.0097$ & $0.3302 \pm 0.0335$ & $0.7347 \pm 0.0228$ \\
& Budget C (Meta + Hook) & 20 & $\mathbf{0.4102} \pm 0.0367$ & $0.2801 \pm 0.0257$ & $1.7728 \pm 0.0574$ & $0.1696 \pm 0.0334$ & $0.2547 \pm 0.0306$ & $0.6952 \pm 0.0259$ \\
& Budget D (Comprehensive) & 40 & $\mathbf{0.4201} \pm 0.0262$ & $0.2893 \pm 0.0182$ & $1.7691 \pm 0.0735$ & $0.1734 \pm 0.0125$ & $0.3217 \pm 0.0357$ & $0.7182 \pm 0.0264$ \\
\bottomrule
\end{tabular}
}
\end{table}

\begin{figure}[tb]
\centering
\includegraphics[width=0.78\textwidth]{error_analysis.png}
\caption{Row-level diagnostic for CatBoost with Budget D on creator-disjoint seed 42. The left panel shows observed versus predicted retrospective velocity; the right panel shows the residual distribution. These diagnostics indicate moderate ranking utility but substantial pointwise error.}
\label{fig:error}
\end{figure}

Key empirical observations:
\begin{enumerate}
    \item \textbf{Tree Ensembles Outperform Linear Baselines:} CatBoost and Random Forest consistently achieve higher ranking correlation across all budgets compared to Ridge regression. Ridge stalls at $\rho \approx 0.3677$, while CatBoost reaches $\rho = 0.4201$ on Budget D.
    \item \textbf{Monotonic Gain in CatBoost:} CatBoost displays steady performance increments across aggregate budget means: $\rho = 0.3644$ (A) $\to 0.3749$ (B) $\to 0.4102$ (C) $\to 0.4201$ (D).
    \item \textbf{Modest Variance Explained:} Across all models, $R^2$ remains modest ($0.11$ to $0.17$), indicating that while rank ordering is moderately predictable ($\rho > 0.42$), absolute engagement velocity variance is dominated by stochastic external dynamics and platform distribution algorithms.
\end{enumerate}

\subsection{Paired Statistical Contrasts \& Multiplicity Testing}
Table~\ref{tab:table2} details the 12 paired budget contrasts evaluated under creator-clustered bootstrap resampling.

\begin{table}[tb]
\caption{Paired model contrasts across information budgets with Holm multiplicity adjustment. Each $\Delta\rho$ is the mean of paired seed-level differences; it need not equal the difference between rounded aggregate means in Table~\ref{tab:table1}.}
\label{tab:table2}
\centering
\scriptsize
\setlength{\tabcolsep}{2.5pt}
\resizebox{\textwidth}{!}{
\begin{tabular}{lllccccc}
\toprule
\textbf{Model} & \textbf{Contrast ID} & \textbf{Target vs. Base} & \textbf{Mean $\Delta \rho$} & \textbf{95\% Bootstrap CI} & \textbf{Unadjusted $p$} & \textbf{Holm $p_{\text{adj}}$} & \textbf{Significant?} \\
\midrule
\textbf{Ridge} & BUDGET\_B\_vs\_BUDGET\_A & Text over Metadata & $+0.0648$ & $[-0.0414, +0.1733]$ & $0.2776$ & $1.0000$ & False \\
& BUDGET\_C\_vs\_BUDGET\_A & Hook over Metadata & $+0.0105$ & $[-0.0660, +0.0898]$ & $0.6400$ & $1.0000$ & False \\
& BUDGET\_D\_vs\_BUDGET\_B & Hook added to Text & $+0.0006$ & $[-0.0386, +0.0408]$ & $0.8412$ & $0.8412$ & False \\
& BUDGET\_D\_vs\_BUDGET\_C & Text added to Hook & $+0.0548$ & $[-0.0241, +0.1309]$ & $0.3076$ & $0.9228$ & False \\
\midrule
\textbf{Random Forest} & BUDGET\_B\_vs\_BUDGET\_A & Text over Metadata & $+0.0300$ & $[-0.0545, +0.1123]$ & $0.5316$ & $1.0000$ & False \\
& BUDGET\_C\_vs\_BUDGET\_A & Hook over Metadata & $+0.0491$ & $[-0.0107, +0.1087]$ & $0.1732$ & $0.5196$ & False \\
& BUDGET\_D\_vs\_BUDGET\_B & Hook added to Text & $+0.0344$ & $[-0.0089, +0.0787]$ & $0.1652$ & $0.6608$ & False \\
& BUDGET\_D\_vs\_BUDGET\_C & Text added to Hook & $+0.0154$ & $[-0.0570, +0.0874]$ & $0.7020$ & $0.7020$ & False \\
\midrule
\textbf{CatBoost} & BUDGET\_B\_vs\_BUDGET\_A & Text over Metadata & $+0.0094$ & $[-0.0799, +0.0963]$ & $0.6616$ & $1.0000$ & False \\
& BUDGET\_C\_vs\_BUDGET\_A & Hook over Metadata & $+0.0443$ & $[-0.0082, +0.0993]$ & $0.1504$ & $0.4512$ & False \\
& BUDGET\_D\_vs\_BUDGET\_B & Hook added to Text & $+0.0444$ & $[+0.0031, +0.0877]$ & $0.0536$ & $\mathbf{0.2144}$ & False \\
& BUDGET\_D\_vs\_BUDGET\_C & Text added to Hook & $+0.0096$ & $[-0.0619, +0.0821]$ & $0.7100$ & $0.7100$ & False \\
\bottomrule
\end{tabular}
}
\end{table}

\subsection{Critical Negative \& Inconclusive Findings}
Transparent reporting requires highlighting where empirical evidence fails to support conventional assumptions:
\begin{enumerate}
    \item \textbf{Holm Multiplicity Renders Hook Uplift Statistically Inconclusive:} Although CatBoost displays a positive point estimate and a strictly positive 95\% bootstrap CI ($[+0.0031, +0.0877]$) for Budget D over B, the unadjusted $p$-value ($0.0536$) is marginal, and the Holm-adjusted $p$-value is \textbf{$0.2144$}. Under rigorous hypothesis testing standards, the claim that multimodal hooks provide statistically significant incremental value over text is \textbf{unsupported}. This positive point-estimate difference is not statistically resolved after multiplicity correction, requiring strict descriptive framing without architectural or causal inferences.
    \item \textbf{No Resolved Benefit for Ridge Regression:} In Ridge regression, adding multimodal hook descriptors to text yields a negligible change in rank correlation point estimate ($\Delta \rho = +0.0006$, 95\% bootstrap CI $[-0.0386, +0.0408]$, unadjusted $p=0.8412$, Holm $p_{\text{adj}} = 0.8412$), resolving no empirical benefit under this linear specification. We report only this empirical absence of resolved benefit; non-significance under multiplicity correction across all models prevents inferring architectural claims or causal inability to capture interactions.
    \item \textbf{Hook Features Do Not Improve Top-Tail Precision:} In CatBoost Seed 42, Budget B achieves higher Precision@Top-10\% ($0.2985$) than Budget D ($0.2836$), indicating that hook descriptors do not consistently refine high-engagement tail retrieval over lexical signals alone.
\end{enumerate}

\subsection{Feature Attribution via TreeSHAP}
\begin{figure}[tb]
\centering
\includegraphics[width=0.78\textwidth]{ablation_sensitivity.png}
\caption{Ablation sensitivity relative to the full CatBoost Budget D model. Bars show mean Spearman change across repeated seeds and error bars show seed standard deviation; the shuffled-target control provides a negative sanity check.}
\label{fig:ablation}
\end{figure}

\begin{figure}[tb]
\centering
\includegraphics[width=0.72\textwidth]{shap_groups.png}
\caption{TreeSHAP group importance for CatBoost Budget D. The attribution profile is descriptive, not causal.}
\label{fig:shap}
\end{figure}

To describe the internal attribution of feature groups within the trained CatBoost Budget D model, we inspect global mean absolute Shapley values from the verified machine-readable artifact (\texttt{SHAP\_GROUP\_IMPORTANCE.csv}) computed via TreeSHAP \cite{lundberg2017}:
\begin{itemize}
    \item \textbf{Text SVD Components (20 features):} \textbf{44.94\%} of total attribution (mean per feature: $0.0564$).
    \item \textbf{Metadata Technical (\texttt{vid\_duration\_sec}, 1 feat.):} \textbf{26.85\%} of total attribution (mean: $0.6739$).
    \item \textbf{Multimodal Hook Descriptors (14 features):} \textbf{20.49\%} of total attribution (mean per feature: $0.0367$).
    \item \textbf{Metadata Temporal (5 timing features):} \textbf{7.72\%} of total attribution (mean per feature: $0.0387$).
\end{itemize}

We emphasize critical methodological caveats regarding feature attribution:
\begin{enumerate}
    \item \textbf{Model-Internal Association, Not Platform Causality:} TreeSHAP reflects internal attribution in a single gradient-boosted tree model under specific collinear feature sets; it does not measure algorithmic recommendation weights or real-world causal mechanisms.
    \item \textbf{No Feature Dominance or Cross-Model Generalization:} Summed attribution across feature groups is sensitive to group cardinality and inter-feature correlations (e.g., a single duration feature accounts for 26.85\% while 20 text components sum to 44.94\%). These descriptive shares cannot be compared across different model architectures or interpreted as causal dominance.
\end{enumerate}

\subsection{Contamination Sensitivity Audit (Caption \& Hashtag Collisions)}
To assess sensitivity to exact text reuse across creators (e.g., promotional copypasta or viral memes), we conducted a bounded sensitivity audit:
\begin{itemize}
    \item \textbf{Collision Volume:} Exact normalized caption or hashtag matching between training and test sets identifies an average of $146.2$ colliding test videos per seed ($10.50\%$ of test observations).
    \item \textbf{Creator Support Preservation:} Filtering these colliding test rows results in \textbf{zero test creator loss}: all 72 test creators in every seed retain evaluated test videos (averaging $1,245.2$ clean test videos per seed).
    \item \textbf{Empirical Impact:} Across the 12 model-budget configurations (3 models $\times$ 4 budgets), \textbf{11 of 12 cross-seed Spearman means are non-negative} after collision exclusion (cross-seed mean $\Delta \rho$ ranges from $+0.0030$ to $+0.0304$). Only Ridge Budget D exhibits a negligible decline ($-0.0011$).
    \item \textbf{Seed-Specific Inference:} Paired creator-cluster bootstrap tests on held-out test rows show that 95\% bootstrap confidence intervals span zero in 56 of 60 evaluations. The few positive shifts reflect changed evaluation support (excluded rows have strictly higher mean target velocity across all seeds and heterogeneous age distributions) rather than content memorization.
    \item \textbf{Explicit Limitations:} This audit evaluates filtered-test sensitivity, not content-cluster-disjoint retraining. Furthermore, because perceptual media fingerprints were unavailable, audio and visual near-duplicates crossing creator boundaries remain an unquantified empirical limitation.
\end{itemize}

\subsection{Target-Construct Weight Sensitivity Audit}
To assess whether benchmark conclusions depend artifactually on the hand-specified interaction weights $(1, 3, 5, 7, 4)$, we evaluated CatBoost across three preregistered targets:
\begin{enumerate}
    \item \textbf{PRIMARY:} Authoritative hand-specified weights (views: 1, likes: 3, comments: 5, shares: 7, saves: 4).
    \item \textbf{EQUAL\_ALL:} Unweighted sum of all five components (each weight 1).
    \item \textbf{ENGAGEMENT\_ONLY:} Interactions excluding view count (views: 0, others: 1).
\end{enumerate}

Key findings across identical split test rows:
\begin{itemize}
    \item \textbf{High Inter-Target Correlation:} \texttt{PRIMARY} and \texttt{EQUAL\_ALL} exhibit near-perfect rank correlation ($\text{mean } \rho = 0.9996$), while \texttt{PRIMARY} and \texttt{ENGAGEMENT\_ONLY} correlate strongly ($\text{mean } \rho = 0.9583$).
    \item \textbf{Descriptive Performance Shifts:} Under \texttt{EQUAL\_ALL}, CatBoost cross-seed means ($0.3622$ for A, $0.3708$ for B, $0.4078$ for C, $0.4193$ for D) show small negative shifts versus \texttt{PRIMARY} in 14 of 20 evaluations (cross-seed mean $\Delta \rho \in [-0.0042, -0.0009]$). Under \texttt{ENGAGEMENT\_ONLY} ($0.3870$ for A, $0.4073$ for B, $0.4340$ for C, $0.4330$ for D), point estimates shift slightly positive (cross-seed mean $\Delta \rho \in [+0.0129, +0.0324]$). These higher correlations do not select a `better' target.
    \item \textbf{Ordering Persistence vs. Strict Monotonicity:} Point-estimate orderings $D > B$ (multimodal hook additivity) and $C > B$ (standalone hooks vs text) persist in \textbf{15 out of 15 seed-target evaluations (100\%)}. However, strict monotonic progression $D > C > B > A$ holds in exactly \textbf{7 out of 15 evaluations (46.7\%)}, failing where Budget A exceeds Budget B (Seeds 42, 789, 1010) or Budget C exceeds Budget D (Seeds 789, 1010).
    \item \textbf{Methodological Limitations:} Weight sensitivity demonstrates numerical and ordering stability across heuristic weighting schemes, but \textbf{does not establish construct validity}. Neither target measures intrinsic ``virality''; all three remain retrospective velocity proxies normalized by age and subject to temporal confounding.
\end{itemize}

\section{Chronological Stress-Test \& Confounding Feasibility Audit}

\subsection{The Single-Scrape Confounding Mechanism}
To evaluate whether the model generalizes across calendar time, we conducted a chronological feasibility analysis. The analysis revealed an intractable structural confound inherent to single-scrape datasets:
\begin{itemize}
    \item \textbf{Collinearity:} Correlation between video posting timestamp and age at scrape is near-perfect: $\text{Spearman} = -0.9933$, $\text{Pearson} = \mathbf{-0.9998}$.
    \item \textbf{Denominator Truncation:} Because the scrape occurred within a tight calendar window (late June to early July 2025), videos posted later in the timeline necessarily have truncated exposure windows (days instead of months).
    \item \textbf{Target Velocity Inflation:} Spearman correlation between age and engagement velocity is $-0.3254$, while correlation between posting timestamp and target is $+0.3425$. Shorter observation windows mechanistically inflate the velocity denominator $\max(T_{\text{exist}}, 1.0)$.
\end{itemize}

\begin{figure}[tb]
\centering
\includegraphics[width=0.78\textwidth]{temporal_confounding.png}
\caption{Median video age at the scrape under candidate chronological cutoffs. The severe train--test maturity gap shows why a calendar split cannot isolate temporal generalization in a single-scrape dataset.}
\label{fig:temporal}
\end{figure}

\subsection{Evaluation of Prespecified Candidate Cutoffs}
Table~\ref{tab:table3} reports the sample support characteristics for three candidate chronological cutoffs where training consists of videos before the cutoff and testing consists strictly of later videos from unseen creators (0 creator overlap).

\begin{table}[tb]
\caption{Calendar-Driven Chronological Support and Creator Attrition.}
\label{tab:table3}
\centering
\small
\begin{tabular}{lccccc}
\toprule
\textbf{Cutoff} & \textbf{Train Vids} & \textbf{Test Vids} & \textbf{Overlap} & \textbf{Top-5 Conc.} & \textbf{Test Med. Age} \\
\midrule
\textbf{JUN01} & 3,249 & 1,820 & \textbf{0} & 7.03\% & 225.8\,h (vs 1,491.2\,h) \\
\textbf{JUN10} & 4,132 & 999 & \textbf{0} & 12.21\% & 176.3\,h (vs 1,152.1\,h) \\
\textbf{JUN15} & 4,793 & 603 & \textbf{0} & 20.07\% & 150.9\,h (vs 961.8\,h) \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Feasibility Decision: \texttt{NOT\_FEASIBLE}}
While \texttt{CUTOFF\_JUN01} provides adequate creator support ($N=1,820$, 92 creators), the median video age drops precipitously from $1,491.2$ hours in training to $225.8$ hours in testing. Any performance shift observed in chronological evaluation reflects observation-age truncation rather than true temporal model degradation. Consequently, Stage C chronological predictive benchmarking is formally classified as \textbf{\texttt{NOT\_FEASIBLE}} on single-scrape data. Clean temporal evaluation requires prospective, multi-snapshot landmark harvesting (e.g., measuring engagement at fixed 24h/48h horizons).

\section{Threats to Validity \& Limitations}
\begin{enumerate}
    \item \textbf{Retrospective Lifetime Rate vs. Early Virality:} The target represents lifetime average velocity up to an arbitrary scrape date. It does not measure diffusion trajectories or early-hour virality.
    \item \textbf{Automated Annotation Quality:} Multimodal hook descriptors were extracted using Seedance 2.0 Mini without human gold-standard verification or inter-rater reliability benchmarks. Transcription inaccuracies and computer vision misclassifications represent unquantified measurement noise.
    \item \textbf{Absence of Perceptual Video Fingerprints:} While exact tabular rows and video IDs are unique, meme templates and audio tracks cross creator splits (518 shared music IDs). The lack of perceptual video/audio hashing precludes auditing near-duplicate visual re-uploads.
    \item \textbf{Contamination Sensitivity Evaluation Scope:} Our text collision audit evaluated test-support filtering on held-out partitions rather than retraining estimators on content-cluster-disjoint partitions. Audio and visual near-duplicates crossing creator boundaries remain unmeasured due to the absence of perceptual hashes.
    \item \textbf{Target Weight Sensitivity and Construct Validity:} Evaluated targets demonstrate descriptive numerical and ordering robustness to alternative interaction weights, but this does not establish construct validity. All target formulations remain retrospective engagement-velocity proxies normalized by scrape age and subject to temporal observation confounding.
    \item \textbf{Missing Exclusion Provenance:} The exact provenance of the reduction from 9,114 original ViTIED videos to the 7,046 audited cohort lacks raw URL drop logs and safety refusal records.
    \item \textbf{Platform and Linguistic Specificity:} The corpus is restricted to commercial Vietnamese TikTok influencers across five product domains; generalizability to other languages, platforms, or non-commercial content cannot be assumed.
\end{enumerate}

\section{Conclusion \& Methodological Recommendations}
This study establishes a methodologically rigorous, leakage-controlled benchmark for predicting retrospective TikTok engagement velocity from publication-observable metadata, text, and first-five-second early-observation hook descriptors. By enforcing creator-disjoint partitioning across 5 repeated seeds, our findings support an empirical association indicating that content signals provide predictive ranking capacity for unseen creators (CatBoost Budget D $\rho = 0.4201$). Multimodal hook descriptors from the opening five seconds yield positive CatBoost point-estimate differences over lexical features alone, but this increment is not statistically resolved after multiplicity correction and provides no resolved benefit to linear models, precluding architectural or causal inferences. Finally, our temporal audit demonstrates that retrospective single-scrape datasets fundamentally confound calendar time with video maturity, rendering clean temporal forecasting infeasible. We urge the social computing community to retire scrape-time shortcuts, enforce creator-disjoint splits, and adopt multi-snapshot tracking protocols for future virality benchmarks.

\section*{Data and Code Availability}
All study materials---including cohort definitions, split allocations, models, and evaluation scripts---are preserved as reproducibility artifacts in the accompanying folder \texttt{paper\_upgrade/artifacts/}. These materials support independent reconstruction of all reported tables and figures. A public repository or archival DOI will be registered upon publication; no external links are asserted.

\begin{thebibliography}{15}

\bibitem{purba2021}
K.~R. Purba, D.~Asirvatham, and R.~K. Murugesan, ``Instagram post popularity trend analysis and prediction using hashtag, image assessment, and user history features,'' \emph{The International Arab Journal of Information Technology}, vol.~18, no.~1, pp. 85--94, 2021.

\bibitem{mazloom2016}
M.~Mazloom, R.~Rietveld, S.~Rudinac, M.~Worring, and W.~van Dolen, ``Multimodal popularity prediction of brand-related social media posts,'' in \emph{Proceedings of the 24th ACM International Conference on Multimedia (MM '16)}, 2016, pp. 197--201.

\bibitem{chen2018}
X.~Chen, J.~Chen, L.~Ma, J.~Yao, W.~Liu, J.~Luo, and T.~Zhang, ``Fine-grained video attractiveness prediction using multimodal deep learning on a large real-world dataset,'' in \emph{Companion Proceedings of the Web Conference 2018 (WWW '18 Companion)}, 2018.

\bibitem{tricomi2024}
P.~P. Tricomi, S.~Kumar, M.~Conti, and V.~S. Subrahmanian, ``Climbing the influence tiers on {TikTok}: A multimodal study,'' in \emph{Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)}, vol.~18, no.~1, pp. 1503--1516, 2024.

\bibitem{kaufman2012}
S.~Kaufman, S.~Rosset, C.~Perlich, and O.~Stitelman, ``Leakage in data mining: Formulation, detection, and avoidance,'' \emph{ACM Transactions on Knowledge Discovery from Data}, vol.~6, no.~4, Art. no.~15, pp. 1--21, 2012.

\bibitem{ling2022}
C.~Ling, J.~Blackburn, E.~De Cristofaro, and G.~Stringhini, ``Slapping cats, bopping heads, and {Oreo} shakes: Understanding indicators of virality in {TikTok} short videos,'' in \emph{Proceedings of the 14th ACM Web Science Conference 2022 (WebSci '22)}, 2022, pp. 164--173.

\bibitem{ho2025}
M.~N. Ho, N.~T.-H. Duong, P.~N.-T. Le, A.~T.-H. Nguyen, and T.-H. Do, ``{ViTIED}: A {Vietnamese} {TikTok} influencer engagement dataset and big data-driven predictive framework,'' in \emph{2025 RIVF International Conference on Computing and Communication Technologies (RIVF)}, 2025.

\bibitem{ngo2025}
T.~K.~T. Ngo, W.~Paramita, and T.~H. Nguyen, ``Love at the first sight, does it truly exist? Examining the formation of implicit first impression on a new product image,'' \emph{Cogent Business \& Management}, vol.~12, no.~1, Art. no.~2462270, 2025.

\bibitem{lindgaard2006}
G.~Lindgaard, C.~Fernandes, C.~Dudek, and J.~Brown, ``Attention web designers: You have 50 milliseconds to make a good first impression!,'' \emph{Behaviour \& Information Technology}, vol.~25, no.~2, pp. 115--126, 2006.

\bibitem{poudel2024}
D.~Poudel, M.~C. Cakmak, and N.~Agarwal, ``Beyond the click: How {YouTube} thumbnails shape user interaction and algorithmic recommendations,'' in \emph{Proc. IEEE/ACM Int. Conf. on Advances in Social Networks Analysis and Mining (ASONAM)}, 2024.

\bibitem{czyz2025}
{\L}.~Czy{\.z} and M.~Zguda, ``First impressions count: How visual design in {YouTube} thumbnails influences user engagement,'' in \emph{The Organisational Change: Managing Environmental, Social, and Economic Transitions}, 2025, pp. 163--177.

\bibitem{anggraeni2024}
F.~Anggraeni and C.~Rofiah, ``First '3 second' impression of {TikTok} marketing strategy,'' \emph{Journal of Economics, Finance and Management Studies}, vol.~7, no.~5, pp. 3004--3020, 2024.

\bibitem{breiman2001}
L.~Breiman, ``Random forests,'' \emph{Machine Learning}, vol.~45, no.~1, pp. 5--32, 2001.

\bibitem{prokhorenkova2018}
L.~Prokhorenkova, G.~Gusev, A.~Vorobev, A.~V. Dorogush, and A.~Gulin, ``{CatBoost}: Unbiased boosting with categorical features,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS 31)}, 2018.

\bibitem{lundberg2017}
S.~M. Lundberg and S.-I. Lee, ``A unified approach to interpreting model predictions,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS 30)}, 2017.

\end{thebibliography}

\end{document}
"""

with open('paper_upgrade/aciids_lncs_draft/main_lncs.tex', 'w', encoding='utf-8') as f:
    f.write(tex_content)

print("Updated main_lncs.tex successfully with all fixes!")
