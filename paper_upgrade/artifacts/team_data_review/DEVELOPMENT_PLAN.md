---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/development-plan
title: DEVELOPMENT_PLAN
type: note
---

# Development plan — Paper P and Paper Q, 2026-10-27

P = ViTIED/ACIIDS v3; Q = supplied accepted TIDES/AICON paper. Reviews and acceptance/camera-ready restrictions are owner-supplied; independent venue confirmation for Q is **UNVERIFIED**. No training or manuscript edits performed. The proposal adds precise, testable audit definitions; standard identities and percentile conventions are **not new algorithms**. Novelty must rest on the empirical audit or a separately validated follow-up protocol.

## A. Transfer map

Locations below refer to `aciids_lncs_draft/submission_v3.tex`; table labels identify generated inputs unambiguously. “Covered” means answered or explicitly limited, not that the underlying limitation disappears.

| Q review point | Applicability to P / evidence in v3 | Verdict |
|---|---|---|
| R1 framing; R2/R3 strengths; PC analytical versus algorithmic novelty | Same distinction. Introduction, line 52: measurement study, no new predictor. | Covered; preserve. |
| R1 temporal availability; R2.3; R5.4 | Strong. Abstract 35, Introduction 44, Inputs 88 and Measurement validity 228 acknowledge scrape-time recording. No profile/history/comments are P inputs. Caption immutability at publication is also unestablished. | Covered as retrospective; prospective test is follow-up. |
| R2.1–2, R3 noise, R5.1: timeline/exposure confounding | Strong. Equation 1/line 85 defines the rate; `rhoTimeAge=-0.993`; Construct validity 225 discloses confounding. Dividing by age does not eliminate it. | Covered limitation; age-controlled design is follow-up. |
| R1 baseline detail; R2.1; R3; R5.2 history/trivial models | Partly transfers. `tab:flag` already gives time-only rho 0.087 and flag-only 0.316. **A is not time-only:** flag-mode A has duration, flag and five time features. No full calendar-date/post-index baseline is shown. | Cheap clarification; date/index audit follow-up. |
| R5.2 lag-1, last-k BS, history-only | Different information budget. A previously unseen training creator may have prior observable posts, but P explicitly excludes creator-history inputs. Test outcomes must not become history. | Follow-up under a separately declared history-permitted regime; not a missing permissible P baseline. |
| R2.5/R5.2 random P/NDCG references | Direct gap. Metrics line 116 names metrics but omits gain/tie conventions and random reference. | Cheap fix: B5 below. Constant predictions have undefined Spearman. |
| R5.2 learning-to-rank; R1/R3 within-creator objective | Partial. P's primary objective is pooled ranking, unlike Q's macro within-creator ranking. P separately reports centered and descriptive per-creator scores (`tab:contrasts`, RQ3). | Follow-up for a within-creator objective; no immediate model change. |
| R1 reproducibility; R2.5 feature list/LR/RF | P lists 7/27/391 flag-mode dimensions (`tab:budgets`), transformations and model settings; `tab:main` reports Ridge. P has no RF configuration requiring reporting. E5 revision missing. | Mostly covered; retain revision and narrowed reproduction limits. |
| R1 sequential ordering; R5.3,7 SHAP | P uses no SHAP and does not claim independent corroboration. Duration/text effects remain conditional on representation/model. | Covered; B2 prevents causal attribution language. |
| R5.3 constant features and rank importance | Not a direct P feature-group claim. Q's static-feature SHAP can explain levels or interactions, not necessarily within-creator ranking. | Follow-up: rank-based permutation and B6, with interaction caveat. |
| R2.4 BS formula | Not P's target; never import Q's BS into P's primary table. | Q reviewer-driven implementation check; B4. |
| R2.5/R5.6 CI construction, paired model differences | P line 116 and `tab:primary` specify paired creator clusters, original/seed/bootstrap estimates and adjusted family. `tab:lgbm` is descriptive, no superiority test. | Covered; B1 formalizes. Pairwise model testing only if a superiority claim is introduced. |
| R5.5 h_min sensitivity and attribution stability | P's `tab:thresh` filters evaluation only, leaving fitted models unchanged; it is not Q's history-depth experiment. | Covered; do not conflate thresholds. |
| R2.5/R3/R5.9/PC practical utility | P disclaims deployment, but broad no-tail-gain text conflicts with positive variable-window growth contrasts. | Cheap fix: prior A1–A3, scope to primary outcome; random reference is not utility validation. |
| R5.8 all-family improvement | P describes two fixed boosting implementations, expressly not model independence (179,231). | Covered; Q needs qualified text. |
| R2 minor/R5.10 literature, reference [14], caption | Q-specific bad citation/caption do not transfer literally. P still needs stronger content-versus-context positioning. | Cheap: Hessel plus missingness literature; remove irrelevant audiovisual detour. |
| PC style | P sections/keywords largely use sentence case; title remains title case. Style is not evidence of AI authorship or scientific invalidity. | Optional title/style pass only. |
| R4 mis-assigned software-engineering review | Unrelated to either study's science. | Ignore; owner may document mis-assignment. |

