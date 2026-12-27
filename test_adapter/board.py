"""Places and wires the test adapter. OVERWRITES UT4G_Test_Adapter.kicad_pcb. Run with /usr/bin/python3 (it has KiCad's module).
Coordinates in mm: x along the card edge (0 = contact B1), y upwards from the middle of the contacts. In KiCad X = 100 + x, Y = 100 - y.
F = component side (side B of the slot), it also carries the daughterboard."""
import sys,os,math,heapq,json
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../layout')
import board_tools as bt
from board_tools import *
bt.HEIGHT.update({'PCIexpress':0,'PinHeader':8.5,'USB_C':3.2,'FNR5040':4.0,'1206':1.8,'LED_0603':.8})
NAME='UT4G_Test_Adapter';OUT=f'{D}/{NAME}.kicad_pcb'
CX,H0=28.,11.     # daughterboard centre line, height of its lower end (card y = 0)
db=lambda x,y:(CX-(x-15),H0-y)      # card coordinates of ../mechanical to adapter coordinates
TOP=38.;TT=H0+19.2;XL,XR=-6.,42.;XT=13.8;SH=7.
OUTL=[(-.65,4.95),(-2.7,SH),(XL+1,SH),(XL,SH+1),(XL,TOP-1),(XL+1,TOP),(XT-1,TOP),(XT,TOP-1),(XT,TT),(XR-1,TT),(XR,TT-1),(XR,SH+1),(XR-1,SH),(35.7,SH),(33.65,4.95)]
s=Layout(f'{D}/{NAME}.net',{},OUTL,1.6,4);b=s.b
for g in list(b.GetDrawings()):b.Delete(g)
for p,q in zip(OUTL,OUTL[1:]):
    g=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT);g.SetStart(vec(OX+p[0],OY-p[1]));g.SetEnd(vec(OX+q[0],OY-q[1]));g.SetLayer(pcbnew.Edge_Cuts);g.SetWidth(mm(.05));b.Add(g)
POS=dict(J1=(0,0,0),J2=(*db(15,-11.55),270),
 F1=(.9,7.9,90),C6=(-3.3,8.6,180),C7=(-3.3,11.1,180),C8=(3.5,9.6,0),U1=(2.6,12.3,0),C9=(3.3,15,180),L1=(-2.3,15.5,90),
 C10=(-4.4,20.95,90),C11=(-2.,20.95,90),C12=(.22,20.95,90),R4=(6.,11.6,180),R5=(6.,10.5,0),R7=(6.,12.7,0),R6=(6.,13.8,180),
 Q1=(9.2,12.95,180),R8=(12.2,12.9,180),R9=(12.2,11.8,0),JP1=(9.6,9.3,90),R10=(3.3,18.6,0),U3=(3.36,22.3,0),C13=(6.2,24.9,0),
 U2=(8.95,20.4,180),C14=(6.15,22.6,90),C15=(5.92,20.13,0),R11=(5.95,19.2,180),R12=(5.95,18.1,180),L2=(12.35,20.2,270),C16=(12.4,17.2,180),C17=(12.4,15.6,180),
 R2=(4.6,6.5,90),R3=(5.55,6.5,90),R1=(13.1,6.45,90),TP7=(7.05,6.5,0),TP2=(9.05,6.48,0),TP8=(11.1,6.48,0),TP1=(3.1,7.4,0),
 J4=(-.6,TOP-3.6,180),U4=(-.6,26.6,90),R13=(-3.9,28.,90),R14=(2.8,28.,90),J3=(9.8,36.7,0),
 D1=(6.35,36.7,0),R15=(6.35,35.5,0),D2=(6.35,34.1,0),R16=(6.35,32.9,0),D3=(6.35,31.5,0),R17=(6.35,30.3,0),
 TP5=(-3.8,26.0,0),TP6=(2.7,25.4,0),TP3=(-4.9,24.1,0),TP4=(6.2,27.2,0),
 C1=(28.3,10.9,0),C2=(28.3,9.3,0),C3=(28.,7.9,0),C4=(31.4,10.9,180),C5=(31.4,9.6,180))
