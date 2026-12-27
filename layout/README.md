# First placement of both boards (27 December 2026)

**Parts are placed, nothing is wired.** This shows that everything fits. It does not show that the boards can be wired. Positions will still move.

![Both boards](placement.png)

Open `../daughterboard/Rev13_Daughterboard.kicad_pcb` or `../rev13_2/Rev13_Mainboard.kicad_pcb` in KiCad 10, or read `placement.pdf` (four pages, with part names).

## What is where
- Board outlines, screw holes and height limits come from `../mechanical/README.md` (taller card). J2 and P2 sit exactly above each other, pin to pin.
- **Daughterboard top:** regulators, module current sensor and debug connector in the two strips beside the cage. Nothing lies under the cage, as its drawing demands.
- **Daughterboard underside:** FPGA over the heat block, its flash, the RP2040, oscillator and small parts. Only parts up to 1.2 mm high are above the mainboard's tongue.
- **Mainboard top:** capacitors behind the bridge chip, the 1.05 V regulator, PCIe coupling capacitors. Only J2 is on the tongue.
- **Mainboard underside:** bridge chip over its heat block, two regulators, the 5 V switch and the flash. The regulators are at the daughterboard end, away from the USB4 lines.

## Checked
- `check_placement.py` reads the saved boards back: all 324 parts are placed and every pad has the net from the pin tables. No parts overlap, no pad is outside its board, and no part is in a blocked or too low zone. Moving three parts on purpose was detected.
- KiCad's own rule check finds no short, no pad spacing error and no difference from the schematics. What it does report:
  - The connections that are not wired yet (about 990).
  - J1: its outer pads are 0.11 mm from the edge of the plug tongue. That comes from KiCad's Molex footprint. Compare with Molex's drawing.
  - Overlapping courtyards at the cage (KiCad draws it 17.35 mm wide, HCTL's drawing asks for 16.25 mm) and at the FPGA (small capacitors deliberately closer than 0.5 mm).
  - H5, the hole for a cage leg, touches J2's courtyard, not its body.

## Open points
1. **FPGA capacitors are far away.** They cannot go behind the chip, because the cage is there. The typical distance from a supply ball to the nearest capacitor is 3.2 mm (longest: see `check_placement.txt`); on the bridge chip it is 0.6 mm. The wiring needs solid supply layers close to the FPGA.
2. **Debug header J3 on the mainboard is not fitted** (Leia, 27 December 2026; marked DNP). It is too tall for the card lid; use its holes with the lid off.
3. Part heights are typical values for each package, not read from every data sheet.
4. The wiring rules in the project files (0.1 mm spacing, 0.12 mm tracks, 8 layers) are starting values. Compare them with JLCPCB's limits first.
5. Most daughterboard test points are on the underside, so they can only be reached with the board out of the tub. The boot button point, reset and ground are on top.
6. The enclosure model does not have the 12 small control-signal resistors (R30 to R41, about 0.3 mm high) yet. No other part moved. The debug connector J4 is now the upright type: 4.25 mm high, on the left strip.

## Files
| File | Purpose |
|---|---|
| `place_mainboard.py` | Writes the mainboard file. Parts already on the board stay where they are, new ones are added. **Tracks are lost**, so stop using it once wiring starts |
| `place_daughterboard.py` | Makes the daughterboard file from nothing. **It overwrites the board**, so stop using it once anyone moves parts in KiCad |
| `board_tools.py` | Shared placement code. Run everything with `/usr/bin/python3`, which has KiCad's module |
| `check_placement.py`, `distances.py`, `check_placement.txt` | Checks and their last result |
| `pictures.sh`, `render.sh` | Make `placement.pdf` and `placement.png` |
