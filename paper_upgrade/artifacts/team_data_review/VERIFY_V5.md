---
title: VERIFY_V5
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-v5
---

# VERIFY_V5 — 2026-10-27

## Final narrow recheck, 2026-10-27

**Final verdict: PASS, content-wise, pending owner-only declarations/decisions.** The E1 sentence now says the A/B changes are less than `\\vThreshMaxBound{}`; `numbers_v5.tex` defines that macro as `0.002` and the accompanying generated `\\vThreshMaxShift{}` as `0.0016`. The changelog records generation from the inference and seed-metric CSVs, with exact maximum `0.00159685`; the bound is valid. Existing threshold macros remain defined.

Current v5 TeX SHA-256 is `891b8e92ac2877a58b7dc351991965b1482a5cf6eb4a4abf80a403cf3d874f0c`; PDF SHA-256 is `602337d2283a7f8c3727216ee267b28744b586dad45c0b74d76bfde34f9c798f`; page count remains 15. The `.tex` and `.log` contain no `??`, and the log has no undefined-reference warning. The G9 source adds the requested E1 sentence change and generated macro input/file; all other E1–E9 checks recorded above remain valid. The prior v5 source was overwritten in place, so a bytewise old-v5/new-v5 diff is unavailable; the preserved v4 baseline and current diff still show only the approved E1–E9 manuscript edits plus the new E1 macro input. No content issue remains from this narrow check.

**Verdict: FAIL, one required manuscript correction.** Read-only review of `submission_v5.tex` and its PDF against v4, the G8 E1–E9 allowlist, generated tables, raw result CSVs, and analysis code. No manuscript or generator was edited.

## Required fix

In the evaluation-population sentence, replace “sets A and B change by at most 0.001 in either score” with a bound computed from the unrounded CSV, such as “sets A and B change by less than 0.002 in either score.” Prefer generating the bound from `artifacts/inference_audit/threshold_table.csv` and `artifacts/standard_ab_v2/e2_seed_metrics.csv` rather than typing it into generated manuscript content. The current 0.001 statement is true only after rounding to three decimals. Against the unrestricted five-seed means, the largest absolute change is **0.00159685** (A pooled rho, threshold >=10); A centered at >=5 changes 0.00132242 and B pooled at >=10 changes 0.00133658. Thus the current unqualified statement is false. Rebuild and update the changelog/self-check after the fix.

## Checks

- The TeX diff is confined to E1–E9 (14 added, 21 removed lines); E4–E9 wording is the requested text. No rejected weights-provenance, solver/floating-point, calibration-offset, or `|T_k|=k` claims were introduced. Results tone, Fig. 1 asset, Tables 5 and 6, author block, and owner TODO remain as in v4. The v4 TeX SHA-256 is `74a9d977c357dd906366dee768ad151b2eacbadf20a6354c4f9e48cae955e6b5`, identical to the archived package copy; v4 PDF remains `045a6843cb566ca0b131645e2098b4df310e9b59eb7d6c181a9efd6104bbb75a`.
- E1 counts and scores use defined `tables_v3/numbers_v3.tex` macros, and no `tab:thresh` reference remains. The E5 rounded values agree with `threshold_table.csv`. The numeric bound fails on unrounded values as above.
- E2 `tables_v5/tab_robust.tex` differs from `tables_v2/tab_robust.tex` only by deleting the three primary/latest rows and following `\midrule`. Three specification blocks remain; its caption is accurate.
- E3 lists seven treatments in `tables_v2/tab_duration.tex`; `task_b74_make_figure.py` plots six and excludes raw + photo-URL flag. Text and caption counts agree. E4 correctly distinguishes split means from bootstrap contrast means.
- E9(a) agrees with `task_b90_formula_checks.py`: creator means are weighted by appearances and within moments use population normalization. E9(b) agrees with paired resampling of creator appearances. E9(c) agrees with computing rank components once on pooled appearances.
- v5 TeX SHA-256 `bbc9459322fba5c58c605c9606ea1735cf936269d6db0e6e778cc05d7b2dc695`; PDF SHA-256 `8584afeabee1319fcd8b90c83d05f391fe9ef1b5e855442c6fafd54fed1d8a6f`. PDF has 15 pages. Page 14 starts references; page 15 contains references 8–14 and ends around y=299 pt, leaving most of the page blank. The log has no undefined-reference warnings or `??`; maximum overfull box is 0.83524 pt. The 2-pass build is reported in the self-check, not independently rerun here.

## Owner statements and reviewer triage

The v5 text is **consistent** with the owner's statements that this ViTIED study differs from the AICON paper in dataset/formulas and that the selected ACIIDS track does not require anonymity: it makes neither an overlap-resolution nor anonymity assertion. Both external facts remain **UNVERIFIED** by this review, and v5 contains no AICON citation. A short, neutral related-work citation is advisable if the AICON paper is materially related, after the owner confirms its bibliographic details and relationship. It can describe the earlier paper's dataset and outcome and state the present study's ViTIED corpus and retrospective audit scope; avoid declaring “no overlap.” No declaration should be added solely on this review. Keep the rejected mechanism/provenance edits rejected until evidence is available; the tie clause is unnecessary because top-k selection already fixes k items.

The separate Argon-package recheck is recorded in `VERIFY_ARGON.md` and remains FAIL for one malformed count.
