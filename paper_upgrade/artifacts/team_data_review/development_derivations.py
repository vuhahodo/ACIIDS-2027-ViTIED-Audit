"""Read-only numerical checks for DEVELOPMENT_PLAN; no fitting or project imports.

Outputs are confined to this script's review directory. Existing evidence is read only.
"""
from pathlib import Path
import ast
import hashlib
import itertools
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import ndcg_score

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ART = ROOT / "paper_upgrade/artifacts"
pred_path = ART / "standard_ab_v2/e2_row_predictions.csv"
metric_path = ROOT / "paper_upgrade/benchmark_scripts/task_b70_standard_ab_audit.py"
source_paths = [pred_path, metric_path, ART / "inference_audit/contrast_estimands.csv",
                OUT / "VERIFY_G2_primary_draws.csv", ART / "standard_ab_v2/x2_contrasts.csv",
                ART / "standard_ab_v2/e3_duration.csv",
                ROOT / "paper_upgrade/aciids_lncs_draft/submission_v3.tex",
                ROOT / "paper_upgrade/aciids_lncs_draft/submission_v3.pdf"]
before = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
checks = []

# Extract only the two pure metric definitions; do not import the training pipeline.
tree = ast.parse(metric_path.read_text(encoding="utf-8"))
metric_names = {"compute_ndcg_top_k", "compute_precision_top_k"}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in metric_names]
assert len(nodes) == 2
namespace = {"np": np, "ndcg_score": ndcg_score}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(metric_path), "exec"), namespace)

all_rows = pd.read_csv(pred_path)
rows = all_rows[(all_rows.snapshot == "latest") & (all_rows.target == "y1")].copy()
assert not rows.duplicated(["seed", "vid_id"]).any()
assert np.isfinite(rows[["y_true", "pred_CatBoost_A", "pred_CatBoost_B", "pred_CatBoost_B_E5"]]).all().all()

# B1: estimands and previously saved, independently generated paired draws.
estimands = pd.read_csv(ART / "inference_audit/contrast_estimands.csv")
draws = pd.read_csv(OUT / "VERIFY_G2_primary_draws.csv")
estimand_out = []
for candidate, base in [("B", "A"), ("B_E5", "B")]:
    name = f"{candidate}_minus_{base}"
    pc, pb = f"pred_CatBoost_{candidate}", f"pred_CatBoost_{base}"
    original = spearmanr(rows.y_true, rows[pc]).statistic - spearmanr(rows.y_true, rows[pb]).statistic
    seed_mean = np.mean([spearmanr(g.y_true, g[pc]).statistic - spearmanr(g.y_true, g[pb]).statistic
                         for _, g in rows.groupby("seed")])
    ref = estimands[(estimands.model == "CatBoost") & (estimands.snapshot == "latest") &
                    (estimands.target == "y1") & (estimands.contrast == name)].iloc[0]
    vals = {"unresampled_pooled_delta": original, "diff_seed_means": seed_mean,
            "boot_mean_delta": draws[name].mean(), "ci_95_lower": draws[name].quantile(.025),
            "ci_95_upper": draws[name].quantile(.975), "bonf_ci_lower": draws[name].quantile(.0125),
            "bonf_ci_upper": draws[name].quantile(.9875)}
    for field, val in vals.items():
        checks.append({"check": name + "/" + field, "error": float(val-ref[field]),
                       "pass": bool(np.isclose(val, ref[field], atol=1e-12, rtol=0))})
    estimand_out.append({"contrast": name, **vals})

# B5: exact random expectations and finite-population variances, plus simulation.
random_out = []
rng = np.random.default_rng(20261027)
for seed, g in rows.groupby("seed"):
    y = g.y_true.to_numpy()
    n = len(y)
    k = max(1, int(np.ceil(.1*n)))
    gains = y-y.min()
    weights = 1/np.log2(np.arange(2, k+2))
    ideal = float(np.dot(np.sort(gains)[::-1][:k], weights))
    expected_p = k/n
    expected_ndcg = float(gains.mean()*weights.sum()/ideal) if ideal > 0 else 0.
    var_p = (n-k)**2/(n*n*(n-1))
    var_ndcg = float(gains.var()*(n*np.dot(weights, weights)-weights.sum()**2)/(n-1)/ideal**2)
    is_top = np.zeros(n, dtype=bool)
    is_top[np.argsort(y)[-k:]] = True
    samples = []
    for _ in range(5000):
        order = rng.choice(n, size=k, replace=False)
        samples.append((is_top[order].mean(), np.dot(gains[order], weights)/ideal))
    simulated = np.asarray(samples)
    for j, (expected, variance) in enumerate([(expected_p, var_p), (expected_ndcg, var_ndcg)]):
        z = (simulated[:, j].mean()-expected)/np.sqrt(variance/len(samples))
        checks.append({"check": f"random_MC/{seed}/{j}", "error": float(z), "pass": bool(abs(z)<5)})
    const_ndcg = namespace["compute_ndcg_top_k"](y, np.zeros(n))
    checks.append({"check": f"constant_NDCG/{seed}", "error": const_ndcg-expected_ndcg,
                   "pass": bool(np.isclose(const_ndcg, expected_ndcg, atol=1e-12))})
    rec = {"seed": int(seed), "n": n, "k": k, "expected_random_p10": expected_p,
           "expected_random_ndcg10": expected_ndcg, "random_p10_sd": np.sqrt(var_p),
           "random_ndcg10_sd": np.sqrt(var_ndcg), "mc_p10": simulated[:, 0].mean(),
           "mc_ndcg10": simulated[:, 1].mean(), "mc_draws": len(samples)}
    for budget in ["A", "B", "B_E5"]:
        p = g[f"pred_CatBoost_{budget}"].to_numpy()
        rec[f"p10_{budget}"] = namespace["compute_precision_top_k"](y, p)
        rec[f"ndcg10_{budget}"] = namespace["compute_ndcg_top_k"](y, p)
    random_out.append(rec)

