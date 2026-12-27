"""First placement of the FPGA daughterboard, no wiring. OVERWRITES ../daughterboard/Rev13_Daughterboard.kicad_pcb.
F = top (cage side, faces the outer lid), B = underside (faces the mainboard)."""
import sys,re
from board_tools import *
OUT=ROOT+'/daughterboard/Rev13_Daughterboard.kicad_pcb'
E=1.5;yf=-44.6
OUTL=[(1.3+E,yf),(28.7-E,yf),(28.7,yf+E),(28.7,-5.9-E),(28.7-E,-5.9),(23.7,-5.9),(23.7,-1.3),(6.3,-1.3),(6.3,-5.9),(1.3+E,-5.9),(1.3,-5.9-E),(1.3,yf+E)]
s=Layout(ROOT+'/daughterboard/Rev13_Daughterboard.net',{'Rev13DB':ROOT+'/daughterboard/Rev13DB.pretty'},OUTL,1.6,8)
SCREWS=[(3.6,-42.2),(26.4,-42.2),(3.6,-8.3),(26.4,-8.3)]
for i,(x,y) in enumerate(SCREWS):
    s.hole('H%d'%(i+1),x,y,2.2);s.keepout('F',x-2.2,y-2.2,x+2.2,y+2.2,why='screw head')
# top: nothing under the cage (HCTL drawing, 42.3 x 16.25 mm)
s.keepout('F',15-8.125,yf-1,15+8.125,-1,why='cage')
# underside: tub ledges and screw blocks, heat block, then height above the tongue and the rest
for x0,y0,x1,y1 in ((1,yf-1,2.45,-5.5),(27.55,yf-1,29,-5.5),(1,yf-1,6.2,-39.6),(23.8,yf-1,29,-39.6),(1,-10.9,6.2,-5.5),(23.8,-10.9,29,-5.5)):s.keepout('B',x0,y0,x1,y1,why='tub support')
s.keepout('B',10.9,-29.6,19.1,-21.4,.0,'heat block')
s.keepout('B',10.9,-21.4,19.1,-19.2,1.9,'raised strip')
s.keepout('B',8.8,-19.6,21.2,0,1.2,'mainboard tongue')
s.keepout('B',0,-50,30,0,3.1,'tub floor')
POSTS=[(15+o,-3+d) for d,o in [(-37.1,-7.125),(-37.1,1.45),(-32.1,7.125),(-27.1,-7.125),(-22.1,7.125),(-17.1,-7.125),(-17.1,-1.45),(-17.1,3.95),(-14.3,-7.125),(-14.3,7.125),(-12.1,7.125),(-9.6,-7.125),(-9.6,7.125),(-7.1,-7.125),(-4.6,-7.125),(-4.6,7.125),(-2.1,7.125),(0,-4.8),(0,0),(0,4.8)]]
for x,y in POSTS:s.keepout('B',x-.95,y-.95,x+.95,y+.95,why='cage leg')
for x in (10.2,19.8):s.keepout('B',x-1.05,-10.25,x+1.05,-8.15,why='connector peg')
s.nocourt=('J3',)
# a ring around the FPGA is reserved for the small capacitors
s.ring=[('B',9.0,-30.75,21.2,-19.4,'0201')]
s.half={'U2':4.3}   # small capacitors may come closer than the usual 0.5 mm courtyard
# fixed parts
s.put('J3',15,-3,90,'F');s.put('U2',15,-25.5,0,'B');s.put('P2',15,-11.55,90,'B')
def pin1low(r):
    a=s.padpos(r,'1')[0];b=s.padpos(r,'59')[0];return a[1]<b[1]
if not pin1low('P2'):s.put('P2',15,-11.55,270,'B')
s.put('J4',4.2,-34.9,270,'F')
# FPGA: row A (transceivers) towards the connector
best=max((0,90,180,270),key=lambda r:(s.put('U2',15,-25.5,r,'B'),s.padpos('U2','A7')[0][1])[1]);s.put('U2',15,-25.5,best,'B')
s.target={};T=s.target
def near(ref,*t):T.setdefault(ref,[]).extend(t)
gndU2=[('U2',k) for k,v in s.parts['U2'].net.items() if v=='GND']
def caps(refs,ic,pins,w=3.,gw=.4):
    pins=pins.split();g=[(ic,k) for k,v in s.parts[ic].net.items() if v=='GND']
    for i,c in enumerate(refs.split()):
        near(c,('1',[(ic,pins[i%len(pins)])],w),('2',g,gw))
