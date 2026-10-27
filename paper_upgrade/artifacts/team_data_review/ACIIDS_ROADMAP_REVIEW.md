---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/aciids-roadmap-review
title: ACIIDS_ROADMAP_REVIEW
type: note
---

# ACIIDS roadmap review

## Q1 — Current assessment

**Recommendation: borderline/weak accept after focused corrections, not an acceptance prediction.** Reviewer-style scores below are judgments on a five-point scale, not venue scores or probabilities.

| Criterion | Score | Assessment |
|---|---:|---|
| Relevance | 4 | Applied intelligent-system evaluation and data quality fit. |
| Novelty | 3 | Useful joint audit; grouped splits and missingness checks individually are established. |
| Soundness | 3 | Strong quarantine and controls; timing, estimand and replication wording need repair. |
| Significance | 3 | Practical warning, currently one corpus and mainly one nonlinear learner. |
| Clarity | 4 | Existing manuscript already maps four RQs to results; avoid adding another sprawling study. |
| Reproducibility | 3 | Extensive saved predictions; exact reproduction, model provenance and release remain incomplete. |

I re-read submission_lncs.tex and checked the result CSVs: CatBoost A/B/E5 means are 0.361361/0.388096/0.426089. B−A interval spans zero; E5−B is [0.008031,0.073744]. These are exploratory results. **G24 is a variable interval ≥24 hours, not fixed-lag growth.**

Five likely objections:

1. **Publication-time availability:** recorded duration missingness is observed at scraping; its availability at publication is **UNVERIFIED**. Fix now: describe nominal publication attributes as retrospectively recorded, and avoid claiming the missingness-driven score demonstrates deployable cold-start prediction. Fatal to that deployment claim, not to a measurement audit.
2. **Estimand/inference ambiguity:** split-mean differences and creator-pooled bootstrap means are not interchangeable; averaging bootstrap draws is not the original point estimate. Fix now: specify each statistic, compute its unresampled estimate, explain repeated appearances and conditional-on-fits intervals. Reused splits do not themselves justify omitting multiplicity control.
3. **Corpus/model specificity:** disclose; one matched boosting sensitivity is feasible. External confirmation is absent, not fatal to a scoped case study.
4. **Reproduction/provenance:** fix packaging and settings; disclose missing historical E5 revision. Remove “differences below 0.005 are noise”: implementation disagreement is not a statistical noise threshold. Verify attribution of target weights to dataset authors; presently **UNVERIFIED** here.
5. **Governance and originality:** owner must confirm reuse/ethics, authorship and overlap with the accepted AICON study. Unresolved false declarations or substantial undisclosed overlap are submission blockers; do not invent statements.