missing=set(s.parts)-set(POS);assert not missing,missing
for r,(x,y,a) in POS.items():s.put(r,x,y,a,'F')
P=s.parts
# orientation of two-pin parts is checked by net below
for i,(x,y) in enumerate([(3.6,-8.3),(26.4,-8.3)]):s.hole('H%d'%(i+1),*db(x,y),2.2)
POSTS=[(22.12,-17.3),(22.12,-15.1),(22.12,-12.6),(22.12,-7.6),(22.12,-5.1),(7.88,-17.3),(7.88,-12.6),(7.88,-10.1),(7.88,-7.6),(10.2,-3),(15,-3),(19.8,-3)]
for i,(x,y) in enumerate(POSTS):s.hole('H%d'%(i+3),*db(x,y),1.9)
s.save(OUT)
for f in b.GetFootprints():
    if f.GetReference()[0]=='H' :f.Reference().SetVisible(False)
F,B=pcbnew.F_Cu,pcbnew.B_Cu;LAY=(F,B)
nets={n:b.FindNet(n) for n in set(v for p in P.values() for v in p.net.values())}
for ref,k in (('J3','2'),('J3','12'),('JP1','2')):
    for q in P[ref].fp.Pads():
        if q.GetNumber()==k:q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
# ---------------------------------------------------------------- copper bookkeeping: (net, layers, kind, geometry)
items=[];OBJ=[]
def seg(net,l,a,q,w):
    if math.dist(a,q)<1e-6:return
    t=pcbnew.PCB_TRACK(b);t.SetStart(vec(OX+a[0],OY-a[1]));t.SetEnd(vec(OX+q[0],OY-q[1]));t.SetWidth(mm(w));t.SetLayer(LAY[l]);t.SetNet(nets[net]);b.Add(t);OBJ.append(t);items.append((net,(l,),'s',(a[0],a[1],q[0],q[1],w/2)))
VD,VH=.5,.3
def via(net,x,y):
    v=pcbnew.PCB_VIA(b);v.SetPosition(vec(OX+x,OY-y));v.SetWidth(mm(VD));v.SetDrill(mm(VH));v.SetNet(nets[net]);b.Add(v);OBJ.append(v);items.append((net,(0,1),'v',(x,y,x,y,VD/2)))
padbox={}
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetPosition();x,y=q.x/1e6-OX,OY-q.y/1e6;bb=p.GetBoundingBox();hx,hy=bb.GetWidth()/2e6,bb.GetHeight()/2e6
        ls=tuple(i for i in (0,1) if p.IsOnLayer(LAY[i]));npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
        n=p.GetNetname() if not npth else None
        OBJ.append(None);items.append((n or f'~{f.GetReference()}.{p.GetNumber()}',(0,1) if npth else ls,'h' if npth else 'p',(x,y,hx,hy)))
        if n in nets:padbox.setdefault((f.GetReference(),p.GetNumber()),[]).append((x,y,hx,hy,ls,n,p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH))
pp=lambda r,n:padbox[r,str(n)][0][:2]
# ---------------------------------------------------------------- differential pairs
W,GAP=.18,.15;PITCH=W+GAP;HSKEEP=[];LEN={}
def offs(path,d):
    """parallel path, d to the left"""
    o=[];n=len(path)
    for i in range(n):
        def nor(a,c):L=math.dist(a,c);return (-(c[1]-a[1])/L,(c[0]-a[0])/L)
        ns=[nor(path[j],path[j+1]) for j in (i-1,i) if 0<=j<n-1]
        if len(ns)==1:m=ns[0];k=d
        else:
            m=(ns[0][0]+ns[1][0],ns[0][1]+ns[1][1]);l=math.hypot(*m);m=(m[0]/l,m[1]/l);k=d/(m[0]*ns[0][0]+m[1]*ns[0][1])
        o.append((path[i][0]+m[0]*k,path[i][1]+m[1]*k))
    return o
plen=lambda p:sum(math.dist(a,c) for a,c in zip(p,p[1:]))
def bump(path,i,extra,left):
    """lengthens segment i by small steps away from the partner"""
    h=PITCH;n=max(1,math.ceil(extra/(2*(math.sqrt(2)-1)*h)));h=extra/n/(2*(math.sqrt(2)-1));a,c=path[i],path[i+1];L=math.dist(a,c);ux,uy=(c[0]-a[0])/L,(c[1]-a[1])/L
    nx,ny=(-uy,ux) if left else (uy,-ux);step=2*h+.45;t=(L-n*step)/2;assert t>0,('no room for length matching',L,n*step);out=path[:i+1]
    for k in range(n):
        for dt,dn in ((.1,0),(.1+h,h),(.3+h,h),(.3+2*h,0)):q=t+k*step+dt;out.append((a[0]+ux*q+nx*dn,a[1]+uy*q+ny*dn))
    return out+path[i+1:]
