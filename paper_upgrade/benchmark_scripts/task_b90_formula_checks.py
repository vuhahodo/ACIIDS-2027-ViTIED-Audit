"""Saved-prediction formula audit for v4; no training, imports of pipelines, or overwrites."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade/artifacts"
OUT = ART / "formulas_v4"
SEEDS = [42, 123, 456, 789, 1010]


def load_primary(path=ART / "standard_ab_v2/e2_row_predictions.csv"):
    data = pd.read_csv(path)
    data = data[(data.snapshot == "latest") & (data.target == "y1")].copy()
    cols = ["y_true", "pred_CatBoost_A", "pred_CatBoost_B", "pred_CatBoost_B_E5"]
    if data.empty or data.duplicated(["seed", "vid_id"]).any():
        raise ValueError("Empty or duplicate seed/post appearances")
    if sorted(data.seed.unique()) != sorted(SEEDS) or not np.isfinite(data[cols]).all().all():
        raise ValueError("Unexpected seeds or non-finite primary predictions")
    return data


def pooled_contrast(frame, candidate, base):
    return float(spearmanr(frame.y_true, frame[candidate]).statistic
                 - spearmanr(frame.y_true, frame[base]).statistic)


def seed_contrast(frame, candidate, base):
    return float(np.mean([pooled_contrast(g, candidate, base) for _, g in frame.groupby("seed")]))


def percentile_interval(draws, alpha=.05, family_size=1):
    values = np.asarray(draws, dtype=float)
    if not np.isfinite(values).all() or not len(values) or not 0 < alpha < 1 or family_size < 1:
        raise ValueError("Undefined draws or invalid interval specification")
    tail = alpha/(2*family_size)
    return np.quantile(values, [tail, 1-tail])


def creator_draws(frame, n_boot=2000, random_seed=42):
    """Same creator resamples for both primary contrasts; retain all seed appearances."""
    creators = pd.unique(frame.user_name)
    blocks = [np.flatnonzero(frame.user_name.to_numpy() == c) for c in creators]
    arr = frame[["y_true", "pred_CatBoost_A", "pred_CatBoost_B", "pred_CatBoost_B_E5"]].to_numpy(float)
    rng = np.random.RandomState(random_seed)
    draws = []
    for _ in range(n_boot):
        ix = np.concatenate([blocks[j] for j in rng.choice(len(blocks), len(blocks), replace=True)])
        rho = spearmanr(arr[ix], axis=0).statistic[0, 1:]
        draws.append([rho[1]-rho[0], rho[2]-rho[1]])
    return pd.DataFrame(draws, columns=["B_minus_A", "B_E5_minus_B"])


def rank_components(y, prediction, creators):
    """Population-moment identity on global midranks; not raw-centered Spearman."""
    data = pd.DataFrame({"creator": np.asarray(creators), "u": rankdata(y), "v": rankdata(prediction)})
    means = data.groupby("creator")[["u", "v"]].transform("mean")
    u, v = data.u.to_numpy(), data.v.to_numpy()
    denom = u.std()*v.std()
    if denom == 0:
        raise ValueError("Global correlation is undefined")
    ub, vb = means.u.to_numpy()-u.mean(), means.v.to_numpy()-v.mean()
    uw, vw = u-means.u.to_numpy(), v-means.v.to_numpy()
    between = float(np.mean(ub*vb)/denom)
    within = float(np.mean(uw*vw)/denom)
    eta_y = float(np.mean(ub**2)/u.var())
    eta_pred = float(np.mean(vb**2)/v.var())
    return {"rho": float(spearmanr(y, prediction).statistic), "between_component": between,
            "within_component": within, "eta_y": eta_y, "eta_pred": eta_pred,
            "between_bound": float(np.sqrt(eta_y*eta_pred))}


def duration_components(x2, e3):
    result = []
    for budget in ["A", "B", "B_E5"]:
        sub = x2[(x2.budget == budget) & (x2.metric == "pooled_rho")]
        for part, contrast in [("indicator", "value_dropped_keepflag_minus_drop"),
                               ("value", "flag_minus_value_dropped_keepflag")]:
            selected = sub[sub.contrast == contrast]
            if len(selected) != 1:
                raise ValueError("Non-unique duration contrast")
            row = selected.iloc[0]
            result.append({"budget": budget, "part": part,
                           "bootstrap_mean": row.bootstrap_mean_delta,
                           "ci_lower": row.ci_95_lower, "ci_upper": row.ci_95_upper})
        selected = e3[(e3.budget == budget) & (e3.contrast == "flag_minus_drop")]
        if len(selected) != 1:
            raise ValueError("Non-unique total duration contrast")
        row = selected.iloc[0]
        result.append({"budget": budget, "part": "total", "bootstrap_mean": row.mean_delta,
                       "ci_lower": row.ci_95_lower, "ci_upper": row.ci_95_upper})
    return pd.DataFrame(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(OUT.resolve()):
        raise ValueError("Outputs must remain under formulas_v4")
    output.mkdir(parents=True, exist_ok=True)
    data = load_primary()
    draws = creator_draws(data)
    rows = []
    for cand, base in [("B", "A"), ("B_E5", "B")]:
        contrast = f"{cand}_minus_{base}"
        pc, pb = f"pred_CatBoost_{cand}", f"pred_CatBoost_{base}"
        lo, hi = percentile_interval(draws[contrast])
        blo, bhi = percentile_interval(draws[contrast], family_size=2)
        rows.append({"contrast": contrast, "original": pooled_contrast(data, pc, pb),
                     "seed_mean": seed_contrast(data, pc, pb), "bootstrap_mean": draws[contrast].mean(),
                     "ci_lower": lo, "ci_upper": hi, "adjusted_lower": blo, "adjusted_upper": bhi})
    rank_rows = []
    for label, g in [("pooled", data), *[(str(s), f) for s, f in data.groupby("seed")]]:
        for budget in ["A", "B", "B_E5"]:
            rank_rows.append({"evaluation": label, "budget": budget,
                              **rank_components(g.y_true, g[f"pred_CatBoost_{budget}"], g.user_name)})
    ranks = pd.DataFrame(rank_rows)
    pooled = ranks[ranks.evaluation == "pooled"].set_index("budget")
    rank_contrasts = []
    for cand, base in [("B", "A"), ("B_E5", "B")]:
        rank_contrasts.append({"contrast": f"{cand}_minus_{base}",
                               **{col: pooled.loc[cand, col]-pooled.loc[base, col]
                                  for col in ["rho", "between_component", "within_component"]}})
    durations = duration_components(pd.read_csv(ART/"standard_ab_v2/x2_contrasts.csv"),
                                    pd.read_csv(ART/"standard_ab_v2/e3_duration.csv"))
    for budget, group in durations.groupby("budget"):
        vals = group.set_index("part").bootstrap_mean
        if not np.isclose(vals.indicator+vals.value, vals.total, atol=1e-12, rtol=0):
            raise AssertionError("Duration telescoping failed: "+budget)
    if not np.allclose(ranks.rho, ranks.between_component+ranks.within_component, atol=1e-12, rtol=0):
        raise AssertionError("Global-rank identity failed")
    products = {"estimands.csv": pd.DataFrame(rows), "primary_bootstrap_draws.csv": draws,
                "rank_components.csv": ranks, "rank_contrasts.csv": pd.DataFrame(rank_contrasts),
                "duration_components.csv": durations}
    for name in products:
        if (output/name).exists():
            raise FileExistsError(output/name)
    for name, table in products.items():
        table.to_csv(output/name, index=False)
    print(json.dumps({"appearances": len(data), "creators": data.user_name.nunique(),
                      "posts": data.vid_id.nunique(), "draws": len(draws),
                      "products": list(products), "share_ci": "UNVERIFIED: no retained joint duration-arm draws"}))


if __name__ == "__main__":
    main()
