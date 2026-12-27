# Rev 12 daughterboard
| Ref | Part | Side |
|---|---|---|
| U2 | Gowin GW5AT-15 (MG132, 8 x 8 mm) | bottom |
| P2 | Flex cable connector | bottom |
| U12 | RP2040: programming, console, power control | bottom |
| U3 | FPGA configuration flash | bottom |
| Y2 | 156.25 MHz oscillator for the 10G block | bottom |
| J3 | SFP+ connector (in the cage) | top |
| U20 | FPGA regulators (rails per Gowin datasheet) | top |
| U21 | 3.3 V regulator | top |
| U11 / U22 | Power switches: module / FPGA | top |
| U23 | Current monitor | top |
| U14 | Console switch to SFP+ pins | top |
| U15 | Board ID memory | top |
| J4 | Test header | top |

PCIe: lanes 0-1 only. Lanes 2-3 of the port are not connected.
Which transceiver lanes serve PCIe x2 and SFP+ must be confirmed with Gowin before the schematic.
