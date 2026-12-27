#!/usr/bin/env python3
"""Writes the daughterboard KiCad project next to this file. Needs the KiCad 10 libraries in /usr/share/kicad.
It overwrites the schematic sheets: stop using it once anyone edits them in KiCad."""
import re,uuid,csv,os
OUT=os.path.dirname(os.path.abspath(__file__));K='/usr/share/kicad/symbols';PROJ='Rev13_Daughterboard'
ns=uuid.UUID(int=14);uid=lambda *a:str(uuid.uuid5(ns,'/'.join(map(str,a))))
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
# ---------------------------------------------------------------- FPGA symbol, from the ball list in Gowin's own software
BALL={r['Ball']:r for r in csv.DictReader(open(OUT+'/gw5at15_mg132_pins.csv'))};assert len(BALL)==132
def kb(b):m=re.match(r'([A-Z]+)(\d+)',b);return (m[1],int(m[2]))
def pname(b):
    r=BALL[b];n=r['Name'].replace('Q0_','').replace('_I','').replace('_O','')
    c={'H2':'PCIE_HOST_RSTN','H3':'SSPI_CLK','K2':'SSPI_WPN','K3':'CLKHOLD_N','P1':'SSPI_CS_N','P2':'SI','M1':'SDA','M2':'SCL','K13':'D02','K14':'D01/MISO','M13':'D00/MOSI','M14':'D03','H13':'GCLKT_1'}.get(b)
    c=c or (r['Config'] if b in('G2','G3','J2','J3','L3','M3','M12','L13','L14') else None) or {'N1':'MODE1','N2':'MODE0'}.get(b)
    return f'{n}/{c}' if c else n
def ptype(b):
    n=BALL[b]['Name']
    if BALL[b]['Bank']=='' and re.match('V',n):return 'power_in'
    if 'RX' in n or 'REFCLK' in n or b in('N1','N2','M3','G2','G3','J3'):return 'input'
    if '_TX' in n or b in('L13','L14','J2'):return 'output'
    if b in('L3','M12'):return 'open_collector'
    return 'bidirectional'
sel=lambda f:sorted([b for b in BALL if f(BALL[b])],key=lambda b:(BALL[b]['Name'],kb(b)))
UN=[sel(lambda r:r['Name'].startswith('Q0_')),
 sorted(sel(lambda r:r['Bank'] in('2','3','4')),key=lambda b:(BALL[b]['Bank'],BALL[b]['Name'])),
 sel(lambda r:r['Bank']=='1'),sel(lambda r:re.match('M[01]_',r['Name'])),
 sel(lambda r:re.match('V(?!SS)',r['Name'])),sel(lambda r:r['Name']=='VSS')]
assert sum(map(len,UN))==132 and len(set(sum(UN,[])))==132
UNAME=['SerDes quad 0','Configuration, JTAG, banks 2 to 4','GPIO bank 1','MIPI (unused)','Supplies','Ground']
hide=['effects',['font',['size','1.27','1.27']]]
def fpga():
    n='GW5AT-LV15MG132';o=['symbol',f'"Rev13DB:{n}"',['pin_names',['offset','1.016']],['exclude_from_sim','no'],['in_bom','yes'],['on_board','yes']]
    for k,v,h in (('Reference','U',0),('Value',n,0),('Footprint','Rev13DB:Gowin_MG132_8x8mm_P0.5mm',1),('Datasheet','',1),('Description','Gowin Arora V FPGA, 15K LUT, four SerDes lanes, MG132 (UG983E figure 4-7)',1)):
        o.append(['property',Q(k),Q(v),['at','0','0','0']]+([['hide','yes']] if h else [])+[hide])
    for u,bl in enumerate(UN,1):
        half=(len(bl)+1)//2;top=(half//2)*2.54
        it=['symbol',f'"{n}_{u}_1"',['rectangle',['start','-25.4',f'{top+2.54:.2f}'],['end','25.4',f'{top-half*2.54:.2f}'],['stroke',['width','0.254'],['type','default']],['fill',['type','background']]]]
        for i,b in enumerate(bl):
            L=i<half;y=top-2.54*(i if L else i-half)
            it.append(['pin',ptype(b),'line',['at','-30.48' if L else '30.48',f'{y:.2f}','0' if L else '180'],['length','5.08'],['name',Q(pname(b)),hide],['number',Q(b),hide]])
        o.append(it)
    return o
