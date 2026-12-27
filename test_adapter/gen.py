#!/usr/bin/env python3
"""Writes the test adapter's schematic next to this file. Needs the KiCad 10 libraries in /usr/share/kicad.
Drawing code taken from ../daughterboard/gen.py. It overwrites the sheets: stop using it once anyone edits them in KiCad."""
import re,uuid,csv,os
OUT=os.path.dirname(os.path.abspath(__file__));K='/usr/share/kicad/symbols';PROJ='UT4G_Test_Adapter'
ns=uuid.UUID(int=15);uid=lambda *a:str(uuid.uuid5(ns,'/'.join(map(str,a))))
Q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
def tree(s):
    st=[[]]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s):
        if t=='(':st.append([])
        elif t==')':x=st.pop();st[-1].append(x)
        else:st[-1].append(t)
    return st[0][0]
dump=lambda n:'('+' '.join(map(dump,n))+')' if isinstance(n,list) else n
isn=lambda c,k:isinstance(c,list) and c and c[0]==k
libs={}
def libsym(lib,name):
    if lib not in libs:libs[lib]={s[1][1:-1]:s for s in tree(open(f'{K}/{lib}.kicad_sym').read()) if isn(s,'symbol')}
    d=libs[lib];s=d[name];e=[c for c in s if isn(c,'extends')]
    if e:
        pn=e[0][1][1:-1];p=d[pn]
        props={c[1]:c for c in p if isn(c,'property')};props.update({c[1]:c for c in s if isn(c,'property')})
        body=[c for c in p[2:] if not isn(c,'property')]
        head=[c for c in body if not isn(c,'symbol')];units=[['symbol',Q(c[1][1:-1].replace(pn,name,1))]+c[2:] for c in body if isn(c,'symbol')]
        k=[i for i,c in enumerate(head) if isn(c,'embedded_fonts')];tail=[head.pop(i) for i in reversed(k)]
        s=['symbol',Q(name)]+head+list(props.values())+units+tail
    return ['symbol',Q(f'{lib}:{name}')]+s[2:]
SH=[];cnt={}
def nxt(p):cnt[p]=cnt.get(p,0)+1;return f'{p}{cnt[p]}'
def sheet(n,title):SH.append((n,title,[]))
def grp(t,*notes):SH[-1][2].append((t,notes,[]))
def add(ref,lib,name,val,nets,fp=None,unit=1,dnp=False,lcsc=None):SH[-1][2][-1][2].append((ref,lib,name,val,fp,nets,unit,dnp,lcsc))
def two(p,sym,v,a,b,f,dnp=False):add(nxt(p),'Device',sym,v,{'1':a,'2':b},FP[f],dnp=dnp,lcsc=LC[f,v])
def R(v,a,b,f='R',dnp=False):two('R','R_Small',v,a,b,f,dnp)
def C(v,a,b='GND',f='C4',n=1):
    for _ in range(n):two('C','C_Small',v,a,b,f)
def FB(a,b):two('FB','FerriteBead_Small','120R@100MHz 2A',a,b,'FB')
def L(v,a,b):two('L','L_Small',v,a,b,'L')
def TP(*n):
    for x in n:add(nxt('TP'),'Connector','TestPoint',x,{'1':x},'TestPoint:TestPoint_Pad_D1.0mm')
def FLG(*n):
    for x in n:add('#FLG%02d'%(cnt.setdefault('F',0)+1),'power','PWR_FLAG','PWR_FLAG',{'1':x},'');cnt['F']+=1
