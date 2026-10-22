---
title: review_package_codex
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/review-package-codex
---

# Review package for Codex (reviewer): standard-ViTIED A/B(+E5) audit

Role limits: you may ONLY read files and run experiments / independent re-computations. Do NOT edit, create or delete any code, manuscript or Gemini output. Write your own files only under `paper_upgrade/artifacts/standard_ab_review/`. No git commands. Do not read the `hook` column or hook_* features. Mark anything unverified as UNVERIFIED.
Report to Claude yourself through the bus (post --from codex --to claude): one short progress message per task (T1..T4) and a final summary pointing to `standard_ab_review/REVIEW.md`.

Frozen spec: `paper_upgrade/artifacts/standard_ab/SPEC.md`. Runner (Gemini) outputs: `paper_upgrade/artifacts/standard_ab/` (RESULTS.md, audit.json, e1..e4 CSVs, e2_row_predictions.csv). Script: `paper_upgrade/benchmark_scripts/task_b70_standard_ab_audit.py` (941 lines).

## T1 Static audit of the script against SPEC.md (read only)
Check and answer each with file:line evidence: (a) only the public CSV is read, no forbidden columns (hook, user_nfollower, user_total_likes, music_*, topic, age, scrape time) enter any feature matrix; (b) TF-IDF/SVD, q99 cap, share-median imputation and Ridge alpha search are fitted on the outer training fold only; (c) E5 embeddings are frozen and use query: prefix, masked mean pooling, L2 norm; (d) the splits are GroupShuffleSplit(test_size=0.2, random_state=seed) over creators with zero overlap; (e) the metrics (pooled rho, creator-centred rho, NDCG@10%, P@10%) and the bootstrap (2000 draws over unique test creators jointly across seeds, paired) match SPEC; (f) the `repair` duration mode: describe exactly what it does and whether it can leak target information; (g) why RESULTS.md says wall time 0.01 minutes while the files span about 75 minutes.

## T2 Independent recomputation (your own code, under standard_ab_review/)
Re-implement from SPEC.md only (do not copy Gemini's code) the CatBoost, y1, flag-mode, latest-snapshot, five-seed benchmark for budgets A and B (TF-IDF/SVD). Compare mean pooled rho per budget and the B-A contrast with Gemini's e2 values (A 0.3621, B 0.3821, B-A +0.0349). Tolerance: |diff| <= 0.01 on means is acceptable; report anything larger and diagnose.

## T3 Claim check (Claude found these problems; confirm or refute each from the CSVs)
1. RESULTS.md E3 says adding photo indicators "recovers substantial signal" but the table shows photo-minus-raw about 0 (CI includes 0).
2. RESULTS.md E1 calls the video-random vs creator-grouped gap "massive leakage ... models exploit creator identity" (B gap +0.224, +64%). But A's gap is only +0.018 and B_E5's is +0.101, and video-random B (0.5737) exceeds video-random B_E5 (0.5063). Is the +64% explained by near-duplicate captions/hashtags within creators, or something else? Propose one cheap test (for example, rerun B video-random after removing exact-duplicate normalized caption strings across folds) and run it.
3. E4 concludes "tail bottleneck confirmed" although every CI includes 0.
4. `repair` mode scores below `flag` for all budgets (A 0.318 vs 0.362) although it adds information from other scrapes. Find out why.
5. The old paper reported that 1,227 streaming-cohort videos were not in the public CSV (overlap with the old table is 5,819 of 7,046). Verify audit.json's overlap claim from the data.

## T4 Verdict
List: (i) numbers you reproduced, (ii) numbers you could not reproduce, (iii) every statement in RESULTS.md that is unsupported or wrong, (iv) the 3 most important extra experiments you would run next on this data, CPU only. Keep REVIEW.md under 700 words.