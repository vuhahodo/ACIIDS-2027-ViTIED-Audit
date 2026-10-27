#!/usr/bin/env python3
"""
Unit tests for task_b85_repro_bundle.py (Task G4 Repair)
"""

import sys
import tempfile
from pathlib import Path

import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper_upgrade.benchmark_scripts.task_b85_repro_bundle import (
    compute_sha256,
    generate_manifest,
    check_bundle_quarantine,
    write_readme_reproduce,
    write_exclusions_and_limitations,
    write_smoke_test_script,
    get_environment_info,
)


def test_compute_sha256(tmp_path):
    test_file = tmp_path / "test.txt"
    test_file.write_text("hello rivf reproduction", encoding="utf-8")
    sha = compute_sha256(test_file)
    assert len(sha) == 64
    assert isinstance(sha, str)


def test_bundle_generation(tmp_path):
    env_info = get_environment_info()
    assert "python_version" in env_info
    assert "pip_freeze" in env_info

    write_readme_reproduce(tmp_path, env_info)
    assert (tmp_path / "README_REPRODUCE.md").exists()
    readme_text = (tmp_path / "README_REPRODUCE.md").read_text(encoding="utf-8")
    assert "Smoke Test" in readme_text
    assert "--stage d1_d2" in readme_text
    assert "local_files_only=True" in readme_text
    assert "15 pages" in readme_text

    write_exclusions_and_limitations(tmp_path)
    assert (tmp_path / "EXCLUSIONS_AND_LIMITATIONS.md").exists()
    ex_text = (tmp_path / "EXCLUSIONS_AND_LIMITATIONS.md").read_text(encoding="utf-8")
    assert "The recorded zero-coded state is observed at scrape time" in ex_text
    assert "descriptive cross-protocol difference; held-out sets differ" in ex_text
    assert "views-dominated weighted-count/age proxy" in ex_text

    write_smoke_test_script(tmp_path)
    assert (tmp_path / "smoke_test.py").exists()

    df_manifest = generate_manifest(tmp_path)
    assert (tmp_path / "MANIFEST.csv").exists()
    assert len(df_manifest) >= 60
    assert "relative_path" in df_manifest.columns
    assert "sha256" in df_manifest.columns

    # Quarantine check must pass on clean generated bundle
    assert check_bundle_quarantine(tmp_path, df_manifest) is True


def test_quarantine_failure_media(tmp_path):
    bad_media = tmp_path / "forbidden_video.mp4"
    bad_media.write_bytes(b"dummy mp4 video bytes")
    assert check_bundle_quarantine(tmp_path) is False


def test_quarantine_failure_csv_header(tmp_path):
    bad_csv = tmp_path / "bad_data.csv"
    bad_csv.write_text("video_id,hook_cluster,score\n1,2,0.5\n", encoding="utf-8")
    df_m = pd.DataFrame([{"relative_path": str(bad_csv.relative_to(REPO_ROOT)) if bad_csv.is_relative_to(REPO_ROOT) else str(bad_csv)}])
    # When bad CSV header has hook_cluster
    assert check_bundle_quarantine(tmp_path, df_m) is False


def test_manifest_exclusions_and_pdf(tmp_path):
    df_manifest = generate_manifest(tmp_path)
    paths = df_manifest["relative_path"].tolist()

    # Must NOT include stale model_comparison.csv
    assert not any("model_comparison.csv" in p and "performance" not in p and "contrast" not in p for p in paths)
    assert any("model_performance_comparison.csv" in p for p in paths)
    assert any("model_contrast_comparison.csv" in p for p in paths)

    # Must include dependencies
    assert any("e4_contrasts.csv" in p for p in paths)
    assert any("llncs.cls" in p for p in paths)
    assert any("references.bib" in p for p in paths)

    # Must include submission_v3.pdf with exact sha256
    pdf_rows = df_manifest[df_manifest["relative_path"].str.endswith("submission_v3.pdf")]
    assert len(pdf_rows) == 1
    assert pdf_rows.iloc[0]["sha256"] == "d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329"
    assert "15-page" in pdf_rows.iloc[0]["description"]


def test_smoke_test_execution():
    from paper_upgrade.artifacts.reproduction_bundle.smoke_test import (
        parse_latex_macros,
        resolve_canonical_macros,
        run_smoke_test,
        run_negative_tests,
    )

    # 1. Test macro parser on nested braces
    test_tex = r"\newcommand{\vNAppear}{9{,}096}" + "\n" + r"\newcommand{\vAlpha}{0.05}"
    macros = parse_latex_macros(test_tex)
    assert macros["vNAppear"] == r"9{,}096"
    assert macros["vAlpha"] == "0.05"

    # 2. Test canonical macro resolution (must resolve and match mirror)
    can_macros, ok = resolve_canonical_macros()
    assert ok is True
    assert "vOrigPoolDeltaCBBA" in can_macros

    # 3. Test positive smoke test
    assert run_smoke_test(tamper_mode="none") is True

    # 4. Test all negative sensitivity tests (including isolated temp fixture canonical tampering)
    assert run_negative_tests() is True
