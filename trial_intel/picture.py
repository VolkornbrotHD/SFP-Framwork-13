import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R,Circle
import pcbnew
from fit_on_daughterboard import LEGS,GONE,PEGS
to=pcbnew.ToMM
plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
f,ax=plt.subplots(1,3,figsize=(16.5,10.2),gridspec_kw=dict(width_ratios=(1,1,1.05)))
def box(a,x0,y0,x1,y1,**k):a.add_patch(R((x0,y0),x1-x0,y1-y0,**k))
def base(a,t):a.set_title(t,fontsize=11.5,loc='left');a.set_aspect('equal');a.set_xlim(-4,34);a.set_ylim(-49,33);a.set_xlabel('mm');box(a,1.1,0,28.9,28,fc='#f4f4f1',ec='#888');box(a,-1.4,-51.7,31.4,0,fc='#f4f4f1',ec='#888')
gone=lambda l:any(abs(l[0]-g[0])<.01 and abs(l[1]-g[1])<.01 for g in GONE)
a=ax[0];base(a,'1. Chip in the FPGA\'s place: does not fit')
box(a,-1.2,-44.6,31.2,-1.3,fc='#dcebdc',ec='#2d6a2d');box(a,2.475,-44.6,27.525,-19.55,fc='#7aa6d8',ec='#1f4e85',alpha=.75);a.text(15,-32,'Intel chip\n25 x 25 mm',ha='center',va='center')
for x,y in ((-1.4,-44.9),(26.4,-44.9),(-1.4,-10.8),(26.4,-10.8)):box(a,x,y,x+5,y+5.2,fc='#999',ec='#555',alpha=.7)
for l in LEGS:
    hit=l[1]<-19.05;c='#d9a400' if gone(l) else '#c62828' if hit else '#555'
    a.add_patch(Circle(l,.75,fc='none' if gone(l) else c,ec=c,lw=1.8))
a.text(15,6,'yellow rings: your three legs, left out\nred: five more legs in the way\ngrey corners: screw blocks, two are in the way',ha='center',fontsize=9.5)
a=ax[1];base(a,'2. Chip on a longer mainboard, one level lower: fits')
b=pcbnew.LoadBoard('Rev13_Intel_Trial.kicad_pcb')
for d in b.GetDrawings():
    if d.GetLayerName()=='Edge.Cuts':s,e=d.GetStart(),d.GetEnd();a.plot([to(s.x)-100,to(e.x)-100],[100-to(s.y),100-to(e.y)],color='#2d6a2d',lw=1.6)
for x,y in ((-1.4,-44.9),(26.4,-44.9),(-1.4,-10.8),(26.4,-10.8)):box(a,x,y,x+5,y+5.2,fc='#999',ec='#555',alpha=.7)
for p in b.GetFootprints():
    n=p.GetReference();bot=p.IsFlipped();c=p.GetCourtyard(pcbnew.B_CrtYd if bot else pcbnew.F_CrtYd).BBox()
    if c.GetWidth()<=0:continue
    q=(to(c.GetLeft())-100,100-to(c.GetBottom()),to(c.GetRight())-100,100-to(c.GetTop()))
    if n=='U2':box(a,*q,fc='#7aa6d8',ec='#1f4e85',alpha=.55,zorder=1)
    else:box(a,*q,fc='#f0c987' if bot else '#cfcfcf',ec='#777',lw=.4,zorder=3 if not bot else 2)
for l in LEGS:a.add_patch(Circle(l,.45,fc='#2e7d32',ec='none',zorder=4))
a.text(15,-23.4,'Intel chip, underside',ha='center',zorder=6,fontsize=9.5,bbox=dict(fc='white',ec='none',alpha=.8,pad=1));a.text(15,17,'bridge chip',ha='center',zorder=6,fontsize=9,bbox=dict(fc='white',ec='none',alpha=.8,pad=1))
a.text(15,-48.3,'green dots: all cage legs stay. orange: underside, grey: top',ha='center',fontsize=9)
a=ax[2];a.set_title('Section through arrangement 2 (heights 3 times enlarged)',fontsize=11.5,loc='left');S=3
def bz(y0,z0,y1,z1,c,t=None,**k):
    a.add_patch(R((y0,z0*S),y1-y0,(z1-z0)*S,fc=c,ec='#444',lw=.7,**k))
    if t:a.text((y0+y1)/2,(z0+z1)/2*S,t,ha='center',va='center',fontsize=9)
bz(-51.7,-1,-37.1,1.5,'#c9c9c9');bz(-37.1,-1,-11.3,0,'#c9c9c9');bz(-11.3,-1,1.5,2,'#c9c9c9');bz(1.5,-1,28,1,'#c9c9c9','case')
bz(-36.73,.295,-11.67,3.05,'#7aa6d8','Intel chip');bz(-44.6,3.05,30.4,3.85,'#9ccc9c');a.text(16,4.15*S,'longer mainboard, 0.8 mm',ha='center',fontsize=9)
bz(12,2.07,22,3.05,'#f0c987');a.text(17,1.35*S,'bridge',ha='center',fontsize=8.5);bz(-18.85,3.85,-4.25,5.35,'#eee');a.text(-11.5,4.6*S,'J2 / P2',ha='center',va='center',fontsize=8.5)
bz(-44.6,5.35,-1.3,6.95,'#9ccc9c','cage board, 1.6 mm');bz(-51.7,6.95,-3,16.65,'#e4e4e4','SFP+ cage')
for y in sorted({l[1] for l in LEGS}):a.plot([y,y],[4.55*S,5.35*S],color='#2e7d32',lw=2.5)
bz(-51.7,16.95,0,17.95,'#c9c9c9')
a.set_xlim(-53,32);a.set_ylim(-5,57);a.set_aspect('equal');a.set_yticks([v*S for v in range(0,19,3)]);a.set_yticklabels(range(0,19,3));a.set_xlabel('mm along the card, laptop on the right');a.set_ylabel('height in mm')
f.suptitle('Intel 82599ES trial, 35 mm wide outside the laptop: fit only, nothing wired',x=.02,ha='left',fontsize=14);f.tight_layout(rect=(0,0,1,.97))
f.savefig('Intel_trial.pdf');f.savefig('Intel_trial.png',dpi=130)
