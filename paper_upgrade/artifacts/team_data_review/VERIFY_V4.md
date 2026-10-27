---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-v4
title: VERIFY_V4
type: note
---

# VERIFY V4 — reviewer check, 2026-10-27

**Final VERIFY_V4 verdict: PASS — scientifically ready as a scoped exploratory ACIIDS measurement study, pending the owner-only items listed below.** G6 outputs arrived during this review and have now been reconciled. There are **zero substantive numerical mismatches** and no required manuscript replacement text. This final verdict supersedes the interim incomplete-evidence notice sent before G6 existed. Argon-package verification is a separate subsequent task, not an unresolved scientific correction to v4. Acceptance is not predicted or guaranteed.

Reviewed PDF SHA-256: `045a6843cb566ca0b131645e2098b4df310e9b59eb7d6c181a9efd6104bbb75a`.
Current source SHA-256 recorded in the execution summary: `74a9d977c357dd906366dee768ad151b2eacbadf20a6354c4f9e48cae955e6b5`.

Codex implemented v4 earlier and now performed the requested read-only reviewer pass. This is a second-pass review by the implementing agent, **not independent replication**. Gemini's G6 is the separate independent calculation. No manuscript, macro, experiment, PDF, script or package was edited in this review.

## 1. Reviewer findings

No required scientific replacement text was identified in the reviewed final v4. The corrected Rockenschaub reference includes its closing title quote. The five added equations are standard definitions/identities and are presented as audit formalization, without claiming a new algorithm or causal identification.

| Change / whole-paper assertion | Verdict and evidence |
|---|---|
| Title, abstract, contribution statement | PASS. Retrospective audit framing is clear. The primary-outcome within-creator/top-decile statement is scoped, and scrape-time inputs are not presented as demonstrated deployable cold-start prediction. |
| Added missingness citation | PASS for the actual sentence: informative missingness can help prediction while creating sensitivity to recording-process shifts. This matches the previously checked abstract of arXiv:2406.16484. No claim that ViTIED's recording mechanism is known. |
| Eq.2, global-rank decomposition | PASS. Law of total covariance on global average ranks with appearance-count creator weights. Raw-outcome ICC and Spearman after raw-value centering are explicitly distinguished. The +0.0430/−0.0023 E5−B components are descriptive, include changing normalization and have no separate inference. |
| Eqs.3–4, estimands and intervals | PASS. Original pooled, seed-average and bootstrap centers remain distinct. Labels retain fold-specific caps. Unique creators are resampled jointly across repeated appearances; intervals are conditional on saved fits and exploratory. The two-contrast adjusted family is not represented as covering the full analysis history. |
| Eq.5 and random row | PASS. Ceiling support, min-shifted linear gains, fixed argsort boundary ties for precision, and predicted-score tie averaging for NDCG are stated. The zero-ideal-gain convention is explicit. Random expectations are neither confidence intervals nor evidence that adding text improves retrieval. Correlation columns of the random row are blank. |
| Eq.6, duration contrast | PASS. Adding/subtracting the indicator-arm score gives an ordered model-dependent performance identity. Existing X2 component intervals are retained; no ratio/share CI is fabricated from marginal intervals. “Other inputs X” avoids confusing the indicator increment with the one-column flag baseline. |
| RQ1 protocol gap / text permutation | PASS. Matched fold counts do not become a causal leakage estimate; held-out sets differ. Persistence under within-creator permutation is interpreted as consistent with creator-associated structure, not proof of identity memorization. The three-seed deviation remains disclosed. |
| RQ2 interpretation | PASS within fitted specifications. Indicator/drop/repair/keep-original-flag controls support recording-state dependence. Unknown causes of zero coding and later-scrape repair timing remain explicit. No causal/unique importance share is claimed. |
| RQ3 primary and snapshot results | PASS. B−A includes zero; E5−B excludes zero for the primary latest-snapshot pooled contrasts. The first-snapshot reversal of interval conclusions remains visible. Within-creator and tail results are not described as proven equivalence/absence. The isolated unadjusted first-snapshot tail interval is disclosed. |
| RQ4 growth / Discussion / Conclusion | PASS. Positive pooled and tail B−A growth contrasts for the variable ≥24-hour condition are acknowledged. Near-48-hour results remain inconclusive. Unequal support and initial age prevent claiming an isolated horizon effect or a fixed post-publication forecast. |
| Model and threshold sensitivities | PASS. One fixed LightGBM configuration supports limited qualitative agreement; no model superiority, independence from model/corpus, or equal-compute claim. Threshold evaluation changes population without refitting and does not select a threshold. |
| Whole-paper scope | PASS for a one-corpus exploratory measurement study. No SOTA, validated content-quality measure, causal editing/timing effect, proven missingness mechanism, or independent external confirmation claim. Originality/significance remain reviewer judgments, not certified acceptance. |
| Governance and availability | Not agent-verifiable. Owner TODO retained. The inherited reasonable-request promise and all authorship/ethics/reuse/anonymity/overlap statements require owner confirmation before upload. |

The previous all-page visual check remains applicable to these exact final bytes except the quote-only change, whose final page was rechecked. Fresh PDF parsing confirms **15 pages**, **14 references**, no extracted `??`. Existing log's largest overfull hbox is **0.83524 pt**, within the requested 1 pt limit. Tables 6/10 remain compact but legible; no clipping/overlap was identified in the rendered review. Fresh hashes also confirm **207 protected original files unchanged**.

