#!/usr/bin/env python3
"""Fetch publisher visual embeddings and English ASR for validated video IDs.

The README permits up to three simultaneous connections for larger files.
This tool uses at most three workers overall and never downloads raw MP4s.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
DATA = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "linked_media"
BASE = "https://fi.ee.tsinghua.edu.cn/datasets/short-video-dataset"
AUTH = ("videodata", "ShortVideo@10000")  # Public credentials in publisher README.


def fetch(pid: int, kind: str) -> dict:
    suffix = ".npy" if kind == "video_feature_total" else ".txt"
    path = DATA / kind / f"{pid}{suffix}"
    valid_cache = path.exists() and (kind == "asr_en" or path.stat().st_size == 8320)
    if valid_cache:
        content = path.read_bytes()
        status = "cached"
    else:
        url = f"{BASE}/{kind}/{pid}{suffix}"
        response = requests.get(url, auth=AUTH, timeout=30)
        if response.status_code != 200:
            return {"pid_media": pid, "kind": kind, "status": f"http_{response.status_code}",
                    "bytes": 0, "sha256": ""}
        content = response.content
        if kind == "video_feature_total" and len(content) != 8320:
            return {"pid_media": pid, "kind": kind, "status": "invalid_npy_size",
                    "bytes": len(content), "sha256": ""}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        status = "downloaded"
    return {"pid_media": pid, "kind": kind, "status": status,
            "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def main(limit: int | None) -> None:
    crosswalk = pd.read_csv(OUT / "validated_media_crosswalk.csv")
    selected = crosswalk[crosswalk.n_exposures.ge(20)].sort_values("pid_media")
    if limit is not None:
        selected = selected.head(limit)
    ids = selected.pid_media.astype(int).tolist()
    jobs = [(pid, kind) for pid in ids for kind in ("video_feature_total", "asr_en")]
    records = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(fetch, pid, kind): (pid, kind) for pid, kind in jobs}
        for i, future in enumerate(as_completed(futures), 1):
            pid, kind = futures[future]
            try:
                records.append(future.result())
            except Exception as exc:
                records.append({"pid_media": pid, "kind": kind,
                                "status": f"error_{type(exc).__name__}",
                                "bytes": 0, "sha256": ""})
            if i % 200 == 0:
                print(f"fetched {i}/{len(jobs)}", flush=True)
    manifest = pd.DataFrame(records).sort_values(["pid_media", "kind"])
    manifest.to_csv(OUT / "linked_media_fetch_manifest.csv", index=False)
    counts = manifest.groupby(["kind", "status"]).size().to_dict()
    summary = {"selected_videos": len(ids), "jobs": len(jobs),
               "status_counts": {f"{kind}/{status}": int(n)
                                 for (kind, status), n in counts.items()},
               "total_bytes": int(manifest.bytes.sum()),
               "source": BASE, "raw_mp4_downloaded": False}
    (OUT / "linked_media_fetch_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    if not manifest.status.isin(["cached", "downloaded"]).all():
        raise RuntimeError("Media fetch manifest contains failures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    main(args.limit)
