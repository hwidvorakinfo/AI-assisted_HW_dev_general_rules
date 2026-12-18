"""Netlist signature of one sheet, to prove a re-layout or patch did not change the circuit.

Prints sorted lines: every IC with its pin -> net list, and the passives as a multiset
(prefix, value, sorted nets) x count.  Two versions of a sheet are compared with `diff`.
(derived, AM6442_V01 2026-12-11)

usage:
  1. scratch copy of the project; annotate the '?' parts there:  sch_annotate_copy.py <sheet> 5000
  2. kicad-cli sch export netlist --format kicadxml -o net.xml <root>.kicad_sch
  3. python3 -I sch_netsig.py net.xml "<sheet name as in the hierarchy>" > a.txt   (same for the other version)
  4. normalise numbers that differ only by annotation, then diff:
       sed -E 's/Net-\\([^)]*\\)/Net-auto/g; s/unconnected-\\([^)]*\\)/unconn/g; s/(R|C|L|U|FB|FL)5[0-9]{3}/\\1x/g'
"""
import collections
import sys
import xml.etree.ElementTree as ET

r = ET.parse(sys.argv[1]).getroot()
sheet = sys.argv[2]
comp = {c.get('ref'): (c.findtext('value'), c.find('sheetpath').get('names')) for c in r.iter('comp')}
mine = {k for k, (v, sp) in comp.items() if sp.rstrip('/').endswith(sheet)}
if not mine:
    sys.exit(f"no parts on a sheet ending in '{sheet}'")
pins = collections.defaultdict(dict)
for n in r.iter('net'):
    for x in n.iter('node'):
        if x.get('ref') in mine:
            pins[x.get('ref')][x.get('pin')] = n.get('name').split('/')[-1]
lines, pas = [], collections.Counter()
for ref in mine:
    v = comp[ref][0]
    if ref[0] in 'RCL' or ref.startswith('FB'):
        pas[(ref.rstrip('0123456789'), v, tuple(sorted(pins[ref].values())))] += 1
    elif not ref.startswith('#'):
        lines.append(f"IC {v} {sorted(pins[ref].items())}")
lines += [f"{k} x{c}" for k, c in pas.items()]
print("\n".join(sorted(lines)))
