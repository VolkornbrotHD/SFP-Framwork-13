# SFP+ expansion card for the Framework Laptop 13: handoff
**27 December 2026, Rev 13.2. Read this first. Not ready to order.**

This replaces [the first Rev 13.2 handoff](AI_HANDOFF_rev13_2_first_SUPERSEDED.md). Leia owns the project and decides. "Leia" next to a point means that Leia said so.

## 1. State
| Part | State | Read |
|---|---|---|
| Mainboard (`rev13_2/`) | Schematic draft, 136 parts placed, not wired. KiCad's electrical check: 0 errors, 79 warnings about newer symbol libraries | `rev13_2/REPORT.md` |
| Daughterboard (`daughterboard/`) | Schematic draft, 188 parts placed, not wired. Electrical check: 0 violations | `daughterboard/REPORT.md` |
| Test adapter (`test_adapter/`) | Wired. No shorts, spacing errors or missing connections. JLCPCB files in `production/`. Not ordered | `test_adapter/README.md` |
| Case (`mechanical/`) | Modelled with the parts of both boards, no collisions. First print fits the slot | `mechanical/README.md` |
| Firmware, FPGA design | Not started | |

Leia has not reviewed the schematics, the placement or the test adapter yet. There is no signal, supply or heat simulation, and nothing has been measured except the size of the test print.

**The chain:** laptop USB4 port, ASM2464PD bridge, PCIe Gen3 x2 through J2 and P2, GW5AT-15 FPGA, SFP+ socket. An RP2040 on the daughterboard controls the supplies and the module.

## 2. Decisions, do not change without asking Leia
**Electronics**
- Framework Laptop 13 AMD 7040. Two boards. Bridge ASM2464PD, **not** the PDX version. FPGA Gowin GW5AT-15 in the MG132 package.
- **Only chips that JLCPCB carries.** Flag a missing part, do not swap it silently.
- **One USB-C port only**, no second power socket. Assume that the bridge cannot get 3 A, so plan for 5 V at 1.5 A.
- Modules from any vendor, with no vendor lock: fibre, DAC, RJ45 copper, Flexoptix, and Leia's FS GPON stick (SKU 351565).
- The FPGA must do **1G as well as 10G**. 2.5G is needed for some copper links and possibly for the GPON stick.
- **No flex cable.** J2 (DF40C-60DS-0.4V(51)) on the mainboard's top mates with P2 (DF40C-60DP-0.4V(51)) on the daughterboard's underside, 1.5 mm apart, with the same pin numbers on both.
- **Debug header J3 on the mainboard is not fitted.** It is too tall for the lid. Its holes stay usable with the lid off.
- The daughterboard is never plugged or unplugged with power on. Debug contacts must be reachable with the lid off and the board still in the tub.

**Mechanics**
- SFP+ cage HCTL HC-SFP-01L (C2897292) with connector HC-SFP-20P (C2897291). The cage needs a board of at least 1.57 mm, so the daughterboard is 1.6 mm. The mainboard is 0.8 mm.
- Taller card, with the daughterboard above the mainboard and outside the laptop. The first version was 20.45 mm high. After Leia's later changes it is **18.95 mm**.
- Aluminium tub that also cools the chips, with 3 mm holes in the side walls. Both lids are 1 mm sheet metal, cut and bent. All screws are metric.
- **The part in the slot stays 30.0 mm wide.**

