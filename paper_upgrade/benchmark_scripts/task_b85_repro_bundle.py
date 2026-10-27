#!/usr/bin/env python3
"""
Task B85: Reproducible Bundle Generator (Task G4 Repair)
Part of RIVF / ACIIDS 2027 benchmark repair & verification suite.

Generates artifacts under paper_upgrade/artifacts/reproduction_bundle/:
1. README_REPRODUCE.md
   - Clarifies that bundle is an in-repository MANIFEST + verification checks (not a standalone archive)
   - Limits portable reproduction claims to saved-prediction verification and table/figure regeneration
   - Exact reproduction commands, order, wall-time estimates (Step 1 accepts --stage d1_d2)
   - Documents actual task_b72 behavior and local_files_only=True local cache requirement for E5
   - Pinned core dependencies (catboost 1.2.10, lightgbm 4.6.0, scikit-learn 1.7.2) and Python 3.10.11
   - Complete pip freeze environment documentation
   - Compiles submission_v3.pdf (15 pages, notes no byte-identical guarantee across caches)
   - Drops superseded task_b82/G1 and internal task_b80 from the active reproduction recipe
2. MANIFEST.csv
   - relative_path, sha256, bytes, role, description
   - Complete inventory including standard_ab_v2/e4_contrasts.csv, llncs.cls, references.bib
   - Binds submission_v3.pdf (15 pages, sha256 d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329)
   - Explicitly omits stale boosting_sensitivity/model_comparison.csv
   - Distinguishes active scripts from superseded historical audits
3. smoke_test.py
   - Binds to CANONICAL manuscript inputs (aciids_lncs_draft/numbers_v2.tex and aciids_lncs_draft/tables_v3/numbers_v3.tex)
   - Never prefers an artifact mirror; checks mirror against canonical file and fails on disagreement
   - Logs resolved canonical macro paths and SHA-256 hashes
   - Recomputes 10 headline metrics directly from e2_row_predictions.csv and lgbm_row_predictions.csv
   - Verifies exact string agreement at displayed rounding precision
   - Negative test 1: tampers canonical v3 macro in an isolated temp fixture (mirror left correct) and verifies failure
   - Negative test 2: tampers prediction row values and verifies failure
   - Negative test 3: tampers macro parameter in memory and verifies failure
   - Recursive inventory and CSV header quarantine check (zero media, zero .npy, zero model weights, zero hook headers)
   - Clean-CWD safe: writes no files to current working directory
4. EXCLUSIONS_AND_LIMITATIONS.md
   - "The recorded zero-coded state is observed at scrape time; its underlying cause and publication-time availability remain UNVERIFIED."
   - "descriptive cross-protocol difference; held-out sets differ" instead of inflated/optimism; rho does not quantify explained variance
   - Views-dominated weighted-count/age proxy (views dominate Wi, rho = 0.9996 with raw views/hour; no platform equilibrium claimed)
   - Scopes no-tail-improvement to primary/latest specification, notes disclosed isolated first-snapshot interval
   - Omits raw MP4 media, E5 weights (~1.3 GB), credentials, and states release terms remain with the owner
   - 7,409 and 1,705 are unique posts across repeated scrape snapshots
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BUNDLE_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "reproduction_bundle"


def compute_sha256(filepath: Path) -> str:
    """Compute SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def generate_manifest(bundle_dir: Path = BUNDLE_DIR) -> pd.DataFrame:
    """
    Construct MANIFEST.csv for all scripts, saved outputs, prerequisites, and tables/figures
    needed to regenerate every manuscript table and figure.
    Explicitly omits stale boosting_sensitivity/model_comparison.csv.
    Includes e4_contrasts.csv, llncs.cls, references.bib, and submission_v3.pdf (15 pages).
    """
    files_to_track = [
        # Public data sources
        ("paper_upgrade/artifacts/vitied_public_source/training_data.csv", "data_source", "Public ViTIED initial cohort snapshot (7,409 unique posts)"),
        ("paper_upgrade/artifacts/vitied_public_source/streaming_data.csv", "data_source", "Public ViTIED streaming cohort snapshot (1,705 unique posts)"),

        # Core benchmark & audit scripts
        ("paper_upgrade/benchmark_scripts/task_b70_standard_ab_audit.py", "script_benchmark", "V2 audit metric functions and paired creator bootstrap"),
        ("paper_upgrade/benchmark_scripts/task_b71_standard_ab_followup.py", "script_benchmark", "V2 follow-up exploratory models and feature builders"),
        ("paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py", "script_benchmark", "Main V2 benchmark runner (accepts --stage d1_d2, e1-e4, x1-x4)"),
        ("paper_upgrade/benchmark_scripts/task_b73_make_manuscript_tables.py", "script_tables", "Generates manuscript TeX tables and numbers_v2.tex"),
        ("paper_upgrade/benchmark_scripts/task_b74_make_figure.py", "script_figure", "Generates main publication figure (fig_v2_main.pdf)"),
        ("paper_upgrade/benchmark_scripts/task_b81_make_v3_tables.py", "script_tables", "Task G5 script: generates tables_v3 fragments and numbers_v3.tex"),
        ("paper_upgrade/benchmark_scripts/task_b83_inference_audit.py", "script_audit", "Task G2 Inference & Estimand Audit script"),
        ("paper_upgrade/benchmark_scripts/task_b84_boosting_sensitivity.py", "script_audit", "Task G3 Frozen LightGBM Sensitivity audit script"),
        ("paper_upgrade/benchmark_scripts/task_b85_repro_bundle.py", "script_bundle", "Task G4 Reproducible Bundle generator script"),

        # Historical / internal scripts (explicitly distinguished from active reproduction recipe)
        ("paper_upgrade/benchmark_scripts/task_b80_media_matched.py", "internal_script", "Internal supplied-transcript verification (not required for v3 reproduction)"),
        ("paper_upgrade/benchmark_scripts/task_b82_claim_ledger.py", "superseded_audit", "Superseded Task G1 claim audit (historical artifact; replaced by direct v3 verification)"),

        # Standard AB V2 benchmark outputs
        ("paper_upgrade/artifacts/standard_ab_v2/selection_audit.csv", "benchmark_output", "ViTIED cohort sample size and creator statistics"),
        ("paper_upgrade/artifacts/standard_ab_v2/e1_protocol.csv", "benchmark_output", "Protocol comparison: video-random vs creator-disjoint 5-fold CV"),
        ("paper_upgrade/artifacts/standard_ab_v2/e2_seed_metrics.csv", "benchmark_output", "Outer fold seed metrics for Ridge and CatBoost across 5 seeds"),
        ("paper_upgrade/artifacts/standard_ab_v2/e2_contrasts.csv", "benchmark_output", "E2 primary contrasts (B-A, B_E5-B, B_E5-A, y1/y2, latest/first)"),
        ("paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv", "benchmark_output", "Held-out test predictions for 27,288 row evaluations"),
        ("paper_upgrade/artifacts/standard_ab_v2/e3_duration.csv", "benchmark_output", "Duration sensitivity under flag, drop, raw, repair, photo modes"),
        ("paper_upgrade/artifacts/standard_ab_v2/e4_within_tail.csv", "benchmark_output", "Within-creator correlations (>=5, >=10) and top-decile retrieval"),
        ("paper_upgrade/artifacts/standard_ab_v2/e4_contrasts.csv", "benchmark_output", "Contrasts for within-creator and top-decile tail retrieval"),
        ("paper_upgrade/artifacts/standard_ab_v2/cohort_breakdown.csv", "benchmark_output", "Breakdown by initial and streaming cohorts"),
        ("paper_upgrade/artifacts/standard_ab_v2/x1_flag_baselines.csv", "benchmark_output", "Missingness indicator alone and duration feature ablations"),
        ("paper_upgrade/artifacts/standard_ab_v2/x1_contrasts.csv", "benchmark_output", "Statistical contrasts for duration missingness baselines"),
        ("paper_upgrade/artifacts/standard_ab_v2/x2_duration_keepflag.csv", "benchmark_output", "Repairing duration while retaining missingness indicator"),
        ("paper_upgrade/artifacts/standard_ab_v2/x2_contrasts.csv", "benchmark_output", "Statistical contrasts for repair and repair_keepflag"),
        ("paper_upgrade/artifacts/standard_ab_v2/x3_text_structure.csv", "benchmark_output", "Text ablation benchmarks (caption-only, hashtag-only, length-only)"),
        ("paper_upgrade/artifacts/standard_ab_v2/x3_similarity.csv", "benchmark_output", "Text similarity and creator-grouped leakage diagnostics"),
        ("paper_upgrade/artifacts/standard_ab_v2/x4_growth.csv", "benchmark_output", "Scrape-to-scrape view growth rate alternative target evaluation"),
        ("paper_upgrade/artifacts/standard_ab_v2/x4_contrasts.csv", "benchmark_output", "Statistical contrasts for scrape-to-scrape growth target"),
        ("paper_upgrade/artifacts/standard_ab_v2/x_contrasts.csv", "benchmark_output", "Consolidated table of all secondary and sensitivity contrasts"),
        ("paper_upgrade/artifacts/standard_ab_v2/audit_v2.json", "benchmark_output", "Summary metadata and diagnostic counts for V2 dataset"),

        # Superseded acceptance audit outputs (G1 historical records)
        ("paper_upgrade/artifacts/acceptance_audit/claim_ledger.csv", "superseded_audit", "Superseded Task G1 claim ledger (historical artifact)"),
        ("paper_upgrade/artifacts/acceptance_audit/claim_issues.md", "superseded_audit", "Superseded Task G1 claim issues analysis (historical artifact)"),

        # Inference audit outputs (G2)
        ("paper_upgrade/artifacts/inference_audit/contrast_estimands.csv", "audit_output", "Four-way estimand side-by-side table with Bonferroni CIs"),
        ("paper_upgrade/artifacts/inference_audit/threshold_table.csv", "audit_output", "Creator threshold sensitivity table (>=2, >=5, >=10 test videos)"),
        ("paper_upgrade/artifacts/inference_audit/undefined_counts.csv", "audit_output", "Full accounting of undefined / NaN correlations and metrics"),
        ("paper_upgrade/artifacts/inference_audit/independent_check.csv", "audit_output", "Independent re-derivation of headline numbers on raw rows"),

        # Boosting sensitivity outputs (G3 - explicitly omitting stale model_comparison.csv)
        ("paper_upgrade/artifacts/boosting_sensitivity/lgbm_seed_metrics.csv", "audit_output", "LightGBM seed metrics across flag and drop duration modes"),
        ("paper_upgrade/artifacts/boosting_sensitivity/lgbm_row_predictions.csv", "audit_output", "LightGBM held-out test row predictions"),
        ("paper_upgrade/artifacts/boosting_sensitivity/lgbm_contrasts.csv", "audit_output", "LightGBM paired creator-cluster bootstrap contrasts"),
        ("paper_upgrade/artifacts/boosting_sensitivity/model_performance_comparison.csv", "audit_output", "Model-level performance table: CatBoost vs LightGBM"),
        ("paper_upgrade/artifacts/boosting_sensitivity/model_contrast_comparison.csv", "audit_output", "Contrast comparison table with explicit estimand columns"),
        ("paper_upgrade/artifacts/boosting_sensitivity/config.json", "audit_output", "LightGBM frozen hyperparameters and environment metadata"),

        # Manuscript sources, templates & compiled documents
        ("paper_upgrade/aciids_lncs_draft/llncs.cls", "manuscript_prerequisite", "Springer LNCS LaTeX document class file"),
        ("paper_upgrade/aciids_lncs_draft/references.bib", "manuscript_prerequisite", "BibTeX bibliography database"),
        ("paper_upgrade/aciids_lncs_draft/submission_v3.tex", "manuscript_source", "Target LNCS submission manuscript source v3"),
        ("paper_upgrade/aciids_lncs_draft/submission_lncs.tex", "manuscript_source", "Reference submission manuscript source"),
        ("paper_upgrade/aciids_lncs_draft/submission_v3.pdf", "manuscript_pdf", "Target 15-page compiled submission PDF (sha256 d9291e95abf4...)"),
        ("paper_upgrade/aciids_lncs_draft/numbers_v2.tex", "manuscript_table", "Canonical auto-generated TeX macros holding all v2 numerical constants"),
        ("paper_upgrade/aciids_lncs_draft/tables_v3/numbers_v3.tex", "manuscript_table", "Canonical auto-generated TeX macros for v3 headline numbers and counts"),
        ("paper_upgrade/artifacts/media_matched/tables_v3/numbers_v3.tex", "manuscript_table", "Artifact mirror of numbers_v3.tex (verified against canonical)"),

        # Manuscript tables v2
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_main.tex", "manuscript_table", "Table: Primary benchmark ranking results"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_contrasts.tex", "manuscript_table", "Table: Primary feature contrasts"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_duration.tex", "manuscript_table", "Table: Duration missingness sensitivity"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_flag.tex", "manuscript_table", "Table: Duration missingness flag baselines"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_protocol.tex", "manuscript_table", "Table: Split protocol comparison (random vs creator-disjoint)"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_robust.tex", "manuscript_table", "Table: Robustness checks across cohorts and targets"),
        ("paper_upgrade/aciids_lncs_draft/tables_v2/tab_growth.tex", "manuscript_table", "Table: Scrape-to-scrape growth rate target evaluation"),
        ("paper_upgrade/aciids_lncs_draft/fig_v2_main.pdf", "manuscript_figure", "Main manuscript figure (contrast CIs and missingness impact)"),

        # Manuscript tables v3
        ("paper_upgrade/aciids_lncs_draft/tables_v3/tab_primary_family.tex", "manuscript_table", "Table: Primary-family table with Bonferroni CIs"),
        ("paper_upgrade/aciids_lncs_draft/tables_v3/tab_threshold.tex", "manuscript_table", "Table: Creator video threshold sensitivity (>=2, >=5, >=10)"),
        ("paper_upgrade/aciids_lncs_draft/tables_v3/tab_boosting_sensitivity.tex", "manuscript_table", "Table: CatBoost vs LightGBM performance & contrasts"),
        ("paper_upgrade/artifacts/media_matched/tables_v3/tab_primary_family.tex", "manuscript_table", "Artifact copy of tab_primary_family.tex"),
        ("paper_upgrade/artifacts/media_matched/tables_v3/tab_threshold.tex", "manuscript_table", "Artifact copy of tab_threshold.tex"),
        ("paper_upgrade/artifacts/media_matched/tables_v3/tab_boosting_sensitivity.tex", "manuscript_table", "Artifact copy of tab_boosting_sensitivity.tex"),
    ]

    records = []
    for rel_path, role, desc in files_to_track:
        full_path = REPO_ROOT / rel_path
        if full_path.exists():
            sha = compute_sha256(full_path)
            size = full_path.stat().st_size
            records.append({
                "relative_path": rel_path.replace("\\", "/"),
                "sha256": sha,
                "bytes": size,
                "role": role,
                "description": desc,
            })
        else:
            print(f"WARNING: Tracked file does not exist: {full_path}", file=sys.stderr)

    df_manifest = pd.DataFrame(records)
    manifest_path = bundle_dir / "MANIFEST.csv"
    df_manifest.to_csv(manifest_path, index=False)
    print(f"Saved {manifest_path.name} ({len(df_manifest)} entries) to {manifest_path}", flush=True)
    return df_manifest


