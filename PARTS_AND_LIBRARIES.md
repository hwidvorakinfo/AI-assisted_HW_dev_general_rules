# Parts and libraries

Rules for choosing parts and for creating symbols and footprints. How parts are drawn on a sheet is in
`kicad/SCHEMATIC_RULES.md`.

Origin marks: `(Petr, date)` = stated by Petr. `(derived)` = taken from practice on earlier projects, not stated by
Petr as a rule.

## Choosing a part

- **Look in Petr's libraries and design blocks first** (`Design/kicad - moje knihovna/`, blocks in
  `!design_blocks.kicad_blocks/`). Create a new symbol only when nothing fits. `(derived)`
- **Check lifecycle, stock and lead time before committing to a part.** Write stock figures with the date they were
  checked. Why: a memory chosen for a design turned out to be obsolete after work had started (2026-11-27).
  `(derived)`

## Symbols

- **Check every pin** (number, name, electrical type) against the datasheet of the exact MPN and package. `(derived)`
- **Every symbol has a `JLCPCB` field** with the C-code from <https://jlcpcb.com/parts> for the exact MPN, including
  the package and reel suffix. `(Petr, 2026-10-30)` If JLCPCB does not list the part, leave the field present but
  empty and say so. Never guess a code. Look it up with `jlcpcb_lookup.py <MPN>` of the skill
  `kicad-new-symbol-from-graphics` (JLCPCB's own search API; web search does not index C-codes) and report the stock
  and whether it is a basic or an extended part. `(derived)`
- **Fields of a new symbol, in this order:** Footprint, Datasheet, Description, Supplier (the project's distributor,
  else Digikey), MOC (= MPN), JLCPCB, ki_keywords, ki_fp_filters – Petr's library convention, matching his BoM export columns.
  `(derived)`
- **Two power outputs tied together:** set the second pin to passive in the symbol. This is the fix for the ERC
  `pin_to_pin` conflict. `(Petr, 2026-10-30)`
- **GND pins are passive.** `(derived)`
- **Symbols used by one project only go into a project library**, referenced through `${KIPRJMOD}`. No absolute paths
  in `sym-lib-table` or `fp-lib-table`. `(derived)`

## Footprints

- **No footprint for a new symbol → stop and ask Petr.** Say what was searched and give the package, body size, pitch
  and pad count. Petr decides who creates it. Do not place the part before Petr answers. `(Petr, 2026-11-20)`
- **Symbols link only to `daymoon:<name>`**, never to a KiCad stock library. Copy a fitting stock `.kicad_mod` into
  `Design/kicad - moje knihovna/PCB/daymoon.pretty` first; never overwrite a file that is already there.
  `(Petr, 2026-12-04)`
- Check: `grep '"Footprint"' <lib>.kicad_sym` shows only `daymoon:` links.
