"""Asks Gowin's own settings converter whether it accepts our SFP+ lane: Q0 lane 3, 10.3125 Gbit/s, own PLL, 156.25 MHz on clock input 1.
Starts from the transceiver settings of nicko170/usbc-sfp (MIT), which this repository does not contain. No Gowin licence is needed.
Usage: python3 -I check_lane_plan.py <usbc-sfp folder> <Gowin folder>      (a pass does not prove a working link)"""
import os,re,subprocess,sys,tempfile
repo,gowin=map(os.path.abspath,sys.argv[1:3])
CONV=gowin+'/IDE/bin/serdes_toml_to_csr.dist/serdes_toml_to_csr_15k.bin'
base=open(repo+'/fpga/gowin_serdes/rev2_quad.toml').read()
def sec(t,n):return re.search(r'(?ms)^\['+re.escape(n)+r'\]\s*$(.*?)(?=^\[|\Z)',t)
def put(t,n,**k):
    m=sec(t,n);b=k.pop('body',m.group(1))
    for a,v in k.items():
        assert re.search(rf'(?m)^{a}\s*=',b),a
        b=re.sub(rf'(?m)^{a}\s*=.*$',f'{a} = {v}',b)
    return t[:m.start(1)]+b+t[m.end(1):]
def run(toml):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/q.toml','w').write(toml)
        p=subprocess.run([CONV,d+'/q.toml','-o',d+'/q.csr','--comment'],capture_output=True,text=True,timeout=120)
        return p.returncode,p.stdout+p.stderr,open(d+'/q.csr').read() if os.path.exists(d+'/q.csr') else ''
rc,log,csr=run(base);print('their settings, converted here:','identical to theirs' if csr==open(repo+'/fpga/gowin_serdes/rev2_quad.csr').read() else 'DIFFERENT (rc %d)'%rc)
for name,r0,r1,sel in (('156.25 MHz on clock input 1 (our plan)','100M','156.25M',1),('100 MHz PCIe clock instead','100M','156.25M',0),('125 MHz on clock input 1','100M','125M',1)):
    t=put(base,'q0',ref_pad0_freq='"%s"'%r0,ref_pad1_freq='"%s"'%r1)
    t=put(t,'q0.ln3',body=sec(base,'q0.ln2').group(1).replace('"q0.ln2"','"q0.ln3"'),cpll_ref_sel=sel)
    for n in ('q0.ln0','q0.ln1','q0.ln2'):t=put(t,n,enable='false')
    rc,log,csr=run(t);m=re.search(r'ln3\.cpll startup with: RingPLLCfg\((pre_div_ratio=\d+, fb_div_ratio=\d+)',log);e=re.findall(r'(?m)^\w*(?:Error|Exception): .*$',log)
    print('lane 3,',name+':','accepted, '+m[1] if rc==0 and m else 'refused, '+(e[-1] if e else 'rc %d'%rc))
