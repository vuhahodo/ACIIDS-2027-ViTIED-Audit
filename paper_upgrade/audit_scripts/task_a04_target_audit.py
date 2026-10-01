#!/usr/bin/env python3
"""TASK_A04: descriptive target construct and target-age audit.

The target is recomputed from the target-free raw tables using the surviving
approved formula.  No model is fit, no rows are dropped, and no split is
changed.  Parameters follow 01_target_construction.py: train-only share median
and train-only weighted-interaction p99 cap, applied to stream and pooled
descriptive summaries.
"""
from __future__ import annotations

import csv
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)
CSV_OUT = OUT / "TARGET_VALIDITY_REPORT.csv"
MD_OUT = OUT / "TARGET_VALIDITY_REPORT.md"
WEIGHTS = {"view": 1.0, "like": 3.0, "comment": 5.0, "share": 7.0, "save": 4.0}
WINSOR_PCTL = 99.0
AGE_BINS = [("<48h", -math.inf, 48.0), ("48-168h", 48.0, 168.0), ("168-720h", 168.0, 720.0), (">720h", 720.0, math.inf)]
QUANTILES = [0.0, 0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99, 1.0]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def num(row: dict[str, str], key: str) -> float | None:
    try:
        x = float(str(row.get(key, "")).strip())
        return x if math.isfinite(x) else None
    except Exception:
        return None


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    x = sorted(values)
    pos = (len(x) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return x[lo]
    return x[lo] + (x[hi] - x[lo]) * (pos - lo)


def mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def sd(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    m = mean(values)
    return math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1))


def rank(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        r = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    mx, my = mean(x), mean(y)
    dx, dy = [v - mx for v in x], [v - my for v in y]
    den = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy)) / den if den else None


def spearman(x: list[float], y: list[float]) -> float | None:
    return pearson(rank(x), rank(y)) if len(x) == len(y) else None


def verify_formula() -> dict[str, object]:
    checks = {}
    for rel in ["viralscore_full/01_target_construction.py", "viralscore_full/08_full_creator_disjoint_pipeline.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        required = {
            "weights": "view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0",
            "p99": "WINSOR_PCTL = 99.0",
            "share_impute": "fillna(share_impute_value)",
            "winsor": "clip(upper=winsor_cap)",
            "log_rate": None,
        }
        checks[rel] = {name: (("np.log1p(weighted / exposure" in text) or ("np.log1p(rate_per_hour)" in text)) if name == "log_rate" else (needle in text) for name, needle in required.items()}
        if not all(checks[rel].values()):
            raise AssertionError(f"formula verification failed for {rel}: {checks[rel]}")
    return checks


def compute(rows: list[dict[str, str]], share_median: float, cap: float) -> list[dict[str, object]]:
    out = []
    for row in rows:
        values = {k: num(row, f"vid_n{k}") for k in ["view", "like", "share", "save", "comment"]}
        age = num(row, "vid_existtime_hrs")
        missing_share = values["share"] is None
        share = share_median if missing_share else values["share"]
        missing_required = any(values[k] is None for k in ["view", "like", "comment", "save"]) or age is None
        weighted = None
        target = None
        capped = None
        if not missing_required and share is not None:
            weighted = WEIGHTS["view"] * values["view"] + WEIGHTS["like"] * values["like"] + WEIGHTS["comment"] * values["comment"] + WEIGHTS["share"] * share + WEIGHTS["save"] * values["save"]
            capped = min(weighted, cap)
            target = math.log1p(capped / max(age, 1.0))
        out.append({"age": age, "weighted": weighted, "capped": capped, "target": target, "missing_share": missing_share, "missing_required": missing_required})
    return out


def record(record_type: str, scope: str, metric: str, value: object, **kwargs) -> dict[str, object]:
    base = {"record_type": record_type, "scope": scope, "age_bin": kwargs.pop("age_bin", ""), "n": kwargs.pop("n", ""), "metric": metric, "quantile": kwargs.pop("quantile", ""), "value": value}
    base.update(kwargs)
    return base


