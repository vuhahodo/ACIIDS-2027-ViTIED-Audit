#!/usr/bin/env python3
"""TASK_A03: exact/text/shared-ID duplicate audit.

Read-only.  Uses the target-free raw tables and does not drop, alter, or
deduplicate rows.  No video/audio bytes or perceptual fingerprints are
available in this repository, so perceptual checks are reported explicitly as
NOT_AVAILABLE.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)
CSV_OUT = OUT / "DUPLICATE_AUDIT.csv"
MD_OUT = OUT / "DUPLICATE_AUDIT.md"


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], list(reader)


def norm_text(value: str) -> str:
    text = unicodedata.normalize("NFKC", value or "").casefold()
    return re.sub(r"\s+", " ", text).strip()


def key_for(check: str, row: dict[str, str], columns: list[str]) -> str:
    if check == "vid_id":
        return (row.get("vid_id") or "").strip()
    if check == "vid_url":
        return (row.get("vid_url") or "").strip()
    if check == "full_row":
        return "\x1f".join(row.get(c, "") for c in columns)
    if check == "normalized_caption":
        return norm_text(row.get("vid_caption", ""))
    if check == "normalized_hashtags":
        return norm_text(row.get("vid_hashtags", ""))
    if check == "caption_hashtag_pair":
        return json.dumps([norm_text(row.get("vid_caption", "")), norm_text(row.get("vid_hashtags", ""))], ensure_ascii=False)
    if check == "creator_content_pair":
        return json.dumps([norm_text(row.get("user_name", "")), norm_text(row.get("vid_caption", "")), norm_text(row.get("vid_hashtags", ""))], ensure_ascii=False)
    if check == "music_id":
        return (row.get("music_id") or "").strip()
    if check == "hook_json_exact":
        return (row.get("hook") or "").strip()
    if check == "hook_json_canonical":
        raw = (row.get("hook") or "").strip()
        try:
            return json.dumps(json.loads(raw), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        except Exception:
            return raw
    raise KeyError(check)


DEFINITIONS = {
    "vid_id": "Exact non-empty vid_id string.",
    "vid_url": "Exact non-empty vid_url string after surrounding whitespace trim.",
    "full_row": "Exact equality of all columns in the target-free raw table, preserving stored strings and column order.",
    "normalized_caption": "vid_caption after Unicode NFKC, casefold, whitespace collapse, and trim; empty values excluded from duplicate-key counts.",
    "normalized_hashtags": "vid_hashtags after Unicode NFKC, casefold, whitespace collapse, and trim; empty values excluded.",
    "caption_hashtag_pair": "Pair of normalized vid_caption and normalized vid_hashtags.",
    "creator_content_pair": "Tuple of normalized user_name, caption, and hashtags; detects repeated content within a creator and identical content attributed to multiple creators.",
    "music_id": "Exact non-empty music_id string after trim; shared IDs are association reuse, not necessarily leakage.",
    "hook_json_exact": "Exact trimmed hook JSON string; no parsing or semantic equivalence applied.",
    "hook_json_canonical": "JSON parsed and serialized with sorted keys; malformed JSON falls back to trimmed raw text.",
}


def summarize(check: str, scope: str, rows: list[dict[str, str]], columns: list[str]) -> dict:
    groups: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    for i, row in enumerate(rows):
        key = key_for(check, row, columns)
        if key == "":
            continue
        groups[key].append((i, (row.get("user_name") or "").strip(), scope))
    dup_groups = {k: vals for k, vals in groups.items() if len(vals) >= 2}
    dup_rows = sum(len(v) - 1 for v in dup_groups.values())
    missing = len(rows) - sum(len(v) for v in groups.values())
    cross_creator_groups = {k: v for k, v in dup_groups.items() if len({x[1] for x in v if x[1]}) > 1}
    within_creator_groups = {k: v for k, v in dup_groups.items() if len({x[1] for x in v if x[1]}) <= 1}
    return {
        "check": check,
        "scope": scope,
        "rows_in_scope": len(rows),
        "nonempty_keys": sum(len(v) for v in groups.values()),
        "missing_or_empty_keys": missing,
        "unique_nonempty_keys": len(groups),
        "duplicate_groups": len(dup_groups),
        "duplicate_rows_excess": dup_rows,
        "rows_in_within_creator_duplicate_groups": sum(len(v) for v in within_creator_groups.values()),
        "rows_in_cross_creator_duplicate_groups": sum(len(v) for v in cross_creator_groups.values()),
        "within_creator_duplicate_groups": len(within_creator_groups),
        "cross_creator_duplicate_groups": len(cross_creator_groups),
        "definition": DEFINITIONS[check],
    }


def cross_split(check: str, train: list[dict[str, str]], stream: list[dict[str, str]], columns: list[str]) -> dict:
    train_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    stream_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in train:
        k = key_for(check, row, columns)
        if k:
            train_groups[k].append(row)
    for row in stream:
        k = key_for(check, row, columns)
        if k:
            stream_groups[k].append(row)
    shared = set(train_groups) & set(stream_groups)
    return {
        "cross_split_shared_keys": len(shared),
        "train_rows_with_shared_keys": sum(len(train_groups[k]) for k in shared),
        "stream_rows_with_shared_keys": sum(len(stream_groups[k]) for k in shared),
        "cross_split_rows_total": sum(len(train_groups[k]) + len(stream_groups[k]) for k in shared),
        "shared_key_max_train_multiplicity": max((len(train_groups[k]) for k in shared), default=0),
        "shared_key_max_stream_multiplicity": max((len(stream_groups[k]) for k in shared), default=0),
    }


def main() -> None:
    train_cols, train = read_rows(ROOT / "data" / "training_data.csv")
    stream_cols, stream = read_rows(ROOT / "data" / "streaming_data.csv")
    if train_cols != stream_cols:
        raise AssertionError("target-free train/stream schemas differ")
    combined = train + stream
    if len(combined) != 7046:
        raise AssertionError(f"expected 7046 retained rows, observed {len(combined)}")

    checks = list(DEFINITIONS)
    output = []
    for check in checks:
        for scope, rows in [("train", train), ("stream", stream), ("combined", combined)]:
            row = summarize(check, scope, rows, train_cols)
            if scope == "combined":
                row.update(cross_split(check, train, stream, train_cols))
            else:
                row.update({"cross_split_shared_keys": "", "train_rows_with_shared_keys": "", "stream_rows_with_shared_keys": "", "cross_split_rows_total": "", "shared_key_max_train_multiplicity": "", "shared_key_max_stream_multiplicity": ""})
            output.append(row)

    fields = list(output[0])
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    combined_rows = {r["check"]: r for r in output if r["scope"] == "combined"}
    lines = [
        "# Duplicate Audit (TASK_A03)", "",
        f"Generated (UTC): {datetime.now(timezone.utc).isoformat()}", "",
        "## Scope and Row Reconciliation", "",
        f"- Target-free train rows: **{len(train)}**.",
        f"- Target-free stream rows: **{len(stream)}**.",
        f"- Combined rows audited: **{len(combined)} = {len(train)} + {len(stream)}**.",
        "- No rows were dropped, altered, or deduplicated.", "",
        "## Combined Results", "",
        "| Check | Unique non-empty keys | Missing/empty | Duplicate groups | Excess duplicate rows | Cross-split shared keys | Rows in cross-creator duplicate groups |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for check in checks:
        r = combined_rows[check]
        lines.append(f"| `{check}` | {r['unique_nonempty_keys']} | {r['missing_or_empty_keys']} | {r['duplicate_groups']} | {r['duplicate_rows_excess']} | {r['cross_split_shared_keys']} | {r['rows_in_cross_creator_duplicate_groups']} |")
    lines += ["", "## Definitions", ""]
    for check in checks:
        lines.append(f"- `{check}`: {DEFINITIONS[check]}")
    lines += ["", "## Interpretation", "", "- Exact `vid_id` and URL uniqueness must be checked separately from repeated textual content; repeated captions/hashtags can represent legitimate creator reuse but can also create content leakage if split across creators.", "- Shared `music_id` indicates common platform audio and is not itself a duplicate or proof of leakage; it is reported as a shared identifier for sensitivity analysis.", "- Creator+content results distinguish repeated content within one creator from the same normalized content attributed to multiple creators.", "- Hook JSON exact/canonical equality detects repeated annotation payloads, not visual similarity.", "", "## Media Fingerprinting", "", "**NOT_AVAILABLE.** No raw video/audio media or reliable perceptual fingerprints are present in the repository. Perceptual near-duplicate, reused-audio, and re-encoded-video checks were not performed and must remain limitations.", "", "## Required Modeling Consequences", "", "- Do not silently remove duplicate rows; freeze a policy before splitting.", "- Any cross-split exact-ID or cross-creator content collision requires a split-level leakage decision and sensitivity analysis.", "- If perceptual media checks are unavailable, state that creator-disjointness does not guarantee media/source disjointness.", "", "Row-level scope results and definitions are in `DUPLICATE_AUDIT.csv`."
    ]
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {CSV_OUT} and {MD_OUT}; audited {len(combined)} rows across {len(checks)} checks")


if __name__ == "__main__":
    main()
