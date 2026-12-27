"""Distance from every supply ball to the nearest capacitor on its net, and spread of the fast nets, in mm."""
import math,re,collections,sys
import check_placement as c,pcbnew
for q,u in (('daughterboard/Rev13_Daughterboard','U2'),('rev13_2/Rev13_Mainboard','U1')):
    b=pcbnew.LoadBoard(c.ROOT+'/'+q+'.kicad_pcb');pads=[(f.GetReference(),p.GetNumber(),p.GetNetname(),p.GetPosition().x/1e6,p.GetPosition().y/1e6) for f in b.GetFootprints() for p in f.Pads()]
    w=[(min(math.hypot(x-a,y-d) for rr,_,nn,a,d in pads if rr[0]=='C' and nn==net),n,net) for r,n,net,x,y in pads if r==u and re.match(r'/?(\+|VDD|VCCX|DB_3V3)',net)]
    w.sort(reverse=True);print(u,'ball to nearest capacitor: median %.1f, worst'%w[len(w)//2][0],[(round(a,1),n,t) for a,n,t in w[:8]])
    by=collections.defaultdict(list)
    for p in pads:
        if re.search(r'(C_U|^/?U[RT]X|PTX|PCIE_|^/?[RT]X\d|REFCLK|SFP_[RT]D|OSC_OUT)',p[2]):by[p[2]].append(p)
    pr=collections.defaultdict(list)
    for n,v in sorted(by.items()):pr[n[:-1]].append(round(max(math.hypot(a[3]-e[3],a[4]-e[4]) for a in v for e in v),1))
    print('  fast pairs, + and - straight-line length:',dict(pr))
