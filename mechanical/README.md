# Enclosure for the SFP+ card (fifth draft: taller card, sheet metal lids, 27 December 2026)

**Not ready to machine.** The parts are placed on both boards, but nothing is wired yet and they can still move. 3D print the parts first and test the fit in the laptop.

![Overview](enclosure_overview.png)

| File | Content |
|---|---|
| `SFP_Card_Enclosure.FCStd` | FreeCAD model: tub, two lids, both boards with all parts, screws |
| `Tub`, `Card_lid`, `Outer_lid` (`.step`, `.stl`) | STEP for making them, STL for 3D printing |
| `Card_lid_flat.dxf`, `Outer_lid_flat.dxf` | Flat patterns of the sheet metal lids in mm, layer `CUT` and layer `BEND`, written by `build_enclosure.py` |
| `SFP_Card_print.3mf` | All three parts turned the right way up for a slicer, with a break-off block under the plug end, made by `make_print_file.py` |
| `Slot_test_print.3mf`, `Slot_test_1.stl`, `Slot_test_2.stl` | Two small pieces for trying the fit in the laptop, see below |
| `SFP_Card_Assembly.step` | Everything together, without the small resistors, capacitors, coils and diodes |
| `read_boards.py`, `board_parts.json` | Part positions from the two KiCad boards. Run the script with `/usr/bin/python3` after moving parts, then `build_enclosure.py` |
| `build_enclosure.py` | Builds all of the above; parameters at the top. **Overwrites the files here** |
| `render/` | Renderings of the card and the scripts for them: `export_parts.py` (in FreeCAD), then `render.sh` (KiCad and Blender). The lid screws and their hexagon sockets are drawn only for the pictures |
| `check_tool_reach.py` | Tests whether a 3 mm end mill reaches everything from above and below |
| `fit_check.txt` | Overlap, assembly and gap checks from the last build |

## Design
- 30 mm wide, 83.7 mm long without the plug. 18.95 mm high outside the laptop including 1 mm below the slot, 7.8 mm in the slot.
- One-piece aluminium tub (about 34 g), two sheet metal lids. Under the mainboard the floor is 2 mm thick and ends 0.3 mm below the tallest part there (flash U6, 1.75 mm); Leia asked to fill the deeper pocket. The card lid's front edge is trapped under the outer lid.
- Taller card chosen by Leia (27 December 2026), so that a 1.6 mm daughterboard, the DF40 connectors and no flex cable fit together.
- The daughterboard (z 5.35 to 6.95) sits above a 12 mm wide tongue of the mainboard (z 3.05 to 3.85), outside the laptop. J2 is on the mainboard's top, P2 on the daughterboard's underside, 1.5 mm apart. The long side of the connector runs along the card, between the two rows of cage posts.
- Both boards are screwed to the tub, and a raised strip of the tub carries the tongue.
- The bridge chip and FPGA cool into the tub through thermal pads. The FPGA gap is 0.30 mm at maximum package height and 0.38 mm nominal, for a 0.5 mm Thermal Grizzly Minus Pad Extreme 2. The product page gives no compression figures, so that squeeze is not confirmed. The bridge chip gap is 0.70 mm. Both are parameters (`FPGA_PAD`, `U1_PAD`), so a thicker pad only needs a lower heat block.

- Cooling: 14 drilled holes of 3 mm in each side wall (99 mm2 per side; the earlier slots had 62.5 mm2).

## Lids (1 mm sheet, Leia, 27 December 2026)
- Both are cut from 1 mm sheet. Aluminium is assumed; the weight in `fit_check.txt` uses it.
- **Outer lid:** one 90 degree bend, 1 mm inside radius, with 0.6 mm wide relief slots. The bent flap closes the wall above the laptop side and holds down the card lid's front tab.
- **Card lid:** flat, no bend. It rests on two steps at the front and on the two screw posts. Its old thick lip over the USB-C plug is too short to bend, so a gap of about 1 mm stays open above the plug, inside the laptop.
- Countersinks (90 degrees, 4.0 mm for M2 and 3.2 mm for M1.6, on the outside) are not in the DXF files, only the through holes. They leave 0.1 mm of straight hole in the M2 places, so use them on the real screws first.
- The flat pattern of the outer lid uses a K factor of 0.44. Ask the shop for theirs and change `BEND_K`.

