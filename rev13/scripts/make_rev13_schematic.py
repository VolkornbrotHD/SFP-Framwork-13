from pathlib import Path
import uuid,re,csv,zipfile,math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
root=Path('/mnt/data'); out=root/'Rev13_Mainboard_Schematic_Draft';out.mkdir(exist_ok=True)
uid=lambda:str(uuid.uuid4())
q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
# exact signal pins transcribed from ASM2464PD Rev 0.2 section 5
bridge={
'UDP':'M1','UDM':'M2','UTXP0':'T1','UTXN0':'T2','UTXP1':'V2','UTXN1':'V1','URXP0':'P1','URXN0':'P2','URXP1':'Y2','URXN1':'Y1',
'VBUS':'G1','CC1':'AA6','CC2':'Y6','SBU1':'K1','SBU2':'J1','REFCLKN0':'Y8','REFCLKP0':'AA8',
'PRXN1':'W20','PRXP1':'W21','PRXN0':'N20','PRXP0':'N21','PTXN1':'U21','PTXP1':'U20','PTXN0':'R21','PTXP0':'R20',
'PRXN3':'Y13','PRXP3':'AA13','PRXN2':'AA19','PRXP2':'Y19','PTXN3':'AA15','PTXP3':'Y15','PTXN2':'AA17','PTXP2':'Y17',
'PERST0#':'G21','RST#':'H1','TEST_EN':'H21','I2C_DATA_P':'F1','I2C_CLK_P':'E1','GPIO0':'D1','GPIO1':'C1','GPIO2':'B1','GPIO3':'A1',
'SPI_CS#':'A2','SPI_DO':'A3','SPI_CLK':'A5','SPI_DI':'A4','GPIO8':'A19','GPIO14':'A20','UART_TX':'B21','UART_RX':'A21','HDDPC':'C21',
'REXT':'AA3','XI':'AA4','XO':'Y4','VCCA33':'H5'}
for i in range(15,28):bridge[f'GPIO{i}']=f'A{i-9}' # GPIO15=A6 ... GPIO27=A18
# power lists from rev 0.2, individually enumerated to avoid silently treating them as connected
rails={
'VDD':'J21 J20 K21 K20 J18 J17 J16 H16 F16 E16 D16 J14 J13 H14 H13 F14 E14 D14 L11 L14 N14 P14 T14 P13 T13 E11 F11 H11 T11 F9 H9 J9 J8 L8 N8 P8 T9 T8 U9 U8',
'VCCL':'L21 L20 L18 L17 L16 N16 P16 T16 U16 U14 U13 U11 U6 T6 P6 N6 L6',
'VCCH':'D13 E13 F13 D9 E9 D8 E8 D6 E6 F6 H6',
'GND':'K2 D4 E4 F4 H4 J4 D5 E5 F5 J5 J6 F8 H8 L9 N9 P9 D11 J11 N11 P11 L13 N13 D17 E17 F17 H17 D18 E18 F18 H18',
'GNDA':'M21 M20 P21 P20 T21 T20 V21 V20 Y21 Y20 AA21 AA20 Y18 Y16 Y14 Y12 Y9 Y5 Y3 AA18 AA16 AA14 AA12 AA9 AA5 N18 N17 P18 P17 T18 T17 U18 U17 V18 V17 V16 V14 V13 V11 V9 V8 V6 L5 L4 N5 N4 P5 P4 T5 T4 U5 U4 V5 V4 AA1 AA2 W1 W2 U1 U2 R1 R2 N1 N2 L1 L2'}
# pin IDs must be unique; include all explicitly enumerated rails as named pins
pinlist=list(bridge.items())
for rail,balls in rails.items():
 for ball in balls.split():pinlist.append((rail,ball))
seen={}
for name,ball in pinlist:
 if ball in seen:raise ValueError(f'ball conflict {ball}: {seen[ball]} and {name}')
 seen[ball]=name
print('bridge mapped balls:',len(pinlist),'functional:',len(bridge))
# generic J2, J1, flash, crystal, debug and electrical planning blocks
pins={}
pins['ASM2464PD']=[(n,b) for n,b in pinlist]
lines=(root/'PCIE_PORT.md').read_text().splitlines();port={}
for line in lines:
 cs=[v.strip() for v in line.strip().strip('|').split('|')]
 if len(cs)==4 and cs[0].isdigit():port[int(cs[0])]=cs[1];port[int(cs[2])]=cs[3]
