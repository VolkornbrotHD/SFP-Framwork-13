"""Trial 2 in the case: reads ../mechanical/Tub.step (never changes it), changes a copy and looks for collisions.
Run: freecadcmd check_case.py"""
import os,Part
from FreeCAD import Vector as V
H=os.path.dirname(os.path.abspath(__file__))
B=lambda x0,y0,z0,x1,y1,z1:Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
MZ,MT,DB=3.05,.8,5.35
tub=Part.Shape();tub.read(H+'/../mechanical/Tub.step');print('tub',[round(v,2) for v in (tub.BoundBox.XMin,tub.BoundBox.XMax,tub.BoundBox.YMin,tub.BoundBox.YMax,tub.BoundBox.ZMin,tub.BoundBox.ZMax)])
W2=2.5                                     # extra width on each side outside the laptop (Leia: 35 mm in total)
A,Z=1.3-W2,28.7+W2
if W2:                                     # widen the outside part: cut it at x 6.5 and 23.5, move the sides out, fill the gaps
    big=lambda x0,x1:B(x0,-60,-5,x1,0,30)
    out=[tub.common(big(6.5,23.5)),tub.common(big(-5,6.5)).translated(V(-W2,0,0)),tub.common(big(23.5,35)).translated(V(W2,0,0))]
    for x,d in ((6.5,-W2),(23.5,W2)):
        w=tub.common(big(-5,35)).slice(V(1,0,0),x);out.append(Part.Face(w,'Part::FaceMakerBullseye').extrude(V(d,0,0)))
    out+=[B(3.6,-1.2,-1,6.1,0,16.95),B(23.9,-1.2,-1,26.4,0,16.95)]   # rear wall stays closed beside the slot
    tub=tub.cut(big(-5,35)).fuse(out).removeSplitter()
board=B(9,-11.1,MZ,21,1.6,MZ+MT).fuse([B(A,-39.4,MZ,Z,-11.1,MZ+MT),B(6.4-W2,-44.6,MZ,23.6+W2,-39.4,MZ+MT)])
chip=B(2.475,-36.725,MZ-2.755,27.525,-11.675,MZ);bay=B(6.4,-44.6,MZ-1.2,23.6,-36.85,MZ)
PADZ=0.0                                   # floor under the chip: 0.295 mm gap at maximum chip height, 1.0 mm metal left
M=1.1 if W2 else 0                         # with 35 mm the pocket is wide enough for the 1.6 mm corner radius of a 3 mm end mill
pocket=B(2.4-M,-37.1,PADZ,27.6+M,-11.3,DB+.1)
if W2:pocket=pocket.makeFillet(1.6,[e for e in pocket.Edges if e.BoundBox.ZLength>1])
new=tub.cut([pocket,B(A-.2,-39.6,MZ,Z+.2,-10.9,DB+.1),B(6.2-W2,-44.8,1.5,23.8+W2,-37.0,DB+.1)])
if not W2:new=new.cut([Part.makeCylinder(1.6,DB,V(x,y,PADZ)) for x in (4.0,26.0) for y in (-37.1,-11.3)])   # eats into the rear screw blocks
for n,t in (('case, width only',tub),('case, changed',new)):
    print(n,{k:round(t.common(s).Volume,2) for k,s in (('mainboard',board),('Intel chip',chip),('regulator parts',bay))},'mm3 overlap; valid',t.isValid(),'solids',len(t.Solids))
b=new.common(B(-5,-60,-5,35,-.1,30)).BoundBox;print('outside part %.2f mm wide; whole tub %.2f x %.2f'%(b.XLength,new.BoundBox.XLength,new.BoundBox.YLength))
print('chip bottom at %.3f, floor under it %.2f, outer face %.2f'%(MZ-2.755,PADZ,new.BoundBox.ZMin))
print('support for the long mainboard: shelf area %.0f mm2'%sum(f.Area for f in new.Faces if abs(f.BoundBox.ZMax-MZ)<.001 and f.BoundBox.ZLength<.001 and f.BoundBox.YMax<-10.8))
new.exportStep(H+'/Tub_trial_change.step')