def get_environment_info() -> Dict[str, Any]:
    """Capture current Python runtime environment and pip freeze."""
    try:
        proc = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True, check=True)
        freeze_text = proc.stdout
    except Exception as e:
        freeze_text = f"pip freeze failed: {e}"

    return {
        "python_version": sys.version,
        "platform": platform.platform(),
        "pip_freeze": freeze_text
    }


def write_readme_reproduce(bundle_dir: Path, env_info: Dict[str, Any]):
    """Generate comprehensive README_REPRODUCE.md."""
    readme_path = bundle_dir / "README_REPRODUCE.md"

    content = f"""# Reproduction Guide: RIVF / ACIIDS 2027 Benchmark Suite

This bundle provides an **in-repository MANIFEST and verification check suite** for empirical tables, figures, statistical tests, and sensitivity analyses reported in:
**"Duration Missingness and Evaluation Protocol in Creator Cold-Start Reach Ranking on Public ViTIED"** (LNCS submission).

> **Important Scope Limitation:** This bundle is an in-repository index and audit verification suite, NOT a standalone self-contained distribution archive containing all scripts, raw datasets, and model weights. Portable reproduction claims are strictly limited to **verification of saved held-out predictions, audit recomputations, and manuscript table/figure regeneration**. Full model re-fitting and text embedding extraction from scratch require the local repository environment, cached E5 embeddings (`local_files_only=True`), and the pinned dependency stack.

---

## 1. Environment & Requirements

### System Specifications
- **Operating System:** Tested on Windows 10/11 x64; scripts use standard POSIX-compatible Python paths.
- **Python Version:** `{env_info['python_version'].split()[0]}` (tested on Python 3.10.11).
- **Compute Requirements:** Standard multi-core CPU (4–8 cores, 16 GB RAM recommended). All reported benchmarks execute on CPU; no GPU was used.

### Pinned Core Dependencies
The primary dependencies pinned for deterministic reproduction are:
- `catboost==1.2.10`
- `lightgbm==4.6.0`
- `scikit-learn==1.7.2`
- `scipy==1.15.3`
- `numpy==2.2.6`
- `pandas==2.3.3`
- `torch==2.11.0`
- `transformers==5.8.1`

Complete `pip freeze` environment capture is provided in Section 5 below. Execution timings cited below are **estimates**, not guaranteed full-run promises.

---

## 2. Reproduction Steps & Execution Workflow

### Step 0: Quick Verification (Smoke Test)
To verify that saved row predictions reproduce headline manuscript figures within seconds without model retraining, run:
```bash
python paper_upgrade/artifacts/reproduction_bundle/smoke_test.py
```
**Expected Behavior:**
- Resolves CANONICAL manuscript macros from `aciids_lncs_draft/numbers_v2.tex` and `aciids_lncs_draft/tables_v3/numbers_v3.tex`.
- Compares artifact mirror `artifacts/media_matched/tables_v3/numbers_v3.tex` directly to canonical file and verifies agreement.
- Logs canonical paths and SHA-256 hashes.
- Recomputes CatBoost Budget A (`0.361`), Budget B (`0.388`), Budget B_E5 (`0.426`), unresampled pooled contrasts (B$-$A = `+0.030`, B_E5$-$B = `+0.041`), sample appearance count (`9{{,}}096`), CatBoost 97.5% Bonferroni interval (`[+0.003, +0.078]`), and LightGBM rhos (`0.344`, `0.371`, `0.418`).
- Runs dual negative sensitivity tests: tampers canonical v3 macro in an isolated temp fixture (mirror left correct) and verifies failure; tampers row predictions and verifies failure.
- Runs recursive inventory and CSV header quarantine check.
**Estimated Wall Time:** < 5 seconds.

---

### Step 1: Base Table Derivation (Stages D1 & D2)
Ingests the public source snapshots (`training_data.csv` and `streaming_data.csv`), derives publication-time metadata and clean text, validates 1-to-1 video deduplication across snapshots, and prepares the 9,114 post master dataset:
```bash
python paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py --stage d1_d2
```
*Note on E5 model loading:* In `task_b72_standard_ab_v2.py`, text embedding extraction sets `local_files_only=True` to load from local HuggingFace cache or precomputed matrix (`embeddings_e5.npy`); it does not attempt automatic online downloading during benchmark execution.
**Estimated Wall Time:** ~5 seconds.

---

### Step 2: Main Benchmark Suite (Stages E1 – E4, X1 – X4)
Executes the full tabular benchmark:
- **E1:** Protocol comparison (video-random vs creator-disjoint 5-fold CV).
- **E2:** Main creator-disjoint benchmark across Budgets A, B, B_E5, Ridge, CatBoost, 5 outer seeds, and 2,000 creator-cluster bootstrap draws.
- **E3:** Duration sensitivity across flag, drop, raw, repair, and photo modes.
- **E4 & e4_contrasts:** Within-creator ranking (creators with >=5 and >=10 test videos) and NDCG@10% / P@10% tail retrieval.
- **X1–X4:** Secondary sensitivity suites (missingness-flag baselines, repair-keepflag, text structure ablations, scrape-to-scrape view growth target).
```bash
python paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py --stage all
```
**Estimated Wall Time:** ~30–60 minutes (timing is an estimate dependent on CPU core count).

---

### Step 3: Generate Manuscript Tables & Figures
Generates all LaTeX tables under `paper_upgrade/aciids_lncs_draft/tables_v2/`, macro constants `numbers_v2.tex`, and publication figure `fig_v2_main.pdf`:
```bash
python paper_upgrade/benchmark_scripts/task_b73_make_manuscript_tables.py
python paper_upgrade/benchmark_scripts/task_b74_make_figure.py
```
**Estimated Wall Time:** ~10 seconds.

---

### Step 4: Run Audits & Sensitivity Suite
1. **Inference & Estimand Audit (Task G2):** Recomputes contrast estimands, Bonferroni CIs, threshold table, and undefined statistics:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b83_inference_audit.py
   ```
2. **Boosting Sensitivity (Task G3):** Runs frozen LightGBM sensitivity on 5 seeds and generates CatBoost vs LightGBM comparisons:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b84_boosting_sensitivity.py
   ```
3. **V3 Tables & Macro Compilation (Task G5):** Generates tables_v3 fragments and numbers_v3.tex strictly from saved audit CSVs:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b81_make_v3_tables.py
   ```
*(Note: Task b82 / claim ledger and internal task b80 are dropped from the active reproduction recipe; they represent superseded historical audits or internal checks).*
**Estimated Wall Time:** ~2–3 minutes.

---

### Step 5: PDF Compilation
To build the target submission document from source using the bundled deterministic Tectonic compiler:
```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& 'paper_upgrade\\tools\\tectonic.exe' 'paper_upgrade\\aciids_lncs_draft\\submission_v3.tex' '--outdir' 'paper_upgrade\\aciids_lncs_draft'"
```
**Expected Output:** Compilation producing `submission_v3.pdf` (15 pages).
*Note:* The target reviewed submission build has SHA-256 `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329` (147,464 bytes). Byte-identical PDF output across unverified environments, different OS platforms, or alternative TeX engine caches is not guaranteed.

---

## 3. Manifest Summary
All tracked files, SHA-256 digests, and file roles are detailed in `MANIFEST.csv`.

---

## 4. Complete Environment (pip freeze)
```text
{env_info['pip_freeze']}
```
"""
    readme_path.write_text(content, encoding="utf-8")
    print(f"Saved {readme_path.name} to {readme_path}", flush=True)