def pair(name,l,path,startP,startN,endP,endN,left,tune,extra=(0,0),keep=True):
    """left: the + trace runs on the left of the path. extra: length already used by each trace elsewhere"""
    a=offs(path,PITCH/2);c=offs(path,-PITCH/2);p,n=(a,c) if left else (c,a)
    p=[*startP,*p,*endP];n=[*startN,*n,*endN];d=plen(p)+extra[0]-plen(n)-extra[1]
    if tune is not None and abs(d)>.02:
        if d<0:p=bump(p,tune+len(startP),-d,left)
        else:n=bump(n,tune+len(startN),d,not left)
    for t,q in (('+',p),('-',n)):
        for u,v in zip(q,q[1:]):seg(name+t,l,u,v,W)
    LEN.setdefault(name,[0,0]);LEN[name][0]+=plen(p);LEN[name][1]+=plen(n)
    if keep:HSKEEP.append((l,path))
    return plen(p),plen(n)
pd=lambda r,n:pp(r,n)
f=2.4
j=lambda n:pp('J2',n)
xl=j(1)[0]-.35;xr=j(2)[0]+.35
mid=lambda a,c:(j(a)[1]+j(c)[1])/2
y=mid(3,5);pair('TX0',0,[(15.5,3.4),(15.5,8),(19.3,11.8),(19.3,19.15),(22.35,22.2),(22.35,y-.75),(23.1,y),(25.7,y)],[pp('J1','B14'),(15,f)],[pp('J1','B15'),(16,f)],[j(3)],[j(5)],True,0)
y=mid(9,11);pair('TX1',0,[(20.5,3.4),(20.5,7.),(25.,11.5),(25.,15.),(23.15,16.85),(23.15,y-.6),(23.75,y),(25.7,y)],[pp('J1','B19'),(20,f)],[pp('J1','B20'),(21,f)],[j(9)],[j(11)],True,0)
# REFCLK: back, under TX0 and TX1, then front
vr=[(22.0,6.85),(22.6,6.25)]
A=pair('REFCLK',1,[(14.5,3.4),(14.5,4.2),(16.75,6.45),(20.6,6.45)],[pp('J1','A13'),(14,f)],[pp('J1','A14'),(15,f)],[(21.4,6.85),vr[0]],[(21.4,6.25),vr[1]],True,None)
for t,v in zip('+-',vr):via('REFCLK'+t,*v)
y=mid(27,29);pair('REFCLK',0,[(22.9,7.6),(25.9,10.6),(25.9,15.3),(23.95,17.25),(23.95,y-.5),(24.45,y),(25.7,y)],[vr[0]],[vr[1]],[j(27)],[j(29)],True,0,extra=A)
# RX0: back, crosses its two traces at the vias near J2
v0=[(31.,j(4)[1]+.25),(31.8,j(6)[1])]
E1=[v0[0],(v0[0][0]-.25,j(4)[1]),j(4)];E2=[v0[1],j(6)]
y0=5.2;A=pair('RX0',1,[(17.5,3.4),(17.5,4.),(17.5+y0-4,y0),(32.6,y0),(34.4,y0+1.8),(34.4,15.2),(31.6,18.),(31.6,26.)],[pp('J1','A16'),(17,f)],[pp('J1','A17'),(18,f)],[(31.,26.7),v0[0]],[(31.8,26.4),v0[1]],True,4,extra=(plen(E1),plen(E2)))
for t,e in zip('+-',(E1,E2)):
    via('RX0'+t,*e[0])
    for u,v in zip(e,e[1:]):seg('RX0'+t,0,u,v,W)
LEN['RX0'][0]+=plen(E1);LEN['RX0'][1]+=plen(E2)
# RX1: changes to the front right at the contacts
v1=[(22.,3.15),(23.,3.95)]
A=[0,0]
for i,(t,k) in enumerate((('+','A21'),('-','A22'))):via('RX1'+t,*v1[i]);seg('RX1'+t,1,pp('J1',k),v1[i],W);A[i]=math.dist(pp('J1',k),v1[i]);
LEN['RX1']=list(A);y=mid(10,12)
pair('RX1',0,[(24.2,3.6),(25.,3.6),(28.3,6.9),(32.9,6.9),(34.7,8.7),(34.7,14.9),(32.,17.6),(32.,y-.9),(31.1,y),(30.3,y)],[v1[0],(23.6,3.15)],[v1[1]],[j(10)],[j(12)],False,4,extra=A)
for x,y in ((24.4,4.35),(22.4,4.45),(23.35,6.1),(30.2,29.),(32.5,27.9),(31.55,28.9)):via('GND',x,y)
# ---------------------------------------------------------------- J2: every slow pin gets its own via, alternately outside and between the pad rows
for n in range(1,61):
    net=P['J2'].net[str(n)];x,y=j(n)
    if net[:2] in ('TX','RX') or net in('REFCLK+','REFCLK-','DB_5V','DB_3V3') or net.startswith('unconn'):continue
    out=n in (28,32,36,40,44,48,33,37,41,45);sg=(1 if n%2==0 else -1)*(1 if out else -1)
    if net=='GND' and not out:seg('GND',0,(x,y),(28.,y),.2 if n not in (31,34,39) else .15);continue
    e=(x+sg*(.85 if out else .79),y)
    if n==48:seg(net,0,(x,y),(x+.75,y),.15);e=(30.6,19.25);seg(net,0,(x+.75,y),e,.15)
    else:seg(net,0,(x,y),e,.15)
    via(net,*e)
