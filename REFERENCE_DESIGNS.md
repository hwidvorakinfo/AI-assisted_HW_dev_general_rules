# Working from a reference design

Applies to a manufacturer's reference design (EVM, starter kit) and to an existing design taken over from someone else.

Origin marks: `(Petr, date)` = stated by Petr. `(derived)` = taken from practice on earlier projects, not stated by
Petr as a rule.

## Before drawing

- **A reference in OrCAD (`.DSN`) is converted to KiCad with orcad2kicad** (KiCad nightly CLI from the DMG, its
  settings isolated with `KICAD_CONFIG_HOME`, the installed KiCad untouched), then checked net by net against the
  board netlist. Worked example: `Mouser/AM6442_V01/02_docs/ORCAD2KICAD_CONVERSION.md`. `(derived)`

- **Trace the block net by net first**, from the netlist where one exists. Do not rely on the picture of the page
  alone. `(derived)`
- **Write a "Function / Reference / Ours" table** that covers every part of the block. Give a reason for each
  deviation. `(derived)`
- **Take over not-fitted parts as DNP**, do not drop them silently. `(derived)`
- **TI EVM BoM tables:** the rows after the fiducial (FID) rows are not fitted, even when the table has no Quantity
  column (with a Quantity column they show Qty = 0). Cross-check them against alternative-pair footprints in the
  schematic (e.g. 0R to CC vs 0R to GND). `(Petr confirmed on a physical board, 2026-11-17)`

## Swapping a part

- **Read the new part's datasheet for** pinout, enable polarity, current limit and the capacitors required at its
  pins. Do not assume the reference circuit around it still fits. `(derived)`
- **Same package does not mean same pinout.** For footprints shared by several vendors (memories, for example),
  compare the ball or pin maps before a swap, including NC and "do not use" pins. `(derived)`

## After drawing

- **Compare the finished sheet with the reference pin by pin** through the exported netlist
  (`kicad-cli sch export netlist`). The only differences left are the deviations documented in the table.
  `(derived)`
- Example implementation (project AM6442_V01): `02_docs/tools/netlist_query.py compare`. It is tied to that project's
  reference netlist.

Label conventions for redrawn reference pages are in `kicad/SCHEMATIC_RULES.md`, "Related working rules".
