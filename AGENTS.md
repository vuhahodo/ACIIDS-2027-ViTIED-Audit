---
title: AGENTS
type: note
permalink: rivf-engagement-benchmark/agents
---

# AGENTS.md — RIVF Project Context & Architectural Guide

## 1. Project Overview & Scope
- **Repository Root:** `D:\HocTap\NCKH_2026\RIVF`
- **Topic:** Auditable Information-Budget Benchmarking for TikTok Short-Video Engagement under Creator Cold-Start Constraints.
- **Target Venue:** Springer LNCS format (ACIIDS / RIVF conference).
- **Core Manuscript:** `paper_upgrade/aciids_lncs_draft/main_lncs.tex`
- **Compiled Master PDF:** `paper_upgrade/TEAM_REVISION.pdf` (Round 7 build: 25 pages; see `paper_upgrade/artifacts/ROUND7_RESEARCH_AND_ACCEPTANCE_AUDIT.md`).
- **Scientific Framing:** Auditable benchmark & negative-results paper on retrospective engagement velocity. NOT early virality forecasting; NOT causal claims.

---

## 2. Dataset & Information Budget Taxonomy
- **Universe:** VN-ViTIED-Hook (7,046 videos across 358 creators).
- **Evaluation Design:** Five repeated `GroupShuffleSplit` outer seeds (`42, 123, 456, 789, 1010`) with **0.0% creator overlap** between train (286 creators) and test (72 creators).
- **Four Frozen Budgets:**
  - **Budget A (6 feats):** Publication metadata (duration, post_hour, post_day, cyclic sine/cosine).
  - **Budget B (26 feats):** Budget A + 10 caption + 10 hashtag TF-IDF/SVD components (fitted exclusively on train fold).
  - **Budget C (20 feats):** Budget A + 14 machine-derived opening 5-second hook descriptors (Doubao-Seed 2.0 Mini).
  - **Budget D (40 feats):** Comprehensive (Budget B + 14 hook descriptors).
- **Strict Quarantine:** Scrape-time platform statistics (`music_nused`, follower counts, total likes) are strictly excluded from all budgets to prevent leakage.

---

## 3. Ground Truth Benchmarks & Primary Findings
- **Primary Target:**
  $$y_i = \ln\left(1 + \frac{\min(W_i,\, q_{99})}{\max(T_{\text{exist}, i},\, 1.0)}\right)$$
  where $W_i = \text{views} + 3\text{likes} + 5\text{comments} + 7\text{shares} + 4\text{saves}$ (winsorized at train 99th percentile $q_{99} \approx 6{,}788{,}146$).
  - *Views-Dominated Composite:* Views count is orders of magnitude larger than comments or shares; $W_i$ has $\rho = 0.9996$ with an unweighted sum. Heuristic weights do not alter rank metrics.
  - *CatBoost Budget D vs. B:* $\Delta\rho = +0.0466$ (95% CI $[+0.0233, +0.0697]$; within-target 12-test Holm $p_{\text{adj}} = 0.0036$; broader 36-test sensitivity-family $p_{\text{adj}} = 0.0108$).
  - *Random Forest Budget D vs. B:* $\Delta\rho = +0.0378$ (95% CI $[+0.0124, +0.0628]$, Holm $p_{\text{adj}} = 0.0473$).
  - *Standardized Ridge (scaled + creator-grouped alpha tuning):* $\Delta\rho = -0.0008$ (95% CI $[-0.0249, +0.0228]$, Holm $p_{\text{adj}} = 1.0000$).
- **Top-Decile Divergence (NDCG@Top-10%):**
  CatBoost NDCG falls from $0.7323$ (Budget B) to $0.7091$ (Budget D); Ridge falls from $0.7155$ to $0.6974$. Global ranking improvements do not transfer to top-decile retrieval.
- **PCA Alternative Target Sensitivity (Eq. 3):**
  $$y_i^{\text{PCA}} = s_i - \ln\left(\max(T_{\text{exist}, i},\, 1.0)\right)$$
  - High agreement with primary target: Pearson $r = 0.8494$, Spearman $\rho = 0.8498$.
  - **No contrast survives the within-target Holm adjustment:** CatBoost D-B $\Delta\rho = +0.0305$ ($p_{\text{adj}} = 0.2340$); Random Forest D-B $\Delta\rho = +0.0240$ ($p_{\text{adj}} = 0.7754$); Ridge D-B $\Delta\rho = +0.0046$ ($p_{\text{adj}} = 1.0000$). This indicates target sensitivity; it does not establish absence of a gain (Table 3 in LaTeX).

---

