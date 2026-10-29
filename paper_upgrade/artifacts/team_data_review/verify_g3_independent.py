from pathlib import Path
import hashlib,json,re
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import ndcg_score

ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent
ART=ROOT/'paper_upgrade/artifacts';G=ART/'boosting_sensitivity'
saved=pd.read_csv(G/'lgbm_row_predictions.csv');metrics=pd.read_csv(G/'lgbm_seed_metrics.csv');contr=pd.read_csv(G/'lgbm_contrasts.csv')
hist=pd.read_csv(ART/'standard_ab_v2/e2_row_predictions.csv')
hist=hist[(hist.snapshot=='latest')&(hist.target=='y1')]
checks=[]
def check(key,field,a,b,tol=1e-12):
 checks.append(dict(context=key,field=field,actual=a,reported=b,pass_check=bool(np.isclose(a,b,atol=tol,rtol=0,equal_nan=True))))
for mode,g in saved.groupby('mode'):
 m=g.merge(hist,on=['seed','row_id'],suffixes=('_g','_v'),validate='one_to_one')
 check(mode,'matching_rows',len(m),len(g))
 check(mode,'target_max_absdiff',np.max(np.abs(m.y_true_g-m.y_true_v)),0)
 check(mode,'creator_mismatch',int((m.user_name_g!=m.user_name_v).sum()),0)
for _,r in metrics.iterrows():
 g=saved[(saved['mode']==r['mode'])&(saved.seed==r.seed)];y=g.y_true.to_numpy();p=g['pred_'+r.budget].to_numpy();k=int(np.ceil(.1*len(g)))
 cen=g[['y_true','pred_'+r.budget]]-g.groupby('user_name')[['y_true','pred_'+r.budget]].transform('mean')
 vals={'pooled_rho':spearmanr(y,p).statistic,'centered_rho':spearmanr(cen.iloc[:,0],cen.iloc[:,1]).statistic,'ndcg10':ndcg_score((y-y.min())[None,:],p[None,:],k=k),'p10':len(set(np.argsort(y)[-k:])&set(np.argsort(p)[-k:]))/k,'n_test_vids':len(g),'n_test_creators':g.user_name.nunique()}
 for field,val in vals.items():check(f'{r["mode"]}/{r.seed}/{r.budget}',field,val,r[field])
flag=saved[saved['mode']=='flag'].reset_index(drop=True);drop=saved[saved['mode']=='drop'].reset_index(drop=True)
assert flag[['seed','row_id']].equals(drop[['seed','row_id']])
cols=['pred_A','pred_B','pred_B_E5'];arr=np.column_stack([flag.y_true,flag[cols],drop[cols]])
ids=pd.unique(flag.user_name);blocks=[np.where(flag.user_name.to_numpy()==c)[0] for c in ids];rng=np.random.RandomState(42)
draws=[]
for i in range(2000):
 ix=np.concatenate([blocks[j] for j in rng.choice(len(blocks),len(blocks),replace=True)])
 r=spearmanr(arr[ix],axis=0).statistic[0,1:]
 draws.append([r[1]-r[0],r[2]-r[1],r[2]-r[0],r[0]-r[3],r[1]-r[4],r[2]-r[5]])
draws=np.array(draws);point=spearmanr(arr,axis=0).statistic[0,1:]
points=[point[1]-point[0],point[2]-point[1],point[2]-point[0],point[0]-point[3],point[1]-point[4],point[2]-point[5]]
for j,(_,r) in enumerate(contr.iterrows()):
 for field,val in [('unresampled_pooled_delta',points[j]),('bootstrap_mean_delta',draws[:,j].mean()),('ci_95_lower',np.percentile(draws[:,j],2.5)),('ci_95_upper',np.percentile(draws[:,j],97.5))]:check(r.contrast,field,val,r[field])
 if r.contrast_type=='feature_budget':
  c,b=r.candidate,r.base
  means=metrics[metrics['mode']=='flag'].groupby('budget').pooled_rho.mean();diff=means[c]-means[b]
 else:
  b=r.contrast.replace('flag_minus_drop_','');means=metrics[metrics.budget==b].groupby('mode').pooled_rho.mean();diff=means['flag']-means['drop']
 check(r.contrast,'diff_seed_means',diff,r.diff_seed_means)
pd.DataFrame(draws,columns=contr.contrast).to_csv(OUT/'VERIFY_G3_bootstrap_draws.csv',index=False)