def balls(net):return ' '.join(k for k,v in s.parts['U2'].net.items() if v==net)
C=lambda a,b:' '.join('C%d'%i for i in range(a,b+1))
caps(C(19,26),'U2',balls('+0V93'));caps(C(28,31),'U2',balls('VDDA_0V92'));caps('C33','U2',balls('VDDT_0V92'));caps('C35 C36','U2',balls('VDDAM_0V92'))
caps('C38 C39','U2',balls('VDDH_1V8'));caps('C41','U2',balls('VDDXM_1V8'));caps('C43','U2',balls('VDD12M_1V2'));caps(C(45,47),'U2',balls('VCCX_3V3'));caps(C(49,53),'U2',balls('DB_3V3'));caps('C55','U2',balls('+1V2'))
for c,n in (('C17','+0V93'),('C18','+0V93'),('C27','VDDA_0V92'),('C32','VDDT_0V92'),('C34','VDDAM_0V92'),('C37','VDDH_1V8'),('C40','VDDXM_1V8'),('C42','VDD12M_1V2'),('C44','VCCX_3V3'),('C48','DB_3V3'),('C54','+1V2')):near(c,('1',[('U2',b) for b in balls(n).split()],.8))
caps('C8 C7','P2','53 53',.8,.3);caps('C10 C9','P2','50 50',.8,.3);caps('C15 C16','U3','8 8')
caps('C12 C11','Y2','6 6');caps('C57 C56','U21','4 4',3);caps('C61 C60','U20','4 4',3);caps('C71 C70','U22','4 4',3);caps('C65','U23','1',3);caps('C66','U23','4');caps('C67','U23','9',3);caps('C64','U23','7')
caps('C68','U24','1',3);caps('C69','U24','5',3);caps('C74','U25','4');caps('C89','U13','8',3);caps('C90','U12','38',1)
caps(C(76,83),'U12','1 10 22 33 42 49 43 48',2,.2);caps('C75','U12','44',1,.2);caps('C84 C85 C86','U12','45 23 50',2.5,.2)
for c,l,g in (('C58','L1','U21'),('C59','L1','U21'),('C62','L2','U20'),('C63','L2','U20'),('C72','L3','U22'),('C73','L3','U22')):near(c,('1',[(l,'2')],2.),('2',[(g,'2')],1.))
for c,p in (('C91','16'),('C92','16'),('C93','15'),('C94','15')):near(c,('1',[('J3',p)],1.5))
near('C87',('1',[('Y1','1')],2));near('C88',('1',[('Y1','3')],2))
near('U12',(None,[(15,-35)],3.));near('U21',(None,[(23,-20)],.3))
near('U3',(None,[(5.4,-25.5)],2.))
HS=re.compile(r'^(PCIE_|TX\d|RX\d|REFCLK|SFP_RD|SFP_TD|SFP_REFCLK|OSC_OUT)')
RAIL={'DB_3V3':.12,'DB_5V':.25,'+0V93':.5,'+0V92':.4,'+1V2':.4,'+1V8':.25,'SFP_3V3':.4,'SFP_3V3_RAW':1.,'DVDD_1V1':.4}
def weight(net,ref):
    if net=='GND':return 0
    if net in RAIL:return RAIL[net]*(0.2 if ref[0]=='C' and ref in T else 1)
    if net.endswith('_SW'):return 4
    if net.endswith('_FB') or net=='LDO_SS':return 2
    if HS.match(net):return 2.5
    if net.startswith(('CFG_','QSPI_','XTAL')):return 1.
    if net.startswith(('VDD','VCCX')):return .6
    if net.startswith('SFP_VCC'):return 1.
    if net.startswith('USB_D'):return .6
    return .22
s.weight=weight;s.defside='BF'
# each switching regulator stays on one side with its coil and capacitors
POWER='U20 U21 U22 U23 U24 U25 L1 L2 L3 R26 R18 R19 R20 R21 R22 R23 R24 R25 C56 C57 C58 C59 C60 C61 C62 C63 C64 C65 C66 C67 C68 C69 C70 C71 C72 C73 C74'.split()
for r in POWER:s.side[r]='F'
for r in s.parts:
    if r.startswith('TP'):s.side[r]='F' if r in ('TP13','TP14','TP15') else 'FB'
for r in ('U24','C68','C69'):s.side[r]='B'
for r in ('C62','C67','C64'):s.side[r]='FB'
for r in T:
    if r[0]=='C' and r not in s.side:s.side[r]='B'
s.gap=.1
near('U23',(None,[(25.5,-33)],.8));near('U24',(None,[(24,-20)],.5));near('U22',(None,[(5,-15)],.8));near('U25',(None,[(5,-27)],.5))
near('Y2',('4',[('U2','C10')],2.),('5',[('U2','B10')],2.))
near('U13',('6',[('U12','52')],1.))
P=s.parts
ics='U12 U3 Y2 U21 L1 U20 L2 U22 L3 R26 U25 U23 U24 U13 Y1'.split()
caps_hf=['C5','C6','C13','C14','C1','C2','C3','C4']+[c for c in P if c[0]=='C' and c in T and '0201' in P[c].fpn]
rest=sorted((r for r in P if not P[r].fixed and r not in ics and r not in caps_hf),key=lambda r:r.startswith('TP'))
big=[r for r in rest if '0603' in P[r].fpn or '1008' in P[r].fpn];rest=big+[r for r in rest if r not in big]
if __name__=='__main__':
    s.auto(ics+['C62','C63','C67','C59','TP13','TP14','TP15']+caps_hf+[r for r in rest if r not in ('C62','C63','C67','C59','TP13','TP14','TP15')],passes=int(sys.argv[1]) if len(sys.argv)>1 else 6);s.save(OUT)
    for r in ics:print(r,P[r].pos)