## 4. Key Reviewer Controls & Diagnostics
- **Permuted Hook Negative Control (50 evaluations: 5 seeds $\times$ 10 perms):**
  - Ridge noise delta: $-0.0051 \pm 0.0047$.
  - Random Forest noise delta: $+0.0004 \pm 0.0038$ (nearly 100% of RF gain $+0.0378$ is genuine content signal).
  - CatBoost noise delta: $+0.0055 \pm 0.0064$ (aligned $+0.0466$, net content contrast $+0.0411$).
- **Age Predictability Audit (`AGE_PREDICTABILITY_AUDIT.csv`):**
  Predicting $\ln(T_{\text{exist}})$ yields $\rho = 0.0256$ (A), $0.1152$ (B), $0.1225$ (D) for Ridge; CatBoost Budget D $\rho = 0.1775$ ($R^2 < 0.03$, increment $+0.011$ over text). This diagnostic finds weak age predictability from the descriptors; it does not rule out other confounding.
- **Creator Overlap Optimism Diagnostic:**
  Video-random 5-fold CV yields CatBoost $\rho = 0.5963$ vs. creator-disjoint $\rho = 0.4108$ ($+0.1854$ absolute gap, $45.1\%$ relative optimism when creator overlap is permitted).

---

## 5. Build, Execution & Memory Integration
- **Build Master PDF:**
  ```cmd
  cmd.exe /c "paper_upgrade\build_and_sync_pdf.bat"
  ```
  Runs bundled Tectonic compiler in 2 deterministic passes, synchronizes to `paper_upgrade/TEAM_REVISION.pdf`.
- **GitNexus Index:** Initialized via `npx gitnexus analyze`, provides code graph and symbol references.
- **Serena Memory:** Activated on `RIVF` project (`session_id: ef1f7d68`), memory `benchmark_state` holds complete quantitative state.
- **CDP Bridge:** Port 9222 (`paper_upgrade/CDP_CONNECTION_STATUS.md`).

---

## 6. Latest Cross-Session Handoff (Reviewer Round 5; 2026-10-18)

This section supersedes older numbers/interpretations above wherever they conflict. The complete report is `paper_upgrade/artifacts/ROUND5_REVIEW_RESOLUTION.md`.

- **Current framing:** pooled cross-creator ranking association; the incremental within-creator signal remains unresolved. Do not describe the result as a demonstrated video-level causal/content effect.
- **Within-creator control:** CatBoost creator-centered pooled D--B Spearman delta `-0.001493`, creator-cluster bootstrap 95% CI `[-0.020159, +0.017320]` (2,000 resamples; 241 creators). This differs from averaging per-creator correlations. Among creators with >=10 held-out videos, descriptive mean rho is B `0.1017`, D `0.1062` (about 67 creators/seed).
- **Within-creator feature-row permutation:** permute complete descriptor rows among videos of the same creator separately inside train and test partitions. CatBoost pooled D--B `+0.0285` (5-seed SD `0.0090`, range `[+0.0178,+0.0426]`); aligned `+0.0466`; difference `+0.0181` (SD `0.0104`). Five seed summaries are descriptive, not 50 independent evaluations.
- **Coarse domain control:** with six topic indicators, CatBoost B+domain rho `0.4262` (SD `0.0414`), D+domain `0.4549` (SD `0.0339`), paired D--B `+0.0287` (SD `0.0125`, range `[+0.0068,+0.0377]`). Exploratory; not full creator/domain adjustment.
- **Same-K overlap diagnostic:** video-random KFold(5) CatBoost D rho `0.5963` (SD `0.0146`) vs creator-grouped GroupKFold(5) `0.4278` (SD `0.0508`); difference `+0.1684`, 39.4% relative to grouped mean. Call this a cross-protocol optimism diagnostic, not a causal leakage estimate.
- **Tail retrieval:** paired creator-cluster bootstrap D--B intervals for NDCG@Top-10% and P@Top-10% include zero for Ridge, Random Forest, and CatBoost; say “no evidence of improvement,” not “proven no improvement.” Exact intervals are in the Round 5 report.
- **Multiplicity/target sensitivity:** primary CatBoost D--B Holm-adjusted p across the 36-test sensitivity family is `0.0108`; Random Forest `0.1505`; PCA CatBoost `0.5654`; view-excluded CatBoost `0.4830`. Keep these distinct from within-target 12-test adjusted values in the manuscript.
- **Cohort robustness:** CatBoost D--B initial `+0.0435`, streaming `+0.0566`; reported intervals are t intervals over five paired seed differences, not creator-cluster intervals. Median age differs (`543.4 h` vs `990.4 h`).
- **Unfinished / author decisions:** no engagement-rate or log-views reruns, spline-Ridge, richer campaign/domain adjustment, or separate human validation of automated descriptors. Age-residualized target D--B contrasts have seed SD only, no creator-bootstrap CI/raw p. Authors must establish ethics/data-governance status and confirm double-blind requirements; do not invent these statements.
- **Build:** run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File paper_upgrade/build_and_sync_pdf.ps1` or `cmd.exe /c "paper_upgrade\\build_and_sync_pdf.bat"`; latest synced artifact is `paper_upgrade/TEAM_REVISION.pdf` (24 pages).
- **Persistence note:** GitNexus MCP repo `RIVF` is indexed at `D:\HocTap\NCKH_2026\RIVF` (2,697 nodes, 3,177 edges, 117 communities, 27 processes; indexed 2026-10-18). Read `gitnexus://repo/RIVF/context` first in a new session. Serena/basic-memory tools were not available in the 2026-10-18 Codex session; this file is the verified workspace handoff, not a claim that Serena was updated.

