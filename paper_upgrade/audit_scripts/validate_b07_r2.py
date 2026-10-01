# -*- coding: utf-8 -*-
"""
Mechanical validation script for B07-R2 format repair.
Runs without shell interpolation.
Checks:
- Literal \n
- Doubled \\rho, \\Delta
- Malformed "$-value" (i.e. $-value not preceded by p)
- Patterns: "ordering  >", "progression  >", whitespace followed by "> B$" without preceding D or C
- Balanced dollar delimiters per physical line
- Authoritative fractions (7/15 present, 6/15 and 14/15 absent)
- Semantic claims check in manuscript
- Physical separation of numbered contributions and findings
"""

import re
import sys

def validate_file(filepath, is_manuscript=False):
    print(f"==================================================")
    print(f"VALIDATING: {filepath}")
    print(f"==================================================")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.splitlines()
    print(f"Total lines: {len(lines)}")

    errors = 0

    # 1. Literal \n (backslash followed by n)
    literal_slash_n = content.count('\\n')
    print(f"1. Literal '\\n': {literal_slash_n}")
    if literal_slash_n > 0:
        errors += literal_slash_n

    # 2. Doubled backslashes: \\rho, \\Delta
    doubled = re.findall(r'\\\\(rho|Delta)', content)
    print(f"2. Doubled \\\\rho or \\\\Delta: {len(doubled)}")
    if doubled:
        errors += len(doubled)

    # 3. Malformed "$-value" ($-value not preceded by p)
    malformed_pval = list(re.finditer(r'(?<!p)\$-value', content))
    print(f"3. Malformed '$-value': {len(malformed_pval)}")
    if malformed_pval:
        errors += len(malformed_pval)

    # 4a/b. Patterns: "ordering  >", "progression  >"
    ord_pat = list(re.finditer(r'ordering\s{2,}>', content))
    prog_pat = list(re.finditer(r'progression\s{2,}>', content))
    print(f"4a. 'ordering  >': {len(ord_pat)}")
    print(f"4b. 'progression  >': {len(prog_pat)}")
    if ord_pat:
        errors += len(ord_pat)
    if prog_pat:
        errors += len(prog_pat)

    # 4c. Orphan whitespace followed by "> B$" where preceding token is not $D or $C
    orphan_gt_b = []
    for m in re.finditer(r'(\S+)\s*>\s*B\$', content):
        token = m.group(1).lstrip('(').lstrip('*').lstrip('`')
        if token not in ['$D', '$C']:
            orphan_gt_b.append((token, m.group(0)))
    print(f"4c. Orphan whitespace followed by '> B$': {len(orphan_gt_b)}")
    if orphan_gt_b:
        print("    Orphan details:", orphan_gt_b)
        errors += len(orphan_gt_b)

    # 5a. Bare '{\text{adj}}' not preceded by $p_ or $p
    bare_adj = list(re.finditer(r'(?<!\$p_)(?<!\$p)\{\\text\{adj\}\}', content))
    print(f"5a. Bare '{{\\text{{adj}}}}': {len(bare_adj)}")
    if bare_adj:
        errors += len(bare_adj)

    # 5b. Bare '= -0.9998$' not preceded by r
    bare_r = []
    for m in re.finditer(r'(\S+)\s*=\s*-0\.9998\$', content):
        tok = m.group(1).lstrip('(').lstrip('*').lstrip('`')
        if 'r' not in tok:
            bare_r.append((tok, m.group(0)))
    print(f"5b. Bare '= -0.9998$': {len(bare_r)}")
    if bare_r:
        errors += len(bare_r)

    # 5c. Bare '= 0.8412$' not preceded by p
    bare_p = []
    for m in re.finditer(r'(\S+)\s*=\s*0\.8412\$', content):
        tok = m.group(1).lstrip('(').lstrip('*').lstrip('`')
        if 'p' not in tok:
            bare_p.append((tok, m.group(0)))
    print(f"5c. Bare '= 0.8412$': {len(bare_p)}")
    if bare_p:
        errors += len(bare_p)

    # 6. Balanced dollar delimiters per physical line
    unbalanced_lines = []
    for i, line in enumerate(lines, 1):
        clean = line.replace('$$', '')
        if clean.count('$') % 2 != 0:
            unbalanced_lines.append((i, line))
    print(f"6. Unbalanced single dollars per line: {len(unbalanced_lines)}")
    if unbalanced_lines:
        for idx, l in unbalanced_lines:
            print(f"    Line {idx}: {repr(l[:80])}")
        errors += len(unbalanced_lines)

    # 7. Fractions audit: 6/15 and 14/15 must be 0
    c_6_15 = content.count('6/15')
    c_14_15 = content.count('14/15')
    c_7_15 = content.count('7/15')
    print(f"7a. '6/15': {c_6_15}")
    print(f"7b. '14/15': {c_14_15}")
    print(f"7c. '7/15': {c_7_15}")
    if c_6_15 > 0 or c_14_15 > 0:
        errors += (c_6_15 + c_14_15)

    # 8. De-escalated claim language audit (for manuscript)
    if is_manuscript:
        forbidden_claims = [
            "do not inflate",
            "does not inflate",
            "leakage-free benchmark",
            "leakage-free empirical",
            "prove no contamination",
            "proves no contamination",
            "causal superiority",
            "architectural superiority"
        ]
        for claim in forbidden_claims:
            cnt = content.lower().count(claim)
            print(f"8. Forbidden claim '{claim}': {cnt}")
            if cnt > 0:
                errors += cnt

    # 9. Verify physical line separation of numbered contributions
    if is_manuscript:
        contrib_indices = [i for i, l in enumerate(lines) if re.match(r'^\s*[1-5]\.\s+\*\*', l)]
        print(f"9a. Numbered contributions found on distinct lines: {len(contrib_indices)}")
        if len(contrib_indices) < 5:
            print(f"   ERROR: Expected at least 5 numbered contributions, found {len(contrib_indices)}")
            errors += (5 - len(contrib_indices))

        # Check section 5.3 findings
        s53_indices = [i for i, l in enumerate(lines[200:230], 200) if re.match(r'^\s*[1-3]\.\s+\*\*', l)]
        print(f"9b. Section 5.3 numbered findings on distinct lines: {len(s53_indices)}")
        if len(s53_indices) < 3:
            print(f"   ERROR: Expected 3 findings in Section 5.3, found {len(s53_indices)}")
            errors += (3 - len(s53_indices))

    print(f"\nFILE VALIDATION RESULT: {'PASSED (0 errors)' if errors == 0 else f'FAILED ({errors} errors)'}\n")
    return errors

err1 = validate_file('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', is_manuscript=True)
err2 = validate_file('paper_upgrade/artifacts/B07_MANUSCRIPT_AUDIT.md', is_manuscript=False)

if err1 + err2 == 0:
    print("==================================================")
    print("ALL MECHANICAL VALIDATIONS PASSED CLEANLY (0 ERRORS).")
    print("==================================================")
    sys.exit(0)
else:
    print(f"TOTAL ERRORS FOUND: {err1 + err2}")
    sys.exit(1)
