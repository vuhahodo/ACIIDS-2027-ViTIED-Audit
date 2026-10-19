---
title: ROUND6_HANDOFF
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round6-handoff
---

# Round 6 handoff — updated 2026-10-19

## Session status

Round 6 analyses and manuscript edits were extended on 2026-10-19. The current manuscript includes a compact abstract, revised contributions, a Discussion, spline-Ridge and alternate-target checks, creator-centered MDE sensitivity, and terminology cleanup. The master PDF was rebuilt and synced to `paper_upgrade/TEAM_REVISION.pdf` (24 pages). No ethics, author-anonymity, venue/page-limit, or raw-output status was inferred; author confirmation remains required before asserting those items.

## GitNexus / project context for the next session

- Indexed repo name: `RIVF`; workspace path: `D:\HocTap\NCKH_2026\RIVF`.
- Verified GitNexus resource: `gitnexus://repo/RIVF/context`; 2,697 symbols, 3,177 relationships, 117 communities, 27 execution flows; resource did not report staleness.
- In a new Codex session, first read `AGENTS.md`, this file, and `paper_upgrade/artifacts/ROUND5_REVIEW_RESOLUTION.md`; then read GitNexus context and query for `task_b20_round6_controls.py`, `task_b12_upgraded_benchmark.py`, and `task_b09_inference_consistency.py` before making code changes.
- Serena/basic-memory MCP tools were unavailable in the session that created this note. `AGENTS.md` and this handoff are the verified persistent workspace notes.

## Round 6 work done

Added `paper_upgrade/benchmark_scripts/task_b20_round6_controls.py`. It refits CatBoost B/D under the standard five creator-disjoint splits for (a) a train target centered within each training creator, evaluated against held-out within-creator centered targets, and (b) a target residualized against log video age using a linear fit on each outer training split, with models refit on residualized training outcomes. It also supports a 10,000-resample audit of existing top-tail bootstrap estimates.

The refits completed and these reusable row-level artifacts were written:

- `paper_upgrade/artifacts/ROUND6_CREATOR_CENTERED_PREDICTIONS.csv`
- `paper_upgrade/artifacts/ROUND6_AGE_RESIDUAL_ROW_PREDICTIONS.csv`

The 10,000 creator-cluster bootstrap / 10,000 creator-level paired prediction-swap outputs were saved:

- `ROUND6_CREATOR_CENTERED_INFERENCE.csv`: CatBoost D--B `+0.00945`, bootstrap 95% CI `[-0.01204,+0.03148]`, 241 creators, 10,000 resamples. This is the more relevant refit-on-centered-target estimand; it supersedes neither the previous post-hoc prediction-centering estimate (`-0.001493`, CI `[-0.020159,+0.017320]`) nor the held-out per-creator correlations; present both as distinct estimands. Both remain unresolved.
- `ROUND6_AGE_RESIDUAL_INFERENCE.csv`: CatBoost D--B `+0.04790`, creator-cluster bootstrap 95% CI `[+0.02242,+0.07227]`, creator-level swap `p=(b+1)/(B+1)=0.000200` for 10,000 swaps, 241 creators and 10,000 bootstrap resamples. Residualization and model refitting used the outer-training fold; retain the caveat that this removes only a linear component of log age.

The tail-only 10,000 bootstrap audit has now completed and wrote `ROUND6_TOP_TAIL_BOOTSTRAP_AUDIT.csv` with all six model/metric rows. All intervals include zero. NDCG observed deltas / bootstrap means / bias / 95% CI: Ridge `-0.01812 / -0.01484 / +0.00328 / [-0.03582,+0.00544]`; Random Forest `+0.00215 / +0.00039 / -0.00176 / [-0.01604,+0.01748]`; CatBoost `-0.02325 / -0.01549 / +0.00776 / [-0.03646,+0.00664]`. P@10%: Ridge `-0.01391 / -0.02146 / -0.00756 / [-0.05456,+0.00923]`; Random Forest `+0.01034 / +0.00452 / -0.00582 / [-0.02212,+0.03142]`; CatBoost `-0.01532 / -0.00856 / +0.00676 / [-0.03684,+0.01932]`. The paper now gives CIs and bootstrap means and notes that percentile intervals need not be centered on the observed estimate.

The Round 6 PDF build succeeded in two Tectonic passes. The bundled build script found no fatal LaTeX errors or undefined citations/references; the log has no overfull boxes. Fontconfig and underfull box/vertical-space warnings remain. The latest build is 24 pages; both PDF copies are byte-identical at 300,857 bytes.

To finish only the tail bootstrap (does not refit models):

```powershell
python paper_upgrade/benchmark_scripts/task_b20_round6_controls.py --tail-only
```

It reads frozen `UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv`, runs 10,000 cluster bootstraps for NDCG@Top-10% and P@Top-10% across Ridge, Random Forest, and CatBoost, and incrementally writes `ROUND6_TOP_TAIL_BOOTSTRAP_AUDIT.csv` with estimate, bootstrap mean, estimated bootstrap bias, percentile CI, and resample count. Check all six metric/model rows are present before using it.

## Initial Round 6 manuscript edits completed

