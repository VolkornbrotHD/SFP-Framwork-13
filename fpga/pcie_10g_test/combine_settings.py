"""Repairs the transceiver settings that Gowin's IP generator writes for PCIe Gen3 x2 (lanes 0,1) + 10G Ethernet (lane 3) on GW5AT-15.
Usage: python3 -I combine_settings.py <generated serdes folder> <Gowin folder> <output.csr> [<usbc-sfp folder>, for the cross-check]
Why: the generator writes the 10G part first and a fixed PCIe part after it. The PCIe part marks lane 3 as unused, the 10G part marks lane 1 as unused.
The meaning of the registers is concluded by comparing Gowin's files with each other. Gowin does not document it. Not tested on a chip."""
import os,re,subprocess,sys,tempfile
src,gowin,out=map(os.path.abspath,sys.argv[1:4])
CONV=gowin+'/IDE/bin/serdes_toml_to_csr.dist/serdes_toml_to_csr_15k.bin'
def writes(t):return [(int(a,16),int(b,16)) for a,b in re.findall(r'upar_write_driver\((0x\w+),\s*(0x\w+)\)',t)]
def convert(toml):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/q.toml','w').write(toml)
        r=subprocess.run([CONV,d+'/q.toml','-o',d+'/q.csr'],capture_output=True,text=True)
        assert os.path.exists(d+'/q.csr'),r.stdout+r.stderr
        return writes(open(d+'/q.csr').read())
toml=open(src+'/serdes_tmp.toml').read();eth=convert(toml)
pcie=writes(open(src+'/pcie_controller/temp/pcie/pcie_configure.csr').read());gen=writes(open(src+'/serdes.csr').read())
assert gen==eth+pcie,'the generator no longer simply appends the PCIe part: check again before using this script'
LANE01={0x800200,0x800202,0x800400,0x800402}                                   # 10G part: PCIe lanes "unused"
LANE3={0x800800,0x800802,0x808868,0x80a604,0x8009a6,0x808534,0x808538}         # PCIe part: lane 3 "unused", its PLL in reset
MASK=0x800b91                                                                  # lanes in use, bits 8 to 11
res=[w for w in eth if w[0] not in LANE01]+[(a,b|0x800 if a==MASK else b) for a,b in pcie if a not in LANE3]+[(0x80a604,0x22233)]
open(out,'w').write(''.join('upar_write_driver(0x%06x,0x%08X)\n'%w for w in res))
g,f=dict(gen),dict(res);cols=[g,f];names='register  generator   repaired'
if len(sys.argv)>4:   # let the converter plan 8 Gbit/s lanes 0,1 next to our lane 3 and compare
    th=open(sys.argv[4]+'/fpga/gowin_serdes/rev2_quad.toml').read();sec=lambda t,n:re.search(r'(?ms)^\['+re.escape(n)+r'\]\s*$(.*?)(?=^\[|\Z)',t)
    for n in('q0.ln0','q0.ln1'):
        b=re.sub(r'(?m)^(tx|rx)_data_rate\s*=.*$',r'\1_data_rate = "8G"',sec(th,n)[1]);m=sec(toml,n);toml=toml[:m.start(1)]+b+toml[m.end(1):]
    toml=re.sub(r'(?m)^ref_pad0_freq\s*=.*$','ref_pad0_freq = "100M"',toml);cols.append(dict(convert(toml)));names+='   converter, 8G + 8G + 10G'
print(names)
for a in sorted(LANE01|LANE3|{MASK}):print('%06x  '%a+'  '.join('%9s'%('%x'%c[a] if a in c else '-') for c in cols))
print('shared by all lanes, PCIe value kept, needs a test on a chip:')
for a in(0x808760,0x800ad4,0x800ad5,0x808920,0x808924,0x808928,0x80892c):print('%06x  10G part %x, PCIe part %x'%(a,dict(eth)[a],dict(pcie)[a]))
