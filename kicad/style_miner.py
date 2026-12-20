#!/usr/bin/env python3
"""Track A: mine geometric drawing conventions from Petr's own schematics (2026 corpus).

Extends what kicad/rcstyle.py already does for R/C/L (field offsets per rotation) to every
component kind, plus two extra conventions: repeated-group pitch (rule #5 style banks) and
sheet title-stamp position (rule #4) cross-check per paper size.

Does NOT analyse wire-stub lengths at pins or label-to-pin relationships: that needs symbol
pin geometry from the .kicad_sym libraries, not just the placed .kicad_sch coordinates -- left
for a later pass, noted in the report.

Run with: python3 -I style_miner.py <manifest.md>
"""
import os
import re
import sys
from collections import defaultdict, Counter

MANIFEST_ROOT = "/Users/daymoon/Library/Mobile Documents/com~apple~CloudDocs/Data/Design"

SYMBOL_RE = re.compile(
    r'\n\t\(symbol\n\t\t\(lib_id "([^"]+)"\)\n\t\t\(at ([-\d.]+) ([-\d.]+) (\d+)\)'
)
PROP_RE_TMPL = r'\t\t\(property "%s" "((?:[^"\\]|\\.)*)"\n\t\t\t\(at ([-\d.]+) ([-\d.]+) (\d+)\)(.*?)\n\t\t\)'
PAPER_RE = re.compile(r'\(paper "([A-Za-z0-9]+)"\)')


def block_end(s, start):
    depth = 0
    i = start
    n = len(s)
    while i < n:
        c = s[i]
        if c == '"':
            i += 1
            while i < n and s[i] != '"':
                i += 2 if s[i] == '\\' else 1
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def load_manifest_paths(manifest_path):
    text = open(manifest_path, encoding="utf8").read()
    rels = re.findall(r"- `([^`]+\.kicad_pro)`", text)
    dirs = sorted({os.path.dirname(r) for r in rels})
    return dirs


def find_sch_files(rel_dirs):
    out = []
    for rd in rel_dirs:
        base = os.path.join(MANIFEST_ROOT, rd)
        for root, dirs, files in os.walk(base):
            if "-backups" in root:
                continue
            for f in files:
                if f.lower().endswith(".kicad_sch"):
                    out.append(os.path.join(root, f))
    return out


def ref_kind(ref):
    m = re.match(r"^([A-Za-z]+)", ref)
    return m.group(1).upper() if m else None


def mine_file(path, field_stats, pitch_points, title_stats, label_stats):
    try:
        s = open(path, encoding="utf8").read()
    except Exception:
        return
    m_paper = PAPER_RE.search(s)
    paper = m_paper.group(1) if m_paper else "?"

    # title-stamp texts: font size ~5mm
    for mm in re.finditer(r'\n\t\(text "', s):
        start = mm.start() + 1
        end = block_end(s, start)
        blk = s[start:end]
        txt_m = re.search(r'\(text "((?:[^"\\]|\\.)*)"', blk)
        at_m = re.search(r"\(at ([-\d.]+) ([-\d.]+) (\d+)\)", blk)
        size_m = re.search(r"\(size ([\d.]+) ([\d.]+)\)", blk)
        if txt_m and at_m and size_m and float(size_m.group(1)) >= 4.5:
            title_stats[paper].append((round(float(at_m.group(1)), 3), round(float(at_m.group(2)), 3), txt_m.group(1)[:40]))

    # labels: justify/rotation distribution, split local vs global
    for kindname, pat in (("label", r'\n\t\(label '), ("global_label", r'\n\t\(global_label ')):
        for mm in re.finditer(pat, s):
            start = mm.start() + 1
            end = block_end(s, start)
            blk = s[start:end]
            at = re.search(r"\(at ([-\d.]+) ([-\d.]+) (\d+)\)", blk)
            just = re.search(r"\(justify (\w+)", blk)
            if at:
                label_stats[kindname][(at.group(3), just.group(1) if just else "default")] += 1

    # placed symbols: field offsets per (kind, rotation); positions for pitch mining
    for m in SYMBOL_RE.finditer(s):
        lib_id, x, y, rot = m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4))
        start = m.start() + 1
        end = block_end(s, start)
        blk = s[start:end]
        ref_m = re.search(r'\(property "Reference" "((?:[^"\\]|\\.)*)"', blk)
        if not ref_m:
            continue
        ref = ref_m.group(1)
        if ref.startswith("#"):
            continue  # power symbols' own ref (e.g. #PWR01) -- keep lib power kind via Value instead
        kind = ref_kind(ref)
        if not kind:
            continue
        pitch_points[(kind, rot)].append((x, y, path, ref))
        for fname in ("Reference", "Value", "Footprint", "Datasheet", "Size"):
            pm = re.search(PROP_RE_TMPL % fname, blk, re.S)
            if pm:
                _val, fx, fy, fang, rest = pm.groups()
                hidden = "(hide yes)" in rest
                just_m = re.search(r"\(justify (\w+)", rest)
                dx, dy = round(float(fx) - x, 3), round(float(fy) - y, 3)
                field_stats[(kind, rot, fname)][(dx, dy, fang, just_m.group(1) if just_m else "default", hidden)] += 1


