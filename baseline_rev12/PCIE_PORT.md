# PCIe base port, draft 2
60-pin mezzanine, DF40 class, 1.5 mm stack. Main board J2 <-> daughterboard P2.
TX = bridge to daughterboard. 7 x 5V, 19 x GND. Proposed order, not signal-integrity checked.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | GND | 2 | GND |
| 3 | TX0+ | 4 | RX0+ |
| 5 | TX0- | 6 | RX0- |
| 7 | GND | 8 | GND |
| 9 | TX1+ | 10 | RX1+ |
| 11 | TX1- | 12 | RX1- |
| 13 | GND | 14 | GND |
| 15 | TX2+ | 16 | RX2+ |
| 17 | TX2- | 18 | RX2- |
| 19 | GND | 20 | GND |
| 21 | TX3+ | 22 | RX3+ |
| 23 | TX3- | 24 | RX3- |
| 25 | GND | 26 | GND |
| 27 | REFCLK+ | 28 | I2C_SCL |
| 29 | REFCLK- | 30 | I2C_SDA |
| 31 | GND | 32 | I2C_INT# |
| 33 | PERST# | 34 | GND |
| 35 | CLKREQ# | 36 | UART_TX |
| 37 | WAKE# | 38 | UART_RX |
| 39 | GND | 40 | GND |
| 41 | USB_D+ | 42 | DB_PRESENT# |
| 43 | USB_D- | 44 | DB_PWR_GOOD |
| 45 | GND | 46 | GPIO0 |
| 47 | 5V | 48 | GPIO1 |
| 49 | 5V | 50 | 3V3 |
| 51 | 5V | 52 | 3V3 |
| 53 | 5V | 54 | GND |
| 55 | 5V | 56 | GND |
| 57 | 5V | 58 | GND |
| 59 | 5V | 60 | GND |

## How the ASM2464PDX features are used
| Feature | Use |
|---|---|
| PCIe Gen4 x4 (x4, 2x2, 4x1, x2+2x1) | Four lanes to the daughterboard; split set by firmware |
| 100 MHz REFCLK output | To the port. A board with several devices needs its own clock buffer and resets |
| I2C | Board ID EEPROM (use address 0x57), temperature sensor. The SFP module keeps a separate bus |
| GPIO | DB_PRESENT#, load switch enable and fault, DB_PWR_GOOD, I2C_INT#, GPIO0/1 |
| UART | Bridge debug console, to the daughterboard MCU or test pads |
| SPI | Firmware flash on the main board; add test pads for recovery |
| Built-in CC logic and PD sink | No separate USB-PD controller |
| 25 MHz crystal | Y1 |

I2C, GPIO and UART behaviour depends on the firmware. Real pin numbers and voltage levels need the ASMedia datasheet.
3V3 is for the ID EEPROM and pull-ups only; daughterboards make their own power from 5V.
5V: up to 2.1 A at an assumed 0.3 A per pin (check Hirose); the USB-C port budget limits it first.
