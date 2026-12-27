# Rev 13.1 - ASM2464PD mainboard schematic draft

**Status: PARTIALLY PIN-AUDITED, NOT ELECTRICALLY VERIFIED, NOT FOR FABRICATION.**

## Included
- KiCad `.kicad_sch` source with embedded schematic symbols for ASM2464PD, proposed 60-pin connector, Molex 105444 USB-C plug, SPI NOR, crystal, debug connector, resistor, load switch and regulator BLOCKS.
- `PIN_AUDIT.csv` for every explicitly represented ball/pin and assigned net.
- Companion PDF review, drawn from the same structured pin/net model.

## Verified against ASMedia Rev 0.2 Section 5 (manual transcription)
- Bridge functional pins: PCIe x4 TX/RX, REFCLK, USB4 transceivers, CC, USB2, SPI, 25MHz crystal, REXT, UART, I2C, reset and GPIO.
- Voltage domains from Rev 0.2: VCCH 3.3V (3.0-3.6), VCCL 1.8V (1.7-1.9), VDD 1.05V (1.0-1.1).
- REXT 12.1k +/-1% per Rev 0.2. Note resistor implementation remains placeholder.

## NOT verified / important missing details
- The symbol does NOT contain all 273 balls: NC balls and some physical package positions are omitted. It must NOT be used to generate a PCB netlist/footprint until the full package mapping is reconciled.
- Actual reference-design regulator topologies, sequencing, feedback networks, decoupling, reset, ESD, Type-C superspeed crossovers, crystal load network and flash WP/HOLD wiring are missing.
- Power regulator and load-switch symbols are functional BLOCKS, not real orderable parts.
- Physical 60-pin flex connector is not selected, and the 60-pin logical map is unverified for mirrored mating geometry and SI.
- J1 superspeed pins deliberately left unconnected pending Type-C pin mapping verification. U1 VBUS sense and J1 VBUS power are not automatically shorted.
- Firmware compatibility with a non-NVMe PCIe endpoint remains untested.
- No KiCad ERC, no DRC, no signal-integrity simulations and no bench test have been run.

## Next gate
Obtain the original ASMedia reference schematic (e.g. `ASM2464PD_TYPE_C_M2_W_TI_R03.pdf`) and exact J2 mating pair. Cross-check every U1 ball and implement regulator, clock, ESD, reset and USB-C orientation networks. Run KiCad ERC before claiming electrical verification.

## Sources
- ASMedia ASM2464PD datasheet Rev 0.2 (unofficial copy exists online, deliberately not linked)
- ASMedia reference documents for the ASM2464PD (unofficial copy exists online, deliberately not linked)
- https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2
- https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf?inline
