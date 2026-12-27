# Rev 13 mainboard architecture v2 — 26 Dec 2026

**Status: engineering net planning only. NOT a connected or electrically verified schematic; NOT production-ready.**

## Decisions fixed
- ASM2464PD (not PDX), 0.8 mm main board, Rev12 outline and two-board architecture.
- No hot swap. Physical debug connector required. Reliability/assembly take priority over absolute minimum dimensions.
- J2 has 60 provisional positions and carries four PCIe lanes; GW5AT daughterboard uses only two.

## Progress completed
- Parsed the entire 60-pin proposal from PCIE_PORT.md into J2_provisional_pinmap.csv (60 distinct pins).
- Allocated major electrical net groups to planned schematic sheets in net_groups.csv.
- Preserved Rev13 placement draft separately; no fabricated pin assignments or footprint substitutions.

## Critical design review
1. **Blocker: controller pinout and reference circuitry.** ASMedia product marketing does not provide a trustworthy 273-ball schematic mapping. Use and cross-check the Altium projects below before connecting U1, selecting regulators, or creating BGA footprint.
2. **Blocker: connector family.** The proposed DF40-class 60-pin connector is a board-to-board/FPC family. Select a real flex cable mating scheme, stacking height and orientation; pin numbers may mirror across ends.
3. **Risk: power.** Seven 5 V contacts at a catalog nominal 0.3 A/contact gives 2.1 A connector contact arithmetic, NOT a guaranteed daughterboard budget. USB-C negotiated input and bridge consumption reduce usable power. Confirm current derating, heat, ground return and fault protection.
4. **Risk: signal integrity.** USB4 20 Gbit/s/lane and PCIe Gen4 16 GT/s require manufacturer-controlled stackup, loss budget, escape and via design. Do not route at arbitrary trace width or rely on a generic DF40 rating alone.
5. **Risk: firmware.** Generic non-NVMe PCIe endpoint support for ASM2464PD must be tested; firmware may not expose all I2C/UART/GPIO features.
6. **Physical debug:** Reserve JDBG, but choose connector and exact pin voltage after schematic source comparison. It must be accessible without colliding with enclosure.

## Source design starting points
- https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2 (Altium main and power schematic)
- https://github.com/canmi21/ASM2464PD (Altium board, BOM and firmware archive)
- https://github.com/a-little-wifi/ASM2464PD-test (experimental KiCad files, explicitly unverified routing)
- https://github.com/tinygrad/asm2464pd-firmware (firmware research)
- https://jlcpcb.com/partdetail/Asmedia-ASM2464PD/C7509569 (FCCSP-273 10x10, Standard PCBA, X-ray required; stock not guaranteed)

## Next acceptance gate
Import or extract the reference Altium schematic and compare the ASM2464PD pin-by-pin connections, power tree, clock, SPI, and PCIe lanes with at least one independent source. Only then issue a connected KiCad schematic and ERC report. This environment has no KiCad CLI, so no ERC/DRC has been run.
