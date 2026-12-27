# Whole-card power budget (27 December 2026)

**Result: one USB-C port only (Leia, 27 December 2026). At 1.5 A the card runs SFP+ Power Class 1 and 2 modules and a 1.8 W RJ45 module, with thin margin. The GPON stick fits at its 700 mA data sheet figure only if the FPGA stays below about 1.15 W. RJ45 modules of 2.5 W and more need 3 A in practice. The laptop offers 3 A to a device that asks for it; whether the bridge asks is unknown, so the plan assumes it does not (section 1b). The limit is 3.5 W; anything above is left out.**

This is a paper estimate. Nothing was measured. The FPGA figure is an allowance, not a datasheet value, and it decides how much margin there really is.

Requirement (Leia, 27 December 2026): fibre modules and DAC cables from different vendors, plus the FS GPON sticks Leia already owns (section 5a), RJ45 copper modules (section 5b), Flexoptix modules, and gigabit (1G) links (section 5c).

## 1. What the laptop supplies

Framework's own page for the Laptop 13 AMD 7040 [1] says all four ports share one pool: each port gives **1.5 A by default, and one port at a time can negotiate 3 A over PD**, first come first served. At 5 V that is 7.5 W or 15 W.

- Design for 1.5 A. The 3 A mode may already be taken, for example by another device.
- 3 A must be requested over PD. The ASM2464PD can negotiate PD at 5 V, but no document read says how much current it requests (section 1a).
- Framework's published controller source for this laptop [26] shows how it works. Each port **first offers 5 V at 3 A over PD**. If the device requests 1.5 A or less, or another port already holds 3 A, the port is cut back to 1.5 A. Without a PD contract it stays at 1.5 A. The version installed on Leia's laptop may differ.
- Framework gives no official trip or inrush limit. One user saw the port reset when a phone drew 2 A [2].

## 1a. Can the ASM2464PD ask for 3 A?

**Probably, but the data sheet does not settle it. It depends on the firmware and needs a test.**

- The data sheet says the chip has built-in PD logic as a 5 V sink, following PD 3.1 [20]. So it can negotiate, and only at 5 V. It gives no requested current and no setting for it. The public copy read here has only 10 pages; JLCPCB's part page showed no data sheet link to the tool used.
- ASMedia firmware 231204 contains the messages `[Source_Cap]` and `[*** PD contract` [21]. So it reads the laptop's power offer and logs the agreed contract, most likely on the UART. The requested current was not determined.
- ASMedia's own test boards with SSDs drew peaks of 2.6 to 3.9 A at 5 V [22]. The chip is therefore commonly used above 1.5 A, but this does not prove that it requests 3 A.

**Test, before board layout:** put a USB-C PD meter between the Framework and any ready-made ASM2464PD SSD enclosure and read the contract. 5 V at 3 A settles the question for that firmware. Repeat with another device holding the 3 A slot. If the enclosure exposes the bridge's UART, log the contract message too.

One user report says the firmware asks for 1.5 A by default [27]. Nobody has confirmed it, but it points the same way as the planning assumption.

**Planning assumption (Leia, 27 December 2026): it cannot.** No enclosure or PD meter is available, only a UT4G. The UT4G does not help here: it uses the ASM2464PDX and is meant to run with its own power supply [23]. It stays useful for testing the FPGA daughterboard over PCIe, as planned in rev 12.

## 1b. Everything from one port

A second USB-C socket was proposed and **rejected by Leia (27 December 2026)**. The card must run from the laptop port alone.

**The laptop side is ready for 3 A** (section 1). Only the bridge's request is unknown. If it requests more than 1.5 A and no other port holds the 3 A slot, every module up to 3.5 W works with no extra parts.

**If it does not, the FPGA must stay below these figures.** They are the power left for the FPGA at 1.5 A, using the maximum bridge figures from section 2. The current allowance is 1.5 W.