Verified primary sources: [Khosla et al., WWW 2014](https://people.csail.mit.edu/khosla/papers/www2014_khosla.pdf) compare image/social cues; [Hessel et al., WWW 2017](https://arxiv.org/abs/1703.01725) compare content/context for near-simultaneous same-community pairs; [Cheng et al., WWW 2014](https://arxiv.org/abs/1403.4608) study observed cascade growth; [Martin et al., WWW 2016](https://arxiv.org/abs/1602.01013) study predictability limits. These undermine blanket claims that relative popularity/context control is absent, but do not duplicate this exact audit. [Micro-video MMVED](https://arxiv.org/abs/2003.12724) and the [SMP overview](https://arxiv.org/abs/2405.10497) supply relevant popularity-model context; none supplies a directly comparable P score. [Missingness shifts](https://arxiv.org/abs/2406.16484) and [grouped validation](https://florianhartig.github.io/publications/roberts2017cross/) are established foundations.

## B. Derived definitions and numerical checks

### B1. Explicit estimands — include in P

Let \(\mathcal A_s=\{(s,i):i\text{ is tested in seed }s\}\), \(\mathcal A=\biguplus_s\mathcal A_s\), and \(c(i)\) identify creators. Labels \(y_{si}\) retain their fold-specific training cap. Define \(R_M(D)=\operatorname{corr}(\operatorname{rank}_D y,\operatorname{rank}_D\hat y_M)\), using average ranks for ties.

\[
\widehat\Delta_{pool}=R_C(\mathcal A)-R_B(\mathcal A),\qquad
\widehat\Delta_{seed}=S^{-1}\sum_s[R_C(\mathcal A_s)-R_B(\mathcal A_s)].
\]

For draw \(b\), sample \(G\) creators with replacement from the \(G\) represented creators, retain every selected creator's seed appearances, and recompute both scores on the same multiset \(\mathcal A_b^*\). Distinguish duplicate cluster copies when computing within-cluster quantities.

\[
\Delta_b^*=R_C(\mathcal A_b^*)-R_B(\mathcal A_b^*),\quad
\bar\Delta^*=B^{-1}\sum_b\Delta_b^*,\quad
CI_{1-\alpha}=[Q_{\alpha/2},Q_{1-\alpha/2}],\quad
CI^{Bonf}_{m}=[Q_{\alpha/(2m)},Q_{1-\alpha/(2m)}].
\]

Correlation is nonlinear and pooling changes cross-seed comparisons; consequently these centers need not agree. With \(B=2000,m=2,\alpha=.05\), adjusted quantiles are .0125/.9875. Rechecked 9,096 appearances, 6,218 posts, 264 creators; original/seed/bootstrap E5−B = **.040771/.037993/.041228**. Intervals remain exploratory and conditional on saved fits; a family of two does not correct the entire analysis history.

### B2. Recording-state contrast — optional one-line P definition

Fix other inputs \(X\), model recipe and evaluation. Let \(D=X\), \(I=X+\text{original zero flag}\), \(F=I+\text{recorded duration}\). Here “indicator only” means **relative to X**, not necessarily the one-column F0 baseline.

\[
\underbrace{R_F-R_D}_{T}=\underbrace{R_I-R_D}_{M}+\underbrace{R_F-R_I}_{V},\qquad
a=M/T\quad(T\ne0),\qquad a_b^*=M_b^*/T_b^*.
\]

Adding/subtracting \(R_I\) proves the identity. It holds for original scores, seed means, and matched-draw bootstrap means separately. This is an ordered, model-dependent performance decomposition, not explained variance or causal attribution. Shares can be negative or exceed one; do not summarize a ratio if its denominator is unresolved near zero. A percentile interval requires **joint draws**, not ratios of marginal CI endpoints.

| Set | M bootstrap mean | V bootstrap mean | T bootstrap mean | M-mean/T-mean, descriptive only |
|---|---:|---:|---:|---:|
| A | .234607 | .046802 | .281408 | .833688 |
| B | .144212 | .021959 | .166171 | .867852 |
| E5 | .095310 | .013193 | .108502 | .878411 |

All three identities pass to floating-point tolerance. These ratios are **not original share estimates or means of draw-wise ratios**. Share CIs are **UNVERIFIED/unavailable** from retained marginal summaries: X1/X2 arm predictions/joint draws are not saved in `standard_ab_v2`. Do not retrain merely to add this ratio before submission.

### B3. Creator structure in ranks — artifact now, follow-up result

On the same appearance sample let \(U=\operatorname{rank}(y)\), \(V=\operatorname{rank}(\hat y)\). With empirical population moments and creator weights \(n_c/N\), write \(U=\bar U_c+U'\), \(V=\bar V_c+V'\). Group residual sums vanish, so both cross terms vanish:

\[
\rho=\frac{\operatorname{Cov}(\bar U_c,\bar V_c)}{\sigma_U\sigma_V}
 +\frac{\mathbb E_c\operatorname{Cov}_c(U,V)}{\sigma_U\sigma_V}
 =\rho_B\sqrt{\eta_U\eta_V}+\rho_W\sqrt{(1-\eta_U)(1-\eta_V)},
\quad \eta_U=\frac{\operatorname{Var}(\bar U_c)}{\operatorname{Var}(U)}.
\]

Define \(\eta_V\) similarly; \(\rho_B\) correlates weighted group means, \(\rho_W\) correlates global-rank residuals. Use covariance terms directly if a component variance is zero. Cauchy–Schwarz yields a between-component bound \(\sqrt{\eta_U\eta_V}\); for creator-constant predictions, \(|\rho|\le\sqrt{\eta_U}\). This is a descriptive ceiling, not a deployable predictor.

| Saved pooled appearances | rho | Between component | Within component |
|---|---:|---:|---:|
| A | .358920 | .314274 | .044646 |
| B | .388506 | .351665 | .036841 |
| E5 | .429277 | .394689 | .034588 |

Each sum is exact; \(\eta_U=.762720\). Neither this quantity nor \(\rho_W\) equals P's raw-outcome ICC or Spearman after centering raw values. The E5−B gain decomposes into approximately +.043024 between and −.002253 within components; changing normalization is included. No mechanism, significance, or causal share follows. Report the existing paired \((\Delta_{pool},\Delta_{centered})\) intervals; zero-crossing within intervals establish unresolved gain, not absence.

### B4. Breakout Score correction — Q implementation gate

For \(H\ge1\), \(L,E\ge0\), \(L+E\le H\), the target's average rank among history plus itself is \(r=1+L+E/2\). Therefore:

\[
BS_{printed}=100\frac{r}{H+1}\in[100/(H+1),100],\qquad
BS_{mid}=100\frac{r-1/2}{H+1}\in[50/(H+1),100-50/(H+1)].
\]

Thus the printed “[0,100]” is a valid containing interval; it is not the attainable range. When \(L=H\), printed BS=100. When all history ties, printed BS=\(50+50/(H+1)\), whereas midpoint BS=50. If the intended reading is comparison against history alone, use the distinct empirical mid-distribution:

\[
BS_{history}=100(L+E/2)/H\in[0,100],\qquad
BS_{printed}-BS_{mid}=50/(H+1).
\]

At H=20, printed range is [4.7619,100], midpoint [2.3810,97.6190]. Exhaustive checks find ordering reversals when H varies. **Do not silently replace the equation while retaining results.** Inspect Q's generating code: correct a print-only error to match code, or retain the implemented score with precise interpretation; changing implemented labels requires reviewer-driven reruns and owner/venue authorization. Q code/results are **UNVERIFIED** here.

For a tie-randomized percentile, \(U_0\sim Uniform(0,1)\) independent gives:

\[
BS_{rand}=100\frac{L+U_0(E+1)}{H+1},\quad
\mathbb E_{U_0}BS_{rand}=BS_{mid}.
\]

It spreads the target over its complete tie block. Uniform calibration additionally requires exchangeability; temporal drift invalidates that assumption. Prefer deterministic midpoint scoring for reproducibility.

An age-aware follow-up uses a fixed-horizon outcome \(Z_i^\tau\), e.g. \(\log(1+V_i(t_i+\tau))\), and only matured, recorded history:

\[
\mathcal H_i^\tau=\{j:c_j=c_i,\ t_j+\tau<t_i,\ o_j^\tau\le t_i\},\quad
L_i^\tau=\sum_{j\in\mathcal H_i^\tau}\mathbf1[Z_j^\tau<Z_i^\tau],\quad
E_i^\tau=\sum_{j\in\mathcal H_i^\tau}\mathbf1[Z_j^\tau=Z_i^\tau].
\]

Substitute these into the chosen midpoint formula; \(o_j^\tau\) is when the horizon measurement became available. Target labels mature later; inputs/history must be available at \(t_i\). Snapshot counts cannot reconstruct this. Even \(W(a)/a\) retains age dependence when \(W(a)=\lambda a^\beta\), since it equals \(\lambda a^{\beta-1}\). Reach versus interaction-rate numerator/denominator must be frozen first.

### B5. Exact random metric reference — include in P

For one test set, \(n\) posts, \(k=\max(1,\lceil.1n\rceil)\), \(g_i=y_i-\min y\), \(w_r=1/\log_2(r+1)\), \(Z=\sum_{r=1}^k w_rg_{(r)}\) in descending ideal order. A uniform random permutation includes each fixed top-k item with probability k/n and assigns mean gain to every position:

\[
\mathbb E P@k=k/n,\qquad
\mathbb E NDCG@k=\frac{\bar g\sum_{r=1}^k w_r}{Z}\quad(Z>0).
\]

With population gain variance \(\sigma_g^2\), sampling without replacement also gives:

\[
\operatorname{Var}(P@k)=\frac{(n-k)^2}{n^2(n-1)},\qquad
\operatorname{Var}(NDCG@k)=\frac{\sigma_g^2[n\sum w_r^2-(\sum w_r)^2]}{(n-1)Z^2}.
\]

The first follows from hypergeometric overlap; the second from distinct sampled gains having covariance \(-\sigma_g^2/(n-1)\). For constant gains, implementation NDCG=0. Precision uses fixed `np.argsort` top-k boundary ties; NDCG uses sklearn's score-tie averaging. A constant prediction is not random for Precision, although its tie-averaged NDCG equals the random expectation. Nonconstant-target random Spearman has expectation zero; constant-prediction Spearman is undefined.

Across five primary splits, exact mean random **P@10%=.100266, NDCG@10%=.507928**. Analytic expectations pass exhaustive tied-target enumeration and 5,000 random orders per split. These are reference expectations, not confidence intervals or model-comparison tests. They cannot be transferred to Q's macro P@20%/NDCG@5.

### B6. Ranking-aligned follow-up

For non-tied, eligible within-creator pairs \(\mathcal P_c\), a macro-weighted pairwise logistic objective is:

\[
\mathcal L(f)=\frac1{|C_*|}\sum_{c\in C_*}\frac1{|\mathcal P_c|}
\sum_{(i,j)\in\mathcal P_c}\log[1+\exp\{-\operatorname{sign}(Z_i-Z_j)(f(x_i)-f(x_j))\}].
\]

Equal creator weights align training with macro evaluation; they do not make the loss equal Spearman. A shared additive creator intercept cancels from every pairwise difference, but interactions between static creator features and video features can still change rankings. Use creator-disjoint and temporal evaluation with timestamps for **every** history/style feature. This is an established objective, not claimed algorithmic novelty.

## C. Three-track execution plan

| Track/phase | Owner | Inputs → proposed outputs | Acceptance test | Est. hours | Gate/stop rule |
|---|---|---|---|---:|---|
| T1, 27–28 Oct: approve scope | Claude coordinates; owner decides | This plan + prior `PAPER_STATE_AND_FIXES.md` → approved task list | P remains an audit; A1–A4 retained; no new fits | 0.5 | No automatic manuscript edits |
| T1, 28 Oct: compact methods | Claude | B1/B5 → revised P Methods; optional B2 identity | Define original estimand and gains/ties; print “Under random ranking, expected P@10% and NDCG@10% average 0.1003 and 0.5079 over the five primary test sets.” | 1–2 | Fund additions by deleting duplicated RQ3 centers and embedding-tercile detour; ≤15 pages; keep B3/B4/B6 out |
| T1, 28 Oct: tiny export | Gemini executes; Codex verifies | `development_random_baselines.csv` → proposed allowlist `artifacts/acceptance_audit/random_reference.csv` and one generated TeX macro file | Read-only source; exact split-average expectations; no copied headline constants | 0.5–1 | Claude grants exact paths before writes; no pipeline/function edits |
| T1, 29 Oct: verification | Claude builds; Codex verifies | Revised TeX/PDF/macros → final evidence under `team_data_review/` | Numbers/labels reconcile; primary-only no-tail claim; readable ≤15 pages; final hash | 1–2 | Stop on numerical drift or missing declaration; no new experiment to fill space |
| T1, 30 Oct target | Owner decides/uploads; Claude supports | Approved PDF and checklist → receipt | Correct bytes, track, metadata, anonymity | 1 | Live cutoff confirmed; 31 Oct external deadline |
| T2, immediate: reviewer response ledger | Claude; owner confirms Q deadline | Q text + R1–R5 → separate response/change ledger | Ignore R4; changes explicitly tied to valid reviews | 1–2 | Q camera-ready date/rules independently UNVERIFIED |
| T2, reviewer-driven text fixes | Claude after approval; Codex verifies | Q text → revised Q source/PDF | Table 1: “Best-performing configurations among the 20 evaluated combinations.” Replace “methodologically independent” with “complementary analyses of shared models and inputs”; qualify all-family and effective-identification claims; remove misplaced [14]; discuss rho≈.19 and noise; normalize headings | 2–4 | Preserve accepted contribution; no new ViTIED/media section |
| T2, formula/provenance gate | Owner supplies code; Gemini inspects allowlisted exports; Codex checks | Q target/feature code, timestamps → formula/availability ledger | Establish actual ER numerator/denominator, BS implementation, target/future exclusion, style/profile timing, exact CI procedure | 2–6 after access | Until then, all implementation claims UNVERIFIED; do not invent CI methods or publication-time validity |
| T2, reviewer-requested analyses if feasible | Owner authorizes; Claude scopes; Gemini executes; Codex verifies | TIDES + original configurations → separately versioned reviewer-response CSVs | History-only/index/date/lag/trend/random baselines; requested LTR and age checks; paired creator intervals; feature list/LR/RF numeric results; threshold-specific attribution if claimed | UNVERIFIED; scope first | Cannot execute from Q PDF alone. Reruns permitted only within confirmed reviewer/camera-ready scope; otherwise disclose and defer |
| T3, after deadline: preregister | Owner decides; Claude coordinates | TIDES rights/lineage + P/Q distinction → new protocol | Separate zero-history and history-permitted tasks; fixed outcome/horizon; naive baselines; new contribution beyond Q | 4–8 | No claim of independent replication until identifiers/provenance checked |
| T3: data/measurement | Gemini, allowlisted stages; owner handles access | Timestamped observations → horizon/history manifests | Every input available at scoring; matured historical labels; train-only preprocessing; freeze naive baselines and held-out cohorts | 1–3 weeks | If TIDES is snapshot-only, restrict it to retrospective transfer; do not manufacture horizon labels |
| T3: modeling/audit | Gemini; Codex verifies | Frozen manifests → regressors/LTR, cluster contrasts, rank permutation | Random, index/date, lag-1/last-k/trend and history-only references; paired model increments; B3 identity; within-creator permutation tests varying-feature alignment | 1–3 weeks | Permuting creator-constant features within creator is a no-op; test interactions separately without calling SHAP causal |
| T3: replication/write-up | Claude; owner approves | Independent corpus results + overlap ledger → separate manuscript | ViTIED/TIDES estimands distinguished; missingness and selection documented; cite P/Q appropriately | 1–2 weeks | Negative replication is a result; no reuse of Q novelty claims |

## D. Risks and owner decisions

| Latest internal date | Owner decision / risk |
|---|---|
| 28 Oct | Confirm authorship/order/ORCIDs separately for P and Q; actual ethics/reuse status; P track anonymity and exact cutoff/timezone; Q camera-ready deadline and allowed scope. |
| 28 Oct | Supply Q generating code/data rights if reviewer analyses are pursued. Accepted Q's TIDES expansion/counts differ from the local Tricomi reference text; version/provenance reconciliation is **UNVERIFIED**, not evidence of misconduct. |
| 29 Oct | Approve P/Q overlap explanation and appropriate citation/disclosure; distinguish shared authors/methods from duplicate findings. Decide truthful release/access promise. |
| 30 Oct | Review authorized similarity report and all PDF pages; explicitly choose P upload file/hash. Do not assume `ACIIDS_FINAL_FOR_SUBMISSION.pdf` matches v3. Approve Q's final file independently. |
| Before T3 | Approve collection/access, horizon, history budget, external-corpus rights, and a contribution substantively beyond Q. Supplied transcripts remain separate and lineage-gated. |

[ACIIDS guidance](https://aciids.pwr.edu.pl/2027/submit.html) verifies 31 October 2026 and the normal 12–15-page range including references; this plan retains the requested 15-page cap. Q acceptance does not predict P acceptance.

Evidence: `development_derivations.py` produces six CSVs and `development_derivation_summary.json`: **57 checks, zero failures**, including metric enumeration/Monte Carlo, estimands, exact rank/recording decompositions, BS bounds/reversal, and intercept invariance. It hashes eight read sources unchanged. No project training module was imported. GitNexus located metric implementations but its index is one commit stale; current source was read directly, without reindexing under the read-only instruction. Mathematical formulas are derived here; future-data feasibility, Q implementation, share CIs and theoretical novelty remain **UNVERIFIED** where stated.