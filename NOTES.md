# Project notes

Running notes: things to remember, and things put off until later. Newest facts win. Design details live in `handoff/AI_HANDOFF.md` and `rev13_2/`.

## Later
**At board layout: check the board with JLCPCB's tools** (Leia, 27 December 2026). The plugin is installed in Leia's KiCad. Nothing else needs installing.
- [Fabrication Toolkit](https://github.com/bennymeg/Fabrication-Toolkit): KiCad plugin that exports the board files, parts list and placement file for JLCPCB.
- [JLCPCB DFM check](https://dfm.jlcpcb.com): online check of the board files for manufacturing problems. Not tried yet.

## What Leia wants
- Only chips that JLCPCB carries. Status per part: `rev13_2/PARTS_JLCPCB.md`.
- One USB-C port only. No second power socket.
- No flex cable. The daughterboard plugs straight into the mainboard (27 December 2026): J2 is DF40C-60DS-0.4V(51), P2 is DF40C-60DP-0.4V(51). The daughterboard sits above the mainboard: J2 on the mainboard's top, P2 on the daughterboard's underside.
- SFP+ modules from any vendor, including Flexoptix: fibre, DAC and RJ45 copper.
- The FS GPON stick, SKU 351565.
- 1G support in the FPGA, as well as 10G.
- SFP+ cage from JLCPCB: HCTL HC-SFP-01L, C2897292, with connector HC-SFP-20P, C2897291 (27 December 2026). It needs a board of at least 1.57 mm, so the daughterboard becomes thicker: 1.6 mm instead of 0.8 mm. This replaces the 0.8 mm plan.
- A taller card, so the DF40 connectors can stay (27 December 2026). First 20.45 mm, now 18.95 mm after Leia's later changes to the bottom and the lids.
- Drilled 3 mm cooling holes in the side walls, and both lids from 1 mm sheet metal, cut and bent (27 December 2026).
- Debug header J3 on the mainboard stays off the board (27 December 2026).
- The part in the slot stays 30.0 mm wide, although an original network card measures 30.1 mm (27 December 2026).
- A test adapter from the UT4G's PCIe slot to J2, to test the daughterboard first. At least PCIe Gen3, better Gen4; the FPGA stops at Gen3.

## Open
- May the ASM2464PD be bought from another seller? JLCPCB had none in stock on 27 December 2026.
- Gowin license: applied for, not loaded yet. Needed for the test build that shows whether the FPGA design fits, what it draws, and whether PCIe x2 and 10G work together on the lanes used in `daughterboard/`.
- Daughterboard schematic: first draft of 27 December 2026, waiting for Leia's review. Open points in `daughterboard/REPORT.md`.
- Parts are placed on both boards (Leia asked for it on 27 December 2026), not wired. See `layout/README.md`.
- Test adapter: wired, not ordered, waiting for Leia's review. See `test_adapter/README.md`.
- Test print: goes into the slot, wiggles a little, design unchanged. The test piece with one hole is optional. See `mechanical/README.md`.
- Confirm before layout: 10G on the FPGA package. See `rev13_2/REPORT.md`, item 12. (Items 10 and 11, bridge supply voltage and ESD parts, were fixed on 27 December 2026.)
