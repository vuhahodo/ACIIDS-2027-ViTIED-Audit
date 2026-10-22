"""Independent V1 data rebuild from public CSV raw columns only."""
from pathlib import Path
import re, json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'paper_upgrade/artifacts/vitied_public_source'
OUT=ROOT/'paper_upgrade/artifacts/standard_ab_v2_review'
USE=['user_name','vid_id','vid_caption','vid_postTime','vid_scrapeTime','vid_duration',
     'vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','vid_hashtags','vid_url']

def duration(v):
    if pd.isna(v): return np.nan
    s=str(v).strip()
    if not s or s=='0': return np.nan
    p=s.split(':')
    try:
        if len(p)==1:
            x=float(p[0]); return np.nan if x<=0 else x
        if len(p)==2: return float(p[0])*60+float(p[1])
        if len(p)==3: return float(p[0])*3600+float(p[1])*60+float(p[2])
    except Exception: return np.nan
    return np.nan

def count(v):
    if pd.isna(v): return np.nan
    if isinstance(v,(int,float,np.integer,np.floating)): return float(v)
    s=str(v).strip().replace(',','')
    if not s or s.lower() in ('nan','share'): return np.nan
    m=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)',s,re.I)
    if not m: return np.nan
    return float(m.group(1))*{'':1,'K':1e3,'M':1e6,'B':1e9}[m.group(2).upper()]

def clean(v):
    if pd.isna(v): return ''
    s=str(v).strip()
    if not s or s.lower()=='nan': return ''
    s=re.sub(r'https?://\S+|www\.\S+','',s)
    s=re.sub(r'@\w+','',s)
    try:
        from pyvi import ViTokenizer
        s=ViTokenizer.tokenize(s)
    except Exception:
        pass
    return re.sub(r'\s+',' ',s).strip()

parts=[]
for cohort,file in [('initial','training_data.csv'),('streaming','streaming_data.csv')]:
    d=pd.read_csv(SRC/file,usecols=USE)
    d['cohort']=cohort
    d['vid_id']=d.vid_id.astype(str)
    d['duration_sec']=d.vid_duration.map(duration)
    d['caption_clean']=d.vid_caption.map(clean)
    d['hashtags_norm']=d.vid_hashtags.map(lambda x:str([z.strip().lower() for z in str(x).split(',') if z.strip()]) if pd.notna(x) and str(x).strip() else '[]')
    for col in ['vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave']:
        d[col]=d[col].map(count)
    d['post']=pd.to_datetime(d.vid_postTime,utc=True,errors='coerce')
    d['scrape']=pd.to_datetime(d.vid_scrapeTime,utc=True,errors='coerce')
    d['post_hour']=d.post.dt.hour
    d['post_day']=d.post.dt.day_name()
    d['T_exist']=(d.scrape-d.post).dt.total_seconds()/3600
    parts.append(d)
tr,st=parts
sets=[set(x.vid_id) for x in parts]
assert len(sets[0]&sets[1])==0
full=pd.concat(parts,ignore_index=True)
full=full[full.T_exist.notna()&(full.T_exist>0)].copy()
full=full.sort_values(['vid_id','scrape'])
latest=full.groupby('vid_id',as_index=False).last()
first=full.groupby('vid_id',as_index=False).first()
assert len(latest)==9114 and latest.user_name.nunique()==384

# Verify raw-derived duration against the stored derived field without loading
# any disallowed columns.
derived_check=[]
for fname in ['training_data.csv']:
    keep=USE+['vid_duration_sec','vid_hashtags_normalized','hashtag_count','post_hour','post_day']
    stored=pd.read_csv(SRC/fname,usecols=keep)
    nd=stored.vid_duration.map(duration)
    od=pd.to_numeric(stored.vid_duration_sec,errors='coerce')
    derived_check.append(float(((nd==od)|(nd.isna()&od.isna())).mean()))

