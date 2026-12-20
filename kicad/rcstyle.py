"""Petr's R/C/L/K/U field style - GLOBAL convention for all his KiCad schematics.

Source: Kruu PD_PROG templates (2026-11-16, R1 = horizontal R), confirmed by Petr 2026-11-20 (AM6442_V01):
"Use the 16 November (Kruu) convention and save it globally".
Every R/C shows Reference, Value and Size (0.635 mm). Offsets are from the symbol origin, mm.

K (relay, rotation 0) and U (IC, rotation 90 only) added from mining the 2026 customer corpus
(96% / 81% agreement, see `_check/STYLE_MINING_REPORT.md`), confirmed by Petr 2026-12-20.
U at rotation 0 stayed too scattered to add (ICs get nudged for pin collisions more than passives) -
left out on purpose, not an oversight.

Usage:  python3 ~/.claude/kicad/rcstyle.py sheet.kicad_sch [...]   (text patch of field positions only)
        or import STYLE / restyle_file() from generators.
Never run on a sheet open in KiCad (check ~*.lck next to the project).
"""
import re
# (dx, dy, angle, size, justify, hidden) per rotation; angle 'r' = symbol rotation
STYLE = {
    'R': {
        90: {'Reference': (-2.286, -1.143, 90, 1.27, 'left'), 'Value': (4.826, -1.143, 90, 1.27, 'left'),
             'Size': (0, 0, 90, 0.635, None)},
        0:  {'Reference': (1.016, -1.397, 0, 1.27, 'left'), 'Value': (1.016, 1.143, 0, 1.27, 'left'),
             'Size': (0, 1.27, 90, 0.635, 'left')},
    },
    'C': {
        0:  {'Reference': (0.254, -1.645, 0, 1.27, 'left'), 'Value': (-2.54, 5.467, 90, 1.27, 'left'),
             'Size': (0.254, 1.276, 0, 0.635, 'left')},
    },
}
STYLE['C'][90] = {'Reference': (0.514, -3.302, 90, 1.27, None), 'Value': (4.826, 2.54, 90, 1.27, 'left'),
                  'Size': (2.286, 0.762, 90, 0.635, None)}
STYLE['L'] = {90: {'Reference': (0, -3.81, 90, 1.27, None), 'Value': (0, -1.778, 90, 1.27, None),
                   'Size': (0.254, 1.016, 90, 0.635, None)}}
STYLE['R'][270] = STYLE['R'][90]
STYLE['R'][180] = STYLE['R'][0]
STYLE['K'] = {0: {'Reference': (16.51, -1.27, 0, 1.27, 'left'), 'Value': (16.51, 1.27, 0, 1.27, 'left')}}
STYLE['U'] = {90: {'Reference': (1.778, -2.286, 90, 1.27, 'left'), 'Value': (7.62, 2.54, 90, 1.27, 'left')}}

def kind(libid, blk=''):
    if libid.startswith('!rezistory'): return 'R'
    if libid.startswith('!kondenzatory'): return 'C'
    if libid.startswith('!tlumivky'): return 'L'
    m = re.search(r'\(property "Reference" "([A-Z]+)', blk)
    if not m: return None
    letters = m.group(1)
    # project-library passives (e.g. AM6442:56k2): decide by the reference designator and a 2-pin body
    if letters in ('R', 'C', 'L') and len(re.findall(r'\n\t\t\(pin "', blk)) == 2:
        return letters
    # K (relay) and U (IC): no shared library prefix, reference letter is enough (see STYLE_MINING_REPORT.md)
    if letters in ('K', 'U'):
        return letters
    return None

def field(name, value, x, y, spec, hidden=False):
    dx, dy, ang, sz, j = spec
    h = '\n\t\t\t(hide yes)' if hidden else ''
    jj = f'\n\t\t\t\t(justify {j})' if j else ''
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {round(x+dx,4)} {round(y+dy,4)} {ang}){h}\n\t\t\t(show_name no)\n'
            f'\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size {sz} {sz})\n\t\t\t\t){jj}\n\t\t\t)\n\t\t)')

def restyle_file(path):
    s = open(path, encoding='utf8').read()
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "([^"]+)"\)\n\t\t\(at ([-\d.]+) ([-\d.]+) (\d+)\)', s):
        end = s.find('\n\t)\n', m.start())
        k = kind(m.group(1), s[m.start():end]); r = int(m.group(4))
        if not k or r not in STYLE[k]: continue
        blk = s[m.start():end]
        x, y = float(m.group(2)), float(m.group(3))
        for name, spec in STYLE[k][r].items():
            pm = re.search(r'\t\t\(property "%s" "((?:[^"\\]|\\.)*)"\n.*?\n\t\t\)' % name, blk, re.S)
            if pm:
                blk = blk[:pm.start()] + field(name, pm.group(1), x, y, spec) + blk[pm.end():]
        out.append(s[pos:m.start()]); out.append(blk); pos = end; n += 1
    out.append(s[pos:])
    open(path, 'w', encoding='utf8').write(''.join(out))
    return n
if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]: print(p, restyle_file(p))
