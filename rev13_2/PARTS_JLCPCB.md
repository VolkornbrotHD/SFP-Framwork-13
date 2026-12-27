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

## Daughterboard, candidates
| Use | Part | JLCPCB | Stock (index) |
|---|---|---|---|
| P2, mates with J2 | DF40C-60DP-0.4V(51), header | C424647 | 15,300 |
| FPGA | GW5AT-LV15MG132C2/I1 or C1/I0 | C49064873 / C54067362 | 311 / 321 |
| Control MCU | RP2040 | C2040 | 95,364 |
| PD relay, fallback only | FUSB302BMPX (two) | C132291 | 42,327 |
| Adjustable 5 V switch | TPS2553DBVR | C55266 | 26,138 |
| Module current monitor | INA219AIDCNR | C87469 | 5,529 |
| FPGA configuration flash | W25Q128JVSIQ | C97521 | 69,934 |
| 156.25 MHz LVDS oscillator | SX3DF156.250B20F30DNN | C5179993 | 3,048 |
| SFP+ connector | TE 1888247-1 or Molex 74441-0010 | C305914 / C277674 | 7,555 / 8,060 |
| SFP+ cage | Molex 74754-0103 (rev 12 choice) not found; others are stocked, for example U77A11133001 | C5355132 | 760 |

Candidates were matched by function only. Their data sheets, footprints and 10G ratings still need checking.