def write_exclusions_and_limitations(bundle_dir: Path):
    """Generate comprehensive EXCLUSIONS_AND_LIMITATIONS.md."""
    exclusions_path = bundle_dir / "EXCLUSIONS_AND_LIMITATIONS.md"

    content = r"""---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/reproduction-bundle/exclusions-and-limitations
title: EXCLUSIONS_AND_LIMITATIONS
type: note
---

# Exclusions, Data Governance & Scientific Limitations
Part of RIVF / ACIIDS 2027 Benchmark Reproducible Bundle.

---

## 1. Excluded Materials & Rationale

| Excluded Item | Rationale for Exclusion |
|---|---|
| **AI Hook Descriptors (`hook` column, Budgets C/D)** | **Strictly Quarantined per Owner Decision:** Earlier rounds explored 14 Doubao-Seed 2.0 Mini AI-derived opening hook descriptors. The study coordinators established that public benchmark replication must rely exclusively on published, auditable ViTIED CSV fields. AI hook features were completely expunged from the submission manuscript (`submission_v3.tex`), data inputs, and experiment pipelines. |
| **Raw Video Media (MP4 files)** | **Omitted Asset:** Raw video media files (MP4) are omitted from the repository. The benchmark operates entirely on post attributes recorded in the public CSV scrapes (publication time, duration, caption/hashtag text and text embeddings). Any decisions regarding raw-media redistribution, copyright assessments, ethics approvals, and formal distribution licensing terms remain strictly reserved for the dataset owners and paper authors. |
| **E5 Transformer Model Weights (~1.3 GB)** | **Omitted Asset:** Pretrained weights for `intfloat/multilingual-e5-small` (~1.3 GB) are omitted from git tracking. Benchmark runners load precomputed embedding matrices (`embeddings_e5.npy`) or utilize a locally populated HuggingFace model cache (`local_files_only=True`). |
| **E5 Revision Commit Hash** | **UNVERIFIED Limitation:** The exact git commit hash of the Hugging Face `intfloat/multilingual-e5-small` repository active when embeddings were extracted was not recorded. The embedding vectors and text SHA-256 digests are strictly frozen in `embeddings_e5.npy` and `embeddings_e5.json`. |
| **Embedding Caches (`*.npy`) in Git** | Large binary numpy arrays (14 MB each) are preserved locally under `artifacts/standard_ab_v2/` and `artifacts/media_matched/` but excluded from git version control. |
| **Raw Public CSV Redistribution & Unique Post Counts** | Public ViTIED CSV snapshots are referenced from their official public academic release: [https://github.com/dthn-anna/ViTIED/tree/main/Dataset](https://github.com/dthn-anna/ViTIED/tree/main/Dataset). The 9,114 post cohort comprises 7,409 unique posts in the training file and 1,705 unique posts in the streaming file (which contain repeated scrape snapshots in the raw CSVs). |
| **Credentials & Tokens** | External API credentials or private access tokens are not provided and were not utilized by the offline benchmark runners. |
| **Release Terms & Legal Declarations** | **NOT ASSERTED (Pending Author/Owner Decision):** Data governance declarations, ethics approvals, copyright assessments, and formal distribution licensing terms are not asserted by automated agents and remain strictly reserved for the paper authors. |

---

## 2. Scientific & Statistical Caveats

1. **Retrospective Velocity Outcome Proxy:**
   The primary target $y_1 = \ln(1 + \min(W_i, q_{99}) / \max(T_{\text{exist}, i}, 1.0))$ is a views-dominated weighted-count/age proxy observed at unequal post ages. It does not measure audience retention, a fixed forecast horizon, or platform equilibrium.
2. **Duration Missingness:**
   The recorded zero-coded state is observed at scrape time; its underlying cause and publication-time availability remain UNVERIFIED.
3. **Cross-Protocol Evaluation Gap:**
   Video-random five-fold cross-validation yields a higher Spearman correlation than creator-disjoint evaluation (e.g. CatBoost $\rho = 0.572$ vs $0.375$; a $+0.196$ gap for Budget B). This is a descriptive cross-protocol difference; held-out sets differ. Spearman $\rho$ does not quantify explained ranking variance.
4. **Tail Retrieval and Within-Creator Ranking:**
   Under the primary and latest-snapshot specification, neither TF-IDF text features (Budget B) nor dense E5 embeddings (Budget B_E5) yield statistically detectable improvements in within-creator ranking ($\Delta\rho \approx 0.00$) or top-decile retrieval (NDCG@10% and P@10% bootstrap intervals span zero). While an isolated first-snapshot secondary sensitivity interval excludes zero, no evidence of tail retrieval improvement is established under the primary specification.
"""
    exclusions_path.write_text(content, encoding="utf-8")
    print(f"Saved {exclusions_path.name} to {exclusions_path}", flush=True)


