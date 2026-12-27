"""Independent check of both placements: reads the saved boards back, not the placement scripts' own data."""
import csv,itertools,re,sys
from board_tools import *
P=pcbnew
def load(path):return P.LoadBoard(path)
def bb(i):
    q=i.GetBoundingBox();return (q.GetLeft()/1e6-OX,OY-q.GetBottom()/1e6,q.GetRight()/1e6-OX,OY-q.GetTop()/1e6)
CACHE={}
def rect(f):
    """pads and body lines (fabrication layer) in card coordinates"""
    k=(id(f.GetBoard()) if 0 else f.m_Uuid.AsString())
    if k not in CACHE:
        l=[bb(p) for p in f.Pads()]+[bb(g) for g in f.GraphicalItems() if g.GetLayer() in (P.F_Fab,P.B_Fab) and g.GetClass()=='PCB_SHAPE']
        CACHE[k]=(min(q[0] for q in l),min(q[1] for q in l),max(q[2] for q in l),max(q[3] for q in l))
    return CACHE[k]
hit=lambda a,b,m=0:a[0]<b[2]-m and b[0]<a[2]-m and a[1]<b[3]-m and b[1]<a[3]-m
def run(name,path,nets,zones,skip):
    b=load(path);fs=[f for f in b.GetFootprints() if not f.GetReference().startswith('H')];bad=0
    want={}
    for r in csv.DictReader(open(nets)):
        if not r['Ref'].startswith('#') and r['Net']!='NO CONNECT':want[r['Ref'],r['Pin']]=r['Net']
    have={(f.GetReference(),p.GetNumber()):p.GetNetname().lstrip('/') for f in fs for p in f.Pads() if p.GetNumber()}
    d=[(k,want[k],have.get(k)) for k in want if have.get(k,'?').split('/')[-1]!=want[k]]
    d=[x for x in d if x[0][0]!='MP1'];print(name,len(fs),'parts,',len(want),'pins, wrong or missing nets:',len(d),d[:5]);bad+=len(d)
    out=P.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(out,True);n=0
    for f in fs:
        if f.GetReference() in skip:continue
        for p in f.Pads():
            q=bb(p)
            if not all(out.Contains(vec(OX+x,OY-y)) for x in (q[0],q[2]) for y in (q[1],q[3])):n+=1;print('  pad outside',f.GetReference(),p.GetNumber())
    c=0
    for f,g in itertools.combinations(fs,2):
        if f.IsFlipped()==g.IsFlipped() and hit(rect(f),rect(g),.001):
            if 'J3' in (f.GetReference(),g.GetReference()):continue   # the cage hides the whole board; its keep-out is a zone
            c+=1;print('  bodies overlap',f.GetReference(),g.GetReference())
    for f in fs:
        for p in f.Pads():
            if p.GetDrillSize().x and f.GetReference() not in ('U1','U2'):
                x,y,r=p.GetPosition().x/1e6-OX,OY-p.GetPosition().y/1e6,p.GetSize().x/2e6
                for g in fs:
                    if g is f or f.GetReference()==g.GetReference():continue
                    if hit((x-r,y-r,x+r,y+r),rect(g)) and not (f.GetReference()=='J3' and not g.IsFlipped()):
                        c+=1;print('  hole pad under part',f.GetReference(),p.GetNumber(),g.GetReference())
    z=0
    for f in fs:
        if f.GetReference() in skip:continue
        h=next(v for k,v in HEIGHT.items() if k in f.GetFPIDAsString());s='B' if f.IsFlipped() else 'F'
        for sd,x0,y0,x1,y1,lim,why in zones:
            if s in sd and h>lim and hit(rect(f),(x0,y0,x1,y1),.001):z+=1;print('  %s (%.2f mm high) in zone: %s'%(f.GetReference(),h,why))
    print('  pads outside board',n,'overlaps',c,'zone conflicts',z);return b
if __name__=='__main__':
    D=ROOT+'/daughterboard/';M=ROOT+'/rev13_2/'
    legs=[(15+o,-3+d) for d,o in [(-37.1,-7.125),(-37.1,1.45),(-32.1,7.125),(-27.1,-7.125),(-22.1,7.125),(-17.1,-7.125),(-17.1,-1.45),(-17.1,3.95),(-14.3,-7.125),(-14.3,7.125),(-12.1,7.125),(-9.6,-7.125),(-9.6,7.125),(-7.1,-7.125),(-4.6,-7.125),(-4.6,7.125),(-2.1,7.125),(0,-4.8),(0,0),(0,4.8)]]
    zd=[('B',1.1,-45,2.35,-5.6,-1,'ledge left'),('B',27.65,-45,28.9,-5.6,-1,'ledge right'),('B',1.1,-45,6.1,-39.7,-1,'screw block'),('B',23.9,-45,28.9,-39.7,-1,'screw block'),('B',1.1,-10.8,6.1,-5.6,-1,'screw block'),('B',23.9,-10.8,28.9,-5.6,-1,'screw block'),
        ('B',11,-29.5,19,-21.5,-1,'heat block'),('B',9,-19.4,21,0,1.2,'tongue'),('B',0,-50,30,0,3.35,'tub floor'),('F',6.875,-46,23.125,0,-1,'under the cage')]+[('B',x-.5,y-.5,x+.5,y+.5,-1,'cage leg') for x,y in legs]\
        +[('F',x-2,y-2,x+2,y+2,-1,'screw head') for x,y in ((3.6,-42.2),(26.4,-42.2),(3.6,-8.3),(26.4,-8.3))]
    zm=[('B',1.4,8,3.15,22,-1,'rail'),('B',26.85,6.2,28.6,27.1,-1,'rail'),('B',1.4,12,6.5,17,-1,'screw block'),('B',23.9,6.2,28.6,10.9,-1,'screw block'),('B',24.1,21.4,28.6,27.1,-1,'screw block'),('B',10,12,20,22,-1,'bridge heat block'),
        ('FB',9,-19.4,21,1.6,-1,'tongue'),('F',0,1.6,30,31,1.45,'card lid'),('B',0,1.6,30,31,4.0,'slot floor'),('B',0,27,30,31,1.5,'plug end')]+[('F',x-2,y-2,x+2,y+2,-1,'screw head') for x,y in ((4.1,14.5),(25.9,8.5),(25.9,23.8))]
    d=run('daughterboard',D+'Rev13_Daughterboard.kicad_pcb',D+'PIN_NETS.csv',zd,('J3','U2','P2'))
    m=run('mainboard',M+'Rev13_Mainboard.kicad_pcb',M+'PIN_NETS.csv',zm,('J1','U1','J2'))
    q=lambda b,r:{p.GetNumber():(round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2)) for p in b.FindFootprintByReference(r).Pads()}
    a,b=q(d,'P2'),q(m,'J2');bad=[k for k in b if k in a and max(abs(a[k][0]-b[k][0]),abs(a[k][1]-b[k][1]))>.5]
    print('P2 on J2:',sum(k in a for k in b),'pads compared, not above each other:',bad)
