# KiCad schematic rules (Petr Dvořák)

Canonical, system-wide copy. Applies to every schematic Claude generates or patches, in any project.
It lives in `Design/# AI/kicad/` (iCloud); `~/.claude/kicad` is a symlink to that folder, so both paths open the same
files. Portable: copy the whole `# AI` folder to another machine and recreate the symlink (see `# AI/README.md`).
Numbering follows the order Petr set the rules (#1–#4 2026-11-27, #5–#6 2026-12-11, #7–#9 2026-12-17, #10–#12 2026-12-18).

## Rule #1 – field text never across symbols (2026-11-27)
Reference, Value, Size and any other visible field must not lie over a symbol body, its pin names/numbers,
a neighbouring part, a wire or the sheet frame.
- Boxed / multi-pin symbols: Reference and Value **above (or below) the body**, side by side.
  Template NFM15 feedthrough (symbol at X,Y, 0°): Reference (X−7.62, Y−3.81) justify left,
  Value (X+3.556, Y−3.81) default justify.
- If a field would hit a neighbour, move it; hide it only when it carries nothing useful (e.g. PWR_FLAG text).
- Always render the finished sheet (`kicad-cli sch export pdf` → `pdftoppm -r 150` → crop) and look.

## Rule #2 – GND value always visible (2026-11-27)
Every `power:GND` symbol shows its Value "GND". Unrotated symbol at (x, y): Value at (x, y+3.556).

## Rule #3 – never pin-to-pin, always a short wire (2026-11-27, universal)
Symbols never connect directly pin to pin (GND and PWR_FLAG symbols included). There is always a short wire.
Template C3 (vertical capacitor on a horizontal rail at y = rail):
rail → 1.27 mm wire → capacitor (centre rail+3.81) → 1.27 mm wire → GND symbol at rail+7.62.
The wire on the upper end is optional but always welcome.
- Check: `python3 ~/.claude/kicad/sch_pin_contacts.py <sheet.kicad_sch>` must report 0.
- Fix an existing sheet: `python3 ~/.claude/kicad/sch_rule3_wires.py <in> <out>`, then re-check rule #1
  (moved GND symbols can hit neighbours or the frame).

## Rule #4 – sheet title in the drawing stamp (2026-11-27)
The sheet title text (font 5 mm) sits centred in the empty upper box of the drawing stamp (title block),
bottom right of the sheet, never in the top-left corner. No justify (centred). Positions from Petr's sheets:
A2 (528.33, 384.874), A3 (354.33, 261.874), A4 (231.14, 174.498).
- Fix an existing sheet: `python3 ~/.claude/kicad/sch_title_stamp.py <in> <out>` (moves the title only).
- Section headings inside the sheet (e.g. "BOOT MODE", 2 mm) stay where they belong.

## Rule #5 – pull-up / pull-down banks (2026-12-11)
Several resistors from one rail to several signals are drawn as one bank (Petr's edit of AM6442_V01 OSPI.kicad_sch,
pull-ups of OSPI0_D0–D7, OSPI_CS, OSPI_RSTn, OSPI_INTn):
- Vertical resistors side by side, **6.35 mm** apart, centres on one line.
- **One rail label** on the left, 6.35 mm before the first resistor (global, angle 180), feeding a horizontal bus
  across the resistor tops; 2.54 mm wire from the bus down to each top pin; junction at every tee (not at the last
  corner).
- From each bottom pin a wire goes **down to its own horizontal signal row**; rows 2.54 mm apart, the rightmost
  resistor has the highest row (2.54 below the pins), the leftmost the lowest – a staircase, no crossings.
- All rows run right to a common end: **global labels** at last resistor x + 20.32 (angle 0); **local labels** 12.7
  further right (angle 180, text sitting on the wire, right-aligned to the end).
- A local-label row directly below a global-label row gets **1.27 mm extra** spacing (local text above its wire
  must clear the global label box).
- Order left → right = signal order (e.g. D0…D7, then control signals).
Example implementation (project AM6442_V01): `pull_bank()` in `02_docs/tools/schgen_cpu_aux.py`.

## Rule #6 – decoupling caps NEXT TO the power pin, always (2026-12-11)
Every decoupling capacitor is drawn at the supply pin (VDD, VCC, VCCQ, VIN … any power input) of the part it
serves – never collected in a separate cap bank elsewhere on the sheet.
**Why:** a block copied to another design must carry its caps with each symbol; the layout engineer must see which
cap belongs to which package (and which ball/pin).
- Extend the pin's supply wire to a short rail with the caps hanging to GND (C3 template, rule #3), right beside the
  pin; one cap per supply pin/ball where the datasheet or reference gives one per pin, and say so in a short note
  (e.g. "100n per supply ball: B4, D1, E4").
- Bulk caps of a rail source (bead/LDO/regulator output) stay at that source – they belong to the source, not to a
  load.
- Keep the caps clear of the body, pin names and fields (rule #1): raise the supply tee far enough that the GND
  symbol and its value text stay above the body.
Example implementation (project AM6442_V01): `caps_on_rail()` in `02_docs/tools/schgen_cpu_aux.py`.

## Rule #7 – block diagram on the root sheet (2026-12-17)
Every project with more than one schematic sheet has its block diagram on the root sheet `$PROJNAME.kicad_sch`:
the hierarchical sheet blocks of the design, arranged and connected so the root sheet reads as the block diagram.

## Rule #8 – page 2 = "Revision changes" in REV.kicad_sch (2026-12-17)
Every project with more than one schematic sheet has, as page number 2, a sheet named **Revision changes** stored in
`REV.kicad_sch` (sheet block on the root sheet: Sheetname "Revision changes", Sheetfile "REV.kicad_sch", page "2").

## Rule #9 – hierarchical sheet blocks: 0.25 mm line, upper-case file name (2026-12-17)
Every hierarchical sheet block, wherever it is placed in the schematic:
- border line width **0.25 mm** – in the file `(sheet … (stroke (width 0.25) …))`;
- **upper case only** in its file name (Sheetfile), e.g. `POWER.kicad_sch`, `CPU_AUX.kicad_sch`, never
  `Power.kicad_sch`. Digits and `_` are allowed; the `.kicad_sch` extension stays lower case. The root
  `$PROJNAME.kicad_sch` is not a sheet block and keeps the project name (details confirmed by Petr 2026-12-17).
- Renaming a file of an existing sheet = rename the file and update the Sheetfile field in the parent sheet
  (project closed in KiCad).

## Rule #10 – test points on the important nodes (2026-12-18)
Every important node of these circuit blocks gets a test point: power supplies, converters, PMICs, ADCs, DACs,
MCUs/SoCs, and similar blocks (Petr, 2026-12-18) – e.g. rail outputs, enables, power-good, resets, interrupt,
reference and clock-select pins (examples derived).
- Part: preferably Petr's `!testpointy:TP_ploska_0.8mm` (pad, `daymoon:TestPoint_D0.8`, no MPN – not fitted).
- **No test point on high-speed interfaces or signal-integrity-sensitive nodes** (DDR, PCIe/SerDes, USB, RGMII/MDI,
  OSPI/QSPI data and clock, SD/eMMC data and clock, crystal pins – list derived).
- The test point sits on a short wire to its node (rule #3). `(derived)`

## Rule #11 – 0R on configuration pins tied to GND or a rail (2026-12-18)
Every configuration input of power supplies, converters, PMICs, MCUs/SoCs, ADCs and DACs that is tied to GND or to a
voltage rail goes through a 0R resistor, never straight to the net (Petr, 2026-12-18) – e.g. mode/select, address,
strap, frequency, soft-start-option and unused-input ties; the 0R makes the setting changeable on the board
(examples and reason derived).
- Part: preferably `!rezistory_0402:0R` (C17168) or `!rezistory:0R` (0603, C21189).
- Pins driven by a signal (GPIO, reset network, divider) are not affected; a pull-up or pull-down resistor of a
  real value already counts as the configurable element. `(derived)`
- Memories (DRAM, flash) are not covered: no 0R on their pins by the rule; Petr adds a 0R himself where he wants
  one (Petr, 2026-12-18).

## Rule #12 – connector shield to GND through 1M ‖ 1n0 2 kV (EMC, 2026-12-18)
A connector shield is never tied straight to GND: it goes to GND through a 1 MΩ resistor in parallel with a 1 nF
2 kV capacitor (Petr, 2026-12-18).
- Parts: `!rezistory_1206:1M` (RC1206FR-071ML, C17927) and `!kondenzatory_1206:1n0_2kV` (VPDD202W102K1GV001E,
  C9196), both 1206.
- One R ‖ C pair per connector; all shield / shell pins of that connector join into one net between the shield and
  the pair (Petr's microSD MEM2052 on AM6442_V01 SD.kicad_sch: S1–S4 → 1M ‖ 1n0 → GND). The R discharges static
  charge, the C gives the shield a low-impedance path for fast transients. `(derived)`
- The connector's signal ground pins (VSS / GND contacts) stay on GND directly; only the shield / shell goes through
  the pair. `(derived)`
- Where a connector maker prescribes its own shield termination (e.g. an RJ45 magjack's chassis / Bob-Smith
  network), compare with this rule and ask Petr. `(derived)`

## R/C/L fields (2026-11-16, confirmed 2026-11-20)
Every resistor, capacitor and inductor shows Reference, Value **and Size** (0.635 mm font). Positions come
only from `~/.claude/kicad/rcstyle.py` (Kruu PD_PROG template); run it on a finished sheet:
`python3 ~/.claude/kicad/rcstyle.py <sheet.kicad_sch>`.

## Verification and patch tools (derived, AM6442_V01 2026-12-11)
All in this folder, Python stdlib only, run with `python3 -I`:
- `sch_annotate_copy.py <sheet> <start>` – numbers the `?` references of one sheet; on a **scratch copy** of the
  project only (the netlist export needs unique references).
- `sch_netsig.py <netlist.xml> "<sheet name>"` – sorted signature of a sheet (IC pin → net, passives as
  (prefix, value, nets) × count). Export the netlist of the old and the new version
  (`kicad-cli sch export netlist --format kicadxml`), normalise auto names as in the script header, `diff`.
  Proves that a re-layout or patch did not change the circuit.
- `sch_patch.py <old generated> <new generated> <target> [--write]` – applies the change between two generator
  outputs to a sheet Petr has edited, item by item (symbols, wires, labels, junctions, texts; keys in
  `sch_items.py`), and copies missing `lib_symbols` entries. Without `--write` it only lists the change; with
  `--write` it refuses while a `~*.lck` exists and keeps `<target>.before_patch`.

## Related working rules
- Labels (Petr, 2026-10-30): global labels for power nets and for signals marked `>>` / `<<` (off-page) in the
  reference; local labels for plain-text net names, even when the same name also exists as a global label on that
  sheet. The resulting ERC warning `same_local_global_label` is accepted – do not "fix" it. A local label whose
  counterpart is on a **different sheet** is a real break in connectivity – report it.
- Every block of a large SoC/MCU gets its own schematic file, as a sub-sheet of one container sheet
  (Petr, 2026-11-27).
- Text drawn in schematics is in English.
- New symbol without an existing footprint → stop and ask Petr who creates it.
- **New symbol = footprint in Petr's library** (Petr, 2026-12-04): a new symbol never links a KiCad stock library
  (`Package_SON:`, `Package_DFN_QFN:` …). Copy the stock `.kicad_mod` into
  `kicad - moje knihovna/PCB/daymoon.pretty` (never overwrite an existing file there; keep its 3D model path) and set
  the symbol's Footprint to `daymoon:<name>`. Check: `grep '"Footprint"' <lib>.kicad_sym` shows only `daymoon:`.
  Already placed symbols: update the Footprint field in the sheets too (text patch, project closed).
- Every symbol gets the JLCPCB C-code (from jlcpcb.com/parts, never guessed); GND pins passive;
  paralleled power outputs: second pin passive.
- PWR_FLAG: Petr's design block `PWR_FLAG` (= stock `power:PWR_FLAG`), placed where the rail is created
  (regulator/bead/0R output, module input), on a short wire; not on a rail that has no source yet.
- Updating placed symbols from a changed library: replace the `lib_symbols` cache entry with the library
  content (no `_1` duplicates / `lib_name`); ERC must then show no `lib_symbol_mismatch`.
- Never write a `.kicad_sch` while the project is open (`~<project>.kicad_*.lck`); the lock check must gate
  the copy in the same command, with a backup taken right before. Never regenerate a sheet Petr has edited –
  text patches only.