## Screws (all metric)
| Where | Screw | Count | Tapped hole in the tub |
|---|---|---|---|
| Daughterboard | M2 x 4 pan head (ISO 7045) | 4 | M2, 4 mm deep, not through |
| Mainboard | M2 x 3 pan head (ISO 7045) | 3 | M2, through |
| Outer lid | M2 x 5 countersunk, 90 degrees | 4 | M2, 7 mm deep |
| Card lid | M1.6 x 4 countersunk, 90 degrees | 2 | M1.6, 3.7 mm deep |

Order: mainboard and its screws, then plug the daughterboard on from above and screw it down, then the card lid, then the outer lid. The daughterboard holes are blind, with room for screws up to 5 mm.

## CNC notes
- This is for the tub only.
- Inside corners have a 1.6 mm radius for a 3 mm end mill. Outside the laptop the pocket is 15 mm deep. The slot part next to it goes 16 mm below the top of the tub, so near the step the tool needs about 17 mm of reach and a slim holder.
- Drill 1.6 mm for M2 and 1.25 mm for M1.6 cut threads.
- The tub needs several setups: top, both long sides (Framework rails, latch pockets, cooling holes), the plug end (USB-C opening), and the underside step at the plug end.
- The rail grooves have a sloped floor of about 45 degrees: use a 90 degree V cutter.
- Thinnest walls: 2.0 mm floor in the slot (3.0 mm outside), 1.2 mm sides outside the laptop, about 0.7 mm behind the rail grooves (same as Framework's).

## SFP+ cage
Chosen by Leia: HCTL HC-SFP-01L (JLCPCB/LCSC C2897292) with connector HC-SFP-20P (C2897291), from the manufacturer's drawings. The hole pattern is the same as KiCad's `Connector_SFP_and_Cage`.
- The drawing asks for a board of at least 1.57 mm and recommends 2.36 mm. The 1.6 mm board meets the minimum, not the recommendation.
- The 3.0 mm posts end 1.4 mm below the board and need no trimming. The three rear ones end 0.1 mm above the mainboard tongue, less than their length tolerance (0.2 to 0.3 mm), so the tongue has a 1.9 mm clearance hole under each.

## What this asks of the boards
- **Connector:** J2 moves to the mainboard's top and P2 to the daughterboard's underside, centred at x 15, y -11.55, long side along y. Check pin 1 on both boards after the move.
- Daughterboard: 1.6 mm thick, outline from y -44.6 to -1.3, ends 7.1 mm behind the cage front, 2.2 mm holes for M2 screws. The Rev 12 positions of P2, U2 and U12 clash with the cage posts; new part positions are in the script. The regulator and test header envelopes were made smaller or split to fit the screws.
- Mainboard: tongue from x 9 to 21 out to y -19.4, with three 1.9 mm holes at x 10.2, 15.0 and 19.8, y -3.0 (keep copper away). No parts on the tongue's underside between x 11 and 19. 2.2 mm holes for M2 screws, corners cut 1.5 mm, cut-outs for the lid posts, and a 6.1 x 0.96 mm tongue for the USB-C plug (needed by KiCad's Molex 105444 footprint, missing in the Rev 13 outline).
- Hole positions are `DB_SCREWS` and `MB_SCREWS` in the script. Keep copper away from the 4 mm screw heads or connect it to ground.
- Daughterboard underside: parts above the tongue may be up to about 1.2 mm high. Elsewhere there are 3.35 mm down to the tub, except over the FPGA heat block.
- Mainboard top parts at most 1.6 mm high. The debug header J3 is not fitted for this reason.

