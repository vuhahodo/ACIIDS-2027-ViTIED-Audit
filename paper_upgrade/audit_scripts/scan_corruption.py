import re

def scan_file(filepath):
    print(f"=== Scanning {filepath} ===")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Doubled backslashes in math commands
    doubled_slashes = re.findall(r'\\{2,}[a-zA-Z]+', content)
    print(f"Doubled backslashes (e.g. \\\\rho, \\\\Delta): {len(doubled_slashes)}")
    if doubled_slashes:
        print("  Sample:", list(set(doubled_slashes))[:10])

    # 2. Literal \\n inside content
    literal_slash_n = content.count('\\n')
    print(f"Literal '\\\\n': {literal_slash_n}")

    # 3. Missing math symbols (e.g. " > B$", " > C > B > A$", "$-value", "{\\text{adj}}")
    patterns = [
        r'ordering\s+>',
        r'progression\s+>',
        r'\s+>\s*B\$',
        r'\$-value',
        r'\{\\text\{adj\}\}',
        r'=\s*-0\.9998\$',
        r'=\s*0\.8412\$',
        r'\.\d+\$',
        r'6/15',
        r'14/15'
    ]
    for p in patterns:
        matches = list(re.finditer(p, content))
        print(f"Pattern '{p}': {len(matches)} matches")
        for m in matches[:5]:
            start = max(0, m.start() - 20)
            end = min(len(content), m.end() + 20)
            print(f"    Snippet: {repr(content[start:end])}")

    # 4. Dollar count check per line
    lines = content.splitlines()
    odd_dollar_lines = []
    for i, line in enumerate(lines):
        # Ignore math display blocks $$
        clean_line = line.replace('$$', '')
        if clean_line.count('$') % 2 != 0:
            odd_dollar_lines.append((i + 1, clean_line))
    print(f"Lines with unbalanced single dollars: {len(odd_dollar_lines)}")
    for line_no, line_text in odd_dollar_lines[:15]:
        print(f"  Line {line_no}: {line_text[:100]}")

scan_file('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md')
print("\n")
scan_file('paper_upgrade/artifacts/B07_MANUSCRIPT_AUDIT.md')
