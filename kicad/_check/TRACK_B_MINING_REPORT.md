# Track B mining report (2026-12-20)

Visual/gestalt idiom mining, run as 6 parallel Opus 5.5 subagents against the 2026 corpus
(`_check/2026_corpus_manifest.md`), one idiom or small cluster per agent. Each rendered real sheets
(`kicad-cli sch export pdf` → `pdftoppm`), read `SCHEMATIC_RULES.md` first to avoid duplicating
rules #1–12, and reported back a draft rule only where the same habit showed up in several
independent projects — explicitly not forcing one from thin evidence. I spot-checked one rendered
example per candidate myself (crops in `_check/trackb_examples/`) before writing any of this up.
**#13–#18 below are confirmed (Petr, 2026-12-20) and are now in `SCHEMATIC_RULES.md`.** The 0R→PWR_FLAG
addendum under #15 is not confirmed yet, still open.

## Confirmed candidates (visually spot-checked, multiple independent customers) — now rules #13–18

### #13 – Crystal oscillator cluster
Crystal drawn horizontally (rot 0) right next to the IC's XTAL pins, one pin wire running straight
across to the IC and the other rising above the crystal to the IC. Each load cap stands vertically
(rot 0) directly under its crystal pin, 6.35–8.89 mm to the side of centre, 2.54–5.08 mm below — its
top pin is a junction on the crystal-pin wire. Case pins (2+4, tied) and both cap grounds end in GND
right under the cluster — either one shared bar or separate GND symbols, both seen. An optional
parallel 1M0 (seen on Ethernet PHY crystals only) sits horizontal, centred above, dy ≈ −6.35 mm. No
net labels inside the cluster.
Confidence: high — same geometry in Celus/Fedevel (shared design), LMS, Elektor, JK Energo, Konnect,
Lobaro, Profiled. A vertical-crystal variant exists in 4 other projects (LMS Ethernet, Nolam, CAGEM) —
real minority habit, rule should say "preferred", not absolute.
Example: `Mouser/.../Konnect/USB2422_V01` Y1, `_check/trackb_examples/crystal_konnect.png`.

### #14 – Indicator LED + resistor as one vertical column
A status LED and its series resistor sit in the same X column, stacked vertically: rail/label enters
at the top, return (GND/FET drain/GPIO) leaves at the bottom. Resistor goes below the LED (cathode
side) by default — 15 of 19 mined instances; 4 exceptions put it above, all with a 0805 LED. Several
indicators side by side form a row of columns at a constant pitch. Horizontal drawing is reserved for
LEDs built into a connector/PHY (RJ45 status LEDs).
Confidence: medium-high — 19/19 cases vertical, from 3 independent design families (Mouser sensor-demo
template, CM4S, LMS); which side the R goes on is a preference, not a hard rule.
Example: `Mouser/MAQ473_V01` D1/R1, `_check/trackb_examples/led_r_maq473.png`.

### #15 – Regulator feedback divider: vertical column under the Vout test point
A converter/LDO's FB divider is a vertical stack of resistors (rot 0), hanging straight down from the
output rail at the same x as the Vout test point, placed before the output caps. Top resistor
connects straight up with no bend; bottom resistor (or a trimming pair) ends in its own GND. FB pin
wire is plain — horizontal, at most one vertical jog to a junction at the midpoint; no net label
unless the pin is far away, then a local label `FB` at both ends.
**Related, seen in the same circuits (ask separately):** converter output often continues
output-caps → a 0R → `PWR_FLAG` → the named rail symbol, at the right end of the row (3 projects:
Kruu, Celus, SMARTIO). Distinct from rule #11 (0R on config pins) — this 0R is in the power path, not
a config pin.
Confidence: medium-high — 3 customers (Fedevel/SMARTIO, Kruu, Celus), 5 converter instances, same
pattern in CERN (not counted as fully independent — those sheets don't look like Petr's own drawing).
Example: `Fedevel/KiCad_for_Makers/SMARTIO_V01/P3_3V3` R2/R3,
`_check/trackb_examples/fb_divider_smartio_p3.png` (also shows the 0R→PWR_FLAG→rail habit, R4).

