---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/paper-state-and-fixes
title: PAPER_STATE_AND_FIXES
type: note
---

# Paper state and fixes — 2026-10-27

Review only; no manuscript, code, tables, predictions or PDF changed. Q1–Q8 below concern **submission_v3**, not the earlier hook paper. Suggested edits require Claude/owner approval. Planning hours are estimates, not measured runtimes.

## Q1. Current state (nine lines)

1. Problem: what a retrospective reach-ranking score measures when creators, metadata recording and outcome timing differ.
2. Public ViTIED: 9,114 posts, 384 creators, latest snapshots from two files; no hook descriptors or parse-success filtering.
3. CatBoost, standardized/group-tuned Ridge reference, and one fixed LightGBM sensitivity; metadata A, sparse text B, dense text B_E5.
4. Five creator-disjoint shuffle splits give CatBoost mean rho 0.361/0.388/0.426 for A/B/E5; these are split averages.
5. Matched five-fold post-random versus creator-grouped gaps are +0.009/+0.196/+0.083; within-creator text permutation preserves most of the text gaps.
6. Duration is zero-coded for 4,704 posts (51.6%); flag-only mean rho is 0.316; flag-minus-drop bootstrap means are +0.281/+0.166/+0.109.
7. Original pooled B−A is +0.029586, 95% CI [−0.017516,+0.072432]; E5−B is +0.040771, CI [+0.008031,+0.073744], adjusted 97.5% CI [+0.003066,+0.077991].
8. Primary-outcome text contrasts do not resolve within-creator or top-decile gains; variable ≥24-hour growth has positive B−A pooled/tail intervals, while near-48-hour growth remains inconclusive.
9. Argument: evaluate recording state, generalization unit and outcome together; pooled scores do not establish deployable content quality or video-level causal effects.

Evidence: `standard_ab_v2/{audit_v2.json,e1_protocol.csv,e2_seed_metrics.csv,x1_flag_baselines.csv,e4_contrasts.csv,x4_contrasts.csv}`, `inference_audit/contrast_estimands.csv`, `boosting_sensitivity/lgbm_contrasts.csv`, and included generated tables/macros. These are checks against saved evidence, not fresh full training.

## Q2. Contributions and novelty

| Claimed contribution: Abstract / Introduction / Conclusion | Grade | Novel versus incremental |
|---|---|---|
| Matched-fold evaluation-unit gap with text permutation | Supported, descriptive | Grouped evaluation is established; the representation-dependent ViTIED gap and persistence under permutation are useful local evidence, not a newly discovered leakage principle. |
| Separate duration values from zero-coded recording state | Supported | Strongest empirical contribution: flag/drop/repair/keep-original-flag controls expose a corpus-specific recording dependency. Missingness indicators themselves are established. Cause remains UNVERIFIED. |
| Sparse versus pretrained text with paired creator inference | Supported for pooled primary contrasts; partly supported as a broad text-benefit claim | Standard representations/inference; useful distinction between pooled gains and unresolved within/tail gains. |
| Dependence on outcome horizon | Partly supported | Different growth supports/initial ages prevent isolating horizon effects. Outcome/specification sensitivity is supported. |
| Auditable benchmark and reporting recommendations | Supported within narrowed artifact scope | Practical synthesis, not a new algorithm, independent replication, or full standalone reproduction. |

Real contribution: **A public-corpus measurement audit shows that creator generalization, duration recording state and ranking level materially change the interpretation of apparent text-based reach signal.** No explicit SOTA or causal overclaim remains.

