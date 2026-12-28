# SFP-Framwork-13

An expansion card for the Framework Laptop 13 (AMD 7040) with an SFP+ socket for 10G and 1G networking.

> **Status, 27 December 2026: Rev 13.2, not ready to order.** The schematics are drafts that nobody has reviewed. Both boards have their parts placed, but no wiring. There is no firmware, no simulation and no hardware yet. Only the test adapter is wired.

![Rendering of the closed card, SFP+ side](mechanical/render/assembled_front.jpg)

*Rendering of the planned card, not a photo. Nothing has been built yet except a plastic test print of the case.*

> **Mainly made by AI.** Most of this project (schematics, part placement, case, scripts, documents and these pictures) was done by Claude, an AI made by Anthropic. Leia sets the goals and makes the decisions. Nobody has reviewed the electronics yet, so expect mistakes.

## Criticism wanted
**Please tell me what is wrong and what I can improve.** Technical criticism is very welcome, and so are small remarks. Open an issue in this repository, and say which file or part you mean.

The points where a second opinion helps most:
- **10G on this FPGA:** the GW5AT-15 in the MG132 package is specified up to 10.3125 Gbit/s, exactly what 10G needs. Is that realistic, and can it run PCIe x2 at the same time?
- **USB4 side:** the wiring of the USB-C plug, and using the ASM2464PD with an FPGA instead of an SSD.
- **Power:** the budget of 5 V at 1.5 A, the regulators, the start-up current and the capacitors.
- **Board-to-board connector:** PCIe Gen3 through the Hirose DF40.
- **Case:** cooling, making the tub on a CNC mill, and the bent lids.

The known problems are listed in the reports of the [mainboard](rev13_2/REPORT.md), the [daughterboard](daughterboard/REPORT.md) and the [case](mechanical/README.md).

## Pictures
All of these are renderings of the 3D model. The boards have their parts, but no wiring yet.

| Laptop side with the USB-C plug | Open, without lids and SFP+ cage |
|---|---|
| ![Rendering of the closed card, laptop side](mechanical/render/assembled_back.jpg) | ![Rendering of the open card](mechanical/render/open.jpg) |

<img src="mechanical/render/exploded.jpg" alt="Rendering of the card taken apart" width="520">

From top to bottom: outer lid, thermal pad, SFP+ cage and card lid, daughterboard, mainboard, thermal pads, aluminium tub.

![Both boards with their parts, not wired](layout/placement.png)

## How it works
| Step | Part | Job |
|---|---|---|
| 1 | Laptop USB-C port | USB4 data and all the power, planned for 5 V at 1.5 A |
| 2 | ASM2464PD on the **mainboard** | Turns USB4 into PCIe |
| 3 | J2 and P2 (Hirose DF40, 60 pins) | Plug the two boards into each other, no cable |
| 4 | GW5AT-15 FPGA on the **daughterboard** | PCIe on one side, 10G or 1G Ethernet on the other |
| 5 | RP2040 on the daughterboard | Switches the supplies, talks to the module, loads the FPGA |
| 6 | SFP+ socket | Fibre, DAC, RJ45 or GPON modules from any vendor |

The card is 30 mm wide, 83.7 mm long without the plug, and 18.95 mm high outside the laptop. The case is an aluminium tub with two sheet metal lids.

## Where things stand
| Part | Done | Missing |
|---|---|---|
| Mainboard | Schematic draft, 136 parts placed | Review, wiring |
| Daughterboard | Schematic draft, 188 parts placed | Gowin test build, review, wiring |
| Test adapter | Wired, JLCPCB files made | Tidy the printed labels, check part rotations, order |
| Case | Modelled with all parts, first test print fits the slot but is a bit loose | Final part positions, heat check |
| Firmware and FPGA design | Nothing | Everything |

## What comes next
1. **Load the Gowin licence.** It has been applied for. Without it the FPGA design cannot be tested.
2. **Do a Gowin test build** with PCIe x2 and 10G together, before the daughterboard is wired. If it fails, the FPGA or the lanes have to change.
3. **Ask Gowin about 10G.** The data sheet's limit for this chip is 10.3125 Gbit/s, exactly what 10G needs, with no margin.
4. **Find the ASM2464PD.** JLCPCB had none in stock on 27 December 2026. Also check stock for the SFP+ cage, HC-SFP-01L.
5. **Review the schematics**, then wire both boards, check them with JLCPCB's tools and order them together.

The full list, with reasons, is in the [handoff](handoff/AI_HANDOFF.md).

## Where to read
| Topic | Document |
|---|---|
| **Everything a new helper needs** | [handoff/AI_HANDOFF.md](handoff/AI_HANDOFF.md) |
| Wishes, decisions and open questions | [NOTES.md](NOTES.md) |
| Mainboard | [report](rev13_2/REPORT.md), [schematic PDF](rev13_2/Rev13_Mainboard_schematic.pdf) |
| Daughterboard | [report](daughterboard/REPORT.md), [schematic PDF](daughterboard/Rev13_Daughterboard_schematic.pdf) |
| Placement of both boards | [report](layout/README.md), [PDF](layout/placement.pdf) |
| Test adapter for the UT4G | [report](test_adapter/README.md), [schematic PDF](test_adapter/UT4G_Test_Adapter_schematic.pdf) |
| Case, screws and test print | [report](mechanical/README.md) |
| FPGA design: what we can reuse from usbc-sfp | [report](fpga/README.md) |
| Test build: PCIe and 10G together in the FPGA | [report](fpga/pcie_10g_test/README.md) |
| Trial with an Intel 10G chip instead of the FPGA | [report](trial_intel/README.md), [picture](trial_intel/Intel_trial.pdf) |
| Power, and which modules work | [rev13_2/POWER_BUDGET.md](rev13_2/POWER_BUDGET.md) |
| Parts and stock at JLCPCB | [rev13_2/PARTS_JLCPCB.md](rev13_2/PARTS_JLCPCB.md) |

## Folders
| Folder | Content |
|---|---|
| `rev13_2/` | Mainboard: KiCad project, parts list, reports |
| `daughterboard/` | FPGA daughterboard: KiCad project, parts list, report |
| `test_adapter/` | PCIe slot adapter for testing the daughterboard with a UT4G |
| `layout/` | Placement scripts, checks and pictures for both boards |
| `mechanical/` | Case: FreeCAD model, STEP, STL, DXF and print files |
| `fpga/` | Notes, checks and a first test build for the FPGA; no working network card yet |
| `trial_intel/` | Fit and power study with an Intel 82599ES; not part of the design |
| `handoff/` | Handoff, its two older versions and a list of file checksums |
| `agent_instructions/` | FPGA feasibility instructions, partly outdated |
| `visuals/` | Concept art, not real board or case data |
| `rev13/`, `baseline_rev12/` | History |

## Opening the files
- **Boards:** open the `.kicad_pro` file in KiCad 10. In the `rev13_2/`, `daughterboard/` and `test_adapter/` projects the board file is already there.
- **Case:** open `mechanical/SFP_Card_Enclosure.FCStd` in FreeCAD 1.1. For 3D printing use `mechanical/SFP_Card_print.3mf`.
- **Scripts overwrite files.** Read "Rebuilding" in the [handoff](handoff/AI_HANDOFF.md) before running any of them.

## Credits
- The slot shape is based on Framework's `ExpansionCard.scad`, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
- The ASM2464PD footprint comes from [canmi21/ASM2464PD](https://github.com/canmi21/ASM2464PD).
