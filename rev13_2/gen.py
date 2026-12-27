import sys,uuid,re,csv,os,shutil
sys.path.insert(0,'/w');from parse import *
OUT='/w/out';K='/usr/share/kicad/symbols'
ns=uuid.UUID(int=13);uid=lambda *a:str(uuid.uuid5(ns,'/'.join(map(str,a))))
Q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
def walkq(s):
    st=[[]]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s):
        if t=='(':st.append([])
        elif t==')':x=st.pop();st[-1].append(x)
        else:st[-1].append(t)
    return st[0][0]
dump=lambda n:'('+' '.join(map(dump,n))+')' if isinstance(n,list) else n
libs={}
def libsym(lib,name):
    if lib not in libs:
        libs[lib]={s[1][1:-1]:s for s in walkq(open(f'{K}/{lib}.kicad_sym').read()) if isinstance(s,list) and s[0]=='symbol'}
    d=libs[lib];s=d[name];e=[c for c in s if isinstance(c,list) and c[0]=='extends']
    if e:
        pn=e[0][1][1:-1];p=libsym_raw=d[pn]
        props={c[1]:c for c in p if isinstance(c,list) and c[0]=='property'}
        props.update({c[1]:c for c in s if isinstance(c,list) and c[0]=='property'})
        body=[c for c in p[2:] if not(isinstance(c,list) and c[0]=='property')]
        for c in body:
            if isinstance(c,list) and c[0]=='symbol':pass
        s=['symbol',Q(name)]+[b if not(isinstance(b,list) and b[0]=='symbol') else ['symbol',Q(b[1][1:-1].replace(pn,name,1))]+b[2:] for b in body]+list(props.values())
    return ['symbol',Q(f'{lib}:{name}')]+s[2:]
# ---- U1 full 273-ball symbol
ref=symbols('/w/ref/cm.kicad_sym')['TEST_CHIP_BGA273_1'];assert len({r[0] for r in ref})==273
def clean(n):
    n=n.replace('\\','')
    if n.startswith('NC/'):return 'NC'
    return re.sub(r'^(VDD|VCCL|VCCH|GND|GNDA)_?\d+$',r'\1',n)
ball={b:clean(n) for b,n,_ in ref}
def key(b):m=re.match(r'([A-Z]+)(\d+)',b);return (len(m[1]),m[1],int(m[2]))
SIG=[b for b in ball if ball[b] not in ('NC','VDD','VCCL','VCCH','VCCA33','GND','GNDA')]
units=[sorted(SIG,key=lambda b:(ball[b],key(b))),sorted([b for b in ball if ball[b]=='NC'],key=key),
 sorted([b for b in ball if ball[b] in('VDD','VCCL','VCCH','VCCA33')],key=lambda b:(ball[b],key(b))),
 sorted([b for b in ball if ball[b] in('GND','GNDA')],key=lambda b:(ball[b],key(b)))]
def u1sym():
    out=['symbol','"Rev13:ASM2464PD"',['property','"Reference"','"U"',['at','0','2.54','0']],['property','"Value"','"ASM2464PD"',['at','0','0','0']],['property','"Footprint"','"Rev13:ASM2464PD_BGA273"',['at','0','0','0'],['effects',['hide','yes']]]]
    for u,bl in enumerate(units,1):
        half=(len(bl)+1)//2;top=(half//2)*2.54;items=['symbol',f'"ASM2464PD_{u}_1"']
        items.append(['rectangle',['start','-15.24',f'{top+2.54:.2f}'],['end','15.24',f'{top-half*2.54:.2f}'],['stroke',['width','0.254'],['type','default']],['fill',['type','background']]])
        for i,b in enumerate(bl):
            left=i<half;y=top-2.54*(i if left else i-half)
            t='no_connect' if ball[b]=='NC' else 'power_in' if u>2 else 'passive'
            items.append(['pin',t,'line',['at','-20.32' if left else '20.32',f'{y:.2f}','0' if left else '180'],['length','5.08'],['name',Q(ball[b])],['number',Q(b)]])
        out.append(items)
    return out