seg('GND',0,(28.,j(59)[1]),(28.,j(1)[1]),.3)
for y in (28.35,26.55,24.75,17.35):via('GND',28.,y)
# USB: the connector has each data pin twice; join D+ above the pads, D- below
u=lambda k:pp('J4',k);dp=sorted((u('A6'),u('B6')));dm=sorted((u('A7'),u('B7')))
def poly(net,*q):
    for a,c in zip(q,q[1:]):seg(net,0,a,c,.15)
poly('USB_D+',dp[0],(dp[0][0],31.4),(dp[1][0],31.4),dp[1]);poly('USB_D-',dm[0],(dm[0][0],29.25),(dm[1][0],29.25),dm[1])
up=lambda net:max((q for k,v in padbox.items() for q in v if k[0]=='U4' and q[5]==net),key=lambda q:q[1])[:2]
a=up('USB_D+');poly('USB_D+',dp[0],(dp[0][0],29.),(a[0],28.8),a);a=up('USB_D-');poly('USB_D-',(dm[1][0],29.25),(a[0],29.05),a)
# ---------------------------------------------------------------- zones
def zone(net,layers,pts,prio,clr=.2,solid=True,keep=False,minw=.2):
    z=pcbnew.ZONE(b);o=z.Outline();o.NewOutline()
    for x,y in pts:o.Append(mm(OX+x),mm(OY-y))
    ls=pcbnew.LSET()
    for l in layers:ls.AddLayer(l)
    z.SetLayerSet(ls)
    if keep:z.SetIsRuleArea(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False)
    else:z.SetNet(nets[net]);z.SetAssignedPriority(prio);z.SetLocalClearance(mm(clr));z.SetMinThickness(mm(minw));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THT_THERMAL);z.SetThermalReliefGap(mm(.2));z.SetThermalReliefSpokeWidth(mm(.25))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z);return z
box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
PZ=[]   # power areas: net, layer, polygon
def area(net,l,pts,prio=5):PZ.append((net,l,pts));zone(net,(LAY[l],),pts,prio)
area('SLOT_12V',0,box(-.35,1.,2.35,7.4)+[]);area('SLOT_12V',1,box(.65,1.,2.35,5.5))
area('+12V',0,[(-2.8,7.8),(-.6,7.8),(-.6,8.7),(3.3,8.7),(3.3,10.),(2.2,10.4),(2.2,11.75),(-2.8,11.75)])
area('+5V_SW',0,[(-4.4,12.6),(-.2,12.6),(-.2,12.05),(2.,12.05),(2.,12.6),(.6,12.7),(.6,14.2),(3.1,14.5),(3.1,15.4),(-.3,15.4),(-.3,14.6),(-4.4,14.6)],6)
area('+5V',0,[(-5.6,16.4),(1.,16.4),(1.,17.3),(2.9,17.3),(2.9,19.4),(1.2,20.2),(-5.6,20.2)])
area('DB_5V',0,[(3.7,14.7),(10.6,14.7),(10.6,17.3),(4.9,17.3),(4.9,19.9),(6.,20.),(6.,20.9),(8.5,20.9),(8.5,22.),(5.3,22.),(4.9,20.2),(3.7,20.2)])
area('DB_5V',1,[(5.8,14.6),(12.4,14.6),(12.4,15.1),(14.,15.1),(14.,12.2),(26.2,12.2),(26.2,19.6),(5.8,19.6)])
area('DB_5V',0,[(25.3,16.45),(26.3,16.45),(26.3,19.3),(24.5,19.3),(24.5,17.5)])
area('DB_3V3',0,[(11.4,18.4),(12.8,18.4),(12.8,14.9),(13.45,14.9),(13.45,19.8),(11.4,19.8)])
area('DB_3V3',1,[(12.6,10.2),(31.4,10.2),(31.4,18.9),(30.1,18.9),(30.1,11.8),(13.8,11.8),(13.8,14.9),(12.6,14.9)])
area('DB_3V3',0,box(29.25,18.22,31.1,18.8))
for x,y in ((30.3,18.5),(30.85,18.5),(13.1,14.55),(13.1,13.95),(12.85,13.95+.0)):
    if x!=12.85:via('DB_3V3',x,y)
