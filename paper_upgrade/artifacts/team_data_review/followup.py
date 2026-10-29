exec(compile('', '<empty>', 'exec'))
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import spearmanr, kendalltau
O=Path(__file__).parent; P=Path(r'D:\Change_C_to_D\Downloads\TikTok_ViralScore_AI_GitHub\TikTok_ViralScore_AI');R=Path('paper_upgrade/artifacts')
d=pd.read_parquet(P/'data/processed/dataset_7046_full_unfiltered.parquet');d['id']=d.vid_url.str.extract(r'/video/(\d+)',expand=False)
p=pd.concat([pd.read_csv(R/'vitied_public_source'/f,dtype={'vid_id':str}) for f in ['training_data.csv','streaming_data.csv']],ignore_index=True);p['id']=p.vid_url.str.extract(r'/(?:video|photo)/(\d+)',expand=False)
mapping=p[['vid_id','id']].drop_duplicates();mapping.to_csv(O/'public_id_mapping.csv',index=False)
pd.DataFrame([{'mapping_rows':len(mapping),'public_ids':mapping.vid_id.nunique(),'url_ids':mapping.id.nunique(),'id_maps_to_multiple_urls':int((mapping.groupby('vid_id').id.nunique()>1).sum()),'url_maps_to_multiple_ids':int((mapping.groupby('id').vid_id.nunique()>1).sum())}]).to_csv(O/'id_bijection.csv',index=False)
for x in [p,d]:x['time']=pd.to_datetime(x.vid_scrapeTime,utc=True)
same=d.merge(p,on=['id','time'],suffixes=('_pkg','_pub'))
latest=p.sort_values('time').drop_duplicates('id',keep='last'); m=d.merge(latest,on='id',suffixes=('_pkg','_pub'))
rows=[]
for label,frame in [('same_scrape',same),('latest',m)]:
 for col in ['vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','vid_duration_sec']:
    a=pd.to_numeric(frame[col+'_pkg'],errors='coerce');b=pd.to_numeric(frame[col+'_pub'],errors='coerce');eq=(a==b)|(a.isna()&b.isna());diff=(a-b).astype(float)
    rows.append({'comparison':label,'field':col,'rows':len(frame),'mismatch':int((~eq).sum()),'median_abs_diff':diff.abs().median(),'max_abs_diff':diff.abs().max()})
pd.DataFrame(rows).to_csv(O/'snapshot_aligned.csv',index=False)
# Recompute saved predictions' reported evaluation; do not deserialize models.
t=pd.read_csv(P/'data/processed/splits/test_split_with_predictions.csv');cs=[]
for name,g in t.groupby('user_name'):
 if len(g)>=5 and g.target_normalized_gaussian.std()>1e-6 and g.final_predicted_score.std()>1e-6:cs.append(spearmanr(g.target_normalized_gaussian,g.final_predicted_score).statistic)
k=max(1,int(len(t)*.1));precision=len(set(np.argsort(t.target_normalized_gaussian)[-k:])&set(np.argsort(t.final_predicted_score)[-k:]))/k
pd.DataFrame([{'test_rows':len(t),'test_creators':t.user_name.nunique(),'eligible_macro_creators':len(cs),'macro_rho':np.mean(cs),'creator_sd_ddof0':np.std(cs),'precision10':precision,'kendall':kendalltau(t.target_normalized_gaussian,t.final_predicted_score).statistic}]).to_csv(O/'recomputed_saved_predictions.csv',index=False)
splits=[pd.read_csv(P/f'data/processed/splits/{s}_split.csv') for s in ['train','val','test']]
pd.DataFrame([{'split':name,'rows':len(x),'creators':x.user_name.nunique()} for name,x in zip(['train','val','test'],splits)]).to_csv(O/'split_counts.csv',index=False)
pd.DataFrame([{'pair':f'{i}-{j}','overlap':len(set(splits[i].user_name)&set(splits[j].user_name))} for i,j in [(0,1),(0,2),(1,2)]]).to_csv(O/'split_overlap.csv',index=False)
pd.DataFrame([{'file':str(f.relative_to(P)),'line':i,'text':line} for f in [P/'train.py',*sorted((P/'src').glob('*.py')),P/'README.md',P/'data/DATASET_EXPLANATION.md'] for i,line in enumerate(f.read_text(encoding='utf-8').splitlines(),1)]).to_csv(O/'code_evidence.csv',index=False)
print(pd.read_csv(O/'snapshot_aligned.csv').to_string(index=False));print(pd.read_csv(O/'id_bijection.csv').to_string(index=False));print(pd.read_csv(O/'recomputed_saved_predictions.csv').to_string(index=False))