## 2. Gemini G6 reconciliation — complete

Initially the output directory was absent and that limitation was reported to Claude. It appeared during the review. I then read all six G6 result files and both its implementation and tests, and reconciled the CSV values directly with Codex's saved outputs. The final evidence is:

- All **4/4 new macros match** at displayed precision.
- **14/14 primary estimand quantities** (two contrasts × original, seed, bootstrap centers and four endpoints) agree; maximum absolute difference approximately **1.01e-16**.
- Per-seed random precision expectations agree exactly; maximum NDCG closed-form difference is **2.22e-16**. Different seeded simulations need not match each other: both agree with the same closed forms within their Monte Carlo variation.
- All A/B/E5 pooled rank components agree within **1.12e-16**. Duration component means agree exactly. The unrounded duration telescoping residuals are zero; the displayed A/E5 component sums differ from displayed totals by **0.001 solely through independent rounding**. Do not change data to force rounded sums.
- Read-only pytest execution (cache disabled) of the five G6 tests that do not create temporary files succeeded: **5 passed, 1 deselected**. The temporary-file negative test was excluded to respect the review's report-only write scope.
- Separately exercised G6's actual `check_new_macros` with an **in-memory altered copy** of the real macro text, changing random precision from 0.1003 to 0.9999. It returned **False**, with exactly **one mismatch**; the real macro file remained unchanged. This verifies the rejection logic without creating a temporary file outside the allowed directory. G6's source also contains its requested temporary-copy test.
- Source independence: `task_b93_v4_independent_check.py` imports only general libraries and reads saved benchmark CSVs plus manuscript macros. It does **not** import/read Codex's `task_b90/b91/b92`, `artifacts/formulas_v4/`, or `team_data_review/` for recomputation. Its group-weighted covariance and permutation implementations are independently written. The historical order of Gemini's reads before writing its code is not independently observable here; the checked implementation itself has no forbidden dependency.

The following Codex targets all reconcile with Gemini's CSVs to the tolerances above:

| Quantity | Codex saved value / source |
|---|---|
| Mean random P@10% | `0.10026574150038421`; `formulas_v4/random_summary.csv`; printed `0.1003` |
| Mean random NDCG@10% | `0.5079284972412974`; same source; printed `0.5079` |
| B−A original / seed / bootstrap center | `0.029585772912319286 / 0.026734941346459172 / 0.029262063265418`; `estimands.csv` |
| B−A 95% / 97.5% interval | `[-0.017516202255592025,0.07243227261058201] / [-0.026457334514056078,0.07938926699102378]` |
| E5−B original / seed / bootstrap center | `0.04077147063334563 / 0.037993196981191635 / 0.041228002918684045` |
| E5−B 95% / 97.5% interval | `[0.008031066330146221,0.07374397138034276] / [0.0030658434763938887,0.07799067841081063]` |
| E5−B between / within rank components | `0.04302408317831519 / -0.0022526125449696607`; `rank_contrasts.csv`; printed `+0.0430 / -0.0023` |
| Duration means, A: indicator + value = total | `0.2346065005782096 + 0.0468015059208418 = 0.2814080064990514` |
| Duration means, B | `0.1442119851332319 + 0.0219592407042718 = 0.1661712258375037` |
| Duration means, E5 | `0.0953097649268063 + 0.0131927161096193 = 0.1085024810364256`; `duration_components.csv` |

### Nonblocking discrepancies in the verification materials

These do not require a manuscript or result change:

1. **G6 report equation numbers are wrong.** Exact report replacements: `Eq. 14` → `Eq. 5`; `Eq. 12, 13` → `Eqs. 3–4`; `Eq. 16` → `Eq. 6`; `Eq. 11` → `Eq. 2`. The corresponding TeX labels/formulas are correctly identified, so the computations are unaffected.
2. **G6 Monte Carlo precision uses a stable descending true-label sort**, whereas the benchmark uses ascending default `argsort` followed by the last k entries. This can choose different members of a boundary tie, but both define a fixed k-element target set. Its overlap with a uniform random k-set has the same hypergeometric law, so exact random expectations and this simulation validation are unchanged. G6 should not be described as reproducing observed nonrandom precision tie membership.
3. **G6's report writer hardcodes “0 mismatches” and several explanatory values.** Actual `macro_check.csv` confirms zero in this run, so the present numerical conclusion is valid. For future use, replace the report template's `**0 mismatches**` with `**{mismatched_macros} mismatches**` and generate all reported values from the computed tables. The actual check function/CLI rejects altered macros; the report text alone should never be the negative-test oracle.

The review did not edit Gemini's files. Unavailable joint duration draws remain properly disclosed, and no paired attribution-share interval is asserted.

## 3. Remaining gate and replacement text

**Required scientific replacements in the current reviewed v4: none.** G6 reconciliation is complete; the verified manuscript is scientifically ready within its stated retrospective/exploratory scope. Remaining pre-upload decisions are owner-only, with Argon checked separately if used for external review.

Owner-only items: author/order/affiliation/ORCID approval; actual ethics/data-governance and source-reuse obligations; AICON overlap/citation/disclosure; track anonymity and exact cutoff; truthful release/access promise; authorized similarity check and full human read; explicit selection/authorization of final upload bytes and receipt. Historical E5 revision recovery and full standalone reproduction remain disclosed limitations, not facts that this review can invent.

Argon-package status is recorded separately in `VERIFY_ARGON.md`. This review does not authorize submission or certify acceptance.
