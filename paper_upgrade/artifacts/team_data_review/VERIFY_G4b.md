---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g4b-1
title: VERIFY_G4b
type: note
---

# VERIFY G4 — FINAL PASS for the narrowed in-repository verification scope

**G4c final recheck supersedes the historical G4b FAIL below.** Only the requested final checks were rerun, using `verify_g4c_narrow.py`:

- Positive smoke against the **real bundle directory**, from an empty working directory with Python `-I -B`, exited 0; the working directory remained empty.
- An isolated wrong canonical v3 macro returned False while the real manuscript and mirror remained untouched.
- A `__pycache__`-present fixture returned False **without deletion**; the directory and sentinel file/hash were preserved. The real bundle now contains no __pycache__ directory.
- All **66 manifest entries** match SHA-256 and byte size. The changed smoke script and exclusions document were additionally hashed directly (see VERIFY_G4c_summary.json). All guarded existing files remained unchanged during this recheck.
- The incorrect 0.9996 assertion is absent; the target description is now number-free and consistent with the verified manuscript's scope. Header scanning is fail-closed by source inspection.

Evidence: VERIFY_G4c_positive_smoke.txt, VERIFY_G4c_canonical_negative.txt, VERIFY_G4c_cache_negative.txt, VERIFY_G4c_manifest_checks.csv and VERIFY_G4c_summary.json. **No remaining required edits for this gate.**

This PASS certifies the tested in-repository saved-prediction/canonical-macro verification and indexed artifact integrity. It does **not** certify standalone/full-training reproduction, a fresh dependency installation, original E5 revision recovery, cross-platform deterministic PDF rebuilding, licensing or ethics approval. Those untested matters remain UNVERIFIED. G3, V3 and the narrowed G4 now PASS; owner submission decisions/checklist items remain separate. No submission or git commit was performed or authorized.

## Historical G4b review (remaining defects now resolved)

Final repair-round verdict. The canonical-macro defect is fixed, all listed hashes match, and the narrowed documentation is much improved. Two concrete issues remain: the checker deletes existing files and the bundle still contains a bytecode cache; the limitations document introduces an incorrect correlation. Per the coordinator's fallback, a narrowly scoped saved-prediction verification note is supported. Full training/PDF reconstruction in a fresh environment remains UNVERIFIED.

## Checks that pass

- **Canonical inputs:** smoke resolves the actual draft numbers_v2.tex and tables_v3/numbers_v3.tex, logs their full paths and SHA-256 digests, and checks the artifact mirror for disagreement. It no longer prefers the mirror.
- **Positive smoke:** ran current numerical smoke from an empty working directory, with the recursive inventory directed to a byte-for-byte copy of the four bundle deliverables under team_data_review. It exited 0. This isolation avoided the deletion described below. All ten headline comparisons pass; no model fitting or E5 extraction was performed.
- **Independent negatives:** wrong canonical v3 macro with the correct mirror fails both through the explicit override facility and automatic canonical-path resolution. Changed predictions and in-memory wrong macro also fail. These tests did not alter the real manuscript or predictions.
- **Manifest:** all **66** entries exist within the workspace and match SHA-256 and byte size. e4_contrasts.csv, llncs.cls and references.bib are now present. Stale model_comparison.csv remains excluded. PDF hash is the reviewed `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329`; its page-count description is now 15.
- **Inventory/header scope:** the isolated four-file copy contains no media, weights or .npy cache; all indexed CSV headers pass the hook/hook_* exclusion. This is an inventory/header check, not a comprehensive secret-content or licensing audit.
- **README:** now states in-repository manifest/checks rather than standalone archive; portable claims are restricted to saved-prediction/audit/table verification; d1_d2 is the valid stage argument; local_files_only behavior is disclosed; 15-page PDF and no cross-platform byte-identity guarantee are stated. b80 is internal and b82/G1 historical rather than active required steps. The manifest labels their retained entries accordingly. Full refits still need omitted local E5/model dependencies; those are not established portable by this smoke.
- **Scientific/legal wording:** unknown duration cause, descriptive cross-protocol difference, non-equilibrium target and owner-reserved rights/ethics decisions are substantially corrected. Unique-post counts are distinguished from snapshot rows. Primary tail/within findings are scoped with the isolated first-snapshot exception.

Evidence: verify_g4b_final.py, VERIFY_G4b_manifest_checks.csv, VERIFY_G4b_tests.csv, VERIFY_G4b_guard_hashes.csv and the isolated G4b_bundle_fixture/G4b_draft_fixture. Clean-CWD command output separately confirms resolved canonical paths/hashes and successful headline recomputation.

## Remaining required corrections / reason for FAIL

**1. Quarantine verification mutates the directory it is checking.** `check_quarantine()` calls shutil.rmtree on every discovered __pycache__ before checking inventory. The actual bundle currently contains:

`__pycache__/smoke_test.cpython-310.pyc`

Thus an unmodified default invocation would delete an existing directory/file and then report zero prohibited cache files. That is cleanup, not read-only verification, and does not meet the requested no-existing-file-modified check. I did not execute that deletion: the actual-directory test used a deletion guard, which intercepted the attempted call and raised READ_ONLY_GUARD. None of the original files was removed.

Minimal remedy: replace automatic deletion with an explicit failing inventory result. Packaging may omit/remove build caches in a separately authorized assembly step; the checker must only report them. Do not claim a clean original inventory based on a cleaned copy. This issue does not invalidate the numerical recomputations.

**2. Incorrect new correlation in EXCLUSIONS_AND_LIMITATIONS.md.** It says the primary outcome has rho=0.9996 with raw uncapped views/hour. The verified manuscript's rhoViewsHour macro is **0.9988** for that descriptive comparison; the old hook-era 0.9996 statistic concerned another comparison and cannot be transplanted.

Use a number-free correction to avoid introducing another unsupported statistic:

> The primary outcome is a views-dominated weighted-count/age proxy observed at unequal post ages. It does not measure audience retention, a fixed forecast horizon, or platform equilibrium.

If a numerical correlation is retained, derive it from the same descriptive construction as the actual manuscript rather than hard-code it. This affects ancillary bundle prose, not the passed V3 PDF.

## Limits and final disposition

The source checks CSV headers only for files it can read and silently skips parsing exceptions; fail-closed handling is recommended for future inputs. No such exception was observed for the current indexed files. No full training run, fresh dependency installation, independent E5 revision recovery or compilation under a fresh TeX cache is certified. Runtime estimates and portable refit claims remain UNVERIFIED beyond the tested scope.

All guarded historical v2 files, original bundle files and v3 source/PDF remained unchanged during this review. git diff reports no tracked changes under the historical manuscript/v2/helper paths. Historical run_log_v2 SHA-256 remains `d1553ee715dabe04457b66544d34d8204d1fa70c2af28d66f9633486a1e66084`.

**Supported final claim:** saved held-out predictions locally reproduce the checked headline manuscript macros and the tested adjusted interval, and independent wrong-value probes fail. **Unsupported final claim:** a clean, immutable, complete standalone reproduction package has been delivered/tested.

G3/V3 PASS are unchanged. No additional model experiment is warranted. Follow the coordinator's proposed scope reduction to a saved-prediction verification note, with honest inventory/rights limitations; do not treat this G4b FAIL as a numerical failure of the paper. Submission still requires the owner confirmations in PRESUBMISSION_CHECKLIST.md.
