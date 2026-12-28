# Do PCIe and 10G Ethernet work at the same time? (28 December 2026)

**Result: in Gowin's software, yes. On a real chip, not proven yet.** PCIe Gen3 with 2 lanes and one 10G Ethernet lane fit into the GW5AT-15 together, each with its own clock, and the build reaches a finished FPGA file with timing met. But the settings Gowin's generator writes for the pair look wrong, and only a test on a chip can show that the repaired settings work.

This is about the two-board design with the ASM2464 bridge in this repository. The newer single-board card uses USB, not PCIe.

## What was built
Gowin EDA 1.9.12.04, GW5AT-LV15MG132, chip revision B. Lanes and clocks are the ones on our FPGA board:

| | Lanes | Clock | PLL |
|---|---|---|---|
| PCIe Gen3 x2 | 0 and 1 | input 0, 100 MHz | shared PLL 0 |
| 10GBASE-R | 3 | input 1, 156.25 MHz | the lane's own PLL |

Gowin's IP generator offers exactly this combination. Around it: Gowin's 10G MAC and our own data paths (`nic_paths.v`). `top.v` passes PCIe packets straight on without interpreting them, so this is a test for size and timing, not a working network card.

## Space and speed
| | Used | Chip |
|---|---|---|
| Logic | 3,770 (25 %) | 15,120 |
| Registers | 4,751 (32 %) | 15,276 |
| Memory blocks | 4 | 35 |

- PCIe controller and 10G line coding are fixed hardware in this chip and need almost no logic. That is much better than the estimate in `../README.md`.
- Timing is met in both speed grades. 156.25 MHz is needed, 157.7 MHz is reached in our grade C2/I1 (157.3 in C1/I0). That is tight; the slowest path in C1/I0 starts in the send buffer in `nic_paths.v`, which can be improved.
- **Gowin's ready-made DMA block does not fit.** With one channel each way it needs about 58 memory blocks, and the chip has 35. We need a smaller DMA. It moves the packets between the FPGA and the laptop's memory.
- Gowin's power report leaves out the transceivers, so it says nothing about the 1.5 W allowance.

## The settings problem
All four lanes share one table of settings. The generator writes the 10G part and then simply appends a fixed PCIe part, which overwrites some of it. Comparing Gowin's own files shows what the result does:

- Lane 3 (10G) ends with the values Gowin gives to unused lanes, and its PLL is left in reset. **10G would most likely not start.**
- Lane 1 (PCIe) keeps one value that marks it as unused. PCIe might run with one lane only.

`combine_settings.py` writes a repaired table. Cross-check: when Gowin's converter plans two 8 Gbit/s lanes and our 10G lane together, it accepts them, and wherever it writes these per-lane registers it gives the same values as the repaired table or, for lanes 0 and 1, ones that no longer mark a lane as unused.

Gowin does not document these registers. The meaning is concluded from comparisons.

**Still open:** seven registers are shared by all lanes, and the two parts want different values there (clock selection, receiver, start-up sequence). The repaired table keeps the PCIe values. Whether 10G runs with them is unknown.

## What only a chip can show
1. Both links come up together and stay up, with a real 10G partner.
2. The seven shared registers. They can be changed while the chip runs, so trying values does not need a new build each time.
3. The receive value from `../README.md`, point 2 (VCO bias 14 instead of 8). It is not changed in the repaired table.
4. Errors under load on both links, and the power draw.
5. The ASM2464 bridge with an FPGA behind it.

## Next steps
1. Ask Gowin for the correct combined settings for this exact pair.
2. Test on a GW5AT-15 board with PCIe and SFP+ before our own boards are ordered.
3. Write or adapt a small DMA, then the Linux driver.

## Rebuilding
1. Create a SerDes IP in Gowin's generator, revision B: *PCI Express Controller* X2, 8.0 GT/s, and *10G Serial Ethernet* on Q0 Lane3, REFCLK1, 156.25 MHz, CPLL. Accept the question about BIAS 7. The generator needs its window, there is no script for it.
2. Synthesise Gowin's *10G Ethernet MAC* as `Ten_Giga_Ethernet_MAC_Top`, 64-bit interface, with FCS in both directions.
3. `python3 -I combine_settings.py <serdes folder> <Gowin folder> fixed.csr [<usbc-sfp folder>]`
4. Run `build.tcl` with `gw_sh`; the variables are in its first line.

Gowin's IP and settings files are not in this repository, because they may not be passed on.