# ---- parts: ref,lib,name,value,footprint,{pin:net},unit
sheets={k:[] for k in ('bridge_signals','bridge_power','usb4','power','port_debug')}
def add(sh,ref,lib,name,val,fp,nets,unit=1,dnp=False,lcsc=None):sheets[sh].append((ref,lib,name,val,fp,nets,unit,dnp,lcsc))
cnt={}
def nxt(p):cnt[p]=cnt.get(p,0)+1;return f'{p}{cnt[p]}'
F={'R':'Resistor_SMD:R_0201_0603Metric','R4':'Resistor_SMD:R_0402_1005Metric','C':'Capacitor_SMD:C_0201_0603Metric','C4':'Capacitor_SMD:C_0402_1005Metric','C6':'Capacitor_SMD:C_0603_1608Metric'}
def R(sh,v,a,b,f='R',lcsc=None):add(sh,nxt('R'),'Device','R_Small',v,F[f],{'1':a,'2':b},lcsc=lcsc)
def C(sh,v,a,b,f='C'):add(sh,nxt('C'),'Device','C_Small',v,F[f],{'1':a,'2':b})
sig={'PERST0#':'PERST#','REXT':'REXT','SPI_CS#':'FLASH_CS#','SPI_CLK':'FLASH_SCK','SPI_DO':'FLASH_MOSI','SPI_DI':'FLASH_MISO','XI':'XTAL_XI','XO':'XTAL_XO','UART_TX':'UART_TX','UART_RX':'UART_RX','VBUS':'VBUS_SENSE','CC1':'CC1','CC2':None,'UDP':'USB_D+','UDM':'USB_D-','SBU1':'SBU1','SBU2':'SBU2','RST#':'RST#','TEST_EN':'TEST_EN','HDDPC':'DB_PWR_EN','GPIO8':'CLKREQ_SOC','I2C_CLK_P':'I2C_SCL_SOC','I2C_DATA_P':'I2C_SDA_SOC','GPIO14':'INT_SOC','GPIO22':'WAKE_SOC','GPIO19':'PRESENT_SOC','GPIO20':'PWR_GOOD_SOC','GPIO21':'GPIO0_SOC','GPIO23':'GPIO1_SOC','REFCLKP0':'REFCLK+','REFCLKN0':'REFCLK-'}
for l in range(4):
    for p in 'PN':
        s='+' if p=='P' else '-';sig[f'PTX{p}{l}']=f'PTX{l}{s}';sig[f'PRX{p}{l}']=f'RX{l}{s}'
for l in range(2):
    for p in 'PN':
        s='+' if p=='P' else '-';sig[f'UTX{p}{l}']=f'UTX{l}{s}';sig[f'URX{p}{l}']=f'URX{l}{s}'
add('bridge_signals','U1','Rev13','ASM2464PD','ASM2464PD','Rev13:ASM2464PD_BGA273',{b:sig.get(ball[b]) for b in units[0]},1)
add('bridge_signals','U1','Rev13','ASM2464PD','ASM2464PD','Rev13:ASM2464PD_BGA273',{b:None for b in units[1]},2)
rail={'VDD':'+1V05','VCCL':'+1V9','VCCH':'+3V3','VCCA33':'+3V3A','GND':'GND','GNDA':'GND'}
add('bridge_power','U1','Rev13','ASM2464PD','ASM2464PD','Rev13:ASM2464PD_BGA273',{b:rail[ball[b]] for b in units[2]},3)
add('bridge_power','U1','Rev13','ASM2464PD','ASM2464PD','Rev13:ASM2464PD_BGA273',{b:'GND' for b in units[3]},4)
S='bridge_power'
for net,l in [('+1V05',[('2.2uF',11,'C'),('10uF',3,'C4'),('220nF',4,'C')]),('+3V3',[('2.2uF',4,'C'),('10uF',2,'C4'),('220nF',4,'C')]),('+1V9',[('2.2uF',11,'C'),('10uF',3,'C4')]),('+3V3A',[('22uF',1,'C6'),('220nF',1,'C')])]:
    for v,n,f in l:
        for _ in range(n):C(S,v,net,'GND',f)
R(S,'0R','+3V3','+3V3A')
S='usb4'
vb={p:'VBUS_5V' for p in ('A4','A9','B4','B9')};g={p:'GND' for p in ('A1','A12','B1','B12','SH')}
# captive PLUG: crossed relative to the reference receptacle
J={'A2':'C_URX0+','A3':'C_URX0-','B11':'C_UTX0+','B10':'C_UTX0-','B2':'C_URX1+','B3':'C_URX1-','A11':'C_UTX1+','A10':'C_UTX1-','A5':'CC1','B5':None,'A6':'USB_D+','A7':'USB_D-','B8':'SBU1','A8':'SBU2'}
add(S,'J1','Connector','USB_C_Plug','Molex 105444','Connector_USB:USB_C_Plug_Molex_105444',{**vb,**g,**J})
for l in range(2):
    for s in '+-':
        C(S,'220nF',f'UTX{l}{s}',f'C_UTX{l}{s}');C(S,'330nF',f'URX{l}{s}',f'C_URX{l}{s}')
        R(S,'220k',f'C_UTX{l}{s}','GND');R(S,'220k',f'C_URX{l}{s}','GND')