## Electronic parts
All 305 fitted parts of both KiCad boards are in the model, in the groups `Parts_mainboard` and `Parts_daughterboard`. Test points are left out because they are flat.
- 294 parts use KiCad's own 3D models. These are generic package shapes, not the exact part ordered. The checks use the larger of the model's height and the height in `layout/board_tools.py`.
- Plain blocks: ASM2464PD, GW5AT-15, the oscillator, four ESD diodes, the DF40 pair (one block for both halves), the cage, its 20-pin connector and the USB-C plug.
- Parts marked DNP in KiCad are left out: J3 on the mainboard, R2, R3 and R4 on the daughterboard.
- **Debug header J3 on the mainboard is not fitted** (Leia, 27 December 2026; marked DNP in KiCad). Its pins would hit the card lid. Its holes stay usable with the lid off.
- Tightest other places: L4 and L5 on the daughterboard 0.30 mm above the mainboard tongue.

## Checked
- No overlaps between any two parts; both boards and both lids can be lowered in from above, in order.
- A 3 mm end mill reaches all pockets of the tub from above and below; only drilled holes need other tools.
- Slot walls compared with Framework's own `ExpansionCard.scad` at about 30,000 points: same shape except for one 0.3 mm fillet left out. That test had also hit a 0.05 mm thick leftover film on each latch pocket; Leia spotted it and it is removed. The lip that stays there is Framework's and holds the card in the laptop.

## First test print (Leia, 27 December 2026)
Printed in PLA from the 20.45 mm version, without supports. It goes in and the latch pockets fit. It wiggles left to right and up and down.
- The slicer drew the slot part exactly 30.0 mm wide, so any smaller size comes from the printer or from PLA shrinking. Too much plastic makes a part wider, not looser.
- The empty case had no USB-C plug, which also guides a real card.
- Leia measured: printed slot part 29.9 mm wide (model 30.0), a network expansion card 30.1 mm. So the PLA came out about 0.1 mm small, and a card 0.1 mm wider than the model is in use. **Leia decided to keep 30.0 mm.** From the lower edge of the USB-C opening to the bottom of the print Leia measured 4.15 mm (first given as 6.15, then corrected); the model has 4.20 mm. Plug height on a real card is not confirmed yet. Full height of the slot part: print 8.75 mm (that version had 8.80 mm, with 2 mm below the slot), network card 8.55 mm; the current version has 7.80 mm. Top face to the upper edge of the side groove: print 2.60 mm, model 2.55 mm, network card 2.45 mm.
- So the strip above the groove is not too thin and does not explain the up and down play. Likely causes, not proven: the narrow print (the groove's lower side slopes about 45 degrees, so 0.1 mm missing per side adds about 0.1 mm of play in height) and the missing USB-C plug. The height of the groove itself was not measured.
- **The model of the card is unchanged.** Its slot part has Framework's own dimensions. Do not make the aluminium part tighter only because a PLA print is loose.
- `Slot_test_print.3mf` finds the play: one hole in the handle means 0.15 mm wider with 0.10 mm lower rail grooves, two holes mean 0.30 mm and 0.20 mm. Measure the printed widths with calipers and compare with the first print.
- The bad overhang was the plug end, 4 mm long and 2.6 mm above the plate with nothing under it. The print file now has a block there with one free layer (0.2 mm layers) in between; break it off after printing.

## Not confirmed
- USB-C plug tip position (no drawing read yet).
- Room below the laptop slot: Leia measured 2 mm, the card now uses 1 mm.
- DF40 is modelled as a block (14.6 x 3.38 x 1.5 mm). No PCIe Gen3 rating was found for it.
- HC-SFP-20P's locating pegs are not modelled.
- Temperatures and strength.

Slot geometry is based on Framework's ExpansionCard.scad, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
