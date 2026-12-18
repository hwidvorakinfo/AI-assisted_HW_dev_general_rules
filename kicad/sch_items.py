"""Semantic item list of a .kicad_sch, used by sch_patch.py (derived, AM6442_V01 2026-12-11).

items(text) -> [(key, start, end)] for the top-level symbol / wire / label / global_label / junction /
no_connect / text items.  Keys ignore uuids and field positions:
  symbol = (lib_id, x, y, angle, unit); wire = sorted end points; label/text = (name, x, y, angle);
  junction / no_connect = (x, y).
"""
import re


def _end(t, k):
    d = 0
    while True:
        c = t[k]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return k + 1
        elif c == '"':
            k += 1
            while t[k] != '"':
                k += 2 if t[k] == '\\' else 1
        k += 1


def _f(v):
    return f"{float(v):.3f}"


def items(t):
    out = []
    for m in re.finditer(r'\n\t\((symbol|wire|label|global_label|junction|no_connect|text)\b', t):
        s = m.start() + 1
        e = _end(t, s)
        b = t[s:e]
        kind = m.group(1)
        if kind == 'symbol':
            lib = re.search(r'\(lib_id "([^"]+)"', b).group(1)
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)', b).groups()
            unit = re.search(r'\(unit (\d+)\)', b).group(1)
            key = ('symbol', lib, _f(at[0]), _f(at[1]), at[2], unit)
        elif kind == 'wire':
            p = re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', b)
            key = ('wire',) + tuple(sorted((_f(x), _f(y)) for x, y in p))
        elif kind in ('label', 'global_label', 'text'):
            n = re.search(r'"((?:[^"\\]|\\.)*)"', b).group(1)
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)', b).groups()
            key = (kind, n, _f(at[0]), _f(at[1]), at[2])
        else:
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+)', b).groups()
            key = (kind, _f(at[0]), _f(at[1]))
        out.append((key, s, e))
    return out
