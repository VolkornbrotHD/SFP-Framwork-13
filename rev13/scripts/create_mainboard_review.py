from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from pathlib import Path
import csv,os
p=Path('/mnt/data/Rev13_Mainboard_Design_Review.pdf')
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='TitleX',parent=styles['Title'],fontSize=19,leading=23,textColor=colors.HexColor('#143A54'),spaceAfter=10));styles.add(ParagraphStyle(name='SectionX',parent=styles['Heading2'],fontSize=12,leading=15,textColor=colors.HexColor('#14617A'),spaceBefore=10,spaceAfter=6));styles.add(ParagraphStyle(name='BodyX',parent=styles['BodyText'],fontSize=9,leading=13,spaceAfter=7));styles.add(ParagraphStyle(name='SmallX',parent=styles['BodyText'],fontSize=7.5,leading=10));
D=SimpleDocTemplate(str(p),pagesize=(210*mm,297*mm),leftMargin=17*mm,rightMargin=17*mm,topMargin=16*mm,bottomMargin=16*mm)
story=[]
def P(t,style='BodyX'):story.append(Paragraph(t,styles[style]))
def T(rows,widths):
 t=Table([[Paragraph(str(v),styles['SmallX']) for v in r] for r in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dceaf0')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f7f8')]),('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#d3dfe5')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),7)]));story.append(t)
P('Framework SFP+ Expansion Card | Rev 13','TitleX')
P('<b>ASM2464PD main-board design review</b> &nbsp; | &nbsp; 26 December 2026 &nbsp; | &nbsp; Electrical concept, not fabrication release')
P('<b>Engineering status:</b> This PDF documents the current main-board architecture, proposed pin assignments, physical envelope, and unresolved design gates. A fully connected KiCad schematic, verified footprints, routed copper, ERC/DRC and signal-integrity simulations have <b>not</b> been completed. Do not order PCB fabrication from this document.')
P('1. System architecture','SectionX')
# generated visual already exists in /mnt/data maybe locate
assets=list(Path('/mnt/data').glob('*.png'))
print('images',assets)
# use existing generated asset if found, otherwise text only
img=next((x for x in assets if 'standalone' in x.name or 'professio' in x.name),None)
if img:
 from PIL import Image as PILImage
 im=PILImage.open(img); w,h=im.size
 story.append(Image(str(img),width=175*mm,height=175*mm*h/w))
else:
 P('USB-C plug -> ASM2464PD -> 60-pin flexible daughterboard interconnect -> GW5AT-15 -> SFP+. Auxiliary: 25 MHz crystal, SPI flash, power regulators, switched daughterboard 5 V, physical debug connector.')
P('The main board provides four PCIe lanes at the proposed port. The first GW5AT-15 daughterboard is expected to use PCIe Gen3 x2 only. USB4/PCIe compatibility and firmware behavior still require testing.')
P('2. Frozen mechanical requirements','SectionX')
T([['Item','Design basis / evidence'],['In-slot enclosure','30.0 x 32.0 mm; official Framework OpenSCAD base'],['Nominal enclosure height','6.8 mm, with user-measured 2.0 mm downward extension: 8.8 mm design envelope'],['Main PCB','26.0 x 30.0 x 0.8 mm standard Framework CAD nominal; final outline has plug notches'],['Thermal','ASM2464PD on underside, thermal path to aluminium tub; gap and pad compression open'],['Service','Physical debug connector accessible with top lid removed, no access needed closed'],['Interconnect','60-pin flex proposal; real connector and bend radius not yet selected']], [44*mm,132*mm])
story.append(PageBreak())
P('3. Proposed functional component schedule','SectionX')
T([['Ref','Function','Status'],['U1','ASMedia ASM2464PD, FCCSP-273 10 x 10 mm','Identified; verify full ball mapping'],['J1','Molex 105444-series USB-C PCB plug','Series identified; choose exact order code'],['J2','60-pin flex interface','Proposed only; exact mating pair open'],['Y1','25 MHz bridge crystal','Frequency established; part/load capacitors open'],['U3','SPI NOR firmware storage','Part and firmware compatibility open'],['PS1','Bridge VCCH / VCCL / VDD regulators','Topology and components open'],['U4','Switched 5 V daughterboard supply','Load switch selection and sequencing open'],['JDBG','Physical service debug connector','Part, pins and voltage open']], [20*mm,91*mm,65*mm])
story.append(PageBreak())
P('4. Main-board electrical interface plan','TitleX')
P('The following signals are copied from the Rev 12 <b>PCIE_PORT.md draft 2</b>. This is a logical port proposal, <b>not</b> a validated connector pinout. Pair order and polarity must be checked against actual mating geometry and SI constraints.')
# actual parsed mapping
lines=Path('/mnt/data/PCIE_PORT.md').read_text().splitlines();pins={}
for line in lines:
 c=[v.strip() for v in line.strip().strip('|').split('|')]
 if len(c)==4 and c[0].isdigit() and c[2].isdigit():pins[int(c[0])]=c[1];pins[int(c[2])]=c[3]
