# Framework SFP+ Rev 13: Main-board first design (DRAFT)

**Status:** Functional architecture and KiCad mechanical placement study only. **No footprints, pads, copper routing, netlist, or verified electrical schematic. Do not fabricate.**

## User decisions
- No hot-swapping.
- Yes, a physical debug connector (JDBG), not just test pads.
- Size matters, but not at any cost. Prioritize electrical reliability and assembly access.
- ASM2464PD selected (not PDX). Main board 0.8 mm PCB, nominal 30 mm width, Framework 13 AMD 7040 rear USB4 slot.
- Two boards, provisional 60-pin interface, initial FPGA daughterboard PCIe Gen3 x2; main carrier exposes four lanes.

## Architecture / schematic sheet plan
1. J1 USB-C plug -> USB4/USB3 differential signals, CC, VBUS and GND -> U1 ASM2464PD. Add protection with verified parasitics; connector pad mapping from Molex 105444 drawing.
2. 5 V VBUS -> input protection / power monitor -> PS1 bridge power rails VCCH/VCCL/VDD (values and sequencing require pinout/reference schematic); U4 switch controls 5 V to J2, OFF until presence/power-good logic confirms attachment. No hot-swap support.
3. U1 PCIe TX/RX lanes 0..3 -> J2, with 100 MHz differential REFCLK, PERST#, CLKREQ#, WAKE#. Preserve proposed 60-pin mapping in PCIE_PORT.md but DO NOT route before validating connector orientation and 85-ohm differential channel.
4. U3 SPI NOR firmware, Y1 25 MHz crystal; JDBG physical connector for UART and ground, optionally SW/debug signals only if proven on PD pinout. Do not assume generic firmware supports all sideband pins.
5. Daughterboard 5 V and auxiliary 3.3 V limited by negotiated USB-C current and connector ratings. No 9 W promise before power budget and thermal analysis.

## Initial placement
Coordinates are in mm in the original Rev 12 board coordinate frame, offset by +100 in KiCad. The board shape is inherited from Rev12. Rectangles on Fab layers are **bounding-box placeholders**, not real component footprints. JDBG is a new proposed connector in the available side strip; its exact family and clearance are not yet selected. U13 USB2 hub omitted from this draft until management USB requirements are justified.

## Blocking checks before schematic and routing
- Acquire/compare ASM2464PD pinout, power tree, clock, SPI, and firmware from the openchips and canmi21 Altium designs; cross-check against original sources.
- Confirm PD firmware enumerates non-NVMe PCIe endpoint (GW5AT-15) and provides PCIe x2; bench test recommended.
- Choose physical JDBG pin count, connector height, UART voltage and mechanical access.
- Choose actual 60-pin flex interconnect (DF40 mating height alone does not define a flex cable) and validate pin mirroring, impedance and power-current capacity.
- Validate 0.8-mm USB-C plug mounting, keepouts, enclosure clearances, bridge thermal path, stack-up and BGA escape routing.

## Source projects
- https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2
- https://github.com/canmi21/ASM2464PD
- https://github.com/a-little-wifi/ASM2464PD-test
- https://github.com/tinygrad/asm2464pd-firmware
- https://jlcpcb.com/partdetail/Asmedia-ASM2464PD/C7509569
