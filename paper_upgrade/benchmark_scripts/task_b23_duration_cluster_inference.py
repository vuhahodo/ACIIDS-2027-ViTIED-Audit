#!/usr/bin/env python3
"""Creator-cluster bootstrap for the Round-6 duration/missingness audit."""
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'paper_upgrade' / 'artifacts'
SEEDS = [42, 123, 456, 789, 1010]
N_BOOT = 10_000
RNG = np.random.RandomState(62023)


def rho(a, b):
    ra, rb = rankdata(a), rankdata(b)
    if np.std(ra) == 0 or np.std(rb) == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def delta_for_sample(lookup, group, seed, sampled):
    parts_b, parts_d, parts_y = [], [], []
    for creator, mult in Counter(sampled).items():
        frame = lookup.get((group, seed, creator))
        if frame is None:
            continue
        for _ in range(mult):
            parts_b.append(frame.pred_B.to_numpy())
            parts_d.append(frame.pred_D.to_numpy())
            parts_y.append(frame.target.to_numpy())
    if not parts_y:
        return np.nan
    y, b, d = np.concatenate(parts_y), np.concatenate(parts_b), np.concatenate(parts_d)
    return rho(y, d) - rho(y, b)


def mean_seed_delta(lookup, group, sampled):
    vals = [delta_for_sample(lookup, group, s, sampled) for s in SEEDS]
    vals = np.asarray(vals, dtype=float)
    return float(np.nanmean(vals))


def main():
    p = pd.read_csv(ART / 'ROUND6_DURATION_VALIDITY_PREDICTIONS.csv')
    p = p[(p.duration_encoding == 'raw_zero') & p.population.isin(['duration_zero', 'duration_positive'])]
    wide = p.pivot_table(index=['seed','population','row_id','vid_id','creator','duration_sec','target'],
                         columns='budget', values='prediction').reset_index()
    wide = wide.rename(columns={'BUDGET_B':'pred_B','BUDGET_D':'pred_D'})
    groups = ['duration_zero','duration_positive']
    creators = np.array(sorted(wide.creator.astype(str).unique()))
    lookup = {
        (g, int(s), str(c)): frame[['target','pred_B','pred_D']].reset_index(drop=True)
        for (s,g,c), frame in wide.groupby(['seed','population','creator'], sort=False)
    }
    observed = {g: mean_seed_delta(lookup, g, creators) for g in groups}
    point = {'duration_zero': [], 'duration_positive': [], 'zero_minus_positive': []}
    for _ in range(N_BOOT):
        sampled = RNG.choice(creators, size=len(creators), replace=True)
        z = mean_seed_delta(lookup, 'duration_zero', sampled)
        k = mean_seed_delta(lookup, 'duration_positive', sampled)
        point['duration_zero'].append(z)
        point['duration_positive'].append(k)
        point['zero_minus_positive'].append(z-k)
    out=[]
    obs_interaction = observed['duration_zero']-observed['duration_positive']
    for name, obs in [('duration_zero',observed['duration_zero']),
                      ('duration_positive',observed['duration_positive']),
                      ('zero_minus_positive',obs_interaction)]:
        vals=np.asarray(point[name],dtype=float)
        lo,hi=np.nanquantile(vals,[.025,.975])
        out.append({'contrast':name,'estimate':obs,'ci_low':lo,'ci_high':hi,
                    'bootstrap_se':np.nanstd(vals,ddof=1),'n_creators':len(creators),
                    'n_resamples':N_BOOT})
    result=pd.DataFrame(out)
    result.to_csv(ART/'ROUND6_DURATION_VALIDITY_CLUSTER_INFERENCE.csv',index=False)
    print(result.to_string(index=False))


if __name__ == '__main__':
    main()
