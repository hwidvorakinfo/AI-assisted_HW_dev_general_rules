# Updating the EE tools

How to find out that a tool has a newer version, and how to update it without breaking a running project.
Origin marks as in `README.md`.

## 1. Is anything out of date?

```bash
python3 -I "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Data/Design/# AI/tools/tool_versions.py"
```
About 5 s and read-only. It reads the installed versions and the newest upstream tags with `git ls-remote`, so it needs
no GitHub token. Exit code 1 means something shows `UPDATE` or `CHECK`, or there is a `NOTE` other than the KRT one.
It also checks:
- that the kisi plugin and the kisi CLI in `~/Tools/kisi` have the same version;
- that the kicad-happy and kisi plugins stay disabled in Claude Code. Their skills collide with Petr's own, and
  `skillOverrides` does not affect plugin skills; `/hw-review` runs their scripts from the marketplace clones. `(derived)`

**When to run it:** before every new project, while the project is still clean and its first checks (baselines,
test runs) are about to be made `(Petr, 2026-12-20)`. Update what it reports at that moment, run the regression checks
below, then start the project, so that all its baselines come from one set of tool versions. Write those versions into
the project's `SESSION_NOTES.md`. Never update in the middle of a running project. `(derived)`

## 2. Rules

- **Nothing updates by itself.** Marketplaces of third-party plugins in Claude Code have auto-update off. KRT, Fill
  Resistance and kisi CLI are pinned. `(derived)`
- **One tool at a time**, each followed by its regression check below. A check that changes means: read the release
  notes, decide, and log it. `(derived)`
- **Log every update** in the table at the end of this file. `(derived)`
- KiCad **major** versions (11, …) are a decision per project, not a routine update. The checker reports a new major
  only as a note. `(derived)`

## 3. Per tool

| Tool | Update | Regression check after the update |
|---|---|---|
| **KiCad** (patch, e.g. 10.0.8 → 10.0.9) | Download the DMG from kicad.org and replace the app. | Re-run `~/krt/.venv/bin/python3 install_plugin.py`, because pip packages in KiCad's Python live inside the app bundle (AI_EE_WORKFLOW §14.1). Then run `/kicad-pdn-dc` on the Kruu example: the API must connect and the numbers must match. Then run `/kicad-mfg-export` on a small project and diff the file list. |
| **KRT CLI** `~/krt` | Follow AI_EE_WORKFLOW §14.1: make a fresh clone, because the author force-pushes. Never update KRT through the KiCad Plugin and Content Manager. | Run old and new `check_connected`, `check_drc`, `check_assembly` and `check_mounting_holes` on a copy of CM4S_CORE_V02 and diff the outputs. `install_plugin.py` also copies the plugin into KiCad 6.0–8.0; delete those copies, because KRT does not support them. Check that every tool named in `KRT_RUNBOOK.md` and the krt-* skills still exists. |
| **Fill Resistance** | Change `PIN=` in `~/.claude/skills/kicad-pdn-dc/scripts/setup.sh`, then run `setup.sh`. | Run on `examples/KRUU_RPIPAD_V01`. The numbers must match `_check/pdn_kisi-compare_2026-12-20/RESULT.md` (pdn-dc column) within ±0.2 mV. |
| **kicad-happy** | `claude plugin marketplace update kicad-happy`. This updates the clone that `/hw-review` runs; the plugin stays disabled. | Run `tool_versions.py`: the plugin must still be disabled. Run `/hw-review pcb` on `Mouser/BMI423_V01`: 11 findings, 2 known noise, SPICE 9/9 pass (2026-12-20). If rule IDs changed, update `summarize.py` and `~/.kicad-happy.json`. |
| **kisi** (clone **and** CLI together) | `claude plugin marketplace update kisi` (the plugin stays disabled), then download `kisi.html`, `kisi-advanced.html`, `kisi.mjs` and `kisi-docs.pdf` of the **same** version into `~/Tools/kisi/`. | Run `kisi power` with `_check/pdn_kisi-compare_2026-12-20/kisi/KRUU_RPIPAD_V01.kisi.json` on a copy of Kruu iPad. Compare with the kisi column of RESULT.md; for example, PD_VBUS_LV is 9.5 mV. |
| **InteractiveHtmlBom** | KiCad Plugin and Content Manager → Update. | Run `/kicad-mfg-export` on a small project; the iBOM must open. |
| **ngspice** | `brew upgrade ngspice` | `/hw-review sch` on BMI423: SPICE 9/9 pass. |

## 4. Update log

| Date | Tool | From → to | Regression check | Note |
|---|---|---|---|---|
| 2026-12-20 | kicad-happy, kisi | new → 3.0.3, 0.3.4 | baseline taken (BMI423, Kruu iPad) | installed |
| 2026-12-20 | ngspice | 46 → 47 | `/hw-review sch` BMI423: SPICE 9/9 pass | brew |
| 2026-12-20 | KRT CLI + plugin | 0.24.2 → 0.24.18 | CM4S_CORE_V02 copy: conn, DRC, assembly and holes identical (new one drops shapely warnings); all tools used by the krt-* skills still exist | fresh clone, prebuilt router; old one in `~/krt_0.24.2_old`; plugin copies for KiCad 6–8 deleted |
| 2026-12-20 | KiCad | 10.0.8 → 10.0.9 | Kruu iPad copy: DRC 27 and ERC 157 violations, identical by type; KiCad Python still has scipy and shapely | DMG signed and notarized (KiCad Services Corporation); old app in `~/Downloads/kicad-10.0.9/KiCad_10.0.8_old` |
| 2026-12-20 | InteractiveHtmlBom | 2.12.0 → 2.13.0 | `/kicad-mfg-export` on a BMI423 copy: lib-sync gate stops as it should (exit 3, out-of-date symbols); with `--skip-lib-check` the `data/` file list is identical to the original export and the iBOM is generated | PCM Install from File (Petr) |
| 2026-12-20 | (after all four) | | `/kicad-pdn-dc` on Kruu iPad in KiCad 10.0.9: all 10 nets identical to the morning run (202 mW) | `tool_versions.py`: everything OK |

