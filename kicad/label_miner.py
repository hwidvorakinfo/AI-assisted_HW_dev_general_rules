"""Mines label / global_label / hierarchical_label usage from the 2026 corpus.
Indentation-agnostic (corpus has both tab- and 2-space-indented .kicad_sch files,
unlike style_miner.py which only matched tabs - see note in the report)."""
import re, sys
from collections import Counter, defaultdict

sys.path.insert(0, "/Users/daymoon/Library/Mobile Documents/com~apple~CloudDocs/Data/Design/# AI/kicad")
import style_miner as sm

START_RE = {
    'label':              re.compile(r'\n[ \t]*\(label "((?:[^"\\]|\\.)*)"'),
    'global_label':       re.compile(r'\n[ \t]*\(global_label "((?:[^"\\]|\\.)*)"'),
    'hierarchical_label': re.compile(r'\n[ \t]*\(hierarchical_label "((?:[^"\\]|\\.)*)"'),
}
AT_RE = re.compile(r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)')
SHAPE_RE = re.compile(r'\(shape (\w+)\)')
JUSTIFY_RE = re.compile(r'\(justify ([\w ]+)\)')
SHEET_PIN_RE = re.compile(r'\(pin "((?:[^"\\]|\\.)*)" (\w+)\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)')

POWER_RE = re.compile(
    r'^(GND\w*|VCC\w*|VDD\w*|VSS\w*|VBAT\w*|VBUS\w*|VIN\w*|VOUT\w*|VREF\w*|VPP\w*|'
    r'\+?\d+[Vv]\d*\w*|\d+V\d|PWR\w*|BATT?\w*|AGND\w*|DGND\w*|PGND\w*|EARTH\w*|'
    r'PE\d*|P3V3|P5V0?|P1V\w*)$', re.I)
OFFPAGE_RE = re.compile(r'>>|<<')

def classify_name(name):
    if OFFPAGE_RE.search(name):
        return 'offpage(>>/<<)'
    if POWER_RE.match(name.strip()):
        return 'power'
    return 'signal'

def mine_file(path, counts, pos_stats, name_class, examples, sheet_pin_names):
    try:
        s = open(path, encoding='utf8').read()
    except Exception:
        return
    for kind, start_re in START_RE.items():
        for m in start_re.finditer(s):
            name = m.group(1)
            paren_idx = s.index('(', m.start())
            end = sm.block_end(s, paren_idx)
            blk = s[paren_idx:end]
            at_m = AT_RE.search(blk)
            if not at_m:
                continue
            x, y, rot = float(at_m.group(1)), float(at_m.group(2)), int(at_m.group(3))
            shape_m = SHAPE_RE.search(blk)
            shape = shape_m.group(1) if shape_m else None
            just_m = JUSTIFY_RE.search(blk)
            justify = just_m.group(1) if just_m else 'default'
            autoplaced = 'fields_autoplaced' in blk
            counts[kind] += 1
            pos_stats[(kind, rot)][(justify, shape, autoplaced)] += 1
            cls = classify_name(name)
            name_class[kind][cls] += 1
            if len(examples[(kind, cls)]) < 3:
                examples[(kind, cls)].append((path, name))
    for m in re.finditer(r'\(sheet\s', s):
        start = m.start()
        end = sm.block_end(s, start)
        blk = s[start:end]
        for pm in SHEET_PIN_RE.finditer(blk):
            sheet_pin_names['pin'].append(pm.group(1))

def main():
    manifest = "/Users/daymoon/Library/Mobile Documents/com~apple~CloudDocs/Data/Design/# AI/kicad/_check/2026_corpus_manifest.md"
    rel_dirs = sm.load_manifest_paths(manifest)
    files = sm.find_sch_files(rel_dirs)
    print(f"Files scanned: {len(files)}")

    counts = Counter()
    pos_stats = defaultdict(Counter)
    name_class = defaultdict(Counter)
    examples = defaultdict(list)
    sheet_pin_names = defaultdict(list)

    for path in files:
        mine_file(path, counts, pos_stats, name_class, examples, sheet_pin_names)

    print("\n=== Totals ===")
    for k, n in counts.most_common():
        print(f"  {k}: {n}")
    print(f"  sheet pins (hierarchical sheet block pins): {len(sheet_pin_names['pin'])}")

    print("\n=== Where used: net-name classification (label vs global_label vs hierarchical_label) ===")
    for kind in ('label', 'global_label', 'hierarchical_label'):
        total = sum(name_class[kind].values())
        if not total:
            continue
        print(f"  {kind} (n={total}):")
        for cls, n in name_class[kind].most_common():
            print(f"    {cls}: {n} ({100*n/total:.0f}%)  e.g. {examples[(kind, cls)]}")

    print("\n=== Alignment: (justify, shape, fields_autoplaced) per (kind, rotation) ===")
    for (kind, rot), ctr in sorted(pos_stats.items()):
        total = sum(ctr.values())
        if total < 5:
            continue
        print(f"  {kind} @ {rot} (n={total}):")
        for combo, n in ctr.most_common(6):
            print(f"    {combo}: {n} ({100*n/total:.0f}%)")

if __name__ == '__main__':
    main()
