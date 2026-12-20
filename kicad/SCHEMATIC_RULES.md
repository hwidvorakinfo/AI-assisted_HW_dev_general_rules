# KiCad schematic rules (Petr Dvořák)

Canonical copy. Applies to every schematic Claude generates or patches, in any project. It lives in
`Design/# AI/kicad/`; `~/.claude/kicad` is a symlink to this folder (setup on another machine: `# AI/README.md`).

How to read this file:
- **Binding:** every rule is mandatory unless it says "preferred" or "default".
- **Origin:** the date in a heading is the day Petr set or confirmed the rule. A line marked `(derived)` is Claude's
  inference and Petr has not confirmed it yet. Rules #13–#18 were mined from the 2026 customer corpus and confirmed by
  Petr on 2026-12-20; the evidence is in `_check/TRACK_B_MINING_REPORT.md`.
- **Units:** coordinates are in mm on the KiCad sheet (y grows downward), relative to a symbol at (x, y) with
  rotation 0 unless stated.
- **Citing:** "rule #6", "S1", "W3".

## Which rules apply when

| When you… | Apply |
|---|---|
| write any `.kicad_sch` file | S1, S2 |
| place or move any symbol | #1, #2, #3, R/C/L/K/U fields |
| lay out a sheet | #4, #18, W4 |
| set up a project with more than one sheet | #7, #8, #9, W3 |
| draw a supply, converter, PMIC, MCU/SoC, ADC or DAC | #6, #10, #11, #15, #16, W5 |
| draw a connector | #12, #17 |
| draw pull-ups, a crystal or an indicator LED | #5, #13, #14 |
| add a label | W1, W2 |
| create a symbol or update one from the library | W6–W9 |
| finish a sheet | the checklist below |

## File safety

- **S1.** Never write a `.kicad_sch` while the project is open in KiCad (a `~*.lck` file next to the project). The
  lock test gates the write in the same command, and a backup is taken right before the write.
- **S2.** Never regenerate a sheet Petr has edited. Change it with text patches only (`sch_patch.py`, see the tools).

## Finished-sheet checklist

