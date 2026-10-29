from pathlib import Path
import sys,hashlib,subprocess,importlib.util,contextlib,io,json
import pandas as pd
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;A=R/'paper_upgrade/artifacts';B=A/'reproduction_bundle'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mf=pd.read_csv(B/'MANIFEST.csv');guard=list({(R/p).resolve() for p in mf.relative_path}|{p for p in B.rglob('*') if p.is_file()})
before={str(p):sha(p) for p in guard}
cwd=O/'G4c_clean_cwd';cwd.mkdir(exist_ok=True);assert not any(cwd.iterdir())
code="import importlib.util,sys;from pathlib import Path;p=Path(sys.argv[1]);s=importlib.util.spec_from_file_location('g4c_smoke',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);sys.exit(0 if m.run_smoke_test() else 1)"
proc=subprocess.run([sys.executable,'-I','-B','-X','utf8','-c',code,str(B/'smoke_test.py')],cwd=cwd,text=True,capture_output=True)
(O/'VERIFY_G4c_positive_smoke.txt').write_text(proc.stdout+proc.stderr)
spec=importlib.util.spec_from_file_location('g4c_checks',B/'smoke_test.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
real=R/'paper_upgrade/aciids_lncs_draft/tables_v3/numbers_v3.tex';wrong=O/'G4c_wrong_canonical.tex';txt=real.read_text();bad=txt.replace('\\newcommand{\\vOrigPoolDeltaCBBA}{+0.030}','\\newcommand{\\vOrigPoolDeltaCBBA}{+0.999}');assert bad!=txt;wrong.write_text(bad)
cap=io.StringIO()
with contextlib.redirect_stdout(cap),contextlib.redirect_stderr(cap):neg=m.run_smoke_test(override_canonical_v3=wrong)
(O/'VERIFY_G4c_canonical_negative.txt').write_text(cap.getvalue())
fixture=O/'G4c_cache_fixture';cache=fixture/'__pycache__';cache.mkdir(parents=True,exist_ok=True);sentinel=cache/'sentinel.txt';sentinel.write_text('must remain unchanged');old=sha(sentinel)
cap=io.StringIO()
with contextlib.redirect_stdout(cap),contextlib.redirect_stderr(cap):cache_result=m.check_quarantine(fixture)
(O/'VERIFY_G4c_cache_negative.txt').write_text(cap.getvalue())
checks=[]
for _,r in mf.iterrows():
 p=R/r.relative_path;checks.append(dict(path=r.relative_path,hash_matches=sha(p)==r.sha256,bytes_match=p.stat().st_size==r.bytes))
pd.DataFrame(checks).to_csv(O/'VERIFY_G4c_manifest_checks.csv',index=False)
after={str(p):sha(p) for p in guard}
summary=dict(positive_exit=proc.returncode,positive_clean_cwd_still_empty=not any(cwd.iterdir()),canonical_wrong_returns_false=neg is False,cache_present_returns_false=cache_result is False,cache_directory_preserved=cache.is_dir(),cache_sentinel_hash_unchanged=sentinel.exists() and sha(sentinel)==old,real_bundle_has_no_pycache=not any(B.rglob('__pycache__')),manifest_entries=len(checks),manifest_failures=sum(not(x['hash_matches'] and x['bytes_match']) for x in checks),guarded_files_unchanged=all(before[k]==after[k] for k in before),incorrect_09996_absent='0.9996' not in (B/'EXCLUSIONS_AND_LIMITATIONS.md').read_text(),bundle_file_hashes={p.name:sha(p) for p in B.iterdir() if p.is_file()})
(O/'VERIFY_G4c_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
