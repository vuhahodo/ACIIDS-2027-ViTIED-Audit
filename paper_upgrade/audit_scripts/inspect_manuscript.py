import re

with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")

for i, l in enumerate(lines, 1):
    clean = l.replace('$$', '')
    if clean.count('$') % 2 != 0:
        print(f"Line {i} unbalanced $: {repr(l.strip()[:100])}")

print("\n--- Searching for specific corruptions in MANUSCRIPT_RECONSTRUCTED.md ---")
full_text = "".join(lines)

patterns = [
    (r'\\n', "literal slash-n"),
    (r'\\\\(rho|Delta)', "doubled backslash"),
    (r'\$-value', "$-value"),
    (r'ordering\s+>', "ordering >"),
    (r'progression\s+>', "progression >"),
    (r'(?<![A-Za-z0-9])>\s*B\$', "> B$"),
    (r'>B\$', ">B$"),
    (r'(?<!\$)\b\d+\.\d+\$', "number ending with $ but no leading $"),
    (r'(?<!\$)\b\d+,\d+(\.\d+)?\$', "comma-number ending with $ but no leading $"),
    (r'(?<!\$)%\$', "%$"),
    (r'\{\\text\{adj\}\}', "{\\text{adj}}"),
    (r'=\s*-0\.9998\$', "=-0.9998$"),
    (r'=\s*0\.8412\$', "=0.8412$"),
    (r'ho\s*=', "ho="),
    (r'ho\s*>', "ho>"),
    (r'6/15', "6/15"),
    (r'14/15', "14/15")
]

for pat, desc in patterns:
    matches = list(re.finditer(pat, full_text))
    print(f"{desc} ({pat}): {len(matches)} matches")
    for m in matches[:5]:
        start = max(0, m.start() - 30)
        end = min(len(full_text), m.end() + 30)
        print(f"   Context: {repr(full_text[start:end])}")
