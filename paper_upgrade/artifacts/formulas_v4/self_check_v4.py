"""Independent numeric/structure/file guard checks; outputs only in formulas_v4."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import difflib
import numpy as np
import pandas as pd
import fitz
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
DRAFT = ROOT/"paper_upgrade/aciids_lncs_draft"
source = (DRAFT/"submission_v4.tex").read_text(encoding="utf-8")
original = (DRAFT/"submission_v3.tex").read_text(encoding="utf-8")
macro_source = (DRAFT/"numbers_v4.tex").read_text(encoding="utf-8")
macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]+)\}", macro_source))
rows = pd.read_csv(ROOT/"paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv")
rows = rows[(rows.snapshot == "latest") & (rows.target == "y1")]
numeric = []
expected_p, expected_n = [], []
for _, g in rows.groupby("seed"):
    y = g.y_true.to_numpy()
    k = int(np.ceil(.1*len(g)))
    weights = np.log(2)/np.log(np.arange(2, k+2))
    gains = y-y.min()
    expected_p.append(k/len(g))
    expected_n.append(gains.mean()*sum(weights)/sum(sorted(gains, reverse=True)[:k]*weights))
expected = {"vFourRandomP": np.mean(expected_p), "vFourRandomN": np.mean(expected_n)}
decomposed = {}
for budget in ["B", "B_E5"]:
    u = rankdata(rows.y_true)
    v = rankdata(rows["pred_CatBoost_"+budget])
    ub = np.empty(len(u)); vb = np.empty(len(v))
    groups = rows.user_name.to_numpy()
    for creator in pd.unique(groups):
        ix = groups == creator
        ub[ix] = u[ix].mean(); vb[ix] = v[ix].mean()
    denom = np.linalg.norm(u-u.mean())*np.linalg.norm(v-v.mean())
    decomposed[budget] = [np.dot(ub-u.mean(), vb-v.mean())/denom,
                          np.dot(u-ub, v-vb)/denom]
expected["vFourRankBetweenGain"] = decomposed["B_E5"][0]-decomposed["B"][0]
expected["vFourRankWithinGain"] = decomposed["B_E5"][1]-decomposed["B"][1]
for name, value in expected.items():
    rendered = format(value, "+.4f" if "Rank" in name else ".4f")
    numeric.append({"macro": name, "recomputed": value, "expected_rendered": rendered,
                    "actual_rendered": macros[name], "matches": rendered == macros[name]})
assert all(row["matches"] for row in numeric)
pd.DataFrame(numeric).to_csv(OUT/"independent_numeric_checks.csv", index=False)

guard = json.loads((OUT/"original_guard_hashes.json").read_text(encoding="utf-8"))
guard_result = []
for relative, digest in guard.items():
    path = ROOT/relative
    current = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "MISSING"
    guard_result.append({"path": relative, "expected_sha256": digest, "actual_sha256": current,
                         "unchanged": current == digest})
pd.DataFrame(guard_result).to_csv(OUT/"original_guard_check.csv", index=False)
assert all(row["unchanged"] for row in guard_result)

result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s",
                         "paper_upgrade/benchmark_scripts", "-p", "test_task_b9*.py", "-v"],
                        cwd=ROOT, capture_output=True, text=True)
(OUT/"tests.txt").write_text(result.stdout+result.stderr, encoding="utf-8")
assert result.returncode == 0
result = subprocess.run([sys.executable, "-B", "paper_upgrade/benchmark_scripts/task_b92_make_v4_numbers.py", "--check"],
                        cwd=ROOT, capture_output=True, text=True)
(OUT/"macro_check.txt").write_text(result.stdout+result.stderr, encoding="utf-8")
assert result.returncode == 0

pdf = fitz.open(DRAFT/"submission_v4.pdf")
text_pages = [page.get_text() for page in pdf]
assert len(pdf) <= 15 and all("??" not in t for t in text_pages)
assert "For the primary outcome" in text_pages[0]
assert "% TODO(owner, before 31 Oct 2026)" in source
log = (DRAFT/"submission_v4.log").read_text(errors="replace")
overfull = [float(v) for v in re.findall(r"Overfull \\hbox \(([0-9.]+)pt", log)]
assert max(overfull, default=0.) <= 1.
pages = OUT/"pages"
pages.mkdir(exist_ok=True)
for i, page in enumerate(pdf, 1):
    page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), alpha=False).save(pages/f"page_{i:02}.png")
(OUT/"v4_extracted_text.txt").write_text("\n\n".join(f"PAGE {i}\n"+t for i,t in enumerate(text_pages, 1)), encoding="utf-8")
(OUT/"v3_to_v4.diff").write_text("".join(difflib.unified_diff(original.splitlines(True), source.splitlines(True),
                                                            fromfile="submission_v3.tex", tofile="submission_v4.tex")), encoding="utf-8")
hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
          for path in [DRAFT/"submission_v4.tex", DRAFT/"submission_v4.pdf", DRAFT/"numbers_v4.tex", DRAFT/"tables_v4/tab_main.tex"]}
summary = {"pages": len(pdf), "unresolved_references": False, "overfull_pt": overfull,
           "formula_unit_tests": 16, "independent_macro_checks": len(numeric),
           "protected_existing_files": len(guard_result), "protected_file_changes": 0,
           "hashes": hashes, "verdict": "Self-checks complete; independent team verification pending"}
(OUT/"self_check_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