The [official submission page](https://aciids.pwr.edu.pl/2027/submit.html), checked this turn, lists 31 October 2026, 12–15 pages including references (maximum 25 with possible charges), originality and similarity screening. Track-specific anonymity remains **UNVERIFIED**.

## Q2 — Ranked directions

Effort below is **UNVERIFIED planning estimates in Gemini-hours**, excluding human work, downloads and access delays.

| Rank / direction | Benefit; effort | Validity risk / destination |
|---|---|---|
| 1. Claim, estimand and reproduction repair | Highest confidence benefit; 3–6 h | Low; THIS paper, mandatory. |
| 2. One fixed LightGBM baseline | Tests model specificity; 2–5 h | Moderate implementation risk; THIS paper if time remains. Same target/splits/features, train-median handling, no test tuning. Do not call equal tree counts equal compute. |
| 3. Duration media pilot | Clarifies what zeros cannot mean; 2–4 h orchestration plus human time | Selected media cannot explain all missingness; THIS paper only as labelled pilot with consent/access and completed checks. |
| 4. Existing-prediction threshold table | Cheap within-creator coverage sensitivity; 1–2 h | Selection of evaluation population; THIS paper, compact supplement/artifact, not new RQs. |
| 5. TIDES/public-corpus replication | Larger generality benefit; 6–16 h after access | Availability/timing/rights **UNVERIFIED**; FOLLOW-UP unless a complete frozen pilot already exists. |
| 6. Temporal split | Checks calendar transfer; 3–6 h | Shared scrape window confounds age/calendar; FOLLOW-UP, not a repair of exposure horizon. |
| 7. Creator-relative target | Different practical question; 4–10 h | Historical counts may be future information; FOLLOW-UP. Retrospective within-creator centring is a diagnostic, not strict-past breakout prediction. |
| 8. Supplied-transcript section | Uncertain marginal value; SPEC_V3 runtime **UNVERIFIED** | Lineage/selection/hallucination risk; internal results now, FOLLOW-UP publication by default. |

Do not add both LightGBM and XGBoost, group SHAP, a new target and new media to chase significance. A second dataset is attractive but currently less execution-ready than a clean audit artifact.

## Q3 — Team text

**Exclude supplied transcripts from the submission's main findings and appendix at current evidence level.** An appendix does not cure lineage. Preserve the authorized internal experiment without making submission readiness depend on it.

Cheapest decisive provenance check: request one ID-linked raw transcript JSON, audit sidecar, generating run_meta.json and merger trace to its delivered parquet value; reconcile hashes/schema before requesting a batch. A failure stops the independent-media route. A success permits broader checking, not cohort validation.

For main-text reconsideration require generating prompt/model/run records, progress/failure manifest, raw outputs and deterministic merge/cleaning reconstruction across all modelled rows. Then two blinded Vietnamese-capable humans review a proposed 30-video stratified pilot with media, documenting omissions, hallucinations, language and normalized WER/CER where reference text exists; report lyrics separately and sample selection. WER cannot establish independence from hook inputs. Producer supplies records; owner confirms rights; Gemini reconciles manifests/calculates metrics; humans transcribe/adjudicate; Codex verifies. No new media/API work is authorized by this review.

## Q4 — Small backlog beyond SPEC_V3

Proposed new permissions require coordinator approval; existing files remain read-only. Each task writes only its named new script and output directory, disables CatBoost auxiliary writes and sends a completion/BLOCKER message.

| Order / goal | Inputs → allowed outputs | Acceptance / Codex verification | Est. h |
|---|---|---|---:|
| G1 evidence/claim ledger | v2 TeX, macros, CSVs → task_b82_claim_ledger.py; artifacts/acceptance_audit/ | Each claim linked to statistic/source; flag timing, dimensions and inconsistent estimands; inspect all headline rows. | 1–2 |
| G2 inference/threshold audit | Saved row predictions → task_b83_inference_audit.py; artifacts/inference_audit/ | Save original statistic, matched cluster draws, eligibility at 2/5/10 posts, undefined counts; verify independent recomputation. | 2–4 |
| G3 one boosting sensitivity | Public CSVs, frozen manifests/text → task_b84_boosting_sensitivity.py; artifacts/boosting_sensitivity/ | Fixed predeclared LightGBM config, A/B/E5, primary target and duration flag/drop, paired intervals; verify one cell and feature/target equality. | 2–5 |
| G4 reproducible package | Verified scripts/manifests/outputs → artifacts/reproduction_bundle/ only | Clean-directory smoke command, hashes/environment, no hook/media/credentials, accurate rights and missing-revision notes; Codex executes smoke check. | 2–4 |

G2 changes inference presentation only after discrepancies are resolved; preserve historical outputs. No installs, existing-symbol edits or manuscript changes without the applicable authorization/impact workflow.

## Q5 — DONE, stops and v3 changes

DONE means mandatory claim/inference repairs verified, generated tables reconciled, reproduction smoke passes, owner declarations resolved, and a newly built/visually checked submission_v3 PDF meets venue requirements. Negative results count as completion. Optional tasks have frozen cutoffs; no automatic experiment expansion or git commit.

Stop/escalate for failed joins, prohibited inputs, unresolved target/statistic mismatch, missing required dependencies/permissions, bus failure, unauthorized schema/hyperparameter changes, or data-governance blockers. Do not wait indefinitely for transcripts or invent substitute evidence.

Claude creates v3: **Abstract/Introduction:** sharpen measurement-audit contribution and observed-input timing; retain existing RQs. **Data:** URL-ID mapping, zero state, actual flag dimensions (7/27/391 versus nominal 6/26/390), target provenance. **Protocol:** original estimands, conditional intervals, exact environment. **Results:** compact extra-model check and threshold coverage if completed. **Discussion:** distinguish metadata recording from content and prediction; identify unresolved mechanisms. **Availability:** truthful artifact access and owner-confirmed governance. No SOTA, causal leakage magnitude, proven absence, validated media measurements, fixed-horizon forecast or guaranteed acceptance.