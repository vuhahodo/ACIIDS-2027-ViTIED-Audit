from pathlib import Path
import re

root=Path(__file__).resolve().parents[2]
draft=root/'aciids_lncs_draft'
s=(draft/'submission_v6.tex').read_text(encoding='utf-8')
s=s.replace(r'\input{numbers_v6.tex}',r'\input{numbers_v6.tex}'+'\n'+r'\input{numbers_v7.tex}')
s=re.sub(r'\\title\{[^\n]+',r'\\title{Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED}',s)
s=re.sub(r'\\titlerunning\{[^\n]+',r'\\titlerunning{Duration Missingness and Retrospective Reach Ranking}',s)
a=s.index('\\begin{abstract}');b=s.index('\\end{abstract}',a)
s=s[:a]+r'''\begin{abstract}
Reach-ranking benchmarks can reward recording artifacts and differences between creators rather than information that orders posts within a creator. We audit these possibilities using all \nVid{} posts from \nCre{} creators in the public Vietnamese ViTIED corpus. We compare post-random and creator-disjoint evaluation, seven duration treatments, and sparse and pretrained dense text representations, with paired uncertainty estimates obtained by resampling creators. Three findings emerge. First, separating creators substantially lowers ranking scores when text is used, and this gap persists after text rows are permuted within creators. Second, duration is zero-coded for \zeroShare\% of posts, and its recording state carries much of the apparent metadata signal. Its prevalence varies with creators and scrape dates, motivating explicit recording-process controls. Third, dense text improves pooled ranking over sparse text for the primary retrospective rate outcome, while within-creator and top-decile improvements remain unresolved. The contribution is a reproducible audit of evaluation units, recording states and ranking targets. The numerical effects are specific to this corpus; the audit design applies to other scraped-content benchmarks.
''' +s[b:]
s=s.replace('We audit how evaluation unit and duration recording state alter apparent text signal, distinguishing pooled ranking from within-creator and top-decile performance. All results are retrospective and exploratory; they support no causal claim and no claim about early virality.',r'''\paragraph{Contributions.}
We contribute (1) a matched evaluation-unit audit with a within-creator text permutation control; (2) a duration measurement audit separating recorded values from their zero-coded state, extended with creator, time and caption-completeness diagnostics; and (3) a ranking assessment that distinguishes pooled association, ordering within creators and top-decile retrieval. These are benchmark diagnostics on one corpus, rather than a new predictive architecture. Their transferable lesson is to audit the observation process and the unit of evaluation before interpreting an apparent content gain.''')
a=s.index('\\section{Related Work}');b=s.index('\\section{Data and Study Design}',a)
s=s[:a]+r'''\section{Related Work}
\paragraph{Content and popularity.}
Popularity prediction depends on the observation window and the target: early-count forecasting \cite{szabo2010} and arbitrary-horizon estimation \cite{haimovich2022} address different tasks from retrospective rate ranking. Micro-video models learn multimodal latent representations \cite{zhu2020} or augment predictions with retrieved context \cite{cheng2025}. Profile-specific Instagram prediction also distinguishes the performance of posts within a profile from generic popularity \cite{viola2021}. ViTIED provides a Vietnamese TikTok corpus and predictive framework \cite{ho2025}; another Vietnamese benchmark studies interactions per view within creator-level temporal windows \cite{ung2025twotiered}. These methods motivate content modeling, but their outcomes, modalities and splits preclude direct score comparisons here.

\paragraph{Cold start and evaluation units.}
Content-based recommendation uses item attributes when interaction histories are unavailable \cite{oord2013}; micro-video hashtag recommendation similarly considers cold-start users \cite{bansal2024}. Our task instead ranks posts of creators withheld from model fitting. It uses neither user preference histories nor a personalized recommendation outcome. Cross-validation with dependent observations should match the intended generalization unit \cite{roberts2017cross}; leakage studies explain how a favorable split can answer a different question \cite{kaufman2012,kapoor2023}. We therefore compare post-random and creator-grouped protocols and separately assess ordering within held-out creators.

\paragraph{Measurement and missingness.}
Views, attention and engagement are different constructs: YouTube viewing-duration studies \cite{wu2018beyond}, SnapUGC watch-percentage measurements \cite{li2024snapugc} and exposure-level short-video behavior \cite{shang2025large} use information absent from ViTIED. Missing-value methods for prediction can exploit the observation pattern \cite{josse2024}, but informative missingness can become unstable when the recording process changes \cite{rockenschaub2024}. Our contribution is an empirical audit of this risk in a public short-video corpus, including caption absence as well as duration coding.

''' +s[b:]
s=re.sub(r' An earlier analysis table derived from this corpus.*?We analyze these public CSVs', ' We analyze these public CSVs',s)
# The bounds and decomposition do not answer a primary research question.
a=s.index(' A descriptive identity further separates');b=s.index('\\section{Experimental Protocol}',a)
s=s[:a]+'\n\n'+s[b:]
s=s.replace('A separate protocol audit compares \\texttt{KFold}(5) over posts with \\texttt{GroupKFold}(5) over creators.', 'A separate protocol audit compares \\texttt{KFold}(5) over posts with \\texttt{GroupKFold}(5) over creators. Its grouped mean is \\cgB{} for set B, whereas the main repeated-shuffle benchmark mean is \\rhocbB{}; gaps are calculated only within the matched five-fold audit.')
needle='The original estimate is $\\widehat\\Delta_{\\rm pool}$'
s=s.replace(needle,r'''Three summaries of within-creator ranking are distinct. The main table averages creator-centered Spearman over the five splits, centering raw outcomes and predictions separately within each creator in each split. A concatenated-appearance score instead centers once after joining all test appearances. Macro Spearman averages separate per-creator correlations for creators with at least ten held-out posts, giving each eligible creator equal weight. We report the first as the main within-creator level; the latter two are descriptive diagnostics and need not coincide.

The original estimate is $\widehat\Delta_{\rm pool}$''')
# Define post-hoc audit before its Results; fixed settings inherited from main model.
at=s.index('\\paragraph{Retrieval and random reference.}')
s=s[:at]+r'''\paragraph{Recording-process diagnostic (post hoc).}
We summarize zero coding and caption absence by creator, cohort, latest scrape day and age quartile. Caption absence means a missing or whitespace-only source caption in the benchmark table. Additional CatBoost fits use the same five creator-disjoint splits and training-fold target construction. The control inputs are log post age, cohort, scrape day and hour, and publication hour and weekday; we add duration and caption-absence indicators separately and jointly. All four arms use the fixed main CatBoost settings. Three paired contrasts receive nominal 95\% creator-bootstrap intervals and lie outside the two primary contrasts. A separate full-corpus descriptive check residualizes average outcome and indicator ranks on creator fixed effects, cohort, scrape day and a cubic spline in log age (five knots); their residual correlation summarizes remaining linear rank association. These scrape-time controls diagnose the recording process, rather than define publication-time inputs.

''' +s[at:]
s=s.replace('this estimand disagreement precludes a claim of extra time signal.', 'the discrepancy prevents a claim of extra time signal. An indicator-only fit has only two prediction levels within each split. Across splits their fitted levels differ, so concatenation changes cross-split ordering and the tie structure before creator resampling. This makes a pooled contrast different from an average of within-split contrasts; ties alone have not been isolated as the cause of the discrepancy.')
# Keep main table before contrast table, matching first textual mention.
a=s.index('\\begin{table}[!t]',s.index('\\subsection{RQ3:'));b=s.index('\\begin{table}[!t]',a+5);c=s.index('\\end{table}',b)+len('\\end{table}')
first=s[a:b];second=s[b:c];s=s[:a]+second+'\n'+first+s[c:]
s=s.replace(' Table~\\ref{tab:stress_test} separates pooled, centered and retrieval contrasts.','')
a=s.index('\\begin{table}[!t]\n\\caption{Estimand stress-test');b=s.index('\\paragraph{A second boosting model.}',a)
s=s[:a]+r'''For the primary outcome, the paired creator-bootstrap intervals show no evidence of within-creator or top-decile improvement. The main table's creator-centered values are split means. For comparison, centering the concatenated appearances gives \vSevenCenteredA{}, \vSevenCenteredB{} and \vSevenCenteredE{} for A/B/E5; macro within-creator Spearman is \wtenA{}, \wtenB{} and \wtenE{} over \wtenn{} eligible creator--split evaluations. These summaries use different weighting and centering units, as defined in the protocol.

''' +s[b:]
# Remove orphan sensitivity packages, retain existing reports outside manuscript.
a=s.index('\\paragraph{Recording-state shift sensitivity.}');b=s.index('\\subsection{RQ4:',a)
s=s[:a]+s[b:]
a=s.index('\\subsection{Cohorts and the earlier subset}');b=s.index('\\section{Discussion and Limitations}',a)
s=s[:a]+r'''\subsection{Recording process and caption completeness}\label{sec:recording}
\input{recording_results_v7.tex}

''' +s[b:]
s=s.replace('which it does not prove.', 'while creator topic, audience and quality remain alternative explanations.')
s=s.replace('which does not establish that it holds for other models; equal tree counts are not equal compute.', 'supporting a check across two boosting implementations; equal tree counts are not equal compute.')
s=s.replace('this does not establish independence from the model or the corpus.', 'the evidence remains conditional on these models and this corpus.')
a=s.index(' Separately, the team reports a manual check');b=s.index('\n',a);s=s[:a]+s[b:]
s=s.replace('The study uses CatBoost, one fixed LightGBM configuration and a linear reference; equal tree counts do not imply equal compute, and similar patterns in two boosting implementations do not establish model independence.', 'The study covers CatBoost, one fixed LightGBM configuration and a linear reference. Other corpora and observation processes are needed to assess transportability.')
s=s.replace('\\paragraph{Data provenance and availability.}', '\\paragraph{Ethics and reproducibility.}')
s=s.replace('The split definitions, the analysis scripts and the CSV outputs behind every table are available from the authors upon reasonable request.', 'The analysis uses no additional media collection or contact with creators. Reproduction materials comprise split definitions, analysis scripts, saved predictions and table generators. A release package is prepared separately; a persistent public or anonymous access link must be finalized before submission.')
# Additional primary sources verified online on 2026-10-28.
refs=r'''
\bibitem{zhu2020} Y.~Zhu, J.~Xie, and Z.~Chen, ``Predicting the popularity of micro-videos with multimodal variational encoder-decoder framework,'' arXiv:2003.12724 (2020).
\bibitem{cheng2025} Z.~Cheng, J.~Li, J.~Lang, T.~Zhong, and F.~Zhou, ``In-context prompt-augmented micro-video popularity prediction,'' in \emph{AAAI}, 39(11), 11527--11535 (2025). doi: 10.1609/aaai.v39i11.33254.
\bibitem{viola2021} M.~Viola, L.~Brunelli, and G.~A. Susto, ``Instagram images and videos popularity prediction: A deep learning-based approach,'' in \emph{AIABI 2021}, CEUR Workshop Proceedings, vol.~3102, paper~2.
\bibitem{oord2013} A.~van den Oord, S.~Dieleman, and B.~Schrauwen, ``Deep content-based music recommendation,'' in \emph{NeurIPS}, vol.~26 (2013).
\bibitem{bansal2024} S.~Bansal, K.~Gowda, M.~Z. Ur Rehman, C.~S. Raghaw, and N.~Kumar, ``A hybrid filtering for micro-video hashtag recommendation using graph-based deep neural network,'' \emph{Engineering Applications of Artificial Intelligence}, 138, 109417 (2024). doi: 10.1016/j.engappai.2024.109417.
\bibitem{josse2024} J.~Josse, J.~M. Chen, N.~Prost, E.~Scornet, and G.~Varoquaux, ``On the consistency of supervised learning with missing values,'' arXiv:1902.06931v5 (2024).
'''
s=s.replace('\\end{thebibliography}',refs+'\\end{thebibliography}')
(draft/'submission_v7.tex').write_text(s,encoding='utf-8')
print('Created submission_v7.tex')