seg('DB_3V3',0,(13.1,13.95),(13.1,15.6),.6)
# wide tracks that slow signals cannot cut
def wide(net,l,*q):
    for (x0,y0,w),(x1,y1,_) in zip(q,q[1:]):seg(net,l,(x0,y0),(x1,y1),w)
wide('DB_5V',1,(7,15.95,1.4),(14.6,15.95,1.4),(16.9,13.75,1.4),(20.6,13.45,.7),(22.95,16.05,1.),(24.95,17.9,.8),(25.55,18.4,1))
wide('DB_3V3',1,(13.1,14.4,.8),(13.1,11.,1.),(30.2,11.,.6),(30.68,11.5,.6),(30.68,18.5,1))
wide('DB_3V3',0,(12.95,19.1,.8),(13.1,17.2,.8),(13.1,15.5,.8))
wide('DB_5V',0,(4.25,18.6,.9),(4.75,15.75,1.),(9.5,15.6,1.));wide('DB_5V',0,(4.25,18.6,.5),(4.4,19.6,.45),(5.44,20.13,.4),(6.15,21.8,.45),(7.8,21.35,1.))
area('DB_3V3_SW',0,[(9.7,20.95),(13.4,20.6),(13.4,21.8),(9.7,21.8)],6)
for x in (6.5,7.3,8.1,8.9,9.7):
    for y in (15.2,16.):via('DB_5V',x,y)
for x,y in ((24.95,17.75),(24.95,18.35),(24.95,18.95),(25.55,17.3),(25.55,17.9),(25.55,18.5)):via('DB_5V',x,y)
for x in (1.2,1.9):
    for y in (4.,4.8):via('SLOT_12V',x,y)
# ---------------------------------------------------------------- maze router for everything else
G=.1;gx0,gy0=XL,2.45;NX=int((XR-XL)/G)+1;NY=int((TOP-gy0)/G)+1
XX,YY=np.meshgrid(gx0+np.arange(NX)*G,gy0+np.arange(NY)*G)
OL=OUTL+[(33.65,-3.45),(-.65,-3.45)]
def edge_dist():
    m=np.full(XX.shape,1e9)
    for (xa,ya),(xb,yb) in zip(OL,OL[1:]+OL[:1]):
        L2=(xb-xa)**2+(yb-ya)**2;t=np.clip(((XX-xa)*(xb-xa)+(YY-ya)*(yb-ya))/L2,0,1);m=np.minimum(m,np.hypot(XX-xa-t*(xb-xa),YY-ya-t*(yb-ya)))
    # key slot of the card edge
    m=np.minimum(m,np.where(YY<5.2,np.maximum(np.abs(XX-11.5)-.95,YY-4.95),1e9))
    s.outline=OL;return np.where(s.inside(XX,YY),m,-1)
ED=edge_dist()
def dist_item(k,g,win):
    X,Y=XX[win],YY[win]
    if k in 'ph':
        x,y,hx,hy=g
        if k=='h':return np.hypot(X-x,Y-y)-hx
        return np.hypot(np.maximum(abs(X-x)-hx,0),np.maximum(abs(Y-y)-hy,0))
    xa,ya,xb,yb,r=g;L2=(xb-xa)**2+(yb-ya)**2;t=0 if L2==0 else np.clip(((X-xa)*(xb-xa)+(Y-ya)*(yb-ya))/L2,0,1)
    return np.hypot(X-xa-t*(xb-xa),Y-ya-t*(yb-ya))-r
def window(k,g,m):
    if k in 'ph':x0,x1,y0,y1=g[0]-g[2],g[0]+g[2],g[1]-g[3],g[1]+g[3]
    else:x0,x1=sorted((g[0],g[2]));y0,y1=sorted((g[1],g[3]));m+=g[4]
    i=lambda v,o,n:min(max(int((v-o)/G),0),n)
    return np.s_[i(y0-m,gy0,NY):i(y1+m,gy0,NY)+2,i(x0-m,gx0,NX):i(x1+m,gx0,NX)+2]