def write_smoke_test_script(bundle_dir: Path):
    """Generate standalone smoke_test.py with canonical macro resolution, recomputations, and negative testing."""
    smoke_path = bundle_dir / "smoke_test.py"
    content = r"""#!/usr/bin/env python3
""" + r'''r"""
Smoke Test: Independent Verification of RIVF Benchmark Headline Figures
Part of ACIIDS 2027 Reproducible Bundle (Repaired).

Usage:
    python paper_upgrade/artifacts/reproduction_bundle/smoke_test.py

Verifies:
1. Resolves CANONICAL macro files that submission_v3.tex \input's:
   - aciids_lncs_draft/numbers_v2.tex
   - aciids_lncs_draft/tables_v3/numbers_v3.tex
2. Verifies that artifact mirror matches canonical numbers_v3.tex (fails on disagreement).
3. Logs resolved canonical macro paths and SHA-256 hashes.
4. Recomputes CatBoost Budget A, B, B_E5 split-mean rhos from saved predictions (e2_row_predictions.csv)
   and asserts exact equality with rhocbA, rhocbB, rhocbE macros at 3 decimals.
5. Recomputes unresampled pooled deltas for B-A and B_E5-B and asserts exact match with
   vOrigPoolDeltaCBBA and vOrigPoolDeltaCBEB.
6. Recomputes total test appearances and asserts exact match with vNAppear macro (9{,}096).
7. Recomputes CatBoost paired creator-cluster Bonferroni interval for B_E5-B and asserts match
   with vBonfCiCBEB ([+0.003, +0.078]).
8. Recomputes LightGBM Budget A, B, B_E5 split-mean rhos from lgbm_row_predictions.csv and asserts
   exact match with vRhoLGBMAFlag, vRhoLGBMBFlag, vRhoLGBMEFlag.
9. Recursive inventory & CSV header quarantine check: zero media, zero .npy, zero model weights, zero hook headers.
10. Negative test 1: tampers canonical v3 macro in an isolated temp fixture (mirror left correct) and verifies failure.
11. Negative test 2: tampers prediction row values and verifies failure.
12. Negative test 3: tampers macro parameter in memory and verifies failure.

Returns exit code 0 if all checks pass, exit code 1 if any check fails.
"""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Dict, Optional, Tuple, Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
V2_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2"
LGBM_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "boosting_sensitivity"
DRAFT_DIR = REPO_ROOT / "paper_upgrade" / "aciids_lncs_draft"
ARTIFACTS_TABLES_V3_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "media_matched" / "tables_v3"
BUNDLE_DIR = REPO_ROOT / "paper_upgrade" / "artifacts" / "reproduction_bundle"

SEEDS = [42, 123, 456, 789, 1010]


def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def parse_latex_macros(text: str) -> dict[str, str]:
    r"""Parse \newcommand{\macro}{content} handling nested braces like {,}."""
    macros = {}
    pos = 0
    tag = "\\newcommand{\\"
    while True:
        idx = text.find(tag, pos)
        if idx == -1:
            break
        name_start = idx + len(tag)
        name_end = text.find("}", name_start)
        if name_end == -1:
            break
        name = text[name_start:name_end]
        val_start = text.find("{", name_end)
        if val_start == -1:
            break
        depth = 1
        curr = val_start + 1
        while curr < len(text) and depth > 0:
            if text[curr] == "{":
                depth += 1
            elif text[curr] == "}":
                depth -= 1
            curr += 1
        if depth == 0:
            val = text[val_start + 1 : curr - 1]
            macros[name] = val
        pos = curr
    return macros


def resolve_canonical_macros(
    override_canonical_v2: Optional[Path] = None,
    override_canonical_v3: Optional[Path] = None,
    enforce_mirror_check: bool = True
) -> Tuple[Dict[str, str], bool]:
    """
    Resolve canonical macro files that submission_v3.tex \\input's:
    1. Canonical numbers_v2.tex: aciids_lncs_draft/numbers_v2.tex
    2. Canonical numbers_v3.tex: aciids_lncs_draft/tables_v3/numbers_v3.tex

    Never prefers an artifact mirror.
    If an artifact mirror is present, compares it directly to canonical numbers_v3.tex
    and fails on disagreement.
    Logs resolved canonical paths and SHA-256 hashes.
    """
    p_v2 = override_canonical_v2 or (DRAFT_DIR / "numbers_v2.tex")
    p_v3 = override_canonical_v3 or (DRAFT_DIR / "tables_v3" / "numbers_v3.tex")

    if not p_v2.exists():
        print(f"FAIL: Missing canonical {p_v2}", file=sys.stderr)
        return {}, False
    if not p_v3.exists():
        print(f"FAIL: Missing canonical {p_v3}", file=sys.stderr)
        return {}, False

    sha_v2 = compute_sha256(p_v2)
    sha_v3 = compute_sha256(p_v3)
    print(f"[CANONICAL V2] {p_v2} (sha256: {sha_v2})")
    print(f"[CANONICAL V3] {p_v3} (sha256: {sha_v3})")

    # Mirror agreement check
    if enforce_mirror_check and override_canonical_v3 is None:
        p_mirror = ARTIFACTS_TABLES_V3_DIR / "numbers_v3.tex"
        if p_mirror.exists():
            sha_mirror = compute_sha256(p_mirror)
            if sha_mirror != sha_v3:
                print(f"FAIL: Mirror disagreement! Canonical {p_v3} sha ({sha_v3}) != mirror {p_mirror} sha ({sha_mirror})", file=sys.stderr)
                return {}, False
            print(f"[MIRROR CHECK] Artifact mirror matches canonical numbers_v3.tex: {p_mirror}")

    macros = {}
    macros.update(parse_latex_macros(p_v2.read_text(encoding="utf-8")))
    macros.update(parse_latex_macros(p_v3.read_text(encoding="utf-8")))
    print(f"Loaded and parsed {len(macros)} canonical manuscript macros.")
    return macros, True


def run_paired_creator_bootstrap_raw(
    df_eval: pd.DataFrame,
    col_base: str,
    col_cand: str,
    n_boot: int = 2000,
    seed: int = 42
) -> np.ndarray:
    """Recompute paired creator-cluster bootstrap draws matching task_b83."""
    rng = np.random.RandomState(seed)
    creators = df_eval["user_name"].unique()
    n_creators = len(creators)
    creator_idx = {c: np.flatnonzero(df_eval["user_name"].to_numpy() == c) for c in creators}

    y_arr = df_eval["y_true"].to_numpy(dtype=float)
    p_base = df_eval[col_base].to_numpy(dtype=float)
    p_cand = df_eval[col_cand].to_numpy(dtype=float)

    deltas = []
    for _ in range(n_boot):
        sample_c = rng.choice(creators, size=n_creators, replace=True)
        sub_idx = np.concatenate([creator_idx[c] for c in sample_c])
        r_base, _ = spearmanr(y_arr[sub_idx], p_base[sub_idx])
        r_cand, _ = spearmanr(y_arr[sub_idx], p_cand[sub_idx])
        deltas.append(r_cand - r_base)

    return np.array(deltas, dtype=float)


def check_quarantine(bundle_dir: Path = BUNDLE_DIR) -> bool:
    """
    Recursive inventory and CSV header quarantine check over the bundle scope:
    1. Reports any bytecode cache (__pycache__) in bundle_dir as a violation; it never deletes files.
    2. Recursively scans bundle_dir to verify NO media files, NO .npy array caches,
       and NO model weight files exist.
    3. Scans all indexed CSV headers across MANIFEST.csv to verify NO column name
       equals 'hook' or starts with 'hook_'. Fail-closed on missing or unparseable files.
    """
    # 1. Report (never delete) a bytecode cache; run with `python -B` to avoid creating one
    for pycache in bundle_dir.rglob("__pycache__"):
        if pycache.is_dir():
            print(f"Quarantine violation: bytecode cache present in bundle: {pycache}", file=sys.stderr)
            return False

    # 2. Prohibited extensions in bundle_dir
    prohibited_exts = {
        ".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".jpg", ".jpeg", ".png", ".webp", ".gif",
        ".npy", ".npz",
        ".bin", ".pt", ".pth", ".onnx", ".safetensors", ".cbm", ".pkl",
        ".pyc"
    }

    for path in bundle_dir.rglob("*"):
        if path.is_file():
            if path.suffix.lower() in prohibited_exts:
                print(f"Quarantine violation: prohibited file found in bundle: {path}", file=sys.stderr)
                return False

    # 3. CSV header verification across MANIFEST.csv (fail-closed)
    manifest_file = bundle_dir / "MANIFEST.csv"
    if manifest_file.exists():
        df_m = pd.read_csv(manifest_file)
        for rel_p in df_m["relative_path"]:
            if rel_p.endswith(".csv"):
                csv_path = REPO_ROOT / rel_p
                if not csv_path.exists():
                    print(f"Quarantine violation: indexed CSV file missing: {csv_path}", file=sys.stderr)
                    return False
                try:
                    df_head = pd.read_csv(csv_path, nrows=0)
                    for col in df_head.columns:
                        col_clean = str(col).strip().lower()
                        if col_clean == "hook" or col_clean.startswith("hook_"):
                            print(f"Quarantine violation: prohibited column '{col}' in header of {csv_path}", file=sys.stderr)
                            return False
                except Exception as e:
                    print(f"Quarantine violation: failed to parse CSV header of {csv_path}: {e}", file=sys.stderr)
                    return False

    print("[PASS] Recursive inventory check: zero prohibited media, model weights, or cache files found.")
    print("[PASS] CSV header check: zero hook or hook_* columns found across indexed CSVs.")
    return True


def run_smoke_test(
    override_canonical_v3: Optional[Path] = None,
    tamper_mode: str = "none"
) -> bool:
    print("=" * 70)
    print("=== RIVF BENCHMARK SMOKE TEST (Independent Headline & Macro Audit) ===")
    print("=" * 70)

    # 1. Resolve Canonical Manuscript Macros
    macros, ok = resolve_canonical_macros(override_canonical_v3=override_canonical_v3)
    if not ok:
        return False

    if tamper_mode == "macro":
        # Intentionally inject false value in memory
        macros["rhocbA"] = "0.999"

    # 2. Load Saved CatBoost Predictions
    p_pred = V2_DIR / "e2_row_predictions.csv"
    if not p_pred.exists():
        print(f"FAIL: Missing {p_pred}", file=sys.stderr)
        return False

    df_cb = pd.read_csv(p_pred)
    sub_cb = df_cb[(df_cb["snapshot"] == "latest") & (df_cb["target"] == "y1")].copy()
    print(f"Loaded {len(sub_cb)} held-out CatBoost prediction rows across {sub_cb['seed'].nunique()} seeds.")

    if tamper_mode == "pred":
        # Intentionally alter prediction values in memory
        sub_cb.loc[sub_cb.index[0:200], "pred_CatBoost_A"] += 100.0

    # 3. Check CatBoost Split-Mean Rhos
    targets_cb = [("A", "rhocbA"), ("B", "rhocbB"), ("B_E5", "rhocbE")]
    for b_code, m_name in targets_cb:
        col = f"pred_CatBoost_{b_code}"
        seed_rhos = [spearmanr(sub_cb[sub_cb["seed"] == s]["y_true"], sub_cb[sub_cb["seed"] == s][col])[0] for s in SEEDS]
        comp_str = f"{np.mean(seed_rhos):.3f}"
        macro_val = macros.get(m_name)
        if comp_str != macro_val:
            print(f"FAIL: {m_name} mismatch: computed {comp_str} != macro {macro_val}")
            return False
        print(f"[PASS] {m_name}: computed={comp_str} matches macro={macro_val}")

    # 4. Check CatBoost Original Pooled Deltas
    r_pool_A = spearmanr(sub_cb["y_true"], sub_cb["pred_CatBoost_A"])[0]
    r_pool_B = spearmanr(sub_cb["y_true"], sub_cb["pred_CatBoost_B"])[0]
    r_pool_E = spearmanr(sub_cb["y_true"], sub_cb["pred_CatBoost_B_E5"])[0]

    delta_BA_str = f"{r_pool_B - r_pool_A:+.3f}"
    delta_EB_str = f"{r_pool_E - r_pool_B:+.3f}"

    if delta_BA_str != macros.get("vOrigPoolDeltaCBBA"):
        print(f"FAIL: vOrigPoolDeltaCBBA mismatch: computed {delta_BA_str} != macro {macros.get('vOrigPoolDeltaCBBA')}")
        return False
    print(f"[PASS] vOrigPoolDeltaCBBA: computed={delta_BA_str} matches macro={macros.get('vOrigPoolDeltaCBBA')}")

    if delta_EB_str != macros.get("vOrigPoolDeltaCBEB"):
        print(f"FAIL: vOrigPoolDeltaCBEB mismatch: computed {delta_EB_str} != macro {macros.get('vOrigPoolDeltaCBEB')}")
        return False
    print(f"[PASS] vOrigPoolDeltaCBEB: computed={delta_EB_str} matches macro={macros.get('vOrigPoolDeltaCBEB')}")

    # 5. Check Sample Appearance Count
    n_appear_str = f"{len(sub_cb):,}".replace(",", "{,}")
    if n_appear_str != macros.get("vNAppear"):
        print(f"FAIL: vNAppear mismatch: computed {n_appear_str} != macro {macros.get('vNAppear')}")
        return False
    print(f"[PASS] vNAppear: computed={n_appear_str} matches macro={macros.get('vNAppear')}")

    # 6. Check Bonferroni Interval for B_E5 - B
    deltas_EB = run_paired_creator_bootstrap_raw(sub_cb, "pred_CatBoost_B", "pred_CatBoost_B_E5", n_boot=2000, seed=42)
    bonf_l = f"{np.percentile(deltas_EB, 1.25):+.3f}".replace("-", "$-$")
    bonf_u = f"{np.percentile(deltas_EB, 98.75):+.3f}".replace("-", "$-$")
    bonf_str = f"[{bonf_l}, {bonf_u}]"
    if bonf_str != macros.get("vBonfCiCBEB"):
        print(f"FAIL: vBonfCiCBEB mismatch: computed {bonf_str} != macro {macros.get('vBonfCiCBEB')}")
        return False
    print(f"[PASS] vBonfCiCBEB: computed={bonf_str} matches macro={macros.get('vBonfCiCBEB')}")

    # 7. Check LightGBM Predictions and Rhos
    p_lgbm = LGBM_DIR / "lgbm_row_predictions.csv"
    if not p_lgbm.exists():
        print(f"FAIL: Missing {p_lgbm}", file=sys.stderr)
        return False

    df_lgbm = pd.read_csv(p_lgbm)
    sub_lgbm = df_lgbm[df_lgbm["mode"] == "flag"].copy()
    targets_lgbm = [("A", "vRhoLGBMAFlag"), ("B", "vRhoLGBMBFlag"), ("B_E5", "vRhoLGBMEFlag")]
    for b_code, m_name in targets_lgbm:
        col = f"pred_{b_code}"
        seed_rhos = [spearmanr(sub_lgbm[sub_lgbm["seed"] == s]["y_true"], sub_lgbm[sub_lgbm["seed"] == s][col])[0] for s in SEEDS]
        comp_str = f"{np.mean(seed_rhos):.3f}"
        macro_val = macros.get(m_name)
        if comp_str != macro_val:
            print(f"FAIL: {m_name} mismatch: computed {comp_str} != macro {macro_val}")
            return False
        print(f"[PASS] {m_name}: computed={comp_str} matches macro={macro_val}")

    # 8. Recursive Quarantine Check
    if not check_quarantine(BUNDLE_DIR):
        return False

    print("=" * 70)
    print("ALL HEADLINE RECOMPUTATIONS MATCHED CANONICAL MANUSCRIPT MACROS EXACTLY!")
    print("=" * 70)
    return True


def run_negative_test_canonical_tamper() -> bool:
    """
    Verify that tampering canonical v3 macro in an isolated temp fixture
    (while mirror is left correct) correctly causes smoke test to FAIL.
    """
    print("\\nRunning negative sensitivity test 1 (tampered canonical v3 macro in isolated fixture)...")
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_v3 = Path(tmp_dir) / "numbers_v3.tex"
        real_v3_path = DRAFT_DIR / "tables_v3" / "numbers_v3.tex"
        content = real_v3_path.read_text(encoding="utf-8")

        # Tamper vOrigPoolDeltaCBBA from +0.030 to +0.999
        tampered = content.replace(r"\newcommand{\vOrigPoolDeltaCBBA}{+0.030}", r"\newcommand{\vOrigPoolDeltaCBBA}{+0.999}")
        if tampered == content:
            tampered = content.replace("+0.030", "+0.999")
        tmp_v3.write_text(tampered, encoding="utf-8")

        # Mirror is left completely untouched and correct
        res = run_smoke_test(override_canonical_v3=tmp_v3, tamper_mode="none")
        if res:
            print("FAIL: Smoke test unexpectedly passed when canonical v3 macro was tampered!")
            return False
        print("[PASS] Negative test 1: tampered canonical v3 macro in isolated fixture correctly failed.")
        return True


def run_negative_tests() -> bool:
    """Run all negative sensitivity tests."""
    ok1 = run_negative_test_canonical_tamper()
    if not ok1:
        return False

    print("\nRunning negative sensitivity test 2 (tampered predictions)...")
    res2 = run_smoke_test(tamper_mode="pred")
    if res2:
        print("FAIL: Negative test 2 unexpectedly passed with tampered prediction!")
        return False
    print("[PASS] Negative test 2: tampered prediction correctly caused smoke test to fail.")

    print("\nRunning negative sensitivity test 3 (tampered macro parameter)...")
    res3 = run_smoke_test(tamper_mode="macro")
    if res3:
        print("FAIL: Negative test 3 unexpectedly passed with tampered macro parameter!")
        return False
    print("[PASS] Negative test 3: tampered macro parameter correctly caused smoke test to fail.")

    return True


if __name__ == "__main__":
    success = run_smoke_test(tamper_mode="none")
    if not success:
        sys.exit(1)

    neg_success = run_negative_tests()
    if not neg_success:
        sys.exit(1)

    sys.exit(0)
'''
    smoke_path.write_text(content, encoding="utf-8")
    print(f"Saved {smoke_path.name} to {smoke_path}", flush=True)


