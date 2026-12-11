# -*- coding: utf-8 -*-
"""English LNCS-style Word manuscript built from the frozen v11 paper
(paper_upgrade/aciids_lncs_draft/submission_v11.tex / .pdf). Text and numbers are copied from the tex and compiled PDF."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from docx_lncs import Lncs

HERE = Path(__file__).parent
OUT = HERE / "ACIIDS_ENGLISH_LNCS.docx"
BE5 = "B<sub>E5</sub>"

d = Lncs(lang="en-US", conj=", and ")
d.headers("Duration Missingness and Retrospective Reach Ranking", "N. Le-Thi-Thu et al.")
d.title_block(
    "Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED",
    [("Nga Le-Thi-Thu", "0000-0003-3709-1076"), ("Ha Do-Phuc-Vu", "0009-0004-8291-3563"),
     ("Thanh Truong-Cong-Hoang", "0009-0005-4436-3799"), ("Minh Vo-Le-Quang", "0009-0007-5744-6790")],
    ["Vietnam–Korea University of Information and Communications Technology, The University of Danang, Viet Nam"],
    "{lttnga, hadpv.23ai, thanhtch.22git, minhvlq.26itb}@vku.udn.vn")
d.abstract(
    "Abstract.",
    "Reach-ranking benchmarks can reward recording artifacts and differences between creators rather than information that "
    "orders posts within a creator. We audit these possibilities using all 9,114 posts from 384 creators in the public "
    "Vietnamese ViTIED corpus. We compare post-random and creator-disjoint evaluation, seven duration treatments, and sparse "
    "and pretrained dense text representations, with paired uncertainty estimates obtained by resampling creators. Three "
    "findings emerge. First, separating creators substantially lowers ranking scores when text is used, and this gap persists "
    "after text rows are permuted within creators. Second, duration is zero-coded for 51.6% of posts, and its recording state "
    "carries much of the apparent metadata signal. In a selected direct check, seven zero-coded MP4s have positive container "
    "durations. Third, dense text exceeds sparse text by +0.038 mean split Spearman (95% CI [+0.006, +0.067]) on the primary "
    "outcome; matched-dimension and snapshot checks leave its interpretation unresolved, with no evidence of within-creator or "
    "top-decile gains. The contribution is a reproducible audit of evaluation units, recording states and ranking targets. The "
    "numerical effects are specific to this corpus; the audit design applies to other scraped-content benchmarks.",
    "Keywords:",
    "Trustworthy AI · creator-disjoint evaluation · measurement audit · missing metadata · TikTok reach ranking")

# 1 ------------------------------------------------------------------
d.h1("1", "Introduction")
d.p("Studies of short-video engagement usually report one score for a pool of posts. That score depends on which creators "
    "appear on each side of the evaluation, on what the outcome measures, and on how reliable the input metadata are. A "
    "video-random split can place posts by the same creator in both training and test data, so it does not directly estimate "
    "how a model ranks posts of creators it has never seen. Cumulative counts collected at different post ages are "
    "retrospective observations, not outcomes at a common forecast horizon. Finally, a metadata field with silent coding "
    "artifacts can look like a predictive signal.")
d.p("We study these three issues on the public Vietnamese ViTIED corpus [3], using all 9,114 posts of 384 creators from its two "
    "released files and only post attributes recorded in the scrapes that describe the post itself: publication time, video "
    "duration as recorded, and caption and hashtag text. Like every field, duration was observed at scrape time, so whether it "
    "was available when the post was published is not established. We deliberately use no machine-generated annotation of "
    "video content. The analysis asks four main questions and a post-hoc extension of RQ2:")
d.bullet("<b>RQ1:</b> How much does measured ranking change when evaluation separates creators rather than posts?")
d.bullet("<b>RQ2:</b> How much of the signal in publication metadata is carried by the duration field, and in particular by the indicator that the duration is zero-coded?")
d.bullet("<b>RQ2b (post hoc):</b> How do measured recording-process controls and caption absence alter the duration and text contrasts?")
d.bullet("<b>RQ3:</b> Under creator-disjoint evaluation, does caption and hashtag text add pooled, within-creator or top-decile ranking information beyond metadata?")
d.bullet("<b>RQ4:</b> Do the conclusions change when the outcome is view growth between scrapes instead of cumulative views per hour?")
d.run_in("Contributions.",
    "We contribute (1) a matched evaluation-unit audit with a within-creator text permutation control; (2) a duration "
    "measurement audit separating recorded values from their zero-coded state, extended with creator, time and "
    "caption-completeness diagnostics; and (3) a ranking assessment that distinguishes pooled association, ordering within "
    "creators and top-decile retrieval. These are benchmark diagnostics on one corpus, rather than a new predictive "
    "architecture. Their transferable lesson is to audit the observation process and the unit of evaluation before "
    "interpreting an apparent content gain.")

# 2 ------------------------------------------------------------------
d.h1("2", "Related Work")
d.run_in("Content and popularity.",
    "Popularity prediction depends on the observation window and the target: early-count forecasting [1] and "
    "arbitrary-horizon estimation [2] address different tasks from retrospective rate ranking. Micro-video models learn "
    "multimodal latent representations [15] or augment predictions with retrieved context [16]. Profile-specific Instagram "
    "prediction also distinguishes the performance of posts within a profile from generic popularity [17]. ViTIED provides a "
    "Vietnamese TikTok corpus and predictive framework [3]; another Vietnamese benchmark studies interactions per view within "
    "creator-level temporal windows [4]. The original ViTIED framework uses a different evaluation specification from our "
    "complete released-post, creator-disjoint audit. Its scores are therefore context for the dataset rather than directly "
    "comparable baselines. More generally, differences in cohorts, annotations, outcomes and splits preclude a direct "
    "performance comparison across these studies.")
d.run_in("Cold start and evaluation units.",
    "Content-based recommendation uses item attributes when interaction histories are unavailable [18]; micro-video hashtag "
    "recommendation similarly considers cold-start users [19]. Our task instead ranks posts of creators withheld from model "
    "fitting. It uses neither user preference histories nor a personalized recommendation outcome. Cross-validation with "
    "dependent observations should match the intended generalization unit [8]; leakage studies explain how a favorable split "
    "can answer a different question [9,10]. We therefore compare post-random and creator-grouped protocols and separately "
    "assess ordering within held-out creators.")
d.run_in("Measurement and missingness.",
    "Views, attention and engagement are different constructs: YouTube viewing-duration studies [6], SnapUGC "
    "watch-percentage measurements [5] and exposure-level short-video behavior [7] use information absent from ViTIED. "
    "Missing-value methods for prediction can exploit the observation pattern [20], but informative missingness can become "
    "unstable when the recording process changes [14]. Our contribution is an empirical audit of this risk in a public "
    "short-video corpus, including caption absence as well as duration coding.")

# 3 ------------------------------------------------------------------
d.h1("3", "Data and Study Design")
d.h2("3.1", "Corpus and provenance")
d.p("ViTIED releases two CSV files of publicly accessible TikTok posts collected for academic research [3].<fn/> The released "
    "files contain 7,409 initial-cohort and 1,705 streaming-cohort posts, with disjoint post identifiers and 348 creators in "
    "common. The initial file has four snapshots per post; streaming has three (two for one post). We keep the latest snapshot "
    "per post, yielding 9,114 posts from 384 creators. Scrapes span 23 June–2 July 2025. Cohort is excluded from the frozen "
    "feature sets and used only in recording-process diagnostics. Streaming counts often use rounded display strings: 1,111 "
    "latest view counts have this form. A common parser converts suffixes such as <tt>K</tt>/<tt>M</tt>, treats "
    "<tt>Share</tt> as missing (258 latest posts), and derives duration, cleaned text and publication-time features uniformly "
    "across files. Publication hour and weekday use the source’s UTC+07:00 timestamps; post age is a difference of UTC "
    "instants. Rounded counts remain a source limitation. We analyze the public CSVs as secondary data; their release does "
    "not grant permission to redistribute raw videos.")
d.p("The duration field is <tt>00:00</tt> or <tt>0</tt> for 4,704 posts (51.6%). All 383 posts with a photo-post URL are "
    "zero-coded, but so are 49.5% of video-URL posts, and 1,074 zero-coded posts have a positive duration in another scrape "
    "of the same post. A zero is therefore a recording state of unknown cause, not a measured length; we call these records "
    "<i>zero-coded</i> and do not interpret them as zero-length or sub-second videos. An archived-media index identifies MP4s "
    "for 4,348 corpus posts, including 858 latest zero-coded video posts. A selected diagnostic measures seven of these "
    "zero-coded files and seven positive-duration controls directly from MP4 container headers; it is not a representative "
    "sample or a new modeling cohort. Table 1 gives the corpus supports.")
d.caption("Table 1.", "Corpus support (latest snapshot per post). Age is hours from publication to that scrape.", keep_next=True)
d.table([["Subset", "Posts", "Creators", "Zero-coded (%)", "Median age (h)"],
         ["Entire corpus", "9,114", "384", "51.6", "590.0"],
         ["Initial (training file)", "7,409", "372", "51.4", "543"],
         ["Streaming (streaming file)", "1,705", "360", "52.6", "877"]],
        [4.4, 1.6, 1.8, 2.4, 2.6])
d.spacer(6)

d.h2("3.2", "Outcome definition")
d.p("The primary outcome is a retrospective rate proxy with fixed heuristic weights,")
rm = d.mr
y_line = (d.msub(rm("y"), rm("i")) + rm("=") + rm("log", True) + d.mdelim(
              rm("1+") + d.mfrac(
                  rm("min", True) + d.mdelim(d.msub(rm("W"), rm("i")) + rm(",") + d.msubsup(rm("q"), rm(".99", True), rm("train", True))),
                  rm("max", True) + d.mdelim(d.msub(rm("T"), rm("i")) + rm(",") + rm("1 h", True)))))
w_line = (d.msub(rm("W"), rm("i")) + rm("=") + d.msub(rm("V"), rm("i")) + rm("+3") + d.msub(rm("L"), rm("i")) +
          rm("+5") + d.msub(rm("C"), rm("i")) + rm("+7") + d.msub(rm("S"), rm("i")) + rm("+4") + d.msub(rm("F"), rm("i")))
d.equation([y_line, w_line], "(1)")
d.p("where <i>V, L, C, S, F</i> are observed views, likes, comments, shares and saves, <i>T<sub>i</sub></i> is the time from "
    "publication to that row’s scrape, the cap is the 99th percentile of the outer training fold, and missing shares are "
    "filled with the training median. The same fixed heuristic weights are used throughout; they are not learned from "
    "viewers. Views dominate <i>W</i>; across the cohort (cap fitted on all posts for this descriptive check) the rank "
    "correlation of <i>y</i> with uncapped views per hour is 0.9988, so we read <i>y</i> as a <i>views-dominated retrospective "
    "average-rate proxy</i>, not audience retention or satisfaction. Median post age is 590.0 hours (range 30.8–22,403.6 h), "
    "and publication time and age exhibit almost perfect multicollinearity (Spearman <i>ρ</i> = −0.993). A secondary outcome, "
    "<i>y</i><sup>(2)</sup> = log(1 + <i>V<sub>i</sub></i>/max(<i>T<sub>i</sub></i>, 1 h)), has no cap. For growth (RQ4) we use two "
    "scrape-to-scrape targets: log[1 + min{(<i>V</i><sub>last</sub> − <i>V</i><sub>first</sub>)/Δ<i>t</i>, <i>q</i>}] over posts "
    "with at least 24 hours between scrapes (9,009 posts), and the same quantity to the snapshot closest to 48 hours after the "
    "first (1,889 posts, window 42–54 h). For these targets the duration fields come from the first snapshot, so no "
    "later-scrape information enters the inputs. Growth is measured at unequal initial ages and is not a forecast.")

d.h2("3.3", "Input feature sets")
d.p("Three fixed input sets are compared (Table 2). Set A has six metadata features (publication time and recorded duration): "
    "duration in seconds, publication hour, its sine and cosine, weekday and a weekend indicator. In the primary flag mode the "
    "duration-missing indicator is one more input column, so the models use 7, 27 and 391 columns for A, B and " + BE5 + " "
    "(Table 2). Set B adds text: caption and hashtag strings are each vectorized with a 500-term TF–IDF vocabulary (minimum "
    "document frequency three) and reduced to ten SVD dimensions, with vectorizers and SVD fitted on the outer training fold "
    "only. Set " + BE5 + " replaces the 20 SVD columns with a frozen 384-dimensional multilingual E5-small embedding [12] of "
    "the combined caption and hashtag text (<tt>query:</tt> prefix, masked mean pooling, L2 normalization, no fine-tuning). E5 "
    "was recomputed for all posts; its settings and text/embedding hashes are recorded, but its exact model revision was not "
    "retained. Scrape-time counts (followers, creator totals, music usage, engagement counts) and post age are excluded from "
    "every set. Because E5 is a pretrained representation, it is reported as a text-representation sensitivity, not as a "
    "validated measure of content.")
d.caption("Table 2.", "Fixed input sets. Scrape-time counts and post age are excluded from all sets. Parentheses give the column "
          "count in flag mode, which adds the duration-missing indicator.", keep_next=True)
d.table([["Set", "Information", "Features"],
         ["A", "Publication time and recorded duration", "6 (7)"],
         ["B", "A + TF–IDF/SVD of caption and hashtags (10+10)", "26 (27)"],
         [BE5, "A + frozen E5-small embedding of caption and hashtags", "390 (391)"]],
        [1.4, 8.0, 2.2], aligns=["l", "l", "r"])
d.spacer(6)
d.run_in("Duration handling.",
    "We define seven duration treatments (evaluated later in Table 4). <i>Raw</i> keeps recorded duration. <i>Flag</i>, the "
    "primary setting, replaces zero-coded values with missing and adds an indicator; CatBoost handles missing values natively "
    "and Ridge uses training-median imputation. <i>Drop</i> removes both columns. <i>Repair</i> fills zeros from a positive "
    "value at another scrape and flags the remaining zeros. This uses later information and is a sensitivity only. "
    "<i>Photo</i> adds a photo-URL indicator to raw duration. Two further arms retain the original zero flag while dropping "
    "or repairing the value. Fig. 1b plots six arms, omitting photo.")

d.h2("3.4", "Creator variance and top-decile concentration")
d.p("A one-way random-effects decomposition of <i>y</i> gives ICC = 0.756, so most modeled variance lies between creators. "
    "Top-decile posts are concentrated: Gini = 0.781, 49.7% of creators have no top-decile post, and 28 creators account for "
    "half of them. These are descriptive statistics for this retrospective outcome; they do not identify a causal creator "
    "effect. They motivate reporting pooled, within-creator and top-decile ranking separately.")

# 4 ------------------------------------------------------------------
d.h1("4", "Experimental Protocol")
d.run_in("Splits.",
    "Five <tt>GroupShuffleSplit</tt> seeds (42, 123, 456, 789, 1010) partition the 384 creators into 307 training and 77 test "
    "creators with zero overlap in each split. Test creators recur across seeds, so five seed scores are not five independent "
    "samples. Imputation, target caps, text vectorizers and all model fitting use the outer training partition only. A "
    "separate protocol audit compares <tt>KFold</tt>(5) over posts with <tt>GroupKFold</tt>(5) over creators. Its grouped "
    "mean is 0.375 for set B, whereas the main repeated-shuffle benchmark mean is 0.388; gaps are calculated only within the "
    "matched five-fold audit. Test creators have no training posts and account-level totals are excluded, so a "
    "creator-history baseline is unavailable without test-label leakage; the random references below and the indicator-only "
    "model in Table 5 serve as simple references.")
d.run_in("Models.",
    "CatBoost [11] uses 500 iterations, learning rate 0.05, depth 6, RMSE loss and seed 0. A standardized Ridge model [21], "
    "with its penalty chosen from 20 log-spaced values by five-fold creator-grouped cross-validation, serves as a linear "
    "reference for sets A and B. Hyperparameters were fixed without test-fold tuning. The CPU implementation uses Python 3.10, "
    "CatBoost 1.2 and scikit-learn 1.7; E5 extraction uses PyTorch and Transformers. Exact installed versions are recorded in "
    "the reproduction materials. An independent A/B implementation reproduced split means within about 0.005 in <i>ρ</i>; "
    "this discrepancy is distinct from sampling uncertainty.")
d.run_in("Metrics and inference.",
    "The primary point contrast is the mean of held-out Spearman <i>ρ</i> differences across the five creator-disjoint splits. "
    "We also report Spearman after centering the outcome and prediction within each test creator with at least two posts and "
    "nonconstant values, plus top-decile retrieval. Let <m>𝒜</m><sub><i>s</i></sub> contain the test appearances (<i>s, i</i>) "
    "in seed <i>s</i>, and <m>𝒜 = ⊎<sub>s</sub> 𝒜<sub>s</sub></m>. Labels retain their fold-specific training cap. For "
    "model/input specification <i>m</i>, let <i>R<sub>m</sub></i>(<i>D</i>) be Spearman on <i>D</i>, using average ranks for "
    "ties. For candidate <i>c</i> and baseline <i>b</i>,")
A = rm("𝒜"); As = d.msub(A, rm("s"))
Rc = lambda x: d.msub(rm("R"), rm("c")) + d.mdelim(x)
Rb = lambda x: d.msub(rm("R"), rm("b")) + d.mdelim(x)
d.equation([d.msub(d.mhat(rm("Δ")), rm("pool", True)) + rm("=") + Rc(A) + rm("−") + Rb(A),
            d.msub(d.mhat(rm("Δ")), rm("seed", True)) + rm("=") + d.mfrac(rm("1"), rm("S")) +
            d.msum(rm("s=1"), rm("S"), rm("[") + Rc(As) + rm("−") + Rb(As) + rm("]"))], "(2)")
d.p("Three summaries of within-creator ranking are distinct. The main table averages creator-centered Spearman over the five "
    "splits, centering raw outcomes and predictions separately within each creator in each split. A concatenated-appearance "
    "score instead centers once after joining all test appearances. Macro Spearman averages separate per-creator correlations "
    "for creators with at least ten held-out posts, giving each eligible creator equal weight. We report the first as the "
    "main within-creator level; the latter two are descriptive diagnostics and need not coincide.")
d.p("The split-mean contrast <i>Δ̂</i><sub>seed</sub> is the primary audit estimand; <i>Δ̂</i><sub>pool</sub> over 9,096 appearances of "
    "6,218 posts by 264 creators is a separate diagnostic. This estimand revision followed inspection of the earlier pooled "
    "analysis and was not preregistered. Pooling measures ordering across test appearances, whereas the split mean averages "
    "separately fitted models. Cross-split prediction scales and target caps can affect pooled ordering. These appearances are "
    "not independent. Each of 2,000 paired bootstrap draws resamples unique creators from their union and applies the same "
    "multiplicities to all seed appearances. We recompute a paired contrast within each split and average the five contrasts "
    "for every draw. Nominal 95% percentile intervals use the 2.5th and 97.5th percentiles. Bonferroni-adjusted 97.5% "
    "intervals (1.25th–98.75th percentiles) apply to the two primary split-mean contrasts, B−A and " + BE5 + "−B (CatBoost, "
    "primary outcome, flag mode). Other saved-output intervals in this paper were originally computed for pooled contrasts "
    "and are labeled as such. Inference is exploratory and conditional on the saved fits and reused splits.")
d.run_in("Recording-process diagnostic (post hoc).",
    "We summarize zero coding and caption absence by creator, cohort, latest scrape day and age quartile. Caption absence "
    "means a missing or whitespace-only source caption in the benchmark table. Additional CatBoost fits use the same five "
    "creator-disjoint splits and training-fold target construction. The control inputs are log post age, cohort, scrape day "
    "and hour, and publication hour and weekday; we add duration and caption-absence indicators separately and jointly. All "
    "four arms use the fixed main CatBoost settings. All recording-process contrasts receive nominal 95% creator-bootstrap "
    "intervals and lie outside the two primary contrasts; these diagnostics are not a second confirmatory family. To test "
    "text increments after these controls, we also append log age, cohort, scrape day and hour to each original flag-mode "
    "A/B/E5 set (retaining its publication-time features). Separately, we add an explicit caption-absence indicator to each "
    "original set without the extra controls. We compare B−A and E5−B within each matched specification, and bootstrap the "
    "change in each gain against the frozen specification using the same resampled creators. The asymmetric B−(A+caption "
    "flag) check asks whether making absence explicit in the metadata baseline reduces the apparent text increment. A "
    "separate full-corpus descriptive check residualizes average outcome and indicator ranks on creator fixed effects, "
    "cohort, scrape day and a cubic spline in log age (five knots); their residual correlation summarizes remaining linear "
    "rank association. These scrape-time controls diagnose the recording process, rather than define publication-time inputs.")
d.run_in("Retrieval and random reference.",
    "For <i>n</i> test appearances, <i>k</i> = max(1, ⌈0.1<i>n</i>⌉). Precision is the overlap of true and predicted top-<i>k</i> "
    "sets divided by <i>k</i>. NDCG uses min-shifted linear gains <i>g<sub>i</sub></i> = <i>y<sub>i</sub></i> − min <i>y</i>, "
    "logarithmic discounts <i>w<sub>r</sub></i> = 1/log<sub>2</sub>(<i>r</i>+1) and ideal discounted gain <i>Z</i> [13]. It "
    "averages predicted-score ties and is zero if <i>Z</i> = 0; precision uses NumPy <tt>argsort</tt>-selected boundary ties. "
    "Under uniform random ordering, expected precision is <i>k/n</i> and expected NDCG is <i>ḡ</i> "
    "Σ<sub>r=1</sub><sup>k</sup> <i>w<sub>r</sub></i>/<i>Z</i>. These reference expectations were checked against seeded permutations.")

# 5 ------------------------------------------------------------------
d.h1("5", "Results")
d.h2("5.1", "RQ1: effect of the evaluation unit")
d.p("With five folds in both protocols, post-random and creator-grouped CatBoost scores on the primary outcome differ little "
    "for metadata alone (set A: 0.355 versus 0.346, gap +0.01) but strongly with TF–IDF/SVD text (set B: 0.572 versus 0.375, "
    "gap +0.20) and moderately with E5 text (" + BE5 + ": 0.496 versus 0.413, gap +0.08); see Table 3 and Fig. 1a. The "
    "held-out posts of the two protocols differ, so the gaps are descriptive cross-protocol comparisons, not estimates of leakage.")
d.figure(str(HERE / "fig1_en.png"), 11.0)
d.caption("Fig. 1.", "(a) CatBoost <i>ρ</i> under creator-grouped and post-random five-fold protocols; the held-out posts differ, so "
          "the gap is descriptive. (b) Mean held-out <i>ρ</i> over five creator-disjoint splits for the three input sets under "
          "six duration treatments (of the seven in Table 4, omitting raw + photo-URL flag). Markers are vertically offset for "
          "visibility; keeping the zero indicator recovers much of the lost value.")
d.spacer(4)
d.p("To ask whether the gap reflects post-level text content or creator-level text style, we permuted the complete "
    "text-feature rows among the posts of the same creator, separately in the training and test partitions (three permutation "
    "seeds). This keeps each creator’s text distribution but removes the alignment with the individual post. Post-random "
    "<i>ρ</i> falls only to 0.561 for B and 0.484 for " + BE5 + ", so the gaps remain (+0.187 and +0.083), and creator-grouped "
    "scores change by at most 0.012. The pattern is consistent with text features acting mainly as a creator-level signature, "
    "but it does not prove that mechanism: creator-level topic, audience or quality would behave in the same way.")
d.caption("Table 3.", "Post-random versus creator-grouped five-fold CatBoost <i>ρ</i> on the primary outcome (flag mode); the "
          "held-out sets differ.", keep_next=True)
d.table([["Set", "Post-random <i>ρ</i> (SD)", "Creator-grouped <i>ρ</i> (SD)", "Gap"],
         ["A", "0.355 (0.007)", "0.346 (0.051)", "+0.01"],
         ["B", "0.572 (0.011)", "0.375 (0.046)", "+0.20"],
         [BE5, "0.496 (0.014)", "0.413 (0.056)", "+0.08"]],
        [1.6, 3.6, 4.6, 1.8])
d.spacer(6)

d.h2("5.2", "RQ2: duration and its zero-coded indicator")
d.p("Duration treatment produces larger score changes than the text-representation contrast in these fitted specifications "
    "(Table 4). Flag-minus-drop has bootstrap mean 0.281 [0.213, 0.347] for A, 0.166 [0.116, 0.216] for B and 0.109 [0.067, "
    "0.151] for " + BE5 + " (95% percentile intervals). These duration summaries are bootstrap means, not original pooled "
    "estimates. The indicator-only and keep-flag treatments distinguish the recording state from the recorded value. These are "
    "model-dependent ablations rather than causal attributions. Table 5 includes indicator-only and time-only baselines. Adding "
    "time to the indicator gives split-mean −0.000 but bootstrap-mean +0.083 [+0.049, +0.116], preventing a claim of extra time "
    "signal. An indicator-only fit has only two prediction levels within each split. Across splits their fitted levels differ, "
    "so concatenation changes cross-split ordering and the tie structure before creator resampling. This makes a pooled "
    "contrast different from an average of within-split contrasts; ties alone have not been isolated as the cause of the "
    "discrepancy.")
d.caption("Table 4.", "Mean held-out <i>ρ</i> (five creator-disjoint splits, CatBoost, primary outcome) under seven duration "
          "treatments. Differences between rows are split-mean differences; the text reports paired creator-bootstrap means "
          "with 95% intervals, which differ slightly.", keep_next=True)
d.table([["Duration treatment", "A", "B", BE5],
         ["Raw", "0.362", "0.391", "0.431"],
         ["Flag (primary)", "0.361", "0.388", "0.426"],
         ["Drop value and flag", "0.087", "0.223", "0.321"],
         ["Repair, flag remaining zeros", "0.329", "0.354", "0.400"],
         ["Raw + photo-URL flag", "0.359", "0.387", "0.430"],
         ["Drop value, keep flag", "0.316", "0.365", "0.414"],
         ["Repair value, keep original flag", "0.370", "0.399", "0.431"]],
        [6.0, 1.8, 1.8, 1.8])
d.spacer(8)
d.caption("Table 5.", "Zero-duration indicator and time features, CatBoost, primary outcome, mean over five splits.", keep_next=True)
d.table([["Inputs", "#", "Pooled <i>ρ</i> (SD)", "Centered <i>ρ</i>", "NDCG@10%", "P@10%"],
         ["Zero-duration indicator only", "1", "0.316 (0.104)", "0.129", "0.596", "0.150"],
         ["Time features only", "5", "0.087 (0.027)", "0.024", "0.537", "0.116"],
         ["Indicator + time features", "6", "0.316 (0.086)", "0.092", "0.604", "0.191"],
         ["Set A (flag mode)", "7", "0.361 (0.070)", "0.114", "0.696", "0.224"]],
        [4.0, 0.6, 2.1, 1.7, 2.0, 1.4])
d.spacer(8)
d.p("A repair that fills zeros from another scrape and drops the indicator of the repaired posts is worse than the flag "
    "treatment (set A: 0.329 versus 0.361); filling the same values while keeping the original indicator (last row of Table 4) "
    "restores or slightly exceeds the flag-level scores, which suggests that the loss under repair comes from removing the "
    "recording state rather than from the repaired values, although these treatments cannot test this further. Adding an "
    "indicator of a photo-post URL, which is read from the post URL, to the raw treatment gives no gain (photo minus raw: "
    "−0.002 [−0.006, +0.001] for A, −0.004 [−0.010, +0.002] for B, −0.001 [−0.008, +0.005] for " + BE5 + "). These results "
    "say that most of the apparent predictive value of the duration field comes from whether it was recorded as zero. They do "
    "not say why: the zero-coded state may reflect post type, scraping conditions or platform behavior, and the corpus cannot "
    "separate these.")
d.p("Direct inspection of the selected archived MP4s gives 15.883–69.567 seconds for all seven zero-coded video posts; seven "
    "positive-duration controls differ from their recorded integer seconds by at most 0.938 seconds. This verifies that some "
    "zero-coded records are not physically zero-length. The index’s 858 successful zero-coded video posts are a selected 18.2% "
    "of all zero-coded posts, and only 14 files were measured, so neither population prevalence nor model performance after "
    "media-duration substitution is identified.")

d.h2("5.3", "RQ3: text, within-creator and top-decile ranking")
d.p("Table 6 gives the flag-mode benchmark. Table 7 uses the split-mean estimand for the two primary contrasts and shows the "
    "concatenated-appearance point estimate only as a diagnostic. B−A is +0.027 (95% CI [−0.019, +0.073], adjusted CI "
    "[−0.024, +0.080]); both intervals include zero. " + BE5 + "−B is +0.038 (95% CI [+0.006, +0.067], adjusted CI [+0.002, "
    "+0.072]); both exclude zero. Secondary pooled-contrast checks give E5−B +0.040 [+0.007, +0.075] for views/hour, B−A "
    "+0.065 [+0.010, +0.117] and E5−B +0.033 [−0.001, +0.067] at the first snapshot, and Ridge B−A +0.050 [−0.000, +0.095] on "
    "the latest snapshot. These checks use nominal intervals and a different estimand.")
d.caption("Table 6.", "Creator-disjoint benchmark, primary outcome, flag mode, latest snapshot; mean over five splits (SD of pooled "
          "<i>ρ</i> across splits). The random row gives expected retrieval scores.", keep_next=True)
d.table([["Model", "Set", "Pooled <i>ρ</i> (SD)", "Centered <i>ρ</i>", "NDCG@10%", "P@10%"],
         ["CatBoost", "A", "0.361 (0.070)", "0.114", "0.696", "0.224"],
         ["CatBoost", "B", "0.388 (0.064)", "0.114", "0.680", "0.265"],
         ["CatBoost", BE5, "0.426 (0.089)", "0.106", "0.697", "0.276"],
         ["Ridge", "A", "0.353 (0.072)", "0.104", "0.686", "0.211"],
         ["Ridge", "B", "0.397 (0.077)", "0.088", "0.696", "0.259"],
         ["Random order", "–", "–", "–", "0.508", "0.100"]],
        [2.8, 1.2, 2.5, 2.0, 1.9, 1.6], mid_before=(6,))
d.note("Random-order expectations average P@10% = 0.1003 and NDCG@10% = 0.5079 over the five primary test sets (the "
       "random-order reference in Methods).")
d.spacer(8)
d.caption("Table 7.", "Two primary CatBoost contrasts on the latest-snapshot primary outcome. Intervals resample creators and "
          "recompute the mean of five within-split differences; the pooled diagnostic is a point estimate on concatenated "
          "appearances. Bonferroni intervals cover this two-contrast family.", keep_next=True)
d.table([["Contrast", "Split mean Δ", "Bootstrap mean", "95% CI", "97.5% Bonf. CI", "Pooled diagnostic Δ"],
         ["B−A", "+0.027", "+0.027", "[−0.019, +0.073]", "[−0.024, +0.080]", "+0.030"],
         [BE5 + "−B", "+0.038", "+0.037", "[+0.006, +0.067]", "[+0.002, +0.072]", "+0.041"]],
        [1.5, 2.0, 1.9, 2.3, 2.5, 2.0])
d.spacer(8)
d.p("For the primary outcome, the paired creator-bootstrap intervals show no evidence of within-creator or top-decile "
    "improvement. The main table’s creator-centered values are split means. For comparison, centering the concatenated "
    "appearances gives 0.1142, 0.1115 and 0.1059 for A/B/E5; macro within-creator Spearman is 0.104, 0.102 and 0.105 over 377 "
    "eligible creator–split evaluations. On the 236 creator–split groups where both the zero-indicator-only and E5 predictions "
    "vary (5,573 appearances), the paired centered E5-minus-indicator difference is −0.024 (95% CI [−0.056, +0.008]); the "
    "interval includes zero. These summaries use different weighting and centering units, as defined in the protocol.")
d.run_in("A second boosting model.",
    "To check that the pattern is not specific to CatBoost, we fitted one predeclared LightGBM configuration [22] (500 trees, "
    "learning rate 0.05, at most 31 leaves and depth 6, minimum 20 samples per leaf, seed 0, four threads, no tuning or early "
    "stopping) on the same splits, target and inputs. LightGBM split-mean <i>ρ</i> is 0.344, 0.371 and 0.418 for A/B/E5. Its "
    "original pooled B−A contrast is +0.028 [−0.017, +0.071], and E5−B is +0.051 [+0.020, +0.083], matching CatBoost’s "
    "interval pattern. The duration flag-minus-drop contrasts remain positive in both implementations.")
d.run_in("Matched text dimension.",
    "At 20 text dimensions, PCA-compressed E5 minus TF–IDF/SVD has pooled gain +0.0251 [−0.0045, +0.0544]. Full E5 minus "
    "compressed E5 gives +0.0161, with a 97.5% Bonferroni interval [−0.0019, +0.0341]. The first interval is nominal 95%; the "
    "second is adjusted within the separate dimension family. Thus, the representation gain cannot be attributed to semantic "
    "alignment independently of dimension.")

d.h2("5.4", "RQ4: growth between scrapes")
d.p("Table 8 replaces cumulative views per hour by growth between scrapes of the same post, with duration fields taken from "
    "the first scrape. Contrast centres in this subsection are bootstrap means with 95% percentile intervals. With at least 24 "
    "hours between scrapes (9,009 posts) pooled <i>ρ</i> is much higher with text than without: B−A is +0.192 [+0.144, +0.238], "
    "with NDCG@10% +0.103 [+0.058, +0.148] and P@10% +0.050 [+0.002, +0.097], while creator-centered <i>ρ</i> gives +0.004 "
    "[−0.033, +0.039]. E5 over TF–IDF/SVD gives pooled −0.003 [−0.025, +0.019], so there is no evidence of an E5 increment on "
    "this target. For growth to the scrape nearest 48 hours (1,889 posts) the intervals include zero for B−A (+0.072 "
    "[−0.019, +0.150]) and for " + BE5 + "−B (+0.021 [−0.056, +0.101]). The text increment is resolved in pooled and top-decile "
    "metrics in the variable ≥24-hour condition, but not within creators, and it remains inconclusive in the near-48-hour "
    "condition. These conditions differ in support and initial age, so this is not an isolated horizon effect; the pattern is "
    "consistent with text again carrying creator-level information.")
d.caption("Table 8.", "Growth targets between scrapes (CatBoost, flag mode with first-scrape duration, five creator-disjoint "
          "splits).", keep_next=True)
d.table([["Window", "Set", "Pooled <i>ρ</i> (SD)", "Centered <i>ρ</i>", "NDCG@10%", "P@10%"],
         ["≥24 h", "A", "0.273 (0.025)", "0.047", "0.443", "0.180"],
         ["≥24 h", "B", "0.460 (0.027)", "0.053", "0.532", "0.234"],
         ["≥24 h", BE5, "0.457 (0.015)", "0.044", "0.525", "0.187"],
         ["≈48 h", "A", "0.121 (0.056)", "0.069", "0.360", "0.165"],
         ["≈48 h", "B", "0.190 (0.046)", "0.053", "0.410", "0.183"],
         ["≈48 h", BE5, "0.207 (0.066)", "0.002", "0.422", "0.197"]],
        [2.2, 1.2, 2.6, 2.0, 2.0, 1.6], mid_before=(4,))
d.spacer(8)

d.h2("5.5", "RQ2b: recording process and caption completeness")
d.p("Zero-coded duration is not constant for most creators: 237 of 384 creators have both recording states, while 106 have "
    "only zeros and 41 have none. Its prevalence spans 16.7–89.4% across latest scrape days and 44.3–61.5% across post-age "
    "quartiles. The two cohorts have similar overall zero shares (Table 1); cohort membership alone therefore misses much of "
    "this heterogeneity. Scrape logs are needed to distinguish creator composition, post type and recording conditions.")
d.p("Controls alone reach split-mean <i>ρ</i> = 0.386, close to set B’s 0.388 and above set A’s 0.361 on the same splits. This "
    "is a joint age/cohort/scrape-time model, not an age-only result. Age also appears in the outcome denominator, so this "
    "comparison directly illustrates the retrospective nature of the task. Table 9 tests the remaining text increments on a "
    "common control background.")
d.p("Captions are absent for 8.6% of posts (initial 8.1%, streaming 10.6%). An absent caption already yields a zero caption "
    "TF–IDF vector, although hashtags may remain. Caption absence adds a small increment to controls alone (+0.018 [+0.005, "
    "+0.031]); explicit caption-flag fits leave the change in the text gain unresolved. The explicit flag gives the metadata "
    "model direct access to caption absence.")
d.caption("Table 9.", "Post-hoc recording diagnostics. Levels are five-split mean <i>ρ</i>; gains are original pooled contrasts with "
          "nominal 95% creator-bootstrap intervals (2,000 draws). Each row names its comparator; A/B/E5 retain flag-mode "
          "features.", keep_next=True)
d.table([["Inputs", "Mean <i>ρ</i>", "Pooled gain [95% CI]"],
         ["(a) Recording indicators on controls"],
         ["Controls only", "0.386", "—"],
         ["Controls + zero (vs. controls)", "0.469", "+0.088 [+0.049, +0.127]"],
         ["Controls + caption flag (vs. controls)", "0.400", "+0.018 [+0.005, +0.031]"],
         ["Controls + both flags (vs. zero arm)", "0.471", "+0.003 [−0.005, +0.010]"],
         ["(b) Text contrasts with controls or caption flags"],
         ["A + controls (vs. controls)", "0.494", "+0.115 [+0.078, +0.154]"],
         ["B + controls (vs. A + controls)", "0.543", "+0.048 [−0.001, +0.102]"],
         [BE5 + " + controls (vs. B + controls)", "0.572", "+0.031 [+0.005, +0.058]"],
         ["A + caption flag (vs. A)", "0.361", "−0.001 [−0.006, +0.005]"],
         ["B + caption flag vs. A + caption flag", "0.389", "+0.031 [−0.013, +0.079]"],
         ["B vs. A + caption flag", "0.388", "+0.030 [−0.015, +0.078]"]],
        [6.6, 2.0, 3.6], aligns=["l", "c", "c"], merged=(1, 6), mid_before=(1, 6))
d.spacer(8)
d.p("The change in B−A gain with controls is +0.018 [−0.027, +0.066]. The change in E5−B gain with controls is −0.009 [−0.041, "
    "+0.022]. The change in B−A gain with caption flags in both sets is +0.002 [−0.008, +0.010]. The distinct baseline-only "
    "contrast B−(A+caption flag) is +0.030 [−0.015, +0.078]. These intervals are too wide to establish stability or rule out "
    "attenuation on the scale of the original gains. With creator fixed effects and measured time/cohort controls, the "
    "descriptive full-corpus partial rank correlations remain −0.139 for zero coding and −0.037 for caption absence. These "
    "diagnostics characterize observed associations without identifying a scraper mechanism.")
d.run_in("Age-control sensitivity (post hoc).",
    "Using the same cohort, scrape day/hour and publication hour/weekday controls, the split-mean increment of the "
    "zero-duration indicator is +0.068 (95% CI [+0.036, +0.101]) without log post age and +0.083 ([+0.046, +0.120]) with it. "
    "The paired gain change is +0.016 ([−0.007, +0.037]). The increment persists in both specifications, but the change "
    "interval includes zero. Publication calendar features in these diagnostic fits use UTC to match the original "
    "recording-control analysis; the frozen benchmark’s publication features use source UTC+07:00. Neither diagnostic "
    "configuration is a publication-time model because scrape-time fields enter the controls.")
d.run_in("Share-string sensitivity (post hoc).",
    "Treating the 258 latest <tt>Share</tt> strings as numeric zero instead of training-median missing values and refitting "
    "CatBoost on the same five splits changes the primary split-mean B−A contrast to +0.030 (95% CI [−0.017, +0.074]) and "
    "E5−B to +0.039 ([+0.005, +0.069]). The paired changes relative to the original specification are +0.003 ([−0.003, "
    "+0.010]) and +0.001 ([−0.008, +0.009]), respectively. These exploratory intervals do not resolve the meaning of "
    "<tt>Share</tt>; they show the main text contrast is not materially altered under this particular recoding.")

# 6 ------------------------------------------------------------------
d.h1("6", "Discussion and Limitations")
d.run_in("What the evidence supports.",
    "Three findings emerge. First, creator-disjoint scores are lower than post-random scores when text is used, and "
    "within-creator text permutation preserves much of the gap. Creator topic, audience and quality remain possible "
    "explanations. Second, zero coding carries much of the metadata signal and retains an increment after measured "
    "time/cohort controls. The recording audit documents variation across creators and scrape dates and explicitly checks "
    "caption absence. Third, the text increment depends on representation and snapshot; matched-dimension evidence remains "
    "inconclusive. The gain-change intervals are too wide to establish stability or rule out attenuation on the scale of the "
    "original text gains. Primary-outcome intervals give no evidence of within-creator or top-decile improvement, whereas "
    "variable-window growth shows pooled and retrieval gains for B over A. LightGBM gives a similar primary pattern. These "
    "are complementary diagnostics on one corpus, not independent replications.")
d.run_in("Construct and measurement limits.",
    "The outcome is a views-dominated average rate at unequal post ages, without retention, exposure counts or a common "
    "forecast horizon. Age exhibits almost perfect multicollinearity with publication time and also enters the target "
    "denominator. Growth targets reduce, but retain, unequal initial-age dependence; streaming counts are rounded display "
    "strings. The associations support no causal content-effect or early-virality claim. The cause of zero duration remains "
    "unknown. Only 1,074 zeros have a positive value at another scrape, and later-scrape repair is unavailable as a "
    "publication-time input. The selected MP4 check establishes nonzero duration in seven records but neither validates all "
    "archived files nor supplies a representative repaired-duration cohort. A four-arm media-duration refit was therefore not "
    "performed. E5’s exact revision was not retained, and its suitability for Vietnamese social-media captions was not "
    "validated here.")
d.run_in("Statistical limits.",
    "The five splits reuse creators. Creator-bootstrap intervals quantify variation over represented creators, conditional on "
    "the saved fits; they do not include model-refitting uncertainty. Separate adjustments cover the primary and "
    "matched-dimension families only. Cross-model ordering affects pooled inference, as the indicator diagnostic illustrates. "
    "Recording-process checks and gain-change intervals are post hoc and nominal. Creator fixed-effect residual correlations "
    "are descriptive full-corpus summaries. The study covers two boosting implementations and a linear reference, with no "
    "test-fold tuning; transportability to other models and corpora remains open. Due to compute constraints, text "
    "permutations were conducted over three repeated seeds. A creator-grouped ranking loss or residualized target is a "
    "follow-up, not an evaluated method here.")
d.run_in("Ethics and reproducibility.",
    "We reuse the public ViTIED CSVs [3] and an academic index of 4,348 posts previously downloaded from public URLs. Among "
    "zero-duration posts, only 18.2% had successful downloads, representing a strongly selected subset; we therefore avoid an "
    "unrepresentative full refit and directly verify container headers for 14 sample MP4 files. Raw media are not "
    "redistributed to comply with platform terms. The accompanying repository contains code, seeds, splits, saved "
    "predictions, generated tables and verification instructions. The E5 embedding cache is omitted due to file size limits, "
    "but is reconstructible using the provided scripts and public multilingual E5-small model.")

# 7 ------------------------------------------------------------------
d.h1("7", "Conclusion")
d.p("This ViTIED audit shows that evaluation unit and recording state materially change retrospective reach-ranking scores. "
    "Zero coding carries much of the apparent metadata signal; seven inspected zero-coded MP4s have positive durations, and "
    "the indicator’s ranking increment persists with and without log-age control. The gain-change intervals remain too wide "
    "to establish stability or rule out attenuation on the scale of the original text gains. Dense text has a modest primary "
    "split-mean advantage, including under the zero-share sensitivity, but dimensionality and snapshot checks limit its "
    "interpretation, and within-creator and top-decile gains remain unresolved. Short-video benchmarks should report "
    "recording-state and caption-completeness checks alongside the evaluation unit and outcome horizon. The effect sizes "
    "remain specific to this corpus and observation process.")

d.h1("", "References")
exec(open(HERE / "refs.py", encoding="utf-8").read())
from docx.shared import Cm
for i, r in enumerate(REFS, 1):
    p = d.doc.add_paragraph(style="LNCS Ref")
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.6))
    p.add_run("%d.\t%s" % (i, r))

d.set_footnotes(["Public source: https://github.com/dthn-anna/ViTIED/tree/main/Dataset."])
d.save(str(OUT), "Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED", "Nga Le-Thi-Thu et al.")
print("saved", OUT)
