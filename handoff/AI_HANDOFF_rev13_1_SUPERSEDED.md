# Framework 13 AMD 7040 SFP+ Expansion Card — AI Handoff
**Revision:** 13.1 provisional electrical design, 26 December 2026  
**Purpose:** Transfer this project to another AI engineering environment with filesystem, KiCad CLI, internet, and ideally electrical/signal-integrity simulation tools.

## READ FIRST — status and safety
**No fabrication-ready design exists.** Rev 12 is a mechanical placement study; Rev 13.1 contains an **incomplete KiCad schematic draft**, provisional pin/net mapping, and PDF electrical review. No completed power supply, complete USB4 plug routing, verified 273-ball footprint, electrical rules check (ERC), PCB routing, DRC, SI/PI simulation, or hardware validation. Do not order PCB manufacturing from these files. Do not mistake the conceptual diagrams for actual KiCad renders.

## User's confirmed decisions
- Laptop: **Framework Laptop 13 AMD 7040**; SFP+ expansion card with two boards.
- Architecture: laptop rear USB4 -> **ASMedia ASM2464PD** (specifically **PD, not PDX**) -> PCIe -> **Gowin GW5AT-15 MG132** FPGA daughterboard -> 10G SFP+.
- Bridge choice: ASM2464PD retained for availability/documentation. PDX is **excluded**.
- Main-board PCIe connector exposes **4 lanes** provisionally; initial GW5AT daughterboard uses **PCIe Gen3 x2**. FPGA PCIe x2 + 10GBASE-R coexistence is **assumed during Christmas work**, not verified.
- Proposed **60-pin flex/mezzanine interface**; actual cable, connector pair, mating orientation, controlled impedance and pin mirroring **not chosen**. Existing `PCIE_PORT.md` is a draft, not validated.
- Mechanical official Framework ExpansionCard.scad: enclosure **30 x 32 x 6.8 mm**, standard PCB **26 x 30 x 0.8 mm**, side wall 1.5 mm, PCB gap parameter 0.5 mm. User physically checked **2 mm downward underside extension** on their own laptop, giving provisional 8.8 mm height envelope. **30 mm is the maximum entire in-slot assembly width, not the bare PCB width**. Outside-slot daughterboard may be wider. Prior '35 mm maximum' is **only relevant outside the slot**.
- Aluminium bottom tub for cooling; ASM2464PD intended on underside toward tub, thermal interface remains to be engineered.
- **No hot-swapping** of daughterboard. **Physical debug connector required**, accessible with **top lid removed while PCB stays in bottom tub**; no access needed when fully closed.
- Compact but **not at all costs**: prioritize electrical reliability, assembly and mechanical clearances.
- User cannot install software on current PC, so **PDFs/pictures for review** are essential. Provide both editable KiCad source and a legible PDF after every major revision.
- User asked for independent subagents; **none actually ran**. A packaged Copilot skill exists as an instruction set, not a running background agent.

## What files are included
- `handoff/AI_HANDOFF.md`: this document, read first.
- `baseline_rev12/`: previous handoff PDF, placement/netlist, scripts and legends; `layout8.py` is **older RTL8127ATF generation** and must not be merged into Rev12 GW5AT positions.
- `rev13/placement/`: first **mechanical placeholder** KiCad PCB; rectangles are not footprints.
- `rev13/architecture/`: logical J2 60-pin map, net groups, design review.
- `rev13/schematic/`: `Rev13_Mainboard.kicad_sch`, pin audit CSV, README. This is **not validated by KiCad** and contains functional power blocks, incomplete U1 symbol (232 of 273 balls) and deliberate unconnected pins.
- `rev13/reviews/`: PDFs to review architecture and pin-to-pin draft.
- `rev13/scripts/`: Python generators. Scripts generated artifacts but did **not** run KiCad ERC/DRC.
- `visuals/`: generated concept illustrations and Rev12 layout image, **not CAD evidence**.
- `agent_instructions/`: previous feasibility skill, optional only.
- `handoff/MANIFEST_SHA256.csv`: SHA-256 checksums for archive payload.

## Current electrical status
**ASM2464PD:** publicly mirrored ASMedia Datasheet Rev 0.2 section 4 has ball grid; section 5 gives signal pin assignments; section 6 gives VCCH 3.3 V, VCCL 1.8 V, VDD 1.05 V nominal. 25 MHz crystal and SPI NOR are required; 100 MHz PCIe REFCLK output is available. The Rev13.1 generator manually transcribed **232 balls**, omitting NC balls. This is not a complete package symbol. A full **273-ball audit** against datasheet and an independent reference design is mandatory. Some GPIO/strapping signals may be firmware-dependent. The generated `.kicad_sch` has only basic parenthesis/quote checks, **no KiCad parse/export/ERC**.

**USB-C plug:** Molex 105444-series was considered, 0.8 mm PCB reference. Exact order code, Type-C orientation routing, AC coupling, ESD and CC/VBUS sensing are open. In the draft, U1 VBUS sense and J1 power are intentionally not assumed equivalent.

