#!/usr/bin/env python3
"""One-command, artifact-logged Tsinghua acquisition and experiment pipeline."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import catboost
import numpy
import pandas
import requests
import scipy
import sklearn


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "paper_upgrade" / "benchmark_scripts"
DATA = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo"
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
SOURCES = (
    ("sampled_dataset.zip", 1497301809,
     "https://www.dropbox.com/scl/fo/5z7pwp6xjkrr1926vreu6/AFYter5C6BDTOCpxkxF0k9Y?rlkey=p28j6u1fl1ubb7bufiq16onbl&dl=1", None),
    ("interaction_sampled.csv", 159920078,
     "https://fi.ee.tsinghua.edu.cn/datasets/short-video-dataset/interaction_sampled.csv",
     ("videodata", "ShortVideo@10000")),
    ("list_video_feature_total.html", 15705869,
     "https://fi.ee.tsinghua.edu.cn/datasets/short-video-dataset/video_feature_total/",
     ("videodata", "ShortVideo@10000")),
    ("list_asr_en.html", 15705843,
     "https://fi.ee.tsinghua.edu.cn/datasets/short-video-dataset/asr_en/",
     ("videodata", "ShortVideo@10000")),
)
STAGES = (
    ("download", None),
    ("audit", "task_b38_tsinghua_sample_audit.py"),
    ("text_enrich", "task_b39_tsinghua_text_enrich.py"),
    ("text_pilot", "task_b40_tsinghua_text_pilot.py"),
    ("text_inference", "task_b41_tsinghua_text_inference.py"),
    ("crosswalk", "task_b42_tsinghua_media_crosswalk.py"),
    ("rank_mapping_audit", "task_b48_tsinghua_rank_mapping_audit.py"),
    ("media_fetch", "task_b43_tsinghua_media_fetch.py"),
    ("multimodal_pilot", "task_b44_tsinghua_multimodal_pilot.py"),
    ("multimodal_inference", "task_b45_tsinghua_multimodal_inference.py"),
    ("full_media_fetch", "task_b52_tsinghua_resumable_fetch.py"),
    ("full_multimodal_pilot", "task_b50_tsinghua_full_multimodal_pilot.py"),
    ("full_multimodal_inference", "task_b51_tsinghua_full_multimodal_inference.py"),
    ("success_gate", "task_b46_sota_success_gate.py"),
)


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download_inputs() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    files = []
    for name, expected_bytes, url, auth in SOURCES:
        path = DATA / name
        if not path.exists() or path.stat().st_size != expected_bytes:
            partial = DATA / f"{name}.part"
            with requests.get(url, auth=auth, stream=True, timeout=60) as response:
                response.raise_for_status()
                with partial.open("wb") as output:
                    for block in response.iter_content(4 * 1024 * 1024):
                        if block:
                            output.write(block)
            if partial.stat().st_size != expected_bytes:
                raise ValueError(f"Unexpected source size for {name}: {partial.stat().st_size}")
            partial.replace(path)
        files.append({"name": name, "bytes": path.stat().st_size,
                      "sha256_local_fingerprint": file_hash(path),
                      "source": url.split("?")[0]})
    manifest = {"publisher": "Tsinghua-FIB ShortVideo",
                "official_readme": "https://github.com/tsinghua-fib-lab/ShortVideo_dataset",
                "files": files,
                "note": "SHA-256 values identify local downloads; publisher checksums were not supplied."}
    (OUT / "source_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main(start: str, stop: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    stage_names = [name for name, _ in STAGES]
    first, last = stage_names.index(start), stage_names.index(stop)
    if first > last:
        raise ValueError("--start must precede --stop")
    run = {"started_utc": datetime.now(timezone.utc).isoformat(),
           "start_stage": start, "stop_stage": stop,
           "python": sys.version, "versions": {
               "numpy": numpy.__version__, "pandas": pandas.__version__,
               "scipy": scipy.__version__, "scikit_learn": sklearn.__version__,
               "catboost": catboost.__version__}, "stages": []}
    for name, script in STAGES[first:last + 1]:
        begun = time.monotonic()
        record = {"name": name, "started_utc": datetime.now(timezone.utc).isoformat()}
        try:
            if script is None:
                manifest = download_inputs()
                record["sources"] = manifest["files"]
            else:
                path = SCRIPTS / script
                record["script"] = script
                record["script_sha256"] = file_hash(path)
                with (OUT / f"run_{name}.log").open("w", encoding="utf-8") as log:
                    process = subprocess.Popen([sys.executable, str(path)], cwd=ROOT,
                                               stdout=subprocess.PIPE,
                                               stderr=subprocess.STDOUT, text=True,
                                               encoding="utf-8", errors="replace")
                    assert process.stdout is not None
                    for line in process.stdout:
                        log.write(line)
                        print(line, end="", flush=True)
                    code = process.wait()
                if code != 0:
                    raise RuntimeError(f"Stage {name} exited {code}")
            record["status"] = "complete"
        except Exception as exc:
            record["status"] = "failed"
            record["error"] = repr(exc)
            raise
        finally:
            record["elapsed_seconds"] = round(time.monotonic() - begun, 3)
            run["stages"].append(record)
            run["updated_utc"] = datetime.now(timezone.utc).isoformat()
            (OUT / "pipeline_run_manifest.json").write_text(json.dumps(run, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    names = [name for name, _ in STAGES]
    parser.add_argument("--start", choices=names, default="download")
    parser.add_argument("--stop", choices=names, default="success_gate")
    args = parser.parse_args()
    main(args.start, args.stop)