### #16 – Power input: fuse, then TVS shunt
A power input enters from the left (connector or hierarchical label). The fuse sits horizontally in
the rail. The TVS sits *after* the fuse as a vertical shunt from a T-junction on the rail — cathode to
the rail, straight wire down to its own GND. Ref/Value sit to the right of the TVS body. Reasoning
given by the mining agent: the fuse must come first so it limits what the TVS has to absorb during a
sustained overvoltage. Any reverse-polarity FET, filter or bulk cap follows further right.
Confidence: medium-high — 6 independent customers (Kruu×2, Panconnect, Nolam, CMI). One counterexample
(Panconnect CMS04, an older design, TVS before the fuse). Spacing between fuse and TVS is *not*
consistent (7.6–24.1 mm) — don't encode a distance, just the order and shunt shape.
Example: `Nolam/NES-PANEL21_CARRIER01/FX30B` F1/D1, `_check/trackb_examples/fuse_tvs_nolam.png`.

### #17 – Unused connector pin: no-connect cross, never an "NC" label
An unused connector pin gets KiCad's no-connect cross exactly on the pin end — no stub wire, no label,
and specifically never a text net name like "NC"/"DNC" (0 such labels against 226 no-connect crosses
across the mined sheets). Used signal pins get a horizontal wire and a label; all the labels on one
side of a connector end in a single vertical column (the stub length itself isn't fixed — it ranges
2.5–15 mm even within one connector, so don't encode a distance). Ground pins on one side of a
connector join through one wire to a single shared GND symbol; supply pins get power symbols, not
text labels.
Confidence: high for "no NC label" (3 customers, 6 connectors) — note the no-connect-cross part alone
is just standard KiCad practice, the useful part Petr-specific is the "never write NC as a label" half.
Medium for the column-alignment and shared-GND parts (4 projects each).
Example: `Celus/Blues_agriculture_switch/.../sheet_6_Radio Broadcasting` J3 (M.2 connector),
`_check/trackb_examples/connector_m2_celus.png`.

### #18 – Sheet reading order: left to right, shunts hang down to a shared GND row
Every power/signal chain reads left to right: source (connector, input rail/label) on the left, output
on the right. Shunt parts (caps, dividers, TVS, pull-downs) hang down off the main line, each with its
own GND symbol, and all the GND symbols of one row sit at the same y (not gathered at the sheet
bottom — the mining agent explicitly checked for and did not find that habit). Labels leaving the
sheet sit at the ends of the chain (input side angle 180 on the left, output side angle 0 on the
right), not pinned to the sheet frame. Several converters on one sheet stack in rows, never columns.
The circuit sits roughly centred on the sheet, not anchored top-left.
Confidence: medium — the left-to-right chain + shared-row GND is backed by 5 independent projects
(Kruu, Celus, Fedevel, LMS, Mouser) plus CERN; "labels at the chain ends" specifically is weaker, only
2 projects.
Example: `Kruu/KRUU_FB_MK5_V01/POWER`, `_check/trackb_examples/sheet_layout_kruu_power.png`.

## Checked, not enough evidence for a rule (recorded so nobody re-investigates blind)

- **Antenna matching network.** Only one real matching network exists in the whole corpus
  (`SPKTRL_R02`: series L, shunt C, series L, NP pads kept and crossed out). The other two antenna
  projects use no matching network at all, or just a DC-block cap. One example isn't a pattern — if a
  similar project comes up, this is the only reference style to reuse, not a confirmed rule.
- **Op-amp gain/feedback network layout** (Rfb horizontal under the op-amp, Cf directly below it, blue
  gain-formula note beside it). Only 1 independent source — the two sheets that show it share the same
  underlying 150 V/A design, not separately drawn. Worth watching for more examples later, not deciding
  now.

(The button-debounce finding from the mining pass is dropped from this report — Petr's call,
2026-12-20: this effort is about drawing *form*, not circuit-design decisions, and whether to add a
debounce network is the latter, out of scope here.)

## Files
- Subagent renders (temporary, in scratchpad, not in this repo): one folder per idiom under
  `/private/tmp/claude-501/s/645284510490/scratchpad/trackb_*`.
- `_check/trackb_examples/*.png` — one spot-checked crop per candidate above, kept for the record.
