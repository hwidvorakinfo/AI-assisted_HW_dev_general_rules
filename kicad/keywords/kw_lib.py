"""Čtení knihoven a klíčových slov (jen čtení)."""
import re, glob, os
LIB = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/Data/Design/kicad - moje knihovna")
SPLIT = re.compile(r'\n(?=(?:\t|  )\(symbol ")')
STR = r'"((?:[^"\\]|\\.)*)"'
def prop(b, n):
    m = re.search(r'\(property "%s" %s' % (re.escape(n), STR), b); return m.group(1) if m else None
def load(root=LIB):
    out = []
    for f in sorted(glob.glob(glob.escape(root) + "/*.kicad_sym")):
        for p in SPLIT.split(open(f, encoding="utf-8", newline="").read())[1:]:
            out.append((os.path.basename(f)[:-10], re.match(r'\s*\(symbol ' + STR, p).group(1), prop(p, "ki_keywords"), prop(p, "ki_description") or prop(p, "Description")))
    return out
