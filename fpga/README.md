# FPGA design: what we can take from usbc-sfp (27 December 2026)

**Result: a good basis for the 10G side and the RP2040 program. It does not cover the PCIe side, which we still have to build.** Leia asked to use [nicko170/usbc-sfp](https://github.com/nicko170/usbc-sfp) as the basis. This page covers its version of 17 December 2026 (commit 7a65b18). Nothing was copied into this repository and no hardware was changed.

> **Update, 28 December 2026:** PCIe Gen3 x2 and 10G now build together in Gowin's software. The estimates under "Will it fit?" were too high, because this chip has the PCIe controller and the 10G line coding in hardware. See [pcie_10g_test](pcie_10g_test/README.md).

## What it is
A USB-C to SFP+ adapter with **the same FPGA as ours**, Gowin GW5AT-15 in the MG132 package, only another speed grade (theirs C1/I0, ours C2/I1). It also has an RP2040. An older version used a Lattice ECP5 with a separate 10G chip; its author gave that up because it could not be built.

**It has never run on real hardware.** Its status page says no board was built, and a newer note says boards are being made. It passes simulations and Gowin's build with timing met. It reaches about 3.2 Gbit/s by its own estimate, because USB is the limit.

## Licence
| Part | Licence | For us |
|---|---|---|
| FPGA code, RP2040 program, scripts | MIT | Free to use and change. Keep the copyright and licence text |
| Board design, case | CERN-OHL-S 2.0 | If we copy parts of it, our board has to be published under the same licence. Reading it and checking facts is fine |
| LiteEth, LitePCIe, LiteX (used by it or useful for us) | BSD 2-Clause | Free to use, keep the notice |

This repository has no licence of its own yet. Choose one before copying code in.

## What we can reuse
| Part | Use for us | Work needed |
|---|---|---|
| 10G transceiver settings (`fpga/gowin_serdes/`) | Yes, best find | Move from lane 2 to lane 3, 156.25 instead of 125 MHz. **Gowin's converter accepts this** (below) |
| 10G line coding, from LiteEth | Yes | Lane 3; LiteEth itself names only the larger GW5AST-138 |
| 1G mode (1000BASE-X), as a second FPGA file chosen by the RP2040 | Yes, the approach we planned | Same as above |
| 10G frame engines (`ip/eth10g.py`) | Partly | Sending is tied to USB packets. Receiving and the checksum blocks are more general |
| Test images (blink, test pattern) and build scripts | Yes | Pins and lanes |
| RP2040: module detection, power limit, temperature and power readings, laser control, JTAG | Yes, a large part of what we lack | Other pins; add our current measurement, GPON exceptions and the 3 A question |
| RP2040: writing the FPGA's flash | Partly | Theirs shares the flash wires. Ours reaches the flash only through the FPGA |
| USB core, USB network function, USB-C direction logic | No | We use PCIe |
| Linux driver | No | Theirs needs none, because USB network adapters are standard. **Ours needs a driver for a PCIe network card** |

No 2.5G mode was found, so the GPON stick question stays open.

## The PCIe side
- usbc-sfp contains no PCIe. Its author looked at our exact idea (ASM2464 bridge, then this FPGA) and rejected it: bridge not in stock, confidential documents, closed firmware, USB4 only.
- LitePCIe is the open library to look at. Its Gowin part supports Gen2 with 1 or 4 lanes and was made for the larger chip. **We need Gen3 with 2 lanes**, because Gen2 x2 carries only 8 Gbit/s. Gowin's software has a Gen3 x2 setting for our chip, but its PCIe block is closed.
- LitePCIe's driver moves data; it is not a network driver.
- LiteEth's board file refuses 10G and PCIe together on the larger chip, because one group of four lanes needs one combined setting. Gowin's Gen3 x2 file and our 10G setting share 61 registers, and 31 of them end with different values. They cannot simply be loaded one after the other. **This stays the biggest open question.**

## Will it fit? (rough)
| | Logic | Memory blocks |
|---|---|---|
| Chip | 15,120 | 35 |
| LiteEth 10G part, measured by usbc-sfp on this chip | about 4,050 | about 12 |
| LitePCIe 128-bit core with one data channel, measured on a Xilinx chip | 4,300 to 4,500, more on Gowin's smaller logic cells | 14 to 35 larger blocks, up to twice as many here |

Logic may fit. **Memory looks tight**, and Gowin's own PCIe wrapper is not included. Only a build shows it.

## Checked here
- **Pins:** all 132 balls exist in both lists. Supplies, transceivers, configuration pins and JTAG on our board agree with theirs in function. Both lists come from Gowin data, so this is a check of our work, not of Gowin's.
- **Lane and clock** (`check_lane_plan.py`, uses Gowin's own converter, no licence needed): their settings come out identical here. Lane 3 with 156.25 MHz on clock input 1 is accepted with an exact factor of 33. The 100 MHz PCIe clock is refused for 10G, so our separate oscillator Y2 is needed.

## Two points to act on
1. **Our FPGA board: pin K3 (CLKHOLD_N) is open.** usbc-sfp pulls it up to 3.3 V with 4.7 kOhm. Gowin's guide UG720E (pages 6 and 11) suggests this resistor and says the pin must be high for the SPI mode the chip enters after loading. We do not use that mode, so it may work without. The resistor is cheap insurance.
2. **Do not copy their 10G receive setting unchanged.** LiteEth found that Gowin's converter writes a receive value (VCO bias 8) that did not lock to real 10G partners on the larger chip, and corrects it to 14. usbc-sfp loads its own table, which still has the uncorrected value (register 0x80065c = 0xD1), and drops LiteEth's corrected one. Our setting comes out of the same converter with bias 8 too.

## Proposed order
1. Add the resistor on K3.
2. When the Gowin licence is here: build the 10G part alone on lane 3, with the corrected receive value.
3. Build Gowin's PCIe Gen3 x2 with it. This answers whether both work together and fit.
4. Then adapt the RP2040 program, and write the data path and the Linux driver.
