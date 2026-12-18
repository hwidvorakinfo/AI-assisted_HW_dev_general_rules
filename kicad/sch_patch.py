"""Semantic patch of a sheet Petr has edited: apply the change between two GENERATED versions to the edited one.

Items present in <old> but not in <new> are removed from <target>; items new in <new> are added (before the file's
final ')').  Every other item of <target> stays as it is, so Petr's edits survive.  Keys: see sch_items.py.
Without --write it only lists the -/+ items.  (derived, AM6442_V01 2026-12-11)

usage: python3 -I sch_patch.py <old generated> <new generated> <target> [--write]
--write refuses while a KiCad lock (~*.lck) is next to <target> and saves <target>.before_patch first.
Afterwards: sch_pin_contacts.py, ERC, sch_netsig.py diff, render.
"""
import collections
import glob
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sch_items as si  # noqa: E402

old_gen, new_gen, target = sys.argv[1:4]
write = sys.argv[4:] == ["--write"]
og, ng, tg = (open(p).read() for p in (old_gen, new_gen, target))
oi, ni, ti = si.items(og), si.items(ng), si.items(tg)
rm = collections.Counter(k for k, _, _ in oi) - collections.Counter(k for k, _, _ in ni)
add = collections.Counter(k for k, _, _ in ni) - collections.Counter(k for k, _, _ in oi)
for k in sorted(rm):
    print(" -", k)
for k in sorted(add):
    print(" +", k)
if not write:
    sys.exit()
if glob.glob(os.path.join(os.path.dirname(os.path.abspath(target)), "~*.lck")):
    sys.exit("KiCad is open (lock file found) - not writing")
cut = []
for k, s, e in ti:
    if rm[k] > 0:
        rm[k] -= 1
        cut.append((s, e))
missing = +rm
if missing:
    print("WARNING: not found in target (Petr changed them?):", sorted(missing))
t = tg
for s, e in sorted(cut, reverse=True):
    t = t[:s - 1] + t[e:]
blocks = []
for k, s, e in ni:
    if add[k] > 0:
        add[k] -= 1
        blocks.append(ng[s:e])
i = t.rstrip().rindex(')')
t = t[:i].rstrip('\n') + ''.join('\n' + b for b in blocks) + '\n' + t[i:]
# lib_symbols cache: copy entries of newly used lib_ids from <new>
ls = t.index('\n\t(lib_symbols')
le = si._end(t, ls + 1)
nls = ng.index('\n\t(lib_symbols')
nb = ng[nls:si._end(ng, nls + 1)]
libs = []
for m in re.finditer(r'\n\t\t\(symbol "([^"]+)"', nb):
    if f'\n\t\t(symbol "{m.group(1)}"' not in t[ls:le]:
        libs.append(nb[m.start():si._end(nb, m.start() + 3)])
if libs:
    body = t[ls:le - 1].rstrip()
    t = t[:ls] + body + ''.join(libs) + '\n\t)' + t[le:]
    print("lib_symbols added:", len(libs))
shutil.copy2(target, target + ".before_patch")
open(target, 'w').write(t)
print("removed", len(cut), "added", len(blocks), "- backup:", target + ".before_patch")
