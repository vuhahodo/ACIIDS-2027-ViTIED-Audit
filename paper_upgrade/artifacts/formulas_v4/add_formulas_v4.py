"""Modify only this task's new v4 copy, adding checked definitions and removing repetition."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
path = ROOT/"paper_upgrade/aciids_lncs_draft/submission_v4.tex"
source = path.read_text(encoding="utf-8")
assert "eq:estimands" not in source
source = source.replace(r"\input{tables_v3/numbers_v3.tex}", r"\input{tables_v3/numbers_v3.tex}"+"\n"+r"\input{numbers_v4.tex}")

# Replace prose that already defined these estimands with compact explicit notation.
start = source.index(r"\paragraph{Metrics and inference.}")
end = source.index(r"\section{Results}", start)
methods = r"""\paragraph{Metrics and inference.}
The primary score is held-out pooled Spearman $\rho$. We also report Spearman after centering the outcome and prediction within each test creator with at least two posts and nonconstant values, plus top-decile retrieval. Let $\mathcal A_s$ contain the test appearances $(s,i)$ in seed $s$, and $\mathcal A=\biguplus_s\mathcal A_s$. Labels retain their fold-specific training cap. For model/input specification $m$, let $R_m(D)$ be Spearman on $D$, using average ranks for ties. For candidate $c$ and baseline $b$,
\begin{equation}
\widehat\Delta_{\rm pool}=R_c(\mathcal A)-R_b(\mathcal A),\qquad
\widehat\Delta_{\rm seed}=\frac1S\sum_{s=1}^S[R_c(\mathcal A_s)-R_b(\mathcal A_s)].
\label{eq:estimands}
\end{equation}
The original estimate is $\widehat\Delta_{\rm pool}$ over \vNAppear{} appearances of \vNDistinctVid{} posts by \vNDistinctCre{} creators. These appearances are not independent. Each of 2,000 paired bootstrap draws resamples unique creators jointly across their seed appearances, recomputing both scores on the same multiset to obtain $\Delta_j^*$. With $Q_p$ its empirical quantile,
\begin{equation}
\bar\Delta^*=\frac1J\sum_{j=1}^J\Delta_j^*,\qquad
CI_m=[Q_{\alpha/(2m)},Q_{1-\alpha/(2m)}],\quad \alpha=0.05.
\label{eq:intervals}
\end{equation}
The bootstrap mean is a diagnostic, not the original estimate. We use $m=1$ for 95\% percentile intervals and $m=2$ for Bonferroni-adjusted 97.5\% intervals for the two declared primary contrasts (B$-$A and B$_{\mathrm{E5}}-$B, CatBoost, primary outcome, flag mode, pooled $\rho$). Other intervals are unadjusted. All contrasts remain exploratory and conditional on saved fits and reused splits; no $p$-values are reported.

\paragraph{Retrieval and random reference.}
For $n$ test appearances, $k=\max(1,\lceil0.1n\rceil)$, let $T_k$ and $\widehat T_k$ be the true and predicted top-$k$ sets. We use min-shifted linear gains $g_i=y_i-\min y$, weights $w_r=1/\log_2(r+1)$, and ideal gain $Z=\sum_{r=1}^k w_rg_{(r)}$ in descending true order \cite{jarvelin2002}. With predicted order $\pi$,
\begin{equation}
\begin{aligned}
P@k&=|T_k\cap\widehat T_k|/k,&\quad \mathbb E_{\rm rand}P@k&=k/n,\\
NDCG@k&=\frac{\sum_{r=1}^k w_rg_{\pi(r)}}{Z},&
\mathbb E_{\rm rand}NDCG@k&=\frac{\bar g\sum_{r=1}^k w_r}{Z}.
\end{aligned}
\label{eq:random}
\end{equation}
The expectations follow from uniform random ordering: each item has inclusion probability $k/n$ and each position has mean gain $\bar g$. Precision uses NumPy's argsort-selected boundary ties; NDCG averages predicted-score ties and is zero when $Z=0$. Closed forms were checked against seeded random permutations. These are reference expectations, not confidence intervals.