Literature anchors: [Roberts et al.](https://florianhartig.github.io/publications/roberts2017cross/) already establish grouped validation; [Rockenschaub et al.](https://arxiv.org/abs/2406.16484) study informative missingness and deployment shifts. [SnapUGC](https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/07122.pdf) studies watch-based engagement/content-only cold start, a different outcome and information setting (search-indexed abstract inspected; full PDF fetch failed). Recent [Zhang and Liu, 2026](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1896199/full) distinguish exposure/context and multiple engagement outcomes; it is adjacent, not a comparable score benchmark. A comprehensive novelty search and every bibliography entry's metadata are **UNVERIFIED**; avoid “first.”

## Q3. Weaknesses ranked by rejection concern

| Rank | Location / concern | Severity | Cheapest fix |
|---|---|---|---|
| 1 | Related Work/Introduction: established controls on one corpus may seem incremental | Fixable framing; residual limitation | State the joint empirical insight and contrast with missingness-shift literature; do not promise methodological novelty. |
| 2 | Title/Abstract versus scrape-time duration and retrospective target | Disclose; fatal to a deployment claim | Put retrospective audit in title; retain availability/timing caveats. |
| 3 | Abstract/Discussion/Conclusion: unrestricted no-tail-gain language conflicts with RQ4 | Fixable now | Scope it to the primary outcome; preserve positive exploratory growth results. |
| 4 | Protocol/RQ2: conditional pooled-appearance inference; flag/time estimand discrepancy | Disclose, not newly fatal | Preserve original/seed/bootstrap distinctions and explicit nonclaim about time features; no new significance narrative. |
| 5 | Data availability/E5: missing revision; reproduction differs; release promise unconfirmed | Disclose plus owner gate | Describe saved-output verification precisely; approve truthful access promise. |
| 6 | Author block/TODO: ethics, AICON overlap, anonymity, author approval | Potential submission blocker | Owner resolves facts; agents cannot supply declarations. |
| 7 | Dense RQ3 and small Table 6; many redundant summaries | Fixable presentation | Cut repeated estimands/prose; preserve substantive controls and readable type. |

## Q4. Concrete edits within 15 pages

### A. Must fix before submission

| Priority / location | Exact proposed replacement or action | Space payment |
|---|---|---|
| A1 Abstract, sentence beginning “Text adds…” | “For the primary outcome, text gains are representation-dependent and remain unresolved within creators and at the top decile.” | Replaces existing sentence; shorter. |
| A2 Discussion, “The intervals we report…” | “For the primary outcome, intervals give no evidence of within-creator or top-decile improvement; the variable-window growth analysis does show exploratory pooled and top-decile gains for B over A.” | Cut preceding repeated numerical/snapshot summary; retain RQ3 details. |
| A3 Conclusion, “the intervals give no evidence…” | “the primary-outcome intervals give no evidence that text improves within-creator or top-decile ranking” | Three-word addition; funded by A1. |
| A4 Availability/author block | Owner confirms access promise, ethics/reuse, overlap and anonymity; apply only factual approved language. No invented replacement declaration. | Replace existing paragraph; reserve space by removing embedding-similarity tercile paragraph in RQ1 if necessary. |

### B. Should fix if time

| Location | Replacement/action | Cut/compress |
|---|---|---|
| Title | “A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED” | Replace title; no extra section. |
| Introduction contribution sentence | “We audit how evaluation unit and duration recording state alter apparent text signal, distinguishing pooled ranking from within-creator and top-decile performance.” | Replace long contribution list; retain four RQs. |
| Related Work | “Informative missingness can aid prediction while creating sensitivity to recording-process shifts [Rockenschaub et al.]. Here we audit a concrete zero-coded duration field rather than propose a missing-data method.” | Replace audiovisual-editing/annotation detour; remove its two now-unused references, add one missingness reference. Net space should decrease; verify build. |
| RQ3/Table 6 | Lead with original-estimate primary contrasts; retain seed/bootstrap definitions in Protocol and tables. | Delete repeated bootstrap-mean numerical retelling before Table 6 discussion; do not manually change generated numbers. |
| Figure 1/Table 6 | Verify labels distinguish five-fold protocol means from shuffle-split means and original estimates from bootstrap means; enlarge Table 6 using space recovered above if feasible. | No new panel/table; do not reduce LNCS font/margins. |
| RQ2 first sentence | “Duration treatment produces larger score changes than the text-representation contrast in these fitted specifications.” | Replaces broad “matters more” claim; no addition. |

### C. Leave alone

Keep frozen inputs, targets, all completed negative controls, adjusted primary intervals, growth-population caveats, three-permutation-seed disclosure, and E5 revision limitation. Existing scientific corrections already PASS; do not reopen them without contradictory evidence.

## Q5. What not to do

Do not add datasets, new learners, SHAP, targets, mixtures or transcripts to this submission. Do not relabel recording signal as content quality, protocol gaps as causal leakage, unresolved gains as equivalence, reused cohorts as confirmation, or scrape growth as fixed-publication-horizon forecasting. Do not inflate novelty or copy another paper's ethics declaration. No significance chasing or automatic upload.

## Q6. Reviewer recommendation

Judgments on 1–5 (higher better), not probabilities: current → after A: relevance 4→4; novelty 3→3; soundness 4→4; clarity 3→4; significance 3→3; reproducibility 3→3. **Borderline now; weak accept after A and owner gates**, as a scoped empirical audit. Framing edits do not create external validity or recover model provenance.

## Q7. Development horizons

Strongest insight: **a model can rank pooled outcomes using recording/creator-associated structure without demonstrating better ranking among a creator's posts.** The permutation and centered controls support that interpretation but do not identify its mechanism.

| Rank / horizon | Next step; expected benefit | Effort estimate | Validity risk / prerequisite owner decision |
|---|---|---|---|
| 1 H1 | A edits, approved declarations, final artifact selection; immediate clarity/readiness | 3–6 h | Low scientific risk; owner approves facts and editing scope. |
| 2 H1 | Claim-to-CSV ledger and focused PDF check; prevent regression | 1–2 h | No new fits; Claude allowlists Gemini output directory. |
| 1 H2 | Independent public-corpus replication plus recording-process audit; tests generality | 2–4 weeks | Confirm access/rights, compatible target and creator IDs; TIDES overlap with AICON must be checked. |
| 2 H2 | Prospective fixed-horizon, temporal-and-creator evaluation; separates availability/transport questions | 3–8 weeks | Timestamped initial inputs and later outcomes required; owner authorizes collection. |
| 3 H2 | Creator-relative ranking using strictly past history; aligns decision with creator-level utility | 2–4 weeks | Different estimand; prevent future-history leakage, address AICON novelty overlap first. |
| 4 H2 | Human-validated media pilot, then SPEC_V3 S1–S4 supplied-transcript study | 2–6 weeks | Resolve lineage/rights before human labels; assess omissions/hallucinations and selection. S1 matched arms; S2 availability/permutation/quality; S3 clustered contrasts/thresholds; S4 reproducibility. No independence claim from transcript scores alone. |

## Q8. Execution plan and gates

Dates below are proposed latest internal dates, Asia/Bangkok; exact venue cutoff/timezone and anonymity remain **UNVERIFIED**. The [official ACIIDS page](https://aciids.pwr.edu.pl/2027/submit.html) currently gives **31 October 2026**, normally **12–15 pages including references**, with maximum 25/possible charges. This review retains the requested 15-page cap.

| Phase / latest date | Owner | Inputs | Outputs/files | Acceptance test | Est. h | Gate / stop |
|---|---|---|---|---|---:|---|
| Facts, 28 Oct | Owner decides; Claude coordinates | Author records, AICON accepted version, source terms, track form | Approved decisions recorded by Claude | Authorship/order/ORCIDs; ethics/governance; AICON contribution overlap/citation; anonymity; release/access promise all explicitly resolved | 1–3 + external delay | Stop submission preparation dependent on unresolved facts; no invented approvals |
| Focused edit, 28 Oct | Claude | This report, v3 | Approved v3 TeX revision | A1–A4 correct, B optional; no new science | 1–2 | Owner-approved manuscript-edit scope required |
| CSV ledger, 28 Oct | Gemini executes; Codex verifies | Existing audit/contrast CSVs only | Proposed allowlist: `artifacts/acceptance_audit/final_claim_ledger.csv` | Every headline links statistic, population and interval to saved row; no training or table edits | 0.5–1 | Claude grants exact output allowlist first; stop on mismatch |
| Build/check, 29 Oct | Claude builds; Codex verifies read-only | Approved TeX/macros/PDF, existing G4 evidence | Final numeric/hash/layout report next to this file | ≤15 pages; no unresolved refs; human all-page read plus verifier table/figure checks | 1–2 | Changed scientific numbers trigger targeted re-verification |
| Release decision, 29 Oct | Owner decides; Claude packages | Narrowed G4 PASS, rights/redaction scope | Approved access statement and final package manifest | Promise matches actual deliverables; distinguishes saved-output checks from full training | 0.5–1 | Missing E5 revision stays disclosed; no fabricated standalone-reproduction claim |
| Similarity/final bytes, 30 Oct | Owner decides; Claude synchronizes; Codex verifies | Approved PDF, authorized similarity report | Chosen upload filename + SHA-256; author approval | Review actual self/other matches; correct anonymity and EasyChair metadata; explicitly select which PDF to upload | 1–2 | Similarity clearance and final-byte selection are owner decisions, not agent certification |
| Upload, 30 Oct target; 31 Oct hard external deadline | Owner uploads/authorizes; Claude supports | Approved bytes, live cutoff/track instructions | Submission preview and receipt | Preview/hash/metadata match, receipt retained | 0.5–1 | Confirm actual cutoff by 28 Oct; avoid last-hour dependency |
| Follow-up, November onward | Owner scopes; Claude coordinates; Gemini executes; Codex verifies | H2 protocol and access/lineage evidence | Separate specs, experiments and paper | Frozen outcome/availability/overlap gates before runs | See H2 | Never silently expand this submission |

## Verification boundary / current artifacts

Fresh checks: v3 PDF **15 pages**, no extracted `??`, SHA-256 **d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329**; page-9 rendering inspected (readable but dense). Full visual certification remains a human task. `VERIFY_V3.md` records 135 final numerical checks passing. **G4 is no longer pending:** `VERIFY_G4b.md` final section and `VERIFY_G4c_summary.json` record narrowed in-repository smoke/66-entry integrity PASS; the older checklist is stale. Fresh standalone training/install/PDF reproduction, publication approval, ethics clearance, AICON status and dataset independence remain **UNVERIFIED**.