def check_bundle_quarantine(bundle_dir: Path = BUNDLE_DIR, manifest_df: Optional[pd.DataFrame] = None) -> bool:
    """
    Recursive inventory and CSV header quarantine check over the bundle scope:
    1. Reports any bytecode cache (__pycache__) in bundle_dir as a violation; it never deletes files.
    2. Recursively scans bundle_dir to verify NO media files, NO .npy array caches,
       and NO model weight files exist.
    3. Scans all indexed CSV headers across MANIFEST.csv to verify NO column name
       equals 'hook' or starts with 'hook_'. Fail-closed on missing or unparseable files.
    Does not string-match prose in .md files.
    """
    # 1. Report (never delete) a bytecode cache
    for pycache in bundle_dir.rglob("__pycache__"):
        if pycache.is_dir():
            print(f"Quarantine violation: bytecode cache present in bundle: {pycache}", file=sys.stderr)
            return False

    # 2. Prohibited extensions in bundle_dir
    prohibited_exts = {
        ".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".jpg", ".jpeg", ".png", ".webp", ".gif",
        ".npy", ".npz",
        ".bin", ".pt", ".pth", ".onnx", ".safetensors", ".cbm", ".pkl",
        ".pyc"
    }

    for path in bundle_dir.rglob("*"):
        if path.is_file():
            if path.suffix.lower() in prohibited_exts:
                print(f"Quarantine violation: prohibited file found in bundle: {path}", file=sys.stderr)
                return False

    # 3. CSV header verification (fail-closed)
    csv_paths_to_check = []
    if manifest_df is not None:
        for p in manifest_df["relative_path"]:
            if p.endswith(".csv"):
                csv_paths_to_check.append(REPO_ROOT / p)
    else:
        manifest_file = bundle_dir / "MANIFEST.csv"
        if manifest_file.exists():
            df_m = pd.read_csv(manifest_file)
            for p in df_m["relative_path"]:
                if p.endswith(".csv"):
                    csv_paths_to_check.append(REPO_ROOT / p)

    for csv_file in csv_paths_to_check:
        if not csv_file.exists():
            print(f"Quarantine violation: indexed CSV file missing: {csv_file}", file=sys.stderr)
            return False
        try:
            df_head = pd.read_csv(csv_file, nrows=0)
            for col in df_head.columns:
                col_clean = str(col).strip().lower()
                if col_clean == "hook" or col_clean.startswith("hook_"):
                    print(f"Quarantine violation: prohibited column '{col}' in header of {csv_file}", file=sys.stderr)
                    return False
        except Exception as e:
            print(f"Quarantine violation: failed to parse CSV header of {csv_file}: {e}", file=sys.stderr)
            return False

    return True


