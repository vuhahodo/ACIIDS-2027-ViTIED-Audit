from pathlib import Path
import hashlib,json,sys,subprocess,importlib.util,io,contextlib,re
import pandas as pd
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;A=R/'paper_upgrade/artifacts';B=A/'reproduction_bundle'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
guard=[p for p in (A/'standard_ab_v2').rglob('*') if p.is_file()]+[p for p in B.rglob('*') if p.is_file()]
before={str(p):sha(p) for p in guard}
mf=pd.read_csv(B/'MANIFEST.csv');rows=[]
for _,r in mf.iterrows():
 p=(R/r.relative_path).resolve();inside=p.is_relative_to(R)
 rows.append(dict(path=r.relative_path,exists=p.is_file(),within_workspace=inside,hash_matches=p.is_file() and sha(p)==r.sha256,bytes_match=p.is_file() and p.stat().st_size==r.bytes))
pd.DataFrame(rows).to_csv(O/'VERIFY_G4_manifest_checks.csv',index=False)
cwd=O/'G4_clean_work';cwd.mkdir(exist_ok=True)
proc=subprocess.run([sys.executable,'-I','-B','-X','utf8',str(B/'smoke_test.py')],cwd=cwd,text=True,capture_output=True)
(O/'VERIFY_G4_clean_smoke.txt').write_text(proc.stdout+proc.stderr,encoding='utf8')
print('clean_smoke_exit',proc.returncode,'cwd_empty_after',not any(cwd.iterdir()))
spec=importlib.util.spec_from_file_location('reviewed_g4_smoke',B/'smoke_test.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
tests=[]
for mode in ['macro','pred']:
 with contextlib.redirect_stdout(io.StringIO()) as cap:val=m.run_smoke_test(tamper_mode=mode)
 tests.append(dict(test='existing_negative_'+mode,returned=val,expected=False,pass_check=val is False,detail=cap.getvalue()))
# Independent probe: canonical v3 macro is wrong while artifact mirror stays correct.
fixture=O/'G4_macro_fixture';(fixture/'tables_v3').mkdir(parents=True,exist_ok=True)
v2=R/'paper_upgrade/aciids_lncs_draft/numbers_v2.tex';canonical=R/'paper_upgrade/aciids_lncs_draft/tables_v3/numbers_v3.tex'
(fixture/'numbers_v2.tex').write_bytes(v2.read_bytes())
text=canonical.read_text();wrong=text.replace('\\newcommand{\\vOrigPoolDeltaCBBA}{+0.030}','\\newcommand{\\vOrigPoolDeltaCBBA}{+0.999}')
assert wrong!=text
(fixture/'tables_v3/numbers_v3.tex').write_text(wrong)
m.DRAFT_DIR=fixture
with contextlib.redirect_stdout(io.StringIO()) as cap:val=m.run_smoke_test()
tests.append(dict(test='wrong_canonical_v3_macro_correct_artifact_mirror',returned=val,expected=False,pass_check=val is False,detail=cap.getvalue()))
pd.DataFrame(tests).to_csv(O/'VERIFY_G4_negative_tests.csv',index=False)
after={str(p):sha(p) for p in guard}
pd.DataFrame([dict(path=str(p.relative_to(R)),before=before[str(p)],after=after[str(p)],unchanged=before[str(p)]==after[str(p)]) for p in guard]).to_csv(O/'VERIFY_G4_guard_hashes.csv',index=False)
print('manifest_entries',len(mf),'failed_entries',sum(not all(x[k] for k in ['exists','within_workspace','hash_matches','bytes_match']) for x in rows))
print('manifest_failures',[x for x in rows if not x['hash_matches']]);print('negative_tests',[(x['test'],x['returned'],x['pass_check']) for x in tests]);print('historical_or_bundle_modified',sum(before[k]!=after[k] for k in before));print('pdf_manifest',mf[mf.relative_path.str.endswith('submission_v3.pdf')].to_dict('records'));print('stale_model_comparison_included',mf.relative_path.str.endswith('/model_comparison.csv').any())
print('actual_bundle_files',[str(p.relative_to(B)) for p in B.rglob('*') if p.is_file()])