# ---------------------------------------------------------------- parts
FP={'R':'Resistor_SMD:R_0402_1005Metric','R8':'Resistor_SMD:R_0805_2012Metric','C4':'Capacitor_SMD:C_0402_1005Metric','C6':'Capacitor_SMD:C_0603_1608Metric','C12':'Capacitor_SMD:C_1206_3216Metric','L':'Inductor_SMD:L_1008_2520Metric','L5':'Inductor_SMD:L_Changjiang_FNR5040S','F':'Fuse:Fuse_1206_3216Metric','D':'LED_SMD:LED_0603_1608Metric'}
LC={('R','0R'):'C17168',('R','1k'):'C11702',('R','4k7'):'C25900',('R','5k1'):'C25905',('R','10k 1%'):'C25744',('R','54k9 1%'):'C11626',('R','47k'):'C25792',('R','100k 1%'):'C25741',('R','453k 1%'):'C27009',('R8','20mR 1%'):'C22450687',
 ('C4','100nF 50V'):'C307331',('C6','10uF 10V'):'C19702',('C6','22uF 6.3V'):'C59461',('C12','22uF 25V'):'C12891',('L','2.2uH'):'C5832372',('L5','3.3uH 3.9A'):'C167960',('F','3A'):'C182445',('D','red'):'C2286'}
def LED(net,k='GND'):add(nxt('D'),'Device','LED_Small','red',{'2':net,'1':k},FP['D'],lcsc=LC['D','red'])

sheet('pcie','Card edge and daughterboard connector')
grp('J1: plugs into the PCIe slot of the UT4G','x4 size, lanes 0 and 1 are wired. TX = slot sends (PET, side B), RX = slot receives (PER, side A). No coupling capacitors here: the sender has them.','A1 to B31 tells the slot that a card is present. JTAG data in is looped to data out (A6, A7).')
e={k:'GND' for k in 'A4 A12 A15 A18 A20 A23 A24 A27 A28 A31 B4 B7 B13 B16 B18 B21 B22 B25 B26 B29 B32'.split()}
e.update({k:'SLOT_12V' for k in 'A2 A3 B1 B2 B3'.split()});e.update({k:'SLOT_3V3' for k in 'A9 A10 B8'.split()})
e.update({k:None for k in 'A5 A8 A19 A25 A26 A29 A30 A32 B9 B10 B17 B23 B24 B27 B28 B30'.split()})
e.update({'A1':'PRSNT','B31':'PRSNT','A6':'JTAG_LOOP','A7':'JTAG_LOOP','A11':'PERST#','A13':'REFCLK+','A14':'REFCLK-','A16':'RX0+','A17':'RX0-','A21':'RX1+','A22':'RX1-','B14':'TX0+','B15':'TX0-','B19':'TX1+','B20':'TX1-','B5':'SLOT_SMCLK','B6':'SLOT_SMDAT','B11':'WAKE#','B12':'SLOT_CLKREQ#'})
add('J1','Connector','Bus_PCI_Express_x4','PCIe x4 card edge',e,'Connector_PCBEdge:BUS_PCIexpress_x4')
grp('J2: same receptacle and pin table as J2 on the mainboard','The daughterboard ties pin 42 to ground. That switches this board\'s supplies on.','Lanes 2 and 3 are left open: the daughterboard does not use them.')
p={str(i):'GND' for i in (1,2,7,8,13,14,19,20,25,26,31,34,39,40,45,54,56,58,60)}
p.update({'3':'TX0+','5':'TX0-','4':'RX0+','6':'RX0-','9':'TX1+','11':'TX1-','10':'RX1+','12':'RX1-','15':None,'17':None,'16':None,'18':None,'21':None,'23':None,'22':None,'24':None,
 '27':'REFCLK+','29':'REFCLK-','28':'I2C_SCL','30':'I2C_SDA','32':'INT#','33':'PERST#','35':'CLKREQ#','36':'UART_TX','38':'UART_RX','37':'WAKE#','41':'USB_D+','43':'USB_D-','42':'DB_PRESENT#','44':'DB_PWR_GOOD','46':'GPIO0','48':'GPIO1','50':'DB_3V3','52':'DB_3V3'})