# ---------------------------------------------------------------- parts
FP={'R':'Resistor_SMD:R_0402_1005Metric','R8':'Resistor_SMD:R_0805_2012Metric','C2':'Capacitor_SMD:C_0201_0603Metric','C4':'Capacitor_SMD:C_0402_1005Metric','C6':'Capacitor_SMD:C_0603_1608Metric','L':'Inductor_SMD:L_1008_2520Metric','FB':'Inductor_SMD:L_0402_1005Metric'}
LC={('R','4k7'):'C25900',('R','10k'):'C25744',('R','1k'):'C11702',('R','100k'):'C25741',('R','27R'):'C25100',('R','0R'):'C17168',('R','11k 1%'):'C25749',('R','20k 1%'):'C25765',('R','453k 1%'):'C27009',('R','100k 1%'):'C25741',('R','750R 1%'):'C137936',('R','4k99 1%'):'C25903',('R','22R'):'C114765',('R','100R'):'C106232',('R8','20mR 1%'):'C22450687',
 ('C2','220nF'):'C76936',('C2','100nF'):'C76928',('C4','100nF'):'C1525',('C4','1uF'):'C52923',('C4','10uF 6.3V'):'C15525',('C6','10uF 10V'):'C19702',('C6','22uF 6.3V'):'C59461',('C4','33pF'):'C1562',('C4','10nF'):'C15195',
 ('L','2.2uH'):'C5832372',('L','1uH'):'C5832370',('FB','120R@100MHz 2A'):'C88970'}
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
def U2(u,nets,rest=None):
    bl=UN[u-1];bad=set(nets)-set(bl);assert not bad,bad
    add('U2','Rev13DB','GW5AT-LV15MG132','GW5AT-LV15MG132C2/I1',{b:nets.get(b,rest) for b in bl},unit=u,lcsc='C49064873')

sheet('connector','Mainboard connector and PCIe coupling')
grp('P2: plugs into J2 on the mainboard, same pin table','TXn = bridge transmits, already AC coupled on the mainboard. RXn = bridge receives, coupled here. Lanes 2 and 3 are not used (PCIe x2).','P2 goes on the underside of this board, J2 on the top of the mainboard.')
g=(1,2,7,8,13,14,19,20,25,26,31,34,39,40,45,54,56,58,60)
p={str(i):'GND' for i in g}
p.update({'3':'TX0+','5':'TX0-','4':'RX0+','6':'RX0-','9':'TX1+','11':'TX1-','10':'RX1+','12':'RX1-','15':None,'17':None,'16':None,'18':None,'21':None,'23':None,'22':None,'24':None,
 '27':'REFCLK+','29':'REFCLK-','28':'I2C_SCL','30':'I2C_SDA','32':'INT#','33':'PERST#','35':'CLKREQ#','36':'MB_UART_TX','38':'MB_UART_RX','37':'WAKE#','41':'P2_USB_D+','43':'P2_USB_D-','42':'GND','44':'DB_PWR_GOOD','46':'P2_GPIO0','48':'P2_GPIO1','50':'DB_3V3','52':'DB_3V3','MP':'GND'})
p.update({str(i):'DB_5V' for i in (47,49,51,53,55,57,59)})
add('P2','Connector_Generic_MountingPin','Conn_02x30_Odd_Even_MountingPin','DF40C-60DP-0.4V(51)',p,'Connector_Hirose_DF40:Hirose_DF40C-60DP-0.4V_2x30-1MP_P0.4mm',lcsc='C424647')
grp('PCIe transmit coupling, FPGA to bridge')
for l in (0,1):
    for s in '+-':C('220nF',f'PCIE_TX{l}{s}',f'RX{l}{s}','C2')
