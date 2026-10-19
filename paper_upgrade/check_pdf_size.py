import re, sys, os

pdf_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..', 'HocTap', 'NCKH_2026', 'RIVF', 'paper_upgrade', 'aciids_lncs_draft', 'submission_lncs.pdf')
pdf_path = r'd:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft\submission_lncs.pdf'

with open(pdf_path, 'rb') as f:
    data = f.read()

print(f"PDF file size: {len(data)} bytes")

for m in re.finditer(rb'/MediaBox\s*\[([^\]]+)\]', data):
    vals = m.group(1).decode('latin-1', errors='replace').strip()
    print(f"MediaBox: [{vals}]")

for m in re.finditer(rb'/CropBox\s*\[([^\]]+)\]', data):
    vals = m.group(1).decode('latin-1', errors='replace').strip()
    print(f"CropBox: [{vals}]")
