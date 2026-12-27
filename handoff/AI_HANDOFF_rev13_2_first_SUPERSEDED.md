> **Replaced on 27 December 2026 by [AI_HANDOFF.md](AI_HANDOFF.md).** Kept as history. Its section "Rebuilding" still explains what `rev13_2/gen.py` needs.

# Framework 13 AMD 7040 SFP+ Expansion Card: AI handoff
**Revision 13.2, 27 December 2026. Read this first. Not ready to fabricate.**

## State in one paragraph
The mainboard now has a multi-sheet KiCad schematic (`rev13_2/`) that passes KiCad 9.0.3 ERC with `--severity-all` (0 violations). The daughterboard has a schematic draft too (`daughterboard/`). Parts are placed on both boards (`layout/README.md`), nothing is wired. No SI/PI simulation, firmware test or hardware exists. Details and ranked open items: `rev13_2/REPORT.md`.

## User's confirmed decisions (carried over, do not change without asking)
- Framework Laptop 13 AMD 7040; two-board SFP+ expansion card.
- Laptop rear USB4 -> ASM2464PD (PD only, PDX excluded) -> PCIe -> Gowin GW5AT-15 MG132 daughterboard -> 10G SFP+.
- J2 exposes 4 PCIe lanes provisionally; first daughterboard uses Gen3 x2. Coexistence with 10GBASE-R is assumed, not verified.
- **No flex cable** (Leia, 27 December 2026). The daughterboard plugs straight into the mainboard: J2 DF40C-60DS-0.4V(51) on the mainboard's top, P2 DF40C-60DP-0.4V(51) on the daughterboard's underside, 1.5 mm stack, card about 20.5 mm tall, same pin numbers on both. Enclosure: `mechanical/README.md`.
- Enclosure 30 x 32 x 6.8 mm, PCB 26 x 30 x 0.8 mm, wall 1.5 mm, gap parameter 0.5 mm. User measured room for a 2 mm downward extension (8.8 mm envelope). 30 mm is the maximum width of the whole in-slot assembly; 35 mm applies only outside the slot.
- Aluminium bottom tub for cooling; bridge on underside facing it.
- SFP+ modules: fibre and DAC from different vendors, no vendor lock (27 December 2026); also Leia's FS GPON sticks (SKU 351565, GPON-SFP-ONT-MAC-I), which need 3 A or an FPGA below about 1.15 W, and a 2.5G or 1G FPGA mode (`rev13_2/POWER_BUDGET.md`, section 5a), RJ45 10GBASE-T copper modules (section 5b) and Flexoptix modules.
- **The FPGA must support 1G as well as 10G**; 2.5G is needed for some copper links and possibly the GPON sticks (section 5c).
- **Use only chips that JLCPCB carries** (27 December 2026). Status per part: `rev13_2/PARTS_JLCPCB.md`. The ASM2464PD itself is out of stock there.
- **One USB-C port only.** A second power socket was rejected (27 December 2026).
- Plan as if the bridge cannot request 3 A from the laptop (27 December 2026).
- No hot-swapping the daughterboard. Physical debug connector reachable with top lid removed and PCB still in the tub.
- Compact, but reliability, assembly and clearances come first.
- User cannot install software on their PC: always give a legible PDF plus editable KiCad source.
- No independent subagents have run.

## Done in 13.2
- U1 symbol with all 273 balls. 13.1's 232 balls agree with the canmi21 Altium library; the other 41 are NC.
- Real regulators (TLV62569 x2, TPS62823), 5 V switch (TPS2069C), support circuits from ASMedia reference R03.
- J1 (plug) wired crossed relative to the reference receptacle, including SBU. CC1 on A5, CC2 open. **Needs independent review.**
- 136 components; all have footprints with matching pads.

