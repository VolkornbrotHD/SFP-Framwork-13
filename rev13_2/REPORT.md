# Mainboard Rev 13.2: status report (27 December 2026)

**Not ready to fabricate.** This is a schematic draft that passes KiCad's electrical rules check. The parts are placed (`Rev13_Mainboard.kicad_pcb`, see `../layout/README.md`), but nothing is wired. No simulation or bench test exists.

## What was checked (KiCad 9.0.3)
- ERC with `--severity-all`: 0 violations (`ERC.rpt`). The Rev 13.1 file had 81. Rails driven through inductors or connectors carry PWR_FLAG symbols, and most IC signal pins are typed passive, so ERC is a weak test.
- Exported netlist matches the generator's intended pin/net table (`PIN_NETS.csv`): 0 mismatches, no single-pin nets.
- U1 has all 273 balls. The Rev 13.1 draft's 232 balls agree with the canmi21 Altium library (ignoring pin number suffixes); the other 41 are NC.
- After the changes of items 10 and 11, ERC was rerun with KiCad 10.0.9: 0 errors and 79 `lib_symbol_mismatch` warnings (80 before the J1 fix below). They come from newer symbol libraries. `ERC.rpt` is this run. The new netlist matches `PIN_NETS.csv` on every pin.
- `gen.py` was updated by hand to match, but cannot be run here: it needs input files from the machine it was written on.
- Every assigned footprint has pads for its symbol pins. J2 has one since 27 December 2026 (see item 3).

- **Fixed 27 December 2026:** the shield pin of J1 was called S1 in the symbol but SH in the footprint, so the plug's shield had no ground connection. The symbol now uses SH. All parts were compared again (136 with the control signals of item 3): every pad has its pin.

## Design choices
Support circuits follow ASMedia reference schematic ASM2464PD_TYPE_C_M2_W_TI_R03 (decoupling, strapping, AC coupling, 220k bleeds, REXT, crystal capacitor, flash pull-ups, VBUS sense divider). Departures:
- Regulators are my substitutes: TLV62569 (3V3, 1V9) and TPS62823 (1V05). Feedback values assume a 0.6 V reference; **check against TI datasheets**, along with inductors and capacitors.
- Core rail set to 1.05 V per datasheet Rev 0.2. The reference sheet labels it VDD095; confirm which applies to your silicon and firmware.
- Sequencing: 3V3 starts first and enables 1V9 and 1V05. Not simulated or measured.
- Daughterboard 5 V goes through a TPS2069C switch (1.5 A class), enabled by HDDPC.
- **J1 is a plug, the reference uses a receptacle, so TX/RX and SBU are crossed** relative to the reference. CC1 to A5, CC2 open. This is my reading of Type-C cable wiring and needs independent review. The Rev 13.1 SBU assignment was the other way round.

## Open items, most serious first
1. **Power budget.** Estimated in [POWER_BUDGET.md](POWER_BUDGET.md): about 7.0 W (1.40 A at 5 V) with a class 2 module, against the port's default 1.5 A. A 1.8 W RJ45 module just fits; GPON and stronger RJ45 modules need 3 A or a lower FPGA draw. One port only, no second socket. Still open: the FPGA figure is an allowance, passive DAC is outside Gowin's stated transceiver use, the port's current limit can only be read from the bridge's serial log, if at all, and the TPS2069C limit is too high to protect the port.
2. **Inrush.** Capacitance on 5 V is far above the usual USB 10 uF limit and there is no input inrush limiter. See ASMedia's VBUS current peak note.
3. **J2 plugs straight into the daughterboard; the flex cable is gone** (Leia, 27 December 2026). J2 is a Hirose DF40C-60DS-0.4V(51) receptacle on the mainboard's **top**. Its partner P2 is a DF40C-60DP-0.4V(51) header on the daughterboard's **underside** (changed later the same day: Leia chose a taller card, so the daughterboard sits above the mainboard). KiCad's footprint gives a 1.5 mm stack, which the enclosure uses.
   - **Pin numbers match 1 to 1**, with no mirroring, so P2 uses the same pin table as J2. Checked on all 60 pads of KiCad's two footprints, with either board on top.
   - 5 V: seven contacts at 0.3 A give 2.1 A. The daughterboard needs at most about 1.2 A (3.5 W module). Whether 0.3 A holds with all contacts loaded is not checked.
   - **Control signals connected (27 December 2026)** through R30 to R41, without changing any pin number:

     | J2 pin | Signal | Bridge pin | Part |
     |---|---|---|---|
     | 28, 30 | I2C clock, data | I2C_CLK_P (E1), I2C_DATA_P (F1) | R30, R31, 0 ohm. Pull-ups are on the daughterboard |
     | 32 | INT#, from the daughterboard | GPIO14 (A20) | R32, 1k |
     | 38 | Serial, bridge to RP2040 | UART_TX (B21) | R33, 10k |
     | 36 | Serial, RP2040 to bridge | UART_RX (A21) | R34, 1k |
     | 37 | WAKE# | GPIO22 (A13) | R35, 1k, and R36, 10k to 3.3 V |
     | 42 | Daughterboard present, low = plugged in | GPIO19 (A10) | R37, 1k, and R38, 100k to 3.3 V |
     | 44 | Daughterboard power good | GPIO20 (A11) | R39, 1k |
     | 46, 48 | Two spare lines to the FPGA | GPIO21 (A12), GPIO23 (A14) | R40, R41, 1k |

   - R33 is large on purpose. UART_TX is read at power-up and must be high (R28, 4.7k). With 10k in series, an unpowered daughterboard cannot pull it below about 2.4 V (calculated; the bridge needs 2.0 V).
   - USB 2.0 (pins 41 and 43) stays open: the bridge's USB 2.0 pins go to the laptop. The RP2040's USB is reached through the test adapter.
   - **The wires alone do nothing yet.** Whether ASMedia's stock firmware uses I2C or these GPIO pins is not known, so WAKE#, presence, INT# and power good probably need changed firmware. Pin facts come from third-party copies of ASMedia documents.
   - Still open: no PCIe Gen3 rating found for DF40, and the pinout's signal quality is not simulated.