# Exhaustive tiny example including target ties and a top-k boundary tie.
toy_y = np.array([0., 1., 1., 2., 2.])
toy_scores = []
for order in itertools.permutations(range(len(toy_y))):
    p = np.zeros(len(toy_y))
    p[list(order)] = np.arange(len(toy_y), 0, -1)
    toy_scores.append([namespace["compute_precision_top_k"](toy_y, p, .4),
                       namespace["compute_ndcg_top_k"](toy_y, p, .4)])
toy_scores = np.asarray(toy_scores)
toy_k = 2
toy_w = 1/np.log2(np.arange(2, toy_k+2))
toy_expected = [toy_k/len(toy_y), toy_y.mean()*toy_w.sum()/np.dot(np.sort(toy_y)[::-1][:toy_k], toy_w)]
checks.append({"check": "exhaustive_tied_target_random_metrics", "error": float(np.max(abs(toy_scores.mean(0)-toy_expected))),
               "pass": bool(np.allclose(toy_scores.mean(0), toy_expected, atol=1e-12))})

# B3: exact covariance decomposition of GLOBAL average ranks. No ICC substitution.
decomp_out = []
for label, g in [("pooled_appearances", rows), *[(str(s), f) for s, f in rows.groupby("seed")]]:
    for budget in ["A", "B", "B_E5"]:
        p = g[f"pred_CatBoost_{budget}"].to_numpy()
        z = pd.DataFrame({"c": g.user_name.to_numpy(), "u": rankdata(g.y_true), "v": rankdata(p)})
        means = z.groupby("c")[["u", "v"]].transform("mean")
        u, v = z.u.to_numpy(), z.v.to_numpy()
        ub, vb = means.u.to_numpy()-u.mean(), means.v.to_numpy()-v.mean()
        uw, vw = u-means.u.to_numpy(), v-means.v.to_numpy()
        denom = u.std()*v.std()
        between = float(np.mean(ub*vb)/denom)
        within = float(np.mean(uw*vw)/denom)
        rho = float(spearmanr(g.y_true, p).statistic)
        eta_y, eta_p = np.mean(ub**2)/u.var(), np.mean(vb**2)/v.var()
        centered_raw = g[["y_true", f"pred_CatBoost_{budget}"]]-g.groupby("user_name")[["y_true", f"pred_CatBoost_{budget}"]].transform("mean")
        rho_center_raw = float(spearmanr(centered_raw.iloc[:, 0], centered_raw.iloc[:, 1]).statistic)
        residual_rank_corr = float(np.corrcoef(uw, vw)[0, 1])
        checks.append({"check": f"rank_decomposition/{label}/{budget}", "error": between+within-rho,
                       "pass": bool(np.isclose(between+within, rho, atol=1e-12))})
        decomp_out.append({"evaluation": label, "budget": budget, "pooled_rho": rho,
                           "between_rank_component": between, "within_rank_component": within,
                           "eta_y_rank": eta_y, "eta_pred_rank": eta_p,
                           "between_bound": np.sqrt(eta_y*eta_p),
                           "creator_constant_predictor_bound": np.sqrt(eta_y),
                           "residual_global_rank_corr": residual_rank_corr,
                           "raw_centered_spearman": rho_center_raw})

