"""Zapíše přidaná slova do ki_keywords. python3 kw_apply.py [--write] [--root DIR] [knihovna ...]
Přidává; maže jen slova z REMOVE. Symboly v HOTOVO.txt přeskočí (ruční úpravy Petra zůstanou), stejně tak ok1hra (nejsou
Petrovy symboly). Odmítne zápis do ostré knihovny, když běží KiCad."""
import sys, re, os, glob, argparse, subprocess
from kw_lib import LIB, SPLIT, STR, load; from kw_rules import expand
ap = argparse.ArgumentParser(); ap.add_argument("--write", action="store_true"); ap.add_argument("--root", default=LIB); ap.add_argument("libs", nargs="*"); a = ap.parse_args()
if a.write and os.path.realpath(a.root) == os.path.realpath(LIB) and subprocess.run(["pgrep", "-f", "KiCad.app/Contents/MacOS"], capture_output=True).stdout: sys.exit("KiCad běží, nezapisuji.")
DONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "HOTOVO.txt"); done = set(open(DONE, encoding="utf-8").read().splitlines()); fresh = []
KW = re.compile(r'(\(property "ki_keywords" )' + STR); total = 0
for f in sorted(glob.glob(glob.escape(a.root) + "/*.kicad_sym")):
    lib = os.path.basename(f)[:-10]
    if lib == "ok1hra" or a.libs and lib not in a.libs: continue
    parts = SPLIT.split(open(f, encoding="utf-8", newline="").read()); n = 0
    for i, p in enumerate(parts[1:], 1):
        name = re.match(r'\s*\(symbol ' + STR, p).group(1)
        if f"{lib}:{name}" in done: continue
        fresh.append(f"{lib}:{name}\n")
        g = lambda k: (lambda m: m.group(1) if m else None)(re.search(r'\(property "%s" %s' % (k, STR), p))
        old, add = expand(lib, name, g("ki_keywords"), g("ki_description") or g("Description"))
        new = " ".join(old + add)
        if new.split() == (g("ki_keywords") or "").split(): continue
        if KW.search(p): parts[i] = KW.sub(lambda m: m.group(1) + '"' + new + '"', p, count=1)
        else:  # vložit před první podsymbol / konec symbolu
            t = re.match(r'[\t ]*', p).group(0); u = "\t" if "\t" in t else "  "; q = t + u
            blk = f'{q}(property "ki_keywords" "{" ".join(add)}"\n{q}{u}(at 0 0 0)\n{q}{u}(effects\n{q}{u*2}(font\n{q}{u*3}(size 1.27 1.27)\n{q}{u*2})\n{q}{u*2}(hide yes)\n{q}{u})\n{q})\n'
            m = re.search(r'^%s\((?:symbol|embedded_fonts) ?' % re.escape(q), p, re.M) or re.search(r'^%s\)\s*$' % re.escape(t), p, re.M)  # druhé: odvozený symbol (extends)
            if not m: print("PŘESKOČENO", lib, name); continue
            parts[i] = p[:m.start()] + blk + p[m.start():]
        n += 1
    if n and a.write: open(f, "w", encoding="utf-8", newline="").write("\n".join(parts))
    total += n; print(f"{lib}: {n}")
print("celkem", total, "zapsáno" if a.write else "(nanečisto)")
if a.write and os.path.realpath(a.root) == os.path.realpath(LIB): open(DONE, "a", encoding="utf-8").writelines(fresh)