for n in ('C_UTX0+','C_UTX0-','C_UTX1+','C_UTX1-'):add(S,nxt('D'),'Device','D_TVS','TPD1E01B04DPLR','Rev13:TPD1E01B04_DPL_X2SON-2',{'1':n,'2':'GND'},lcsc='C1972949')
C(S,'220pF','CC1','GND');R(S,'4k7','VBUS_5V','VBUS_SENSE');R(S,'10k','VBUS_SENSE','GND');C(S,'1uF','VBUS_SENSE','GND','C4')
for _ in range(2):C(S,'100nF','VBUS_5V','GND')
S='power'
def buck(u,lib,name,pins,lv,out,rt,rb,en,f='R',lc=(None,None)):
    sw=out+'_SW';fb=out+'_FB'
    add(S,u,lib,name,name,None,{k:{'VIN':'VBUS_5V','EN':en,'SW':sw,'FB':fb,'GND':'GND','PGND':'GND','AGND':'GND','PG':None,'NC':None}[v] for k,v in pins.items()})
    add(S,nxt('L'),'Device','L_Small',lv,'Inductor_SMD:L_1008_2520Metric',{'1':sw,'2':out})
    R(S,rt,out,fb,f,lc[0]);R(S,rb,fb,'GND',f,lc[1]);C(S,'10uF','VBUS_5V','GND','C6');C(S,'22uF',out,'GND','C6');C(S,'22uF',out,'GND','C6')
t={'4':'VIN','1':'EN','2':'GND','3':'SW','5':'FB'};v={'7':'VIN','1':'EN','8':'PG','5':'PGND','3':'AGND','4':'NC','6':'SW','2':'FB'}
buck('U2','Regulator_Switching','TLV62569DBV',t,'2.2uH','+3V3','453k','100k','EN_3V3')
buck('U3','Regulator_Switching','TLV62569DBV',t,'2.2uH','+1V9','39k 0.1%','18k 0.1%','EN_SEQ','R4',('C852754','C852579'))
buck('U4','Regulator_Switching','TPS62823DLC',v,'1uH','+1V05','75k','100k','EN_SEQ')
R(S,'100k','VBUS_5V','EN_3V3');R(S,'10k','+3V3','EN_SEQ')
add(S,'U5','Power_Management','TPS2069CDBV','TPS2069C',None,{'5':'VBUS_5V','4':'DB_PWR_EN','2':'GND','3':None,'1':'DB_5V'})
R(S,'1k','DB_PWR_EN','GND');C(S,'10uF','DB_5V','GND','C6');C(S,'100nF','VBUS_5V','GND')
R(S,'100k','+3V3','RST#');C(S,'1uF','RST#','GND','C4');R(S,'0R','+3V3','DB_3V3')
for i,n in enumerate(['VBUS_5V','GND','+3V3','+1V9','+1V05','+3V3A']):add(S,f'#FLG0{i+1}','power','PWR_FLAG','PWR_FLAG','',{'1':n})
S='port_debug'
j2={r['Physical pin']:r['Assigned net'] for r in csv.DictReader(open('/w/p/rev13/schematic/PIN_AUDIT.csv',encoding='utf-8-sig')) if r['Reference']=='J2'}
keep={'J2_CLKREQ#':'CLKREQ#','J2_I2C_SCL':'I2C_SCL','J2_I2C_SDA':'I2C_SDA','J2_I2C_INT#':'INT#','J2_UART_TX':'MB_UART_TX','J2_UART_RX':'MB_UART_RX','J2_WAKE#':'WAKE#','J2_DB_PRESENT#':'DB_PRESENT#','J2_DB_PWR_GOOD':'DB_PWR_GOOD','J2_GPIO0':'P2_GPIO0','J2_GPIO1':'P2_GPIO1'}   # USB 2.0 stays open: the bridge's only port goes to the laptop
j2={k:(keep[v] if v in keep else None if v.startswith('J2_') else re.sub(r'^TX',r'TX',v)) for k,v in j2.items()}
add(S,'J2','Connector_Generic','Conn_02x30_Odd_Even','DF40C-60DS-0.4V(51)','Connector_Hirose_DF40:Hirose_DF40C-60DS-0.4V_2x30_P0.4mm',j2)
for l in range(4):
    for s in '+-':C(S,'220nF',f'PTX{l}{s}',f'TX{l}{s}')
