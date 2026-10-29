---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/search-head/verify-g14-a
title: VERIFY_G14A
type: note
---

﻿# Codex re-verification: G14A search-optimised ranking head

Verdict: PASS

The updated results now distinguish DE-O3's test mean (0.7033) from the per-seed inner-OOF-selected conventional comparator mean (0.6873), with equal weighting (0.7050) explicitly labeled as separate context. H2 similarly reports DE-O2 0.1370 against its selected comparator mean 0.1138, and equal weighting 0.1315 separately. The paired bootstrap contrasts and intervals continue to agree with `contrasts.csv`.

The revised negative tests call production `optimize_simplex_weights` leakage guard, `build_features` index guard, and `check_creator_disjointness`; `TEST_LOG.txt` reports 7/7 passing. Code inspection continues to show search fitness uses outer-train OOF values and train creators, with held-out score evaluation downstream.

The complete optimizer/base-model execution remains UNVERIFIED beyond the supplied artifacts; this review did not regenerate the 5x3x5 runs.