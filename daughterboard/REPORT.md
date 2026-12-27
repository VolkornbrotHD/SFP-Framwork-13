# FPGA daughterboard Rev 13.2: status report (27 December 2026)

**First schematic draft. Not ready to fabricate.** The parts are placed (`Rev13_Daughterboard.kicad_pcb`, see `../layout/README.md`), but nothing is wired. No simulation or bench test exists. The FPGA choice of lanes and clocks has not been built in Gowin EDA yet, because the licence is still missing.

Open `Rev13_Daughterboard.kicad_pro` in KiCad 10, or read `Rev13_Daughterboard_schematic.pdf` (9 pages).

## What it does
The mainboard's USB4 to PCIe bridge connects through P2 to the FPGA (PCIe x2). The FPGA drives the SFP+ socket at 10G or 1G. An RP2040 controls power, the module and loading of the FPGA.

| Sheet | Content |
|---|---|
| connector | P2 to the mainboard, PCIe coupling capacitors, sidebands |
| fpga_serdes | Transceivers, 156.25 MHz oscillator |
| fpga_config | Boot straps, JTAG, 128 Mbit flash |
| fpga_io | General I/O, unused MIPI pins |
| fpga_power | Supply balls, filters, decoupling |
| power | Five regulators, module current measurement |
| mcu | RP2040, its flash and crystal, debug connector J4 |
| sfp | Socket, supply filters, pull-ups |

## Main choices
| Topic | Choice | Basis |
|---|---|---|
| FPGA | GW5AT-LV15MG132C2/I1 | Ball list taken from Gowin's own software; revisions A and B are identical |
| PCIe | Lanes 0 and 1, clock input 0, 100 MHz from the bridge | Gowin's PCIe IP starts at lane 0 |
| SFP+ | Lane 3, clock input 1, 156.25 MHz oscillator Y2 | Gowin's 10G IP accepts any lane and this clock. Lane 2 is unused |
| Core 0.93 V | U21, TLV62569 | Allowed 0.87 to 1.03 V |
| Transceivers 0.92 V | U20 makes 1.2 V, U23 (TPS74801, linear) makes 0.92 V | Same idea as Gowin's development kit. Slightly above the kit's 0.9 V to cover the loss in the filters |
| Transceivers 1.8 V | U24, TLV75518 from 3.3 V | |
| Module 3.32 V | U22, TLV62569, up to 2 A, own on/off control | Shunt R26 and U25 measure the module's current |
| SFP+ cage | HCTL HC-SFP-01L (JLCPCB C2897292), connector HC-SFP-20P (C2897291) | Chosen by Leia. In the parts list as MP1 and J3 |
| FPGA start | Loads from U3; the RP2040 can also load it over JTAG | |
| Order of supplies | 3.3 V first, then the RP2040 switches on core and transceivers | Gowin recommends VCCX before the core |

Different from the Rev 12 plan:
- No separate load switches (U11, U22 there): the regulators have on/off inputs.
- No console switch U14: SFP pins 2 and 7 go to the RP2040, which can act as a serial port for GPON sticks.
- No ID memory U15: the RP2040 can hold that data.

## Checks done (KiCad 10.0.9)
- Electrical rules check with all severities on: 0 violations.
- KiCad's netlist matches the generator's pin table on all 676 pins. No net has only one pin.
- P2 follows the mainboard's J2 pin table on all 60 pins. PCIe lanes 2 and 3 are left open.
- All 188 parts have footprints whose pads match the symbol pins.
- Every fitted part has a JLCPCB number, in `BOM.csv`.
- J3's footprint (KiCad's `Connector_SFP_and_Cage`) agrees with both HCTL drawings: all 20 pads, 2 peg holes and 20 cage holes, in position and size.

These checks prove that the drawing agrees with itself, not that the circuit works.

## Open points, most serious first
1. **PCIe x2 and 10G at the same time is unproven.** It rests on Gowin's IP files. One 10G guide (IPUG1024E) names only the larger GW5AT-60 for this mode, while the data sheet DS981E and the IP file list include this chip. Needs a test build in Gowin EDA.
2. **Both boards change places in height.** Leia chose a 1.6 mm daughterboard and a taller card, now 18.95 mm (27 December 2026). The daughterboard now sits above the mainboard, outside the laptop. J2 goes on the mainboard's top and P2 on the daughterboard's underside. Parts and pin numbers stay the same: all 60 pads still meet pin to pin, checked with KiCad's two footprints. The enclosure is modelled for this (`../mechanical/README.md`). Room for chips under the daughterboard: 1.2 mm above the mainboard's tongue, about 3.3 mm elsewhere. All parts are placed within these limits; nothing is wired yet.
3. **Decoupling is my own choice** (100 nF per supply ball plus 10 uF per rail). Gowin's guides give no values for this package.
4. **The control signals are wired on the mainboard since 27 December 2026**, except USB 2.0; see item 3 in `../rev13_2/REPORT.md`. Nothing changed here. R2 (WAKE# to the FPGA) stays unfitted. Whether the bridge's stock firmware uses these lines is not known.
5. **Start-up time.** The FPGA must be loaded before the computer looks for PCIe devices. Whether the bridge waits long enough is not known.
6. **3.3 V from the mainboard:** estimated 250 mA here, on two contacts rated 0.3 A each, through one 0201 resistor (R22) on the mainboard. Use a bigger resistor there.
7. **FPGA pins powered before the core.** 3.3 V reaches the FPGA while its core is off. Check with Gowin that this may last.
8. **Ripple.** Gowin allows 3 % on the core. The TLV62569 saves power at light load, which raises ripple. Not calculated.
9. **RP2040 firmware does not exist.** It must switch on the supplies, handle the module and measure current. The current monitor needs an I2C port made from the RP2040's programmable I/O, because both built-in ports are used.
10. **Space is tight, but all parts fit** (first placement, 27 December 2026). The capacitors cannot sit behind the FPGA because the cage is there: typically 3.2 mm from a supply ball to its nearest capacitor. Whether the board can be wired is not known yet. The regulators in SOT-23 are up to 1.45 mm high: they fit under the board, but not above the mainboard's tongue.
11. The enclosure model has the new part positions since 27 December 2026. J4 is now the upright BM06B-SRSS-TB (C160392), 4.25 mm high, because the flat type is too deep for the strip beside the cage.
12. The 1 uH module filters are smaller than the 4.7 uH I remember from the SFP+ specification, chosen for low voltage loss. Check supply noise.
13. Y2: pin numbers and pad sizes come from the data sheet, but I assumed the usual counter-clockwise pin order. Compare the footprint with the drawing before layout.
14. **Cage:** the stock index shows no stock figure for C2897292, so check JLCPCB's page before ordering. Its drawing also forbids parts and traces on the top side under the cage (42.3 x 16.25 mm), apart from the connector.
15. **FPGA pin K3 (CLKHOLD_N) is open.** Gowin's guide UG720E suggests 4.7 kOhm to 3.3 V, and the similar project usbc-sfp fits it. Not changed yet, see `../fpga/README.md`.

## Rebuilding
`./build.sh` runs `gen.py`, exports everything and runs `check.py`. **It overwrites the sheets**, so stop using it once anyone edits them in KiCad.