grp('100 MHz reference clock coupling','Place next to the FPGA.')
for s in '+-':C('100nF',f'REFCLK{s}',f'PCIE_REFCLK{s}','C2')
grp('Sidebands','CLKREQ# held low: clock always requested. WAKE# and P2 USB are optional, not fitted.')
R('100R','CLKREQ#','GND');R('0R','WAKE#','FPGA_WAKE#',dnp=True)
R('0R','P2_USB_D+','USB_D+',dnp=True);R('0R','P2_USB_D-','USB_D-',dnp=True)
grp('Input capacitors')
C('10uF 10V','DB_5V',f='C6');C('100nF','DB_5V');C('22uF 6.3V','DB_3V3',f='C6');C('100nF','DB_3V3')
FLG('DB_5V','DB_3V3','GND')

sheet('fpga_serdes','FPGA transceivers and SFP+ reference clock')
grp('U2 SerDes: PCIe on lanes 0 and 1, SFP+ on lane 3','Lane and clock choice follows Gowin\'s IP library files. It still has to be proven by a build in Gowin EDA.')
U2(1,{'A2':'TX0+','A1':'TX0-','B3':'PCIE_TX0+','C3':'PCIE_TX0-','A4':'TX1+','A5':'TX1-','B6':'PCIE_TX1+','C6':'PCIE_TX1-','A13':'SFP_RD+','A14':'SFP_RD-','C12':'SFP_TD+','B12':'SFP_TD-','A8':'PCIE_REFCLK+','A7':'PCIE_REFCLK-','C10':'SFP_REFCLK+','B10':'SFP_REFCLK-'})
grp('156.25 MHz LVDS oscillator for 10G and 1G')
add('Y2','Oscillator','SiT9365xx-xBx-xxE','SX3DF156.250B20F30DNN',{'1':'OSC_OE','2':None,'3':'GND','4':'OSC_OUT+','5':'OSC_OUT-','6':'VDD_OSC'},'Rev13DB:Oscillator_SMD3225-6P_SX3DF',lcsc='C5179993')
R('10k','VDD_OSC','OSC_OE');FB('DB_3V3','VDD_OSC');C('10uF 6.3V','VDD_OSC');C('100nF','VDD_OSC');FLG('VDD_OSC')
for s in '+-':C('100nF',f'OSC_OUT{s}',f'SFP_REFCLK{s}','C2')

sheet('fpga_config','FPGA configuration, JTAG and flash')
grp('U2 banks 2, 3 and 4 (3.3 V)')
U2(2,{'G2':'JTAG_TCK','G3':'JTAG_TMS','J3':'JTAG_TDI','J2':'JTAG_TDO','H2':'PERST#','H3':'SSPI_CLK','P1':'SSPI_CS_N','L3':'FPGA_DONE','M12':'FPGA_READY','M3':'FPGA_RECONFIG_N','N1':'FPGA_MODE1','N2':'FPGA_MODE0','L14':'CFG_CCLK_R','L13':'CFG_CS#','M13':'CFG_IO0','K14':'CFG_IO1','K13':'CFG_IO2','M14':'CFG_IO3'})
grp('Strapping (UG984E, UG720E)','MODE[1:0] = 11: load from flash (MSPI). JTAG works in every mode.')
for n in ('FPGA_MODE1','FPGA_MODE0','FPGA_READY','FPGA_DONE','FPGA_RECONFIG_N','SSPI_CS_N','SSPI_CLK'):R('4k7','DB_3V3',n)
R('4k7','JTAG_TCK','GND')
grp('U3: 128 Mbit configuration flash, x4','Two images fit: the FPGA\'s second boot address is 8 MB.')
add('U3','Memory_Flash','W25Q128JVP','W25Q128JVPIQ',{'1':'CFG_CS#','2':'CFG_IO1','3':'CFG_IO2','4':'GND','5':'CFG_IO0','6':'CFG_CCLK','7':'CFG_IO3','8':'DB_3V3','9':'GND'},lcsc='C190862')
R('22R','CFG_CCLK_R','CFG_CCLK')
for n in ('CFG_CS#','CFG_IO2','CFG_IO3'):R('4k7','DB_3V3',n)
C('100nF','DB_3V3');C('1uF','DB_3V3')
grp('Test points');TP('JTAG_TCK','JTAG_TMS','JTAG_TDI','JTAG_TDO','FPGA_RECONFIG_N','FPGA_DONE')

