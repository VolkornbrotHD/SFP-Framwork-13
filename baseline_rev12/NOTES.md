# Test adapter: UT4G PCIe slot (x4 card edge) to the 60-pin daughterboard port
- Board: 1.6 mm, gold-finger card edge. In KiCad, start from a PCIe x4 edge footprint and check it against the slot drawing.
- J2: the same receptacle as the main board (DF40 class, 60 pin, 1.5 mm stack).
- PCIe pairs: 85 ohm differential, matched within each pair, unbroken ground underneath.
- No coupling capacitors on the adapter. Each sender has its own: the dock for TX, the daughterboard for RX (about 220 nF).
- Power: 12 V to 5 V buck, 3 A, enabled only when a daughterboard pulls DB_PRESENT# low.
- The daughterboard must tie DB_PRESENT# to ground.
- USB 2.0: a header and cable to the laptop, for the serial console.
- I2C is wired to the slot SMBus; check the dock drives it and check pull-up voltage.
- Check every edge contact against the PCIe CEM pinout before ordering.