## 7. Round 6 continuation

Round 6 reviewer response and manuscript pass are complete. Read `paper_upgrade/artifacts/ROUND6_HANDOFF.md` for exact current status, creator-centered/refit and age-residual bootstrap results, top-tail audit, Round 6 PDF build, and author/venue questions that must not be guessed before submission.

## 8. Round 7 research and submission audit (2026-10-19)

Read `paper_upgrade/artifacts/ROUND7_RESEARCH_AND_ACCEPTANCE_AUDIT.md` before using the manuscript. It records a critical duration provenance issue (3,621 zero-coded durations; no positive duration below five seconds), target construct limitations, prior-paper applicability, split advice, validation still requiring author access to media, and ACIIDS 2027 page guidance. The current synced PDF has **25 pages**. A paired creator bootstrap comparing CatBoost D--B gains for log views and interactions/views is saved at `paper_upgrade/artifacts/ROUND7_BETWEEN_TARGET_GAIN_BOOTSTRAP.csv`; its gain-difference CI spans zero. Do not infer that the reach gain is statistically larger. The TeX source before table compaction is preserved at `paper_upgrade/artifacts/main_lncs_full_before_compaction_2026-10-19.tex`.

## 9. ACIIDS submission draft (2026-10-19)

The concise submission version is `paper_upgrade/aciids_lncs_draft/submission_lncs.tex` with upload copy `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`. The DASA-inspired writing revision is 14 pages and supersedes the earlier 12/13-page builds described in `paper_upgrade/artifacts/ACIIDS_SUBMISSION_HANDOFF.md`. It gives RQ1/RQ2 explicitly, defines A--D in a feature-set table, and aligns Results with those questions. `paper_upgrade/TEAM_REVISION.pdf` remains the 25-page research master. Human descriptor labeling is explicitly deferred and its absence disclosed as a limitation.

## 10. Round 8 source-panel and duration repair audit (2026-10-19)

Read `paper_upgrade/artifacts/ROUND8_SOURCE_PANEL_AND_REPAIR.md` before new analysis or manuscript edits. Public ViTIED source snapshots exist for all 7,046 selected videos. Of 3,621 selected zero-coded durations, 919 have a positive duration at another scrape. Repairing those 919 values in a post-hoc refit changes CatBoost D--B from `+0.0466` to `+0.0285`; paired creator-bootstrap change `-0.0181`, CI `[-0.0358,-0.0011]`. A later scrape-to-scrape view-growth outcome gives D--B `+0.0184`, CI `[+0.0037,+0.0335]`; the near-48-hour subset remains unresolved. These analyses are outside the 12/36-test families and do not establish a fixed post-publication horizon. Retained descriptor JSON reproduces stored features but does not validate accuracy. Human labels, exact LLM settings, and the meaning of remaining zero durations are unresolved. Academic reuse of the published ViTIED CSVs is documented; do not invent claims about the authors' own approval or unrestricted release of derived media/JSON.

## 11. Nested mixture implementation (2026-10-20)

Read `paper_upgrade/artifacts/ROUND13_NESTED_MIXTURE_IMPLEMENTATION.md` before
continuing the new method study. The full CPU suite is complete (23/23 jobs,
three 10,000-draw bootstrap analyses, ten duration/text sensitivities); inspect
`paper_upgrade/artifacts/mixture_method/EXECUTION_STATUS.json` and `RESULTS.md`.
The primary new-study condition is ViTIED/E5/missing-duration/D, with macro
within-creator pair concordance; TF-IDF is sensitivity and Tsinghua is a
different-outcome transfer check. Reused cohorts are not independent
confirmation. Human validation remains deferred. The primary selected-minus-
comparator contrast is exactly zero in all five seeds, so the new mixture did
not meet its acceptance criteria. The E5 D--B sensitivity becomes inconclusive
when both duration and its missingness flag are removed. Do not infer SOTA or
replace the frozen benchmark. The concise submission was corrected
and synced at 14 pages with 19 references; see the handoff for precise scope.

## 12. Round 14 submission review and matched text sensitivity (2026-10-20)