# Reconstruct public data and two full seed-42 cells without importing original loaders.
allowed=['vid_id','user_name','vid_postTime','vid_scrapeTime','vid_duration','vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave']
raw=pd.concat([pd.read_csv(ART/'vitied_public_source'/f,usecols=allowed,dtype={'vid_id':str}) for f in ['training_data.csv','streaming_data.csv']],ignore_index=True)
def count(v):
 if pd.isna(v):return np.nan
 s=str(v).replace(',','').strip();m=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)',s,re.I)
 return float(m[1])*{'':1,'K':1000,'M':1e6,'B':1e9}[m[2].upper()] if m else np.nan
def duration(v):
 if pd.isna(v) or str(v).strip()=='0':return np.nan
 try:return sum(float(x)*60**i for i,x in enumerate(reversed(str(v).split(':'))))
 except:return np.nan
for c in ['vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave']:raw[c]=raw[c].map(count)
raw['duration']=raw.vid_duration.map(duration);raw['scrape']=pd.to_datetime(raw.vid_scrapeTime,utc=True)
raw['age']=(raw.scrape-pd.to_datetime(raw.vid_postTime,utc=True)).dt.total_seconds()/3600
raw=raw[raw.age.notna()&(raw.age>0)]
latest=raw.sort_values(['vid_id','scrape']).groupby('vid_id',as_index=False).last()
tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(latest,groups=latest.user_name))
train,test=latest.iloc[tr],latest.iloc[te]
check('seed42','creator_overlap',len(set(train.user_name)&set(test.user_name)),0)
def weighted(f,med):return f.vid_nview+3*f.vid_nlike+5*f.vid_ncomment+7*f.vid_nshare.fillna(med)+4*f.vid_nsave
med=train.vid_nshare.median();wtr=weighted(train,med);cap=np.percentile(wtr,99)
ytr=np.log1p(np.minimum(wtr,cap)/train.age.clip(lower=1)).to_numpy();yte=np.log1p(np.minimum(weighted(test,med),cap)/test.age.clip(lower=1)).to_numpy()
def metadata(f):
 time=pd.to_datetime(f.vid_postTime);h=time.dt.hour.to_numpy();day=time.dt.dayofweek.to_numpy();dur=f.duration.to_numpy().copy();missing=(~np.isfinite(dur))|(dur<=0);dur[missing]=np.nan
 return np.column_stack([h,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24),day,np.isin(day,[5,6]).astype(float),dur,missing.astype(float)])
Xtr,Xte=metadata(train),metadata(test)
ref=flag[flag.seed==42].set_index('row_id').loc[te]
check('seed42','public_target_max_absdiff',np.max(np.abs(yte-ref.y_true)),0)
check('seed42','public_test_vid_mismatch',int((test.vid_id.to_numpy()!=ref.vid_id.astype(str).to_numpy()).sum()),0)
params=dict(n_estimators=500,learning_rate=.05,num_leaves=31,max_depth=6,min_child_samples=20,subsample=1.,colsample_bytree=1.,reg_lambda=0.,random_state=0,n_jobs=4,verbosity=-1)
embpath=ART/'standard_ab_v2/embeddings_e5.npy';emb=np.load(embpath);side=json.loads(embpath.with_suffix('.json').read_text())
check('e5','hash_matches',int(hashlib.sha256(embpath.read_bytes()).hexdigest()==side['file_sha256']),1)
for b in ['A','B_E5']:
 a,z=(Xtr,Xte) if b=='A' else (np.column_stack([Xtr,emb[tr]]),np.column_stack([Xte,emb[te]]))
 model=lgb.LGBMRegressor(**params);model.fit(a,ytr);pred=model.predict(z)
 check('refit/seed42/'+b,'prediction_max_absdiff',np.max(np.abs(pred-ref['pred_'+b])),0)
 print('refit',b,'rho',spearmanr(yte,pred).statistic,'prediction_max_absdiff',np.max(np.abs(pred-ref['pred_'+b])),flush=True)
res=pd.DataFrame(checks);res.to_csv(OUT/'VERIFY_G3_checks.csv',index=False)
print('checks',len(res),'failures',int((~res.pass_check).sum()));print(res[~res.pass_check].to_string(index=False))
print('bootstrap_nan_counts',np.isnan(draws).sum(axis=0).tolist());print('mean_rho',metrics.groupby(['mode','budget']).pooled_rho.mean().to_dict())
