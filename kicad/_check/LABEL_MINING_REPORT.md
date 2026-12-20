# Label mining report (2026-12-20)

Still Track A (geometric/statistical, not visual idiom mining) — a focused look at labels before
Track B starts, at Petr's request. Corpus: same 2026-invoiced customer set as
`STYLE_MINING_REPORT.md` (`_check/2026_corpus_manifest.md`, 192 projects, 603 sheets). Tool:
`kicad/label_miner.py`. The hierarchical-label candidate below was confirmed by Petr 2026-12-20 and
is now in `SCHEMATIC_RULES.md`'s "Related working rules"; the rest of this report is supporting data
for the existing documented label rule, not new rules of its own.

**Indentation gap, found while building this:** `style_miner.py` (the Track A geometry miner) only
matches tab-indented `.kicad_sch` files. 57 of 603 sheets (9.5%, spread across 18 projects including
`CM4S_CORE_V01` and parts of `! Flicker-free switching strips`) are saved with 2-space indentation
instead and were silently skipped by every K/U/field-offset number in the previous report. This
doesn't retroactively break the K and U@90 entries already written to `rcstyle.py` — both were
confirmed visually against a rendered example, not just by the count — but the real n behind them is
higher than reported, and any future Track A re-run should use whitespace-agnostic patterns like this
script does (`[ \t]*` instead of a literal tab), not fix this corpus statistic first.

## Totals across the corpus

| Kind | Count |
|---|---|
| `label` (local) | 12226 |
| `global_label` | 3674 |
| `hierarchical_label` | 780 |
| sheet-block `(pin ...)` (the hierarchical sheet's own ports) | 888 |

## 1–3. Where each kind is used

Classified each label's net name as `power` (GND/VCC/VDD/+5V/3V3/… pattern) or plain `signal`. A
literal `>>`/`<<` search in the text itself found nothing in any of the 16680 labels — the existing
rule's "signals marked `>>` / `<<` in the reference" is about an external reference schematic Petr is
reading, not a mark he writes into his own net names, so it can't show up in this kind of mining.

| Kind | signal | power |
|---|---|---|
| `label` | 96% (n=11770) | 4% (n=456) |
| `global_label` | 94% (n=3447) | 6% (n=227) |
| `hierarchical_label` | 98% (n=762) | **2% (n=18)** |

The net-name split is similar for all three (90%+ plain signal names everywhere) — so **the name
itself barely predicts which label type gets used**. What actually separates them is topology, not
the name:

- **`label`** is the default for anything that stays on one sheet — by far the highest volume.
- **`global_label`** is for a name that has to match across sheets *without* going through an
  explicit hierarchical pin (a rail, a bus signal repeated by name on several sheets). Examples:
  `VMODEM` (Celus, 3 sheets), `3V3_RPi` (Kruu iPad dongle, 2 sheets). Power nets are a minority of
  these (6%), not the main case — the existing rule names power as *one* reason to use a global
  label, and the data agrees it's real, just not the dominant one.
- **`hierarchical_label`** is used almost only for ordinary per-pin I/O at a parent→child sheet
  boundary, essentially never for power (2%, 18 of 780 — the only consistent exception being
  `5V_USB` in Celus's `Agriculture_smart_switch`, a child sheet that happens to take power in
  through its own explicit pin rather than a global rail). It pairs closely 1:1 with the sheet's own
  `(pin ...)` block: 780 hierarchical labels against 888 sheet pins is a near match, confirming Petr
  consistently wires these through a real hierarchical pin rather than just naming two labels the
  same and relying on the global-label mechanism. This is genuinely used across the corpus, not one
  project's habit: `! Flicker-free linear strips` (92 files), `Celus` (20+14+7+6), `Kruu/iPad_dongle`
  (13), `STM32MP215F_V01` (10), `RPI CM4S` (8), `FPGA_Arduino` (8), CERN (6), Fedevel (5).

**Confirmed (Petr, 2026-12-20), now in `SCHEMATIC_RULES.md`:** hierarchical labels are for a
parent↔child sheet-pin boundary specifically, paired with a real `(pin ...)` on the sheet block —
not an alternative way to write "global label" for the same purpose. The existing documented label
rule (`Related working rules`, Petr 2026-10-30) only covered global-vs-local; this extends it.

## 4. Alignment and positioning

`justify` tracks `rotation` almost perfectly for all three kinds — 0°/90° → left-ish, 180°/270° →
right-ish, text always reading away from the sheet edge the label points to. This is KiCad's own
auto-justify behaviour for anything attached to a wire stub, not a Petr-specific choice, so it's not
a new `STYLE`-style rule to write down.

The one real difference between kinds is `fields_autoplaced` — whether KiCad's auto-placement flag
was left on or Petr nudged the label by hand and the flag got cleared:

| Kind @ rotation | fields_autoplaced **true** | manually placed |
|---|---|---|
| `label` (all rotations) | ~8–9% | ~90%+ |
| `global_label` @ 0°/90°/270° | 70–92% | rest |
| `global_label` @ 180° | 48% | 52% |
| `hierarchical_label` @ 0° | 13% | **87%** |
| `hierarchical_label` @ 180° | 18% | **82%** |

Hierarchical labels get hand-positioned far more often than global or local ones. That tracks with
why they exist — a hierarchical label has to line up visually with the wire running to the sheet's
own pin, so it needs care the other two kinds don't. Most `label` entries show `fields_autoplaced`
*absent* even though the position matches what autoplace would have produced anyway — that's likely
a side effect of how the symbol/label was placed (scripted or nudged-then-released), not a deliberate
style decision, so I'm not reading anything into it.

`shape` (`input`/`output`/`bidirectional`/`passive`) on global and hierarchical labels tracks signal
direction in the circuit, which is circuit-dependent, not a drawing-style choice — no rule to derive
from it.

## Files
- `kicad/label_miner.py` — the miner.
- `kicad/_check/label_report_raw.txt` — raw counts.