The completed review and visual pass is recorded in
`paper_upgrade/artifacts/ROUND14_SUBMISSION_REVIEW_PLAN.md`. The synced
`paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` is now 15 pages with 20
references. The full matched primary-target E5/duration experiment is in
`paper_upgrade/artifacts/primary_e5_duration/RESULTS.md`; it reproduces the
13,908 original CatBoost B/D predictions exactly before changing text or
duration handling. In the E5 raw-duration arm, D--B is `+0.0230` (95% CI
`[+0.0043,+0.0423]`); with duration and its missingness flag removed, it is
`+0.0075` (CI `[-0.0153,+0.0294]`). These are post-hoc sensitivities outside
the original Holm families. The selected nested mixture still has no
demonstrated gain. Do not merge its alternative-outcome scores into the
primary-target table or imply descriptor measurement validation.

## 13. Hook-free rewrite on the full public ViTIED (2026-10-22) — supersedes sections 2-4 and 6-12 wherever they conflict

**Owner decision:** the 14 AI-generated hook descriptors (Budgets C/D, `hook` column, `precomputed_hook_features.csv`, files in `data/`) are NOT used. Only the public ViTIED CSVs in `paper_upgrade/artifacts/vitied_public_source/` (`training_data.csv` + `streaming_data.csv` = 9,114 videos, 384 creators, no filtering by AI parse success). The previous hook-based manuscript and PDF are kept as `paper_upgrade/artifacts/submission_lncs_with_hook_before_standard.tex` and `ACIIDS_FINAL_with_hook_before_standard.pdf`.

- **Manuscript:** `paper_upgrade/aciids_lncs_draft/submission_lncs.tex` (copy of `submission_v2.tex`; inputs `numbers_v2.tex`, `tables_v2/`, `fig_v2_main.pdf`), built by `paper_upgrade/build_submission_pdf.ps1` into `ACIIDS_FINAL_FOR_SUBMISSION.pdf` (13 pages). Numbers/tables are generated, never typed: `benchmark_scripts/task_b73_make_manuscript_tables.py`; figure: `task_b74_make_figure.py`.
- **Experiments:** `benchmark_scripts/task_b72_standard_ab_v2.py` -> `paper_upgrade/artifacts/standard_ab_v2/` (specs: `artifacts/standard_ab/SPEC.md`, `SPEC_FOLLOWUP.md`, `SPEC_V2.md`). v1 (training file only, 7,409 videos) is in `artifacts/standard_ab/`. Independent verification by Codex: `artifacts/standard_ab_review/` and `artifacts/standard_ab_v2_review/` (REVIEW_V2.md, REVIEW_S7.md).
- **Findings (CatBoost, retrospective views-dominated rate, creator-disjoint):** pooled rho A 0.361, B 0.388, B_E5 0.426. Post-random vs creator-grouped 5-fold gap: A +0.009, B +0.196, B_E5 +0.083 (descriptive; text-row permutation within creator leaves the gap). Zero-coded duration is 51.6% of posts; the indicator alone gives rho 0.316; flag minus drop is 0.281/0.166/0.109 for A/B/E5. B-A CI includes 0; E5-B CI excludes 0 for the primary outcome; no evidence of within-creator or top-decile improvement.
- **Workflow used:** Claude coordinates, Gemini runs experiments, Codex only verifies (no edits). Agents talk through `paper_upgrade/tools/agent_bus.mjs` (CDP, messages in `artifacts/agent_bus/messages.jsonl`). Gemini's X3 used 3 permutation seeds (frozen spec said 5; coordinator-approved runtime deviation). A re-implementation of A/B reproduces split means within about 0.005 rho.
- **Open items for the owner:** author/affiliation/ORCID confirmation, ethics and data-governance declaration, EasyChair anonymity rules, plagiarism/similarity check, human read of the PDF, upload. E5 model revision is not recorded (hashes of text and embeddings are). No git commit was made.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **ACIIDS-2027-ViTIED-Audit** (8268 symbols, 12178 relationships, 300 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> Index stale? Run `node .gitnexus/run.cjs analyze` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? `npx gitnexus analyze` (npm 11 crash → `npm i -g gitnexus`; #1939).

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows. For regression review, compare against the default branch: `detect_changes({scope: "compare", base_ref: "feature/paper-upgrade"})`.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `query({search_query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `context({name: "symbolName"})`.
- For security review, `explain({target: "fileOrSymbol"})` lists taint findings (source→sink flows; needs `analyze --pdg`).

## Never Do

- NEVER edit a function, class, or method without first running `impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit changes without running `detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/ACIIDS-2027-ViTIED-Audit/context` | Codebase overview, check index freshness |
| `gitnexus://repo/ACIIDS-2027-ViTIED-Audit/clusters` | All functional areas |
| `gitnexus://repo/ACIIDS-2027-ViTIED-Audit/processes` | All execution flows |
| `gitnexus://repo/ACIIDS-2027-ViTIED-Audit/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
