# General rules for HW projects

Portable rules for KiCad projects that Petr Dvořák and Claude work on together. They apply to every project; anything
specific to one project belongs in that project's own `CLAUDE.md`. This folder is the only copy to edit.

GitHub: <https://github.com/hwidvorakinfo/AI-assisted_HW_dev_general_rules> (a mirror of this folder; edit here, then
push).

## What to read when

| Before you… | Read |
|---|---|
| start or resume work on a project | `HYBRID_WORKFLOW.md` |
| draw, generate or patch a schematic | `kicad/SCHEMATIC_RULES.md` |
| choose a part, create a symbol or footprint | `PARTS_AND_LIBRARIES.md` |
| reuse a reference design or someone else's design | `REFERENCE_DESIGNS.md` |
| update a tool or check for newer versions (KiCad, KRT, Fill Resistance, kicad-happy, kisi, iBOM, ngspice) | `TOOLS_UPDATE.md` |
| order boards or hand data to a customer | Petr's checklist in `~/Documents/Claudespace/AI Chief/🔴 Požadavky na schéma a DPS před výrobou/` (kept there, not copied) |

`kicad/` also holds the scripts that check or fix the schematic rules. Their usage is in `SCHEMATIC_RULES.md`.

`kicad/footprints/` checks the texts in `daymoon.pretty` (name, Value, description, reference, SMD/THT type), that every 3D model file exists and that every symbol pin has a pad. After adding or editing footprints run `fp_audit.py -v` (read-only); `fp_propose.py` writes the proposal CSV, `fp_apply.py --write` applies the approved rows with KiCad closed.

## Connect a new project

1. Copy `templates/PROJECT_CLAUDE.md` to the project root as `CLAUDE.md` and fill it in. If the project already has a
   `CLAUDE.md`, add the missing parts to it instead.
2. Copy `templates/SESSION_NOTES.md` into the project's documentation folder.
3. For each block, copy `templates/PLAN_TOPIC.md` as `PLAN_<topic>.md`.

## Add or change a rule

1. Write it into the file it belongs to, with its origin: `(Petr, date)` or `(derived)`.
2. New schematic rules get the next number in `SCHEMATIC_RULES.md`, plus one line in `~/.claude/CLAUDE.md`.
3. When Petr confirms a `(derived)` rule, replace the mark with `(Petr, date)`. When Petr rejects it, delete the rule.

## Move to another computer

Copy the whole `# AI` folder, then link the old path, which scripts and notes still use. `~/.claude/kicad` must not
exist yet:

```bash
ln -s "/path/to/# AI/kicad" ~/.claude/kicad
```

The folder is in iCloud. Set "Keep Downloaded" on it in Finder, otherwise macOS may offload the files and they will be
missing offline.
