with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def show_lines(start, end):
    print(f"=== Lines {start} to {end} ===")
    for i in range(start, end + 1):
        if 1 <= i <= len(lines):
            l = lines[i - 1]
            cnt = l.replace('$$', '').count('$')
            unb = " [UNBALANCED]" if cnt % 2 != 0 else ""
            print(f"{i:3d}{unb}: {repr(l)}")

show_lines(12, 14)
show_lines(33, 38)
show_lines(190, 196)
show_lines(220, 252)
