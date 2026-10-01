# -*- coding: utf-8 -*-
"""
Script to parse main_lncs.log for all Overfull and Underfull boxes.
"""

import re
import os

def parse_log(log_path):
    if not os.path.exists(log_path):
        print(f"Log file not found: {log_path}")
        return []

    with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
        log_content = f.read()

    overfull_boxes = []
    # Pattern e.g.: Overfull \hbox (9.65648pt too wide) in paragraph at lines 38--40
    # or Overfull \vbox ...
    pattern = r'Overfull \\([hv]box) \(([0-9.]+)pt too wide\) (?:in paragraph at lines ([0-9]+)--([0-9]+)|has occurred while \\output is active)'
    for m in re.finditer(pattern, log_content):
        box_type = m.group(1)
        pt = float(m.group(2))
        start_line = m.group(3) if m.group(3) else "output_active"
        end_line = m.group(4) if m.group(4) else "output_active"
        overfull_boxes.append((box_type, pt, start_line, end_line))

    # Also check Underfull boxes
    underfull_boxes = []
    u_pattern = r'Underfull \\([hv]box) \(badness ([0-9]+)\) in paragraph at lines ([0-9]+)--([0-9]+)'
    for m in re.finditer(u_pattern, log_content):
        box_type = m.group(1)
        badness = int(m.group(2))
        start_line = m.group(3)
        end_line = m.group(4)
        underfull_boxes.append((box_type, badness, start_line, end_line))

    print(f"=== PARSED {len(overfull_boxes)} OVERFULL BOXES ===")
    for b_type, pt, s_line, e_line in overfull_boxes:
        print(f"Overfull \\{b_type} ({pt:.2f}pt too wide) at lines {s_line}--{e_line}")

    print(f"\n=== PARSED {len(underfull_boxes)} UNDERFULL BOXES ===")
    for b_type, badness, s_line, e_line in underfull_boxes:
        print(f"Underfull \\{b_type} (badness {badness}) at lines {s_line}--{e_line}")

    over_10pt = [b for b in overfull_boxes if b[1] > 10.0]
    print(f"\nTotal Overfull boxes > 10pt: {len(over_10pt)}")
    return overfull_boxes, underfull_boxes

if __name__ == '__main__':
    parse_log('paper_upgrade/aciids_lncs_draft/main_lncs.log')
