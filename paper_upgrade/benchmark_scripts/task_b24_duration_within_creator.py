#!/usr/bin/env python3
"""Exploratory within-creator B/D ranking stratified by duration status."""
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'paper_upgrade'/'artifacts'
SEEDS=[42,123,456,789,1010]
N_BOOT=10_000
RNG=np.random.RandomState(62024)

def rho(y,p):
    y,p=rankdata(y),rankdata(p)
    if np.std(y)==0 or np.std(p)==0: return np.nan
    return float(np.corrcoef(y,p)[0,1])

def main():
    pred=pd.read_csv(ART/'ROUND6_CREATOR_CENTERED_PREDICTIONS.csv')
    duration=pd.concat([
        pd.read_csv(ROOT/'data/training_data.csv',usecols=['vid_id','vid_duration_sec']),
        pd.read_csv(ROOT/'data/streaming_data.csv',usecols=['vid_id','vid_duration_sec'])
    ],ignore_index=True)
    duration['row_id']=np.arange(len(duration))
    duration['duration_positive']=pd.to_numeric(duration.vid_duration_sec,errors='coerce').gt(0)
    pred=pred.merge(duration[['row_id','duration_positive']],on='row_id',validate='many_to_one')
    wide=pred.pivot_table(index=['row_id','user_name','seed','y_centered','duration_positive'],
                          columns='budget',values='pred_centered').reset_index()
    wide=wide.rename(columns={'user_name':'creator','BUDGET_B':'pred_B','BUDGET_D':'pred_D'})
    wide['population']=np.where(wide.duration_positive,'duration_positive','duration_zero')
    centered=[]
    for (seed,pop,creator),g in wide.groupby(['seed','population','creator']):
        if len(g)<2: continue
        z=g.copy()
        z['yc']=z.y_centered-z.y_centered.mean()
        z['bc']=z.pred_B-z.pred_B.mean()
        z['dc']=z.pred_D-z.pred_D.mean()
        centered.append(z[['seed','population','creator','yc','bc','dc']])
    cdf=pd.concat(centered,ignore_index=True)
    counts=cdf.groupby(['seed','population']).creator.nunique().rename('creators_ge2').reset_index()
    lookup={}
    for (seed,pop,creator),g in cdf.groupby(['seed','population','creator'],sort=False):
        lookup[(int(seed),str(pop),str(creator))]=(g.yc.to_numpy(),g.bc.to_numpy(),g.dc.to_numpy())
    def delta(seed,pop,mults=None):
        ys,bs,ds=[],[],[]
        for (s,g,c),(y,b,d) in lookup.items():
            if s!=seed or g!=pop: continue
            n=1 if mults is None else mults.get(c,0)
            if n:
                ys.extend([y]*n); bs.extend([b]*n); ds.extend([d]*n)
        if not ys:return np.nan
        return rho(np.concatenate(ys),np.concatenate(ds))-rho(np.concatenate(ys),np.concatenate(bs))
    observed={}
    for pop in ['duration_zero','duration_positive']:
        ds=[]
        for seed in SEEDS:
            ds.append(delta(seed,pop))
        observed[pop]=float(np.nanmean(ds))
        print(pop,'seed_deltas',np.round(ds,5).tolist())
    creators=np.array(sorted(cdf.creator.unique()))
    reps={g:[] for g in ['duration_zero','duration_positive','zero_minus_positive']}
    for _ in range(N_BOOT):
        draw=RNG.choice(creators,len(creators),replace=True)
        mults=Counter(draw)
        vals={}
        for pop in ['duration_zero','duration_positive']:
            seedvals=[]
            for seed in SEEDS:
                seedvals.append(delta(seed,pop,mults))
            vals[pop]=float(np.nanmean(seedvals))
            reps[pop].append(vals[pop])
        reps['zero_minus_positive'].append(vals['duration_zero']-vals['duration_positive'])
    obs={'duration_zero':observed['duration_zero'],
         'duration_positive':observed['duration_positive'],
         'zero_minus_positive':observed['duration_zero']-observed['duration_positive']}
    out=[]
    for name,v in reps.items():
        a=np.asarray(v,float);lo,hi=np.nanquantile(a,[.025,.975])
        out.append({'contrast':name,'estimate':obs[name],'ci_low':lo,'ci_high':hi,
                    'bootstrap_se':np.nanstd(a,ddof=1),'n_creators_bootstrap':len(creators),
                    'n_resamples':N_BOOT})
    pd.DataFrame(out).to_csv(ART/'ROUND6_DURATION_WITHIN_CREATOR_INFERENCE.csv',index=False)
    counts.to_csv(ART/'ROUND6_DURATION_WITHIN_CREATOR_SUPPORT.csv',index=False)
    print(pd.DataFrame(out).to_string(index=False))
    print('Support by seed/population:\n',counts.to_string(index=False))

if __name__=='__main__': main()
