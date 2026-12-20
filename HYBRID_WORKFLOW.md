# Hybrid workflow – Petr + Claude

How a KiCad project is shared when Petr draws part of the schematic and Claude generates or patches the rest.

Origin marks: `(Petr, date)` = stated by Petr. `(derived)` = taken from practice on earlier projects, not stated by
Petr as a rule.

## 1. Who owns which sheet

- **Keep an ownership table** in the project's `CLAUDE.md`: sheet / owner (Petr or Claude) / state. Check it before
  touching a sheet. `(derived)`
- **A generator makes the first version only.** Once a sheet is handed over, it is Petr's. Before any later change
  run `git diff -- <sheet>`; if Petr has edited the sheet, never regenerate it, make a targeted text patch.
  Why: a re-run generator wiped Petr's uncommitted rework (2026-11-16). If it happens anyway, restore from KiCad's
  backup zip (`<project>-backups/`) and tell Petr. `(derived)`
- **Petr's manual edit of a generated sheet is the format to follow.** Read what was changed and use it on the next
  sheets. `(Petr, 2026-12-11)`

## 2. Writing files while KiCad may be open

- **An open KiCad project overwrites script-written sheets.** KiCad does not reload sheets changed on disk; its next
  save writes its own copy of them. Why: a generated sheet was lost this way (2026-11-20). `(derived)`
- **Lock check, backup and copy go in one command**, so the check really gates the write. A check done earlier in the
  session does not count. `(derived)`

  ```bash
  cd "<project>" && if ls -A | grep -q '^~.*\.lck$'; then echo "KiCad is open - not writing"; else
    cp -p X.kicad_sch "<backup dir>/" && cp "<scratch>/X.kicad_sch" X.kicad_sch; fi
  ```

- **If a lock exists**, generate and verify in a scratch copy of the project, then ask Petr to save and close KiCad
  before copying in, and to reopen it afterwards. `(derived)`
- **Symbol library files (`.kicad_sym`) are safe to edit while KiCad is open**: KiCad only rereads them, it does not
  write them back. `(derived)`

## 3. Plan, then execute

- **A planning session writes `PLAN_<topic>.md`, an execution session carries it out.** `(Petr, 2026-12-11)` Each step
  names the target sheet or file, the parts (MPN), the values with their source, and how to verify it. `(derived)`
- **Split a longer list into separate tasks; never implement it in one go.** `(Petr, 2026-12-11)` After each task,
  report and wait for Petr's go. `(derived)`

## 4. Stop and ask Petr

- A new symbol has no existing footprint – see `PARTS_AND_LIBRARIES.md`. `(Petr, 2026-11-20)`
- A part would differ from the reference design and Petr has not decided it. `(derived)`
- Two sources contradict each other (datasheet, reference design, notes, an earlier decision). `(derived)`

## 5. Start and end of a session

- **New project, before its first check or baseline:** run `tools/tool_versions.py` and update what it reports
  (`TOOLS_UPDATE.md`), then record the tool versions in `SESSION_NOTES.md`. Not again until the next project.
  `(Petr, 2026-12-20)`

- **Start:** read `SESSION_NOTES.md`, then `git log` and `git status` to see what Petr changed since. `(derived)`
- **End:** record the state per sheet, dated decisions and open questions in `SESSION_NOTES.md`. `(derived)`
- **Mark a TODO item `[x]` only when it is done and verified.** `(derived)`
- **Commit only when Petr asks.** `(derived)`

## 6. When a sheet counts as done

All four checks, every time `(derived)`:

1. `python3 ~/.claude/kicad/sch_pin_contacts.py <sheet>` reports 0.
2. ERC shows no new violation types compared with the state before the change.
3. The exported netlist matches the planned connection table (or the reference, see `REFERENCE_DESIGNS.md`). For a
   re-layout or patch of an existing sheet: `sch_netsig.py` of old and new is identical apart from the planned
   changes (tools in `kicad/SCHEMATIC_RULES.md`). `(derived)`
4. The sheet is rendered and looked at, against `kicad/SCHEMATIC_RULES.md`.
5. When the whole schematic is done, before layout: `/hw-review` stage `sch` (circuit check and SPICE, kicad-happy);
   its findings are read and triaged. Not on projects where the client forbids AI. `(Petr, 2026-12-20)`

Say explicitly what was not verified.
