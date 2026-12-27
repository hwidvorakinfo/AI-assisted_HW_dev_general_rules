"""Kontrola popisků footprintů (jen čtení). Pustit po přidání nebo úpravě footprintů."""
import collections, sys
from fp_lib import *
import fp_propose as P
VARS = {"DAYMOON_LOCAL": LIB + "/3d_modely", "KICAD10_3DMODEL_DIR": "/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels"}

def model_ok(m):
    """Cesta přes jinou proměnnou (KIPRJMOD, KISYS3DMOD…) je v knihovně vždy chyba."""
    if m.startswith("kicad-embed:"): return True
    q = re.sub(r"\$\{(\w+)\}|^:(\w+):", lambda z: VARS.get(z[1] or z[2], "?") + ("/" if z[2] else ""), m)
    return os.path.isfile(q)

def pins_without_pad():
    pads = {r["f"]: {p["n"] for p in r["pads"] if p["n"]} for r in L}; out = []
    for f in sorted(glob.glob(glob.escape(LIB) + "/*.kicad_sym")):
        if "ok1hra" in f: continue   # cizí symboly
        for p in SPLIT.split(open(f, encoding="utf-8", newline="").read())[1:]:
            fp = prop(p, "Footprint") or ""
            if not fp.startswith("daymoon:") or fp[8:] not in pads: continue
            miss = {uq(x) for x in re.findall(r'\(number ("(?:[^"\\]|\\.)*")', p)} - pads[fp[8:]]
            if miss: out.append(re.match(r"\s*\(symbol " + STR, p).group(1) + " (" + " ".join(sorted(miss)[:4]) + ")")
    return out

L = load(); U = symbols(); S = stock(); by = collections.defaultdict(set)
for n, (d, _) in S.items(): by[d].add(n)
R = collections.OrderedDict()
R["název uvnitř ≠ soubor"] = [r["f"] for r in L if r["n"] != r["f"]]
R["Value ≠ soubor"] = [r["f"] for r in L if r["val"] != r["f"]]
R["nestandardní reference"] = [r["f"] for r in L if r["ref"] not in ("REF**", "G***") and not r["f"].startswith("mouse-bite")]
R["bez popisu"] = [r["f"] for r in L if not r["descr"]]
R["popis shodný se standardním footprintem jiného jména"] = [r["f"] for r in L if r["descr"] and r["f"] not in S and r["descr"] in by]
R["prázdný footprint"] = [r["f"] for r in L if not r["pads"] and not r["models"] and re.match("Untitled", r["f"])]
R["3D model s absolutní cestou"] = [r["f"] for r in L if any(m.startswith("/Users") for m in r["models"])]
R["3D model, jehož soubor neexistuje"] = sorted({r["f"] for r in L for m in r["models"] if not model_ok(m)})
R["symbol → neexistující footprint"] = sorted(set(U) - {r["f"] for r in L})
R["pin symbolu bez plošky"] = pins_without_pad()
R["zbývá v návrhu"] = sorted({x[2] for x in P.rows()})
for k, v in R.items(): print(f"{len(v):5}  {k}" + (": " + ", ".join(v[:6]) if v and "-v" in sys.argv else ""))
