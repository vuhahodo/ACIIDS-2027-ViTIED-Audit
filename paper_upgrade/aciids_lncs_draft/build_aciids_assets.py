"""Build an independent ACIIDS Springer LNCS draft from the audited draft."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "aciids_lncs_draft"
SOURCE = ROOT / "paper_upgrade" / "latex_draft" / "main.tex"


def transform_tex(text: str) -> str:
    text = text.replace(r"\documentclass[conference]{IEEEtran}", r"\documentclass[runningheads]{llncs}")
    text = text.replace("\\usepackage{cite}\n", "")
    text = text.replace("\\usepackage{algorithmic}\n", "")
    text = text.replace("\\usepackage{balance}\n", "")
    text = re.sub(r"\\def\\BibTeX\{.*?\n\n", "", text, count=1, flags=re.S)
    title = "\\title{Auditable Information-Budget Benchmarking for Multimodal Short-Video Engagement under Cold-Start Constraints}\n\\author{Anonymous Author(s)}\n\\institute{Anonymous submission to ACIIDS 2027}\n"
    text = re.sub(r"\\title\{.*?\}\n\n\\author\{.*?\n\}\n", lambda _: title, text, count=1, flags=re.S)
    keywords = r"\keywords{TikTok engagement velocity \and information budgets \and creator-disjoint evaluation \and data leakage \and multimodal hooks}"
    text = re.sub(r"\\begin\{IEEEkeywords\}.*?\\end\{IEEEkeywords\}", lambda _: keywords, text, count=1, flags=re.S)
    text = text.replace(r"\begin{table*}", r"\begin{table}").replace(r"\end{table*}", r"\end{table}")
    text = text.replace("\\balance\n", "").replace("\\bibliographystyle{IEEEtran}\n\\bibliography{references}\n\n", "")
    fig1 = r'''\begin{figure}[t]
\centering
\includegraphics[width=\textwidth]{figures/aciids_workflow.png}
\caption{Auditable cold-start workflow: observation-time budgets are quarantined before creator-disjoint evaluation.}
\label{fig:workflow}
\end{figure}
'''
    fig2 = r'''\begin{figure}[t]
\centering
\includegraphics[width=0.96\textwidth]{figures/model_performance.png}
\caption{Mean Spearman rank correlation across the four audited information budgets; error bars show seed standard deviations.}
\label{fig:performance}
\end{figure}
'''
    fig3 = r'''\begin{figure}[t]
\centering
\includegraphics[width=0.86\textwidth]{figures/shap_groups.png}
\caption{TreeSHAP group importance for CatBoost Budget D. The attribution profile is descriptive, not causal.}
\label{fig:shap}
\end{figure}
'''
    text = text.replace(r"\section{Dataset Construction \& Information Budget Taxonomy}", fig1 + r"\section{Dataset Construction \& Information Budget Taxonomy}", 1)
    text = text.replace(r"\subsection{Main Predictive Benchmark}", fig2 + r"\subsection{Main Predictive Benchmark}", 1)
    text = text.replace(r"\subsection{Feature Attribution via TreeSHAP}", r"\subsection{Feature Attribution via TreeSHAP}" + fig3, 1)
    text = text.replace("\\maketitle\n", "\\maketitle\n\\noindent\\textit{Draft for ACIIDS 2027; quantitative claims remain tied to the frozen audit artifacts.}\n", 1)
    return text


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    (OUT / "main_lncs.tex").write_text(transform_tex(SOURCE.read_text(encoding="utf-8")), encoding="utf-8")
    (OUT / "references.bib").write_text((ROOT / "paper_upgrade/latex_draft/references.bib").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "ACIIDS_DRAFT_STATUS.md").write_text("# ACIIDS 2027 LNCS Draft Status\n\nIndependent Springer LNCS conversion generated from the audited IEEE draft. The IEEE draft, source code, data, and accepted artifacts remain unchanged.\n\n- Target: `\\documentclass[runningheads]{llncs}`.\n- Figures: workflow, model performance, and SHAP group importance.\n- Scientific claims: preserved from the audit-backed draft.\n- Page count: not yet verified; requires Springer LNCS compilation.\n- Remaining work: expand discussion toward 12--15 pages after compilation.\n", encoding="utf-8")


if __name__ == "__main__":
    main()
