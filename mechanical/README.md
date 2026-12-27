# Enclosure for the SFP+ card (second draft, 27 December 2026)

**Not ready to machine.** The boards have no layout yet. 3D print the STL files first and test the fit in the laptop.

![Overview](enclosure_overview.png)

| File | Content |
|---|---|
| `SFP_Card_Enclosure.FCStd` | FreeCAD model: tub, two lids, both boards, screws, part envelopes |
| `Tub`, `Card_lid`, `Outer_lid` (`.step`, `.stl`) | STEP for CNC, STL for 3D printing |
| `SFP_Card_Assembly.step` | Everything together |
| `build_enclosure.py` | Builds all of the above; parameters at the top. **Overwrites the files here** |
| `check_tool_reach.py` | Tests whether a 3 mm end mill reaches everything from above and below |
| `fit_check.txt` | Overlap, assembly and gap checks from the last build |

## Design
- 30 mm wide, 82.2 mm long without the plug, 15.05 mm high outside the laptop, 8.8 mm in the slot (6.8 + 2 mm below).
- One-piece aluminium tub, two flat lids. The card lid's front edge is trapped under the outer lid.
- No flex cable (decided by Leia, 27 December 2026): the daughterboard plugs straight into the mainboard (DF40, 1.5 mm stack). A tongue of the daughterboard sits under J2.
- The flex was there so the earlier, taller chip fit on the bottom. The GW5AT-15 is at most 1.35 mm high and there is 1.75 mm under the daughterboard, so it fits with 0.4 mm for a thermal pad. A taller chip there would need the flex again.
- Both boards are screwed to the tub. The bridge chip and FPGA cool into it through thermal pads (0.7 mm and 0.4 mm gaps at maximum package height).

## Screws (all metric)
| Where | Screw | Count | Tapped hole in the tub |
|---|---|---|---|
| Daughterboard | M2 x 3 pan head (ISO 7045) | 4 | M2, through |
| Mainboard | M2 x 3 pan head (ISO 7045) | 3 | M2, through |
| Outer lid | M2 x 5 countersunk, 90 degrees | 4 | M2, 7 mm deep |
| Card lid | M1.6 x 4 countersunk, 90 degrees | 2 | M1.6, 3.7 mm deep |

Do not use screws longer than 3 mm on the daughterboard: a 4 mm screw sticks out of the bottom. Plug the boards together before tightening the mainboard screws.

## CNC notes
- Inside corners have a 1.6 mm radius for a 3 mm end mill. The deepest pocket is about 12.6 mm, so the tool needs at least 13 mm reach.
- Drill 1.6 mm for M2 and 1.25 mm for M1.6 cut threads.
- The tub needs several setups: top, both long sides (Framework rails, latch pockets, cooling slots), the plug end (USB-C opening), and the underside step at the plug end.
- The rail grooves have a sloped floor of about 45 degrees: use a 90 degree V cutter.
- Thinnest walls: 1.0 mm floor, 1.2 mm sides outside the laptop, about 0.7 mm behind the rail grooves (same as Framework's).

## SFP+ cage
Modelled on HCTL HC-SFP-01L (JLCPCB/LCSC C2897292) with connector HC-SFP-20P (C2897291), from the manufacturer's drawings. The hole pattern is the same as KiCad's `Connector_SFP_and_Cage`.
- **Board thickness conflict:** the drawing asks for a board of at least 1.57 mm (2.36 mm recommended). The daughterboard has to be 0.8 mm here, because a thicker one leaves no room for the FPGA. The cage is a solder type, so it can probably be soldered to 0.8 mm, but that is outside the manufacturer's recommendation.
- The posts are 3.0 mm long and must be trimmed to about 1 mm below the board after soldering. Untrimmed they would hit the tub floor.
- **Better candidate: Amphenol U77-A1112 (1.2 mm posts) or U77-A1114 (1.8 mm posts).** Same hole pattern and front opening, and it fits this enclosure (48.98 mm long, 15.0 mm wide). On a 0.8 mm board the posts end 0.4 or 1.0 mm below it, so no trimming. Its drawing (P-U77-A111X-XX0X, rev H) also shows a minimum board of 1.45 mm, one figure for all post lengths, so ask Amphenol about 0.8 mm. Not found at JLCPCB/LCSC yet: C5355132 there is the 3.2 mm version U77-A1113.

## What this asks of the boards
- Daughterboard: 0.8 mm thick, ends 7.1 mm behind the cage front, 2.2 mm holes for M2 screws. The Rev 12 positions of P2, U2 and U12 clash with the cage posts; new part positions are in the script. The regulator and test header envelopes were made smaller or split to fit the screws.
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
- Temperatures and strength.

Slot geometry is based on Framework's ExpansionCard.scad, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
