"""Read-only diagnostics for duplicate-text overlap, repair duration, and old cohort."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GroupShuffleSplit, KFold

ROOT=Path(__file__).resolve().parents[3]
src=ROOT/'paper_upgrade/artifacts/vitied_public_source/training_data.csv'
cols=['user_name','vid_id','vid_postTime','vid_scrapeTime','vid_duration_sec','vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','vid_url','vid_desc_clean','vid_hashtags_normalized','post_hour','post_day']
raw=pd.read_csv(src,usecols=cols)
raw['_scrape']=pd.to_datetime(raw.vid_scrapeTime,utc=True)
raw['_post']=pd.to_datetime(raw.vid_postTime,utc=True)
raw['T_exist']=(raw._scrape-raw._post).dt.total_seconds()/3600
raw=raw[raw.T_exist.notna() & (raw.T_exist>0)].copy()
latest=raw.sort_values(['vid_id','_scrape']).groupby('vid_id',as_index=False).last()

# Cohort overlap check, comparing unique IDs only.
manifest=pd.read_csv(ROOT/'paper_upgrade/artifacts/SPLIT_MANIFEST.csv',usecols=['vid_id'])
old=set(manifest.vid_id.astype(str)); new=set(latest.vid_id.astype(str))
overlap={'old_unique':len(old),'public_unique':len(new),'overlap':len(old&new),'old_only':len(old-new),'new_only':len(new-old)}

# Repair source availability and stability across four snapshots.
dur=pd.to_numeric(raw.vid_duration_sec,errors='coerce')
latest_dur=pd.to_numeric(latest.vid_duration_sec,errors='coerce')
zero_ids=set(latest.loc[latest_dur.isna() | (latest_dur<=0),'vid_id'])
pos_by_id=raw.assign(_dur=dur).query('_dur > 0').groupby('vid_id')._dur
repair_ids=set(pos_by_id.size().index)&zero_ids
stability={}
for vid,vals in pos_by_id:
    if vid in repair_ids:
        stability[vid]=(vals.nunique(),float(vals.min()),float(vals.max()))
stability_df=pd.DataFrame(stability.values(),columns=['n_unique_positive','min','max'])
repair={'latest_zero':len(zero_ids),'repairable_from_other_snapshot':len(repair_ids),'remaining_zero':len(zero_ids-repair_ids),
        'repairable_share_of_zero':len(repair_ids)/max(1,len(zero_ids)),
        'repaired_duration_multiple_distinct_share':float((stability_df.n_unique_positive>1).mean()) if len(stability_df) else None,
        'repaired_positive_duration_range_min':float(stability_df['min'].min()) if len(stability_df) else None,
        'repaired_positive_duration_range_max':float(stability_df['max'].max()) if len(stability_df) else None}

# Target and missingness diagnostic under the latest-snapshot primary target.
share_median=latest.vid_nshare.median()
w=latest.vid_nview+3*latest.vid_nlike+5*latest.vid_ncomment+7*latest.vid_nshare.fillna(share_median)+4*latest.vid_nsave
q99=np.percentile(w,99)
y=np.log1p(np.minimum(w,q99)/np.maximum(latest.T_exist,1.0))
latest['_y']=y
latest['_zero']=latest.vid_id.isin(zero_ids)
latest['_repairable']=latest.vid_id.isin(repair_ids)
repair['target_summary_by_duration_group']={}
for label,mask in [('positive_latest',~latest._zero),('zero_but_repairable',latest._repairable),('zero_unrepairable',latest._zero&~latest._repairable)]:
    vals=latest.loc[mask,'_y']
    repair['target_summary_by_duration_group'][label]={'n':int(mask.sum()),'target_mean':float(vals.mean()),'target_median':float(vals.median())}

# Cheap test: on video-random KFold's first fold, score test rows stratified by
# whether an exact normalized caption appears in train for same/other creator.
tr_i,te_i=next(KFold(n_splits=5,shuffle=True,random_state=42).split(latest))
tr,te=latest.iloc[tr_i].copy(),latest.iloc[te_i].copy()
share_med=tr.vid_nshare.median()
wtr=tr.vid_nview+3*tr.vid_nlike+5*tr.vid_ncomment+7*tr.vid_nshare.fillna(share_med)+4*tr.vid_nsave
wte=te.vid_nview+3*te.vid_nlike+5*te.vid_ncomment+7*te.vid_nshare.fillna(share_med)+4*te.vid_nsave
cap=np.percentile(wtr,99)
ytr=np.log1p(np.minimum(wtr,cap)/np.maximum(tr.T_exist,1.0)).to_numpy()
yte=np.log1p(np.minimum(wte,cap)/np.maximum(te.T_exist,1.0)).to_numpy()

def meta(x):
    d=pd.to_numeric(x.vid_duration_sec,errors='coerce'); miss=d.isna()|(d<=0); d=d.mask(miss)
    h=pd.to_numeric(x.post_hour,errors='coerce').fillna(0.)
    dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6}
    day=x.post_day.map(dm).fillna(0).astype(float)
    return pd.DataFrame({'dur':d,'missing':miss.astype(float),'hour':h,'sin':np.sin(2*np.pi*h/24),'cos':np.cos(2*np.pi*h/24),'day':day,'weekend':day.isin([5.,6.]).astype(float)},index=x.index).to_numpy(float)

blocks=[]
for col in ['vid_desc_clean','vid_hashtags_normalized']:
    a=tr[col].fillna('').astype(str); b=te[col].fillna('').astype(str)
    vec=TfidfVectorizer(max_features=500,min_df=3,token_pattern=r"[^\s,']+")
    ta=vec.fit_transform(a); tb=vec.transform(b)
    svd=TruncatedSVD(n_components=min(10,max(1,ta.shape[1]-1)),random_state=0)
    aa,bb=svd.fit_transform(ta),svd.transform(tb)
    if aa.shape[1]<10:
        aa=np.pad(aa,((0,0),(0,10-aa.shape[1]))); bb=np.pad(bb,((0,0),(0,10-bb.shape[1])))
    blocks.extend([aa,bb])
xa=np.column_stack([meta(tr),blocks[0],blocks[2]])
xb=np.column_stack([meta(te),blocks[1],blocks[3]])
m=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=4,verbose=False)
m.fit(xa,ytr); pred=m.predict(xb)

def norm(s): return ' '.join(str(s).lower().split())
train_cap=pd.DataFrame({'creator':tr.user_name.to_numpy(),'text':tr.vid_desc_clean.fillna('').map(norm).to_numpy()})
train_cap=train_cap[train_cap.text!='']
same=set(zip(train_cap.creator,train_cap.text))
anytext=set(train_cap.text)
classes=[]
for c,s in zip(te.user_name,te.vid_desc_clean.fillna('').map(norm)):
    if not s: classes.append('empty_caption')
    elif (c,s) in same: classes.append('exact_seen_same_creator')
    elif s in anytext: classes.append('exact_seen_other_creator_only')
    else: classes.append('caption_unseen_in_train')
diag=pd.DataFrame({'class':classes,'y':yte,'pred':pred})
dup={}
for name,g in diag.groupby('class'):
    dup[name]={'n':len(g),'share_test':len(g)/len(diag),'rho_pred_vs_y':float(spearmanr(g.y,g.pred).statistic) if len(g)>2 else None,
               'rho_text_only_target':None}
all_train_text=train_cap.text.value_counts()
dup['train_caption_stats']={'nonempty_train_rows':len(train_cap),'unique_nonempty_caption_strings':int(train_cap.text.nunique()),
    'rows_with_caption_repeated_in_train_share':float(train_cap.text.map(all_train_text).gt(1).mean()),
    'nonempty_test_rows':int((diag['class']!='empty_caption').sum()),
    'test_rows_exact_caption_seen_in_train_share':float((diag['class'].isin(['exact_seen_same_creator','exact_seen_other_creator_only'])).mean()),
    'test_rows_seen_same_creator_share':float((diag['class']=='exact_seen_same_creator').mean())}

# Counterfactual for repair mode: restore the original-zero indicator while
# using the same other-snapshot positive durations as the runner's repair arm.
pos_map=raw[pd.to_numeric(raw.vid_duration_sec,errors='coerce')>0].groupby('vid_id').vid_duration_sec.first()
repair_flag_rhos=[]
for seed in [42,123,456,789,1010]:
    tri,tei=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(latest,groups=latest.user_name))
    a,b=latest.iloc[tri].copy(),latest.iloc[tei].copy()
    sm=a.vid_nshare.median()
    wa=a.vid_nview+3*a.vid_nlike+5*a.vid_ncomment+7*a.vid_nshare.fillna(sm)+4*a.vid_nsave
    wb=b.vid_nview+3*b.vid_nlike+5*b.vid_ncomment+7*b.vid_nshare.fillna(sm)+4*b.vid_nsave
    q=np.percentile(wa,99); ya=np.log1p(np.minimum(wa,q)/np.maximum(a.T_exist,1.)).to_numpy(); yb=np.log1p(np.minimum(wb,q)/np.maximum(b.T_exist,1.)).to_numpy()
    xa=[]; xb=[]
    for z,outarr in [(a,xa),(b,xb)]:
        rawd=pd.to_numeric(z.vid_duration_sec,errors='coerce')
        origzero=rawd.isna()|(rawd<=0)
        replacement=z.vid_id.map(pos_map)
        fixed=rawd.mask(origzero & replacement.notna(),replacement)
        stillzero=fixed.isna()|(fixed<=0); fixed=fixed.mask(stillzero)
        hour=pd.to_numeric(z.post_hour,errors='coerce').fillna(0.)
        dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6}
        day=z.post_day.map(dm).fillna(0).astype(float)
        outarr.append(np.column_stack([fixed.to_numpy(float),origzero.to_numpy(float),hour,np.sin(2*np.pi*hour/24),np.cos(2*np.pi*hour/24),day,day.isin([5.,6.]).astype(float)]))
    model=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=4,verbose=False)
    model.fit(xa[0],ya); repair_flag_rhos.append(float(spearmanr(yb,model.predict(xb[0])).statistic))

out={'old_cohort_overlap':overlap,'repair_audit':repair,'repair_with_original_missing_flag_rhos':repair_flag_rhos,
     'repair_with_original_missing_flag_mean_rho':float(np.mean(repair_flag_rhos)),
     'video_random_fold0_caption_overlap_test':dup,
     'video_random_fold0_overall_rho':float(spearmanr(yte,pred).statistic)}
dest=ROOT/'paper_upgrade/artifacts/standard_ab_review/t3_diagnostics.json'
dest.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2)); print(f'saved={dest}')
