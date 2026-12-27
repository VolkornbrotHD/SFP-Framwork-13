# Trial: Intel 10G chip instead of the FPGA (27 December 2026)

**Result: it can fit, but only with a different layout, and it needs a 3 A port. Leaving out three cage legs does not make room.** This is a fit and power study. Nothing is wired, simulated or tested. The FPGA design is unchanged.

![Trial](Intel_trial.png)

Limits used: 30 mm in the slot, up to 35 mm wide outside the laptop (Leia, 27 December 2026; read as width, not height), one USB-C port.

## The chips
| | 82599ES | X710-BM2 |
|---|---|---|
| JLCPCB / LCSC | C25503364, 50 pieces, about $45 (27 December 2026, jlcsearch) | not found |
| Size | 25 x 25 mm, up to 2.755 mm high | 25 x 25 mm |
| PCIe | Gen2, needs x4 for 10G (x2 gives 8 Gbit/s) | Gen3 x4 |
| Power, one 10G port | 3.4 W typical, 4.2 W maximum (fibre); 3.6 / 4.5 W (DAC) | 2.8 W typical, 5.41 W maximum |
| Supplies | 3.3 V and 1.2 V, up to 3.6 A | 3.3 V and 0.92 V, up to 5.3 A |

Only the 82599ES meets the JLCPCB rule, so the trial uses it. Sources: Intel data sheets 331520-005 (pages 918 to 921, 943 to 944, 981 to 983, 987) and 332464 v4.1 (pages 1686 to 1690, 1712). LCSC lists the part as "JL82599ES S R1VN"; check with the seller that it is genuine and new.

## 1. In the FPGA's place: no
Every position on the cage board was tried in 1 mm and 0.1 mm steps, at 30 and at 35 mm width. With the three legs gone, **at least five more cage legs are in the way**, plus two screw blocks or the board connector. More width does not help, because the legs are under the chip, not beside it.

## 2. On a longer mainboard, under the cage board: yes, on paper
- The mainboard grows from the slot to under the whole cage. The chip sits on its underside, the cage board stays above it.
- **All cage legs can stay.** They should be trimmed to about 0.8 mm below the cage board, because untrimmed tips end only 0.1 mm above the mainboard.
- Chip, 1.2 V supply, memory chip, crystal, bypass capacitors and resistors all have room: 95 added parts, 0 collisions in the script's check. The mainboard's present parts did not move. TPS62827 (4 A) is in stock.
- Case check with the present tub widened to 35 mm: 0 mm3 overlap. The floor under the chip gets a pocket and is 1.0 mm thick there. The side ledges move down 2.3 mm to carry the mainboard. Height and length stay the same.
- It also fits at 30 mm, but then the milled pocket corners cut into the rear screw blocks. 35 mm removes that problem.

## 3. Power: needs 3 A
Current at 5.0 V, typical / maximum chip power, everything else at its maximum as in `../rev13_2/POWER_BUDGET.md`:

| | DAC | Class 1 fibre | Class 2 fibre | RJ45, 2.5 W |
|---|---|---|---|---|
| Present FPGA design | 1.10 A | 1.30 A | 1.40 A | 1.62 A |
| 82599ES | 1.52 / 1.72 A | 1.67 / 1.85 A | 1.78 / 1.96 A | 2.00 / 2.18 A |
| X710-BM2 | 1.34 / 1.93 A | 1.53 / 2.13 A | 1.64 / 2.24 A | 1.86 / 2.45 A |

At 1.5 A no module fits with the 82599ES. To fit a class 2 module, the chip would have to stay below 2.2 W. The laptop offers 3 A, but whether the ASM2464PD asks for it is still unknown.

## 4. Heat: open, and worse than with the FPGA
All of this power ends up as heat. Rough estimate: the outside of the case warms by 13 to 15 C per watt if no heat goes into the laptop. At 8 to 9 W that would be over 100 C above room temperature, far too hot. The FPGA design at about 7 W has the same unsolved problem. How much heat the laptop takes is not known. This needs a real thermal check for either design.

## 5. PCIe
The bridge has four lanes, and all four already reach J2. In this layout the chip is on the same board, so PCIe no longer crosses the connector; the 10G signal to the module does. Gen2 x4 gives 16 Gbit/s before packet overhead. Not checked: lane order and routing, and whether the bridge's firmware works with a network chip.

## What would be better and worse
- **Better:** no FPGA code, no Gowin licence, a finished Linux driver (ixgbe), and a chip made for SFP+.
- **Worse:** power, heat, about $45 for the chip, and a longer mainboard with a 576-ball chip on 0.8 mm board.
- **No 2.5G mode found in the data sheet.** It does 10G and 1G. The GPON stick would work only if it runs at 1G; its speed is still unknown.
- The driver refuses unknown module brands by default. It has an option to allow them.
- The chip needs its settings in a small memory chip. Where to get a suitable file is open.

## What would have to change
1. Mainboard: longer outline, the Intel chip with its parts, all four PCIe lanes, 1.2 V supply.
2. Cage board: FPGA and its parts removed; cage, module supply and connector stay.
3. Case: 35 mm outside, new floor pocket and lower ledges.
4. A confirmed 3 A from the laptop port.

## Test first
Put a ready-made network card with an 82599 chip (for example an Intel X520-DA1) into the UT4G. That shows whether the chip works behind this bridge family and accepts the modules and the GPON stick, before any board is drawn. The UT4G has its own power supply, so it does not answer the 3 A question.

## Files
| File | Content |
|---|---|
| `Intel_trial.pdf` | The picture above, sharp at any size |
| `Rev13_Intel_Trial.kicad_pro` / `.kicad_pcb` | Trial board for KiCad 10, no wiring |
| `Tub_trial_change.step` | Changed case, only for this check |
| `fit_on_daughterboard.py`, `make_trial_board.py`, `check_case.py`, `power.py`, `picture.py` | The checks, can be run again |

KiCad reports 489 unwired connections, as on the present mainboard, because the new parts have no connections yet.