| Module | FPGA limit at 5.0 V | At 4.75 V | Verdict at 1.5 A |
|---|---|---|---|
| Class 2, 1.5 W | 1.90 W | 1.59 W | Fits |
| RJ45, 1.8 W (FS SFP-10G-T100) | 1.63 W | 1.31 W | Fits at 5.0 V, thin |
| Class 3, 2.0 W | 1.44 W | 1.12 W | Just misses with the allowance |
| GPON stick, 700 mA (2.31 W) | 1.15 W | 0.84 W | Possible: the stick needs only the 2.5G or 1G mode, so PCIe and logic can run slower |
| RJ45, 2.5 W | 0.98 W | 0.66 W | Unlikely at 10G |
| GPON stick at 3.1 W | 0.43 W | 0.11 W | No |

Ways to lower the draw, in order of use:
1. In 2.5G and 1G mode, run PCIe at x1 or a lower speed and switch unused transceivers off.
2. Measure the bridge. Its 3.18 W is the data sheet maximum; PCIe Gen3 x2 may need less.
3. More efficient regulators. This gives only a few hundredths of an ampere.

**Can a PD chip sit in front of the bridge?** Not a standard one. The ASM2464PD speaks PD itself over the CC wire and needs it to enter USB4 mode, and ASMedia shows an external PD chip only with the ASM2464PDX [24], which JLCPCB does not stock. There is one fallback, **not proven**: a relay made of two FUSB302B chips and a small MCU. One FUSB302B talks to the laptop and requests 3 A, the other talks to the bridge, and the MCU passes the USB4 messages through. The parts are in stock at JLCPCB, but it needs custom, timing-critical firmware and could break the USB4 connection. Do not build it unless a test shows that the bridge does not request 3 A.

**Rules for the design**
- Bring CC and the bridge's UART to test points on the first mainboard, and read the PD contract there. This answers the 3 A question even without an enclosure.
- Measure the card's input current and let the MCU switch the module off above the limit.
- Treat the port as 1.5 A until the contract is known. Heavy modules stay off and the reason is reported.

## 2. Load

| Load | At the load | Efficiency | From 5 V | Basis |
|---|---|---|---|---|
| Bridge 1.05 V, 1.812 A | 1.90 W | 88 % | 2.16 W | ASM2464PD datasheet Rev 0.2 p.18 maximum, as recorded in the handoff (not re-read); efficiency read off TI's 1 V curve [3] |
| Bridge 1.8 V, 0.456 A | 0.82 W | 90 % | 0.91 W | Same source; efficiency assumed. The rail is now set to 1.9 V, which adds about 0.05 W (0.01 A); not yet in the totals |
| Bridge 3.3 V, flash, pull-ups | 0.1 W | 90 % | 0.11 W | Allowance |
| FPGA (PCIe Gen3 x2, DMA, 10G) | 1.5 W | 85 % | 1.76 W | **Allowance** |
| MCU, oscillator, flash on daughterboard | 0.3 W | 85 % | 0.35 W | **Allowance** |
| SFP+ module | by class | 92 % | see below | SFF-8419 maximum [4]; efficiency assumed |
| TPS2069C switch | | | below 0.1 W up to class 3 | 106 mOhm maximum [5] |

FPGA basis: Gowin's datasheet gives only idle current for the GW5AT-15 (40 mA core) and no transceiver power [6]. A similar unbuilt project estimates 0.6 to 1.0 W with fewer lanes [7]. Replace the allowance with a Gowin EDA power report once a design exists, then with a measurement.

## 3. Total by module class

Steady state, everything at its maximum:

| Module class | Module max | Total | At 5.0 V | At 4.75 V | 1.5 A port | 3 A port |
|---|---|---|---|---|---|---|
| 1 | 1.0 W | 6.4 W | 1.29 A | 1.36 A | fits | fits |
| 2 | 1.5 W | 7.0 W | 1.40 A | 1.47 A | **fits, 2 to 7 % margin** | fits |
| 3 | 2.0 W | 7.6 W | 1.51 A | 1.59 A | no | fits |
| 4 | 3.5 W | 9.3 W | 1.85 A | 1.95 A | no | fits; planned for RJ45 copper and the GPON stick |
| 5 | 5.0 W | 11.0 W | 2.20 A | 2.32 A | no | exceeds the TPS2069C's 1.5 A rating |

### Start-up peak
A module may draw more than its class for up to 500 ms after power-up or after high power is enabled [4]. Worst case allowed, on both 3.3 V pins together, at 5.0 V input:

| Module class | Peak at 3.3 V | Card total, FPGA running | Card total, FPGA not yet loaded |
|---|---|---|---|
| 1 | 0.66 A | 1.53 A | 1.18 A |
| 2 | 0.99 A | **1.77 A** | 1.42 A |
| 3 | 1.32 A | 2.01 A | 1.65 A |

So on a 1.5 A port, **start the module first and load the FPGA 500 ms later**. If a module is plugged in while the card is running, keep its supply off, put the FPGA in a low-power state, then start the module. Regulator inrush is not included; that is open item 2 in `REPORT.md`.

## 4. Supported modules

| Module | Power | Decision |
|---|---|---|
| Passive DAC | 0.1 W in Cisco's list [8] | Power is fine. **Signal is a risk, see section 6** |
| SR, LR fibre | 1.0 W in Cisco's list [8] | Supported |
| ER, ZR fibre | 1.5 W in Cisco's list [8] | Supported; other vendors can be higher (Moxa lists an ER part at 2.2 W, which is above class 3) |
| Active DAC, AOC | 1 W in Cisco's list [8] | Supported |
| Any class 3 module | up to 2.0 W | Only with 3 A, or with the FPGA below 1.44 W (section 1b) |
| 10GBASE-T copper (RJ45) | 1.8 W for FS SFP-10G-T100 [15]; 2.5 W for Cisco SFP-10G-T-X [8]; up to 2.7 W [9] | Wanted. See section 5b |
| FS GPON stick (GPON-SFP-ONT-MAC-I, SKU 351565) | 700 mA, 2.3 W at 3.3 V [17]; FS's shop page says 3.1 W [18] | Wanted. Needs 3 A, or the FPGA below 1.15 W (section 1b). See section 5a |
| XGS-PON sticks | not checked | Left out |

Size the 3.3 V module supply, load switch and filter for class 4 current: 1.1 A steady and 2.3 A for 500 ms. Copper modules need this headroom. Firmware then decides what may be switched on.

## 5. What "any vendor" needs

**Hardware (daughterboard)**
- A separate I2C bus from the MCU to the module only. Modules always use 0x50 and 0x51 (A0h and A2h) [4]. The standard requires every module to handle 100 kHz without clock stretching, but FS's older GPON stick allows only 80 kHz [13]. Run it at 50 kHz.
- I2C pull-ups to the module's 3.3 V: at most 8 kOhm at 100 kHz and 100 pF [4]; 4.7 kOhm is a sensible start.
- Host pull-ups on Tx_Fault and Rx_LOS (open collector [4]) and on Mod_ABS (grounded inside the module).
- Tx_Disable is pulled up inside the module, so **the laser stays off until the card pulls the pin low**.
- RS0 (pin 7) and RS1 (pin 9) controlled by the MCU through series resistors, never hard-driven or tied: Leia's GPON stick connects pin 9 to ground, and the older FS stick uses it as an output (section 5a).
- A switched 3.3 V supply for the module, within 3.135 to 3.465 V at the connector [4], with VccT and VccR rising within 100 ms of each other.
- No signal may exceed the module supply by more than 0.5 V [4]. Do not drive pins into an unpowered module.

**Firmware**
1. Detect the module on Mod_ABS, switch its supply on, wait 300 ms, read A0h.
2. Power class is in A0h byte 64: bit 1 is class 2, bit 5 is class 3, bit 6 is above that [10].
3. If the budget allows, set A2h byte 118 bit 0 to enable class 2 or 3. If not, leave the module in 1 W mode and report why.
4. Byte 8 tells cables apart: bit 2 is a passive cable, bit 3 an active one [10]. Use it to choose transmitter and receiver settings.
5. **No vendor lock:** never accept or reject on vendor name, part number or vendor code. Log them only. A bad checksum gives a warning, not a refusal. If the ID cannot be read, treat the module as class 1, but keep retrying for 90 s, because GPON sticks start slowly.
6. The FPGA needs 10G, 2.5G and 1G modes (section 5c). 10G comes first.

## 5a. FS GPON stick

