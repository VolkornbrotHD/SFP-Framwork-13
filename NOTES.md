# Project notes

Running notes: things to remember, and things put off until later. Newest facts win. Design details live in `handoff/AI_HANDOFF.md` and `rev13_2/`.

## Later
**At board layout: check the board with JLCPCB's tools** (Leia, 27 December 2026). Nothing to install yet.
- [Fabrication Toolkit](https://github.com/bennymeg/Fabrication-Toolkit): KiCad plugin that exports the board files, parts list and placement file for JLCPCB.
- [JLCPCB DFM check](https://dfm.jlcpcb.com): online check of the board files for manufacturing problems. Not tried yet.

## What Leia wants
- Only chips that JLCPCB carries. Status per part: `rev13_2/PARTS_JLCPCB.md`.
- One USB-C port only. No second power socket.
- No flex cable. The daughterboard plugs straight into the mainboard (27 December 2026): J2 is DF40C-60DS-0.4V(51), P2 is DF40C-60DP-0.4V(51). A daughterboard chip taller than about 1.35 mm on the underside would need the flex again.
- SFP+ modules from any vendor, including Flexoptix: fibre, DAC and RJ45 copper.
- The FS GPON stick, SKU 351565.
- 1G support in the FPGA, as well as 10G.
- SFP+ cage from JLCPCB: HCTL HC-SFP-01L, C2897292, with connector HC-SFP-20P, C2897291 (27 December 2026). It needs a board of at least 1.57 mm, so the daughterboard becomes thicker: 1.6 mm instead of 0.8 mm. This replaces the 0.8 mm plan.

## Open
- With a 1.6 mm daughterboard the FPGA no longer fits underneath in the current enclosure draft. The stack has to be worked out again. J2 and P2 will probably change to a lower connector pair (about 0.6 to 0.8 mm mated). Do not place them until one is found.
- May the ASM2464PD be bought from another seller? JLCPCB had none in stock on 27 December 2026.
- Gowin license: applied for, not loaded yet. Needed for the test build that shows whether the FPGA design fits, what it draws, and whether PCIe x2 and 10G work together on the lanes used in `daughterboard/`.
- Daughterboard schematic: first draft of 27 December 2026, waiting for Leia's review. Open points in `daughterboard/REPORT.md`.
- Confirm before layout: 10G on the FPGA package. See `rev13_2/REPORT.md`, item 12. (Items 10 and 11, bridge supply voltage and ESD parts, were fixed on 27 December 2026.)