assert len(port)==60
pins['J2_60PIN']=[(port[i],str(i)) for i in range(1,61)]
# Molex 105444 drawing, only pins populated on 22-terminal plug
usb=[('GND','A1'),('TX1+','A2'),('TX1-','A3'),('VBUS','A4'),('CC','A5'),('D+','A6'),('D-','A7'),('SBU1','A8'),('VBUS','A9'),('RX2-','A10'),('RX2+','A11'),('GND','A12'),('GND','B1'),('TX2+','B2'),('TX2-','B3'),('VBUS','B4'),('VCONN','B5'),('SBU2','B8'),('VBUS','B9'),('RX1-','B10'),('RX1+','B11'),('GND','B12')]
pins['MOLEX_105444'] = usb
pins['SPI_NOR_8']=[('CS#','1'),('SO','2'),('WP#','3'),('GND','4'),('SI','5'),('SCK','6'),('HOLD#','7'),('VCC','8')]
pins['CRYSTAL_2']=[('X1','1'),('X2','2')]
pins['DEBUG_4']=[('GND','1'),('UART_TX','2'),('UART_RX','3'),('VREF','4')]
pins['REXT_12K1']=[('1','1'),('2','2')]
pins['LOAD_SWITCH_BLOCK']=[('IN','1'),('OUT','2'),('EN','3'),('GND','4')]
pins['RAIL_BLOCK']=[('VIN','1'),('VOUT','2'),('EN','3'),('GND','4')]
# symbol library with every pin on the right for clean net-label connectivity; grouped per unit in one symbol
# huge bridge has 190+ pins, tall symbol, A0 sheet
scale=2.54
syms=[]; inst=[]; labels=[]; endpoints={}
def make_symbol(name,pinarr):
 count=len(pinarr); step=2.54; h=max(15.24,(count+1)*step);w=30.48
 entries=[f'(symbol {q("Rev13:"+name)} (pin_names (offset 0.5)) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 {h/2+3} 0) (effects (font (size 1.27 1.27)))) (property "Value" {q(name)} (at 0 {h/2+6} 0) (effects (font (size 1.27 1.27)))) (symbol {q(name+"_0_1")} (rectangle (start {-w/2} {h/2}) (end {w/2} {-h/2}) (stroke (width 0.254) (type default)) (fill (type background))))']
 entries.append(f'(symbol {q(name+"_1_1")}')
 positions={}
 for idx,(sig,num) in enumerate(pinarr):
  y=h/2-step*(idx+1);positions[str(num)]=(w/2+5.08,y,sig)
  entries.append(f'(pin passive line (at {w/2+5.08:.3f} {y:.3f} 180) (length 5.08) (name {q(sig)} (effects (font (size 1 1)))) (number {q(num)} (effects (font (size 0.9 0.9)))))')
 entries.append('))');syms.append(' '.join(entries));return positions,h
