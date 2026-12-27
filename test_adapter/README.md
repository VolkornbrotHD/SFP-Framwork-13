# UT4G test adapter, rev A (27 December 2026)

**Draft. Not finished, not ordered, not tested.** It plugs into the PCIe slot of the ADT-Link UT4G and carries the same connector (J2) as the mainboard, so the FPGA daughterboard can be tested before the mainboard exists.

Open `UT4G_Test_Adapter.kicad_pro` in KiCad 10, or read `UT4G_Test_Adapter_schematic.pdf`.

## State
- Schematic: drawn. KiCad's electrical check shows 0 violations.
- Board: placed and wired by `board.py`. KiCad's rule check (`DRC.rpt`) shows no shorts, no spacing errors and no missing connections. What it still lists: three pairs of parts whose courtyards touch, one hole inside J2's courtyard (as on the mainboard), one unused via at PERST#, one parts-list flag on J1, and silkscreen print over pads, edges or other print.
- `production/` holds the JLCPCB files, made with Fabrication Toolkit 5.3.1. Part rotations in `positions.csv` have not been compared with JLCPCB's preview. Not uploaded anywhere.

## What it does
| Part | Purpose |
|---|---|
| J1 | PCIe x4 card edge, fits a normal x16 slot. Lanes 0 and 1 are wired, lanes 2 and 3 are not |
| J2 | DF40C-60DS-0.4V(51), same pin table as J2 on the mainboard |
| U1, L1 | 12 V from the slot to 5 V, 3 A type (TPS563201) |
| U2, L2 | 5 V to 3.3 V (TLV62569). The slot's 3.3 V only goes to a test point |
| Q1, JP1 | Supplies stay off until a daughterboard grounds J2 pin 42. JP1 forces them on for a voltage check |
| R10, U3 | Measure the daughterboard's whole current (INA219, address 0x41) |
| J3 | Debug header: serial port, I2C, INT#, PERST#, GPIO, power good |
| J4, U4 | USB-C, data only, to the RP2040. Needs R3 and R4 fitted on the daughterboard |

JTAG is not on J2, so it is not on this board. Use the daughterboard's test points or its RP2040.

## Checks done
- J2 agrees with the daughterboard's P2 on 59 of 60 pins. Pin 42 differs in name only: it is ground there and "daughterboard present" here.
- J2 agrees with the mainboard's J2 on 52 of 60 pins. The other 8 are lanes 2 and 3, left open here.
- The card edge agrees with the rev 12 pin plan.
- PCIe pairs: 0.18 mm wide, 0.15 mm apart, about 86 ohm by `impedance.py` for an assumed JLCPCB 3313 four-layer build. Compare with JLCPCB's own calculator.

## PCIe Gen3 and Gen4
`pcie_check.py` reads the saved board; its output is in `pcie_check.txt`.
- **Gen4 is not possible with this FPGA.** The GW5AT-15's PCIe block ends at Gen3 (DS981E, table 1-1), its transceiver at 10.3125 Gbps (Gen4 needs 16).
- Traces: about 85 ohm by calculation (target 85, +/-10 %), 0.00 mm skew by drawn length, 32 to 46 mm long. Ground lies beneath the pairs except at the contacts and right at the vias. RX0, RX1 and REFCLK change layer once; TX0 and TX1 stay on the front.
- Estimated trace loss: 0.7 to 1.3 dB at 4 GHz (Gen3) and 1.1 to 2.1 dB at 8 GHz (Gen4), assuming a loss tangent of 0.012 to 0.02. Vendor guides give a whole add-in card 6.5 dB (Gen3) and 8.0 dB (Gen4). Adapter, DF40 and daughterboard share that.
- DF40, 1.5 mm: a 20 Gbps (USB4 Gen2) claim was found, but no impedance, loss, crosstalk or S-parameters and no PCIe statement. Ask Hirose.
- Not covered: the connector, card contacts and vias as a field simulation, the daughterboard's own traces (not drawn yet), and the UT4G with its cable. Only a measured link proves it.

## Open points
1. Check part rotations in JLCPCB's preview, and tidy the silkscreen.
2. Measure on the UT4G: 12 V and 3.3 V at the slot. SMBus, WAKE# and CLKREQ# on its slot are unconfirmed. R2 and R3 (SMBus links) are therefore not fitted.
3. That contact 1 of the DF40 plug meets contact 1 of the receptacle rests on KiCad's footprints, not on Hirose's drawing.
4. The daughterboard sits 1.5 mm above this board. Its two screw holes need 1.5 mm spacers. The FPGA hangs free past the edge and may need a small heatsink.
5. Contact length, bevel and gold plating of the card edge: check with JLCPCB before ordering.
6. Part stock comes from the unofficial index jlcsearch on 27 December 2026. Check JLCPCB's pages before ordering.

## Rebuilding
- `./build.sh` rebuilds the schematic, rule check, netlist, parts list and PDF.
- `/usr/bin/python3 board.py` rebuilds the board. It takes several minutes.
- **Both overwrite their files**, so stop using them once anyone edits in KiCad.
