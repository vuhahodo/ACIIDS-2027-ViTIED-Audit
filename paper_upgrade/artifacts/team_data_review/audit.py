from pathlib import Path
import json
import pandas as pd
import numpy as np
from scipy.stats import spearmanr

O=Path(__file__).parent
P=Path(r'D:\Change_C_to_D\Downloads\TikTok_ViralScore_AI_GitHub\TikTok_ViralScore_AI')
R=Path('paper_upgrade/artifacts')
d=pd.read_parquet(P/'data/processed/dataset_7046_full_unfiltered.parquet')
pub=pd.concat([pd.read_csv(R/'vitied_public_source'/f, dtype={'vid_id':str}) for f in ['training_data.csv','streaming_data.csv']],ignore_index=True)
d['id']=d.vid_url.str.extract(r'/video/(\d+)',expand=False)
pub['id']=pub.vid_url.str.extract(r'/(?:video|photo)/(\d+)',expand=False)
summary={'package_rows':len(d),'package_ids':d.id.nunique(),'package_creators':d.user_name.nunique(),'public_rows':len(pub),'public_ids':pub.id.nunique(),'public_creators':pub.user_name.nunique(),'ids_outside_public':int((~d.id.isin(pub.id)).sum()),'package_duplicate_ids':int(d.id.duplicated().sum()),'package_url_id_missing':int(d.id.isna().sum()),'public_column_id_url_mismatch':int((pub.vid_id!=pub.id).sum())}
rows=[]; examples=[]
for col in ['vid_nview','vid_nlike','vid_ncomment','vid_nshare','vid_nsave','vid_postTime','vid_scrapeTime','vid_duration','vid_duration_sec']:
    merged=d[['id',col]].merge(pub[['id',col]],on='id',suffixes=('_p','_s'))
    a,b=merged[col+'_p'],merged[col+'_s']
    if col.endswith('Time'):
        a=pd.to_datetime(a,utc=True,errors='coerce'); b=pd.to_datetime(b,utc=True,errors='coerce')
    elif col!='vid_duration':
        a=pd.to_numeric(a,errors='coerce'); b=pd.to_numeric(b,errors='coerce')
    eq=(a==b)|(a.isna()&b.isna())
    merged['eq']=eq
    anyeq=merged.groupby('id').eq.any()
    rows.append({'field':col,'mismatch_all_public_snapshots':int((~anyeq).sum()),'matched_ids':len(anyeq),'snapshot_pair_mismatches':int((~eq).sum())})
    examples.extend(merged.loc[~eq].head(10).assign(field=col).to_dict('records'))
pd.DataFrame(rows).to_csv(O/'provenance.csv',index=False)
pd.DataFrame(examples).to_csv(O/'mismatch_examples.csv',index=False)
for name in ['training_data_goc.csv','streaming_data_goc.csv']:
    x=pd.read_csv(P/'data/raw'/name,dtype=str)
    summary[name+'_rows']=len(x); summary[name+'_raw_unique_ids']=x.vid_id.nunique(); summary[name+'_url_unique_ids']=x.vid_url.str.extract(r'/video/(\d+)',expand=False).nunique()
summary['needs_review']=int(d.needs_review.sum()); summary['transcript_missing']=int(d.transcript_full.fillna('').str.strip().eq('').sum()); summary['view_under100']=int((d.vid_nview<100).sum())
summary.update({'quality_'+str(k):int(v) for k,v in d.data_quality_flag.value_counts().items()})
flags=pd.DataFrame({'creator':d.user_name,'review':d.needs_review.astype(int),'lyrics':d.data_quality_flag.eq('LYRICS_NOISE_MASKED').astype(int),'ad':d.isAd.fillna(False).astype(int)})
creator=flags.groupby('creator').agg(['sum','mean','count']); creator.to_csv(O/'creator_quality.csv')
for f in ['review','lyrics','ad']:
    rates=flags.groupby('creator')[f].mean(); counts=flags.groupby('creator')[f].sum()
    summary[f+'_creator_rate_mean']=rates.mean();summary[f+'_creator_rate_sd']=rates.std();summary[f+'_top10_creator_share']=counts.nlargest(10).sum()/max(counts.sum(),1)
    summary[f+'_creators_with_any']=int((counts>0).sum())
