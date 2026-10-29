#!/usr/bin/env python3
r"""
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