HS=('TX','RX','REFCLK');CL=.155
SOFT=set();HIST=[np.zeros(XX.shape),np.zeros(XX.shape)];VHIST=np.zeros(XX.shape)
def blocked(net,w,its=None,edge=True):
    bl=[(ED<.3+w/2)&edge,(ED<.3+w/2)&edge];vb=(ED<.3+VD/2)&edge
    for n,ls,k,g in (items if its is None else its):
        if n==net and k!='h':
            if k=='p' and its is None and g[2]>.2:
                win=window(k,g,.5);vb[win]|=dist_item(k,g,win)<VD/2+.03
            if k=='v':
                win=window(k,g,.6);vb[win]|=dist_item(k,g,win)<.25+VD/2-.0
            continue
        c=.25 if k=='h' else .3 if n[:2] in HS or n[:6]=='REFCLK' else CL
        if k=='p' and (n[:2] in HS or n[:6]=='REFCLK'):c=CL
        m=c+max(w,VD)/2+.1;win=window(k,g,m);d=dist_item(k,g,win)
        for l in ls:bl[l][win]|=d<c+w/2-1e-6
        vb[win]|=d<c+VD/2-1e-6
    return bl,vb
def inpoly(P_):s.outline=P_;return s.inside(XX,YY)
base=0
ZM=[(n,l,inpoly(p)) for n,l,p in PZ]
fails=[]
# short stubs from the contacts to where the router starts
for (ref,k),v in padbox.items():
    n=v[0][5]
    if ref=='J1' and not n.startswith('unconn') and n!='SLOT_12V' and n[:2] not in HS and n[:6]!='REFCLK':seg(n,v[0][4][0],(v[0][0],v[0][1]+v[0][3]-.4),(v[0][0],2.45),.25)
def cells(q,l):
    x,y,hx,hy=q[:4]
    if hx>.4 and hy>.4:hx*=.6;hy*=.6
    i0=math.ceil((x-hx+.03-gx0)/G);i1=math.floor((x+hx-.03-gx0)/G);j0=math.ceil((y-hy+.03-gy0)/G);j1=math.floor((y+hy-.03-gy0)/G)
    i0,i1=(i0,i1) if i0<=i1 else (round((x-gx0)/G),)*2
    j0,j1=(j0,j1) if j0<=j1 else (round((y-gy0)/G),)*2
    return [(l,jj,ii) for ii in range(max(i0,0),min(i1,NX-1)+1) for jj in range(max(j0,0),min(j1,NY-1)+1)]
def search(net,src,dst,w,viagoal=False,soft=False):
    pc=[np.ones(XX.shape),np.ones(XX.shape)]
    if soft:
        # may cross other slow nets at a price; those are taken out and routed again
        bl,vb=blocked(net,w,items[:base]+[i for i in items[base:] if i[0] not in SOFT or i[0]==net])
        sb,sv=blocked(net,w,[i for i in items[base:] if i[0] in SOFT and i[0]!=net],False)
        for l in (0,1):pc[l]=pc[l]+sb[l]*6+HIST[l]
        vc=12+sv*25.+VHIST
    else:bl,vb=blocked(net,w);vc=None
    PATHSOFT=(sb,sv) if soft else None
    for n,l,m in ZM:
        if n!=net:pc[l]=pc[l]+m*(6 if l==0 else 2)
    pc[1]=pc[1]*1.0
    # leave room at the connector pads
    INF=1e9;dst=set(dst);best={};pq=[];prev={}
    if dst:
        dx=[c[2] for c in dst];dy=[c[1] for c in dst];bx=(min(dx),max(dx),min(dy),max(dy))
        h=lambda j_,i:math.hypot(max(bx[0]-i,0,i-bx[1]),max(bx[2]-j_,0,j_-bx[3]))
    else:h=lambda j_,i:0
    sset=set(src)
    for c in src:best[c]=0;heapq.heappush(pq,(h(c[1],c[2]),0,c))
    while pq:
        f_,g_,c=heapq.heappop(pq)
        if g_>best[c]+1e-9:continue
        l,j_,i=c
        if c in dst or viagoal and not vb[j_,i]:
            out=[c]
            while c in prev:c=prev[c];out.append(c)
            return out[::-1]
        for dj,di in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            a,e=j_+dj,i+di
            if not(0<=a<NY and 0<=e<NX):continue
            n=(l,a,e)
            if bl[l][a,e] and n not in dst and n not in sset:continue
            q=g_+math.hypot(dj,di)*pc[l][a,e]
            if q<best.get(n,INF)-1e-9:best[n]=q;prev[n]=c;heapq.heappush(pq,(q+h(a,e),q,n))
        if not vb[j_,i] and not viagoal:
            n=(1-l,j_,i);q=g_+(12 if vc is None else vc[j_,i])
            if q<best.get(n,INF)-1e-9:best[n]=q;prev[n]=c;heapq.heappush(pq,(q+h(j_,i),q,n))
    return None