1. **Abstract:** change “indicating substantial creator-level composition” to “suggesting …”; report aligned CatBoost D--B `+0.0466` vs within-creator-permuted `+0.0285` (about 61% retained / 39% lower; descriptive). Report RF as borderline under the primary family (`p_adj=0.0473`) and not below 0.05 in the expanded 36-test sensitivity family (`p_adj=0.1505`), without selecting one family as uniquely definitive. Say “unresolved within-creator increment,” not “no increment.” Remove P@10% numeric detail if needed to shorten.
2. **Introduction/Discussion:** distinguish practical pooled cold-start cross-creator ranking (a valid platform estimand) from within-creator video-level content effects. Update the final Introduction question to ask both pooled transfer and whether a within-creator increment is resolved. State domain indicators improve B from baseline CatBoost Budget B mean `0.3643` to B+domain `0.4262` (`+0.0619`), larger than aligned D--B `+0.0466`; with domain included the descriptor increment is `+0.0287`, about 38% lower. Topic labels are exploratory post-hoc controls, not part of the frozen budgets and not established as publication-time available; do not frame them as deployable inputs.
3. **Results:** report new train-centered-target refit separately from previous post-hoc centered scoring; explicitly explain training target centering is by creator in each outer training fold, test target centering is for evaluation only, and bootstrap resamples creators across paired budgets/splits. Both estimates imply “unresolved,” not evidence of zero effect.
4. **Age residual:** replace “no CI” with new creator-bootstrap CI and swap p. Clarify train-fit residualization and refitting; retain linear-only age adjustment caveat.
5. **Table 5/source cohort:** remove the split-level t intervals based on five overlapping seed summaries. Report paired D--B point estimates only (`+0.0435`, `+0.0566`) with clear descriptive caveat, or compute a proper creator-level interval if row-level support permits.
6. **Top-tail results:** after `--tail-only`, report the 10,000-bootstrap CIs and bootstrap mean-minus-observed bias. If the estimates remain off-center, describe percentile CI asymmetry and do not imply the interval is centered on the point estimate.
7. **General wording:** replace “no resolved increment” with “increment remains unresolved” where phrased as a claim of absence; use “opening-segment descriptors” in prose (preserve literal feature column names). Do not claim category labels are known at posting absent provenance.

## 2026-10-19 follow-up: priority analyses and narrative

- Recomputed the post-hoc prediction-centering creator bootstrap to 10,000 draws for consistency with the train-target-centered refit. `ROUND6_POSTHOC_CREATOR_CENTERED_INFERENCE.csv`: D--B `-0.001493`, 95% CI `[-0.021690,+0.017462]`, bootstrap SE `0.009995`, 241 creators. This differs from refit-on-centered-target `+0.009453`, CI `[-0.012045,+0.031484]`; both are unresolved.
- Approximate MDE for the centered-target refit: the 95% CI width implies bootstrap SE about `0.0111`; under a two-sided normal approximation at alpha .05 and 80% power, MDE is `2.80 x SE ~= 0.031`, about two-thirds of pooled CatBoost D--B `+0.0466`. Manuscript calls this rough sensitivity, not prospective power.
- Spline Ridge (five-knot cubic duration spline; spline and scale fits train-fold-only; alpha selected by creator-grouped inner CV) completed: B mean test rho `0.3953`, D `0.4083`, paired D--B mean `+0.0130` (SD `0.0127` across five seeds). Artifact: `ROUND6_SPLINE_RIDGE.csv`. Exploratory; no creator-bootstrap CI or multiplicity-adjusted test.
- CatBoost alternative targets: unweighted interaction rate `ln(1+min((likes+comments+shares+saves)/max(views,1), q99_train))`: B mean rho `0.2053`, D `0.2130`, D--B `+0.007627`, creator-bootstrap 95% CI `[-0.027584,+0.044843]`; log views `ln(1+views)`: B `0.4150`, D `0.4576`, D--B `+0.042611`, CI `[+0.018172,+0.065981]`. Both use 10,000 creator-cluster resamples and remain outside the 12/36-test families. Predictions and inference are in `ROUND6_ALTERNATE_TARGET_PREDICTIONS.csv` and `ROUND6_ALTERNATE_TARGET_INFERENCE.csv`.
- Manuscript changes: abstract shortened to roughly 100 words; contributions now open with the empirical finding; added a Discussion centered on duration, coarse domain labels, the descriptor increment, and practical limits; clarified exploratory status of age-residualized and alternate-target analyses; updated source-cohort and top-tail reporting; replaced narrative uses of “hook” with “opening-segment descriptors” while preserving literal feature-column names and the dataset title.
- Figure 2 generator now reads `PRIMARY_STATISTICAL_CONTRASTS.csv` rather than the stale inference artifact and uses opening-segment terminology. Figure 2 was regenerated; displayed values match the current primary Table 2 estimates.
- Latest PDF rebuild completed in two Tectonic passes; 24 pages, no fatal errors, undefined citations/references, or overfull boxes. Fontconfig and underfull box warnings remain. Synced PDF: `paper_upgrade/TEAM_REVISION.pdf`.

## Mandatory author / venue questions — stop before asserting answers

- Confirm ethics review/IRB approval or exemption, institution and reference number if any; exact data source/collection procedure; applicable platform terms and data-use/legal basis; whether creator IDs are pseudonymized and what content is redistributed.
- Confirm exact target venue and template, page limit, double-blind rules, whether named authors/ORCID/emails must be removed for submission, and repository anonymization requirements.
- Confirm original LLM raw responses, prompts, model/version identifiers, and post-processing are actually archived; update Limitation 4 language only to match storage reality.

Until confirmed, do not add a fabricated ethics declaration or change author identity information. The manuscript still contains a Data and Code Availability statement asserting anonymized peer-review materials and future Zenodo archiving; verify those assertions against the actual repository/archiving plan before submission. After the author/venue confirmations and any resulting edits, rerun the PDF build:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File paper_upgrade/build_and_sync_pdf.ps1
```

## Build and tracked workspace state

The latest verified build is Round 6: 24 pages, no fatal errors, undefined citations/references, or overfull boxes; some underfull and Fontconfig warnings remain. Many project files were already modified/untracked by prior work; preserve unrelated user changes. Do not run repository-wide cleanup or revert files.