**Leia's stick is FS SKU 351565, model GPON-SFP-ONT-MAC-I** (label read by Leia, 27 December 2026). It is not the older GPON-ONU-34-20BI. hack-gpon says the new one uses a GC1601 chip, so instructions for the old Lantiq stick do not apply [14].

| Topic | Finding for SKU 351565 | What the card must do |
|---|---|---|
| Power | 700 mA maximum in the data sheet, 2.3 W at 3.3 V [17]. FS's guide says below 2.5 W [19], the shop page 3.1 W [18], which the research thread could not confirm | **Needs 3 A, or the FPGA below 1.15 W (section 1b).** Card total is 1.58 A at 5 V with 700 mA, and 1.76 A with 3.1 W. Plan for 3.1 W until measured |
| Declared class | Not found | Do not trust it; the older stick declares 1 W. Use the exception list and measure the module's real current (section 5c). The list only raises the budget and never blocks a module |
| Link speed | **Not stated in any FS document read.** Not 10G | Needs the 2.5G or the 1G FPGA mode. Find out which before writing FPGA code |
| Start-up | Time not stated | Keep retrying the ID for 90 s, as the older stick needs up to 80 s [13] |
| Pin 7 | Not used, pulled down inside with 100 kOhm | No action |
| Pin 9 | **Connected to ground** [17] | Never drive RS1 high without a series resistor; a direct drive would be a short circuit |
| Settings | Web page, SSH and Telnet over the network link, default address 192.168.101.1 [19] | The host can manage it through the card. No serial console is documented |

The older GPON-ONU-34-20BI differs: 2 W and 600 mA, 2.5G by default, serial console on pins 2 and 7, a dying-gasp input on pin 7 and a pulse output on pin 9 [13][14]. The series resistors on RS0 and RS1 make the socket safe for both. The planned UART switch to pins 2 and 7 has no confirmed use with Leia's stick.

The stick handles GPON itself, so the FPGA only sees Ethernet. Whether a provider's line accepts the stick is a separate question.

## 5b. RJ45 copper modules

| Example | Module power | Card total at 5.0 V | At 4.75 V | Power source |
|---|---|---|---|---|
| FS SFP-10G-T100, 100 m [15] | 1.8 W (545 mA) | 1.46 A | 1.54 A | Fits at 5.0 V, thin |
| Cisco SFP-10G-T-X, 30 m [8] | 2.5 W | 1.62 A | 1.71 A | 3 A |
| Highest seen, FS 80 m industrial [9] | 2.7 W | 1.67 A | 1.76 A | 3 A |

- **Choose low-power modules** (about 1.8 W). They ease both the power limit and the heat.
- **Copper speed matters.** The FS module changes its host-side speed with the copper speed: 10G, 5G, 2.5G or 1G [15]. The 10G FPGA mode works only when the cable runs at 10G. Its 2.5G mode (2500BASE-X) has the same line rate as the GPON stick's HSGMII, so one 2.5G FPGA mode may serve both if the stick uses 2.5G. Some other modules may keep the host side at 10G; not checked.
- **Do not trust the declared class.** The FS module draws 1.8 W, but its ID byte 64 is 0, which reads as class 1 (1 W) [15]. Use the same exception list and current measurement as for the GPON stick.
- **Heat.** The FS module is rated for a 70 C case. This is the hardest case for the enclosure, which has no thermal check yet. Read the module temperature where available and switch it off when too hot.
- Plain 1G RJ45 modules need the 1G FPGA mode in section 5c.

## 5c. FPGA link modes and Flexoptix

**Gigabit is a requirement for the FPGA (Leia, 27 December 2026).** The module side needs three modes:

| Mode | Line rate | Coding | Used by | From a 156.25 MHz clock |
|---|---|---|---|---|
| 10GBASE-R | 10.3125 Gbit/s | 64b/66b | 10G fibre, DAC, copper at 10G | x 66 |
| 2.5G (HSGMII / 2500BASE-X) | 3.125 Gbit/s | 8b/10b | copper at 2.5G; GPON stick if it uses 2.5G | x 20 |
| 1G (1000BASE-X / SGMII) | 1.25 Gbit/s | 8b/10b | 1G fibre, 1G RJ45, copper at 1G, GPON stick if it uses 1G | x 8 |