xy=lambda c:(round(gx0+c[2]*G,3),round(gy0+c[1]*G,3))
def lay(net,path,w,endvia=False):
    k=0
    while k<len(path)-1:
        a,c=path[k],path[k+1]
        if a[0]!=c[0]:via(net,*xy(a));k+=1;continue
        d=(c[1]-a[1],c[2]-a[2]);m=k+1
        while m<len(path)-1 and path[m+1][0]==a[0] and (path[m+1][1]-path[m][1],path[m+1][2]-path[m][2])==d:m+=1
        seg(net,a[0],xy(a),xy(path[m]),w);k=m
    if endvia:via(net,*xy(path[-1]))
TODO=[]
def rip(o):
    k=[i for i in range(base,len(items)) if items[i][0]==o]
    for i in reversed(k):b.Delete(OBJ[i]);del items[i];del OBJ[i]
def route(net,w,wmin=.15):
    pads=[q for k,v in padbox.items() for q in v if q[5]==net]
    HV=[g for n,ls,k,g in items[:base] if n==net and k=='v']   # vias made before the router count with their pad
    # start: everything already joined by copper areas
    zc=[];groups=[]
    for q in pads:
        inz=[i for i,(n,l,m) in enumerate(ZM) if n==net and l in q[4] and 0<=round((q[1]-gy0)/G)<NY and m[round((q[1]-gy0)/G),round((q[0]-gx0)/G)]]
        if q[1]<gy0:q=(q[0],2.45,.1,.0)+q[4:]
        cc=[c for l in q[4] for c in cells(q,l)]
        for g in HV:
            if abs(g[1]-q[1])<.16 and abs(g[0]-q[0])<1.2 and q[0]>24:cc+=[(l,round((g[1]-gy0)/G),round((g[0]-gx0)/G)) for l in (0,1)]
        groups.append((cc,inz,q))
    # vias already placed join the areas on both sides, so all areas of a net count as one
    tree_=[];rest=[]
    for c,inz,q in groups:(tree_ if inz else rest).append((c,q))
    if tree_:
        t=[c for g_,_ in tree_ for c in g_]
        free,vb=blocked(net,w)
        for n,l,m in ZM:
            if n==net and l==1 or n==net and not t:t+=[(l,a,e) for a,e in zip(*np.nonzero(m&~free[l]))][::7]
    else:
        c,q=rest.pop(0);t=list(c)
    tq=[q for _,q in tree_] or [q]
    while rest:
        rest.sort(key=lambda r:min(math.dist(r[1][:2],xy(c)) for c in t[::3] or t));c,q=rest.pop(0);p=None
        for ww in (w,wmin) if w>wmin else (w,):
            p=search(net,t,c,ww)
            if p:break
        if not p:
            p=search(net,t,c,wmin,False,True)
            if not p:fails.append((net,q[:2]));t+=c;continue
            vias=[c1 for c1,c2 in zip(p,p[1:]) if c1[0]!=c2[0]];hit=set()
            for o in {i[0] for i in items[base:] if i[0] in SOFT and i[0]!=net}:
                sb,sv=blocked(net,wmin,[i for i in items[base:] if i[0]==o],False)
                if any(sb[l][a,e] for l,a,e in p) or any(sv[a,e] for _,a,e in vias):hit.add(o)
                for l,a,e in p:
                    if sb[l][a,e]:HIST[l][a,e]+=6
                for _,a,e in vias:
                    if sv[a,e]:VHIST[max(a-3,0):a+4,max(e-3,0):e+4]+=8
            for o in hit:rip(o);TODO.append(o)
        lay(net,p,ww);t+=p+c
def gnd():
    """a via to the ground layers next to every surface-mount ground pad"""
    todo=[]
    for k,v in padbox.items():
        for q in v:
            if q[5]=='GND' and not q[6]:todo.append((k,q))
    todo.sort(key=lambda t:t[0][0]!='J2')
    for k,q in todo:
        q2=(q[0],2.45,.1,0.)+q[4:] if q[1]<gy0 else q
        c=[c for l in q[4] for c in cells(q2,l)];own=[g for n,ls,kk,g in items if n=='GND' and kk=='v' and abs(g[0]-q[0])<q[2]+.2 and abs(g[1]-q[1])<q[3]+.2] or k[0]=='J2'
        if own:continue
        big=q[2]>.3 and q[3]>.3
        p=None
        for ww in ((.4,.2,.15) if big else (.2,.15)):
            p=search('GND',c,[],ww,True)
            if p:break
        if not p:fails.append(('GND',k));continue
        if len(p)*G>2.5:print('long ground connection',k,round(len(p)*G,1))
        lay('GND',p,ww,True)