sheet('fpga_io','FPGA general I/O')
grp('U2 bank 1 (3.3 V)','FPGA_CLK comes from the RP2040 and enters on a global clock pin: a free running clock for the logic.')
U2(3,{'J12':'MCU_TO_FPGA','M8':'FPGA_TO_MCU','H13':'FPGA_CLK','H14':'SFP_RX_LOS','N13':'FPGA_WAKE#','N14':'P2_GPIO1','P14':'P2_GPIO0'})
grp('U2 MIPI pins: not used, left open');U2(4,{})

sheet('fpga_power','FPGA supplies')
grp('U2 supply and ground balls')
pw={'VCC':'+0V93','VDDAQ0':'VDDA_0V92','VDDTQ0':'VDDT_0V92','VDDAM':'VDDAM_0V92','VDDHAQ0':'VDDH_1V8','VDDXM':'VDDXM_1V8','VCCX':'VCCX_3V3','VCCIO1':'DB_3V3','VCCIO2':'DB_3V3','VCCIO3':'DB_3V3','VCCIO4':'DB_3V3','VCCLDO':'+1V2','VDD12M':'VDD12M_1V2','VEFUSE':'GND'}
U2(5,{b:pw[BALL[b]['Name']] for b in UN[4]});U2(6,{b:'GND' for b in UN[5]})
grp('Core 0.93 V (allowed 0.87 to 1.03 V): one 100 nF per ball','Capacitor values on this sheet are my choice. Gowin\'s guides ask for a bead and ceramic capacitors per rail but give no values for this package.')
C('10uF 6.3V','+0V93',n=2);C('100nF','+0V93',f='C2',n=8)
for t,src,dst,nb in (('SerDes analog VDDA','+0V92','VDDA_0V92',4),('SerDes termination VDDT (own bead: noisy)','+0V92','VDDT_0V92',1),('MIPI analog VDDAM','+0V92','VDDAM_0V92',2),('SerDes high supply VDDH','+1V8','VDDH_1V8',2),('MIPI VDDXM','+1V8','VDDXM_1V8',1),('MIPI VDD12M','+1V2','VDD12M_1V2',1),('Auxiliary VCCX: comes up before the core','DB_3V3','VCCX_3V3',3)):
    grp(t);FB(src,dst);C('10uF 6.3V',dst);C('100nF',dst,f='C2',n=nb);FLG(dst)
grp('I/O banks 1 to 4 and VCCLDO');C('10uF 6.3V','DB_3V3');C('100nF','DB_3V3',f='C2',n=5);C('1uF','+1V2');C('100nF','+1V2',f='C2')

sheet('power','Power supplies')
def buck(u,out,rt,rb,en,vout,sense=None):
    sw=out+'_SW';fb=out+'_FB'
    add(u,'Regulator_Switching','TLV62569DBV','TLV62569DBVR',{'1':en,'2':'GND','3':sw,'4':'DB_5V','5':fb},lcsc='C141836')
    L('2.2uH',sw,out+('_RAW' if sense else ''));R(rt,out,fb);R(rb,fb,'GND')
    C('10uF 10V','DB_5V',f='C6');C('100nF','DB_5V');C('22uF 6.3V',out+('_RAW' if sense else ''),f='C6',n=2)