4. **U1 footprint** comes from a third-party library (10 x 10 mm, 0.46 mm pitch, 0.2 mm round pads). The datasheet recommends 7 x 13 mil oblong pads on outer rows. Review before layout.
5. **ESD** only on the two transmit pairs, as populated in the reference. None on receive, CC, SBU or D+/D-.
6. **Size: all parts fit** (first placement, 27 December 2026), including the SOIC-8 flash. The debug header J3 is **not fitted** (Leia, 27 December 2026; marked DNP): it is too tall for the card lid. Its holes stay on the board for debugging with the lid off.
7. Passives and inductors have no orderable part numbers; capacitor DC bias and voltage ratings unchecked.
8. Flash needs ASM2464PD firmware. Operation with an FPGA endpoint instead of NVMe is untested.
9. FPGA daughterboard: first schematic draft is in `../daughterboard/` (27 December 2026), with its own open points in `REPORT.md` there. GW5AT lane, clock and resource questions still need a Gowin EDA build.

### From ASM2464PD datasheet Rev 0.4 (added 27 December 2026)
The schematic was drawn from Rev 0.2. Rev 0.4 of 5 May 2023, sections 5 and 6.2, changes two things. Both are now in the schematic.

> Source: ASMedia, ASM2464PD data sheet Rev 0.4, marked confidential. The facts below were read from an unofficial copy. It exists online, but is deliberately not linked here (Leia, 27 December 2026).

10. **Bridge VCCL rail: fixed 27 December 2026.** Rev 0.4 asks for 1.85 / 1.90 / 1.95 V (min / typ / max); the design gave 1.80 V. R14 is now 39k and R15 18k, both 0.1 % (0402, JLCPCB C852754 and C852579), which gives 1.90 V. With the TLV62569's 2 % feedback tolerance that is about 1.86 to 1.94 V. The rail is now called +1V9. Not measured; ripple and load steps are not included.
11. **ESD parts: fixed 27 December 2026.** Rev 0.4 says not to use a multi-line ESD package on the USB4 pairs. The four-channel D1 is replaced by four single TPD1E01B04DPLR (D1 to D4, JLCPCB C1972949), one per transmit line: 0.18 pF typical, 0.20 pF maximum, 3.6 V working voltage. The footprint is drawn from TI's land pattern. Rev 0.4's capacitance limit for these lines is not checked.
12. **10G on the GW5AT-15 MG132 needs confirming with Gowin.** Datasheet DS981-1.1.3E allows up to 10.3125 Gbit/s for wire-bond packages in both speed grades (table 3-47), and MG132 is wire-bond with four transceivers. That is exactly the 10GBASE-R rate, with no margin, and for on-board links only. An older Chinese DS981 (1.0.7, table 3-41, reported by the research thread) limits wire-bond parts to 8 Gbit/s. The June 2026 version is newer and names the higher rate, so 10G looks allowed, but ask Gowin before layout.
