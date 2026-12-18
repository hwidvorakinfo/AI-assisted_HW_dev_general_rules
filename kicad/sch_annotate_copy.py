"""Throw-away annotation of one sheet: every '?' reference gets a unique number from <start> (prefix kept).

For SCRATCH COPIES of a project only (e.g. before `kicad-cli sch export netlist`, which needs unique references).
Never run it on a sheet in the real project.  Use a different <start> per sheet (5000, 8000, ...).
(derived, AM6442_V01 2026-12-11)

usage: python3 -I sch_annotate_copy.py <sheet.kicad_sch> <start>
"""
import re
import sys

p, start = sys.argv[1], int(sys.argv[2])
t = open(p).read()
n = [start]


def blk(m):
    b = m.group(0)
    n[0] += 1
    k = n[0]
    b = re.sub(r'(\(property "Reference" "[A-Za-z#_]+)\?"', lambda q: q.group(1) + f'{k}"', b)
    b = re.sub(r'(\(reference "[A-Za-z#_]+)\?"', lambda q: q.group(1) + f'{k}"', b)
    return b


t = re.sub(r'\n\t\(symbol\n\t\t\(lib_id(?:.|\n)*?\n\t\)', blk, t)
open(p, 'w').write(t)
print("annotated up to", n[0])