dur=pd.to_numeric(latest.duration_sec,errors='coerce')
zero=dur.isna()|(dur<=0)
photo=latest.vid_url.astype(str).str.contains('/photo/',na=False)
share_med=latest.vid_nshare.median()
w=latest.vid_nview+3*latest.vid_nlike+5*latest.vid_ncomment+7*latest.vid_nshare.fillna(share_med)+4*latest.vid_nsave
q99=np.percentile(w,99)
y=np.log1p(np.minimum(w,q99)/np.maximum(latest.T_exist,1.0))
latest['_y']=y
def icc1(y,groups):
    groups=np.asarray(groups); sizes=[]; means=[]; within=0.
    for g in np.unique(groups):
        v=y[groups==g]; sizes.append(len(v)); means.append(v.mean()); within+=((v-v.mean())**2).sum()
    n=len(y); k=len(sizes); sizes=np.asarray(sizes); msw=within/(n-k)
    msb=sum(sizes*(np.asarray(means)-np.mean(y))**2)/(k-1)
    n0=(n-sum(sizes**2)/n)/(k-1); vb=max(0,(msb-msw)/n0)
    return vb/(vb+msw)
k=int(np.ceil(.1*len(latest)))
top=latest.iloc[np.argsort(y)[-k:]].user_name.value_counts()
allc=pd.Series(0,index=latest.user_name.unique()); allc.update(top)
arr=np.sort(allc.to_numpy(float)); n=len(arr); gini=(2*np.sum(np.arange(1,n+1)*arr)-(n+1)*arr.sum())/(n*arr.sum())
old=pd.read_csv(ROOT/'paper_upgrade/artifacts/SPLIT_MANIFEST.csv',usecols=['vid_id'])
oldids=set(old.vid_id.astype(str)); latest['old']=latest.vid_id.isin(oldids)
selection=[]
for name,mask in [('old_7046',latest.old),('other_2068',~latest.old)]:
    z=latest[mask]
    selection.append({'group':name,'n':len(z),'y1_mean':float(z._y.mean()),
        'caption_missing_share':float((z.caption_clean.str.strip()=='').mean()),
        'zero_duration_share':float(((z.duration_sec.isna())|(z.duration_sec<=0)).mean()),
        'creators':int(z.user_name.nunique())})
pd.DataFrame(selection).to_csv(OUT/'v1_selection_recompute.csv',index=False)

cohort_overlap=len(set(latest[latest.cohort=='initial'].user_name)&set(latest[latest.cohort=='streaming'].user_name))
keep=['vid_id','user_name','cohort','vid_url','duration_sec','caption_clean','hashtags_norm',
      'vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','post_hour','post_day','post','scrape','T_exist']
latest[keep].to_csv(OUT/'v2_latest_rebuilt.csv',index=False)
first[keep].to_csv(OUT/'v2_first_rebuilt.csv',index=False)
full[keep].to_csv(OUT/'v2_snapshots_rebuilt.csv',index=False)
aud={'n_videos':len(latest),'n_creators':latest.user_name.nunique(),'video_id_overlap_files':len(sets[0]&sets[1]),
 'creators_overlap_files':cohort_overlap,'zero_duration_count':int(zero.sum()),'zero_duration_share':float(zero.mean()),
 'photo_count':int(photo.sum()),'zero_duration_photo_count':int((zero&photo).sum()),
 'video_url_count':int((~photo).sum()),'zero_duration_video_share':float(zero[~photo].mean()),
 'snapshots_per_video':full.groupby('vid_id').size().value_counts().sort_index().to_dict(),
 'icc_y1_global_q99_global_share_median':float(icc1(np.asarray(y),latest.user_name.to_numpy())),
 'top_decile_gini':float(gini),'old_manifest_unique':len(oldids),'selection':selection,
 'training_duration_derivation_match':derived_check[0]}
(OUT/'v1_independent_audit.json').write_text(json.dumps(aud,indent=2),encoding='utf-8')
print(json.dumps(aud,indent=2))