assert len(pins)==60
pairs=[]
for i in range(1,61,2):pairs.append([str(i),pins[i],str(i+1),pins[i+1]])
T([['Pin','Signal','Pin','Signal']]+pairs,[18*mm,70*mm,18*mm,70*mm])
P('Port direction convention: TX means bridge-to-daughterboard. Lane 2/3 remain available for future daughterboards. All 5 V and ground pins require a real power-return and derating analysis.')
story.append(PageBreak())
P('5. Electrical design gates','TitleX')
T([['Priority','Gate','Pass evidence needed'],['BLOCKER','ASM2464PD pin and rail schematic','Cross-check 273-ball map against datasheet Rev 0.2 and at least one reference schematic; verified voltage domains, sequencing, bypass and reset'],['BLOCKER','USB4/PCIe firmware','Bench proof that selected ASM2464PD firmware enumerates the GW5AT PCIe endpoint (non-NVMe) and trains Gen3 x2'],['BLOCKER','Physical 60-pin flex','Exact connector order codes, mating orientation, mirrored pin map, controlled impedance and insertion-loss review'],['BLOCKER','Real PCB layout','KiCad connected schematic, ERC, complete footprints, 0.8 mm stack-up, routed USB4/PCIe with SI review and DRC'],['RISK','Power budget','USB-C negotiated current, controller peak power, regulator efficiencies, daughterboard peak load and connector contact derating'],['RISK','Mechanical and cooling','3D model: debug insertion with lid off, USB-C plug fit, aluminium thermal interface and underside 2 mm clearance']], [23*mm,55*mm,98*mm])
P('6. Confirmed versus assumed','SectionX')
P('<b>Verified in source documents:</b> Framework OpenSCAD gives enclosure 30 x 32 x 6.8 mm, typical PCB 26 x 30 x 0.8 mm. JLCPCB identifies ASM2464PD FCCSP-273 10 x 10 mm with X-ray assembly requirement. Publicly mirrored ASM2464PD Rev 0.2 datasheet includes a pinout diagram and pin descriptions.')
P('<b>User-measured:</b> 2 mm underside extension clears the specific laptop. This does not by itself verify component or cable clearances.')
P('<b>Assumed for design continuation:</b> 5 V USB-C input, GW5AT simultaneous PCIe x2 + 10G operation, 60-pin flex channel suitability, and ASM2464PD non-NVMe endpoint compatibility. None are yet proven for this implementation.')
P('7. References','SectionX')
for s in [
 'FrameworkComputer/ExpansionCards, Mechanical/OpenSCAD/ExpansionCard.scad: https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad',
 'ASMedia ASM2464PD Datasheet Rev 0.2, pinout section 4 and pin description section 5: https://egpu.io/wp-content/uploads/wpforo/attachments/160145/15128-ASM2464PDData-SheetR02-2.pdf',
 'JLCPCB C7509569: https://jlcpcb.com/partdetail/Asmedia-ASM2464PD/C7509569',
 'Openchips ASM2464PD Altium reference: https://github.com/openchips/ASM2464PD-USB4-to-PCIe4-M.2',
 'Canmi21 ASM2464PD board: https://github.com/canmi21/ASM2464PD',
 'Experimental KiCad project: https://github.com/a-little-wifi/ASM2464PD-test',
 'Firmware research: https://github.com/tinygrad/asm2464pd-firmware']:
 P(s,'SmallX')
P('<b>Visual in this file was generated with Microsoft Copilot.</b> The architecture illustration is conceptual and not a verified electrical schematic.','SmallX')
def foot(c,doc):
 c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#526b78'));c.drawString(17*mm,10*mm,'Rev 13 / engineering review / not for fabrication');c.drawRightString(193*mm,10*mm,str(doc.page))
D.build(story,onFirstPage=foot,onLaterPages=foot)
print('OUTPUT',p,p.stat().st_size)
