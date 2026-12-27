"""Čtení footprintů daymoon.pretty (jen čtení). Umí staré (module, fp_text) i nové formáty."""
import re, os, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "keywords"))
from kw_lib import LIB, SPLIT, STR, prop
PRETTY = os.path.join(LIB, "PCB", "daymoon.pretty")
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')

def parse(t):
    st = [[]]
    for x in TOK.findall(t):
        if x == "(": st.append([])
        elif x == ")": y = st.pop(); st[-1].append(y)
        else: st[-1].append(x)
    assert len(st) == 1 and len(st[0]) == 1
    return st[0][0]
def uq(x): return x[1:-1] if isinstance(x, str) and x[:1] == '"' else x
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def read(path):
    t = open(path, encoding="utf-8", newline="").read(); a = parse(t)
    r = dict(f=os.path.basename(path)[:-10], n=uq(a[1]), descr=None, tags=None, attr=None, ref=None, val=None, pads=[], models=[], npth=0)
    for c in a[2:]:
        if not isinstance(c, list) or not c: continue
        h = c[0]
        if h == "descr": r["descr"] = uq(c[1])
        elif h == "tags": r["tags"] = uq(c[1])
        elif h == "attr": r["attr"] = " ".join(c[1:])
        elif h == "model": r["models"].append(uq(c[1]))
        elif h == "property" and uq(c[1]) in ("Reference", "Value"): r["ref" if uq(c[1]) == "Reference" else "val"] = uq(c[2])
        elif h == "fp_text" and c[1] in ("reference", "value"): r["ref" if c[1] == "reference" else "val"] = uq(c[2])
        elif h == "pad":
            g = {x[0]: x[1:] for x in c if isinstance(x, list) and x}
            dr = [num(z) for z in g.get("drill", []) if not isinstance(z, list) and num(z)]
            p = dict(n=uq(c[1]), t=c[2], s=c[3], x=num(g["at"][0]), y=num(g["at"][1]), w=num(g["size"][0]), h=num(g["size"][1]), d=dr, l=[uq(z) for z in g.get("layers", [])])
            if p["t"] == "np_thru_hole": r["npth"] += 1
            r["pads"].append(p)
    return r
def load(root=PRETTY): return [read(f) for f in sorted(glob.glob(glob.escape(root) + "/*.kicad_mod"))]

def geom(r):
    """Souhrn geometrie: čísla plošek, SMD/THT signálové plošky, rozteč (nejčastější vzdálenost k nejbližší jiné plošce), otvor."""
    sig = [p for p in r["pads"] if p["n"] and p["t"] != "np_thru_hole"]
    first = {}
    for p in sig: first.setdefault(p["n"], p)
    P = list(first.values()); c = collections.Counter()
    if len(P) <= 1500:
        for p in P:
            q = [(((p["x"]-o["x"])**2 + (p["y"]-o["y"])**2)**.5, abs(p["x"]-o["x"]) < .01 or abs(p["y"]-o["y"]) < .01) for o in P if o is not p]
            if q and min(q)[1] : c[round(min(q)[0], 3)] += 1   # jen ve směru osy, ne úhlopříčně
    smd = [p for p in sig if p["t"] == "smd" and any(l in ("F.Cu", "B.Cu", "*.Cu") for l in p["l"])]
    sn = {p["n"] for p in smd}
    tht = [p for p in sig if p["t"] == "thru_hole" and not (p["n"] in sn and max(p["d"] or [0]) <= .35)]   # bez tepelných prokovů
    drill = max([max(p["d"]) for p in r["pads"] if p["d"]] or [0])
    m = c.most_common(1)
    return dict(nums=sorted(first), n=len(first), phys=len({(p["x"], p["y"]) for p in smd + tht}), smd=len(smd), tht=len(tht), pitch=m[0][0] if m and m[0][1] >= .6*len(P) else None, drill=drill, numsmd={p["n"] for p in smd}, numtht={p["n"] for p in tht})

def symbols():
    """footprint -> [(knihovna, symbol, popis)]"""
    u = collections.defaultdict(list)
    for f in sorted(glob.glob(glob.escape(LIB) + "/*.kicad_sym")):
        l = os.path.basename(f)[:-10]
        if l == "ok1hra": continue
        for p in SPLIT.split(open(f, encoding="utf-8", newline="").read())[1:]:
            fp = prop(p, "Footprint") or ""
            if fp.startswith("daymoon:"): u[fp[8:]].append((l, re.match(r'\s*\(symbol ' + STR, p).group(1), prop(p, "Description") or ""))
    return u
def stock():
    s = {}
    for f in glob.glob(STOCK + "/*.pretty/*.kicad_mod"):
        t = open(f, encoding="utf-8").read()
        g = lambda k: (re.search(r'\n\s*\(%s\s+%s' % (k, STR), t) or [0, None])[1]
        s[os.path.basename(f)[:-10]] = (g("descr"), g("tags"))
    return s
