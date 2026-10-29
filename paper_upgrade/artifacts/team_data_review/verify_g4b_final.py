from pathlib import Path
import hashlib,sys,importlib.util,contextlib,io,json
import pandas as pd
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;A=R/'paper_upgrade/artifacts';B=A/'reproduction_bundle'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
guard=[p for p in (A/'standard_ab_v2').rglob('*') if p.is_file()]+[p for p in B.rglob('*') if p.is_file()]+[R/'paper_upgrade/aciids_lncs_draft/submission_v3.tex',R/'paper_upgrade/aciids_lncs_draft/submission_v3.pdf']
before={str(p):sha(p) for p in guard}
mf=pd.read_csv(B/'MANIFEST.csv');rows=[]
for _,r in mf.iterrows():
 p=(R/r.relative_path).resolve()
 rows.append(dict(path=r.relative_path,exists=p.is_file(),within_workspace=p.is_relative_to(R),hash_matches=p.is_file() and sha(p)==r.sha256,bytes_match=p.is_file() and p.stat().st_size==r.bytes))
pd.DataFrame(rows).to_csv(O/'VERIFY_G4b_manifest_checks.csv',index=False)
fixture=O/'G4b_bundle_fixture';fixture.mkdir(exist_ok=True)
for name in ['README_REPRODUCE.md','MANIFEST.csv','EXCLUSIONS_AND_LIMITATIONS.md','smoke_test.py']:(fixture/name).write_bytes((B/name).read_bytes())
spec=importlib.util.spec_from_file_location('g4b_reviewed',B/'smoke_test.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.BUNDLE_DIR=fixture
# Guard any deletion attempt instead of allowing the review to delete existing files.
def deny_delete(p):raise RuntimeError('READ_ONLY_GUARD: checker attempted directory deletion')
m.shutil.rmtree=deny_delete
tests=[]
def run(name,call,expected):
 stream=io.StringIO()
 try:
  with contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):val=call()
  detail=stream.getvalue()
 except Exception as exc:val='exception';detail=stream.getvalue()+repr(exc)
 tests.append(dict(test=name,returned=val,expected=expected,pass_check=val==expected,detail=detail))
run('positive_isolated_bundle',lambda:m.run_smoke_test(),True)
wrong=O/'G4b_wrong_canonical.tex';text=(R/'paper_upgrade/aciids_lncs_draft/tables_v3/numbers_v3.tex').read_text();bad=text.replace('\\newcommand{\\vOrigPoolDeltaCBBA}{+0.030}','\\newcommand{\\vOrigPoolDeltaCBBA}{+0.999}');assert bad!=text;wrong.write_text(bad)
run('wrong_canonical_override_mirror_correct',lambda:m.run_smoke_test(override_canonical_v3=wrong),False)
run('wrong_prediction',lambda:m.run_smoke_test(tamper_mode='pred'),False)
run('wrong_macro_in_memory',lambda:m.run_smoke_test(tamper_mode='macro'),False)
# Test automatic canonical resolution, not merely its override facility.
draft=O/'G4b_draft_fixture';(draft/'tables_v3').mkdir(parents=True,exist_ok=True);(draft/'numbers_v2.tex').write_bytes((R/'paper_upgrade/aciids_lncs_draft/numbers_v2.tex').read_bytes());(draft/'tables_v3/numbers_v3.tex').write_text(bad);m.DRAFT_DIR=draft
run('wrong_default_canonical_mirror_correct',lambda:m.run_smoke_test(),False)
run('actual_bundle_readonly_inventory',lambda:m.check_quarantine(B),'exception')
pd.DataFrame(tests).to_csv(O/'VERIFY_G4b_tests.csv',index=False)
after={str(p):sha(p) for p in guard}
pd.DataFrame([dict(path=str(p.relative_to(R)),before=before[str(p)],after=after[str(p)],unchanged=before[str(p)]==after[str(p)]) for p in guard]).to_csv(O/'VERIFY_G4b_guard_hashes.csv',index=False)
print('manifest',len(rows),'failed',sum(not all(x[k] for k in ['exists','within_workspace','hash_matches','bytes_match']) for x in rows))
print('tests',[(t['test'],t['returned'],t['pass_check']) for t in tests]);print('changed_guard_files',sum(before[k]!=after[k] for k in before));print('actual_bytecode',[str(p.relative_to(B)) for p in B.rglob('*.pyc')]);print('required_manifest',[(n,any(x.endswith(n) for x in mf.relative_path)) for n in ['e4_contrasts.csv','llncs.cls','references.bib']]);print('stale_comparison',mf.relative_path.str.endswith('/model_comparison.csv').any());print('historical_log_hash',sha(A/'standard_ab_v2/run_log_v2.txt'))
