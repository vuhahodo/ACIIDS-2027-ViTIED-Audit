#!/usr/bin/env python3
"""Run the predeclared study suite, checkpoint jobs and produce an honest report.

Only three worker PROCESSES (not agents); four CatBoost threads per worker.
Full 500-tree / five-inner-fold runs are the default. Failed jobs stop the suite.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b64_nested_mixture as study


def run_job(name, flags, common):
    log = study.OUT / "logs" / f"{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-u", str(Path(study.__file__)), *common, *flags]
    started = time.time()
    environment = os.environ.copy()
    # Tiny gate matrices and pairwise dot products are much slower when each
    # worker independently starts a full BLAS thread pool. CatBoost retains
    # its explicit four-thread budget; these limits affect NumPy/SciPy only.
    environment.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, env=environment)
    state = {"job": name, "command": command, "exit_code": result.returncode,
             "elapsed_seconds": time.time() - started, "log": str(log.relative_to(ROOT))}
    (log.with_suffix(".json")).write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(state), flush=True)
    if result.returncode:
        raise RuntimeError(f"{name} failed; inspect {log}")
    return state


def matched_sensitivity(draws):
    """D-minus-B regression contrasts, shared creator draws across every seed."""
    rows = []
    rng = np.random.default_rng(20261020)
    for text in ("tfidf", "e5"):
        for duration in ("raw", "missing", "drop_keep_flag", "drop_all", "recovered"):
            folders = [study.OUT / "vitied" / f"{text}_{duration}_{budget}" / "baseline_only" for budget in ("B", "D")]
            if not all((p / "predictions.csv").exists() for p in folders):
                continue
            b, d = [pd.read_csv(p / "predictions.csv") for p in folders]
            merged = b.merge(d, on=["seed", "row_id", "user_name", "y_true", "duration_missing"], suffixes=("_B", "_D"), validate="one_to_one")
            if len(merged) != len(b) or len(b) != len(d):
                raise ValueError("Unmatched sensitivity rows")
            creators = np.sort(merged.user_name.unique())
            blocks = list(merged.groupby("seed"))
            point = np.mean([study.metrics(f.y_true.to_numpy(), f.regression_D.to_numpy(), f.user_name.to_numpy())["pooled_rho"] -
                             study.metrics(f.y_true.to_numpy(), f.regression_B.to_numpy(), f.user_name.to_numpy())["pooled_rho"] for _, f in blocks])
            samples = []
            for _ in range(draws):
                counts = dict(zip(creators, rng.multinomial(len(creators), np.full(len(creators), 1 / len(creators)))))
                samples.append(np.mean([study.metrics(f.y_true.to_numpy(), f.regression_D.to_numpy(), f.user_name.to_numpy(), counts, True)["pooled_rho"] -
                                        study.metrics(f.y_true.to_numpy(), f.regression_B.to_numpy(), f.user_name.to_numpy(), counts, True)["pooled_rho"] for _, f in blocks]))
            rows.append({"text": text, "duration": duration, "delta_pooled_D_minus_B": point,
                         "ci_low": np.quantile(samples, .025), "ci_high": np.quantile(samples, .975), "draws": draws})
            pd.DataFrame(rows).to_csv(study.OUT / "matched_duration_text_sensitivity.csv", index=False)
            print(f"sensitivity inference {text}/{duration}", flush=True)
    return pd.DataFrame(rows)


def write_report():
    lines = ["# Nested mixture implementation and results", "", "Status: exploratory; reused outer tests are not independent confirmation.", "",
             "Primary: macro within-creator pair concordance; secondary pooled Spearman, continuous-relevance NDCG@10%, P@10%.",
             "Selection guards: pooled rho and P@10% must stay within 0.01 and 0.02 of both regression and the validation-best comparator.",
             "Outer acceptance additionally requires a positive two-sided 95% primary interval and one-sided 95% guard intervals.", ""]
    for folder in (study.OUT / "vitied/tfidf_missing_D", study.OUT / "vitied/e5_missing_D", study.OUT / "tsinghua/tfidf_missing_B"):
        if not (folder / "decision.json").exists():
            lines += [f"## {folder.relative_to(study.OUT).as_posix()}", "Not complete; no performance conclusion.", ""]
            continue
        decision = json.loads((folder / "decision.json").read_text())
        metrics = pd.read_csv(folder / "seed_metrics.csv").groupby("model")[list(study.METRICS)].mean()
        intervals = pd.read_csv(folder / "paired_creator_bootstrap.csv")
        selections = [json.loads(p.read_text()) for p in sorted(folder.glob("seed_*_selection.json"))]
        protocol = json.loads((folder / "protocol.json").read_text())
        required_seeds = set(protocol["seeds"])
        selections = [s for s in selections if s["seed"] in required_seeds and s.get("fingerprint") == protocol["fingerprint"]]
        if {s["seed"] for s in selections} != required_seeds:
            lines += [f"## {folder.relative_to(study.OUT).as_posix()}", "Incomplete selection provenance; no conclusion.", ""]
            continue
        lines += [f"## {folder.relative_to(study.OUT).as_posix()}", f"Criteria passed: {decision['criteria_passed']}. Independent confirmation: false. SOTA supported: false.", "",
                  "| Model | Macro pairs | Pooled rho | P@10% | NDCG@10% |", "|---|---:|---:|---:|---:|"]
        for name in ("regression", "pairwise", "yetirank", "fixed_M7", "icc_mixture", "selected", "best_baseline"):
            r = metrics.loc[name]
            lines.append(f"| {name} | {r.macro_pair:.4f} | {r.pooled_rho:.4f} | {r.precision10:.4f} | {r.ndcg10:.4f} |")
        lines += ["", "| Selected minus validation-best baseline | Delta | 95% CI |", "|---|---:|---|"]
        for r in intervals.itertuples():
            lines.append(f"| {r.metric} | {r.estimate:+.5f} | [{r.ci_low:+.5f}, {r.ci_high:+.5f}] |")
        lines += ["", "Selections: " + "; ".join(f"{s['seed']}: {s['selected']} vs {s['baseline']}" for s in selections), ""]
    sensitivity = study.OUT / "matched_duration_text_sensitivity.csv"
    if sensitivity.exists():
        lines += ["## Duration and text sensitivity", "", "Separate post-hoc family; no inherited primary 12/36-test p-values.", "",
                  "| Text | Duration | D-B pooled rho | 95% CI |", "|---|---|---:|---|"]
        for r in pd.read_csv(sensitivity).itertuples():
            lines.append(f"| {r.text} | {r.duration} | {r.delta_pooled_D_minus_B:+.4f} | [{r.ci_low:+.4f}, {r.ci_high:+.4f}] |")
    lines += ["", "## External validity and provenance", "",
              "Tsinghua uses exposure-conditioned effective-view rate, not ViTIED cumulative reach. It is a transfer check, not identical-task replication.",
              "The cosmetics TikTok repository documents creator IDs and text but a different interactions/view outcome; no matched unseen reach cohort has been verified.",
              "Sources: https://github.com/UngHoangLong/A-Two-Tiered-Vietnamese-Benchmark-Dataset-for-TikTok-Engagement-Prediction-in-the-Cosmetics-Sector ; https://github.com/tsinghua-fib-lab/ShortVideo_dataset .",
              "Human descriptor validation remains deferred. An observed performance gain cannot establish descriptor accuracy, creator-causal decomposition or editing effects.",
              "Calibration uses in-sample head-training reference values; gate inputs are creator-OOF predictions. This is train-only ECDF calibration, not an OOF calibration-reference claim.",
              "Bootstrap intervals condition on fitted models and do not include the uncertainty of rerunning model selection or previously exploring these cohorts.", ""]
    (study.OUT / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")


def build_research_pdf():
    """Render completed research results separately from the submission paper."""
    def escape(value):
        return str(value).replace("_", r"\_").replace("%", r"\%")
    lines = [r"\documentclass[runningheads,a4paper]{llncs}", r"\usepackage{booktabs}", r"\begin{document}",
             r"\title{Nested Creator-Cold-Start Mixture: Research Audit}", r"\author{Research protocol and results}",
             r"\institute{Workspace research artifact; not a submission}", r"\maketitle",
             r"\section{Protocol}",
             "The primary condition is ViTIED with E5 text features, missing-duration handling and descriptors. "
             "The outcome is age-normalized cumulative reach, not fixed-horizon virality. "
             "Selection uses five creator-grouped inner folds and further creator-grouped out-of-fold predictions for gate training. "
             "The primary measure is macro within-creator non-tied pair concordance. "
             "Previously inspected outer creators cannot provide independent confirmation. Human descriptor validation remains deferred.",
             "The adaptive gate is compared with the inner-validation-best comparator, with baseline fallback. "
             "Acceptance requires a positive primary 95\\% interval and one-sided 95\\% lower bounds above -0.01 for pooled Spearman and -0.02 for P@10\\%. "
             "TF-IDF is a representation sensitivity; Tsinghua is a different-outcome transfer check."]
    completed = 0
    for folder in (study.OUT / "vitied/e5_missing_D", study.OUT / "vitied/tfidf_missing_D", study.OUT / "tsinghua/tfidf_missing_B"):
        if not (folder / "paired_creator_bootstrap.csv").exists():
            continue
        completed += 1
        results = pd.read_csv(folder / "paired_creator_bootstrap.csv")
        decision = json.loads((folder / "decision.json").read_text())
        lines += [r"\section{" + escape(folder.relative_to(study.OUT).as_posix()) + "}",
                  "Criteria passed: " + str(decision["criteria_passed"]) + ". Independent confirmation: false. SOTA claim supported: false.",
                  r"\begin{center}\small\begin{tabular}{lrrr}\toprule Metric & Delta & Lower 95\% & Upper 95\%\\\midrule"]
        for r in results.itertuples():
            label = {"pooled_rho_vs_regression": "Pooled vs regression", "precision10_vs_regression": "Precision vs regression"}.get(r.metric, r.metric)
            lines.append(f"{escape(label)} & {r.estimate:+.5f} & {r.ci_low:+.5f} & {r.ci_high:+.5f}" + r"\\")
        lines += [r"\bottomrule\end{tabular}\end{center}"]
    if not completed:
        lines += [r"\section{Execution status}", "No full nested condition has completed. No performance conclusion is reported."]
    lines += [r"\section{Interpretation}",
              "Intervals use 10,000 paired creator-cluster resamples shared across repeated split appearances, conditional on fitted models. "
              "Other candidate and duration/text contrasts are exploratory. Neither ICC nor favorable prediction validates a causal mechanism or descriptor accuracy.",
              r"\end{document}"]
    draft = ROOT / "paper_upgrade/aciids_lncs_draft/mixture_method_results.tex"
    draft.write_text("\n".join(lines), encoding="utf-8")
    compiler = ROOT / "paper_upgrade/tools/tectonic.exe"
    for _ in range(2):
        subprocess.run([str(compiler), str(draft), "--keep-logs"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    (study.OUT / "RESEARCH_RESULTS.pdf").write_bytes(draft.with_suffix(".pdf").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--bootstrap", type=int, default=10000)
    parser.add_argument("--phase", choices=("core", "sensitivity", "inference", "report", "all"), default="all")
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 3:
        parser.error("Use one to three workers (12 CPU threads total)")
    common = ["--iterations", "500", "--folds", "5", "--threads", "4", "--bootstrap", "0"]
    core = [("vitied_tfidf", []), ("vitied_e5", ["--text", "e5"]),
            ("tsinghua", ["--dataset", "tsinghua", "--budget", "B"])]
    sensitivity = [(f"baseline_{t}_{d}_{b}", ["--text", t, "--duration", d, "--budget", b, "--baseline-only"])
                   for t in ("tfidf", "e5") for d in ("raw", "missing", "drop_keep_flag", "drop_all", "recovered") for b in ("B", "D")]
    jobs = (core if args.phase == "core" else sensitivity if args.phase == "sensitivity" else core + sensitivity if args.phase == "all" else [])
    if jobs:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_job, n, f, common) for n, f in jobs]
            for future in as_completed(futures):
                future.result()
    if args.phase in ("inference", "all"):
        for folder in (study.OUT / "vitied/tfidf_missing_D", study.OUT / "vitied/e5_missing_D", study.OUT / "tsinghua/tfidf_missing_B"):
            if (folder / "predictions.csv").exists():
                study.bootstrap(folder, args.bootstrap)
        matched_sensitivity(args.bootstrap)
    write_report()
    build_research_pdf()
    if args.phase == "all":
        (study.OUT / "SUITE_FINISHED.json").write_text(json.dumps({"status": "COMPLETE", "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2))


if __name__ == "__main__":
    main()
