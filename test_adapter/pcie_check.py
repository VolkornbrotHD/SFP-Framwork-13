"""Geometry and loss estimate for the PCIe pairs on UT4G_Test_Adapter.kicad_pcb (run with /usr/bin/python3).
Reads the saved board only. Not a field simulation: connector, fingers and vias are listed, not modelled."""
import math,pcbnew
from impedance import *
import impedance
b=pcbnew.LoadBoard('UT4G_Test_Adapter.kicad_pcb');mm=lambda v:v/1e6
PAIRS=['TX0','TX1','RX0','RX1','REFCLK'];F,B=pcbnew.F_Cu,pcbnew.B_Cu
def zfill(l,net=None):
    return [(z,z.GetFilledPolysList(l)) for z in b.Zones() if z.IsOnLayer(l) and (net is None or z.GetNetname()==net)]
print('zones per layer:',{b.GetLayerName(l):sorted({z.GetNetname() for z,_ in zfill(l)}) for l in b.GetEnabledLayers().CuStack()})
ref={F:pcbnew.In1_Cu,B:pcbnew.In2_Cu}
trk=[t for t in b.GetTracks()]
gv=[t.GetPosition() for t in trk if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']
def pts(t,step=.1):
    s,e=t.GetStart(),t.GetEnd();n=max(1,int(mm((e-s).EuclideanNorm())/step))
    return [pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*(i+.5)/n),int(s.y+(e.y-s.y)*(i+.5)/n)) for i in range(n)]
summary={}
for p in PAIRS:
    names=[p+'+',p+'-'];S=[t for t in trk if t.GetNetname() in names and t.GetClass()!='PCB_VIA'];V=[t for t in trk if t.GetNetname() in names and t.GetClass()=='PCB_VIA']
    gaps=[];tot=0
    for t in S:
        for q in pts(t):
            tot+=1
            if not any(P.Contains(q) for _,P in zfill(ref[t.GetLayer()],'GND')):gaps.append((round(mm(q.x),1),round(mm(q.y),1),b.GetLayerName(t.GetLayer())))
    other=(9,None)
    for t in S:
        for u in trk:
            if u.GetNetname() in names or u.GetNetname()=='GND' or not u.IsOnLayer(t.GetLayer()):continue
            su=u.GetEffectiveShape(t.GetLayer());st=t.GetEffectiveShape(t.GetLayer())
            d=0
            lo,hi=0,2000000
            if st.Collide(su,hi):
                while hi-lo>5000:
                    m=(lo+hi)//2
                    if st.Collide(su,m):hi=m
                    else:lo=m
                d=mm(hi)
                if d<other[0]:other=(d,u.GetNetname())
    pour=9
    for t in S:
        for z,P in zfill(t.GetLayer(),'GND'):
            for q in pts(t,1.):
                d=mm(math.sqrt(P.SquaredDistance(q)))-mm(t.GetWidth())/2
                pour=min(pour,d)
    L={n:round(sum(mm(t.GetLength()) for t in S if t.GetNetname()==n),3) for n in names}
    vd=[(round(mm(v.GetPosition().x),2),round(mm(v.GetPosition().y),2),round(min(mm((g-v.GetPosition()).EuclideanNorm()) for g in gv),2)) for v in V]
    summary[p]=max(L.values())
    print(f"\n{p}: lengths {L}, skew {abs(L[names[0]]-L[names[1]]):.3f} mm, widths {sorted({mm(t.GetWidth()) for t in S})}, vias {len(V)}")
    print('  signal vias (x, y, distance to nearest ground via):',vd)
    print(f'  samples without ground plane beneath: {len(gaps)} of {tot}',gaps[:12])
    print(f'  nearest foreign track {other[0]:.2f} mm ({other[1]}), nearest ground pour {pour:.2f} mm')
print()
c=.2998
for f in (4,8):
    for td in (.012,.02):
        ee=3.1;ad=27.3*math.sqrt(ee)*td/(c*1000/f)
        ac=8.686*2.61e-7*math.sqrt(f*1e9)*1.5/(.18e-3)/(2*42.8)/1000
        print(f'{f} GHz, tan d {td}: dielectric {ad:.4f} + copper (roughness factor 1.5) {ac:.4f} dB/mm ->',{p:round((ad+ac)*L,2) for p,L in summary.items()},'dB')