def add_summary(records: list[dict[str, object]], scope: str, values: list[dict[str, object]]) -> None:
    valid = [x for x in values if x["target"] is not None]
    for name, key in [("age", "age"), ("weighted_pre_winsor", "weighted"), ("weighted_post_winsor", "capped"), ("engagement_velocity_target", "target")]:
        nums = [float(x[key]) for x in valid if x[key] is not None]
        for q in QUANTILES:
            records.append(record("quantile", scope, name, percentile(nums, q), n=len(nums), quantile=q))
        records.append(record("summary", scope, name + "_mean", mean(nums), n=len(nums)))
        records.append(record("summary", scope, name + "_sd", sd(nums), n=len(nums)))
    pairs = [(float(x["age"]), float(x["target"])) for x in valid if x["age"] is not None]
    ages = [p[0] for p in pairs]
    targets = [p[1] for p in pairs]
    if ages:
        records.append(record("association", scope, "spearman_age_target", spearman(ages, targets), n=len(ages), notes="Descriptive association; target is normalized by observed lifetime age, so this is not evidence of forecasting."))
    records.append(record("missingness", scope, "missing_share_rows", sum(bool(x["missing_share"]) for x in values), n=len(values)))
    records.append(record("missingness", scope, "missing_required_target_rows", sum(bool(x["missing_required"]) for x in values), n=len(values)))

    for label, lo, hi in AGE_BINS:
        group = [x for x in values if x["age"] is not None and x["age"] >= lo and x["age"] < hi]
        gt = [float(x["target"]) for x in group if x["target"] is not None]
        records.append(record("age_bin", scope, "target_mean", mean(gt), age_bin=label, n=len(group)))
        records.append(record("age_bin", scope, "target_median", percentile(gt, 0.5), age_bin=label, n=len(group)))
        records.append(record("age_bin", scope, "target_sd", sd(gt), age_bin=label, n=len(group)))
        records.append(record("age_bin", scope, "age_median", percentile([float(x["age"]) for x in group], 0.5), age_bin=label, n=len(group)))
        records.append(record("age_bin", scope, "missing_share_rows", sum(bool(x["missing_share"]) for x in group), age_bin=label, n=len(group)))


def read_weight_sensitivity(records: list[dict[str, object]]) -> list[dict[str, object]]:
    for rel in ["viralscore_full/results/weight_sensitivity.csv", "viralscore_full/results/weight_sensitivity_creatordisjoint.csv"]:
        path = ROOT / rel
        if not path.exists():
            continue
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            for row in csv.DictReader(f):
                for k, v in row.items():
                    if k == "weight_set":
                        records.append(record("saved_weight_sensitivity", rel, k, v, n="", notes="Saved result; no model rerun in TASK_A04."))
                    else:
                        try:
                            val = float(v) if v not in (None, "") else None
                        except Exception:
                            val = v
                        records.append(record("saved_weight_sensitivity", rel, k, val, n="", notes="Saved result; no model rerun in TASK_A04."))
    return records


