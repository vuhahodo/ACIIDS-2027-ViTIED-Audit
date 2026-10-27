---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g4
title: VERIFY_G4
type: note
---

# VERIFY G4 — FAIL; current in-repository numerical smoke PASS

G4's default smoke succeeds on current data, and every listed manifest hash is correct. The release/reproduction gate does not pass because the smoke can ignore the manuscript's real v3 macro file, the documented recipe has an invalid command and unavailable dependencies, and accompanying prose contradicts verified scientific limitations. No further model experiment is needed.

## Executed checks and evidence

`verify_g4_bundle.py` ran the smoke from a newly created empty working directory under team_data_review, using the existing repository as its data/source tree. The directory remained empty afterward; positive execution exited 0. This is a clean-CWD, existing-environment check, **not** a fresh-environment installation or standalone-package reproduction.

- Parsed TeX macros and independently recomputed CatBoost means, original primary pooled contrasts, appearance count, E5−B Bonferroni interval and LightGBM means match. No copied numerical target constants are used for these positive comparisons; fixed seeds/formatting are legitimate protocol constants.
- Built-in tampered rhocbA=0.999 and changed-prediction tests correctly return False. Negative tests are genuinely sensitive to those particular errors.
- **Independent negative test fails the requirement:** in an isolated fixture, the canonical manuscript v3 macro vOrigPoolDeltaCBBA was changed from +0.030 to +0.999 while the artifact mirror remained correct. The smoke returned True. Original files were untouched. It preferentially reads `artifacts/media_matched/tables_v3/numbers_v3.tex`, whereas submission_v3.tex inputs `aciids_lncs_draft/tables_v3/numbers_v3.tex`.
- All **63** manifest entries exist, stay within the workspace, and match both SHA-256 and byte size. No mismatch or duplicate-current-path substitution was found. Stale boosting_sensitivity/model_comparison.csv is excluded; the explicit performance/contrast tables are included.
- Manifest binds the reviewed PDF to SHA-256 `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329`, 147,464 bytes. Its descriptive “13-page” label is wrong: the PDF has 15 pages.
- All indexed CSV headers were checked: none contains `hook` or `hook_*`. The actual bundle directory contains README, exclusions, manifest, smoke script and a pre-existing Python bytecode cache; no media, .npy cache, model weight or credential file was found. The manifest indexes files elsewhere in the repository; those files are not physically copied into a standalone bundle.

Evidence: VERIFY_G4_manifest_checks.csv, VERIFY_G4_clean_smoke.txt, VERIFY_G4_negative_tests.csv, VERIFY_G4_guard_hashes.csv and the isolated G4_macro_fixture. All guarded historical v2 files and existing bundle files remained unchanged throughout the smoke/negative tests.

## Required repairs

### 1. Bind smoke to actual manuscript inputs

Read the canonical macro files used by submission_v3.tex; preferably follow its explicit input dependencies. Do not prefer an artifact mirror. If a mirror is retained, check it against the canonical file and fail on disagreement. Add a meaningful negative test that changes the canonical v3 macro in an isolated fixture while leaving its mirror correct. The positive case must still pass. Log the resolved macro paths/hashes.

The present quarantine function scans only top-level files for five selected strings. It is not a test for all prohibited CSV columns, recursively included media, model caches or actual credential material. Implement an inventory/header-based recursive check over the intended release scope, excluding prose references from data-column tests. Do not describe string matching as a comprehensive credential scan. Exclude __pycache__ from the distributed artifact.

### 2. Correct the reproduction recipe and scope

- README Step 1's `task_b72_standard_ab_v2.py --stage d1` is invalid. I executed that argument: argparse rejects it. The accepted option is `--stage d1_d2`. That runner invokes more setup than a simple metadata-only load; inspect/document actual behavior and required E5 artifacts.
- Missing dependencies prevent the claimed complete table/PDF reproduction from the manifest alone. `standard_ab_v2/e4_contrasts.csv` is read by task_b73 and supports manuscript numbers but is absent from MANIFEST. llncs.cls is present locally but unlisted, along with other compilation/runtime dependencies. Include them where distribution is permitted, or give an explicit dependency acquisition step and checksums. Never silently skip required missing files while calling the manifest complete.
- E5 model files and embedding caches are excluded. b72 and b84 require the local cache/model paths; b72's model loading uses local_files_only=True. Documentation's automatic-download language does not describe that implementation. Specify an authorized acquisition/cache-population procedure, the required latest/first-snapshot caches and verification hashes, or limit the portable claim to saved-prediction verification/table regeneration. Exact historical E5 revision remains UNVERIFIED.
- The documented bundle is an **in-repository manifest plus checks**, not a standalone archive containing its indexed scripts/data. State that clearly or assemble a portable tree. Current README overclaims reproduction of every analysis without listing the missing artifacts. No fresh-environment or full-training reproduction was performed here.
- Correct expected PDF pages to 15. Do not promise byte-identical PDF output across unverified environments/compiler caches. Supply the compiler/template/cache prerequisites and a command tested in an isolated copy if claiming build reproducibility.
- Remove task_b82/G1 and its failed ledger/issue report from the required verification recipe and active evidence inventory, or label them explicitly failed, superseded historical work. They still contain wrong “verified” values (see VERIFY_G1b); G1 was closed and replaced by direct V3 verification. The internal supplied-transcript task_b80 is unnecessary for hook-free v3 reproduction and should not be presented as a prerequisite.

Current installed versions independently match README's core environment: Python 3.10.11, CatBoost 1.2.10, LightGBM 4.6.0, sklearn 1.7.2, scipy 1.15.3, numpy 2.2.6, pandas 2.3.3, torch 2.11.0 and transformers 5.8.1. This verifies the current environment only, not deterministic reproduction on Linux/macOS or a fresh installation of the large pip-freeze list. Timings are estimates, not verified full-run promises; prior recorded v2 execution was longer than the recipe's asserted 30–45 minutes.

### 3. Remove unsupported claims from exclusions/limitations

These documents must follow the same scientific and governance discipline as the passed manuscript:

- Replace “duration zero-coding is a platform scraping artifact ... models exploit platform availability rather than genuine quality” with: **“The recorded zero-coded state is observed at scrape time; its underlying cause and publication-time availability remain UNVERIFIED.”**
- Replace “inflated”/causal optimism wording with **“descriptive cross-protocol difference; held-out sets differ.”** Spearman rho does not quantify explained ranking variance.
- Remove “platform equilibrium measure”; no equilibrium was tested. Describe y1 as **a views-dominated weighted-count/age proxy**, not an engagement rate that is then divided by age again.
- Scope no-tail-improvement language to the primary/latest specification, noting the disclosed isolated first-snapshot interval excluding zero; do not assert every sensitivity interval spans zero.
- Do not assert raw-media ownership by particular entities, unrestricted public-artifact rights, or that “no credentials exist” generally. State which assets are omitted and that redistribution/ethics/release decisions remain with the owner. The explicit pending-owner release-terms statement is good but does not negate unsupported legal assertions elsewhere.
- Describe 7,409 and 1,705 as **unique posts**, not raw CSV row counts: the public files contain repeated snapshots.

## Preservation and gate

The smoke and independent fixture tests changed no original inputs, outputs, macros or PDF. Historical/bundle hash evidence is saved; the argument-validation probe exits before benchmark logging/fitting. G3 and V3 PASS remain intact. G4 is **FAIL pending these smoke/documentation/manifest repairs**, not a reason to change validated model results. After repair, rerun clean-CWD positive and canonical-macro negative tests, rehash the final artifact inventory, and update the release claims to the exact tested scope. Owner submission decisions remain separate.