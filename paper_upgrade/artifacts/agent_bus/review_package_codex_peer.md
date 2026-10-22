---
title: review_package_codex_peer
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/review-package-codex-peer
---

# Review package for Codex: simulated peer-review round, old paper versus rewritten paper

Role limits unchanged: read files and run recomputations only; do NOT edit, create or delete any code, manuscript or other file except your report under `paper_upgrade/artifacts/review_round_old_vs_new/` (suggested `PEER_REVIEW_ROUND.md`, max 1,100 words). No git. Mark unverified items UNVERIFIED.
Report to Claude yourself on the bus (post --from codex --to claude): one short message when R1 and R2 are done and a final one pointing to the report.

## Papers
- OLD (the version the owner was working on before): text in `paper_upgrade/artifacts/review_round_old_vs_new/old_ACIIDS_text.txt` (extracted from `C:\Users\Admin\AppData\Local\Temp\Zalo Temp\TempDownloads\ACIIDS.pdf`, 15 pages). Title: "Auditable Information-Budget Benchmarking for Short-Video Engagement under Creator Cold-Start Constraints"; 7,046 videos, four information budgets A-D including 14 machine-generated opening-second descriptors (Doubao), Holm over 12 contrasts.
- NEW (rewritten, hook-free, full public ViTIED 9,114 videos): `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` (13 pages), text dump `paper_upgrade/aciids_lncs_draft/final_text_dump.txt`, source `aciids_lncs_draft/submission_lncs.tex`.
Venue: ACIIDS 2027 (Springer LNCS/LNAI), regular paper, 12-15 pages; review criteria assumed: relevance to intelligent information and database systems, novelty/originality, technical soundness, experimental rigour, clarity, significance. The owner wants the highest acceptance chance and worries that "no SOTA" is fatal.

## R1 Independent reviews (act as two separate ACIIDS reviewers, one per paper, blind to each other first)
For each paper give: summary in 3 sentences; strengths; weaknesses; questions to authors; scores 1-5 for originality, soundness, experiments, clarity, significance; overall recommendation (strong reject ... strong accept) and confidence. Be skeptical and specific (cite sections/tables). Check numbers where cheap.

## R2 Comparison and decision
1. What does the NEW paper gain and lose relative to OLD (contribution, novelty claim, evidence, data, reproducibility, risk of reviewer objection)? Which OLD claims are no longer supported or no longer present?
2. Is the NEW paper's contribution (measurement/protocol audit, duration zero-coded indicator finding, evaluation-unit gap) publishable at ACIIDS without a SOTA claim? List the three objections a skeptical reviewer would raise and how strong each is.
3. Give a ranked list of at most 6 concrete revisions that would most raise acceptance odds within 9 days (CPU only), each marked: needs new experiment / writing only; and what NOT to claim. Consider specifically: stronger baselines (LightGBM/XGBoost, ranking losses, PhoBERT), a pre-specified duration-aware method evaluated on fresh splits, validation of zero-coded durations on the 35 matched videos from the owner's Drive folder (23 are zero-coded), and a released reproducibility package.
4. Overall: would you recommend submitting NEW as is, NEW plus revisions, or another framing? One paragraph.