grp('U21: FPGA core, 0.93 V','0.6 V x (1 + 11k / 20k)');buck('U21','+0V93','11k 1%','20k 1%','FPGA_PWR_EN',.93);FLG('+0V93')
grp('U20: 1.2 V for VCCLDO, MIPI and the 0.92 V regulator','0.6 V x (1 + 100k / 100k)');buck('U20','+1V2','100k 1%','100k 1%','FPGA_PWR_EN',1.2);FLG('+1V2')
grp('U23: low noise 0.92 V for the transceivers','0.8 V x (1 + 750 / 4990). Same idea as Gowin\'s kit: 1.2 V buck, then linear regulator.')
add('U23','Regulator_Linear','TPS74801DRC','TPS74801DRCR',{'1':'+1V2','2':'+1V2','3':None,'4':'DB_3V3','5':'FPGA_PWR_EN','6':'GND','7':'LDO_SS','8':'LDO_FB','9':'+0V92','10':'+0V92','11':'GND'},lcsc='C105263')
R('750R 1%','+0V92','LDO_FB');R('4k99 1%','LDO_FB','GND');C('10nF','LDO_SS');C('10uF 6.3V','+1V2');C('1uF','DB_3V3');C('22uF 6.3V','+0V92',f='C6')
grp('U24: 1.8 V for the transceivers')
add('U24','Regulator_Linear','TLV75518PDBV','TLV75518PDBVR',{'1':'DB_3V3','2':'GND','3':'FPGA_PWR_EN','4':None,'5':'+1V8'},lcsc='C2877863');C('1uF','DB_3V3');C('10uF 6.3V','+1V8')
grp('U22: module supply, 3.32 V, up to 2 A, with current measurement','0.6 V x (1 + 453k / 100k). The feedback is taken after the shunt. INA219 address 0x40.')
buck('U22','SFP_3V3','453k 1%','100k 1%','SFP_PWR_EN',3.3,sense=True);R('20mR 1%','SFP_3V3_RAW','SFP_3V3','R8')
add('U25','Sensor_Energy','INA219AxDCN','INA219AIDCNR',{'1':'SFP_3V3_RAW','2':'SFP_3V3','3':'GND','4':'DB_3V3','5':'MON_SCL','6':'MON_SDA','7':'GND','8':'GND'},lcsc='C87469')
C('100nF','DB_3V3');R('4k7','DB_3V3','MON_SCL');R('4k7','DB_3V3','MON_SDA');FLG('SFP_3V3')
grp('Enables: everything off until the RP2040 switches it on');R('10k','FPGA_PWR_EN','GND');R('10k','SFP_PWR_EN','GND')
grp('Test points');TP('+0V93','+0V92','+1V2','+1V8','SFP_3V3','GND')