R(S,'0R','CLKREQ_SOC','CLKREQ#');R(S,'10k','+3V3','CLKREQ#')
add(S,'U6','Memory_Flash','W25X40CLSN','W25X40CLSN',None,{'1':'FLASH_CS#','2':'FLASH_MISO','3':'FLASH_WP#','4':'GND','5':'FLASH_MOSI','6':'FLASH_SCK','7':'FLASH_HOLD#','8':'+3V3'})
R(S,'4k7','+3V3','FLASH_WP#');R(S,'4k7','+3V3','FLASH_HOLD#');C(S,'100nF','+3V3','GND')
add(S,'Y1','Device','Crystal_GND24','25MHz CL16pF','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',{'1':'XTAL_XO','3':'XTAL_XI','2':'GND','4':'GND'});C(S,'10pF','XTAL_XI','XTAL_XO','C4')
R(S,'12k1 1%','REXT','GND');R(S,'4k7','+3V3','UART_TX');R(S,'4k7','TEST_EN','GND')
add(S,'J3','Connector_Generic','Conn_01x04','DEBUG','Connector_PinHeader_1.27mm:PinHeader_1x04_P1.27mm_Vertical',{'1':'GND','2':'UART_TX','3':'UART_RX','4':'+3V3'})   # J3 is not fitted: set DNP on it in the sheet after running this
# sidebands to the daughterboard. 10k at UART_TX: it is a strap (high at reset), nothing on the daughterboard can then pull it low
for v,a,b in [('0R', 'I2C_SCL_SOC', 'I2C_SCL'), ('0R', 'I2C_SDA_SOC', 'I2C_SDA'), ('1k', 'INT_SOC', 'INT#'), ('10k', 'UART_TX', 'MB_UART_TX'), ('1k', 'UART_RX', 'MB_UART_RX'), ('1k', 'WAKE_SOC', 'WAKE#'), ('10k', '+3V3', 'WAKE#'), ('1k', 'PRESENT_SOC', 'DB_PRESENT#'), ('100k', '+3V3', 'DB_PRESENT#'), ('1k', 'PWR_GOOD_SOC', 'DB_PWR_GOOD'), ('1k', 'GPIO0_SOC', 'P2_GPIO0'), ('1k', 'GPIO1_SOC', 'P2_GPIO1')]:R(S,v,a,b)
# ---- write
root=uid('root');used={};audit=[]
def getsym(lib,name):
    k=f'{lib}:{name}'
    if k not in used:used[k]=u1sym() if lib=='Rev13' else libsym(lib,name)
    return used[k]
def pinsof(s,unit):
    for sub in s:
        if isinstance(sub,list) and sub[0]=='symbol':
            u=int(sub[1][1:-1].rsplit('_',2)[1])
            if u in (0,unit):
                for p in sub:
                    if isinstance(p,list) and p[0]=='pin':
                        at=next(walk(p,'at'));yield next(walk(p,'number'))[1][1:-1],float(at[1]),float(at[2]),int(at[3])
def prop(s,n):
    for c in s:
        if isinstance(c,list) and c[0]=='property' and c[1]==Q(n):return c[2][1:-1]
    return ''
def label(n,x,y,a,k):
    j='right' if a in(180,270) else 'left'
    return f'(global_label {Q(n)} (shape passive) (at {x:.2f} {y:.2f} {a}) (effects (font (size 1 1)) (justify {j})) (uuid "{uid("l",k)}"))'
