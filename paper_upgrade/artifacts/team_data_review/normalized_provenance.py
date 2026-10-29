from pathlib import Path
import pandas as pd
import numpy as np
O=Path(__file__).parent; P=Path(r'D:\Change_C_to_D\Downloads\TikTok_ViralScore_AI_GitHub\TikTok_ViralScore_AI');R=Path('paper_upgrade/artifacts')
def count(v):
 if pd.isna(v):return np.nan
 s=str(v).strip().replace(',','').upper()
 try:return float(s[:-1])*{'K':1e3,'M':1e6,'B':1e9}[s[-1]] if s[-1] in 'KMB' else float(s)
 except:return np.nan
def duration(v):
 if pd.isna(v):return np.nan
 s=str(v).strip()
 try:return sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))))
 except:return np.nan
d=pd.read_parquet(P/'data/processed/dataset_7046_full_unfiltered.parquet')
p=pd.concat([pd.read_csv(R/'vitied_public_source'/f,dtype=str) for f in ['training_data.csv','streaming_data.csv']],ignore_index=True)
for x in [p,d]:x['url_id']=x.vid_url.str.extract(r'/(?:video|photo)/(\d+)',expand=False);x['scrape']=pd.to_datetime(x.vid_scrapeTime,utc=True)
p=p.sort_values('scrape').drop_duplicates('url_id',keep='last');m=d.merge(p,on='url_id',suffixes=('_pkg','_pub'),validate='one_to_one')
rows=[];examples=[]
for col in ['vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','vid_duration','vid_postTime','vid_scrapeTime']:
 a=m[col+'_pkg'];b=m[col+'_pub']
 if col.endswith('Time'):a=pd.to_datetime(a,utc=True);b=pd.to_datetime(b,utc=True);eq=(a==b)|(a.isna()&b.isna())
 else:
  fn=duration if col=='vid_duration' else count;a=a.map(fn);b=b.map(fn);eq=np.isclose(a,b,rtol=0,atol=1e-6,equal_nan=True)
 rows.append({'field':col,'n':len(m),'mismatch_after_normalization':int((~eq).sum())})
 for j in m.index[~eq][:10]:examples.append({'field':col,'id':m.loc[j,'url_id'],'package':m.loc[j,col+'_pkg'],'public':m.loc[j,col+'_pub']})
pd.DataFrame(rows).to_csv(O/'normalized_provenance_FINAL.csv',index=False);pd.DataFrame(examples).to_csv(O/'normalized_mismatch_examples_FINAL.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False));print(pd.DataFrame(examples).to_string(index=False))