## Next work, in order
0. **Before layout: REPORT.md open item 12.** 10G on the MG132 package needs confirming. Items 10 and 11 (bridge supply now 1.9 V, single-line ESD parts) were fixed on 27 December 2026.
1. **Whole-card power budget: estimated, see `rev13_2/POWER_BUDGET.md`.** Fits a 1.5 A port for SFP+ class 1 and 2; a 1.8 W RJ45 module just fits; GPON and stronger RJ45 need 3 A or a lower FPGA draw (section 1b). Follow up its section 6: real FPGA power, DAC signal quality, reading the PD contract on the first mainboard, and a better 5 V switch.
2. Inrush limiting on 5 V. `ASM2464PD_VBUS_Current_Peak_Improvement_0828.pdf` (read 27 December 2026) covers running peaks, not plug-in inrush: ASMedia cut an SSD's 5 V peak from 3.36 A to 2.57 A by adding about 900 uF on the 3.3 V load rail. That much capacitance makes inrush control more important.
3. Review J1 wiring against the USB Type-C spec and `ASM2464PD_Type_C_PCB_guideline_R100.pdf` (not read yet).
4. Check regulator feedback values, inductors, capacitors and sequencing against TI datasheets (**not consulted**; values come from design memory and KiCad library pinouts).
5. Confirm core voltage: datasheet says 1.05 V (1.0 to 1.1); reference sheet net is named VDD095.
6. Review U1 footprint (third-party; datasheet asks for 7 x 13 mil oblong pads on outer rows, page 20, including the AA1 note).
7. J2: check the DF40 pair for PCIe Gen3 and its return path. The control signals are connected (27 December 2026, `rev13_2/REPORT.md` item 3); find out what the stock firmware does with them.
8. ESD on CC, SBU, D+/D- and receive pairs; assign orderable part numbers.
9. First placement is done for both boards (`layout/`, 27 December 2026). J3 is not fitted (Leia). Next: thermal stack, layer build-up and JLCPCB limits. Then route, DRC, SI/PI.
10. Daughterboard: schematic draft in `daughterboard/` (27 December 2026), see its `REPORT.md`. Cage chosen: HCTL C2897292, which needs a 1.6 mm board. Next: Gowin EDA build for lanes and clocks, placement. GW5AT gates are in `agent_instructions/`, which predates the PD-only decision.

## Acceptance criteria not yet met
Orderable part for every component; J1 and J2 part numbers and orientation proven; reviewed footprints; power rationale for every rail. ERC success is not evidence of hardware or firmware compatibility or signal integrity.

## Files
- `rev13_2/`: current KiCad project, `Rev13_Mainboard_schematic.pdf`, `ERC.rpt`, netlist, `BOM.csv`, `PIN_NETS.csv`, `REPORT.md`, `POWER_BUDGET.md`, `PARTS_JLCPCB.md`, generator `gen.py` + `parse.py`.
- `daughterboard/`: FPGA daughterboard KiCad project, `Rev13_Daughterboard_schematic.pdf`, `BOM.csv`, `PIN_NETS.csv`, `REPORT.md`, generator `gen.py`, `build.sh`, `check.py`.
- `layout/`: placement scripts, checks, `placement.pdf`. The board files are in the two project folders.
- `rev13/`, `baseline_rev12/`, `visuals/`, `agent_instructions/`: history from the previous package. `rev13/schematic/` is superseded. Visuals are concept art, not CAD evidence.
- `handoff/`: this file, the superseded 13.1 handoff, `MANIFEST_SHA256.csv`.

## Rebuilding
`gen.py` writes the schematic sheets. **It overwrites them**, so stop using it once anyone edits in KiCad.
- It expects `/w/gen.py`, `/w/parse.py`, output folder `/w/out`, the old pin audit at `/w/p/rev13/schematic/PIN_AUDIT.csv` (it reads J2 nets from it), KiCad libraries in `/usr/share/kicad`.
- It also needs the canmi21 `ASM2464PD.SchLib` and `.PcbLib`, converted to `/w/ref/cm.kicad_sym` and `/w/ref/cm.pretty` with `kicad-cli sym upgrade --force` and `fp upgrade --force`.
- Copy `/usr/share/kicad/template/*-lib-table` to `~/.config/kicad/9.0/`, then: `kicad-cli sch erc --severity-all`, `sch export netlist`, `sch export pdf`.
- Sandbox without KiCad: Ubuntu 24.04 only has KiCad 7 (no CLI ERC). `debootstrap questing` into a chroot (components main,universe) and apt-install `kicad kicad-symbols kicad-footprints`.

## Sources (not bundled; ASMedia documents are marked confidential)
- ASMedia: datasheet R0_2, reference schematic TYPE_C_M2_W_TI_R03, guidelines (unofficial copy exists online, deliberately not linked)
- github.com/canmi21/ASM2464PD (0a7fafd): Altium symbol and footprint used
- github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2 (1397578) and github.com/a-little-wifi/ASM2464PD-test (35a5ef7): downloaded, **not compared**
- The JLCPCB C7509569 library was never obtained.
- Framework CAD: github.com/FrameworkComputer/ExpansionCards

## Suggested first prompt
> Read handoff/AI_HANDOFF.md and rev13_2/REPORT.md. Treat the schematic as an unreviewed draft. Start with the whole-card power budget and tell me if the architecture still works. Then review the J1 plug wiring and the regulator circuits against primary documents. Report what you verified and what you did not.
