"""Zapíše řádky „jisté“ z FOOTPRINTY_NAVRH.csv. Použití: fp_apply.py [--write] [--root SLOŽKA] [--davka AB]. Bez --write jen zkouška."""
import sys, csv, argparse, subprocess, collections
from fp_lib import *
def spans(t):
    """Přímé potomky kořene: [(hlava, začátek, konec)]"""
    out = []; depth = 0; st = 0
    for m in TOK.finditer(t):
        if m.group(0) == "(":
            depth += 1
            if depth == 2: st = m.start()
        elif m.group(0) == ")":
            if depth == 2: out.append((TOK.findall(t[st:m.end()])[1], st, m.end()))
            depth -= 1
    return out
def q(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"' if '\\' not in s else '"' + s + '"'
def setf(t, pole, new, old):
    S = spans(t)
    def tok(a, b, i, val):
        m = list(TOK.finditer(t, a, b))[i]; assert uq(m.group(0)) == old, (pole, m.group(0), old)
        return t[:m.start()] + val + t[m.end():]
    if pole == "name": return tok(0, len(t), 2, q(new)) if False else (lambda m: t[:m.start()] + q(new) + t[m.end():])([m for _, m in zip(range(3), TOK.finditer(t))][2])
    if pole in ("value", "reference"):
        for h, a, b in S:
            k = [uq(x) for x in TOK.findall(t[a:b])[1:4]]
            if (h == "property" and k[1] == pole.capitalize()) or (h == "fp_text" and k[1] == pole): return tok(a, b, 3, q(new))
        raise KeyError(pole)
    for h, a, b in S:
        if h == pole: 
            if pole == "attr": assert " ".join(TOK.findall(t[a:b])[2:-1]) == old; return t[:a] + "(attr " + new + ")" + t[b:]
            return tok(a, b, 2, q(new))
    assert not old
    want = {"descr": ("layer", "tedit"), "tags": ("layer", "tedit", "descr"), "attr": ("layer", "tedit", "descr", "tags", "property")}[pole]
    e = max(b for h, a, b in S if h in want); nl = "\r\n" if "\r\n" in t else "\n"; ind = "\t" if "\n\t(" in t else "  "
    return t[:e] + nl + ind + "(" + pole + " " + (new if pole == "attr" else q(new)) + ")" + t[e:]
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--write", action="store_true"); p.add_argument("--root", default=PRETTY); p.add_argument("--davka", default="ABCD"); a = p.parse_args()
    if a.write and os.path.realpath(a.root) == os.path.realpath(PRETTY) and subprocess.run(["pgrep", "-f", "KiCad.app/Contents/MacOS"], capture_output=True).stdout: sys.exit("KiCad běží, nezapisuji.")
    W = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(HERE, "FOOTPRINTY_NAVRH.csv"), encoding="utf-8-sig", newline=""), delimiter=";"):
        if r["jistota"] == "jisté" and r["navrh"].strip() and r["davka"] in a.davka: W[r["footprint"]].append(r)
    n = done = 0; new = {}
    for f, R in W.items():
        path = os.path.join(a.root, f + ".kicad_mod"); t = t0 = open(path, encoding="utf-8", newline="").read(); cur = read(path)
        for r in R:
            now = {"descr": cur["descr"], "tags": cur["tags"], "name": cur["n"], "value": cur["val"], "reference": cur["ref"], "attr": cur["attr"]}[r["pole"]] or ""
            if now == r["navrh"]: done += 1; continue
            if now != r["dnes"]: sys.exit(f"{f}: {r['pole']} se od návrhu změnilo: {now!r}")
            t = setf(t, r["pole"], r["navrh"], now); n += 1
        if t != t0: parse(t); new[path] = t
    if a.write:
        for path, t in new.items(): open(path, "w", encoding="utf-8", newline="").write(t)
    print("změn", n, "souborů", len(new), "už hotovo", done, "" if a.write else "(nanečisto)")
