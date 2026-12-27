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

## Open
- SFP+ cage: not decided. Leia will find out later how to get it (27 December 2026; read as the Amphenol cage). Both cages fit the enclosure draft, and both are drawn for a thicker board than ours.
  - HCTL, C2897292: on JLCPCB, but its legs need trimming.
  - Amphenol U77-A1114: no trimming, but only found at DigiKey and Mouser.
- May the ASM2464PD be bought from another seller? JLCPCB had none in stock on 27 December 2026.
- Gowin license: applied for, not loaded yet. Needed for the test build that shows whether the FPGA design fits, what it draws, and whether PCIe x2 and 10G work together on the lanes used in `daughterboard/`.
- Daughterboard schematic: first draft of 27 December 2026, waiting for Leia's review. Open points in `daughterboard/REPORT.md`.
- Confirm before layout: 10G on the FPGA package. See `rev13_2/REPORT.md`, item 12. (Items 10 and 11, bridge supply voltage and ESD parts, were fixed on 27 December 2026.)
