"""Petr's rule #4: the sheet title text (font >= 3 mm) sits centred in the drawing-stamp (title block) area,
bottom right. Positions from Petr's sheets: A2 (528.33, 384.874, AM6442_Power 2026-12-11), A3 (354.33, 261.874), A4 (231.14, 174.498), size 5, no justify.
usage: sch_title_stamp.py <in.kicad_sch> <out.kicad_sch>      (text patch, moves the title only)"""
import re, sys
POS = {"A2": (528.33, 384.874), "A3": (354.33, 261.874), "A4": (231.14, 174.498)}
src, dst = sys.argv[1], sys.argv[2]
t = open(src).read()
paper = re.search(r'\(paper "([^"]+)"', t).group(1)
x, y = POS[paper]
n = 0
def fix(m):
    global n
    b = m.group(0)
    if not re.search(r'\(size ([3-9]|\d\d)', b):
        return b
    n += 1
    b = re.sub(r'\(at [-\d.]+ [-\d.]+ 0\)', f'(at {x:g} {y:g} 0)', b, count=1)
    return re.sub(r'\n\t+\(justify [^)]*\)', '', b)
t = re.sub(r'\n\t\(text "[^"]*"\n.*?\n\t\)', fix, t, flags=re.S)
assert n == 1, f"{src}: {n} title texts"
open(dst, "w").write(t)
print(f"{src}: title -> ({x:g}, {y:g}) [{paper}]")
