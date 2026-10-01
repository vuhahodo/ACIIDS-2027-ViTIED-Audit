from pathlib import Path

p = Path(__file__).with_name("main_lncs.tex")
s = p.read_text(encoding="utf-8")
s = s.replace("leakage-free, reproducible empirical benchmark", "leakage-audited, reproducible empirical benchmark")
s = s.replace("6 clean video duration and temporal metadata features", "6 duration and temporal metadata features")
s = s.replace("comprehensive combination of publication-observable metadata and text with first-five-second early-observation hook descriptors", "the combined publication-observable metadata, text, and first-five-second early-observation hook descriptors")
s = s.replace("methodologically rigorous, leakage-free benchmark", "methodologically rigorous, leakage-audited benchmark")
s = s.replace("\\subsection{Feature Attribution via TreeSHAP}\\begin{figure}", "\\subsection{Feature Attribution via TreeSHAP}\n\\begin{figure}")
p.write_text(s, encoding="utf-8")