**Way of working**
- Compact, but reliability, assembly and clearances come first.
- Always give a legible PDF together with the editable KiCad files.
- Open `.kicad_pro` files in Leia's own KiCad, and do not touch or close Leia's other projects.
- Check boards only with the Fabrication Toolkit plugin and [dfm.jlcpcb.com](https://dfm.jlcpcb.com). No other tools need installing.

## 3. Next steps, in order
1. **Gowin licence: done** (28 December 2026, on Leia's laptop only). Before that: Load it in Gowin's License Manager with "Use Local License File".
2. **Gowin test build, before the daughterboard is wired.** PCIe x2 on lanes 0 and 1, together with 10G on lane 3. It must show that both work at the same time, that the clocks are possible, that everything fits, and what the FPGA draws. The 1.5 W in the power budget is only an allowance. A "no" changes the lanes or the FPGA.
   Leia wants [usbc-sfp](https://github.com/nicko170/usbc-sfp) as the basis (27 December 2026). It has the 10G part and an RP2040 program for the same FPGA, but no PCIe. Read `fpga/README.md` first.
   **Done in software on 28 December 2026:** both build together and fit (`fpga/pcie_10g_test/README.md`). Gowin's combined settings look wrong and were repaired. Open: proof on a real chip, power, a smaller DMA.
3. **Ask Gowin** (send only with Leia's OK):
   - Is 10GBASE-R allowed on GW5AT-15 MG132? The data sheet's limit of 10.3125 Gbit/s is exactly the needed rate, with no margin, and covers on-board links only.
   - Does it hold for a DAC cable?
   - May 3.3 V be present while the core is still off?
4. **Check stock at JLCPCB:** the ASM2464PD (C7509569) had 0 in stock. The unofficial index showed no figure for the cage. TPS62823 was low, with 210.
5. **Review the schematics** (section 5 lists the weak points).
6. **Test adapter:** tidy the printed labels, compare the part rotations with JLCPCB's preview, check the contact edge, then order it if Leia agrees. It allows the daughterboard to be tested before the mainboard exists.
7. **Wire the daughterboard, then the mainboard.** First fix the layer build-up, and replace the starting rules in the project files with JLCPCB's real limits. Then run KiCad's rule check and JLCPCB's online check.
8. **Update the case** with the final part positions (the 12 newest resistors, R30 to R41, are not in the model yet), check the heat, then have it made.
9. **Firmware:** bridge flash contents, RP2040 program, FPGA design, Linux driver.

Leia wants both boards checked and ordered together.

## 4. Proven and not proven
**Checked against the files**
- Every pad on both boards has the net from its pin table. J2 and P2 meet pin to pin on all 60 contacts. The test adapter's connector agrees with the daughterboard on 59 pins. Pin 42 differs in name only.
- No parts overlap, none is outside its board or in a blocked zone.
- The case closes without collisions, and a 3 mm end mill reaches all pockets of the tub.

**Only calculated or read, not proven**
- **PCIe stops at Gen3.** The GW5AT-15 cannot do Gen4, although Leia would have liked it.
- PCIe Gen3 over the test adapter: about 85 ohm and 0.7 to 1.3 dB of trace loss by calculation. Connector, vias and the UT4G's cable are not simulated.
- DF40 at 1.5 mm: a claim of 20 Gbit/s was found, but no loss data and no word about PCIe.
- Power at 1.5 A: about 7.0 W with a class 2 module, which leaves 2 to 7 %. A 1.8 W RJ45 module just fits. The GPON stick and stronger RJ45 modules need 3 A or an FPGA that draws less.

**Unknown**
- Whether the bridge works with an FPGA instead of an SSD. This is a basic assumption of the whole card.
- What ASMedia's stock firmware does with the control signals, and what its serial output says about the power contract.
- Whether the FPGA is loaded before the laptop looks for PCIe devices.
- Whether a DAC works. Gowin's data sheet limits rates above 8 Gbit/s to on-board links.

## 5. Weak points for the review
1. **J1, the USB-C plug:** TX, RX and SBU are crossed compared with ASMedia's reference, because that uses a socket. This is an interpretation and needs an independent check. The plug variant and KiCad's footprint also need comparing with Molex's drawing.
2. **Start-up current:** the capacitance on 5 V is far above USB's usual 10 uF, and nothing limits the inrush.
3. **5 V switch U5 (TPS2069C):** its limit of 1.6 to 2.7 A does not protect the port, and its fault pin is open. The TPS2553 is a candidate.
4. **Regulators:** the 0.6 V feedback reference was confirmed. Resistor values, coils, capacitors and start-up order were not checked against TI's data sheets, except that the 1.9 V rail was recalculated.
5. **Bridge core voltage:** 1.05 V in the data sheet, but the reference schematic calls the net VDD095.
6. **Bridge footprint:** from a third party. ASMedia recommends oblong pads on the outer rows.
7. **ESD protection** exists only on the two USB4 transmit pairs.
8. **FPGA capacitors** sit typically 3.2 mm from the supply balls, because the cage blocks the back. The values are a choice, not Gowin's figures.
9. **R22** on the mainboard feeds about 250 mA through a 0201 resistor. Use a bigger one.
10. **Oscillator Y2:** its pin order was assumed to be counter-clockwise. Compare it with the drawing.

The complete lists are in the two `REPORT.md` files.

## 6. Test print
- The PLA print of the older, 20.45 mm high version goes in, and the latch pockets fit. It wiggles a little. **The design stays unchanged.**
- Widths: print 29.9 mm, model 30.0 mm, an original network card 30.1 mm. Likely causes of the play are the narrow print and the missing USB-C plug. This is not proven.
- Optional: print the test piece with one hole from `mechanical/Slot_test_print.3mf`. It is 0.15 mm wider and has 0.10 mm lower grooves.
- Do not make the aluminium part tighter only because a PLA print is loose.
- Still to confirm: the position of the USB-C plug's tip.

## 7. On Leia's laptop, not in the repo
Manjaro Linux. `~` is the home folder.

| What | Where |
|---|---|
| This repo | `~/Cloude/SFP-Framwork-13` |
| Gowin EDA V1.9.12.04 | `~/Gowin_V1.9.12.04`. Start it with `start-gowin.sh` or "Gowin EDA" in the menu, not with `gw_ide`. The USB rule for the programmer is not installed and needs `sudo` |
| KiCad 10.0.9 | System package, with the Fabrication Toolkit plugin |
| FreeCAD 1.1.4 | Its Mesh module does not load, so the scripts export STL another way |
| OrcaSlicer | Start `/usr/bin/orca-slicer`. For the Sidewinder X1 choose "0.20mm Standard" and "Generic PLA template" |
| OrcaSlicer profile files | `~/.config/OrcaSlicer/user/default/`, folders `machine/base`, `process/base` and `filament/base`. Backups: `~/.config/OrcaSlicer-profile-backup-2026-12-27*` |
| Sliced files | `~/Downloads/SFP_Card_print_X1_PLA_1h48m.gcode` is the **older** 20.45 mm case. Slice the new `SFP_Card_print.3mf` again. `~/Downloads/Flow_test_X1_PLA.gcode` measures the plastic flow |
| Gowin and TI documents | `~/Downloads`: DS981E, UG983E, UG984E, IPUG1024E, IPUG1178E, DBUG1277, tpd1e01b04 |

- **Printer:** it puts out too much plastic, cause not found. The flow of 0.95 in the profile is a guess until the flow test is measured. Other people use the printer too, so ask Leia before heating, moving or starting anything.
- **GitHub:** the clone uses a key that can write to this repo only. It cannot open pull requests.

## 8. Research notes, not in the repo
They are in the project's shared folder, under `datasheets/`:

| File | Content |
|---|---|
| `research.md` | Parts, stock, power, mechanical sizes |
| `fpga_schematic.md` | Gowin voltages and pins, oscillator, ESD diode |
| `asm2464pd_pins.md` | Bridge pins, straps and serial port |
| `ut4g/facts.md`, `ut4g/pcie_si.md` | UT4G, DF40, PCIe limits, JLCPCB build-up |
| `mechanical/` | HCTL drawings, Framework card files |

**Do not copy ASMedia documents or their contents into this repo.** The notes about the ASM2464PD come from third-party copies of papers that ASMedia marks as confidential. Because the source is unofficial, treat those facts as unconfirmed.

**Do not link to those copies either** (Leia, 27 December 2026). Name the document and its revision, and say that an unofficial copy exists online. Documents used: ASM2464PD data sheets Rev 0.2 and 0.4, reference schematic TYPE_C_M2_W_TI_R03, application guide, VBUS peak current note.

Public places used so far:
- `github.com/canmi21/ASM2464PD` (0a7fafd): symbol and footprint
- `github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2` (1397578) and `github.com/a-little-wifi/ASM2464PD-test` (35a5ef7): downloaded, not compared
- `github.com/FrameworkComputer/ExpansionCards`: card shape

## 9. Rebuilding
**Most scripts overwrite their files. Stop using a script once someone has edited its files by hand.** Scripts that use KiCad's Python module need `/usr/bin/python3`.

| Command | Writes |
|---|---|
| `daughterboard/build.sh` | All daughterboard sheets, netlist, parts list, PDF, checks |
| `layout/place_mainboard.py` | Mainboard board file. Placed parts keep their position, **tracks are lost** |
| `layout/place_daughterboard.py` | Daughterboard board file, from nothing |
| `layout/check_placement.py`, `layout/distances.py` | Nothing, they print results. Safe |
| `layout/pictures.sh` | `placement.pdf` and `placement.png` |
| `test_adapter/build.sh`, `test_adapter/board.py` | Test adapter schematic, and its wired board. Leia may have this project open in KiCad, so ask first |
| `mechanical/read_boards.py`, then `build_enclosure.py` | Part positions, then the whole case |

- **`rev13_2/gen.py` cannot run on this laptop.** It needs files from the machine where it was written. Edit the mainboard sheets directly and keep `gen.py` in step by hand. After an edit, export the netlist, parts list, PDF and ERC report again with `kicad-cli`.
- `MANIFEST_SHA256.csv` lists checksums of all files in the repo except itself and `.gitignore`. Update it before a commit.

## 10. Suggested first prompt
> Read README.md, NOTES.md and handoff/AI_HANDOFF.md, then the REPORT.md of the board you work on. Treat both schematics as unreviewed drafts. Ask Leia whether the Gowin licence is loaded. If it is, do the test build with PCIe x2 and 10G. If not, review J1 and the regulators against primary documents. Say what you checked and what you did not.
