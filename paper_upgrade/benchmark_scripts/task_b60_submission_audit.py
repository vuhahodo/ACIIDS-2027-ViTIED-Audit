#!/usr/bin/env python3
"""Static source/PDF checks for the concise ACIIDS submission."""
from __future__ import annotations

from pathlib import Path
import re

import fitz

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "paper_upgrade" / "aciids_lncs_draft" / "submission_lncs.tex"
PDF = SOURCE.with_suffix(".pdf")
REPORT = ROOT / "paper_upgrade" / "artifacts" / "ROUND9_SUBMISSION_QA.md"


def main() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    citations = {item.strip() for group in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", source)
                 for item in group.split(",")}
    bibliography = set(re.findall(r"\\bibitem\{([^}]+)\}", source))
    assert citations == bibliography, (sorted(citations - bibliography), sorted(bibliography - citations))
    labels = re.findall(r"\\label\{([^}]+)\}", source)
    references = re.findall(r"\\ref\{([^}]+)\}", source)
    assert len(labels) == len(set(labels))
    assert not (set(references) - set(labels))
    for label in labels:
        if not label.startswith(("fig:", "tab:")):
            continue
        label_pos = source.index(r"\label{" + label + "}")
        environment = "figure" if label.startswith("fig:") else "table"
        object_start = source.rfind(r"\begin{" + environment + "}", 0, label_pos)
        assert object_start >= 0
        mention = source.find(r"\ref{" + label + "}")
        assert 0 <= mention < object_start, label
    for unsupported in ("RQ3:", "resolves this bottleneck", "single-item inference in $< 5"):
        assert unsupported not in source
    assert r"\documentclass[runningheads,a4paper]{llncs}" in source

    doc = fitz.open(PDF)
    assert 12 <= len(doc) <= 15
    assert all(len(page.get_text().strip()) > 100 for page in doc)
    lines = ["# Round 9 concise submission QA", "",
             f"- Pages: {len(doc)}; LNCS/A4 source class detected.",
             f"- References: {len(bibliography)} bibliography items; all cited and all citation keys defined.",
             f"- Labels: {len(labels)} unique; all references resolve.",
             "- Every table and figure is cited in text before its environment.",
             "- No empty pages or stale RQ3/sub-5-ms claim in the TeX source.",
             "- This check does not replace visual proofreading, plagiarism screening, or author confirmation.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