age=(pd.to_datetime(d.vid_scrapeTime,utc=True)-pd.to_datetime(d.vid_postTime,utc=True)).dt.total_seconds()/3600
w=d.vid_nview+3*d.vid_nlike+5*d.vid_ncomment+7*d.vid_nshare.fillna(d.vid_nshare.median())+4*d.vid_nsave
y=np.log1p(w.astype(float).clip(upper=w.quantile(.99))/age.clip(lower=1))
flags['y_audit_only']=y;flags['bin']=pd.qcut(y.rank(method='first'),10,labels=False)
flags.groupby('bin').agg(n=('review','size'),review_rate=('review','mean'),lyrics_rate=('lyrics','mean'),y_mean=('y_audit_only','mean')).to_csv(O/'quality_target_deciles.csv')
summary['review_y_spearman']=spearmanr(flags.review,y).statistic;summary['lyrics_y_spearman']=spearmanr(flags.lyrics,y).statistic
new=d.columns[d.columns.get_loc('duration_s'):].tolist()
pd.DataFrame([{'column':c,'missing':int(d[c].isna().sum()),'unique':d[c].nunique(),'common_values':str(d[c].astype(str).value_counts().head(5).to_dict())} for c in new]).to_csv(O/'new_columns.csv',index=False)
# Association with old hook is diagnostic only, never a modelling input.
checks=[]
for _,r in d.iterrows():
    try: h=json.loads(r.hook)
    except Exception: continue
    texts=[];speech=[];changes=0
    for v in h.values():
        if not isinstance(v,dict):continue
        texts.extend(str(z.get('content','')) for z in (v.get('on_screen_text') or []) if isinstance(z,dict))
        s=v.get('speech');s=s.get('content','') if isinstance(s,dict) else ''
        if s:speech.extend(str(s).split())
        vis=v.get('visual') or {}; changes+=bool(vis.get('change')) if isinstance(vis,dict) else 0
    ost=str(r.on_screen_text or '').strip()
    checks.append({'id':r.id,'ost_nonempty':bool(ost),'ost_exact_hook_segment':ost in texts if ost else False,'ost_substring_hook':any(ost in t or t in ost for t in texts if t) if ost else False,'hook_speech_wps5':len(speech)/5,'wps':r.words_per_second,'hook_change_any':changes>0,'transition':r.has_visual_transition})
c=pd.DataFrame(checks);c.to_csv(O/'hook_overlap_diagnostics.csv',index=False)
summary['hook_parse_rows']=len(c);summary['ost_nonempty']=int(c.ost_nonempty.sum());summary['ost_exact_hook_segment']=int(c.ost_exact_hook_segment.sum());summary['ost_substring_hook']=int(c.ost_substring_hook.sum());summary['wps_equals_hook5']=int(np.isclose(c.wps,c.hook_speech_wps5).sum());summary['transition_agreement_hook_change']=float((c.transition==c.hook_change_any).mean())
pd.read_csv(R/'standard_ab_v2/selection_audit.csv').to_csv(O/'selection_audit.csv',index=False)
report=json.loads((P/'results/test_evaluation_report.json').read_text(encoding='utf-8'))
pd.DataFrame([report['metrics']]).to_csv(O/'reported_metrics_NOT_reproduced.csv',index=False)
pd.DataFrame([summary]).to_csv(O/'summary.csv',index=False)
print(json.dumps(summary,indent=2,default=str));print(pd.DataFrame(rows).to_string(index=False));print(flags.groupby('bin')[['review','lyrics']].mean().to_string());print(pd.read_csv(O/'new_columns.csv').to_string(index=False))
