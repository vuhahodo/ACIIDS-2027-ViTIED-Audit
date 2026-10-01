#!/usr/bin/env python3
"""TASK_A01: lightweight, read-only lineage and artifact-freeze audit.

The script never imports project research code and never reruns a model.  It
hashes relevant repository inputs, summarizes CSV schemas and identifiers, and
records explicit incompatibilities visible in source/output generations.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def schema_hash(columns: list[str]) -> str:
    return hashlib.sha256(("\x1f".join(columns) + "\n").encode()).hexdigest()


def text_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_info() -> dict[str, str]:
    result = {}
    for key, args in {
        "commit": ["rev-parse", "HEAD"],
        "status_porcelain": ["status", "--porcelain"],
    }.items():
        try:
            result[key] = subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.STDOUT).strip()
        except Exception as exc:
            result[key] = f"UNAVAILABLE: {exc}"
    return result


def relevant_files() -> list[Path]:
    roots = ["data", "viralscore_full", "Main-Reference", "Reference", "paper_upgrade"]
    suffixes = {".csv", ".py", ".md", ".pdf", ".docx", ".json", ".tsv", ".txt", ".png"}
    files = []
    for root in roots:
        base = ROOT / root
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in suffixes:
                continue
            rel = p.relative_to(ROOT).as_posix()
            if rel.startswith("paper_upgrade/artifacts/"):
                continue
            if "__pycache__" in p.parts:
                continue
            files.append(p)
    # Include relevant root-level manuscript/reference inputs as well.
    for p in ROOT.iterdir():
        if p.is_file() and p.suffix.lower() in suffixes:
            files.append(p)
    return sorted(set(files))


def csv_summary(path: Path) -> dict:
    out = {"path": path.relative_to(ROOT).as_posix(), "parse_status": "ok"}
    try:
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            rows = list(reader)
        out.update({
            "rows": len(rows),
            "columns": cols,
            "n_columns": len(cols),
            "schema_sha256": schema_hash(cols),
        })
        id_cols = [c for c in cols if re.search(r"(^|_)(vid|video|id|url|user|creator|author)(_|$)", c, re.I)]
        out["identifier_summaries"] = {}
        for col in id_cols:
            vals = [str(r.get(col, "")).strip() for r in rows]
            nonempty = [v for v in vals if v and v.lower() not in {"nan", "none", "null"}]
            counts = Counter(nonempty)
            out["identifier_summaries"][col] = {
                "nonempty": len(nonempty),
                "unique": len(counts),
                "duplicate_rows": len(nonempty) - len(counts),
                "top_repeated": counts.most_common(5),
            }
        out["content_exact_duplicate_rows"] = len(rows) - len({tuple(r.get(c, "") for c in cols) for r in rows})
        # Lightweight value summaries for important audit fields.
        for col in ["vid_existtime_hrs", "viral_score", "vid_postTime", "vid_scrapeTime", "feature_set", "model"]:
            if col in cols:
                vals = [r.get(col, "") for r in rows]
                out.setdefault("value_summaries", {})[col] = {
                    "nonempty": sum(bool(str(v).strip()) for v in vals),
                    "unique": len(set(vals)),
                    "examples": vals[:5],
                }
    except Exception as exc:
        out.update({"parse_status": "error", "error": repr(exc)})
    return out


def source_set_evidence(files: list[Path]) -> list[dict]:
    evidence = []
    pat = re.compile(r".{0,130}Set\s*[ABCD].{0,220}", re.I)
    for p in files:
        if p.suffix.lower() not in {".py", ".md"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        hits = []
        for line_no, line in enumerate(text.splitlines(), 1):
            if re.search(r"Set\s*[ABCD]|feature_set", line, re.I):
                hits.append({"line": line_no, "text": line.strip()[:500]})
        if hits:
            evidence.append({"path": p.relative_to(ROOT).as_posix(), "hits": hits[:80]})
    return evidence


def build_audit() -> dict:
    files = relevant_files()
    manifest = []
    csvs = []
    for p in files:
        entry = {"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)}
        if p.suffix.lower() == ".csv":
            summary = csv_summary(p)
            entry["csv_summary"] = summary
            csvs.append(summary)
        manifest.append(entry)

    raw = {x["path"]: x for x in csvs}
    overlap = {}
    for left, right in [("data/training_data.csv", "data/streaming_data.csv"),
                        ("data/train_with_target.csv", "data/stream_with_target.csv")]:
        # Re-read only the two raw tables to calculate ID/creator overlap.
        def values(path, col):
            with (ROOT / path).open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
                return {str(r.get(col, "")).strip() for r in csv.DictReader(f) if str(r.get(col, "")).strip()}
        if left in raw and right in raw:
            overlap[f"{left} vs {right}"] = {
                "vid_id_intersection": len(values(left, "vid_id") & values(right, "vid_id")),
                "user_name_intersection": len(values(left, "user_name") & values(right, "user_name")),
            }

    model_outputs = [x for x in csvs if Path(x["path"]).name.startswith("model_comparison")]
    output_sets = {x["path"]: x.get("value_summaries", {}).get("feature_set", {}) for x in model_outputs}
    incompatibilities = [
        {"issue": "Set C naming conflict", "evidence": "viralscore_full/03_model_comparison.py and 02b_hook_features.py describe Set C as metadata+hook; 08_full_creator_disjoint_pipeline.py and 11b_seed_sensitivity_full.py use Set C as metadata+text+hook."},
        {"issue": "Feature matrix lineage", "evidence": "data/feats_train_c.csv has 23 columns (9 metadata + 14 hook); it has no text SVD columns, while creator-disjoint source builds C by adding text to hook features."},
        {"issue": "Model-comparison generations", "evidence": "model_comparison.csv and model_comparison_creatordisjoint.csv use different test column names and incompatible feature-set labels; they must not be pooled."},
        {"issue": "Raw table variants", "evidence": "training_data.csv/streaming_data.csv omit targets, while train_with_target.csv/stream_with_target.csv add target/derived columns; encoding and missing-value differences require an authoritative lineage decision."},
        {"issue": "Dataset-size generation conflict", "evidence": "The current retained creator-disjoint study uses 7,046 videos, while the rejected manuscript/review record refers to a 9,114-video analysis dataset. The 9,114-row source/manifest is not present in this repository, so exact reconstruction of that generation is impossible from local artifacts."},
    ]
    return {
        "audit_id": "TASK_A01",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "repository_root": str(ROOT),
        "git": git_info(),
        "file_count": len(manifest),
        "manifest": manifest,
        "csv_summaries": csvs,
        "raw_table_overlap": overlap,
        "model_comparison_outputs": output_sets,
        "set_definition_evidence": source_set_evidence(files),
        "known_incompatibilities": incompatibilities,
        "media_fingerprint_status": "NOT_PERFORMED: no raw media/fingerprint audit is required for TASK_A01; absence must remain an explicit limitation.",
    }


def write_markdown(audit: dict, path: Path) -> None:
    lines = ["# TASK_A01 Data Lineage and Artifact Freeze Audit", "", f"Generated (UTC): {audit['generated_utc']}", f"Git commit: `{audit['git'].get('commit','')}`", "", "## Scope", "", "Read-only inventory and hashing of relevant data, code, result, manuscript/reference, and experiment-output inputs. No model was rerun.", "", f"Files hashed: **{audit['file_count']}**", ""]
    lines += ["## Canonical CSV Inventory", "", "| Path | Rows | Columns | Schema SHA-256 | ID/creator duplicate summary |", "|---|---:|---:|---|---|"]
    for x in audit["csv_summaries"]:
        ids = x.get("identifier_summaries", {})
        short = "; ".join(f"{k}: {v.get('unique')} unique/{v.get('duplicate_rows')} dup" for k, v in ids.items() if k in {"vid_id", "user_name"})
        lines.append(f"| `{x['path']}` | {x.get('rows','?')} | {x.get('n_columns','?')} | `{x.get('schema_sha256','')[:16]}…` | {short or 'no obvious ID column'} |")
    lines += ["", "## Train/Stream Identifier Overlap", ""]
    for k, v in audit["raw_table_overlap"].items():
        lines.append(f"- `{k}`: vid_id intersection **{v['vid_id_intersection']}**, creator intersection **{v['user_name_intersection']}**.")
    lines += ["", "## Set/Artifact Incompatibilities", ""]
    for x in audit["known_incompatibilities"]:
        lines.append(f"- **{x['issue']}:** {x['evidence']}")
    lines += ["", "## Model-comparison Output Generations", ""]
    for output_path, summary in audit["model_comparison_outputs"].items():
        lines.append(f"- `{output_path}`: {summary}")
    lines += ["", "## Limitations and Freeze Decisions", "", "- Hashes establish an artifact freeze but do not prove that a file was the artifact actually used to produce a manuscript table.", "- PDFs/DOCX and binary figures are hashed; their embedded data are not re-extracted by this lightweight audit.", "- No perceptual video/audio fingerprinting was performed because raw media or reliable fingerprints were not established.", "- The conflicting Set C labels and model-comparison schemas require Codex to choose one authoritative generation before modeling.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    audit = build_audit()
    json_path = OUT / "TASK_A01_data_lineage.json"
    md_path = OUT / "TASK_A01_data_lineage.md"
    json_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(audit, md_path)
    print(json.dumps({"json": str(json_path), "markdown": str(md_path), "file_count": audit["file_count"], "csv_count": len(audit["csv_summaries"])}, indent=2))
