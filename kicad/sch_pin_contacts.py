"""Petr's rule #3 check (2026-11-27): symbols must never connect pin-to-pin, always through a short wire.
Find symbol pins that touch another symbol's pin directly (no wire). usage: scan.py sheet..."""
import math, re, sys, collections
def rb(t, s):
    d = 0; k = s
    while True:
        c = t[k]
        if c == "(": d += 1
        elif c == ")":
            d -= 1
            if d == 0: return t[s:k + 1]
        elif c == '"':
            k += 1
            while t[k] != '"': k += 2 if t[k] == "\\" else 1
        k += 1
def pins_of(t):
    ls = rb(t, t.index("(lib_symbols"))
    libs = {}
    for m in re.finditer(r'\n\t\t\(symbol "([^"]+)"', ls):
        b = rb(ls, m.start() + 3); p = []
        for sm in re.finditer(r'\(symbol "[^"]*_(\d+)_(\d+)"', b):
            sb = rb(b, sm.start())
            for pm in re.finditer(r'\(pin \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+)(?:.|\n)*?\(number "([^"]*)"', sb):
                p.append((int(sm.group(1)), float(pm.group(1)), float(pm.group(2)), pm.group(3)))
        libs[m.group(1)] = p
    out = []
    i = 0
    while True:
        i = t.find("\n\t(symbol\n", i)
        if i < 0: break
        b = rb(t, i + 2); i += 2 + len(b)
        lib = re.search(r'\(lib_name "([^"]+)"', b) or re.search(r'\(lib_id "([^"]+)"', b)
        X, Y, A = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', b).groups())
        unit = int(re.search(r'\(unit (\d+)\)', b).group(1))
        mir = re.search(r'\(mirror (\w)\)', b)
        ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
        uid = re.search(r'\(uuid "([^"]+)"', b).group(1)
        a = math.radians(A)
        for u, px, py, num in libs[lib.group(1)]:
            if u not in (0, unit): continue
            x, y = px, -py
            if mir and mir.group(1) == "x": y = -y
            if mir and mir.group(1) == "y": x = -x
            out.append(((round(X + x*math.cos(a) + y*math.sin(a), 2), round(Y - x*math.sin(a) + y*math.cos(a), 2)), ref, num, uid, lib.group(1)))
    return out
if __name__ == "__main__":
    for f in sys.argv[1:]:
        t = open(f).read()
        at = collections.defaultdict(list)
        for p in pins_of(t): at[p[0]].append(p)
        hits = [v for v in at.values() if len({q[3] for q in v}) > 1]
        kinds = collections.Counter(" + ".join(sorted(q[4].split(":")[0] if q[4].startswith("power") else q[1].rstrip("?0123456789") for q in v)) for v in hits)
        print(f, len(hits), "direct pin-pin contacts:", dict(kinds))