sheet('mcu','Control MCU')
grp('U12: RP2040','GPIO 6 and 7 use I2C1 (mainboard side), GPIO 4 and 5 use I2C0 (module). The INA219 on GPIO 2 and 3 needs a PIO I2C.')
gp=['MB_UART_RX','MB_UART_TX','MON_SDA','MON_SCL','SFP_SDA','SFP_SCL','I2C_SDA','I2C_SCL','INT#','PERST#','JTAG_TCK','JTAG_TDI','JTAG_TDO','JTAG_TMS','FPGA_RECONFIG_N','FPGA_DONE','FPGA_READY','FPGA_PWR_EN','SFP_PWR_EN','DB_PWR_GOOD','MCU_TO_FPGA','FPGA_CLK_R','SFP_TX_FAULT_R','SFP_RS0_R','SFP_RS1_R','SFP_TX_DISABLE_R','VSENSE_5V','SFP_MOD_ABS','SFP_RX_LOS','FPGA_TO_MCU']
gpin=[2,3,4,5,6,7,8,9,11,12,13,14,15,16,17,18,27,28,29,30,31,32,34,35,36,37,38,39,40,41]
m={str(a):n for a,n in zip(gpin,gp)};m.update({str(i):'DB_3V3' for i in (1,10,22,33,42,49,43,44,48)})
m.update({'19':'GND','57':'GND','20':'XTAL_IN','21':'XTAL_OUT_R','23':'DVDD_1V1','50':'DVDD_1V1','45':'DVDD_1V1','24':'SWCLK','25':'SWDIO','26':'RUN','46':'USB_DM_R','47':'USB_DP_R','51':'QSPI_SD3','52':'QSPI_SCLK','53':'QSPI_SD0','54':'QSPI_SD2','55':'QSPI_SD1','56':'QSPI_SS#'})
add('U12','MCU_RaspberryPi','RP2040','RP2040',m,lcsc='C2040')
grp('Decoupling');C('1uF','DB_3V3');C('100nF','DB_3V3',n=8);C('1uF','DVDD_1V1');C('100nF','DVDD_1V1',n=2)
grp('Clock, 12 MHz (20 pF crystal)')
add('Y1','Device','Crystal_GND24','X322512MSB4SI 12MHz',{'1':'XTAL_IN','3':'XTAL_OUT','2':'GND','4':'GND'},'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',lcsc='C9002')
R('1k','XTAL_OUT_R','XTAL_OUT');C('33pF','XTAL_IN');C('33pF','XTAL_OUT')
grp('U13: 16 Mbit program flash')
add('U13','Memory_Flash','W25Q128JVP','W25Q16JVUXIQ',{'1':'QSPI_SS#','2':'QSPI_SD1','3':'QSPI_SD2','4':'GND','5':'QSPI_SD0','6':'QSPI_SCLK','7':'QSPI_SD3','8':'DB_3V3','9':'GND'},'Package_SON:Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm',lcsc='C2843335')
C('100nF','DB_3V3');R('10k','DB_3V3','QSPI_SS#');R('1k','QSPI_SS#','BOOTSEL');R('10k','DB_3V3','RUN')
grp('J4: SWD and USB for programming and debug','Pin 1 is the 3.3 V reference for the debug probe. Do not feed the board through it.')
add('J4','Connector_Generic_MountingPin','Conn_01x06_MountingPin','SM06B-SRSS-TB',{'1':'DB_3V3','2':'SWCLK','3':'SWDIO','4':'GND','5':'USB_D-','6':'USB_D+','MP':'GND'},'Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal',lcsc='C160405')
R('27R','USB_DP_R','USB_D+');R('27R','USB_DM_R','USB_D-')
grp('FPGA clock, 5 V measurement (half of DB_5V)');R('22R','FPGA_CLK_R','FPGA_CLK');R('100k 1%','DB_5V','VSENSE_5V');R('100k 1%','VSENSE_5V','GND');C('100nF','VSENSE_5V')
grp('Mainboard I2C pull-ups');R('4k7','DB_3V3','I2C_SCL');R('4k7','DB_3V3','I2C_SDA');R('10k','DB_3V3','INT#')
grp('Test points','BOOTSEL to GND at power-up starts the USB loader.');TP('BOOTSEL','RUN','GND')

sheet('sfp','SFP+ socket')
grp('J3: SFP+ connector and cage','The module has its own AC coupling on both data pairs. The J3 footprint holds the connector and the cage; it matches both HCTL drawings.','Board thickness: 1.57 mm or more (cage drawing), planned 1.6 mm. The cage legs are 3 mm long.')
add('J3','Interface_Optical','SFP+','HC-SFP-20P',{**{i:'GND' for i in ('1','10','11','14','17','20','CAGE')},'2':'SFP_TX_FAULT','3':'SFP_TX_DISABLE','4':'SFP_SDA','5':'SFP_SCL','6':'SFP_MOD_ABS','7':'SFP_RS0','8':'SFP_RX_LOS','9':'SFP_RS1','12':'SFP_RD-','13':'SFP_RD+','15':'SFP_VCCR','16':'SFP_VCCT','18':'SFP_TD+','19':'SFP_TD-'},'Connector:Connector_SFP_and_Cage',lcsc='C2897291')
add('MP1','Mechanical','Housing','SFP+ cage HC-SFP-01L',{},'',lcsc='C2897292')
grp('Module supply filters')
for r in 'TR':
    L('1uH','SFP_3V3','SFP_VCC'+r);C('22uF 6.3V','SFP_VCC'+r,f='C6');C('100nF','SFP_VCC'+r);FLG('SFP_VCC'+r)
