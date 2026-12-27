"""Compares KiCad's netlist with the generator's pin table, J2 with the daughterboard's P2 and the mainboard's J2, the card edge with
the PCIe pin list used by the rev 12 plan, and footprint pads with symbol pins."""
import re,csv,os,collections
D=os.path.dirname(os.path.abspath(__file__));K='/usr/share/kicad/footprints'
def tree(s):
    st=[[]]
    for x in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s):
        if x=='(':st.append([])
        elif x==')':y=st.pop();st[-1].append(y)
        else:st[-1].append(x.strip('"'))
    return st[0][0]
t=tree(open(D+'/UT4G_Test_Adapter.net').read());sec={n[0]:n for n in t if isinstance(n,list)}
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
# J2 against the two real boards
j2={int(p):n for (r,p),n in net.items() if r=='J2'}
same={'MB_UART_TX':'UART_TX','MB_UART_RX':'UART_RX','P2_USB_D+':'USB_D+','P2_USB_D-':'USB_D-','P2_GPIO0':'GPIO0','P2_GPIO1':'GPIO1'}
for f,r in (('daughterboard','P2'),('rev13_2','J2')):
    o={int(x['Pin']):x['Net'] for x in csv.DictReader(open(f'{D}/../{f}/PIN_NETS.csv')) if x['Ref']==r and x['Pin'].isdigit()};assert len(o)==60==len(j2)
    diff=[(i,j2[i],o[i]) for i in range(1,61) if o[i]!='NO CONNECT' and same.get(o[i],o[i])!=j2[i]]
    print(f'J2 against {f} {r}: {60-len(diff)} of 60 agree; different:',diff)
# card edge against the rev 12 list
bad=0
for x in csv.DictReader(open(D+'/../baseline_rev12/adapter_netlist.csv')):
    m=re.fullmatch(r'[AB]\d+',x['connect_to']);n=net.get(('J1',x['connect_to']))
    if m and not n.startswith('unconnected') and x['signal'] not in (n,) :
        ok={'I2C_SCL':'SLOT_SMCLK','I2C_SDA':'SLOT_SMDAT','CLKREQ#':'SLOT_CLKREQ#'}.get(x['signal'])==n
        if not ok:bad+=1;print('edge differs',x,n)
print('card edge against rev 12 plan:',bad,'differences')
fps={}
for x in sec['components'][1:]:
    ref=next(a[1] for a in x if a[0]=='ref');fps[ref]=next((a[1] for a in x if a[0]=='footprint'),'')
miss=0
for ref,f in sorted(fps.items()):
    l,n=f.split(':');pads=set(re.findall(r'\(pad "([^"]*)"',open(f'{K}/{l}.pretty/{n}.kicad_mod').read()))-{''};pins={b for a,b in net if a==ref}
    if pads!=pins:miss+=1;print('pads/pins',ref,f,'only pad',sorted(pads-pins),'only pin',sorted(pins-pads))
print(len(fps),'parts,',miss,'with pad and pin differences')
