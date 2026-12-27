"""Kontrola popisků footprintů (jen čtení). Pustit po přidání nebo úpravě footprintů."""
import collections, sys
from fp_lib import *
import fp_propose as P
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
R["symbol → neexistující footprint"] = sorted(set(U) - {r["f"] for r in L})
R["zbývá v návrhu"] = sorted({x[2] for x in P.rows()})
for k, v in R.items(): print(f"{len(v):5}  {k}" + (": " + ", ".join(v[:6]) if v and "-v" in sys.argv else ""))
