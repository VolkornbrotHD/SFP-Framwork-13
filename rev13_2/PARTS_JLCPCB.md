# JLCPCB parts check (27 December 2026)

**Rule (Leia): use only chips that JLCPCB carries.** Every chosen chip is in stock except the USB4 bridge, U1.

Sources: "page" means read on jlcpcb.com. "index" means the unofficial index [jlcsearch](https://jlcsearch.tscircuit.com), whose stock figures can be some days old. Check again before ordering.

## Needs a decision
| Ref | Part | JLCPCB | Status |
|---|---|---|---|
| U1 | ASM2464PD | [C7509569](https://jlcpcb.com/partdetail/Asmedia-ASM2464PD/C7509569) | **0 in stock** (page). Pre-order only, with a minimum of 441 shown and an unreliable price estimate. Standard assembly and X-ray required |
| | ASM2464PDX (alternative) | C9900153838 | **0 in stock** (page), consignment only. Also excluded by an earlier decision |

Not swapped. Options: buy the ASM2464PD elsewhere and consign it to JLCPCB for assembly, or ask JLCPCB for a small pre-order quantity. No stocked USB4-to-PCIe replacement was looked for.

## Mainboard, already chosen
| Ref | Part | JLCPCB | Stock |
|---|---|---|---|
| U2, U3 | TLV62569DBVR | C141836 | 515,957 (index) |
| U4 | TPS62823DLCR | C2693497 | **210, low** (index) |
| U5 | TPS2069CDBVR | C181752 | 2,987 (index); replacement suggested in `POWER_BUDGET.md` |
| U6 | W25X40CLSNIG | C113674 | 23,771 (index) |
| D1 to D4 | TPD1E01B04DPLR | C1972949 | 8,335 (index) |
| R14 | 39k 0.1 %, 0402, RT0402BRD0739KL | C852754 | about 12,500 (index) |
| R15 | 18k 0.1 %, 0402, RT0402BRD0718KL | C852579 | about 27,000 (index) |
| J1 | Molex 105444-0011 / -0001 | C561769 / C134082 | 4,136 / 890 (page). Check which variant matches the footprint |
| Y1 | 25 MHz, 16 pF, 3225, X322525MQB4SI | C70585 | 4,032 (index) |
| L1, L2 | 2.2 uH, 1008, FTC252012S2R2MBCA | C5832372 | 986,968 (index) |
| L3 | 1 uH, 1008, FTC252012S1R0MBCA | C5832370 | 96,534 (index) |
| J2 | DF40C-60DS-0.4V(51), receptacle | C597938 | 985 (index) |

The other resistors, the capacitors and J3 were not looked up one by one.

## Daughterboard, in the schematic
Every fitted part with its number is in `../daughterboard/BOM.csv`. The chips and connectors:

| Ref | Part | JLCPCB | Stock (index) |
|---|---|---|---|
| P2, mates with J2 | DF40C-60DP-0.4V(51), header | C424647 | 15,300 |
| U2, FPGA | GW5AT-LV15MG132C2/I1 (or C1/I0) | C49064873 (C54067362) | 311 (321) |
| U3, FPGA flash | W25Q128JVPIQ | C190862 | 19,658 |
| U12, control MCU | RP2040 | C2040 | 95,364 |
| U13, MCU flash | W25Q16JVUXIQ | C2843335 | 19,688 |
| U20 to U22, regulators | TLV62569DBVR | C141836 | 515,957 |
| U23, 0.92 V | TPS74801DRCR | C105263 | 74,149 |
| U24, 1.8 V | TLV75518PDBVR | C2877863 | 2,823 |
| U25, current monitor | INA219AIDCNR | C87469 | 5,529 |
| Y1, 12 MHz | X322512MSB4SI | C9002 | 426,373 |
| Y2, 156.25 MHz LVDS | SX3DF156.250B20F30DNN | C5179993 | 3,048 |
| J3, SFP+ connector | HC-SFP-20P | C2897291 | 15,801 |
| J4, debug | BM06B-SRSS-TB, upright | C160392 | 16,681 |
| MP1, SFP+ cage | HC-SFP-01L (chosen by Leia, 27 December 2026) | C2897292 | **no figure shown**; check the JLCPCB page before ordering |

Other candidates, not used in the draft: FUSB302BMPX (C132291, 42,327) as USB-PD fallback and TPS2553DBVR (C55266, 26,138) as adjustable 5 V switch for the mainboard.