def build_reproduction_bundle(bundle_dir: Path = BUNDLE_DIR) -> Dict[str, Any]:
    """Execute complete Task G4 reproducible bundle build."""
    bundle_dir.mkdir(parents=True, exist_ok=True)
    print(f"Building reproducible bundle under {bundle_dir}...", flush=True)

    env_info = get_environment_info()
    write_readme_reproduce(bundle_dir, env_info)
    write_exclusions_and_limitations(bundle_dir)
    write_smoke_test_script(bundle_dir)
    df_manifest = generate_manifest(bundle_dir)

    quarantine_ok = check_bundle_quarantine(bundle_dir, df_manifest)
    if not quarantine_ok:
        raise ValueError("Quarantine check failed: prohibited files or hook CSV headers found.")

    print("Reproducible bundle generated successfully.", flush=True)
    return {
        "readme": bundle_dir / "README_REPRODUCE.md",
        "exclusions": bundle_dir / "EXCLUSIONS_AND_LIMITATIONS.md",
        "smoke_test": bundle_dir / "smoke_test.py",
        "manifest": bundle_dir / "MANIFEST.csv",
        "manifest_entries": len(df_manifest),
        "quarantine_verified": quarantine_ok
    }


def main():
    parser = argparse.ArgumentParser(description="Task B85: Generate Reproducible Bundle (Task G4 Repair)")
    parser.add_argument("--bundle-dir", type=Path, default=BUNDLE_DIR, help="Destination directory for bundle")
    args = parser.parse_args()

    build_reproduction_bundle(args.bundle_dir)


if __name__ == "__main__":
    main()
