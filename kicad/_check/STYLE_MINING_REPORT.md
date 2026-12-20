# Style mining report — Track A (geometry), 2026 corpus

Source: `_check/2026_corpus_manifest.md` (192 projects, 603 `.kicad_sch` sheets actually parsed —
the miner counts by directory, and one directory, `PLG_FFE01_166MM_protostrip`, holds two of the
192 manifest entries sharing the same sheets, so its files were only walked once).
Tool: `kicad/style_miner.py` (new, kept alongside `rcstyle.py`). Raw numeric dump:
`_check/style_report_raw.txt`.

**Nothing here is applied automatically.** Everything below is `(derived)`, same as rules #1–12
started out — it needs Petr's yes/no before `rcstyle.py`'s `STYLE` dict or `SCHEMATIC_RULES.md`
change for real.

## What the data actually says (read this before the tables)

For **R/C/L**, the `Size` field (the one `rcstyle.py` already owns) comes back 86–99% consistent at
the exact values already in `STYLE` — that's the mining method validating itself against a known
answer, not a new finding.

For **Reference/Value** on R/C/L, agreement is only 11–27%, which looks like a problem but isn't one:
rule #1 explicitly tells me to nudge a field whenever it would land on a neighbour, a wire or the
frame. Across 600 sheets, most R/C/L fields *have* been nudged at least once, so "the most common
offset" measured this way undercounts the real default — it's drowned out by legitimate one-off
moves. The `Size`-field result above is the honest signal for R/C/L; the Reference/Value numbers
below are not a reason to touch the existing, already-confirmed `STYLE` entries.

**What Track A could not look at:** wire-stub length at a pin and label-to-pin relationships need
the symbol's own pin geometry from the `.kicad_sym` library, not just the `.kicad_sch` placement —
out of scope for this pass, left for later if it turns out to matter.

## Proposed new `STYLE` entries (component kinds `rcstyle.py` doesn't cover yet)

High n, high agreement, not already confirmed as a rule — these are worth Petr's look first:

| Kind | Rotation | Field | dx, dy | angle | justify | n | agreement |
|---|---|---|---|---|---|---|---|
| **K** (relay) | 0 | Reference | 16.51, −1.27 | 0 | left | 246 | 96% |
| **K** (relay) | 0 | Value | 16.51, 1.27 | 0 | left | 246 | 96% |
| **U** (IC) | 90 | Reference | 1.778, −2.286 | 90 | left | 186 | 81% |
| **U** (IC) | 90 | Value | 7.62, 2.54 | 90 | left | 186 | 81% |

Both spot-checked visually, not just by the numbers: K against `Mouser/RPI CM4S/CM4S_CORE_V01/RELAYS.kicad_sch`
(K1, IM03GR), U@90 against `LMS/GB-B-E1010_V01/AIN.kicad_sch` (U30, the LM4040 voltage reference) —
both match the table above exactly on screen. K's library check also confirms it's genuinely relays
(`!ostatni:G6KU-2`, `!ostatni_JLCPCB:HFD4/5-SR`, `LAN_LOCK:IM03TS` — "miscellaneous" library, but real
relay part numbers, not a mislabeled kind).

`U @ rotation 0` (the single most common IC placement, n=1269) stayed too scattered to propose
anything (12–24% agreement) — ICs get nudged for pin-collision even more than passives, and 280–336
distinct offsets confirm it. Worth a manual look at a handful of examples rather than a statistical
default.

**Correction after visual spot-check:** the raw report's "X @ rotation 90, 74%, n=43" looked like a
crystal candidate (Reference-letter `X` usually means crystal) but isn't one — rendering an example
(`Mouser/IQS7221E_V01`) showed `X1`–`X4` are touch-pad connectors there, and a library check across
the whole corpus confirms it: of 92 `X`-prefixed placements, only 5 are genuine crystals (`!krystaly:…`,
`celus:…`), the rest are mounting holes (`!mounting:M1.5Pad`), PCB legs, touch pads, net ties and
logos — Petr's own crystal reference letter in this corpus is **Y**, not **X**. Retracted; not a
usable candidate. **Y** itself (the real crystal reference) only had n=26–40 per rotation in this
corpus, too little to propose a default yet — revisit once more crystal-bearing projects are mined.
This is a reminder that `ref_kind()` (Reference-letter → "kind") is a coarse heuristic that can be
wrong for letters libraries reuse for different things (`X` here, possibly others) — worth a
lib_id-based cross-check before trusting any kind this heuristic hasn't already confirmed.

