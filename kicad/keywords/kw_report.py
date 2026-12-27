"""Vygeneruje KEYWORDS_POUZITA.md (slovo -> symboly) a KEYWORDS_NAVRH.csv (symbol -> dnes / přidat / potom)."""
import collections, csv, datetime, os
from kw_lib import load; from kw_rules import expand
H = os.path.dirname(os.path.abspath(__file__)); rows = load(); use = collections.defaultdict(list); new = collections.Counter(); out = []
for l, s, k, d in rows:
    o, a = expand(l, s, k, d); out.append((l, s, " ".join(o), " ".join(a), " ".join(o + a), d or ""))
    for t in dict.fromkeys(o): use[t].append(f"{l}:{s}")
    for t in a: new[t] += 1
with open(H + "/KEYWORDS_POUZITA.md", "w", encoding="utf-8") as f:
    f.write(f"# Použitá klíčová slova v knihovně symbolů\n\nStav {datetime.date.today()}: {len(rows)} symbolů, {len(use)} různých slov, {sum(not r[2] for r in out)} symbolů bez slov.\nGeneruje `kw_report.py`, needitovat ručně. Formát: slovo (počet): knihovna:symbol.\n\n")
    for t in sorted(use, key=lambda t: (t.lstrip("!").lower(), t)): f.write(f"- **`{t}`** ({len(use[t])}): {', '.join(use[t])}\n")
with open(H + "/KEYWORDS_NAVRH.csv", "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f, delimiter=";").writerows([("knihovna", "symbol", "dnes", "pridat", "potom", "popis")] + out)
brand = sorted((t for t in new if t not in use), key=lambda t: -new[t])
print("symbolů", len(rows), "slov dnes", len(use), "mění se", sum(bool(r[3]) for r in out), "nových slov", len(brand), "slov potom", len(set(use) | set(new)))
print("rozložení", sorted(collections.Counter(len([t for t in r[4].split() if t[0] == "!"]) for r in out).items()))
print("nová:", " ".join(f"{t}:{new[t]}" for t in brand)); print("beze slov:", [r[0] + ":" + r[1] for r in out if not r[4]])
