"""Compares KiCad's netlist with the generator's pin table, P2 with the mainboard's J2, and footprint pads with symbol pins."""
import re,csv,os,sys,collections
D=os.path.dirname(os.path.abspath(__file__));K='/usr/share/kicad/footprints'
def tree(s):
    st=[[]]
    for x in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s):
        if x=='(':st.append([])
        elif x==')':y=st.pop();st[-1].append(y)
        else:st[-1].append(x.strip('"'))
    return st[0][0]
t=tree(open(D+'/Rev13_Daughterboard.net').read());sec={n[0]:n for n in t if isinstance(n,list)}
net={}
for n in sec['nets'][1:]:
    nm=next(c[1] for c in n if c[0]=='name').lstrip('/')
    for c in n:
        if c[0]=='node':d={a[0]:a[1] for a in c[1:] if len(a)>1};net[d['ref'],d['pin']]=nm
rows=[r for r in list(csv.reader(open(D+'/PIN_NETS.csv')))[1:] if r[0][0]!='#'];bad=0
for ref,pin,val,n in rows:
    h=net.get((ref,pin),'missing')
    if not(h==n or n=='NO CONNECT' and h.startswith('unconnected')):bad+=1;print('netlist differs',ref,pin,n,h)
print(len(rows),'pins in table,',len(net),'in netlist,',bad,'differences')
c=collections.defaultdict(list)
for k,n in net.items():
    if not n.startswith('unconnected'):c[n].append(k)
print('single-pin nets:',{n:v[0] for n,v in c.items() if len(v)==1})
# connector against the mainboard
mb={r['Physical pin']:r['Assigned net'].replace('J2_','') for r in csv.DictReader(open(D+'/../rev13/schematic/PIN_AUDIT.csv',encoding='utf-8-sig')) if r['Reference']=='J2'}
for i in range(1,61):
    print('P2',i,mb[str(i)],'|',net['P2',str(i)]) if '-v' in sys.argv else None
# footprints
fps={}
for x in sec['components'][1:]:
    ref=next(a[1] for a in x if a[0]=='ref');fps[ref]=next((a[1] for a in x if a[0]=='footprint'),'')
miss=0
for ref,f in sorted(fps.items()):
    l,n=f.split(':');p=f'{D}/{l}.pretty/{n}.kicad_mod' if l=='Rev13DB' else f'{K}/{l}.pretty/{n}.kicad_mod'
    pads=set(re.findall(r'\(pad "([^"]*)"',open(p).read()))-{''};pins={b for a,b in net if a==ref}
    if pads!=pins:miss+=1;print('pads/pins',ref,f,'only pad',sorted(pads-pins),'only pin',sorted(pins-pads))
print(len(fps),'parts,',miss,'with pad and pin differences')