grp('Pull-ups to the switched module supply');
for n in ('SFP_SDA','SFP_SCL','SFP_TX_FAULT','SFP_RX_LOS'):R('4k7','SFP_3V3',n)
grp('Module detect works with the module supply off');R('10k','DB_3V3','SFP_MOD_ABS')
grp('Series resistors: protect against modules that drive pins 2 and 7 (console on some GPON sticks)')
for n in ('SFP_TX_FAULT','SFP_TX_DISABLE','SFP_RS0','SFP_RS1'):R('1k',n+'_R',n)
# ---------------------------------------------------------------- write
root=uid('root');used={};audit=[]
def getsym(lib,name):
    k=f'{lib}:{name}'
    if k not in used:used[k]=fpga() if lib=='Rev13DB' else libsym(lib,name)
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
                assert fp or ref[0]=='#' or ref=='MP1',ref
                if name in('TestPoint','PWR_FLAG'):tx,t1,t2,j=cx,cy-7.4,cy-5.4,'(effects (font (size 1.27 1.27)))'
                elif name=='Housing':tx,t1,t2,j=cx+7,cy-1.1,cy+1.1,fnt(1.27)
                elif small:tx,t1,t2,j=cx+2,cy-1.1,cy+1.1,fnt(1.27)
                else:tx,t1,t2,j=cx,cy-hi-5,cy-hi-2.4,'(effects (font (size 1.6 1.6) bold))'
                e=f'(property "LCSC" "{lcsc}" (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) ' if lcsc else ''
                rh='(hide yes) ' if ref[0]=='#' else ''
                out.append(f'(symbol (lib_id "{lib}:{name}") (at {cx:.2f} {cy:.2f} 0) (unit {unit}) (exclude_from_sim no) (in_bom {"no" if ref[0]=="#" or name=="TestPoint" else "yes"}) (on_board {"no" if ref=="MP1" else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid "{uid(ref,unit)}") (property "Reference" {Q(ref)} (at {tx:.2f} {t1:.2f} 0) {rh}{j}) (property "Value" {Q(val)} (at {tx:.2f} {t2:.2f} 0) {rh}{j}) (property "Footprint" {Q(fp)} (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) {e}(instances (project "{PROJ}" (path "/{root}/{uid("s",sh)}" (reference {Q(ref)}) (unit {unit})))))')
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
    open(f'{OUT}/{sh}.kicad_sch','w').write(f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{uid("f",sh)}") (paper "User" {W} {H:.0f}) (title_block (title "Daughterboard: {title}") (rev "13.2") (comment 1 "DRAFT - NOT FOR FABRICATION")) (lib_symbols {ls}) {chr(10).join(body)})')
ss=[]
for i,(sh,title,_) in enumerate(SH):
    X=30+(i%2)*125;Y=60+(i//2)*28
    ss.append(f'(sheet (at {X} {Y}) (size 105 16) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid("s",sh)}") (property "Sheetname" "{sh}" (at {X} {Y-1} 0) (effects (font (size 1.8 1.8)) (justify left bottom))) (property "Sheetfile" "{sh}.kicad_sch" (at {X} {Y+17} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "{PROJ}" (path "/{root}" (page "{i+2}")))))')
    ss.append(f'(text {Q(title)} (exclude_from_sim no) (at {X+3} {Y+8} 0) {fnt(2)} (uuid "{uid("st",sh)}"))')
for i,(t,z) in enumerate((('Framework 13 SFP+ card: FPGA daughterboard Rev 13.2',4),('DRAFT. DO NOT FABRICATE. Open points are in REPORT.md.',2.5),('Mainboard (USB4 to PCIe bridge)  >  P2  >  U2 FPGA, PCIe x2 to 10G Ethernet  >  J3 SFP+.  U12 RP2040 controls power, module and FPGA loading.',2))):
    ss.append(f'(text {Q(t)} (exclude_from_sim no) (at 30 {28+i*8} 0) {fnt(z)} (uuid "{uid("rt",i)}"))')
open(f'{OUT}/{PROJ}.kicad_sch','w').write(f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{root}") (paper "A4") (title_block (title "SFP+ card daughterboard") (rev "13.2") (comment 1 "DRAFT - NOT FOR FABRICATION")) (lib_symbols) {" ".join(ss)} (sheet_instances (path "/" (page "1"))))')
open(f'{OUT}/Rev13DB.kicad_sym','w').write(f'(kicad_symbol_lib (version 20251024) (generator "gen") (generator_version "10.0") {dump(fpga()).replace("Rev13DB:GW5AT-LV15MG132","GW5AT-LV15MG132")})')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "Rev13DB")(type "KiCad")(uri "${KIPRJMOD}/Rev13DB.kicad_sym")(options "")(descr "")))\n')
open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table (version 7) (lib (name "Rev13DB")(type "KiCad")(uri "${KIPRJMOD}/Rev13DB.pretty")(options "")(descr "")))\n')
if not os.path.exists(f'{OUT}/{PROJ}.kicad_pro'):open(f'{OUT}/{PROJ}.kicad_pro','w').write('{"meta":{"filename":"%s.kicad_pro","version":3}}\n'%PROJ)
# footprints
os.makedirs(f'{OUT}/Rev13DB.pretty',exist_ok=True)
def fpfile(name,descr,pads,hw,hh,mark,h=None):
    c=.25 if h is None else .5
    ln=lambda a,b,l,wd:f'(fp_line (start {a[0]:g} {a[1]:g}) (end {b[0]:g} {b[1]:g}) (stroke (width {wd}) (type solid)) (layer "{l}"))'
    box=lambda x,y,l,wd:' '.join(ln(a,b,l,wd) for a,b in (((-x,-y),(x,-y)),((x,-y),(x,y)),((x,y),(-x,y)),((-x,y),(-x,-y))))
    open(f'{OUT}/Rev13DB.pretty/{name}.kicad_mod','w').write(f'(footprint "{name}" (version 20241229) (generator "gen") (layer "F.Cu") (descr "{descr}")\n(property "Reference" "REF**" (at 0 {-hh-1.6:g} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n(property "Value" "{name}" (at 0 {hh+1.6:g} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n(attr smd)\n{box(hw,hh,"F.Fab",.1)}\n{box(hw+c,hh+c,"F.CrtYd",.05)}\n{box(hw+.12,hh+.12,"F.SilkS",.12) if h else ""}\n(fp_circle (center {mark[0]} {mark[1]}) (end {mark[0]+.15:g} {mark[1]}) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))\n'+'\n'.join(pads)+'\n)\n')