- Gowin's data sheet gives the transceivers 270 Mbit/s as their lowest rate, lists SGMII at 1.25 Gbit/s, and gives the GW5AT-15 both codings [6]. So 1G is possible in principle.
- **Not checked:** whether the clock circuits accept these exact multipliers next to PCIe, whether one design can switch rates, and whether everything fits in 15k LUTs. The fallback is one bitstream per mode, chosen by the MCU at start-up. That is slower to switch but smaller, so size the FPGA configuration flash for three bitstreams.
- 1G and 2.5G use the same coding, so build them as one block. 1000BASE-X (fibre) and SGMII (most copper) negotiate differently, so the 1G mode needs both.
- The MCU picks the mode from the module's ID, with a manual override for modules that describe themselves wrongly.

**Flexoptix.** These modules can be recoded with the vendor's own FLEXBOX tool to identify as another brand [16]. The card ignores the brand, so any coding should work. But a recoded module may also show a different part number, so the power exception list alone is not enough. **Fit the current monitor planned as U23 in rev 12 on the module's 3.3 V supply**, and switch the module off if it draws more than the budget allows.

## 6. Risks and required changes

1. **DAC signal quality.** Gowin's datasheet says that above 8 Gbit/s the GW5AT-15's transceivers support on-board connections only, not backplanes [6]. A DAC runs at 10.3 Gbit/s over cable. A Gowin test on the larger GW5AT-60 did pass 10 to 11 Gbit/s over 2 m HDMI and DisplayPort cables, and 12 Gbit/s through a fibre module [11]. That is encouraging, but it is not SFP+ compliance and not this chip. Treat fibre as the safe path and passive DAC as experimental, short cables first. A retimer would help but costs power and space. Ask Gowin.
2. **The card does not know whether it has 1.5 A or 3 A.** Since 27 December 2026 the RP2040 can listen to the bridge's serial output (J2 pin 38), where the firmware most likely logs the power contract. Not tested: speed, format and whether the log appears early enough. Until it is read, assume 1.5 A.
3. **TPS2069C does not protect the port.** Its current limit is 1.6 to 2.7 A [5], above what a 1.5 A port has left after the bridge. Its fault output (pin 3) is also unconnected. Consider an adjustable switch such as the TPS2553 (in stock at JLCPCB, data sheet not checked), and connect the fault pin.
4. **FPGA power is unknown.** At 5.0 V, class 2 leaves about 0.5 W spare from the port, about 0.4 W at the FPGA. At 4.75 V it leaves about 0.1 W.
5. **Heat.** Up to about 7 W ends up in a very small case, and 8 W with a 2.5 W copper module. No thermal check exists.

Also confirmed here: TLV62569 (2 A) and TPS62823 (3 A) both use a 0.6 V feedback reference [3][12], as the schematic assumes. The resistor values were not rechecked.

## 7. Next checks
- Gowin EDA power report for a PCIe Gen3 x2 + 10G design (waiting for the licence).
- Measure an ASM2464PD board at 5 V, idle and under load. The bridge is the largest load, and its figures here are datasheet maxima.
- Settle the 3 A question: the PD meter test in section 1a, or the test points on the first mainboard (section 1b).
- Get a Gowin power report for the 2.5G and 1G modes and compare it with the limits in section 1b.
- Settle how to buy the ASM2464PD (`PARTS_JLCPCB.md`).