# B2: a telescoping identity for the SAME score functional, no ratio-CI fabrication.
x2 = pd.read_csv(ART / "standard_ab_v2/x2_contrasts.csv")
e3 = pd.read_csv(ART / "standard_ab_v2/e3_duration.csv")
duration_out = []
for budget in ["A", "B", "B_E5"]:
    x = x2[(x2.budget == budget) & (x2.metric == "pooled_rho")]
    indicator = x[x.contrast == "value_dropped_keepflag_minus_drop"].iloc[0]
    value = x[x.contrast == "flag_minus_value_dropped_keepflag"].iloc[0]
    total = e3[(e3.budget == budget) & (e3.contrast == "flag_minus_drop")].iloc[0]
    err = indicator.bootstrap_mean_delta+value.bootstrap_mean_delta-total.mean_delta
    checks.append({"check": "duration_bootstrap_mean_identity/"+budget, "error": err,
                   "pass": bool(np.isclose(err, 0, atol=1e-12))})
    duration_out.append({"budget": budget, "indicator_component_boot_mean": indicator.bootstrap_mean_delta,
                         "value_component_boot_mean": value.bootstrap_mean_delta, "total_boot_mean": total.mean_delta,
                         "ratio_of_bootstrap_means_NOT_mean_ratio": indicator.bootstrap_mean_delta/total.mean_delta,
                         "share_interval": "UNVERIFIED: joint arm predictions/draws not retained in standard_ab_v2"})

# B4: exhaustive finite-history ranges and tie symmetry; no TIDES implementation assumed.
bs_out = []
for h in [1, 5, 20, 40]:
    vals = np.array([[100*(1+l+.5*e)/(h+1), 100*(l+.5*e+.5)/(h+1), 100*(l+.5*e)/h]
                     for l in range(h+1) for e in range(h-l+1)])
    exact_bounds = np.array([[100/(h+1), 50/(h+1), 0], [100, 100-50/(h+1), 100]])
    checks.append({"check": "BS_bounds/"+str(h), "error": float(np.max(abs(np.array([vals.min(0), vals.max(0)])-exact_bounds))),
                   "pass": bool(np.allclose(np.array([vals.min(0), vals.max(0)]), exact_bounds))})
    bs_out.append({"H": h, "old_min": vals[:, 0].min(), "old_max": vals[:, 0].max(),
                   "mid_min": vals[:, 1].min(), "mid_max": vals[:, 1].max(),
                   "old_all_tied": 100*(1+.5*h)/(h+1), "mid_all_tied": 50.,
                   "old_minus_mid": 50/(h+1)})
# At H=20,L=10,E=0 old=52.38, mid=50; H=40,L=20,E=1 old=52.439, mid=51.220.
# Exhaustive search finds a strict ordering reversal across history lengths.
states = [(h,l,e,100*(1+l+.5*e)/(h+1),100*(l+.5*e+.5)/(h+1))
          for h in [20,40] for l in range(h+1) for e in range(h-l+1)]
reversal = next((a,b) for a in states if a[0]==20 for b in states if b[0]==40
                if (a[3]-b[3])*(a[4]-b[4]) < -1e-10)
# Pairwise loss is invariant to a shared creator intercept; interactions need not be.
scores = np.array([-.5, .2, .8])
pairs = [(0,1), (0,2), (1,2)]
loss = np.mean([np.logaddexp(0, scores[i]-scores[j]) for i,j in pairs])
shifted = scores+123.
loss_shifted = np.mean([np.logaddexp(0, shifted[i]-shifted[j]) for i,j in pairs])
checks.append({"check": "pairwise_loss_creator_intercept_invariance", "error": float(loss_shifted-loss),
               "pass": bool(np.isclose(loss, loss_shifted, atol=1e-12))})

for file_name, table in [("development_estimands.csv", estimand_out),
                         ("development_random_baselines.csv", random_out),
                         ("development_rank_decomposition.csv", decomp_out),
                         ("development_duration_decomposition.csv", duration_out),
                         ("development_breakout_ranges.csv", bs_out)]:
    pd.DataFrame(table).to_csv(OUT/file_name, index=False)
after = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
assert before == after
checks.append({"check": "all_read_sources_unchanged", "error": 0., "pass": before==after})
pd.DataFrame(checks).to_csv(OUT/"development_formula_checks.csv", index=False)
summary = {"checks": len(checks), "failures": sum(not x["pass"] for x in checks),
           "n_appearances": len(rows), "n_creators": rows.user_name.nunique(),
           "n_distinct_posts": rows.vid_id.nunique(),
           "random_expectation_means": pd.DataFrame(random_out)[["expected_random_p10", "expected_random_ndcg10"]].mean().to_dict(),
           "breakout_order_reversal_H_L_E_old_mid": reversal, "guard_hashes": before,
           "scope": "Saved predictions and synthetic arithmetic only. No model training or manuscript edits."}
(OUT/"development_derivation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="guard_hashes"}, indent=2))
print(pd.DataFrame(decomp_out).query("evaluation == 'pooled_appearances'").to_string(index=False))
print(pd.DataFrame(duration_out).to_string(index=False))
assert summary["failures"] == 0