G=2.54;snap=lambda v:round(v/1.27)*1.27
for page,(sh,parts) in enumerate(sheets.items(),2):
    body=[];x=60.96;y=30.48;rowh=0;mine={}
    for ref_,lib,name,val,fp,nets,unit,dnp,lcsc in parts:
        s=getsym(lib,name);mine[f'{lib}:{name}']=s;P=list(pinsof(s,unit))
        if fp is None:fp=prop(s,'Footprint')
        xs=[p[1] for p in P];ys=[p[2] for p in P]
        big=len(P)>4
        w=snap(max(xs)-min(xs)+(66 if big else 33));h=snap(max(ys)-min(ys)+(30 if big else 25))
        if x+w>390:x=60.96;y+=rowh;rowh=0
        cx=snap(x-min(xs)+(20 if big else 10));cy=snap(y+max(ys)+12);x+=w;rowh=max(rowh,h)
        missing={p[0] for p in P}-set(nets);assert not missing or ref_=='J1' and False,(ref_,missing)
        assert not set(nets)-{p[0] for p in P},(ref_,set(nets)-{p[0] for p in P})
        two=len(P)==2 and lib=='Device'
        tx,ty,ty2=(cx+2,cy-1.2,cy+1.2) if two else (cx,cy-max(ys)-7,cy-max(ys)-4.5)
        just='(effects (justify left))' if two else ''
        ip=f'(instances (project "Rev13_Mainboard" (path "/{root}/{uid("s",sh)}" (reference {Q(ref_)}) (unit {unit}))))'
        lc=f'(property "LCSC" "{lcsc}" (at {cx:.2f} {cy:.2f} 0) (effects (hide yes))) ' if lcsc else ''
        body.append(f'(symbol (lib_id "{lib}:{name}") (at {cx:.2f} {cy:.2f} 0) (unit {unit}) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(ref_,unit)}") (property "Reference" {Q(ref_)} (at {tx:.2f} {ty:.2f} 0) {just}) (property "Value" {Q(val)} (at {tx:.2f} {ty2:.2f} 0) {just}) (property "Footprint" {Q(fp)} (at {cx:.2f} {cy:.2f} 0) (effects (hide yes))) {lc}{ip})')
        done=set()
        for num,px,py,a in P:
            n=nets[num];X=cx+px;Y=cy-py;audit.append((ref_,num,val,n or 'NO CONNECT'))
            if (round(X,2),round(Y,2)) in done:continue
            done.add((round(X,2),round(Y,2)))
            if n is None:body.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid "{uid("n",ref_,num)}"))');continue
            dx,dy,la={0:(-G,0,180),180:(G,0,0),90:(0,G,270),270:(0,-G,90)}[a]
            body.append(f'(wire (pts (xy {X:.2f} {Y:.2f}) (xy {X+dx:.2f} {Y+dy:.2f})) (uuid "{uid("w",ref_,num)}"))');body.append(label(n,X+dx,Y+dy,la,f'{ref_}.{num}'))
    H=max(297,y+rowh+40)
    ls=' '.join(dump(v) for v in mine.values())
    open(f'{OUT}/{sh}.kicad_sch','w').write(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{uid("f",sh)}") (paper "User" 420 {H:.0f}) (title_block (title "SFP+ card mainboard: {sh.replace("_"," ")}") (rev "13.2") (comment 1 "DRAFT - NOT FOR FABRICATION")) (lib_symbols {ls}) {chr(10).join(body)})')
ss=[]
for i,sh in enumerate(sheets):
    y=30+i*30
    ss.append(f'(sheet (at 40 {y}) (size 80 20) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid("s",sh)}") (property "Sheetname" "{sh}" (at 40 {y-1} 0) (effects (justify left bottom))) (property "Sheetfile" "{sh}.kicad_sch" (at 40 {y+21} 0) (effects (justify left top))) (instances (project "Rev13_Mainboard" (path "/{root}" (page "{i+2}")))))')
notes=['Framework 13 AMD 7040 SFP+ card - mainboard Rev 13.2','DRAFT. DO NOT FABRICATE. See REPORT.md for open items.']
tx=' '.join(f'(text "{t}" (at 140 {40+i*8} 0) (effects (font (size 2.5 2.5)) (justify left)) (uuid "{uid("t",i)}"))' for i,t in enumerate(notes))
open(f'{OUT}/Rev13_Mainboard.kicad_sch','w').write(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root}") (paper "A4") (title_block (title "SFP+ card mainboard") (rev "13.2")) (lib_symbols) {tx} {" ".join(ss)} (sheet_instances (path "/" (page "1"))))')
u=dump(u1sym()).replace('"Rev13:ASM2464PD"','"ASM2464PD"')
open(f'{OUT}/Rev13.kicad_sym','w').write(f'(kicad_symbol_lib (version 20241209) (generator "gen") {u})')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table (lib (name "Rev13")(type "KiCad")(uri "${KIPRJMOD}/Rev13.kicad_sym")(options "")(descr "")))')
open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table (lib (name "Rev13")(type "KiCad")(uri "${KIPRJMOD}/Rev13.pretty")(options "")(descr "")))')
os.makedirs(f'{OUT}/Rev13.pretty',exist_ok=True)
m=open('/w/ref/cm.pretty/BGA273C46P21X21_1000X1000X98.kicad_mod').read()
m=re.sub(r'\((footprint|module) "?[^\s"()]+"?',r'(\1 "ASM2464PD_BGA273"',m,count=1)
open(f'{OUT}/Rev13.pretty/ASM2464PD_BGA273.kicad_mod','w').write(m)
open(f'{OUT}/Rev13_Mainboard.kicad_pro','w').write('{"meta":{"filename":"Rev13_Mainboard.kicad_pro","version":3}}')
with open(f'{OUT}/PIN_NETS.csv','w') as f:w=csv.writer(f);w.writerow(['Ref','Pin','Value','Net']);w.writerows(audit)
