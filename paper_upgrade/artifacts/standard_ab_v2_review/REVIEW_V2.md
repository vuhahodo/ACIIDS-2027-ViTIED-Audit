---
title: REVIEW_V2
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab-v2-review/review-v2
---

# S4 independent review: full public ViTIED v2

Read-only review from allowlisted public CSV columns; no hook fields or `data/` files accessed.

## V1–V5 verification

- **Data rebuild:** two public files yield 9,114 videos / 384 creators (disjoint IDs, 348 shared creators); 4,704 zero durations, including all 383 photo URLs and 49.49% of video URLs. Snapshots: 7,409×4, 1,704×3, 1×2. Duration parse matches stored training values 100%. Global-q99 audit y1 gives ICC **0.755602** / Gini **0.780719**. Old vs other means match: y1 **4.3995/4.1613**, missing captions **5.86%/17.75%**.
- **E2/E1:** independent E2 A/B means **0.3569/0.3925**, within 0.01 of Gemini’s **0.3614/0.3881**, though per-seed values differ. Labels/splits match. E1 B: **0.5723/0.3767** (video-random/grouped), near Gemini’s **0.5716/0.3752**. Runner uses `thread_count=2` vs SPEC’s 4; cause of residual rho differences is **UNVERIFIED**.
- **Duration:** independent A means raw/flag/drop/photo **0.3566/0.3569/0.0874/0.3575** (within 0.01); X1 F0 is **0.3161**. `repair` fills zeros from another scrape and flags only unrepaired rows; `repair_keepflag` preserves the original-zero flag. Repair mapping does not consult y, but uses later-scrape metadata. I count **1,074** latest-zero videos repairable from other snapshots.
- **Growth:** G24 has **9,009 videos/384 creators**; G48 **1,889/250**. Recomputed G24 B−A: seed-means difference **+0.1864**, bootstrap **+0.1909 [0.1443, 0.2364]**, close to CSV **+0.1873 / +0.1919 [0.1444, 0.2378]**. X4 uses first-snapshot features and later-view outcomes; G24 intervals vary (>=24 h), G48 is 42–54 h.
- **E5/X3:** ordered text and `.npy` hashes match sidecars; embeddings are 9,114×384 with mean norm 1.0. Model/prefix/pooling/L2 match; tokenizer/revision are **UNVERIFIED**. X3 permutes B’s 20 text columns separately within train and test creators; metadata stays fixed, no test labels enter training. Fold-0 B rho: aligned **0.56556**, permuted **0.55284**. Aggregate drop **0.01105**; protocol gap **0.19642→0.18678**.

## V6. Results_V2 claims to correct

1. **Dataset protocol (header):** “0.0% creator overlap in evaluations” is false for E1’s video-random KFold, which permits creator overlap. Restrict this statement to the creator-disjoint E2 outer splits.
2. **Selection interpretation:** “significantly higher” is unsupported without an inferential test. The selection CSV gives Cohen’s d **+0.09885**, not **+0.22** as the prose says. The zero-duration difference is small (0.5139 vs 0.5237).
3. **E1 interpretation:** the observed cross-protocol gaps are A **+0.00894**, B **+0.19642**, B_E5 **+0.08300**. “Inflates” implies a causal estimate on matched test cases; the folds differ. The claim of roughly +0.17 to +0.19 “across all budgets” is numerically false for A and B_E5.
4. **E2 wording:** B−A CI includes zero, so call it an inconclusive positive estimate, not established “incremental value.” E5−B CI excludes zero in this exploratory family, but do not generalize beyond this target/split/model.
5. **X1 headline:** “confirms the flag carries the majority of duration signal” overstates a predictive ablation as a mechanism. F0 (flag only) mean is 0.3161, F1 is 0.3160, F3 (time only) 0.0870. The stated F1−F3 bootstrap CI cannot be checked: no X1 contrast CSV exists, and consolidated `x_contrasts.csv` contains X4 rows only.
6. **X2 headline:** says 919 repairable zeros; independent full-union count is 1,074. Its stated CI [+0.0033,+0.0204] does **not** span zero, contrary to the text. X2 summary means show B repair_keepflag 0.3993 vs flag 0.3881, but the asserted bootstrap contrast/CI has no saved X2 contrast CSV, so it is not independently auditable.
7. **X3 headline:** “massive drop” and “primarily as creator identifiers” are contradicted by the CSV: B video-random drops 0.0111, and the protocol gap barely changes. The script uses 3 permutation seeds, although the frozen follow-up spec requires 5; its comment that this is permitted by SPEC_V2 is wrong.
8. **X4 headline:** “fixed-horizon” is inaccurate for G24 (any interval >=24 h). G48 B−A is positive by seed means, but its bootstrap CI **[-0.0187, +0.1501]** includes zero. “Without platform scrape leakage” is too broad: first-snapshot features are used, but the outcome itself is computed from later scraped views. State the feature/outcome timing explicitly.
9. **Limitations:** zero durations being scrape artifacts rather than actual lengths is **UNVERIFIED**; photo URLs are all zero-coded, but the meaning of other zero values is not established. “All evaluations” being pooled cross-creator is also overbroad because E4 includes centered metrics.
10. **Wall time / saved evidence:** RESULTS_V2 contains no wall-time total. The log spans 20:41:55–23:09:09 UTC across restarts; the final `total_elapsed=5.73s` is per-process, not cumulative. X1/X2 headline CIs are not represented in saved contrast CSVs, contrary to the spec’s saved-number requirement.

## Artifacts

Independent recomputation scripts and outputs are saved in this review directory.
