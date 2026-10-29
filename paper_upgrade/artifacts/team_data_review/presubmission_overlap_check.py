from pathlib import Path
import re,json,hashlib,unicodedata,difflib
import pandas as pd
import fitz
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent
V=R/'paper_upgrade/aciids_lncs_draft/submission_v3.pdf'
P=R/'paper_upgrade/team_reference/accepted_aicon2026'
B=next(P.glob('*.pdf'))
texts={'v3':'\n'.join(p.get_text() for p in fitz.open(V)),'aicon':(P/'accepted_text.txt').read_text(encoding='utf8')}
def body(t):
 t=unicodedata.normalize('NFKC',t)
 t=re.split(r'(?im)^\s*References\s*$',t)[0]
 t=re.sub(r'(?<=\w)[-‐‑]\s*\n\s*(?=\w)','',t)
 # Remove extracted page furniture before sentence matching.
 t=re.sub(r'(?m)^\s*(?:\d+\s*)?(?:Nga Le-Thi-Thu et al\.|Duration Missingness in Creator Cold-Start Ranking).*$','',t)
 t=re.sub(r'(?m)^\s*\d+\s*$','',t)
 return re.sub(r'\s+',' ',t).strip()
def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
b={k:body(t) for k,t in texts.items()}
sent={k:[s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])',t) if len(norm(s).split())>=12] for k,t in b.items()}
rows=[]
for s in sent['v3']:
 ratios=[difflib.SequenceMatcher(None,norm(s).split(),norm(t).split(),autojunk=False).ratio() for t in sent['aicon']]
 j=max(range(len(ratios)),key=ratios.__getitem__)
 rows.append(dict(v3_sentence=s,aicon_closest_sentence=sent['aicon'][j],token_sequence_similarity=ratios[j],exact_normalized=norm(s)==norm(sent['aicon'][j])))
matches=pd.DataFrame(rows).sort_values('token_sequence_similarity',ascending=False)
matches.to_csv(O/'PRESUBMISSION_sentence_overlap.csv',index=False)
x,y=norm(b['v3']).split(),norm(b['aicon']).split()
blocks=difflib.SequenceMatcher(None,x,y,autojunk=False).get_matching_blocks()
phrases=sorted([dict(words=m.size,phrase=' '.join(x[m.a:m.a+m.size])) for m in blocks if m.size>=5],key=lambda z:-z['words'])
pd.DataFrame(phrases).to_csv(O/'PRESUBMISSION_shared_phrases.csv',index=False)
images={};figs={}
for name,pdf in [('v3',V),('aicon',B)]:
 doc=fitz.open(pdf); hashes=[]; pages=[]
 for i,page in enumerate(doc):
  if re.search(r'Fig\.?\s*[123]',page.get_text()):pages.append(i+1)
  for obj in page.get_images():
   try:hashes.append(hashlib.sha256(doc.extract_image(obj[0])['image']).hexdigest())
   except Exception:pass
 images[name]=set(hashes);figs[name]=pages
summary={'v3_pdf_pages':len(fitz.open(V)),'aicon_pdf_pages':len(fitz.open(B)),'v3_sentences_min12words':len(sent['v3']),'aicon_sentences_min12words':len(sent['aicon']),'exact_normalized_sentences_min12words':int(matches.exact_normalized.sum()),'max_sentence_token_similarity':float(matches.token_sequence_similarity.max()),'max_matching_block_words':max([p['words'] for p in phrases],default=0),'v3_embedded_raster_hashes':len(images['v3']),'aicon_embedded_raster_hashes':len(images['aicon']),'shared_embedded_raster_hashes':len(images['v3']&images['aicon']),'figure_caption_pages':figs,'v3_sha256':hashlib.sha256(V.read_bytes()).hexdigest(),'aicon_sha256':hashlib.sha256(B.read_bytes()).hexdigest()}
(O/'PRESUBMISSION_overlap_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2));print(matches.head(4).to_string(index=False));print(pd.DataFrame(phrases).head(8).to_string(index=False))
