"""Exact and seeded random references for the existing min-shifted linear-gain metrics."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from task_b90_formula_checks import load_primary, OUT


def random_expectations(y, q=.1):
    y = np.asarray(y, dtype=float)
    if y.ndim != 1 or not len(y) or not np.isfinite(y).all() or not 0 < q <= 1:
        raise ValueError("Finite nonempty labels and q in (0,1] required")
    n = len(y)
    k = max(1, int(np.ceil(q*n)))
    gain = y-y.min()
    w = 1/np.log2(np.arange(2, k+2))
    ideal = float(np.dot(np.sort(gain)[::-1][:k], w))
    ndcg = float(gain.mean()*w.sum()/ideal) if ideal > 0 else 0.
    var_p = (n-k)**2/(n*n*(n-1)) if n > 1 else 0.
    var_n = float(gain.var()*(n*np.dot(w, w)-w.sum()**2)/(n-1)/ideal**2) if n > 1 and ideal > 0 else 0.
    return {"n": n, "k": k, "precision": k/n, "ndcg": ndcg,
            "precision_variance": var_p, "ndcg_variance": var_n}


def random_simulation(y, q=.1, draws=5000, seed=20261027):
    y = np.asarray(y, dtype=float)
    exact = random_expectations(y, q)
    n, k = exact["n"], exact["k"]
    gain = y-y.min()
    w = 1/np.log2(np.arange(2, k+2))
    ideal = float(np.dot(np.sort(gain)[::-1][:k], w))
    target_top = np.zeros(n, dtype=bool)
    target_top[np.argsort(y)[-k:]] = True
    rng = np.random.default_rng(seed)
    result = []
    for _ in range(draws):
        order = rng.choice(n, k, replace=False)
        result.append([float(target_top[order].mean()),
                       float(np.dot(gain[order], w)/ideal) if ideal > 0 else 0.])
    return np.asarray(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(OUT.resolve()):
        raise ValueError("Outputs must remain under formulas_v4")
    output.mkdir(parents=True, exist_ok=True)
    result = []
    for seed, frame in load_primary().groupby("seed"):
        exact = random_expectations(frame.y_true)
        random_seed = 20261027+int(seed)
        simulated = random_simulation(frame.y_true, seed=random_seed)
        row = {"seed": int(seed), **exact, "simulation_seed": random_seed, "draws": len(simulated)}
        for j, metric in enumerate(["precision", "ndcg"]):
            row["simulation_"+metric] = simulated[:, j].mean()
            se = np.sqrt(exact[metric+"_variance"]/len(simulated))
            row["mc_z_"+metric] = (simulated[:, j].mean()-exact[metric])/se if se else 0.
            if abs(row["mc_z_"+metric]) >= 5:
                raise AssertionError("Simulation disagrees with exact expectation")
        result.append(row)
    frame = pd.DataFrame(result)
    summary = pd.DataFrame([{"population": "primary_five_split_mean", "metric": metric,
                             "expectation": frame[metric].mean(),
                             "simulation_mean": frame["simulation_"+metric].mean()}
                            for metric in ["precision", "ndcg"]])
    for name in ["random_by_seed.csv", "random_summary.csv"]:
        if (output/name).exists():
            raise FileExistsError(output/name)
    frame.to_csv(output/"random_by_seed.csv", index=False)
    summary.to_csv(output/"random_summary.csv", index=False)
    print(json.dumps(summary.to_dict("records")))


if __name__ == "__main__":
    main()