p.update({str(i):'DB_5V' for i in (47,49,51,53,55,57,59)})
add('J2','Connector_Generic','Conn_02x30_Odd_Even','DF40C-60DS-0.4V(51)',p,'Connector_Hirose_DF40:Hirose_DF40C-60DS-0.4V_2x30_P0.4mm',lcsc='C597938')
grp('Slot links','The daughterboard holds CLKREQ# low.','R2, R3 not fitted: whether the UT4G drives SMBus is unknown.')
R('0R','CLKREQ#','SLOT_CLKREQ#');R('0R','I2C_SCL','SLOT_SMCLK',dnp=True);R('0R','I2C_SDA','SLOT_SMDAT',dnp=True)
grp('Capacitors at J2');C('10uF 10V','DB_5V',f='C6',n=2);C('100nF 50V','DB_5V');C('10uF 10V','DB_3V3',f='C6');C('100nF 50V','DB_3V3')

sheet('power','Power supplies')
grp('Slot input, fuse','3 A fuse. Full load is about 1 A at 12 V. The slot\'s own 3.3 V is only brought to a test point.')
add('F1','Device','Fuse_Small','3A 63V',{'1':'SLOT_12V','2':'+12V'},FP['F'],lcsc=LC['F','3A']);C('22uF 25V','+12V',f='C12',n=2);C('100nF 50V','+12V');FLG('SLOT_12V','SLOT_3V3','+12V','GND')
grp('U1: 12 V to 5 V, 3 A','0.768 V x (1 + 54.9k / 10k) = 4.98 V. Values from the TPS563201 data sheet.')
add('U1','Regulator_Switching','TPS563201','TPS563201DDCR',{'1':'GND','2':'+5V_SW','3':'+12V','4':'+5V_FB','5':'EN_5V','6':'+5V_BST'},lcsc='C116592')
C('100nF 50V','+5V_BST','+5V_SW');two('L','L_Small','3.3uH 3.9A','+5V_SW','+5V','L5');R('54k9 1%','+5V','+5V_FB');R('10k 1%','+5V_FB','GND');C('22uF 25V','+5V',f='C12',n=3);FLG('+5V')
grp('Supplies are on only with a daughterboard plugged in','Without one, Q1 pulls the enable input low. A jumper on JP1 switches on for a voltage check with nothing plugged in.')
add('Q1','Transistor_FET','2N7002','2N7002',{'1':'DB_PRESENT#','2':'GND','3':'EN_5V'},lcsc='C8545')
R('100k 1%','+12V','EN_5V');R('47k','EN_5V','GND');R('100k 1%','+12V','DB_PRESENT#');R('47k','DB_PRESENT#','GND')
add('JP1','Connector_Generic','Conn_01x02','Force on',{'1':'DB_PRESENT#','2':'GND'},'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',lcsc='C492401')
grp('Current measurement: whole daughterboard, 3.3 V included','20 mV per ampere. INA219 address 0x41, on the daughterboard\'s I2C bus. TP5 and TP6 are for a multimeter.')
R('20mR 1%','+5V','DB_5V','R8')
add('U3','Sensor_Energy','INA219AxDCN','INA219AIDCNR',{'1':'+5V','2':'DB_5V','3':'GND','4':'DB_3V3','5':'I2C_SCL','6':'I2C_SDA','7':'DB_3V3','8':'GND'},lcsc='C87469');C('100nF 50V','DB_3V3');FLG('DB_5V')
grp('U2: 5 V to 3.3 V','0.6 V x (1 + 453k / 100k) = 3.32 V. Same circuit as the module supply on the daughterboard.')
add('U2','Regulator_Switching','TLV62569DBV','TLV62569DBVR',{'1':'DB_5V','2':'GND','3':'DB_3V3_SW','4':'DB_5V','5':'DB_3V3_FB'},lcsc='C141836')
L('2.2uH','DB_3V3_SW','DB_3V3');R('453k 1%','DB_3V3','DB_3V3_FB');R('100k 1%','DB_3V3_FB','GND');C('10uF 10V','DB_5V',f='C6');C('100nF 50V','DB_5V');C('22uF 6.3V','DB_3V3',f='C6',n=2);FLG('DB_3V3')