symmeta={}
for name,pa in pins.items():symmeta[name]=make_symbol(name,pa)
# place vertically giant bridge on A0, other components to its right, use exact coordinates
places=[('U1','ASM2464PD',75,400),('J2','J2_60PIN',210,145),('J1','MOLEX_105444',210,360),('U3','SPI_NOR_8',315,345),('Y1','CRYSTAL_2',315,300),('JDBG','DEBUG_4',315,265),('R1','REXT_12K1',315,240),('U4','LOAD_SWITCH_BLOCK',315,210),('PS1','RAIL_BLOCK',315,180),('PS2','RAIL_BLOCK',315,150),('PS3','RAIL_BLOCK',315,120)]
# Key net map, physically attached labels to pin tips; unassigned remain open and documented
mapped={
'PTXP0':'TX0+','PTXN0':'TX0-','PRXP0':'RX0+','PRXN0':'RX0-',
'PTXP1':'TX1+','PTXN1':'TX1-','PRXP1':'RX1+','PRXN1':'RX1-',
'PTXP2':'TX2+','PTXN2':'TX2-','PRXP2':'RX2+','PRXN2':'RX2-',
'PTXP3':'TX3+','PTXN3':'TX3-','PRXP3':'RX3+','PRXN3':'RX3-',
'REFCLKP0':'REFCLK+','REFCLKN0':'REFCLK-',
'PERST0#':'PERST#','SPI_CS#':'FLASH_CS#','SPI_CLK':'FLASH_SCK','SPI_DO':'FLASH_MOSI','SPI_DI':'FLASH_MISO',
'XI':'XTAL_XI','XO':'XTAL_XO','UART_TX':'DBG_TX','UART_RX':'DBG_RX','REXT':'REXT_TOP',
'VCCA33':'3V3_BRIDGE','VBUS':'USB_VBUS_SENSE','CC1':'USB_CC1','CC2':'USB_CC2',
'UDP':'USB_D+','UDM':'USB_D-','SBU1':'USB_SBU1','SBU2':'USB_SBU2',
'UTXP0':'USB4_TX0+','UTXN0':'USB4_TX0-','UTXP1':'USB4_TX1+','UTXN1':'USB4_TX1-',
'URXP0':'USB4_RX0+','URXN0':'USB4_RX0-','URXP1':'USB4_RX1+','URXN1':'USB4_RX1-'}
# Avoid connecting USB-C superspeed pins until Type-C orientation wiring is independently checked
# Bridge power labels are explicit to enable review but regulator implementation remains OPEN
for r in rails:mapped[r]={'VDD':'1V05_BRIDGE','VCCL':'1V8_BRIDGE','VCCH':'3V3_BRIDGE','GND':'GND','GNDA':'GND'}[r]
# J2 mapped as draft port: sidebands not silently bridged to U1
j2map={i:port[i] for i in port}
j2map.update({i:'J2_'+port[i] for i in port if port[i] in ['I2C_SCL','I2C_SDA','I2C_INT#','UART_TX','UART_RX','GPIO0','GPIO1','DB_PRESENT#','DB_PWR_GOOD','WAKE#','USB_D+','USB_D-','CLKREQ#']})
# only connect proven relevant signals to U1; 5V rails must be switch-controlled
j2map.update({i:('DB_5V' if port[i]=='5V' else 'DB_3V3' if port[i]=='3V3' else port[i]) for i in port if port[i] in ['5V','3V3']})
# J2 CLKREQ is not automatically assigned to GPIO8 because firmware-specific
component_net={
'U1':{ball:mapped.get(name) for name,ball in pinlist},
'J2':{str(i):j2map[i] for i in port},
'J1':{'A1':'GND','A4':'USB_5V','A9':'USB_5V','B1':'GND','B4':'USB_5V','B9':'USB_5V','A12':'GND','B12':'GND','A5':'USB_CC1','A6':'USB_D+','A7':'USB_D-','A8':'USB_SBU1','B5':None,'B8':'USB_SBU2'},
'U3':{'1':'FLASH_CS#','2':'FLASH_MISO','4':'GND','5':'FLASH_MOSI','6':'FLASH_SCK','8':'3V3_BRIDGE'},
'Y1':{'1':'XTAL_XI','2':'XTAL_XO'},
'JDBG':{'1':'GND','2':'DBG_TX','3':'DBG_RX','4':'3V3_BRIDGE'},
'R1':{'1':'REXT_TOP','2':'GND'},
'U4':{'1':'USB_5V','2':'DB_5V','3':'SW_EN_TBD','4':'GND'},
'PS1':{'1':'USB_5V','2':'3V3_BRIDGE','3':'REG_EN_TBD','4':'GND'},
'PS2':{'1':'USB_5V','2':'1V8_BRIDGE','3':'REG_EN_TBD','4':'GND'},
'PS3':{'1':'USB_5V','2':'1V05_BRIDGE','3':'REG_EN_TBD','4':'GND'}}
# No J1 high speed link nets intentionally: orientation mapping needs proof
sheetuuid=uid();texts=[]
for ref,kind,x,y in places:
 pos,h=symmeta[kind];u=uid();inst.append(f'(symbol (lib_id {q("Rev13:"+kind)}) (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {q(u)}) (property "Reference" {q(ref)} (at {x} {y-h/2-5:.3f} 0) (effects (font (size 1.5 1.5)))) (property "Value" {q(kind)} (at {x} {y-h/2-9:.3f} 0) (effects (font (size 1.2 1.2)))) (instances (project "Rev13_Mainboard" (path {q('/'+sheetuuid)} (reference {q(ref)}) (unit 1)))))')
 for num,(dx,dy,sig) in pos.items():
  net=component_net.get(ref,{}).get(num)
  if net:
   # pins on right, label at outer end, orientation 0
   lx=x+dx;ly=y-dy
   labels.append(f'(label {q(net)} (at {lx:.3f} {ly:.3f} 0) (effects (font (size 0.85 0.85)) (justify left bottom)) (uuid {q(uid())}))')
