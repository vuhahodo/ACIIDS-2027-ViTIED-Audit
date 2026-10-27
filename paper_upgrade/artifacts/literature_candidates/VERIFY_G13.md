---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/literature-candidates/verify-g13-1
title: VERIFY_G13
type: note
---

# VERIFY G13 — 2026-10-27

## Final bounded verdict — bus mmvqlek31

**VERDICT: PASS as an internal literature shortlist with the explicit per-claim release gate.** Verified the corrected LightGBM design-choice sentence in both candidates.csv and RESULTS_G13.md. The last wording condition is resolved. This supersedes earlier CONDITIONAL/FAIL verdicts for the repaired shortlist, not for blanket authentication of all 16 references.

Keep METADATA_CONFIRMED scoped to bibliography; unexamined substantive claims and independently unauthenticated metadata checks remain UNVERIFIED by Codex. Quarantined/conflicting entries remain excluded. Manuscript use still requires a verified identifier AND a source-supported claim. No further broad literature sweep or review cycle is requested for this bounded task.

## Scoped-label recheck — buses mmvqlaj16 / mmvqlbold

**CONDITIONAL; scope and release gate now acceptable for the internal shortlist, with one remaining substantive wording fix.** METADATA_CONFIRMED is explicitly distinguished from unsupported substantive claims; Zhu/SMP overlap is UNVERIFIED; uncertain citations remain isolated; manuscript use requires a verified identifier AND source-supported claim. This does not independently authenticate the additional metadata checks reported by Gemini.

In both candidates.csv and RESULTS_G13.md, remove LightGBM's assertion that creator cold-start evaluation **requires defining query groups over creator portfolios**. Outer creator-disjoint splitting and ranking query groups are distinct choices, and LightGBM also supports regression. Suggested replacement: **“LightGBM supplies a tree baseline; the ranking objective, query grouping, and creator-disjoint outer split are separate benchmark design choices.”** This is a design distinction, not an attributed finding of the 2017 paper. No further literature sweep is required for this bounded repair; retain the existing per-claim source gate.

## Narrow recheck — bus mmvql0lto

**VERDICT: CONDITIONAL for internal candidate use; not cleared for wholesale manuscript import.** Confirmed corrections from the initial audit are present: SMP pagination and erroneous arXiv removal, TimePop names, Blondel formulation, RankGP quarantine, RankDE uncertainty, and removal of the blanket “all verified” assertion. This recheck inspected the repaired artifacts against the previously retrieved primary-source evidence; it did not authenticate additional papers or indexing claims.

The remaining issue is the scope of verification. Row-level VERIFIED labels are still broader than their evidence. Metadata confirmation is not verification of a paper's split protocol, methodological limitations, or all prose claims. Examples requiring correction:

- Zhu's CSV limitation still asserts random-instance splitting and no creator separation, immediately followed by “detailed split protocol remains unverified.” Replace the assertion with “Creator separation and split protocol UNVERIFIED in this review.”
- SMP's “permitted user overlap varies across tasks” has no supporting section/page in the repaired record; mark UNVERIFIED or remove. Correct bibliography alone does not establish it.
- LightGBM's “standard implementations assume document query groups rather than grouped creator partitions” and Blondel's “creator-level grouping requires distinct hierarchical formulations” remain unsupported necessity/limitation claims. Describe their original task scope without implying that creator-disjoint outer evaluation is incompatible with those algorithms.
- Entries newly described as publisher/proceedings “confirmed” beyond the initial narrow audit require a traceable source and scope from Gemini's own check; otherwise mark those fields UNVERIFIED by Codex. This review is not evidence that those checks occurred. In particular, metadata alone does not establish the remaining method summaries or prior-work shortcomings.

Smallest sufficient repair: explicitly define VERIFIED as bibliographic metadata only wherever that is the evidence; identify method/protocol/limitation claims separately, attach source sections for retained substantive claims, and mark unchecked ones UNVERIFIED. Change the release gate to **verified identifier AND source-supported claim**, not merely “verified entries with confirmed identifiers.” The corrected bibliography may be used selectively with those boundaries; no new experiments or broad literature sweep are required.