## Sources
1. Framework, [Expansion Card Functionality, Laptop 13 AMD 7040](https://knowledgebase.frame.work/en_us/expansion-card-functionality-on-framework-laptop-13-amd-ryzen-7040-series-SkrVx7gAh)
2. Framework community, [USB-C PD power output limit on FW13 7040](https://community.frame.work/t/usb-c-pd-power-output-limit-on-fw13-7040/81876) (user measurement)
3. TI, [TPS62823](https://www.ti.com/lit/ds/symlink/tps62823.pdf) SLVSDV6C, figure 24
4. SNIA, [SFF-8419 Rev 2.0a](https://members.snia.org/document/dl/25880), tables 6-1, 6-2, 7-1, 8-1 and 8-2
5. TI, [TPS2069C](https://www.ti.com/lit/ds/symlink/tps2069c.pdf) SLVSAU6I
6. Gowin, [DS981-1.1.3E](https://cdn.gowinsemi.com.cn/DS981E.pdf), table 3-24 and the GW5AT-15 package table note
7. [nicko170/usbc-sfp](https://github.com/nicko170/usbc-sfp), ARCHITECTURE.md (estimate, nothing built)
8. Cisco, [10GBASE SFP+ data sheet](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.html); Moxa [SFP-10G series](https://www.moxa.com/getmedia/aefd4034-53e6-46a3-b986-a028a34704d9/moxa-sfp-10g-series-datasheet-v1.2.pdf). The Moxa sheet was read through search excerpts only
9. FS 80 m copper module listing, read through search excerpts only
10. SNIA, [SFF-8472 Rev 12.4.5 draft](https://members.snia.org/document/dl/27187), tables 8-1 to 8-3 and 10-1. It speaks of power levels; its level 4 means anything above 2 W, unlike class 4 in SFF-8419
11. Gowin, [WP1153-1.0E](https://www.gowinsemi.com/upload/database_doc/3235/document/688c0e65443ac.pdf), summary table
12. TI, [TLV62569](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) SLVSDG1C
13. FS, [GPON-ONU-34-20BI data sheet](https://img-en.fs.com/file/datasheet/gpon-stick-datasheet.pdf), operating environment, pin description and memory map tables
14. hack-gpon, [FS.com GPON ONU Stick with MAC](https://hack-gpon.org/ont-fs-com-gpon-onu-stick-with-mac) (community documentation)
15. FS, [SFP-10G-T100 data sheet](https://img-en.fs.com/file/datasheet/sfp-10g-t100-datasheet.pdf), sections I, III, V and VII
16. Stordis, [Flexoptix programmable transceiver listing](https://stordis.com/product/flexoptix-t-c96-04-kf-10g-t-programmable-sfp-transceiver), read through search excerpts only
17. FS, [GPON-SFP-ONT-MAC-I data sheet](https://resource.fs.com/mall/resource/gpon-sfp-ont-mac-i-datasheet-20260119160210.pdf), January 2026, sections II and III
18. FS, [product page 351565](https://www.fs.com/uk/products/351565.html), read through search excerpts only
19. FS, [GPON-SFP-ONT-MAC-I configuration guide](https://resource.fs.com/mall/resource/gpon-sfp-ont-mac-i-configuration-guide-20250929122052.pdf)
20. ASMedia, ASM2464PD data sheet R0.2, [10-page public copy](https://egpu.io/wp-content/uploads/wpforo/attachments/160145/15125-ASM2464PDData-SheetR02-1.pdf), feature list
21. [tinygrad/asm2464pd-firmware](https://github.com/tinygrad/asm2464pd-firmware) (2315eb1), text strings in the ASMedia firmware image
22. ASMedia, Improvement of the VBUS Peak Current, in [xiaowine/chip-docs](https://github.com/xiaowine/chip-docs/tree/d33d732082bc653e19635746372c389fa2389e4b/Asmedia/ASM2464PD)
23. ADT-Link, [UT4G](https://www.adt.link/product/UT4G.html). It asks for a separate power supply; whether it draws anything from the laptop is not stated
24. ASMedia, ASM2464PD/PDX Application Guide, in [xiaowine/chip-docs](https://github.com/xiaowine/chip-docs/tree/d33d732082bc653e19635746372c389fa2389e4b/Asmedia/ASM2464PD)
25. (removed, was the TPS2121 for the rejected second socket)
26. Framework, [EmbeddedController](https://github.com/FrameworkComputer/EmbeddedController/blob/fwk-lotus-azalea-19573/zephyr/program/framework/src/cypress_pd_common.c), branch `fwk-lotus-azalea-19573`, functions `cypd_pdo_init` and `cypd_set_typec_profile`
27. [tinygrad/asm2464pd-firmware, issue 60](https://github.com/tinygrad/asm2464pd-firmware/issues/60), found by the research thread, not read here; unanswered user report
