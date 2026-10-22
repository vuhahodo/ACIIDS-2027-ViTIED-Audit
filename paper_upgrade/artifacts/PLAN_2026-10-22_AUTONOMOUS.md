---
title: PLAN_2026-10-22_AUTONOMOUS
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/plan-2026-10-22-autonomous
---

# Autonomous plan to finish the paper today (2026-10-22), owner: Claude (coordinator)

Goal: a submission-ready 12-15 page ACIIDS LNCS PDF built only on the public ViTIED data (training + streaming = 9,114 videos), with no use of the 14 AI hook descriptors, with every number traceable to a CSV and independently cross-checked. Deadline of the venue: 2026-10-31. Stop condition: final PDF built, passes the mechanical checks, review findings closed, handoff report written.

Roles: Gemini runs experiments and builds assets; Codex only runs/verifies (no code or manuscript edits); Claude writes the manuscript, the figure script and the final report. Everyone reports through the bus (`paper_upgrade/tools/agent_bus.mjs`); Claude watches it with the Monitor tool.

## Stages, owners, gates
| # | Stage | Owner | Gate to pass |
|---|---|---|---|
| S1 | V2 data build + audit (SPEC_V2 D1, D2) | Gemini | n=9,114 videos/384 creators confirmed; duration derivation checked on the training file; selection audit written |
| S2 | E1-E4 on v2 | Gemini | bus message per stage; CSVs written; training-file-only v1 outputs untouched |
| S3 | X1-X4 on v2 | Gemini | same |
| S4 | Independent verification of v2 | Codex | reproduces A/B seed rhos from SPEC_V2 with its own code; checks D1 derivation, E5 hash sidecar, selection audit, cohort breakdown; lists every unsupported sentence in RESULTS_V2.md |
| S5 | Manuscript rewrite + figures | Claude | all numbers pulled from the v2 CSVs by a script (no hand-typed numbers); no mention of hook descriptors as features; 12-15 pages |
| S6 | Build + mechanical lint | Claude (tectonic via build_submission_pdf.ps1) | two passes ok, no undefined refs, no overfull boxes, page count 12-15, all figures/tables cited |
| S7 | Manuscript number/claim audit | Codex | table of every number in the .tex vs CSV; list of overclaims; read-only |
| S8 | Fix + rebuild + final handoff | Claude | all S7 findings closed or explicitly kept as limitations; report for the owner |

Parallelism: while Gemini runs S1-S3, Claude drafts non-numeric sections (related work, design, limitations) and the figure/number-injection scripts; Claude fills numbers only after S4.

## Watchdogs and fallbacks (no human needed)
- If Gemini sends no bus message for 30 min, nudge once via the bus; if still silent after 15 more min, check `standard_ab_v2/run_log_v2.txt` and the Gemini panel (`gemini-tail`); if it is stuck, Claude runs the script phases itself.
- If a stage reports a BLOCKER, Claude decides within the frozen spec; changes to frozen choices are recorded in the paper as deviations.
- If v2 cannot finish by 14:00 local time, fall back to the finished v1 (training-file-only) results plus whatever v2 stages completed, and say so in the paper.
- Disagreement between Gemini and Codex numbers beyond 0.01 in rho: Claude re-derives from the row-level predictions before accepting either.
- Codex never edits; Gemini never touches `standard_ab/` v1 outputs or the manuscript. No git commits or pushes happen without the owner.

## Things only the owner can finish (listed in the final report, not invented)
Author names/affiliations/ORCID confirmation, ethics and data-governance declaration wording, EasyChair anonymity rules, similarity/plagiarism check, human reading of the PDF, the actual upload.

## Writing rules for the manuscript
Frame as an auditable measurement/protocol study of retrospective reach ranking under creator cold-start. Claims limited to: pooled association, protocol gap, duration-missingness dependence, text increments, no evidence of within-creator/tail improvement, horizon sensitivity. No causal, no early-virality, no SOTA, no mechanism for the protocol gap unless X3 supports it. Report both the difference of means and the creator-bootstrap contrast and label them. State that five seeds reuse creators and all inference is exploratory.