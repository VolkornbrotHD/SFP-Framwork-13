"""Trial 2: the Intel chip on an extended mainboard, under the FPGA board's place. Fit only: no schematic, no wiring.
Reads ../rev13_2/Rev13_Mainboard.kicad_pcb, never changes it, and writes Rev13_Intel_Trial.kicad_pcb here.
Run with /usr/bin/python3. Card coordinates as in ../layout: KiCad X = 100 + x, Y = 100 - y."""
import os,pcbnew
from fit_on_daughterboard import LEGS,PEGS
H=os.path.dirname(os.path.abspath(__file__));K='/usr/share/kicad/footprints/'
mm=pcbnew.FromMM;to=pcbnew.ToMM;V=lambda x,y:pcbnew.VECTOR2I(mm(100+x),mm(100-y))
ROWS=[c for c in 'ABCDEFGHJKLMNPRTUVWY']+['AA','AB','AC','AD']
BODY,PITCH,HIGH=25.05,1.0,2.755            # 82599 data sheet 331520-005, table 11-27 and figure 11-18, maximum
CX,CY=15.0,-24.2                           # chip centre
W2=2.5                                     # extra width on each side outside the laptop, 35 mm in total (Leia); 0 also fits, see README
XA,XB=1.3-W2,28.7+W2;BA,BB=6.4-W2,23.6+W2   # board edge, and its edge between the front screw blocks
# ------------------------------------------------------------ footprint
def footprint():
    o=['(footprint "FCBGA-576_25x25mm_P1.0mm" (version 20240108) (generator "trial") (layer "F.Cu") (descr "Intel 82599ES, fit trial") (attr smd)',
       '(property "Reference" "REF**" (at 0 -13.6 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))','(property "Value" "82599ES" (at 0 13.6 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    for l,h,w in (('F.Fab',BODY/2,.1),('F.CrtYd',BODY/2+.1,.05)):o.append('(fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill none) (layer "%s"))'%(-h,-h,h,h,w,l))
    for i,r in enumerate(ROWS):
        for c in range(24):o.append('(pad "%s%d" smd circle (at %g %g) (size 0.5 0.5) (layers "F.Cu" "F.Paste" "F.Mask"))'%(r,c+1,c-11.5,i-11.5))
    open(H+'/Trial.pretty/FCBGA-576_25x25mm_P1.0mm.kicad_mod','w').write('\n'.join(o)+'\n)\n')
