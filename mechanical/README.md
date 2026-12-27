# Enclosure for the SFP+ card (third draft, 27 December 2026)

**Not ready to machine.** The boards have no layout yet. 3D print the parts first and test the fit in the laptop.

**Open problem:** this draft needs a connector pair between the boards with a mated height of 0.8 mm or less. None with both halves in stock at JLCPCB/LCSC has been found (research thread, 27 December 2026, not exhaustive). See "Connecting the boards".

![Overview](enclosure_overview.png)

| File | Content |
|---|---|
| `SFP_Card_Enclosure.FCStd` | FreeCAD model: tub, two lids, both boards, screws, part envelopes |
| `Tub`, `Card_lid`, `Outer_lid` (`.step`, `.stl`) | STEP for CNC, STL for 3D printing |
| `SFP_Card_print.3mf` | All three parts turned the right way up for a slicer, made by `make_print_file.py` |
| `SFP_Card_Assembly.step` | Everything together |
| `build_enclosure.py` | Builds all of the above; parameters at the top. **Overwrites the files here** |
| `check_tool_reach.py` | Tests whether a 3 mm end mill reaches everything from above and below |
| `fit_check.txt` | Overlap, assembly and gap checks from the last build |

## Design
- 30 mm wide, 82.2 mm long without the plug, 15.75 mm high outside the laptop, 8.8 mm in the slot (6.8 + 2 mm below).
- One-piece aluminium tub, two flat lids. The card lid's front edge is trapped under the outer lid.
- The daughterboard is 1.6 mm thick (z 0.65 to 2.25), so it meets the cage's 1.57 mm minimum. Leia asked for the thicker board on 27 December 2026.
- No flex cable (decided by Leia, 27 December 2026): a tongue of the daughterboard sits under J2 and plugs straight into the mainboard.
- Both boards are screwed to the tub. The bridge chip and FPGA cool into it through thermal pads. The FPGA gap is 0.30 mm at maximum package height and 0.38 mm nominal, for a 0.5 mm Thermal Grizzly Minus Pad Extreme 2. The product page gives no compression figures, so that squeeze is not confirmed. The bridge chip gap is 0.70 mm.

## Connecting the boards
The mainboard height is fixed by the USB-C plug, the floor by the desk. With a 1.6 mm daughterboard and the FPGA below it, that leaves 0.8 mm for the connector. The DF40 (1.5 mm) no longer fits. Options, none modelled yet:
1. Daughterboard above a mainboard tongue outside the laptop, with DF40: about 4.7 mm taller (about 20.5 mm), room for any board thickness.
2. Flex cable again: about the present height, but one more part and two more connections for the fast signals.
3. 0.8 mm daughterboard with DF40, as in the second draft: 15.05 mm high, but below the cage's minimum board thickness.
4. Hirose BM28 (0.6 mm): fits, but JLCPCB/LCSC has the receptacle (C3651821) out of stock and does not list the plug. No PCIe statement found.

## Screws (all metric)
| Where | Screw | Count | Tapped hole in the tub |
|---|---|---|---|
| Daughterboard | M2 x 4 pan head (ISO 7045) | 4 | M2, through |
| Mainboard | M2 x 3 pan head (ISO 7045) | 3 | M2, through |
| Outer lid | M2 x 5 countersunk, 90 degrees | 4 | M2, 7 mm deep |
| Card lid | M1.6 x 4 countersunk, 90 degrees | 2 | M1.6, 3.7 mm deep |

Do not use screws longer than 4 mm on the daughterboard: the tips end 0.25 mm above the tub's underside. Plug the boards together before tightening the mainboard screws.

## CNC notes
- Inside corners have a 1.6 mm radius for a 3 mm end mill. The deepest pocket is about 13.3 mm, so the tool needs at least 14 mm reach.
- Drill 1.6 mm for M2 and 1.25 mm for M1.6 cut threads.
- The tub needs several setups: top, both long sides (Framework rails, latch pockets, cooling slots), the plug end (USB-C opening), and the underside step at the plug end.
- The rail grooves have a sloped floor of about 45 degrees: use a 90 degree V cutter.
- Thinnest walls: 1.0 mm floor, 1.2 mm sides outside the laptop, about 0.7 mm behind the rail grooves (same as Framework's).

## SFP+ cage
Chosen by Leia: HCTL HC-SFP-01L (JLCPCB/LCSC C2897292) with connector HC-SFP-20P (C2897291), from the manufacturer's drawings. The hole pattern is the same as KiCad's `Connector_SFP_and_Cage`.
- The drawing asks for a board of at least 1.57 mm and recommends 2.36 mm. The 1.6 mm board meets the minimum, not the recommendation.
- The 3.0 mm posts end 0.25 mm above the tub floor and need no trimming. Keep solder on them short.

## What this asks of the boards
- Daughterboard: 1.6 mm thick, ends 7.1 mm behind the cage front, 2.2 mm holes for M2 screws. The Rev 12 positions of P2, U2 and U12 clash with the cage posts; new part positions are in the script. The regulator and test header envelopes were made smaller or split to fit the screws.
- Mainboard: 2.2 mm holes for M2 screws, corners cut 1.5 mm, cut-outs for the lid posts, and a 6.1 x 0.96 mm tongue for the USB-C plug (needed by KiCad's Molex 105444 footprint, missing in the Rev 13 outline).
- Hole positions are `DB_SCREWS` and `MB_SCREWS` in the script. Keep copper away from the 4 mm screw heads or connect it to ground.
- Nothing on the daughterboard's underside below J2, and nothing on the mainboard's top above J2: both faces are supported there.
- Mainboard top parts at most 1.4 mm high. The 1.27 mm debug pin header J3 is probably too tall; choose a low one.

## Checked
- No overlaps between any two parts; both boards and both lids can be lowered in from above, in order.
- A 3 mm end mill reaches all pockets of all three parts from above and below; only drilled holes and countersinks need other tools.
- Slot walls compared with Framework's own `ExpansionCard.scad` at about 30,000 points: same shape except for one 0.3 mm fillet left out.

## Not confirmed
- USB-C plug tip position (no drawing read yet).
- 2 mm of room under the laptop slot (measured by Leia) and 0.4 to 0.8 mm left to the desk (Rev 12 estimate).
- The connector between the boards. J2/P2 in the model is only a placeholder shape.
- Temperatures and strength.

Slot geometry is based on Framework's ExpansionCard.scad, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