if '-p' not in sys.argv:
    WID={'+5V_FB':.15,'+5V_BST':.25,'DB_3V3_FB':.15,'EN_5V':.15,'+12V':.2,'+5V':.2,'DB_5V':.2,'DB_3V3':.2,'SLOT_3V3':.3,'USB_VBUS':.25}
    first=['USB_D+','USB_D-','USB_CC1','USB_CC2','+5V_BST','+5V_FB','EN_5V','DB_3V3_FB']
    done=set(('GND','DB_3V3_SW','+5V_SW'))|{n for n in nets if n[:2] in HS or n[:6]=='REFCLK' or n.startswith('unconn')}
    j2n=['UART_RX','GPIO0','GPIO1','DB_PWR_GOOD','DB_PRESENT#','UART_TX','INT#','I2C_SDA','I2C_SCL','PERST#','CLKREQ#','WAKE#']
    order=first+[None]+j2n+['PRSNT','DB_3V3','DB_5V','+5V','SLOT_12V'];order+=sorted(n for n in nets if n not in done and n not in order)
    base=len(items);SOFT.update(n for n in order if n)
    first=[n for n in order[:order.index(None)]]
    for n in first:route(n,WID.get(n,.15))
    gnd();TODO+=[n for n in order[order.index(None)+1:]];k=0
    while TODO and k<400:
        n=TODO.pop(0);k+=1;rip(n);route(n,WID.get(n,.15));print(k,n,len(TODO),flush=True)
        for q in list(TODO):
            while TODO.count(q)>1:TODO.remove(q)
    print('FAILED',fails,'left',TODO)
    # extra ground vias
    k=0
    for y in np.arange(3.5,TOP-1,2.6):
        for x in np.arange(XL+1.2,XR-1,2.6):
            bl,vb=blocked('GND',.2);i,j_=round((x-gx0)/G),round((y-gy0)/G)
            if not vb[j_,i] and not any(n!='GND' and m[j_,i] for n,l,m in ZM):via('GND',*xy((0,j_,i)));k+=1
    print(k,'extra ground vias')
# ---------------------------------------------------------------- ground
I=.45;inner=[(-.2,2.6),(33.2,2.6),(33.2,5.2),(35.45,SH+I),(XR-I,SH+I),(XR-I,TT-I),(XT-I,TT-I),(XT-I,TOP-I),(XL+I,TOP-I),(XL+I,SH+I),(-2.45,SH+I),(-.2,5.2)]
zone('GND',(pcbnew.In1_Cu,pcbnew.In2_Cu),inner,0,.2)
zone('GND',(F,B),inner,0,.2,solid=False)
for l,path in HSKEEP:
    d=PITCH/2+W/2+.35;zone(None,(LAY[l],),offs(path,d)+offs(path,-d)[::-1],0,keep=True)
def txt(t,x,y,l=pcbnew.F_SilkS,z=.8,a=0):
    g=pcbnew.PCB_TEXT(b);g.SetText(t);g.SetPosition(vec(OX+x,OY-y));g.SetLayer(l);g.SetTextSize(vec(z,z));g.SetTextThickness(mm(z*.15));g.SetTextAngleDegrees(a)
    if l==pcbnew.B_SilkS:g.SetMirrored(True)
    b.Add(g)
txt('UT4G TEST ADAPTER REV A',28,27.5,pcbnew.B_SilkS,1.);txt('PCIe x2, lanes 0 and 1',28,25.8,pcbnew.B_SilkS,.8);txt('POWER OFF BEFORE PLUGGING',28,24.3,pcbnew.B_SilkS,.8)
for t,x,y in (('DEBUG',10.9,22.4),('FORCE ON',11.6,10.75),('12V',4.4,35.4),('5V',4.6,32.9),('OK',4.6,31.5)):txt(t,x,y)
bds=b.GetDesignSettings();bds.m_CopperEdgeClearance=mm(.3)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.SetFileName(OUT);pcbnew.SaveBoard(OUT,b)
print({k:[round(x,2) for x in v] for k,v in LEN.items()})