# ------------------------------------------------------------ board
def main():
    footprint();b=pcbnew.LoadBoard(H+'/../rev13_2/Rev13_Mainboard.kicad_pcb')
    old=[f.GetReference() for f in b.GetFootprints()]
    for d in list(b.GetDrawings()):
        if d.GetLayerName()=='Edge.Cuts' and 100-to(d.GetStart().y)<1.61 and 100-to(d.GetEnd().y)<1.61 and not(100-to(d.GetStart().y)>1.59 and 100-to(d.GetEnd().y)>1.59):b.Delete(d)
    # neck between the rear screw blocks, wide part under the cage, front part between the front screw blocks
    P=[(9,1.6),(9,-11.1),(XA,-11.1),(XA,-39.4),(BA,-39.4),(BA,-44.6),(BB,-44.6),(BB,-39.4),(XB,-39.4),(XB,-11.1),(21,-11.1),(21,1.6)]
    for a,c in zip(P,P[1:]):
        s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetLayer(pcbnew.Edge_Cuts);s.SetWidth(mm(.1));s.SetStart(V(*a));s.SetEnd(V(*c));b.Add(s)
    placed=[];bad=[]
    def put(ref,val,lib,fp,x,y,rot,side,h):
        f=pcbnew.FootprintLoad(lib,fp);assert f,fp
        f.SetReference(ref);f.SetValue(val);b.Add(f);f.SetPosition(V(x,y))
        if side=='B':f.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(rot);f.Reference().SetVisible(ref[0]=='U')
        c=f.GetCourtyard(pcbnew.B_CrtYd if side=='B' else pcbnew.F_CrtYd).BBox()
        q=(to(c.GetLeft())-100,100-to(c.GetBottom()),to(c.GetRight())-100,100-to(c.GetTop()));placed.append((ref,side,q,h));return q
    R=lambda s:(K+'Resistor_SMD.pretty','R_%sMetric'%s);C=lambda s:(K+'Capacitor_SMD.pretty','C_%sMetric'%s)
    put('U2','82599ES (C25503364)',H+'/Trial.pretty','FCBGA-576_25x25mm_P1.0mm',CX,CY,0,'B',HIGH)
    # front part, underside: 1.2 V supply (TPS62827 is VSON-6 1.5 x 1.5 mm, the slightly larger VSON-8 stands in for it), crystal; EEPROM on top
    put('U30','TPS62827 1.2 V 4 A (C2071448)',K+'Package_SON.pretty','VSON-8_1.5x2mm_P0.5mm',11.4,-39.6,0,'B',1.0)
    put('L30','0.47 uH, over 5 A',K+'Inductor_SMD.pretty','L_1008_2520Metric',14.4,-39.35,90,'B',1.2)
    for i in range(6):put('C%d'%(300+i),'22u',*C('0603_1608'),7.25+i*1.6,-43.05,90,'B',.95)
    for i in range(2):put('C%d'%(310+i),'10u',*C('0603_1608'),9.2-i*1.6,-39.9,90,'B',.95)
    for i in range(2):put('C%d'%(306+i),'22u 3.3 V',*C('0603_1608'),16.85+i*1.6,-43.05,90,'B',.95)
    put('Y2','25 MHz',K+'Crystal.pretty','Crystal_SMD_2016-4Pin_2.0x1.6mm',18.2,-39.6,0,'B',.7)
    put('C312','load',*C('0402_1005'),21.0,-39.6,90,'B',.6);put('C313','load',*C('0402_1005'),22.1,-39.6,90,'B',.6)
    put('U32','EEPROM 256 Kbit TSSOP-8 (C233782)',K+'Package_SO.pretty','TSSOP-8_4.4x3mm_P0.65mm',12.0,-37.0,0,'F',1.2)
    # upper side: bypass capacitors under the chip (table 12-11) and resistors, between the cage legs
    want=[('C%d'%(320+i),'1u','0402_1005',.6) for i in range(6)]+[('C%d'%(330+i),'100n','0201_0603',.35) for i in range(44)]+[('C%d'%(380+i),'1n','0201_0603',.35) for i in range(12)]+[('R%d'%(300+i),'bias / pull-up','0402_1005',.4) for i in range(16)]
    keep=[(x-.95,y-.95,x+.95,y+.95) for x,y in LEGS]+[(x-1.05,y-1.05,x+1.05,y+1.05) for x,y in PEGS]+[(12.5,-19.5,17.5,-3.7)]
    hit=lambda a,c:a[0]<c[2]-1e-3 and c[0]<a[2]-1e-3 and a[1]<c[3]-1e-3 and c[1]<a[3]-1e-3
    grid=sorted(((x/2,y/2) for x in range(6,55) for y in range(-72,-23)),key=lambda p:(p[0]-CX)**2+(p[1]-CY)**2)
    for ref,val,s,h in want:
        w,d=(.96,.5) if s[:4]=='0402' else (.7,.35);w,d=(1.9,1.0) if s[:4]=='0402' else (1.45,.75)
        for x,y in grid:
            q=(x-w/2,y-d/2,x+w/2,y+d/2)
            if not any(hit(q,k) for k in keep) and not any(p[1]=='F' and hit(q,p[2]) for p in placed):break
        else:bad.append(ref+' has no room');continue
        put(ref,val,*(R(s) if ref[0]=='R' else C(s)),x,y,0,'F',h)
    # -------------------------------------------------------- checks
    regions=[(9,-11.1,21,1.6),(XA,-39.4,XB,-11.1),(BA,-44.6,BB,-39.4)]
    def inside(q):   # sampled, the outline is a union of three boxes
        n=12;return all(any(r[0]-1e-3<=q[0]+(q[2]-q[0])*i/n<=r[2]+1e-3 and r[1]-1e-3<=q[1]+(q[3]-q[1])*j/n<=r[3]+1e-3 for r in regions) for i in range(n+1) for j in range(n+1))
    for i,(r,s,q,h) in enumerate(placed):
        if not inside(q):bad.append(r+' leaves the board %s'%([round(v,2) for v in q],))
        if s=='F' and any(hit(q,k) for k in keep):bad.append(r+' under a cage leg or the connector')
        if s=='F' and h>1.4:bad.append(r+' too high for the gap to the cage board')
        for r2,s2,q2,_ in placed[:i]:
            if s==s2 and hit(q,q2):bad.append('%s overlaps %s'%(r,r2))
        if s=='B' and r!='U2' and (q[0]<XA+1.05 or q[2]>XB-1.05) and q[3]<-11:bad.append(r+' on the case ledge')
    b.BuildConnectivity();pcbnew.SaveBoard(H+'/Rev13_Intel_Trial.kicad_pcb',b)
    print(len(old),'mainboard parts kept,',len(placed),'parts added; problems:',len(bad));[print(' ',x) for x in bad]
    print("chip body x %.2f to %.2f, y %.2f to %.2f"%(CX-BODY/2,CX+BODY/2,CY-BODY/2,CY+BODY/2))
if __name__=='__main__':main()