def pitch_from_points(points):
    """Group collinear same-kind points (same x or same y) and return sorted consecutive deltas."""
    deltas = []
    by_x = defaultdict(list)
    by_y = defaultdict(list)
    for x, y, path, ref in points:
        by_x[round(x, 2)].append((y, path, ref))
        by_y[round(y, 2)].append((x, path, ref))
    for _, ys in by_x.items():
        ys = sorted(set(round(v[0], 3) for v in ys))
        for a, b in zip(ys, ys[1:]):
            d = round(b - a, 3)
            if 0 < d < 30:
                deltas.append(d)
    for _, xs in by_y.items():
        xs = sorted(set(round(v[0], 3) for v in xs))
        for a, b in zip(xs, xs[1:]):
            d = round(b - a, 3)
            if 0 < d < 30:
                deltas.append(d)
    return deltas


def main():
    manifest = sys.argv[1] if len(sys.argv) > 1 else "2026_corpus_manifest.md"
    rel_dirs = load_manifest_paths(manifest)
    files = find_sch_files(rel_dirs)
    print(f"# Mined {len(files)} .kicad_sch files from {len(rel_dirs)} project dirs\n")

    field_stats = defaultdict(Counter)
    pitch_points = defaultdict(list)
    title_stats = defaultdict(list)
    label_stats = defaultdict(Counter)

    for p in files:
        mine_file(p, field_stats, pitch_points, title_stats, label_stats)

    out = []

    out.append("## 1. Field offsets per component kind + rotation\n")
    out.append("Only kinds with >=5 occurrences and a dominant (>=70%) offset shown as a candidate;")
    out.append("others listed as low-confidence / too scattered.\n")
    by_kind_rot = defaultdict(dict)
    for (kind, rot, fname), counter in sorted(field_stats.items()):
        total = sum(counter.values())
        if total < 5:
            continue
        top_val, top_n = counter.most_common(1)[0]
        pct = 100 * top_n / total
        by_kind_rot[(kind, rot)][fname] = (top_val, pct, total, len(counter))
    for (kind, rot), fields in sorted(by_kind_rot.items()):
        out.append(f"\n### {kind} @ rotation {rot}")
        for fname, (val, pct, total, distinct) in fields.items():
            dx, dy, ang, just, hidden = val
            flag = "" if pct >= 70 else "  [LOW CONFIDENCE: scattered]"
            out.append(
                f"- {fname}: dx={dx} dy={dy} angle={ang} justify={just} hidden={hidden}"
                f"  ({pct:.0f}% of {total}, {distinct} distinct values seen){flag}"
            )

    out.append("\n\n## 2. Repeated-group pitch (bank spacing) per kind\n")
    for kind in sorted({k for k, r in pitch_points}):
        pts = []
        for (k, r), p in pitch_points.items():
            if k == kind:
                pts.extend(p)
        if len(pts) < 10:
            continue
        deltas = pitch_from_points(pts)
        if not deltas:
            continue
        c = Counter(deltas)
        top = c.most_common(5)
        out.append(f"- {kind} (n={len(pts)} placements): most common spacing(s) mm: "
                    + ", ".join(f"{v}mm x{n}" for v, n in top))

    out.append("\n\n## 3. Title-stamp text position per paper size (cross-check rule #4)\n")
    KNOWN = {"A2": (528.33, 384.874), "A3": (354.33, 261.874), "A4": (231.14, 174.498)}
    for paper, pts in sorted(title_stats.items()):
        c = Counter((x, y) for x, y, _ in pts)
        top = c.most_common(3)
        known = KNOWN.get(paper)
        out.append(f"- {paper} (n={len(pts)}): top positions {top}" + (f"  [rule #4 says {known}]" if known else "  [NEW PAPER SIZE, no existing rule]"))

    out.append("\n\n## 4. Label / global_label rotation+justify distribution\n")
    for kindname, counter in label_stats.items():
        total = sum(counter.values())
        out.append(f"- {kindname} (n={total}): " + ", ".join(f"{k}={v}" for k, v in counter.most_common(6)))

    print("\n".join(out))


if __name__ == "__main__":
    main()