"""
source = source[:start]+methods+source[end:]

# Rank covariance identity; it is explicitly distinct from raw-centered Spearman and ICC.
anchor = "They motivate reporting pooled, within-creator and top-decile ranking separately."
rank = r"""They motivate reporting pooled, within-creator and top-decile ranking separately. A descriptive identity further separates covariance of global average ranks $U=\operatorname{rank}(y)$ and $V=\operatorname{rank}(\hat y)$. Writing $\bar U_c,\bar V_c$ for creator means gives
\begin{equation}
\rho=\underbrace{\frac{\operatorname{Cov}(\bar U_c,\bar V_c)}{\sigma_U\sigma_V}}_{C_{\rm between}}
+\underbrace{\frac{\mathbb E_c[\operatorname{Cov}(U,V\mid c)]}{\sigma_U\sigma_V}}_{C_{\rm within}}.
\label{eq:rankparts}
\end{equation}
Here empirical moments weight creators by their appearance counts. Cross terms vanish because within-creator rank residuals sum to zero. These components are neither the raw-outcome ICC nor Spearman after centering raw values, and do not identify a causal creator effect."""
assert source.count(anchor) == 1
source = source.replace(anchor, rank)

# Remove the inconclusive nearest-neighbor/anisotropy detour, preserving the actual permutation test.
sim_start = source.index(" In the E5 space, test posts whose nearest same-creator")
sim_end = source.index("\n", sim_start)
source = source[:sim_start]+source[sim_end:]

# Keep the existing bootstrap intervals and controls; replace repetitive numerical prose.
start = source.index("Duration treatment produces larger score changes")
end = source.index(r"\begin{table}", start)
duration = r"""Duration treatment produces larger score changes than the text-representation contrast in these fitted specifications (Table~\ref{tab:duration}). Flag-minus-drop has bootstrap mean \fdabsA{} for A, \fdabsB{} for B and \fdabsE{} for B$_{\mathrm{E5}}$ (95\% percentile intervals). These duration summaries are bootstrap means, not original pooled estimates. To separate value from recording state, fix other inputs $X$ and write $D=X$, $I=X+$original zero flag, and $F=I+$recorded duration. For the same score functional,
\begin{equation}
R_F-R_D=\underbrace{(R_I-R_D)}_{\text{indicator increment}}+\underbrace{(R_F-R_I)}_{\text{value increment}}.
\label{eq:durationparts}
\end{equation}
Adding and subtracting $R_I$ proves this ordered, model-dependent identity; it is not causal attribution. Existing 2,000-draw creator-bootstrap indicator increments are \xcXFlgA{}, \xcXFlgB{} and \xcXFlgE{} for A/B/E5; value increments are \xcXValA{}, \xcXValB{} and \xcXValE{}. Joint duration-arm predictions were not retained, so no attribution-share interval is inferred from these marginal intervals. Table~\ref{tab:flag} includes indicator-only and time-only baselines. Adding time to the indicator gives split-mean \xsOneZero{} but bootstrap-mean \xcOneZero{}; this estimand disagreement precludes a claim of extra time signal. Zero-coded posts have median views \medViewsZero{}, against \medViewsPos{} for positive durations.

"""
source = source[:start]+duration+source[end:]

start = source.index("Table~\\ref{tab:main} gives the benchmark in flag mode.")
end = source.index(r"\begin{table}", start)
rq3 = r"""Table~\ref{tab:main} gives the flag-mode benchmark. Table~\ref{tab:primary} distinguishes original, split-mean and bootstrap centers. B$-$A has original estimate \vOrigPoolDeltaCBBA{}; its 95\% interval [\vCiLowerCBBA, \vCiUpperCBBA] and adjusted interval \vBonfCiCBBA{} both include zero. B$_{\mathrm{E5}}-$B has \vOrigPoolDeltaCBEB{}; both its 95\% interval [\vCiLowerCBEB, \vCiUpperCBEB] and adjusted interval \vBonfCiCBEB{} exclude zero. The secondary outcome retains this interval pattern. First-snapshot B$-$A excludes zero whereas E5$-$B includes zero; Table~\ref{tab:robust} reports these exploratory sensitivities and the Ridge reference using bootstrap means. Table~\ref{tab:contrasts} separates pooled, centered and retrieval contrasts.
"""
source = source[:start]+rq3+source[end:]
source = source.replace(r"\input{tables_v2/tab_main.tex}", r"\input{tables_v4/tab_main.tex}"+"\n"+r"\par\smallskip Random-order expectations average $P@10\%=\vFourRandomP$ and $NDCG@10\%=\vFourRandomN$ over the five primary test sets (Eq.~\ref{eq:random}).")
source = source.replace("mean over five splits (SD of pooled $\\rho$ across splits).}", "mean over five splits (SD of pooled $\\rho$ across splits). The random row gives expected retrieval scores.}", 1)
source = source.replace("Within creators and at the top decile the contrasts show no evidence of improvement.", "For the primary outcome, within-creator and top-decile contrasts show no evidence of improvement.")
anchor = "creator--split evaluations (descriptive)."
assert source.count(anchor) == 1
source = source.replace(anchor, anchor+" "+r"The exploratory global-rank decomposition (Eq.~\ref{eq:rankparts}) splits the pooled E5$-$B gain into $\vFourRankBetweenGain$ between and $\vFourRankWithinGain$ within components. These include changing normalizations and carry no separate inference or mechanistic interpretation.")

# Preserve model configuration and the whole comparison table; avoid repeating its cells.
start = source.index("Table~\\ref{tab:lgbm} shows mean")
end = source.index("The bootstrap-mean flag-minus-drop contrasts", start)
source = source[:start]+r"Table~\ref{tab:lgbm} reports the levels and original pooled contrasts: B$-$A includes zero and E5$-$B excludes zero, matching CatBoost's interval pattern. "+source[end:]
start = source.index("Restricting the held-out evaluation, with the models unchanged,")
end = source.index(r"\begin{table}", start)
source = source[:start]+r"Table~\ref{tab:thresh} restricts evaluation to creators with at least 2, 5 or 10 test posts while keeping fitted models unchanged. Supports and scores vary little across these populations; no threshold was selected."+"\n"+source[end:]

# Remove repeated sensitivity recitation from discussion; details remain in Results/tables.
old = "Third, caption and hashtag text adds a modest pooled gain that depends on the table and the representation: the TF--IDF/SVD increment over metadata has an interval that includes zero for the latest snapshot but not for the first snapshot, and the E5 increment over TF--IDF/SVD excludes zero for the primary and secondary outcome but not for the first snapshot."
assert source.count(old) == 1
source = source.replace(old, "Third, pooled text increments depend on representation and snapshot choice (Table~\\ref{tab:robust}).")
assert "% TODO(owner, before 31 Oct 2026)" in source
path.write_text(source, encoding="utf-8")
print("Added six compact equations, CSV-selected random row and rank components; compressed redundant prose.")
