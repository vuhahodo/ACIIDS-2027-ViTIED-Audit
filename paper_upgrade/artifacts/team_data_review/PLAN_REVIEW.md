---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/plan-review
title: PLAN_REVIEW
type: note
---

# Plan review — conditional approval

Review basis: draft V3, TEAM_DATA_REVIEW.md and its CSVs, REVIEW_V2.md, and the supplied accepted-paper text. Acceptance is owner-reported; external status **UNVERIFIED**. Do not launch training until the owner approves the corrected frozen plan.

## Pass/stop rules

**P0 must resolve ASR provenance, not merely hash the parquet.** Require an ID-linked manifest identifying media hash, ASR model/checkpoint, settings, audio interval, extraction code/version and failures; inspect that code's inputs and obtain the producer's confirmation that hook JSON, outcomes and platform context were excluded. Spot-check manifest linkage to retained transcripts. Hashing cannot establish historical lineage. Missing evidence means **STOP/BLOCKED** for the media-derived claim and training; do not silently relabel supplied text as verified ASR. Current lineage is **UNVERIFIED**.

Loader pass: URL-ID bijection, exact matched counts, public latest-snapshot outcomes, frozen count/duration parsers, train-only missing-share imputation and cap, preserved missing transcripts, feature allowlist. Public shares were zero-filled in the package on 181 rows; never import package outcomes. M must be transcript embedding plus derived nonempty flag only, not unspecified “admissible flags.” Freeze E5/tokenizer files, hashes, pooling, prefix and truncation. Different caption/ASR checkpoint states invalidate attribution to text source.

Freeze metrics, seed aggregation, bootstrap statistic and original point estimate before execution. Resample unique creators jointly across seed appearances, preserving matched predictions and repeated-cluster identities. Undefined correlations remain missing with counts, never zero. Fix 2,000 draws; changing this requires BLOCKER approval, not an unattended reduction. Add a nonempty-transcript-flag-only comparator to separate availability from semantic signal. Specify exactly which augmented arms receive permutation controls and which quality strata are evaluation-only versus refitted.

## Family and selection

Keep {(A+M)−A, (B_E5+M)−B_E5} as the declared exploratory primary family; report ordinary intervals and multiplicity-aware 97.5% intervals. Other contrasts remain exploratory. Use matched comparisons for incremental M effects. For selection context, compare existing full-cohort B_E5 with its matched-cohort rerun using identical settings, reporting cohort composition and creator coverage. These are different fitted estimands, not a paired gain. **Do not add IPW:** unobserved media availability/annotation selection and uncertain positivity undermine a population correction. No extension result generalizes automatically to all public videos.

## Accepted-paper lessons

Add RQ-to-evidence mapping and nested-increment CIs. Add threshold 2/5/10 as held-out evaluation sensitivity, with unchanged trained models and eligible video/creator counts; do not select the best threshold. It changes the evaluated population, not historical depth. No temporal feature leakage arises from that evaluation restriction.

Reject group SHAP shares as independent evidence or causal contribution; optional descriptive attribution is unnecessary here. Keep creator-relative targets/history in ROADMAP. Earlier posting dates alone do not make later-scraped outcome counts available at prediction time. A small minimum history is not automatically safe; feasibility needs a coverage distribution and timestamp audit. Mean posts per creator cannot establish infeasibility at a particular threshold. These issues also require checking in TIDES rather than assuming safety from “strict-past.”

## TIDES and corrected phases

TIDES replication fits the measurement-audit story, but a new paper needs more than one replicated gap. Availability, permissible reuse and timestamp integrity are **UNVERIFIED**. Cheapest decisive pilot: one frozen metadata/text model, one outcome, matched video-random/grouped protocols, creator-overlap and missingness diagnostics; no expensive media extraction. A gap supports further study, not a causal leakage estimate. Extend only after replication specifications and author-paper overlap are documented.

| Phase | Owner / required correction |
|---|---|
| P0 | Claude freezes gates, permissions, manifests and estimands; owner approves. |
| P1a | Gemini loader/dry-run; Codex verifies before costly training. |
| P1b–P2 | Gemini experiments; Codex independently rebuilds A and B_E5+M, labels/splits/features and bootstrap. |
| P3–P4 | Gemini drafts section inside media_matched; Claude creates submission_v3.tex; Codex verifies claims and new PDF. |
| P5–P6 | Codex roadmap under team_data_review; Claude final report, no commit. |

The existing Gemini allowlist excludes manuscript edits: correct ownership as above. Independent reproduction should reconcile exact inputs and settings first; unexplained ≤0.005 rho disagreement is not automatic acceptance.

Runtime is **UNVERIFIED**: provisionally allow several hours plus provenance resolution; benchmark one fold and bootstrap batch before promising completion. Biggest unattended risk: provenance cannot be recovered automatically. Checkpoint stages and stop explicitly rather than generating a polished but unsupported media claim.