# A0 landscape page 1189x841 mm
head=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {q(sheetuuid)}) (paper "A0") (title_block (title "Framework SFP+ Rev13 mainboard - electrical DRAFT") (rev "13.1") (comment 1 "NOT VERIFIED / DO NOT FABRICATE")) (lib_symbols '+ ' '.join(syms) + ')'
# Documentation text boxes, far from symbols
notes=[('NOT FABRICATION READY: rail regulator blocks are NOT actual regulator circuits.',30,35),('ASM2464PD ball names transcribed from ASMedia Rev 0.2 section 5; cross-check against reference design required.',30,43),('J2 60-pin mapping is LOGICAL ONLY; connector orientation, footprint, SI and power contacts not validated.',30,51),('J1 USB4 superspeed pins intentionally UNCONNECTED until orientation mapping and reference circuit are checked.',30,59),('Y1 load capacitors, U3 WP#/HOLD#, R1 termination, reset sequencing, decoupling, ESD and PD still incomplete.',30,67),('No ERC / DRC: KiCad CLI unavailable in this environment. Not an electrically verified schematic.',30,75)]
for text,x,y in notes:texts.append(f'(text {q(text)} (at {x} {y} 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {q(uid())}))')
sch=head+' '.join(inst+labels+texts)+')'
(out/'Rev13_Mainboard.kicad_sch').write_text(sch)
# Audit net mapping and pin sources
with (out/'PIN_AUDIT.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Physical pin','Pin name','Assigned net','Evidence / state'])
 for ref,kind,x,y in places:
  for sig,num in pins[kind]:
   net=component_net.get(ref,{}).get(num) or ''
   ev='ASM2464PD Rev0.2 section 5, transcribed' if ref=='U1' else 'Rev12 draft2 proposed' if ref=='J2' else 'Provisional component symbol / not cross-checked'
   w.writerow([ref,num,sig,net,ev])
with (out/'README.md').open('w') as f:f.write('''# Rev 13.1 - ASM2464PD mainboard schematic draft

**Status: PARTIALLY PIN-AUDITED, NOT ELECTRICALLY VERIFIED, NOT FOR FABRICATION.**

## Included
- KiCad `.kicad_sch` source with embedded schematic symbols for ASM2464PD, proposed 60-pin connector, Molex 105444 USB-C plug, SPI NOR, crystal, debug connector, resistor, load switch and regulator BLOCKS.
- `PIN_AUDIT.csv` for every explicitly represented ball/pin and assigned net.
- Companion PDF review, drawn from the same structured pin/net model.

## Verified against ASMedia Rev 0.2 Section 5 (manual transcription)
- Bridge functional pins: PCIe x4 TX/RX, REFCLK, USB4 transceivers, CC, USB2, SPI, 25MHz crystal, REXT, UART, I2C, reset and GPIO.
- Voltage domains from Rev 0.2: VCCH 3.3V (3.0-3.6), VCCL 1.8V (1.7-1.9), VDD 1.05V (1.0-1.1).
- REXT 12.1k +/-1% per Rev 0.2. Note resistor implementation remains placeholder.

## NOT verified / important missing details
- The symbol does NOT contain all 273 balls: NC balls and some physical package positions are omitted. It must NOT be used to generate a PCB netlist/footprint until the full package mapping is reconciled.
- Actual reference-design regulator topologies, sequencing, feedback networks, decoupling, reset, ESD, Type-C superspeed crossovers, crystal load network and flash WP/HOLD wiring are missing.
- Power regulator and load-switch symbols are functional BLOCKS, not real orderable parts.
- Physical 60-pin flex connector is not selected, and the 60-pin logical map is unverified for mirrored mating geometry and SI.
- J1 superspeed pins deliberately left unconnected pending Type-C pin mapping verification. U1 VBUS sense and J1 VBUS power are not automatically shorted.
- Firmware compatibility with a non-NVMe PCIe endpoint remains untested.
- No KiCad ERC, no DRC, no signal-integrity simulations and no bench test have been run.

## Next gate
Obtain the original ASMedia reference schematic (e.g. `ASM2464PD_TYPE_C_M2_W_TI_R03.pdf`) and exact J2 mating pair. Cross-check every U1 ball and implement regulator, clock, ESD, reset and USB-C orientation networks. Run KiCad ERC before claiming electrical verification.

## Sources
- ASMedia ASM2464PD datasheet Rev 0.2 (unofficial copy exists online, deliberately not linked)
- ASMedia reference documents for the ASM2464PD (unofficial copy exists online, deliberately not linked)
- https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2
- https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf?inline
''')
# PDF with actual pin-to-net audit grouped by circuit, not a conceptual AI illustration
pdf=root/'Rev13_Mainboard_Schematic_Review_DRAFT.pdf'
c=canvas.Canvas(str(pdf),pagesize=landscape(A3));W,H=landscape(A3)
def start(title,subtitle):
 c.setFillColor(HexColor('#123e56'));c.setFont('Helvetica-Bold',18);c.drawString(36,H-45,title)
 c.setFont('Helvetica',10);c.setFillColor(HexColor('#496879'));c.drawString(36,H-64,subtitle)
 c.setStrokeColor(HexColor('#bdd0da'));c.line(36,H-75,W-36,H-75)
