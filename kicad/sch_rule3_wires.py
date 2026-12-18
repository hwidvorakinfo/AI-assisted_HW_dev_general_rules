"""Petr's rule #3 fixer (used on AM6442.kicad_sch 2026-11-27). ALWAYS render + check rule #1 afterwards
(moved GND symbols can hit neighbours or the frame).
Rule #3: no direct pin-to-pin contact. For each part pin sitting on a power-symbol pin (GND/PWR_FLAG):
C3 style for vertical 2-pin parts whose other pin is free of symbols -> part down 1.27 + 1.27 wire on top,
power symbol down 2.54 + 1.27 wire below; otherwise only the power symbol moves away by 2.54 with a wire.
usage: fix.py in out"""
import re, sys, uuid, collections
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sch_pin_contacts import rb, pins_of
src, dst = sys.argv[1], sys.argv[2]
t = open(src).read()
pins = pins_of(t)
at = collections.defaultdict(list)
for p in pins: at[p[0]].append(p)
bysym = collections.defaultdict(list)
for p in pins: bysym[p[3]].append(p)
wires = [tuple(map(float, m.groups())) for m in re.finditer(r'\(wire\s+\(pts\s+\(xy ([-\d.]+) ([-\d.]+)\) \(xy ([-\d.]+) ([-\d.]+)\)', t)]
def on_wire(q):
    return any((abs(x1-x2) < .01 and abs(q[0]-x1) < .01 and min(y1,y2)-.01 <= q[1] <= max(y1,y2)+.01) or
               (abs(y1-y2) < .01 and abs(q[1]-y1) < .01 and min(x1,x2)-.01 <= q[0] <= max(x1,x2)+.01) for x1,y1,x2,y2 in wires)
shift = {}          # symbol uuid -> dy
new_wires = []
stats = collections.Counter()
for q, v in at.items():
    if len({p[3] for p in v}) < 2: continue
    pw = [p for p in v if p[4].startswith("power:")]
    parts = [p for p in v if not p[4].startswith("power:")]
    if not pw: stats["part-part (left)"] += 1; continue
    if not parts:  # power + power (PWR_FLAG on GND): move the flag up with a wire
        fl = [p for p in pw if "PWR_FLAG" in p[4]]
        if fl:
            shift[fl[0][3]] = -2.54; new_wires.append((q[0], q[1], q[0], q[1] - 2.54)); stats["flag lifted"] += 1
        continue
    part, g = parts[0], pw[0]
    mine = bysym[part[3]]
    others = [p for p in mine if p[0] != q]
    x, y = q
    if len(mine) == 2 and others and abs(others[0][0][0] - x) < .01 and others[0][0][1] < y \
            and len({p[3] for p in at[others[0][0]]}) == 1 and on_wire(others[0][0]) and part[3] not in shift:
        top = others[0][0]
        shift[part[3]] = 1.27
        new_wires.append((x, top[1], x, top[1] + 1.27))
        shift[g[3]] = 2.54
        new_wires.append((x, y + 1.27, x, y + 2.54))
        stats["C3 style"] += 1
    else:
        shift[g[3]] = 2.54
        new_wires.append((x, y, x, y + 2.54))
        stats["power symbol moved"] += 1
def mv(m):
    b = m.group(0)
    uid = re.search(r'\(uuid "([^"]+)"', b).group(1)
    dy = shift.get(uid)
    if not dy: return b
    head, inst = b.split("(instances", 1) if "(instances" in b else (b, None)
    head = re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)', lambda a: f'(at {a.group(1)} {round(float(a.group(2)) + dy, 3):g}{a.group(3) or ""})', head)
    return head + ("(instances" + inst if inst is not None else "")
t = re.sub(r'\n\t\(symbol\n\t\t\(lib_id .*?\n\t\)', mv, t, flags=re.S)
w = "".join(f'\n\t(wire\n\t\t(pts\n\t\t\t(xy {a:g} {round(b,3):g}) (xy {c:g} {round(d,3):g})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)' for a, b, c, d in new_wires)
i = next((t.rindex(k) for k in ("\n\t(sheet_instances", "\n\t(embedded_fonts") if k in t), t.rindex("\n)"))
t = t[:i] + w + t[i:]
open(dst, "w").write(t)
print(dict(stats), len(new_wires), "wires added")
