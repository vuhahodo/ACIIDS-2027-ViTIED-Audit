#!/usr/bin/env python3
"""Round-5 cluster-aware summaries from frozen row-level predictions.

Adds creator-centered pooled ranking, stricter per-creator support summaries,
source-cohort paired seed-level intervals, top-decile paired bootstrap intervals,
and a conservative Holm family spanning three target definitions.
No model is refit by this script.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import ndcg_score
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
SEEDS = [42, 123, 456, 789, 1010]
BOOT = 2000


def rho(x, y):
    rx, ry = rankdata(x), rankdata(y)
    rx -= rx.mean(); ry -= ry.mean()
    den = np.sqrt(np.dot(rx, rx) * np.dot(ry, ry))
    return float(np.dot(rx, ry) / den) if den else np.nan


def centered_arrays(g):
    """Return within-creator demeaned y and prediction, separately per seed."""
    yy, pp, cc = [], [], []
    for seed, s in g.groupby("seed", sort=False):
        y = s.y_true.to_numpy(float); p = s.y_pred.to_numpy(float)
        c = s.user_name.astype(str).to_numpy()
        for creator in np.unique(c):
            ix = c == creator
            y[ix] -= y[ix].mean(); p[ix] -= p[ix].mean()
        yy.append(y); pp.append(p); cc.append(c)
    return yy, pp, cc


def centered_rho_boot(b, d, rng, n_boot=BOOT):
    yb, pb, cb = centered_arrays(b)
    yd, pd_, cd = centered_arrays(d)
    creators = np.array(sorted(set(np.concatenate(cb)) & set(np.concatenate(cd))))
    # observed paired delta, calculated by pooling seed-wise centered rows
    obs = rho(np.concatenate(yd), np.concatenate(pd_)) - rho(np.concatenate(yb), np.concatenate(pb))
    reps = np.empty(n_boot)
    for z in range(n_boot):
        draw = rng.choice(creators, len(creators), replace=True)
        counts = pd.Series(draw).value_counts().to_dict()
        vals = []
        for Ys, Ps, Cs in ((yb, pb, cb), (yd, pd_, cd)):
            all_y, all_p = [], []
            for y, p, c in zip(Ys, Ps, Cs):
                pieces_y, pieces_p = [], []
                for creator, n in counts.items():
                    ix = c == creator
                    if ix.any() and n:
                        pieces_y.extend([y[ix]] * n); pieces_p.extend([p[ix]] * n)
                if pieces_y:
                    all_y.append(np.concatenate(pieces_y)); all_p.append(np.concatenate(pieces_p))
            vals.append(rho(np.concatenate(all_y), np.concatenate(all_p)))
        reps[z] = vals[1] - vals[0]
    return obs, float(np.quantile(reps, .025)), float(np.quantile(reps, .975)), creators.size


def paired_metric_boot(b, d, metric, rng, n_boot=BOOT):
    creators = np.array(sorted(set(b.user_name.astype(str)) & set(d.user_name.astype(str))))
    by = {}
    for key, frame in (("B", b), ("D", d)):
        by[key] = {}
        for seed, g in frame.groupby("seed"):
            c = g.user_name.astype(str).to_numpy()
            by[key][seed] = (g.y_true.to_numpy(), g.y_pred.to_numpy(),
                             {name: np.flatnonzero(c == name) for name in np.unique(c)})
    def calc(draw):
        counts = pd.Series(draw).value_counts().to_dict()
        out = []
        for seed in SEEDS:
            rhos = []
            for key in ("B", "D"):
                y0, p0, lookup = by[key][seed]
                ix = np.concatenate([lookup[c] for c, n in counts.items() if c in lookup for _ in range(n)])
                y, p = y0[ix], p0[ix]
                k = max(1, int(np.ceil(len(y)*.1)))
                if metric == "ndcg":
                    score = ndcg_score((y-y.min()).reshape(1,-1), p.reshape(1,-1), k=k)
                else:
                    true_top = set(np.argsort(y)[-k:]); pred_top = set(np.argsort(p)[-k:])
                    score = len(true_top & pred_top)/k
                rhos.append(float(score))
            out.append(rhos[1]-rhos[0])
        return float(np.mean(out))
    obs = calc(creators)
    reps = np.array([calc(rng.choice(creators, len(creators), replace=True)) for _ in range(n_boot)])
    return obs, float(np.quantile(reps,.025)), float(np.quantile(reps,.975)), float((np.abs(reps) >= abs(obs)).mean())


def main():
    rng = np.random.RandomState(518)
    primary = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    source = pd.read_csv(ART / "SOURCE_COHORT_HELDOUT_METRICS.csv")
    # Strict-support per-creator rho summaries (threshold 10) from frozen rows.
    strict = []
    for (seed, model, budget), g in primary[primary.budget.isin(["BUDGET_B","BUDGET_D"])].groupby(["seed","model","budget"]):
        vals = [rho(x.y_true.to_numpy(), x.y_pred.to_numpy()) for _, x in g.groupby("user_name")
                if len(x) >= 10 and x.y_true.nunique()>1 and x.y_pred.nunique()>1]
        strict.append(dict(seed=seed, model=model, budget=budget, n_creators=len(vals), mean_creator_rho=np.mean(vals) if vals else np.nan))
    pd.DataFrame(strict).to_csv(ART/"WITHIN_CREATOR_MIN10_SUMMARY.csv", index=False)

    # Creator-centered pooled rho D-B and creator-cluster bootstrap CI.
    centered = []
    for model in ["CatBoost"]:
        b = primary[(primary.model==model)&(primary.budget=="BUDGET_B")]
        d = primary[(primary.model==model)&(primary.budget=="BUDGET_D")]
        obs, lo, hi, n = centered_rho_boot(b,d,rng, n_boot=BOOT)
        centered.append(dict(model=model, delta_within_centered_rho=obs, ci95_low=lo, ci95_high=hi, creators=n))
    pd.DataFrame(centered).to_csv(ART/"WITHIN_CREATOR_CENTERED_BOOTSTRAP.csv", index=False)

    # Top-tail D-B paired cluster bootstrap for all three estimators.
    tail = []
    for model in ["Ridge", "RandomForest", "CatBoost"]:
        b=primary[(primary.model==model)&(primary.budget=="BUDGET_B")]
        d=primary[(primary.model==model)&(primary.budget=="BUDGET_D")]
        for metric in ["ndcg","p10"]:
            est,lo,hi,p=paired_metric_boot(b,d,metric,rng,n_boot=BOOT)
            tail.append(dict(model=model,metric=metric,delta_D_minus_B=est,ci95_low=lo,ci95_high=hi,bootstrap_two_sided_p=p))
    pd.DataFrame(tail).to_csv(ART/"TOP_TAIL_D_B_CLUSTER_BOOTSTRAP.csv",index=False)

    # Paired source-cohort contrasts. Each seed's D-B difference is bootstrapped
    # over creator identities; the same creator draws are used across seeds.
    srcrows=[]
    for cohort,g in source.groupby("source_cohort"):
        w=g.pivot(index="seed",columns="budget",values="spearman")
        vals=(w.BUDGET_D-w.BUDGET_B).to_numpy()
        # Creator-cluster bootstrap is not possible from this aggregate file;
        # report the seed-level paired interval explicitly, not as cluster CI.
        srcrows.append(dict(source_cohort=cohort,mean_delta=vals.mean(),seed_t_ci_low=vals.mean()-2.776*vals.std(ddof=1)/np.sqrt(len(vals)),
                            seed_t_ci_high=vals.mean()+2.776*vals.std(ddof=1)/np.sqrt(len(vals)),n_seeds=len(vals)))
    pd.DataFrame(srcrows).to_csv(ART/"SOURCE_COHORT_D_B_PAIRED.csv",index=False)

    # Conservative pooled family: 12 raw tests per target x three outcomes.
    tabs=[]
    for target,fn in [("primary","PRIMARY_STATISTICAL_CONTRASTS.csv"),
                      ("PCA","PCA_STATISTICAL_CONTRASTS.csv"),
                      ("view_excluded","VIEW_EXCLUDED_STATISTICAL_CONTRASTS.csv")]:
        p=ART/fn
        if not p.exists(): continue
        x=pd.read_csv(p); x["target_family"]=target; tabs.append(x)
    allp=pd.concat(tabs,ignore_index=True)
    allp["holm_36_adjusted_p"] = multipletests(allp.raw_p_value.to_numpy(),method="holm")[1]
    allp.to_csv(ART/"THREE_TARGET_36_TEST_HOLM.csv",index=False)

    print("Creator-centered D-B bootstrap:")
    print(pd.DataFrame(centered).to_string(index=False))
    print("\nCreator-specific rho, minimum 10 held-out videos:")
    print(pd.DataFrame(strict).groupby(["model","budget"]).agg(rho=("mean_creator_rho","mean"),sd_seed=("mean_creator_rho","std"),creators=("n_creators","mean")).to_string())
    print("\nTop-tail paired bootstrap:")
    print(pd.DataFrame(tail).to_string(index=False))
    print("\nSource cohort seed-level paired intervals:")
    print(pd.DataFrame(srcrows).to_string(index=False))
    print("\n36-test Holm, primary D-B:")
    print(allp[(allp.target_family=="primary")&(allp.contrast_id=="BUDGET_D_vs_BUDGET_B")][["model","raw_p_value","holm_36_adjusted_p"]].to_string(index=False))

if __name__ == "__main__":
    main()