def footer():
 c.setFont('Helvetica',8);c.setFillColor(HexColor('#a52d2d'));c.drawString(36,23,'DRAFT / NOT FOR FABRICATION / NO KICAD ERC');c.showPage()
def table_page(title,subtitle,rows):
 start(title,subtitle)
 y=H-99;rowh=17
 for a,b,cc,dd in rows:
  if y<58:footer();start(title+' (continued)',subtitle);y=H-99
  c.setFillColor(HexColor('#f1f6f8') if int((H-99-y)/rowh)%2 else HexColor('#ffffff'));c.rect(36,y-5,W-72,rowh,fill=1,stroke=0)
  c.setFillColor(HexColor('#203d4c'));c.setFont('Helvetica',9)
  for x,t in zip([45,190,390,620],[a,b,cc,dd]):c.drawString(x,y,str(t)[:44])
  y-=rowh
 footer()
start('Rev 13.1 | ASM2464PD Mainboard - Electrical Schematic Review','KiCad source accompanies this report. Pin connections are proposed; schematic has NOT passed ERC.')
c.setFillColor(HexColor('#a52d2d'));c.setFont('Helvetica-Bold',13);c.drawString(36,H-108,'NOT A VERIFIED OR FABRICATION-READY SCHEMATIC')
body=[
'Exact bridge PCIe x4 ball assignments are taken from ASMedia ASM2464PD datasheet Rev 0.2, section 5.',
'The proposed J2 60-pin logical mapping comes from Rev 12 PCIE_PORT.md draft 2.',
'Type-C superspeed wiring, power regulators, ESD, clock load capacitors, reset and SPI strapping require completion.',
'The KiCad symbol intentionally omits NC balls and is NOT safe for PCB footprint association.',
'No KiCad executable is available here; ERC and PDF export directly from KiCad could not be run.',
'Framework enclosure: 30 x 32 x 6.8 mm, 26 x 30 x 0.8 mm nominal PCB; 2 mm extension measured by user.',
'Physical debug connector is accessible with lid removed; no hot-swap; 5V daughterboard supply is switched.',
]
c.setFont('Helvetica',11);c.setFillColor(HexColor('#213e4d'))
for i,s in enumerate(body):c.drawString(44,H-146-28*i,s)
c.setFont('Helvetica-Bold',12);c.drawString(44,H-380,'Documented electrical domains')
for i,s in enumerate(['VCCH: 3.3 V nominal, 3.0-3.6 V operating range','VCCL: 1.8 V nominal, 1.7-1.9 V operating range','VDD: 1.05 V nominal, 1.0-1.1 V operating range','REXT: 12.1 kohm +/-1% (datasheet); load capacitors and rail sequencing not implemented']):c.drawString(55,H-410-23*i,s)
footer()
# Reviewable vector schematic page showing the actual proposed named nets
start('Sheet 0 | PCIe electrical connection drawing','Data-derived pin-to-pin connections, not a KiCad-rendered sheet; J2 connector is provisional.')
c.setFont('Helvetica-Bold',12);c.setFillColor(HexColor('#163e55'))
c.drawString(68,H-115,'U1 ASM2464PD / physical BGA ball')
c.drawString(670,H-115,'J2 60-pin / proposed position')
c.setStrokeColor(HexColor('#39667a'))
c.rect(62,100,315,H-230,stroke=1,fill=0)
c.rect(658,100,350,H-230,stroke=1,fill=0)
for idx,n in enumerate([f'{d}{p}{i}' for i in range(4) for d,p in [('PTX','P'),('PTX','N'),('PRX','P'),('PRX','N')]]+['REFCLKP0','REFCLKN0','PERST0#']):
 if n not in bridge:continue
 net=mapped[n]
 jpin=next((i for i,v in j2map.items() if v==net),None)
 if jpin is None:continue
 y=H-153-23*idx
 c.setFont('Helvetica',9);c.setFillColor(HexColor('#203d4c'))
 c.drawString(78,y,f'{n}  ({bridge[n]})')
 c.drawString(680,y,f'Pin {jpin}: {net}')
 c.setStrokeColor(HexColor('#146b85'));c.line(375,y+3,658,y+3)
 c.setFillColor(HexColor('#146b85'));c.circle(375,y+3,2,fill=1,stroke=0);c.circle(658,y+3,2,fill=1,stroke=0)