The initial FAIL and evidence below remain the audit trail; the conditional verdict above supersedes it for the repaired internal shortlist.

**VERDICT: FAIL for the claim that all 16 entries are verified.** The CSV has 16 entries, four per theme, but contains confirmed bibliographic errors and unsupported generalisations. This was a narrow source audit, not full-text authentication of every row. No candidate CSV or manuscript was edited.

## Confirmed corrections

1. **SMP arXiv identifier is wrong.** The CSV cites arXiv:2308.06733; the primary repository identifies this as *Precipitation nowcasting with generative diffusion models*, by Asperti et al., not the SMP overview. Remove that identifier; do not guess a replacement. [Primary arXiv record](https://arxiv.org/abs/2308.06733).
2. **SMP pagination is wrong.** Publisher-deposited Crossref metadata for DOI 10.1145/3581783.3613853 gives 9651–9655, not 9637–9641. Title and author list match. [Crossref DOI record](https://api.crossref.org/works/10.1145/3581783.3613853).
3. **TimePop author names are wrong.** The publisher lists Di Wu, Yanfei Zhou, **Hailong Li and Dou Li**, not Hao Li and Dan Li. Title/DOI exist. The publisher describes a 2,200-record TikTok study and an 80:10:10 partition; this alone does not verify creator overlap or quantify leakage. [Publisher article and author information](https://link.springer.com/article/10.1007/s44163-026-02322-9).
4. **Blondel method summary needs correction.** Describe differentiable sorting/ranking via projections onto the permutahedron and reduction to isotonic optimisation, as stated by the primary proceedings; do not loosely substitute an optimal-transport/top-k description for the actual contribution. Bibliography and pages 950–959 match. [ICML/PMLR article](https://proceedings.mlr.press/v119/blondel20a.html).

## Other checks and unresolved entries

- Zhu/Xie/Chen title, author order, multimodal variational framework and linked journal DOI match the [primary arXiv record](https://arxiv.org/abs/2003.12724). Its detailed split protocol, journal pagination and online-versus-volume year remain UNVERIFIED here.
- Fan/Gordon/Pathak title and pages 37–56 match publisher-deposited [Crossref metadata](https://api.crossref.org/works/10.1080/07421222.2005.11045828). This does not authenticate every methodological claim.
- RankGP's supplied DOI 10.1145/1277741.1277943 is suspect: discovery results associate it with a peer-to-peer query paper. Direct ACM retrieval failed and Crossref was rate-limited, so its correct identity/replacement is **UNVERIFIED** in this pass. Quarantine the citation until resolved from proceedings/author PDF; do not silently replace it with a guessed identifier.
- RankDE pagination also needs primary-source resolution (the supplied 1763–1770 conflicts with discovery metadata). Correct pages are **UNVERIFIED** here because ACM was inaccessible and Crossref rate-limited.
- The remaining unexamined fields/rows, including Scopus/WoS indexing claims, remain **UNVERIFIED**. A publisher or DBLP record alone is not evidence of indexing in those databases. Set per-field verification status and retain a supporting URL/page/section for each claim used.

## Required claim repair

Remove the blanket statement that prior popularity pipelines use post-random splits with creator leakage that inflates their metrics. Verify each paper's actual protocol and distinguish transductive test-text use, temporal leakage, and permitted user overlap. An evaluation design can target a different deployment population without being invalid. Do not extrapolate this study's cross-protocol gap into a causal leakage estimate for another dataset.

Likewise, query-based ranking papers need not solve creator cold-start to be valid baselines; that domain difference is not an established methodological defect or proof of novelty. LightGBM's general algorithm paper and a particular implementation's ranking objective should be cited separately when necessary. G13 can justify candidate baselines after correction, but cannot establish SOTA, universal prior-work shortcomings, or a novel method by itself.

Release condition: repair confirmed identifiers/names/pages and summaries; mark remaining fields UNVERIFIED; replace broad limitation claims with source-supported, paper-specific comparisons. Do not import the current list wholesale into v6.
