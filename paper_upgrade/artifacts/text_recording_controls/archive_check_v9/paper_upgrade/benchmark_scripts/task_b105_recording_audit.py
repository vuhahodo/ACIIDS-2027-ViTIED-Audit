"""Post-hoc recording audit; frozen fits remain untouched. Run from repo root.

Controls are scrape-time diagnostics, not deployable publication-time inputs.
No creator IDs enter the creator-disjoint predictive models. Creator adjustment
is a separate full-corpus descriptive rank-residual calculation, without a CI.
"""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import SplineTransformer
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b102_outcome_sensitivity import load_dataset, build_targets_for_variant

OUT = ROOT / 'paper_upgrade/artifacts/recording_audit_final'
OUT.mkdir(exist_ok=True)
df, _ = load_dataset()
df['zero'] = (df.vid_duration_sec.fillna(0) <= 0).astype(int)
df['caption_missing'] = (df.vid_caption.fillna('').astype(str).str.strip() == '').astype(int)
df['scrape_day'] = df.t_scrape.dt.strftime('%Y-%m-%d')
creator = df.groupby('user_name').agg(n=('zero','size'), zero_rate=('zero','mean'), caption_missing_rate=('caption_missing','mean'))
creator.to_csv(OUT/'creator_rates.csv')
rows=[]
for col in ['cohort','scrape_day']:
    for level,g in df.groupby(col):
        rows.append(dict(group=col,level=level,n=len(g),zero_rate=g.zero.mean(),caption_missing_rate=g.caption_missing.mean(),median_age=g.T_exist.median()))
df['age_bin'] = pd.qcut(df.T_exist, 4, labels=False)
for level,g in df.groupby('age_bin'):
    rows.append(dict(group='age_quartile',level=str(level+1),n=len(g),zero_rate=g.zero.mean(),caption_missing_rate=g.caption_missing.mean(),median_age=g.T_exist.median()))
pd.DataFrame(rows).to_csv(OUT/'strata.csv',index=False)
summary = dict(n=len(df),creators=len(creator),zero_rate=float(df.zero.mean()),caption_missing_rate=float(df.caption_missing.mean()),mixed_creators=int(((creator.zero_rate>0)&(creator.zero_rate<1)).sum()),all_zero_creators=int((creator.zero_rate==1).sum()),no_zero_creators=int((creator.zero_rate==0).sum()),zero_rate_quartiles=creator.zero_rate.quantile([.25,.5,.75]).tolist(),age_zero_rho=float(spearmanr(df.T_exist,df.zero).statistic))
# Full-corpus rank-residual association: creator FE + flexible age + cohort + scrape day.
age=np.log1p(df.T_exist.to_numpy())[:,None]
spl=SplineTransformer(n_knots=5,degree=3,include_bias=False).fit_transform(age)
controls=pd.get_dummies(df[['user_name','cohort','scrape_day']],drop_first=True,dtype=float).to_numpy()
design=np.column_stack([np.ones(len(df)),spl,controls])
yall,_,_=build_targets_for_variant(df,df,'W0',np.arange(len(df)),np.arange(len(df)))
for indicator in ['zero','caption_missing']:
    vals=np.column_stack([rankdata(yall),rankdata(df[indicator])])
    resid=vals-design@np.linalg.lstsq(design,vals,rcond=None)[0]
    summary[indicator+'_creator_time_partial_rank_r']=float(np.corrcoef(resid.T)[0,1])
summary['description']='Partial correlations are descriptive full-corpus rank residual correlations; no causal or held-out interpretation.'
metrics=[];preds=[]
for seed in [42,123,456,789,1010]:
    tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(df,groups=df.user_name))
    assert not set(df.user_name.iloc[tr]) & set(df.user_name.iloc[te])
    yt,yv,q=build_targets_for_variant(df.iloc[tr],df.iloc[te],'W0',tr,te)
    # Verify labels and row alignment against frozen predictions.
    frozen=pd.read_csv(ROOT/'paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv',dtype={'vid_id':str})
    frozen=frozen[(frozen.seed==seed)&(frozen.snapshot=='latest')&(frozen.target=='y1')].set_index('row_id')
    assert np.max(np.abs(frozen.loc[te,'y_true'].to_numpy()-yv)) < 1e-10
    base=pd.DataFrame({'log_age':np.log1p(df.T_exist),'cohort':df.cohort,'scrape_day':df.scrape_day,'scrape_hour':df.t_scrape.dt.hour,'post_hour':df.t_post.dt.hour,'post_weekday':df.t_post.dt.dayofweek})
    out=pd.DataFrame({'seed':seed,'row_id':te,'creator':df.user_name.iloc[te].to_numpy(),'y':yv})
    for name,extra in [('controls',[]),('duration',['zero']),('caption',['caption_missing']),('both',['zero','caption_missing'])]:
        x=base.copy()
        for c in extra:x[c]=df[c]
        model=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,random_seed=0,loss_function='RMSE',thread_count=4,verbose=False,allow_writing_files=False)
        model.fit(x.iloc[tr],yt,cat_features=['cohort','scrape_day'])
        p=model.predict(x.iloc[te]);out[name]=p
        metrics.append(dict(seed=seed,arm=name,rho=spearmanr(yv,p).statistic))
        print(seed,name,metrics[-1]['rho'],flush=True)
    preds.append(out)
pd.DataFrame(metrics).to_csv(OUT/'split_metrics.csv',index=False)
pred=pd.concat(preds,ignore_index=True);pred.to_csv(OUT/'predictions.csv',index=False)
groups=[g.index.to_numpy() for _,g in pred.groupby('creator')]
rng=np.random.default_rng(105)
contrasts=[('duration','controls'),('caption','controls'),('both','duration')]
draws={f'{a}-{b}':[] for a,b in contrasts}
for j in range(2000):
    idx=np.concatenate([groups[k] for k in rng.integers(0,len(groups),len(groups))])
    yy=pred.y.to_numpy()[idx]
    scores={c:spearmanr(yy,pred[c].to_numpy()[idx]).statistic for c in ['controls','duration','caption','both']}
    for a,b in contrasts:draws[f'{a}-{b}'].append(scores[a]-scores[b])
cr=[]
for a,b in contrasts:
    d=np.array(draws[f'{a}-{b}']);lo,hi=np.quantile(d,[.025,.975])
    cr.append(dict(contrast=f'{a}-{b}',original_delta=spearmanr(pred.y,pred[a]).statistic-spearmanr(pred.y,pred[b]).statistic,bootstrap_mean=d.mean(),lower=lo,upper=hi))
pd.DataFrame(cr).to_csv(OUT/'contrasts.csv',index=False)
summary['source_hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'paper_upgrade/artifacts/vitied_public_source').glob('*.csv')}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2));print(pd.DataFrame(cr).to_string(index=False))