c.setFillColor(HexColor('#a52d2d'));c.setFont('Helvetica',9)
c.drawString(60,70,'Logical connections only. No series capacitors, protection, connector mirroring or impedance constraints shown.')
footer()

# all 4 PCIe lanes exact ball mapping table
pcierows=[]
for lane in range(4):
 for name in [f'PTXP{lane}',f'PTXN{lane}',f'PRXP{lane}',f'PRXN{lane}']:
  pcierows.append(('U1 ASM2464PD',name,bridge[name],mapped[name]))
for name in ['REFCLKP0','REFCLKN0','PERST0#']:pcierows.append(('U1 ASM2464PD',name,bridge[name],mapped[name]))
table_page('Sheet A | PCIe x4 and reset','U1 ball number and J2 net name; lanes 2 and 3 reserved for future daughterboards',pcierows)
# USB, clock, flash, debug
names=['UTXP0','UTXN0','URXP0','URXN0','UTXP1','UTXN1','URXP1','URXN1','UDP','UDM','CC1','CC2','SBU1','SBU2','VBUS','XI','XO','REXT','SPI_CS#','SPI_CLK','SPI_DO','SPI_DI','UART_TX','UART_RX','I2C_CLK_P','I2C_DATA_P','RST#']
table_page('Sheet B | USB4, firmware and service','Bridge ball map from Rev 0.2; USB4-to-plug crossover and reset network remain OPEN', [('U1 ASM2464PD',n,bridge[n],mapped.get(n,'OPEN')) for n in names])
# J2 rows
rows=[('J2 proposed',f'Pin {i}',port[i],j2map[i]) for i in range(1,61)]
table_page('Sheet C | 60-pin daughterboard port','Logical Rev12 map only: connector family, pin mirroring, impedance and power return are NOT verified',rows)
start('Sheet D | Power and design completion gates','These are required for a valid electrical schematic and manufacturing release.')
gates=[
('BLOCKER','273-ball package audit','Reconcile omitted NC balls and package footprint; validate all 273 physical positions.'),
('BLOCKER','Power regulators','Select real 3.3V, 1.8V, 1.05V ICs and prove sequencing, feedback and bypass.'),
('BLOCKER','USB4 Type-C routing','Verify plug pin mapping, polarity, AC coupling, ESD and reference-design constraints.'),
('BLOCKER','60-pin flex interface','Select exact connector/cable, mirrored mapping, return path, SI loss budget.'),
('BLOCKER','KiCad ERC','Run KiCad on completed connected schematic, clear errors and review warnings.'),
('BLOCKER','Firmware','Bench test generic non-NVMe GW5AT PCIe endpoint enumeration at Gen3 x2.'),
('RISK','Power budget','Check negotiated 5V current, bridge peak, regulator efficiency and flex contact derating.'),
('RISK','Mechanical','Verify 26x30x0.8 mm board, debug header access and 2mm downward extension.'),
]
y=H-115
for pri,title,desc in gates:
 c.setFillColor(HexColor('#a52d2d') if pri=='BLOCKER' else HexColor('#b27522'));c.setFont('Helvetica-Bold',10);c.drawString(45,y,pri)
 c.setFillColor(HexColor('#163e55'));c.drawString(145,y,title)
 c.setFont('Helvetica',9);c.drawString(325,y,desc[:90]);y-=48
c.setFont('Helvetica',9);c.setFillColor(HexColor('#526b78'));c.drawString(45,68,'Sources: ASMedia ASM2464PD Rev 0.2 sections 4-6; Rev12 PCIE_PORT.md; Molex 105444 drawing; Framework OpenSCAD.')
footer();c.save()
# put PDF alongside project in ZIP too
import shutil
shutil.copy2(pdf,out/pdf.name)
with zipfile.ZipFile(root/'Rev13_Mainboard_KiCad_Schematic_DRAFT.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in out.iterdir():z.write(p,p.name)
print('OUTPUT',pdf,root/'Rev13_Mainboard_KiCad_Schematic_DRAFT.zip', 'symbol ball count',len(pinlist))
