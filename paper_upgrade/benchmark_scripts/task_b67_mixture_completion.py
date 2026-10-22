"""Monitor the long CPU suite and render the final research report on completion.

This performs no model selection. It checks the 23 declared jobs plus all
inference artifacts. The final submission PDF is never overwritten here.
"""
from pathlib import Path
import json
import subprocess
import sys
import time

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade/artifacts/mixture_method"


def main():
    expected = {"vitied_tfidf", "vitied_e5", "tsinghua"}
    expected |= {f"baseline_{t}_{d}_{b}" for t in ("tfidf", "e5")
                 for d in ("raw", "missing", "drop_keep_flag", "drop_all", "recovered") for b in ("B", "D")}
    folders = ("vitied/tfidf_missing_D", "vitied/e5_missing_D", "tsinghua/tfidf_missing_B")
    while True:
        states = {}
        for name in expected:
            path = OUT / "logs" / f"{name}.json"
            if path.exists():
                try:
                    states[name] = json.loads(path.read_text())
                except json.JSONDecodeError:
                    pass  # Retry if a worker is between create/write.
        failures = [name for name, state in states.items() if state["exit_code"]]
        inference_ready = all((OUT / folder / "decision.json").exists() for folder in folders)
        inference_ready &= all((OUT / folder / "paired_creator_bootstrap.csv").exists() for folder in folders)
        sensitivity = OUT / "matched_duration_text_sensitivity.csv"
        if sensitivity.exists():
            try:
                inference_ready &= len(pd.read_csv(sensitivity)) == 10
            except pd.errors.EmptyDataError:
                inference_ready = False
        else:
            inference_ready = False
        status = {"status": "FAILED" if failures else "COMPUTING", "completed_jobs": len(states),
                  "expected_jobs": len(expected), "failed_jobs": failures, "inference_complete": inference_ready,
                  "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        finished = (OUT / "SUITE_FINISHED.json").exists()
        if failures or (len(states) == len(expected) and inference_ready and finished):
            code = 0
            if failures:
                code = subprocess.run([sys.executable, "-u", str(ROOT / "paper_upgrade/benchmark_scripts/task_b65_mixture_suite.py"), "--phase", "report"], cwd=ROOT).returncode
            status["status"] = "FAILED" if failures or code else "COMPLETE"
            status["report_exit_code"] = code
            (OUT / "EXECUTION_STATUS.json").write_text(json.dumps(status, indent=2))
            print(json.dumps(status), flush=True)
            return
        (OUT / "EXECUTION_STATUS.json").write_text(json.dumps(status, indent=2))
        print(json.dumps(status), flush=True)
        time.sleep(30)


if __name__ == "__main__":
    main()
