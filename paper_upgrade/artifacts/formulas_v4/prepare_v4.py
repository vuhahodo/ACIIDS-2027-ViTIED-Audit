"""Create the authorized v4 copy and record hashes; never overwrite original files."""
from pathlib import Path
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT / "paper_upgrade/aciids_lncs_draft"
OUT = Path(__file__).resolve().parent
destination = DRAFT / "submission_v4.tex"
assert not destination.exists(), "v4 already exists; refusing to overwrite"
protected = list(DRAFT.rglob("*"))
for dirname in ["standard_ab_v2", "inference_audit", "boosting_sensitivity", "reproduction_bundle"]:
    protected.extend((ROOT / "paper_upgrade/artifacts" / dirname).rglob("*"))
protected.extend((ROOT / "paper_upgrade/benchmark_scripts").glob("*.py"))
protected.extend([ROOT / "paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf"])
guard = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in protected if p.is_file()}
with (OUT / "original_guard_hashes.json").open("x", encoding="utf-8") as handle:
    json.dump(guard, handle, indent=2)
shutil.copyfile(DRAFT / "submission_v3.tex", destination)
source = destination.read_text(encoding="utf-8")
changes = [
    ("Duration Missingness and Evaluation Protocol in Creator Cold-Start Reach Ranking on Public ViTIED",
     "A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED"),
    ("Text adds a modest pooled gain whose interval depends on the table and representation, with no evidence of within-creator or top-decile improvement.",
     "For the primary outcome, text gains are representation-dependent and remain unresolved within creators and at the top decile."),
    ("The contribution is an auditable measurement study, not a new predictor: we quantify the evaluation-unit gap with matched fold counts, separate the contribution of the duration value from that of its zero-coding indicator, compare sparse and pretrained text representations under paired creator-cluster inference, and report which conclusions depend on the outcome horizon.",
     "We audit how evaluation unit and duration recording state alter apparent text signal, distinguishing pooled ranking from within-creator and top-decile performance."),
    ("Table~\\ref{tab:duration} shows that the duration treatment matters more than the choice of text representation.",
     "Duration treatment produces larger score changes than the text-representation contrast in these fitted specifications (Table~\\ref{tab:duration})."),
    ("The intervals we report give no evidence of improvement within creators or at the top decile.",
     "For the primary outcome, intervals give no evidence of within-creator or top-decile improvement; the variable-window growth analysis does show exploratory pooled and top-decile gains for B over A."),
    ("and the intervals give no evidence that text improves within-creator or top-decile ranking.",
     "and the primary-outcome intervals give no evidence that text improves within-creator or top-decile ranking."),
    ("Editing-oriented work examines audiovisual properties of the opening seconds \\cite{gupta2025smartedit}, and TikTok annotation work stresses human coding and agreement \\cite{grzenkowicz2025}. We use none of these content annotations; machine-generated labels would need their own validation before serving as inputs.",
     "Informative missingness can aid prediction while creating sensitivity to recording-process shifts \\cite{rockenschaub2024}. Here we audit a concrete zero-coded duration field rather than propose a missing-data method."),
]
for old, new in changes:
    assert source.count(old) == 1, old
    source = source.replace(old, new)
for key in ["gupta2025smartedit", "grzenkowicz2025"]:
    cites = re.findall(r"\\cite\{([^}]+)\}", source)
    assert all(key not in group.split(",") for group in cites)
    source = re.sub(r"^\\bibitem\{"+key+r"\}.*\n", "", source, flags=re.MULTILINE)
reference = r"\bibitem{rockenschaub2024} P.~Rockenschaub, Z.~Xian, A.~Zamanian, M.~Piperno, O.-A.~Ciora, E.~Pachl, and N.~Ahmidi, ``Robust prediction under missingness shifts,'' arXiv:2406.16484 (2024). doi: 10.48550/arXiv.2406.16484."
source = source.replace(r"\end{thebibliography}", reference+"\n"+r"\end{thebibliography}")
assert "% TODO(owner, before 31 Oct 2026)" in source
destination.write_text(source, encoding="utf-8")
with (OUT / "E1_changes.json").open("x", encoding="utf-8") as handle:
    json.dump({"replacements": changes, "removed_uncited_references": ["gupta2025smartedit", "grzenkowicz2025"],
               "new_reference_source": "https://arxiv.org/abs/2406.16484",
               "protected_file_count": len(guard)}, handle, indent=2)
print("Created submission_v4.tex; protected original files:", len(guard))
