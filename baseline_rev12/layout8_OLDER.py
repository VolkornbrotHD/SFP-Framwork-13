# Placement study. Card coordinates (mm): x 0..30, y 0 = laptop face, +y toward USB-C.
# Sizes marked * are ASSUMED placeholders; replace with real footprints.
import csv, sys, itertools
O=sys.argv[1]
MAIN=[(2,1.6),(28,1.6),(28,26.9),(27.4,26.9),(27.4,30.5),(19.7,30.5),(19.7,28.5),(10.3,28.5),(10.3,30.5),(2.6,30.5),(2.6,26.9),(2,26.9)]
CAGE=[(1.3,-49),(28.7,-49),(28.7,-1.5),(25,-1.5),(25,7.5),(5,7.5),(5,-1.5),(1.3,-1.5)]
# board, ref, side, x, y, w, h, description
P=[
("main","J2","bottom",7.2,2.4,15.6,3.6,"PCIe base port: 60p receptacle, DF40 class, 1.5 mm*"),
("cage","U2","bottom",10.5,-18,9,9,"RTL8127ATF (9x9*)"),
("cage","Y2","bottom",21,-15,3.2,2.5,"NIC crystal*"),
("cage","PS2","top",1.6,-37,5.6,11,"NIC regulators + inductor*"),
("main","PS1","bottom",3,18.2,6.5,8,"Bridge regulators + inductor*"),
("main","U1","top",10,12,10,10,"ASM2464PDX (10x10)"),
("main","Y1","top",22,12,3.2,2.5,"Bridge crystal*"),
("main","U3","top",21,17,5,4,"SPI flash*"),
("main","J1","top",10.5,22.8,9,5.7,"USB-C plug Molex 105444 pads*"),
("cage","P2","top",7.2,2.4,15.6,3.6,"60p header, mates J2*"),
("cage","J3","top",9,-13,12,10,"SFP+ 20p host connector, Molex 74441*"),
("cage","PS3","top",1.6,-24,5.6,11,"3.3 V buck + inductor*"),
("cage","U11","top",2,-11,4,4,"Module load switch*"),
("cage","U12","top",22.8,-16,5,5,"MCU, max 5x5*"),
("main","U13","top",3,12,5,5,"USB 2.0 hub, max 5x5*"),
("main","U4","top",3.5,18,4,4,"Daughterboard 5 V load switch*"),
("cage","U15","top",23,-30,3,3,"Board ID EEPROM*"),
("cage","U14","top",23,-9,4,4,"UART analogue switch*"),
]
CG=(7.45,-50.2,15.1,49.0)   # cage footprint; J3 sits inside it
def hit(a,b): return a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]
bad=[(a[1],b[1]) for a,b in itertools.combinations(P,2) if a[0]==b[0] and a[2]==b[2] and hit(a[3:7],b[3:7])]
bad+=[(p[1],"cage") for p in P if p[0]=="cage" and p[2]=="top" and p[1]!="J3" and hit(p[3:7],CG)]
print("collisions:",bad)
with open(O+"/placement.csv","w") as f:
    w=csv.writer(f); w.writerow("board ref side x y width height description".split()); w.writerows(P)
S=9
def svg():
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{S*130}" height="{S*85}" font-family="sans-serif" font-size="12"><rect width="100%" height="100%" fill="white"/>']
    for i,(bd,side,title) in enumerate([("main","top","Main board, top"),("main","bottom","Main board, bottom (seen from top)"),("cage","top","Daughterboard, top"),("cage","bottom","Daughterboard, bottom")]):
        ox=S*(2+i*32); Y=lambda y:S*(y+52)
        poly=MAIN if bd=="main" else CAGE
        out.append(f'<text x="{ox}" y="20" font-size="14">{title}</text><polygon points="'+" ".join(f"{ox+S*x},{Y(y)}" for x,y in poly)+'" fill="#cfe8cf" stroke="black"/>')
        if bd=="cage": out.append(f'<rect x="{ox+S*CG[0]}" y="{Y(CG[1])}" width="{S*CG[2]}" height="{S*CG[3]}" fill="none" stroke="gray" stroke-dasharray="5"/>')
        for p in P:
            if p[0]==bd and p[2]==side:
                _,r,_,x,y,w,h,_d=p
                out.append(f'<rect x="{ox+S*x}" y="{Y(y)}" width="{S*w}" height="{S*h}" fill="#ddd" stroke="black"/><text x="{ox+S*(x+w/2)}" y="{Y(y+h/2)+4}" text-anchor="middle">{r}</text>')
    open(O+"/layout.svg","w").write("".join(out)+"</svg>")
svg()
def kicad(bd,poly,t):
    L=['(kicad_pcb (version 20211014) (generator pcbnew)',f' (general (thickness {t}))',' (paper "A4")',
       ' (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (40 "Dwgs.User" user) (44 "Edge.Cuts" user))']
    T=lambda x,y:f"{100+x} {100+y}"
    for a,b in zip(poly,poly[1:]+poly[:1]):
        L.append(f' (gr_line (start {T(*a)}) (end {T(*b)}) (layer "Edge.Cuts") (width 0.05))')
    for p in P:
        if p[0]==bd:
            _,r,side,x,y,w,h,_d=p
            L.append(f' (gr_rect (start {T(x,y)}) (end {T(x+w,y+h)}) (layer "Dwgs.User") (width 0.1) (fill none))')
            L.append(f' (gr_text "{r} {side}" (at {T(x+w/2,y+h/2)}) (layer "Dwgs.User") (effects (font (size 0.8 0.8) (thickness 0.1))))')
    open(f"{O}/{bd}_board.kicad_pcb","w").write("\n".join(L)+"\n)\n")
kicad("main",MAIN,0.8); kicad("cage",CAGE,1.57)