sheet('debug','USB, debug header, lights')
grp('J3: debug header, 3.3 V signals','Names follow the daughterboard: UART_TX is an input there, UART_RX an output.')
add('J3','Connector_Generic','Conn_02x06_Odd_Even','Debug 2x6',{'1':'DB_3V3','2':'GND','3':'UART_TX','4':'UART_RX','5':'I2C_SCL','6':'I2C_SDA','7':'INT#','8':'PERST#','9':'GPIO0','10':'GPIO1','11':'DB_PWR_GOOD','12':'GND'},'Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical',lcsc='C492423')
grp('J4: USB 2.0 to the RP2040 on the daughterboard','Data only, no power is taken from it. Needs R3 and R4 fitted on the daughterboard.')
add('J4','Connector','USB_C_Receptacle_USB2.0_16P','TYPE-C-31-M-12',{**{k:'GND' for k in ('A1','A12','B1','B12','SH')},**{k:'USB_VBUS' for k in ('A4','A9','B4','B9')},'A5':'USB_CC1','B5':'USB_CC2','A6':'USB_D+','B6':'USB_D+','A7':'USB_D-','B7':'USB_D-','A8':None,'B8':None},'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',lcsc='C165948')
R('5k1','USB_CC1','GND');R('5k1','USB_CC2','GND')
add('U4','Power_Protection','USBLC6-2SC6','USBLC6-2SC6',{'1':'USB_D+','2':'GND','3':'USB_D-','4':'USB_D-','5':'USB_VBUS','6':'USB_D+'},lcsc='C7519')
grp('Lights','D1: 12 V from the slot. D2: 5 V to the daughterboard. D3: daughterboard reports power good.')
for n,r in (('+12V','4k7'),('DB_5V','1k'),('DB_PWR_GOOD','1k')):
    a='LED%d'%(cnt.get('D',0)+1);R(r,n,a);LED(a)
grp('Test points');TP('SLOT_12V','SLOT_3V3','GND','DB_3V3','+5V','DB_5V','PERST#','WAKE#')

# ---------------------------------------------------------------- write
root=uid('root');used={};audit=[]
def getsym(lib,name):
    k=f'{lib}:{name}'
    if k not in used:used[k]=libsym(lib,name)
    return used[k]
def pinsof(s,unit):
    for sub in s:
        if isn(sub,'symbol'):
            u,bs=map(int,sub[1][1:-1].rsplit('_',2)[1:])
            if u in (0,unit) and bs in (0,1):
                for p in sub:
                    if isn(p,'pin'):
                        d={c[0]:c for c in p if isinstance(c,list)};a=d['at'];yield d['number'][1][1:-1],float(a[1]),float(a[2]),int(a[3])
def prop(s,n):
    for c in s:
        if isn(c,'property') and c[1]==Q(n):return c[2][1:-1]
    return ''
