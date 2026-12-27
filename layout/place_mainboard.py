"""Placement of the mainboard, no wiring. WRITES ../rev13_2/Rev13_Mainboard.kicad_pcb anew: parts already on it keep their place and new
parts are added, but tracks and anything else drawn by hand are lost. "place_mainboard.py 6 .1 --fresh" places everything again.
F = top (faces the card lid and the daughterboard), B = underside (heat block)."""
import sys,re
from board_tools import *
OUT=ROOT+'/rev13_2/Rev13_Mainboard.kicad_pcb'
E=1.5;yt=-19.4;y0=1.6;ys=28.5
OUTL=[(2+E,y0),(9,y0),(9,yt+E),(9+E,yt),(21-E,yt),(21,yt+E),(21,y0),(28-E,y0),(28,y0+E),(28,26.9-E),(28-E,26.9),(23.9,26.9),(23.9,30.4-E),(23.9-E,30.4),(19.7,30.4),(19.7,ys),
 (18.05,ys),(18.05,ys+.96),(11.95,ys+.96),(11.95,ys),(10.3,ys),(10.3,30.4),(6.1+E,30.4),(6.1,30.4-E),(6.1,26.9),(2+E,26.9),(2,26.9-E),(2,y0+E)]
s=Layout(ROOT+'/rev13_2/Rev13_Mainboard.net',{'Rev13':ROOT+'/rev13_2/Rev13.pretty'},OUTL,.8,8)
SCREWS=[(4.1,14.5),(25.9,8.5),(25.9,23.8)]
for i,(x,y) in enumerate(SCREWS):
    s.hole('H%d'%(i+1),x,y,2.2);s.keepout('F',x-2.4,y-2.4,x+2.4,y+2.4,why='screw head')
for i,x in enumerate((10.2,15,19.8)):s.hole('H%d'%(i+4),x,-3,1.9)
# only J2 on the tongue
s.keepout('FB',8,-25,22,1.65,why='tongue')
s.keepout('F',0,-30,30,40,1.4,'card lid')
for x0,y0_,x1,y1 in ((1,7.9,3.25,22.1),(26.75,6.1,29,27.2),(1,11.9,6.6,17.1),(23.8,6.1,29,11),(24,21.3,29,27.2),(9.9,11.9,20.1,22.1)):s.keepout('B',x0,y0_,x1,y1,why='tub support')
s.keepout('B',0,26.9,30,31,1.4,'plug end floor')
s.keepout('FB',10.6,26.2,19.4,30,why='USB-C plug')
s.nocourt=()
s.put('J1',15,28.5,0,'F');s.put('J2',15,-11.55,90,'F')
if s.padpos('J2','1')[0][1]>s.padpos('J2','59')[0][1]:s.put('J2',15,-11.55,270,'F')
P=s.parts
def up(r):
    s.put('U1',15,17,r,'B');return s.padpos('U1','P1')[0][1]-s.padpos('U1','N21')[0][1]
s.put('U1',15,17,max((0,90,180,270),key=up),'B')
T=s.target
def near(ref,*t):T.setdefault(ref,[]).extend(t)
def caps(refs,ic,pins,w=2.,gw=.5):
    pins=pins.split();g=[(ic,k) for k,v in P[ic].net.items() if v=='GND']
    refs=refs.split()
    for i,c in enumerate(refs):near(c,('1',[(ic,pins[int(i*len(pins)/len(refs))])],w),('2',g,gw))
def balls(net):
    b=[k for k,v in P['U1'].net.items() if v==net];return ' '.join(sorted(b,key=lambda k:s.padpos('U1',k)[0]))
C=lambda a,b:' '.join('C%d'%i for i in range(a,b+1))
caps(C(1,11),'U1',balls('+1V05'));caps(C(15,18),'U1',balls('+1V05'));caps(C(12,14),'U1',balls('+1V05'),1.)
caps(C(19,22),'U1',balls('+3V3'));caps(C(25,28),'U1',balls('+3V3'));caps('C23 C24','U1',balls('+3V3'),1.)
caps(C(29,39),'U1',balls('+1V9'));caps(C(40,42),'U1',balls('+1V9'),1.);caps('C44','U1','H5');caps('C43','U1','H5',1.)
caps('C55 C56','J1','A4 A9',1.5);caps('C53','J1','A5');caps('C54','U1','G1')
caps('C57','U2','4',3);caps('C60','U3','4',3);caps('C63','U4','7',3);caps('C67','U5','5');caps('C66','U5','1');caps('C68','U1','H1',1)
for c,l,g in (('C58','L1','U2'),('C59','L1','U2'),('C61','L2','U3'),('C62','L2','U3'),('C64','L3','U4'),('C65','L3','U4')):near(c,('1',[(l,'2')],2.),('2',[(g,'2' if g!='U4' else '5')],1.))
near('J3',(None,[(24.3,16)],2))
# regulators at the daughterboard end, so that the USB4 pairs between plug and bridge stay clear
near('U4',(None,[(7.5,7.5)],2));near('U3',(None,[(20.5,8)],2));near('U2',(None,[(8.5,8)],2));near('U5',(None,[(20,3.5)],1.5));near('U6',(None,[(6.5,22)],2))
SW=dict(U2='B',L1='B',C57='B',C58='B',C59='B',R12='B',R13='B',U3='B',L2='B',C60='B',C61='B',C62='B',R14='B',R15='B',U4='F',L3='F',C63='F',C64='F',C65='F',R16='F',R17='F')
s.side.update(SW)
HS=re.compile(r'^(C?_?U[RT]X|PTX\d|TX\d|RX\d|REFCLK)')
RAIL={'VBUS_5V':.4,'+3V3':.3,'+1V9':.8,'+1V05':1.,'+3V3A':.5,'DB_5V':.4,'DB_3V3':.3}
def weight(net,ref):
    if net=='GND':return 0
    if net in RAIL:return RAIL[net]*(.15 if ref[0]=='C' and ref in T else 1)
    if net.endswith('_SW'):return 4
    if net.endswith('_FB'):return 2
    if HS.match(net):return 2.
    if net.startswith('XTAL'):return 1.5
    if net.startswith('FLASH_'):return .7
    return .4
s.weight=weight;s.defside='FB';s.sidepen=.3
s.gap=float(sys.argv[2]) if len(sys.argv)>2 else .1
ics='U4 L3 U3 L2 U2 L1 U5 U6 Y1 J3'.split()
hs=['C45','C47','C49','C51','C46','C48','C50','C52','D1','D2','D3','D4']+[c for c in P if c[0]=='C' and c in T and '0201' in P[c].fpn]+['C%d'%i for i in range(69,77)]
big=[c for c in P if '0603' in P[c].fpn]
rest=[r for r in P if not P[r].fixed and r not in ics+hs+big]
if __name__=='__main__':
    kept=[] if '--fresh' in sys.argv else s.keep_from(OUT);new=[r for r in ics+big+hs+rest if r not in kept]
    print(len(kept),'parts stay, to place:',' '.join(new))
    s.auto(new,passes=int(sys.argv[1]) if len(sys.argv)>1 else 6);s.save(OUT)
    for r in ics:print(r,P[r].pos and [round(v,1) if type(v)==float else v for v in P[r].pos])
