import subprocess,re,csv,itertools,cairosvg
O='/mnt/user-data/outputs/sfp-card-rev12/'
BZ=-1+0.7+1.2
# daughterboard, card coordinates: ref, side, x, y, w, h, height
D=[("U2","bottom",11,-22,8,8,1.2),("P2","bottom",7.2,-5.8,15.6,3.6,1.5),("Y2","bottom",17,-28,3.2,2.5,1),
("U3","bottom",10,-31,5,4,.8),("U12","bottom",11.5,-42,7,7,.9),
("U11","top",1.6,-48,5.4,4,1),("U21","top",1.6,-43,5.6,15,3),("U20","top",1.6,-27,5.6,18,3),
("J4","top",23,-48,5,12,3),("U22","top",23,-35,5,4,1),("U23","top",23.2,-30,4,4,1),("U15","top",23.7,-25,3,3,1),("U14","top",23.2,-21,4,4,1),("J3","top",9,-13,12,10,5)]
def hit(a,b): return a[2]<b[2]+b[4] and b[2]<a[2]+a[4] and a[3]<b[3]+b[5] and b[3]<a[3]+a[5]
print("part overlaps:",[(a[0],b[0]) for a,b in itertools.combinations(D,2) if a[1]==b[1] and hit(a,b)]+[(p[0],"cage") for p in D if p[1]=="top" and p[0]!="J3" and hit(p,("","",7.45,-50.2,15.1,49))])
B={"daughter":[(1.3,-49,BZ,27.4,47.5,1.57),(7.45,-50.2,BZ+1.57,15.1,49,9.75)]+[(x,y,BZ+1.57 if s=="top" else BZ-z,w,h,z) for r,s,x,y,w,h,z in D],
 "main":[(2,1.6,3.05,26,25.3,.8),(2.6,26.9,3.05,24.8,1.6,.8),(2.6,28.5,3.05,7.7,2,.8),(19.7,28.5,3.05,7.7,2,.8),(10,12,1.85,10,10,1.2),(3,18.2,.05,6.5,8,3),(7.2,2.4,1.55,15.6,3.6,1.5)]}
def u(bx,up=0): return "union(){"+"".join(f"translate([{x},{y},{z}]) cube([{w},{d},{h+up}]);" for x,y,z,w,d,h in bx)+"}"
def part(p):
    r=subprocess.run(['openscad','-D',f'part="{p}"','-o',O+p+'.stl','sfp_card_rev12.scad'],capture_output=True,text=True)
    print(p,[l.strip() for l in r.stderr.splitlines() if re.search('Volumes|WARN|ERR',l)]); return f'import("{O}{p}.stl");'
def inter(a,b):
    open('t.scad','w').write(f'intersection(){{ {a} {b} }}\n')
    r=subprocess.run(['openscad','-o','t.stl','t.scad'],capture_output=True,text=True)
    if 'empty' in r.stderr: return 0.0
    if r.returncode: raise SystemExit(r.stderr)
    t=[tuple(map(float,m)) for m in re.findall(r'vertex (\S+) (\S+) (\S+)',open('t.stl').read())]
    return round(abs(sum(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]) for a,b,c in zip(t[::3],t[1::3],t[2::3]))/6),2)
T,C,L=part("tub"),part("card_lid"),part("top_lid")
for n,bx in B.items():
    print(n,"vs tub",inter(T,u(bx)),"| lowering in",inter(T,u(bx,30)),"| vs lids",inter(C+L if False else "union(){"+C+L+"}",u(bx)))
print("tub vs lids",inter(T,"union(){"+C+L+"}"),"| outer height",round(BZ+1.57+10.05+1.2+2,2))
# drawing
S=9; s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{S*68}" height="{S*56}" font-family="sans-serif" font-size="12"><rect width="100%" height="100%" fill="white"/>']
for i,side in enumerate(["top","bottom"]):
    ox=S*(2+i*34); Y=lambda y:S*(y+52)
    s.append(f'<text x="{ox+S*2}" y="14">Daughterboard {side} (seen from above)</text><rect x="{ox+S*1.3}" y="{Y(-49)}" width="{S*27.4}" height="{S*47.5}" fill="#cfe8cf" stroke="black"/><rect x="{ox+S*7.45}" y="{Y(-50.2)}" width="{S*15.1}" height="{S*49}" fill="none" stroke="gray" stroke-dasharray="6"/>')
    for r,sd,x,y,w,h,z in D:
        if sd==side: s.append(f'<rect x="{ox+S*x}" y="{Y(y)}" width="{S*w}" height="{S*h}" fill="#ddd" stroke="black"/><text x="{ox+S*(x+w/2)}" y="{Y(y+h/2)+4}" text-anchor="middle">{r}</text>')
cairosvg.svg2png(bytestring=("".join(s)+"</svg>").encode(),write_to=O+'layout.png')
w=csv.writer(open(O+'placement.csv','w')); w.writerow("ref side x y width depth height".split()); w.writerows(D)