1. Render the sheet and look at every area you changed: `kicad-cli sch export pdf` → `pdftoppm -r 150` → crop (#1).
2. `python3 ~/.claude/kicad/sch_pin_contacts.py <sheet.kicad_sch>` reports 0 (#3).
3. R/C/L/K/U field positions come from `rcstyle.py` (fields section).
4. After a re-layout or a patch that must not change the circuit: the `sch_netsig.py` signatures of the old and the
   new version are identical (tools).
5. ERC: `same_local_global_label` is accepted (W1); `lib_symbol_mismatch` must not appear (W9).

## Rule #1 – field text never over anything (2026-11-27)
No visible field (Reference, Value, Size, …) lies over a symbol body, its pin names or numbers, a neighbouring part,
a wire or the sheet frame.
- Boxed and multi-pin symbols: Reference and Value **above or below the body**, side by side. Template NFM15
  feedthrough: Reference (x−7.62, y−3.81) justify left, Value (x+3.556, y−3.81) default justify.
- A field that would hit a neighbour is moved. It is hidden only when it carries nothing useful (e.g. PWR_FLAG text).
- Check: checklist step 1, on every finished sheet.

## Rule #2 – GND value always visible (2026-11-27)
Every `power:GND` symbol shows its Value "GND", at (x, y+3.556) for an unrotated symbol.
- This offset belongs to the GND symbol only (Petr, 2026-12-20). ICs have their own offsets in the fields section;
  every other symbol has its own, so never copy the GND offset to another symbol.

## Rule #3 – never pin to pin, always a short wire (2026-11-27)
No symbol pin touches a pin of another symbol, GND and PWR_FLAG symbols included. A short wire is always between them.
- Template C3 (vertical capacitor on a horizontal rail at y = rail): rail → 1.27 mm wire → capacitor with its centre
  at rail+3.81 → 1.27 mm wire → GND symbol at rail+7.62.
- The wire between the rail and the capacitor is optional but preferred. The wire to the GND symbol is mandatory.
- Check: `python3 ~/.claude/kicad/sch_pin_contacts.py <sheet.kicad_sch>` reports 0.
- Fix an existing sheet: `python3 ~/.claude/kicad/sch_rule3_wires.py <in> <out>`, then check rule #1 again, because
  the moved GND symbols can hit neighbours or the frame.

## Rule #4 – sheet title in the title block (2026-11-27)
The sheet title (text, 5 mm, no justify = centred) sits in the centre of the empty upper box of the title block at the
bottom right of the sheet, never in the top-left corner.
- Positions: A2 (528.33, 384.874), A3 (354.33, 261.874), A4 (231.14, 174.498). Place new titles exactly here; an
  existing title within 0.5 mm of the position also complies (Petr, 2026-12-20).
- `sch_title_stamp.py` treats any text of 3 mm or more as the title. That is intended (Petr, 2026-12-20); the
  title is still drawn at 5 mm.
- Section headings inside the sheet (e.g. "BOOT MODE", 2 mm) are not titles and stay where they are.
- Fix an existing sheet: `python3 ~/.claude/kicad/sch_title_stamp.py <in> <out>` (moves the title only).

## Rule #5 – pull-up and pull-down banks (2026-12-11)
Several resistors from one rail to several signals are drawn as one bank.
- Resistors vertical, side by side, **6.35 mm** apart, centres on one line. Order left → right = signal order
  (e.g. D0…D7, then control signals).
- **One rail label** on the left, 6.35 mm before the first resistor (global, angle 180). It feeds a horizontal bus
  across the resistor tops, with a 2.54 mm wire from the bus down to each top pin and a junction at every tee (not at
  the last corner).
- From each bottom pin a wire goes **down to its own horizontal signal row**. Rows are 2.54 mm apart; the rightmost
  resistor has the highest row (2.54 mm below the pins), the leftmost the lowest: a staircase with no crossings.
- All rows run right to a common end: **global labels** at the last resistor's x + 20.32 (angle 0), **local labels**
  12.7 further right (angle 180, text sitting on the wire, right-aligned to the end).
- A local-label row directly below a global-label row gets **1.27 mm extra** spacing, so the local text above its
  wire clears the global label box.
- Reference: Petr's edit of AM6442_V01 `OSPI.kicad_sch` (pull-ups of OSPI0_D0–D7, OSPI_CS, OSPI_RSTn, OSPI_INTn);
  generator `pull_bank()` in AM6442_V01 `02_docs/tools/schgen_cpu_aux.py`.

## Rule #6 – decoupling caps at the power pin they serve (2026-12-11)
Every decoupling capacitor is drawn at the supply pin (VDD, VCC, VCCQ, VIN … any power input) of the part it serves,
never in a separate capacitor bank elsewhere on the sheet.
**Why:** a block copied to another design carries its caps with it, and the layout engineer sees which cap belongs to
which package and to which pin or ball.
- Extend the pin's supply wire into a short rail right beside the pin, with the caps hanging to GND (template C3,
  rule #3).
- One cap per supply pin or ball where the datasheet or the reference gives one per pin, with a short note saying so
  (e.g. "100n per supply ball: B4, D1, E4").
- Bulk caps of a rail source (bead, LDO or regulator output) stay at that source. They belong to the source, not to
  a load.
- Raise the supply tee far enough that the GND symbol and its value text stay clear of the body, the pin names and
  the fields (rule #1).
- Generator: `caps_on_rail()` in AM6442_V01 `02_docs/tools/schgen_cpu_aux.py`.

## Rule #7 – block diagram on the root sheet (2026-12-17)
A project with more than one schematic sheet has its block diagram on the root sheet `$PROJNAME.kicad_sch`: the
hierarchical sheet blocks, arranged and connected so that the root sheet reads as the block diagram.

## Rule #8 – page 2 is "Revision changes" in REV.kicad_sch (2026-12-17)
A project with more than one schematic sheet has a sheet block on the root sheet with Sheetname "Revision changes",
Sheetfile `REV.kicad_sch` and page "2".

## Rule #9 – sheet blocks: 0.25 mm border, upper-case file name (2026-12-17)
Every hierarchical sheet block, wherever it is placed:
- Border line width **0.25 mm**, in the file `(sheet … (stroke (width 0.25) …))`.
- Sheetfile name in **upper case only**, e.g. `POWER.kicad_sch`, `CPU_AUX.kicad_sch`, never `Power.kicad_sch`. Digits
  and `_` are allowed and the `.kicad_sch` extension stays lower case.
- The root `$PROJNAME.kicad_sch` is not a sheet block and keeps the project name.
- Renaming an existing sheet: rename the file and update the Sheetfile field in the parent sheet (S1 applies).

## Rule #10 – test points on the important nodes (2026-12-18)
Every important node of a power supply, converter, PMIC, ADC, DAC, MCU/SoC or similar block gets a test point.
- Important nodes are, for example, rail outputs, enables, power-good, resets, interrupt, reference and clock-select
  pins. `(derived)`
- **No test point on high-speed interfaces or signal-integrity-sensitive nodes.** These are, for example, DDR,
  PCIe/SerDes, USB, RGMII/MDI, OSPI/QSPI data and clock, SD/eMMC data and clock, crystal pins. `(derived)`
- Part: preferably `!testpointy:TP_ploska_0.8mm` (pad, footprint `daymoon:TestPoint_D0.8`, no MPN, not fitted).
- The test point sits on a short wire to its node (rule #3). `(derived)`

## Rule #11 – 0R on configuration pins tied to GND or a rail (2026-12-18)
Every configuration input of a power supply, converter, PMIC, MCU/SoC, ADC or DAC that is tied to GND or to a voltage
rail goes through a 0R resistor, never straight to the net.
- Covered ties are, for example, mode/select, address, strap, frequency, soft-start option and unused inputs. The 0R
  keeps the setting changeable on the board. `(derived)`
- Part: preferably `!rezistory_0402:0R` (C17168), or `!rezistory:0R` (0603, C21189).
- Not covered: pins driven by a signal (GPIO, reset network, divider). A pull-up or pull-down of a real value already
  is the changeable element. `(derived)`
- Not covered: memories (DRAM, flash). Petr adds a 0R there himself where he wants one.

## Rule #12 – connector shield to GND through 1M ‖ 1n0 2 kV (2026-12-18, EMC)
A connector shield is never tied straight to GND. It goes to GND through a 1 MΩ resistor in parallel with a 1 nF 2 kV
capacitor.
- Parts, both 1206: `!rezistory_1206:1M` (RC1206FR-071ML, C17927) and `!kondenzatory_1206:1n0_2kV`
  (VPDD202W102K1GV001E, C9196).
- One R ‖ C pair per connector. All shield and shell pins of that connector join into one net between the shield and
  the pair. Reference: Petr's microSD MEM2052 on AM6442_V01 `SD.kicad_sch` (S1–S4 → 1M ‖ 1n0 → GND).
- The connector's signal ground pins (VSS / GND contacts) stay on GND directly. `(derived)`
- Where the connector maker prescribes its own shield termination (e.g. the chassis or Bob-Smith network of an RJ45
  magjack), compare it with this rule and ask Petr. `(derived)`
- Why: the R discharges static charge, the C gives fast transients a low-impedance path. `(derived)`

## Rule #13 – crystal oscillator cluster (2026-12-20, preferred layout)
This is the preferred layout. A vertical crystal is also acceptable.
- Crystal horizontal (rotation 0), right next to the IC's XTAL pins. One pin wire runs straight to the IC, the other
  rises above the crystal to the IC.
- Each load cap stands vertical (rotation 0) directly under its crystal pin, 6.35–8.89 mm to the side of the crystal
  centre and 2.54–5.08 mm below. Its top pin is a junction on the crystal-pin wire.
- Case pins (2 and 4, tied together) and both cap grounds end in GND right under the cluster, on one shared bar or on
  separate GND symbols.
- An optional parallel 1M0 (seen on Ethernet PHY crystals only) sits horizontal, centred about 6.35 mm above the
  crystal.
- No net labels inside the cluster.

## Rule #14 – indicator LED and its resistor in one vertical column (2026-12-20)
- A status LED and its series resistor share one x. The rail or label enters at the top; the return (GND, FET drain
  or GPIO) leaves at the bottom.
- Default: the resistor is below the LED, on the cathode side.
- Several indicators side by side form a row of columns at a constant pitch.
- Exception: an LED built into a connector or PHY (e.g. RJ45 status LEDs) is drawn horizontally.

## Rule #15 – feedback divider: vertical column under the Vout test point (2026-12-20)
- The FB divider of a converter or LDO is a vertical stack of resistors (rotation 0) hanging straight down from the
  output rail, at the same x as the Vout test point and before the output caps.
- The top resistor connects straight up with no bend. The bottom resistor (or a trimming pair) ends in its own GND.
- The FB pin wire is horizontal, with at most one vertical jog, to a junction at the divider midpoint. No net label,
  unless the pin is far away; then a local label `FB` at both ends.
- Not a rule yet: converter output → 0R → PWR_FLAG → rail symbol was seen alongside this but Petr has not confirmed
  it.

## Rule #16 – power input: fuse first, then TVS shunt (2026-12-20)
- A power input enters from the left (connector or hierarchical label).
- The fuse sits horizontally in the rail and comes **first**, because it limits what the TVS has to absorb during a
  sustained overvoltage.
- The TVS comes after the fuse as a vertical shunt from a T-junction on the rail: cathode to the rail, straight wire
  down to its own GND. Its Reference and Value sit to the right of the body.
- A reverse-polarity FET, a filter or a bulk cap follows further right.

## Rule #17 – connector pins: no-connect cross, never an "NC" label (2026-12-20)
- Unused pin: KiCad's no-connect cross exactly on the pin end. No stub wire, no label, and never a text net name such
  as "NC" or "DNC".
- Used signal pin: a horizontal wire and a label. All labels on one side of a connector end in a single vertical
  column.
- Ground pins on one side of a connector join through one wire to a single shared GND symbol.
- Supply pins get power symbols, not text labels.

## Rule #18 – reading order: left to right, shunts hang down to one GND row (2026-12-20)
- Every power or signal chain reads left to right: source on the left, output on the right.
- Shunt parts (caps, dividers, TVS, pull-downs) hang down off the main line, each with its own GND symbol. All GND
  symbols of one row sit at the same y.
- Labels that leave the sheet sit at the ends of the chain (input on the left, output on the right), not pinned to the
  sheet frame.
- Several converters on one sheet: each is one horizontal row and the rows are stacked. Never side by side in columns.

## R/C/L/K/U fields (2026-11-16, confirmed 2026-11-20; K/U added 2026-12-20)
- Every resistor, capacitor and inductor shows Reference, Value **and Size** (Size in 0.635 mm font).
- Field positions come **only** from the `STYLE` table in `~/.claude/kicad/rcstyle.py` (Kruu PD_PROG template). Never
  invent them. Generators import `STYLE`; on a finished sheet run `python3 ~/.claude/kicad/rcstyle.py
  <sheet.kicad_sch>`, which changes field positions only (S1 applies).
- The table covers R (rotation 0, 90, 180, 270), C (0, 90), L (90), K relays (0) and U ICs (90). K and U show
  Reference and Value only.
- Not covered, place case by case under rule #1: U at rotation 0 (left out on purpose, ICs get nudged for pin
  collisions) and any other rotation.
- Evidence for K and U: `_check/STYLE_MINING_REPORT.md`; examples `Mouser/RPI CM4S/CM4S_CORE_V01/RELAYS.kicad_sch` K1
  and `LMS/GB-B-E1010_V01/AIN.kicad_sch` U30.

## Verification and patch tools (derived, AM6442_V01 2026-12-11)
All in this folder, Python stdlib only, run with `python3 -I`:
- `sch_annotate_copy.py <sheet> <start>` numbers the `?` references of one sheet. Run it on a **scratch copy** of the
  project only (the netlist export needs unique references).
- `sch_netsig.py <netlist.xml> "<sheet name>"` prints a sorted signature of a sheet (IC pin → net, passives as
  (prefix, value, nets) × count). To prove that a re-layout or a patch did not change the circuit: export the netlist
  of the old and of the new version (`kicad-cli sch export netlist --format kicadxml`), normalise the auto names as
  described in the script header, and `diff` the two signatures.
- `sch_patch.py <old generated> <new generated> <target> [--write]` applies the change between two generator outputs
  to a sheet Petr has edited, item by item (symbols, wires, labels, junctions, texts; keys in `sch_items.py`), and
  copies missing `lib_symbols` entries. Without `--write` it only lists the change. With `--write` it refuses while a
  `~*.lck` exists and keeps `<target>.before_patch`.

## Related working rules

Labels:
- **W1 – global or local (2026-10-30).** Global labels for power nets and for signals marked `>>` / `<<` (off-page) in
  the reference. Local labels for plain-text net names, even when the same name also exists as a global label on that
  sheet; the resulting ERC warning `same_local_global_label` is accepted, do not "fix" it. A local label whose
  counterpart is on a **different sheet** is a real break in connectivity: report it.
- **W2 – hierarchical labels (2026-12-20).** Only for a parent → child sheet-pin boundary, each paired with a real
  `(pin …)` on the sheet block. They are not another way to write a global label for the same net, and they are not
  used for power nets (W1). Evidence: `_check/LABEL_MINING_REPORT.md`.

Sheets:
- **W3 (2026-11-27).** Every block of a large SoC/MCU gets its own schematic file, as a sub-sheet of one container
  sheet.
- **W4.** Text drawn in schematics is in English.
- **W5 – PWR_FLAG.** Use Petr's design block `PWR_FLAG` (= stock `power:PWR_FLAG`), placed where the rail is created
  (regulator, bead or 0R output, module input), on a short wire (rule #3). Not on a rail that has no source yet.

Symbols and library:
- **W6.** A new symbol without an existing footprint: stop and ask Petr who creates the footprint.
- **W7 – footprint in Petr's library (2026-12-04).** A new symbol never links a KiCad stock library (`Package_SON:`,
  `Package_DFN_QFN:` …). Copy the stock `.kicad_mod` into `kicad - moje knihovna/PCB/daymoon.pretty` (never overwrite
  a file that is already there; keep its 3D model path) and set the symbol's Footprint to `daymoon:<name>`. Symbols
  already placed: update the Footprint field in the sheets too (text patch, S1 applies). Check:
  `grep '"Footprint"' <lib>.kicad_sym` shows only `daymoon:`.
- **W8.** Every symbol carries its JLCPCB C-code, taken from jlcpcb.com/parts and never guessed. GND pins are passive.
  Paralleled power outputs: the second pin is passive.
- **W9 – updating placed symbols from a changed library.** Replace the `lib_symbols` cache entry with the library
  content (no `_1` duplicates, no `lib_name`). ERC must then show no `lib_symbol_mismatch`.
