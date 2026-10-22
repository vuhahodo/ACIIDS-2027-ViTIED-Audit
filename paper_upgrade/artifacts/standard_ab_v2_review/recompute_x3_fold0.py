"""One within-creator text-row permutation, B, video-random KFold fold 0."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import KFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from catboost import CatBoostRegressor
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'paper_upgrade/artifacts/standard_ab_v2_review'
d=pd.read_csv(OUT/'v2_latest_rebuilt.csv')
def target(tr,te):
 sm=tr.vid_nshare.median();wt=tr.vid_nview+3*tr.vid_nlike+5*tr.vid_ncomment+7*tr.vid_nshare.fillna(sm)+4*tr.vid_nsave;we=te.vid_nview+3*te.vid_nlike+5*te.vid_ncomment+7*te.vid_nshare.fillna(sm)+4*te.vid_nsave;q=np.percentile(wt,99)
 return np.log1p(np.minimum(wt,q)/np.maximum(tr.T_exist,1)).to_numpy(),np.log1p(np.minimum(we,q)/np.maximum(te.T_exist,1)).to_numpy()
def metadata(x):
 dur=pd.to_numeric(x.duration_sec,errors='coerce');z=dur.isna()|(dur<=0);dur=dur.mask(z);h=pd.to_numeric(x.post_hour,errors='coerce').fillna(0);dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6};day=x.post_day.map(dm).fillna(0).astype(float)
 return np.column_stack([h,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24),day,day.isin([5.,6.]).astype(float),dur,z.astype(float)])
def textmat(tr,te):
 blocks=[]
 for c in ['caption_clean','hashtags_norm']:
  v=TfidfVectorizer(max_features=500,min_df=3,token_pattern=r"[^\s,']+");u=v.fit_transform(tr[c].fillna('').astype(str));w=v.transform(te[c].fillna('').astype(str));s=TruncatedSVD(n_components=min(10,max(1,u.shape[1]-1)),random_state=0);a=s.fit_transform(u);b=s.transform(w)
  if a.shape[1]<10:a=np.pad(a,((0,0),(0,10-a.shape[1])));b=np.pad(b,((0,0),(0,10-b.shape[1])))
  blocks.extend([a,b])
 return np.column_stack([blocks[0],blocks[2]]),np.column_stack([blocks[1],blocks[3]])
ti,vi=next(KFold(n_splits=5,shuffle=True,random_state=42).split(d));tr,te=d.iloc[ti],d.iloc[vi];yt,yv=target(tr,te);mt,mv=metadata(tr),metadata(te);tt,tv=textmat(tr,te)
def trainpred(txttr,txtte):
 x=np.column_stack([mt,txttr]);z=np.column_stack([mv,txtte]);m=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=2,verbose=False);m.fit(x,yt);return m.predict(z)
p_al=trainpred(tt,tv)
rng=np.random.RandomState(0);tp=tt.copy();vp=tv.copy()
for creators,block in [(tr.user_name.to_numpy(),tp),(te.user_name.to_numpy(),vp)]:
 for c in np.unique(creators):
  ix=np.flatnonzero(creators==c)
  if len(ix)>1:block[ix]=block[rng.permutation(ix)]
p_perm=trainpred(tp,vp)
out={'fold':0,'n_train':len(tr),'n_test':len(te),'aligned_rho':float(spearmanr(yv,p_al).statistic),'permuted_rho_seed0':float(spearmanr(yv,p_perm).statistic),'permutation_seed':0,'same_creator_test_rows':int(te.user_name.isin(set(tr.user_name)).sum()),'test_rows':len(te)}
(OUT/'v5_x3_fold0_permutation.json').write_text(__import__('json').dumps(out,indent=2),encoding='utf-8');print(out)
