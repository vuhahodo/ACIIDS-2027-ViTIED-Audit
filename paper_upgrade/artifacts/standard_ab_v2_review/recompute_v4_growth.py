"""Independent eligibility and G24 B-A recomputation using first-snapshot features."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from catboost import CatBoostRegressor
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'paper_upgrade/artifacts/standard_ab_v2_review'
first=pd.read_csv(OUT/'v2_first_rebuilt.csv'); full=pd.read_csv(OUT/'v2_snapshots_rebuilt.csv')
full['scrape']=pd.to_datetime(full.scrape,utc=True); full=full.sort_values(['vid_id','scrape'])
g=full.groupby('vid_id',sort=True); f=g.first().reset_index(); l=g.last().reset_index()
dt=(l.scrape-f.scrape).dt.total_seconds()/3600; dv=l.vid_nview-f.vid_nview
g24=set(f.loc[(dt>=24)&(dv>=0),'vid_id'])
full['dt_from_first_h']=(full.scrape-full.vid_id.map(f.set_index('vid_id').scrape)).dt.total_seconds()/3600
window=full[(full.dt_from_first_h>=42)&(full.dt_from_first_h<=54)].copy();window['dist']=(window.dt_from_first_h-48).abs()
best=window.sort_values('dist').groupby('vid_id',as_index=False).first()
fviews=f.set_index('vid_id').vid_nview; delta=best.vid_nview-best.vid_id.map(fviews)
g48=set(best.loc[delta>=0,'vid_id'])
counts=[]
for name,ids in [('G24',g24),('G48',g48)]:
 sub=first[first.vid_id.isin(ids)]; counts.append({'target':name,'n_videos':len(sub),'n_creators':sub.user_name.nunique()})
pd.DataFrame(counts).to_csv(OUT/'v4_growth_counts.csv',index=False)

def target(tr_rates,te_rates):
 q=np.percentile(tr_rates,99);return np.log1p(np.minimum(tr_rates,q)),np.log1p(np.minimum(te_rates,q))
def meta(x):
 d=pd.to_numeric(x.duration_sec,errors='coerce');z=d.isna()|(d<=0);d=d.mask(z)
 h=pd.to_numeric(x.post_hour,errors='coerce').fillna(0.);dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6};day=x.post_day.map(dm).fillna(0).astype(float)
 return np.column_stack([h,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24),day,day.isin([5.,6.]).astype(float),d,z.astype(float)])
def mats(tr,te):
 a,b=meta(tr),meta(te); z=[]
 for c in ['caption_clean','hashtags_norm']:
  v=TfidfVectorizer(max_features=500,min_df=3,token_pattern=r"[^\s,']+");u=v.fit_transform(tr[c].fillna('').astype(str));vte=v.transform(te[c].fillna('').astype(str))
  s=TruncatedSVD(n_components=min(10,max(1,u.shape[1]-1)),random_state=0);x=s.fit_transform(u);y=s.transform(vte)
  if x.shape[1]<10:x=np.pad(x,((0,0),(0,10-x.shape[1])));y=np.pad(y,((0,0),(0,10-y.shape[1])))
  z.append((x,y))
 return {'A':(a,b),'B':(np.column_stack([a,z[0][0],z[1][0]]),np.column_stack([b,z[0][1],z[1][1]]))}
res=[]; pred_rows=[]
for tgt,ids in [('G24',g24),('G48',g48)]:
 sub=first[first.vid_id.isin(ids)].copy().reset_index(drop=True)
 rate_map={}
 if tgt=='G24':
  pos=f.set_index('vid_id').index.get_indexer(sub.vid_id)
  m1=f.set_index('vid_id').loc[sub.vid_id]
  m2=l.set_index('vid_id').loc[sub.vid_id]
  rates=((m2.vid_nview.to_numpy()-m1.vid_nview.to_numpy())/((m2.scrape-m1.scrape).dt.total_seconds().to_numpy()/3600))
 else:
  chosen=best.set_index('vid_id').loc[sub.vid_id]
  base=f.set_index('vid_id').loc[sub.vid_id]
  rates=(chosen.vid_nview.to_numpy()-base.vid_nview.to_numpy())/chosen.dt_from_first_h.to_numpy()
 for seed in [42,123,456,789,1010]:
  ti,vi=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(sub,groups=sub.user_name))
  tr,te=sub.iloc[ti],sub.iloc[vi]; yt,yv=target(rates[ti],rates[vi]); mm=mats(tr,te)
  for b in ['A','B']:
   model=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=2,verbose=False)
   model.fit(mm[b][0],yt);pred=model.predict(mm[b][1]);rho=float(spearmanr(yv,pred).statistic)
   res.append({'target':tgt,'seed':seed,'budget':b,'rho':rho})
   pred_rows.extend({'target':tgt,'seed':seed,'vid_id':vid,'creator':creator,'y_true':float(y),'pred':float(p),'budget':b} for vid,creator,y,p in zip(te.vid_id,te.user_name,yv,pred))
res=pd.DataFrame(res);res.to_csv(OUT/'v4_growth_recomputed.csv',index=False)
pd.DataFrame(pred_rows).to_csv(OUT/'v4_growth_predictions_recomputed.csv',index=False)
print('counts\n',pd.DataFrame(counts).to_string(index=False));print('growth\n',res.to_string(index=False));print('means\n',res.groupby(['target','budget']).rho.agg(['mean','std']))
print('G24 diff seed means',res[(res.target=='G24')&(res.budget=='B')].rho.mean()-res[(res.target=='G24')&(res.budget=='A')].rho.mean())