**Power:** 5 V USB-C sink assumed. 3.3 V, 1.8 V, 1.05 V bridge regulator **blocks only**, not selected real regulator ICs. Power sequencing, decoupling, current budget and load-switch behavior are not engineered. The 60-pin proposal has 7 x 5V contacts and 19 x GND; do **not** infer 2.1 A guaranteed current from simple contact multiplication. 3.3 V daughterboard auxiliary rail is proposed for management only.

**PCIe:** Bridge x4 signal balls and proposed J2 pin mapping are in the PDF/CSV; polarity, connector mirroring, insertion loss and PCIe reference-clock architecture remain open. Firmware operation with non-NVMe GW5AT PCIe endpoint has not been demonstrated. Tinygrad firmware repository reports experimental Gen3 x2 work, not a verification of this system.

**FPGA daughterboard:** Rev12 GW5AT-15 MG132, SFP+ 10GBASE-R; lane allocation, shared PLL/refclock compatibility, resource fit of PCIe endpoint + DMA + MAC + PCS, exact MG132 height and thermal constraints remain open. User explicitly authorized provisional design while vendors are away; do not turn this into a verified GO.

## Priority work for next AI
1. **Acquire real JLCPCB/EasyEDA symbol and footprint for ASM2464PD (JLCPCB C7509569)**, export to KiCad. The prior session confirmed its listing but could not download the EasyEDA library (API blocked). Check all 273 ball names/positions against Rev 0.2 and an independent reference. Do not claim it was already imported.
2. Open the supplied KiCad schematic in KiCad 9 or compatible version. Diagnose parser/symbol issues; replace provisional 232-ball embedded symbol with verified full symbol and footprint. Run **KiCad CLI schematic export and ERC**, save reports and a true KiCad PDF export.
3. Compare ASMedia reference schematic `ASM2464PD_TYPE_C_M2_W_TI_R03.pdf` and at least one open-source Altium board. Implement **real** power supplies, sequence/reset, decoupling, 25 MHz oscillator network, REXT, SPI flash part/straps, Type-C routing and ESD. Check firmware flash compatibility.
4. Select actual **60-pin connector and flex cable**, validate pin numbering/mirroring and return path. Update port netlist and run signal-integrity checks before routing. Consider simpler/shorter interconnect if x4 channel loss is too high.
5. Place components within official **26 x 30 mm main-board nominal envelope**, with 30 mm maximum outer slot width and user-measured 2 mm downward extension. Validate thermal stack and debug-header insertion with lid removed.
6. Produce legible **multi-sheet schematic PDF**, full KiCad project, ERC report, BOM with orderable part numbers and unresolved issue register. Only then route PCB and run DRC/SI/PI; mark manufacturing readiness separately.

## Acceptance criteria for a 'verified schematic'
- Exact 273-ball U1 symbol/footprint map cross-checked and documented; zero duplicate or missing package positions.
- Every power rail and high-speed connection has an orderable component/physical pin, net and supported electrical rationale; no placeholder power blocks.
- Exact USB-C and 60-pin connector footprint/order codes and orientation proven.
- KiCad opens file, exports PDF/netlist successfully, ERC passes with justified exceptions documented.
- Reviewer can read actual exported schematic sheets, not only a conceptual drawing or pin table.
- Hardware/firmware compatibility and signal-integrity claims still require bench/simulation evidence and must not be conflated with ERC success.

## Primary sources (download separately; external references not embedded)
- Framework official Expansion Card CAD: https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad
- ASMedia ASM2464PD datasheet Rev 0.2 (public mirror): https://egpu.io/wp-content/uploads/wpforo/attachments/160145/15128-ASM2464PDData-SheetR02-2.pdf
- JLCPCB ASM2464PD C7509569 (EasyEDA symbol and footprint listing): https://jlcpcb.com/partdetail/Asmedia-ASM2464PD/C7509569
- ASMedia technical documents mirrored: https://github.com/xiaowine/chip-docs/tree/main/Asmedia/ASM2464PD
- Openchips Altium reference design: https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2
- Canmi21 Altium board and firmware: https://github.com/canmi21/ASM2464PD
- Experimental KiCad reference (author says SI routing is not validated): https://github.com/a-little-wifi/ASM2464PD-test
- Tinygrad firmware reverse engineering: https://github.com/tinygrad/asm2464pd-firmware
- Molex 105444 drawing: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf?inline
- Gowin documentation index: https://www.gowinsemi.com/en/document/main/product/60/?type=version&order=DESC&page=2
- Gowin customized PHY guide: https://www.gowinsemi.com/upload/database_doc/2567/document/6a346449cf24a.pdf
- Gowin PCIe SGDMA guide: https://www.gowinsemi.com/upload/database_doc/3345/document/69810ed812355.pdf

## Suggested first prompt in new environment
> Read `handoff/AI_HANDOFF.md` and inventory the project. You are the PCB design lead. Do not treat the existing schematic as verified. Start by obtaining and auditing the JLCPCB/EasyEDA ASM2464PD 273-ball symbol/footprint, then compare it to ASMedia Rev 0.2 and the reference schematic. Replace the incomplete U1 symbol, implement a real power/USB4 circuit, run KiCad ERC and export a true schematic PDF. Preserve the Framework mechanical constraints and report all unresolved blockers. Do not fabricate or claim validation without logs.
