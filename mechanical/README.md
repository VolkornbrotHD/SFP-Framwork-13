# Enclosure for the SFP+ card (first complete draft, 27 December 2026)

**Not ready to order.** The boards have no layout yet and some part sizes are unconfirmed (see below). A 3D print for a fit test is the right next step.

![Overview](enclosure_overview.png)

| File | Content |
|---|---|
| `SFP_Card_Enclosure.FCStd` | FreeCAD model: tub, two lids, both boards, part envelopes |
| `Tub`, `Card_lid`, `Outer_lid` (`.step`, `.stl`) | Parts to print or machine |
| `SFP_Card_Assembly.step` | Everything together |
| `build_enclosure.py` | Builds all of the above; parameters at the top. **Overwrites the files here** |
| `fit_check.txt` | Overlap, assembly and gap checks from the last build |

## Design
- 30 mm wide, 82.2 mm long without the plug, 15.1 mm high outside the laptop, 8.8 mm in the slot (6.8 + 2 mm below).
- One-piece aluminium tub, two flat lids. Card lid: two M1.6 countersunk screws, front edge trapped under the outer lid. Outer lid: four M2 countersunk screws.
- **The daughterboard plugs straight into the mainboard** (DF40, 1.5 mm stack), without a flex cable. A tongue of the daughterboard sits under J2.
- Module and plug forces go into the tub through board shoulders, not through the DF40 connector.
- The bridge chip and FPGA cool into the tub through thermal pads: 0.7 mm gap at the bridge, 0.4 mm at the FPGA (maximum package height).

## Why the flex cable went away
In Rev 12 the flex connector P2, the FPGA U2 and the RP2040 U12 sat where the SFP+ cage's posts come through the board (post positions from KiCad's `Connector_SFP_and_Cage`, a TE cage). Keeping the flex would add about 5 mm of length to make room for P2 behind the cage. The direct connection needs no extra length and removes two connectors and the cable.

Leia (27 December 2026): the flex was there so the chip could fit on the bottom, and the chip has since changed. The earlier Intel 82599 was 2.54 mm high; the GW5AT-15 is at most 1.35 mm. There is 1.75 mm between the daughterboard and the tub floor, so the FPGA fits with 0.4 mm left for a thermal pad. A future daughterboard with a chip taller than about 1.35 mm on the underside would need the flex again.

## What this asks of the boards
- Daughterboard 0.8 mm thick (Rev 12: 1.57 mm), ending 7.1 mm behind the cage front. New part positions are in the script.
- Cage posts trimmed to 1 mm below the board, or a cage with short posts.
- Mainboard: corners cut for the lid posts, and a 6.1 x 0.96 mm tongue for the USB-C plug, which KiCad's Molex 105444 footprint needs and the Rev 13 outline lacks.
- Nothing on the daughterboard's underside below J2, and nothing on the mainboard's top above J2: both faces are supported there.
- Mainboard top parts at most 1.4 mm high. The 1.27 mm debug pin header J3 is probably too tall; choose a low one.

## Checked
- No overlaps between any two parts; both boards and both lids can be lowered in from above, in order.
- Slot walls compared with Framework's own `ExpansionCard.scad` at about 30,000 points: same shape except for one 0.3 mm fillet left out.

## Not confirmed
- Cage envelope (15.1 x 9.75 mm) and the post positions of the cage actually bought. Molex 74754-0103 is listed as discontinued.
- USB-C plug tip position, ASM2464PD maximum height.
- 2 mm of room under the laptop slot (measured by Leia) and 0.4 to 0.8 mm left to the desk (Rev 12 estimate).
- Temperatures, strength and wall thickness for machining.

Slot geometry is based on Framework's ExpansionCard.scad, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