Weak/low-n signal, not proposed, listed so the question isn't silently dropped: **RV** (0°, Reference
82% but Value only 23%, n=44), **JP** (90°, 86% but n=7), **M**, **TH**, **S**, **FID**, **FTG**,
**H@180** — all under 50 occurrences, several under 15. Revisit once the corpus grows (next year) or
if one of these component types becomes common in a specific project.

## Title-stamp position (cross-check of rule #4)

| Paper | n texts | Rule #4 says | Most common actual |
|---|---|---|---|
| A2 | 16 | (528.33, 384.874) | (529.59, 383.54) × 6 — rule's own value is 3rd most common |
| A3 | 89 | (354.33, 261.874) | (354.076, 261.62) × 8, rule's exact value tied 3rd × 5 |
| A4 | 238 | (231.14, 174.498) | (230.632, 173.99) × 17, rule's exact value tied 1st × 17 |

Rule #4's numbers are real and present, but not the single dominant position on any paper size —
there's a cluster of near-identical positions within ~0.5 mm of each other and of the rule, most
likely sub-pixel/snap drift across KiCad versions or manual nudges of the title text itself. Not
proposing a change; flagging that "exact rule #4 position" and "within 0.5 mm of it" should probably
both count as compliant when `sch_title_stamp.py` or a future checker verifies this.
121 texts had no paper size resolved (`PAPER_RE` miss) — likely custom/user paper sizes; not
investigated further this pass.

## Repeated-group pitch (bank spacing, rule #5 style) — by kind

Raw histograms in `style_report_raw.txt` section 2. Two readable results:
- **R**: dominant spacings 2.54 mm and 6.35 mm — matches rule #5 exactly (pull-up/down bank pitch
  and row pitch). No new finding, a confirmation.
- **TP** (test points): dominant spacing 2.54 mm (n=124 of 735) — test points placed in their own
  small rows/columns at the same 2.54 mm grid as everything else; not a distinct "TP bank" rule,
  just the general grid.
- Other kinds (**U**, **X**, **Y**, **SW**, **TH**) showed no single dominant spacing — most of
  their "repeated-group" hits are two unrelated parts that happen to share an X or Y coordinate by
  grid coincidence, not an intentional bank. This part of Track A needs a stricter same-row test
  (3+ in a line, not just 2) before it's trustworthy; not proposing anything from it this pass.

## Label / global_label rotation+justify (n=11508 / 3295)

| | 0°/left | 180°/right | 90°/left | 270°/right |
|---|---|---|---|---|
| label | 56% | 33% | 1.7% | 10% |
| global_label | 37% | 56% | 4.8% | 2.3% |

Consistent with the existing "Related working rules" note (global labels for power/off-page nets,
local labels for plain signal names) — the split between 0°/left and 180°/right in both is exactly
what you'd expect from signals flowing both left-to-right and right-to-left across a sheet, not a
drawing inconsistency. No new rule proposed; confirms the existing one is complete enough to cover
the bulk of real usage.

## Suggested next step

Petr's yes/no on the 6 proposed `STYLE` rows (K, U@90, X@90) above — if confirmed, they go into
`rcstyle.py`'s `STYLE` dict and a line is added to `SCHEMATIC_RULES.md`'s "R/C/L fields" section
(renamed to cover more kinds, or a new rule number) exactly like the existing R/C/L entries.
Track B (visual/idiom mining — crystal networks, LED+R, dividers, shield/EMC, etc., across rendered
sheets) is separate work, not started yet.