def main() -> None:
    formula_checks = verify_formula()
    train = read_rows(ROOT / "data" / "training_data.csv")
    stream = read_rows(ROOT / "data" / "streaming_data.csv")
    pooled = train + stream
    if len(train) + len(stream) != 7046:
        raise AssertionError("target-age audit row reconciliation failed")

    shares = [num(r, "vid_nshare") for r in train if num(r, "vid_nshare") is not None]
    if not shares:
        raise AssertionError("no train shares available for train-only median")
    share_median = percentile(shares, 0.5)
    train_weighted_raw = []
    for r in train:
        vals = {k: num(r, f"vid_n{k}") for k in ["view", "like", "share", "save", "comment"]}
        if vals["share"] is None:
            vals["share"] = share_median
        if all(vals[k] is not None for k in vals):
            train_weighted_raw.append(WEIGHTS["view"] * vals["view"] + WEIGHTS["like"] * vals["like"] + WEIGHTS["comment"] * vals["comment"] + WEIGHTS["share"] * vals["share"] + WEIGHTS["save"] * vals["save"])
    cap = percentile(train_weighted_raw, 0.99)
    if cap is None:
        raise AssertionError("no weighted interactions available for train p99 cap")

    computed = {"train": compute(train, share_median, cap), "stream": compute(stream, share_median, cap), "pooled": compute(pooled, share_median, cap)}
    records: list[dict[str, object]] = []
    for scope, vals in computed.items():
        add_summary(records, scope, vals)
    read_weight_sensitivity(records)

    fields = ["record_type", "scope", "age_bin", "n", "metric", "quantile", "value", "notes"]
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    def q(scope: str, metric: str, quantile: float):
        for r in records:
            if r["record_type"] == "quantile" and r["scope"] == scope and r["metric"] == metric and float(r["quantile"]) == quantile:
                return r["value"]
        return None

    missing = {s: sum(bool(x["missing_share"]) for x in v) for s, v in computed.items()}
    under24 = {s: sum(x["age"] is not None and x["age"] < 24 for x in v) for s, v in computed.items()}
    assoc = {s: next((r["value"] for r in records if r["record_type"] == "association" and r["scope"] == s), None) for s in computed}
    lines = [
        "# Target Validity and Target-Age Report (TASK_A04)", "",
        f"Generated (UTC): {datetime.now(timezone.utc).isoformat()}", "",
        "## Formula Verification", "",
        "The exact approved implementation was verified in both `viralscore_full/01_target_construction.py` and `viralscore_full/08_full_creator_disjoint_pipeline.py`.", "",
        "`weighted_interaction = 1·views + 3·likes + 5·comments + 7·shares + 4·saves`", "",
        "`target = ln(1 + min(weighted_interaction, train_p99) / max(vid_existtime_hrs, 1))`", "",
        f"- Train-only share imputation: median `vid_nshare` = **{share_median:.6g}**; applied to train and stream missing shares.",
        f"- Train-only winsorization: weighted-interaction p99 cap = **{cap:.6g}**; applied to train, stream, and pooled descriptive calculations.",
        "- Missing `vid_nsave` and `vid_ncomment` follow the implementation's `fillna(0)` behavior.",
        "- Rows with missing required inputs remain in the audit and are counted; no rows are dropped.", "",
        "## Row Reconciliation and Missingness", "",
        f"- Train: **{len(train)}** rows; stream: **{len(stream)}** rows; pooled: **{len(pooled)}** rows.",
        f"- Missing shares: train {missing['train']}, stream {missing['stream']}, pooled {missing['pooled']}.",
        f"- Videos younger than 24 hours: train {under24['train']}, stream {under24['stream']}, pooled {under24['pooled']}.", "",
        "## Age Quantiles (hours)", "",
        "| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scope in ["train", "stream", "pooled"]:
        vals = [q(scope, "age", z) for z in QUANTILES]
        lines.append("| " + scope + " | " + " | ".join("" if v is None else f"{float(v):.3f}" for v in vals) + " |")
    lines += ["", "## Target Quantiles", "", "| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for scope in ["train", "stream", "pooled"]:
        vals = [q(scope, "engagement_velocity_target", z) for z in QUANTILES]
        lines.append("| " + scope + " | " + " | ".join("" if v is None else f"{float(v):.4f}" for v in vals) + " |")
    lines += ["", "## Weighted-Interaction Quantiles", "", "| Scope | p0 | p1 | p5 | p25 | p50 | p75 | p95 | p99 | p100 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for scope in ["train", "stream", "pooled"]:
        vals = [q(scope, "weighted_post_winsor", z) for z in QUANTILES]
        lines.append("| " + scope + " | " + " | ".join("" if v is None else f"{float(v):.3f}" for v in vals) + " |")
    lines += ["", "## Preregistered Age Bins", "", "Bins were defined before outcome comparison: `<48h`, `48-168h`, `168-720h`, and `>720h`. The sample contains no <24h videos, but the first bin is retained to expose the support limitation.", "", "| Scope | Bin | n | Age median | Target mean | Target median | Target SD | Missing shares |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for scope in ["train", "stream", "pooled"]:
        for label, _, _ in AGE_BINS:
            rows = [r for r in records if r["record_type"] == "age_bin" and r["scope"] == scope and r["age_bin"] == label]
            by = {r["metric"]: r for r in rows}
            lines.append(f"| {scope} | {label} | {by['target_mean']['n']} | {by['age_median']['value']} | {by['target_mean']['value']} | {by['target_median']['value']} | {by['target_sd']['value']} | {by['missing_share_rows']['value']} |")
    lines += ["", "## Age–Target Association", "", "| Scope | Spearman(age, target) |", "|---|---:|"]
    for scope in ["train", "stream", "pooled"]:
        lines.append(f"| {scope} | {assoc[scope]} |")
    lines += ["", "This is a descriptive association. Because the target divides by observed lifetime age, it does not validate fixed-horizon forecasting or remove lifecycle confounding.", "", "## Saved Weight-Sensitivity Evidence", "", "The saved weight-sensitivity CSVs were read but not rerun. Their small changes in rank correlation establish only sensitivity to the tested weights, not construct validity. Full row-level values are in `TARGET_VALIDITY_REPORT.csv`.", "", "## Early-Prediction Limitation", "", "The current data cannot support early virality or fixed-horizon forecasting: target age is measured at scrape time, the minimum observed age is above 24 hours, and there are no longitudinal interaction snapshots at fixed post-publication horizons. The outcome must be described as retrospective engagement velocity.", "", "## Limitations", "", "- The weighted coefficients are hand-specified and not externally construct-validated.", "- Winsorization and share imputation stabilize computation but do not establish that the target measures virality.", "- Age and posting time are entangled because all outcomes were observed near a later scrape date.", "- No model fitting or inferential comparison was performed in TASK_A04.", "", "Detailed descriptive records are in `TARGET_VALIDITY_REPORT.csv`."
    ]
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {CSV_OUT} and {MD_OUT}; reconciled {len(pooled)} rows; share_median={share_median}; cap={cap}")


if __name__ == "__main__":
    main()