snap=lambda v:round(v/1.27)*1.27
snapup=lambda v:-(-v//1.27)*1.27
G=2.54;W=420;lw=lambda n:len(n)*0.95+3.5 if n else 1
fnt=lambda z,b='':f'(effects (font (size {z} {z}){b}) (justify left))'
def bbox(s,unit):
    xs=[0];ys=[0]
    for sub in s:
        if isn(sub,'symbol') and int(sub[1][1:-1].rsplit('_',2)[1]) in (0,unit):
            for c in sub:
                if isn(c,'rectangle'):
                    for k in c:
                        if isn(k,'start') or isn(k,'end'):xs.append(float(k[1]));ys.append(float(k[2]))
    return min(xs),max(xs),min(ys),max(ys)
GAP=10;X0=22;XR=W-22
for page,(sh,title,groups) in enumerate(SH,2):
    mine={}
    def render(gi,x0,y,wmax,rec=True):
        """Draws one titled group with its corner at x0,y. Returns drawing, used width, bottom."""
        gt,notes,parts=groups[gi];out=[];rows=[];row=[];wd=len(gt)*2.1;x=0;y+=6
        out.append(f'(text {Q(gt)} (exclude_from_sim no) (at {x0} {y:.2f} 0) {fnt(2.2," bold")} (uuid "{uid("t",sh,gi)}"))')
        for ni,n in enumerate(notes):
            y+=4.2;wd=max(wd,len(n)*1.45);out.append(f'(text {Q(n)} (exclude_from_sim no) (at {x0} {y:.2f} 0) {fnt(1.6)} (uuid "{uid("tn",sh,gi,ni)}"))')
        y+=3
        for q in parts:
            ref,lib,name,val,fp,nets,unit,dnp,lcsc=q
            s=getsym(lib,name);mine[f'{lib}:{name}']=s;P=list(pinsof(s,unit));pn=[p[0] for p in P]
            assert set(pn)==set(nets),(ref,set(pn)^set(nets))
            small=len(P)<=2;x1,x2,y1,y2=bbox(s,unit);l,r,u,d=-x1,x2,y2,-y1
            for num,px,py,a in P:
                t=G+lw(nets[num])
                l=max(l,-px+(t if a==0 else 0));r=max(r,px+(t if a==180 else 0));u=max(u,py+(t if a==270 else 0));d=max(d,-py+(t if a==90 else 0))
            if name in('TestPoint','PWR_FLAG'):u=max(u,9);l=r=max(3,len(val)*.6+1) if name=='TestPoint' else 3
            elif name=='Housing':l,r,u,d=6,len(val)*1.15+8,8,8
            elif small:l=max(l,2);r=max(r,2+len(val)*1.15+2)
            else:l=max(l,len(val)*.85);r=max(r,len(val)*.85);hi=u;u+=8
            w=l+r+3
            if row and x+w>wmax:rows.append(row);row=[];x=0
            row.append((q,s,P,x+l,u,d,small,0 if small else hi));x+=w;wd=max(wd,x)
        rows.append(row)
        for row in rows:
            cy=snapup(y+max(k[4] for k in row));y=cy+max(k[5] for k in row)+2
            for (ref,lib,name,val,fp,nets,unit,dnp,lcsc),s,P,lx,_,_,small,hi in row:
                cx=snap(x0+lx)
                if fp is None:fp=prop(s,'Footprint')
                assert fp or ref[0]=='#' ,ref
                if name in('TestPoint','PWR_FLAG'):tx,t1,t2,j=cx,cy-7.4,cy-5.4,'(effects (font (size 1.27 1.27)))'
                elif name=='Housing':tx,t1,t2,j=cx+7,cy-1.1,cy+1.1,fnt(1.27)
                elif small:tx,t1,t2,j=cx+2,cy-1.1,cy+1.1,fnt(1.27)
                else:tx,t1,t2,j=cx,cy-hi-5,cy-hi-2.4,'(effects (font (size 1.6 1.6) bold))'
                e=f'(property "LCSC" "{lcsc}" (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) ' if lcsc else ''
                rh='(hide yes) ' if ref[0]=='#' else ''
                out.append(f'(symbol (lib_id "{lib}:{name}") (at {cx:.2f} {cy:.2f} 0) (unit {unit}) (exclude_from_sim no) (in_bom {"no" if ref[0]=="#" or name=="TestPoint" else "yes"}) (on_board {"yes"}) (dnp {"yes" if dnp else "no"}) (uuid "{uid(ref,unit)}") (property "Reference" {Q(ref)} (at {tx:.2f} {t1:.2f} 0) {rh}{j}) (property "Value" {Q(val)} (at {tx:.2f} {t2:.2f} 0) {rh}{j}) (property "Footprint" {Q(fp)} (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) {e}(instances (project "{PROJ}" (path "/{root}/{uid("s",sh)}" (reference {Q(ref)}) (unit {unit})))))')
                done={}
                for num,px,py,a in P:
                    n=nets[num];X=cx+px;Y=cy-py;k=(round(X,2),round(Y,2))
                    if rec:audit.append((ref,num,val,n or 'NO CONNECT'))
                    if k in done:assert done[k]==n,(ref,num);continue
                    done[k]=n
                    if n is None:out.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid "{uid("n",ref,num)}"))');continue
                    dx,dy,la={0:(-G,0,180),180:(G,0,0),90:(0,G,270),270:(0,-G,90)}[a]
                    out.append(f'(wire (pts (xy {X:.2f} {Y:.2f}) (xy {X+dx:.2f} {Y+dy:.2f})) (stroke (width 0) (type default)) (uuid "{uid("w",ref,num)}"))')
                    out.append(f'(global_label {Q(n)} (shape passive) (at {X+dx:.2f} {Y+dy:.2f} {la}) (effects (font (size 1 1)) (justify {"right" if la in(180,270) else "left"})) (uuid "{uid("l",ref,num)}"))')
        return out,wd,y
    body=[];y=22.86;gi=0;line=lambda k,a,b,c,d:f'(polyline (pts (xy {a:.2f} {b:.2f}) (xy {c:.2f} {d:.2f})) (stroke (width 0.1) (type dash)) (uuid "{uid("ln",sh,*k)}"))'
    while gi<len(groups):
        if gi:body.append(line((gi,),X0-2,y,XR+2,y))
        x=X0;bot=y;cols=[]
        while gi<len(groups):
            _,wd,_=render(gi,0,0,XR-X0,False)
            if cols and x+wd>XR:break
            o,_,yb=render(gi,snap(x),y,XR-X0);body+=o;bot=max(bot,yb);cols.append(x);x+=wd+GAP;gi+=1
        for c in cols[1:]:body.append(line(('v',gi,c),c-GAP/2,y+2,c-GAP/2,bot))
        y=bot+2
    H=max(297,y+42);ls=' '.join(dump(v) for v in mine.values())
    open(f'{OUT}/{sh}.kicad_sch','w').write(f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{uid("f",sh)}") (paper "User" {W} {H:.0f}) (title_block (title "UT4G test adapter: {title}") (rev "A") (comment 1 "DRAFT - NOT FOR FABRICATION")) (lib_symbols {ls}) {chr(10).join(body)})')
ss=[]
for i,(sh,title,_) in enumerate(SH):
    X=30+(i%2)*125;Y=60+(i//2)*28
    ss.append(f'(sheet (at {X} {Y}) (size 105 16) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid("s",sh)}") (property "Sheetname" "{sh}" (at {X} {Y-1} 0) (effects (font (size 1.8 1.8)) (justify left bottom))) (property "Sheetfile" "{sh}.kicad_sch" (at {X} {Y+17} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "{PROJ}" (path "/{root}" (page "{i+2}")))))')
    ss.append(f'(text {Q(title)} (exclude_from_sim no) (at {X+3} {Y+8} 0) {fnt(2)} (uuid "{uid("st",sh)}"))')
for i,(t,z) in enumerate((('UT4G test adapter: PCIe slot to daughterboard connector J2',4),('DRAFT. NOT ORDERED OR TESTED. Open points are in README.md.',2.5),('J1 card edge (x4 size, lanes 0 and 1)  >  J2, same connector and pins as the mainboard.  Slot 12 V  >  5 V  >  3.3 V.',2))):
    ss.append(f'(text {Q(t)} (exclude_from_sim no) (at 30 {28+i*8} 0) {fnt(z)} (uuid "{uid("rt",i)}"))')
open(f'{OUT}/{PROJ}.kicad_sch','w').write(f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{root}") (paper "A4") (title_block (title "UT4G test adapter") (rev "A") (comment 1 "DRAFT - NOT FOR FABRICATION")) (lib_symbols) {" ".join(ss)} (sheet_instances (path "/" (page "1"))))')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table (version 7))\n')
open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table (version 7))\n')
if not os.path.exists(f'{OUT}/{PROJ}.kicad_pro'):open(f'{OUT}/{PROJ}.kicad_pro','w').write('{"meta":{"filename":"%s.kicad_pro","version":3}}\n'%PROJ)
with open(f'{OUT}/PIN_NETS.csv','w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','Pin','Value','Net']);w.writerows(audit)
print(sum(1 for _,_,g in SH for a in g for p in a[2] if p[0][0]!='#'),'symbols')
