#!/usr/bin/env python3
"""Resumable ShortVideo media-feature fetch with reused HTTP connections."""
from __future__ import annotations

import argparse
import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from task_b43_tsinghua_media_fetch import AUTH, BASE, DATA


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
LOCAL = threading.local()


def get_session() -> requests.Session:
    if not hasattr(LOCAL, "session"):
        session = requests.Session()
        session.auth = AUTH
        session.mount("https://", HTTPAdapter(pool_connections=1, pool_maxsize=1,
                      max_retries=Retry(total=3, backoff_factor=.5,
                                        status_forcelist=[429, 500, 502, 503, 504])))
        LOCAL.session = session
    return LOCAL.session


def fetch(pid: int, kind: str) -> dict:
    suffix = ".npy" if kind == "video_feature_total" else ".txt"
    path = DATA / kind / f"{pid}{suffix}"
    valid = path.exists() and (kind == "asr_en" or path.stat().st_size == 8320)
    if valid:
        content = path.read_bytes()
        status = "cached"
    else:
        response = get_session().get(f"{BASE}/{kind}/{pid}{suffix}", timeout=(5, 20))
        if response.status_code != 200:
            return {"pid_media": pid, "kind": kind,
                    "status": f"http_{response.status_code}", "bytes": 0, "sha256": ""}
        content = response.content
        if kind == "video_feature_total" and len(content) != 8320:
            return {"pid_media": pid, "kind": kind,
                    "status": "invalid_npy_size", "bytes": len(content), "sha256": ""}
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(path.suffix + ".part")
        partial.write_bytes(content)
        partial.replace(path)
        status = "downloaded"
    return {"pid_media": pid, "kind": kind, "status": status,
            "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def main(limit: int | None) -> None:
    cohort = pd.read_csv(OUT / "full_media_rank_mapping.csv")
    selected = cohort[cohort.n_exposures.ge(20)].copy()
    if limit is not None:
        selected = selected.head(limit)
    if limit is None:
        assert len(selected) == 9116
    selected.to_csv(OUT / "full_eligible_media_manifest.csv", index=False)
    ids = selected.pid_media_rank_inferred.astype(int).tolist()
    records = []
    for kind, workers in (("video_feature_total", 3), ("asr_en", 16)):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(fetch, pid, kind): pid for pid in ids}
            for i, future in enumerate(as_completed(futures), 1):
                pid = futures[future]
                try:
                    records.append(future.result())
                except Exception as exc:
                    records.append({"pid_media": pid, "kind": kind,
                                    "status": f"error_{type(exc).__name__}",
                                    "bytes": 0, "sha256": ""})
                if i % 500 == 0:
                    print(f"{kind}: {i}/{len(ids)}", flush=True)
    manifest = pd.DataFrame(records).sort_values(["pid_media", "kind"])
    manifest.to_csv(OUT / "full_media_fetch_manifest.csv", index=False)
    counts = manifest.groupby(["kind", "status"]).size().to_dict()
    summary = {"eligible_videos": len(ids), "jobs": len(manifest),
               "directly_verified_video_ids": int(selected.directly_verified_by_interaction.sum()),
               "rank_inferred_only_video_ids": int((~selected.directly_verified_by_interaction).sum()),
               "status_counts": {f"{kind}/{status}": int(n)
                                 for (kind, status), n in counts.items()},
               "total_bytes": int(manifest.bytes.sum())}
    (OUT / "full_media_fetch_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    if not manifest.status.isin(["cached", "downloaded"]).all():
        raise RuntimeError("Full media fetch manifest contains failures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    main(args.limit)