rows='ABCDEFGHJKLMNP'
fpfile('Gowin_MG132_8x8mm_P0.5mm','Gowin MG132, 132 balls, 8x8 mm, 0.5 mm pitch, 0.25 mm pads (UG983E 1.2.8E figures 4-7 and 4-8), height 1.35 mm max',
 [f'(pad "{b}" smd circle (at {-3.25+.5*(kb(b)[1]-1):g} {-3.25+.5*rows.index(kb(b)[0]):g}) (size 0.25 0.25) (property pad_prop_bga) (layers "F.Cu" "F.Mask" "F.Paste"))' for b in sorted(BALL,key=kb)],4,4,(-4.5,-4.5),h=1)
fpfile('Oscillator_SMD3225-6P_SX3DF','SX3DF 3.2x2.5 mm 6 pin oscillator, land pattern from the data sheet: pads 0.86x1.05, columns 1.24, rows 1.85',
 [f'(pad "{i+1}" smd rect (at {x:g} {y:g}) (size 0.86 1.05) (layers "F.Cu" "F.Mask" "F.Paste"))' for i,(x,y) in enumerate(((-1.24,.925),(0,.925),(1.24,.925),(1.24,-.925),(0,-.925),(-1.24,-.925)))],1.7,1.45,(-2.05,1.7))
with open(f'{OUT}/PIN_NETS.csv','w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','Pin','Value','Net']);w.writerows(audit)
print(sum(1 for _,_,g in SH for a in g for p in a[2] if p[0][0]!='#'),'symbols')
