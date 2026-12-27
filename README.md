# SFP-Framwork-13

A Framework Laptop 13 (AMD 7040) expansion card with SFP+.

> **Status: Rev 13.2, not ready to fabricate.** Unreviewed schematic drafts. Parts are placed on both boards, but nothing is wired. No simulation, firmware test or hardware yet.

## Where to start

- [Handoff notes](handoff/AI_HANDOFF.md)
- [Status report and open items](rev13_2/REPORT.md)
- Mainboard: [schematic PDF](rev13_2/Rev13_Mainboard_schematic.pdf), [KiCad project](rev13_2/)
- FPGA daughterboard: [schematic PDF](daughterboard/Rev13_Daughterboard_schematic.pdf), [report](daughterboard/REPORT.md), [KiCad project](daughterboard/)
- First placement of both boards: [PDF](layout/placement.pdf), [report](layout/README.md)

## Folders

| Folder | Content |
|---|---|
| `rev13_2/` | Mainboard: current KiCad project, BOM, netlist, ERC report |
| `daughterboard/` | FPGA daughterboard: KiCad project, BOM, netlist, ERC report |
| `test_adapter/` | PCIe slot adapter to test the daughterboard with a UT4G. Wired, not ordered |
| `layout/` | Placement scripts, checks and pictures for both boards |
| `handoff/` | Handoff notes and file manifest |
| `visuals/` | Concept art, not CAD evidence |
| `agent_instructions/` | FPGA feasibility instructions (partly outdated) |
| `rev13/`, `baseline_rev12/` | History |
