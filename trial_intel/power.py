"""Power from the 5 V USB-C port with an Intel chip. Bridge, regulator and module figures as in ../rev13_2/POWER_BUDGET.md."""
BRIDGE=2.16+.91+.11;REST=.10/.85;SW=.1
CHIP={'FPGA allowance + MCU (present design)':(1.76+.35-REST,)*2,'82599ES, one port, fibre':(3.4/.88,4.2/.88),'82599ES, one port, DAC':(3.6/.88,4.5/.88),'X710-BM2, one port':(2.8/.88,5.41/.88)}
MOD={'DAC 0.1 W':.1,'class 1, 1.0 W':1.,'class 2, 1.5 W':1.5,'RJ45 2.5 W':2.5}
print('%-40s %s'%('A at 5.0 V, typical / maximum chip',' | '.join('%-16s'%m for m in MOD)))
for c,(t,m) in CHIP.items():print('%-40s %s'%(c,' | '.join('%-16s'%('%.2f / %.2f'%tuple((BRIDGE+REST+x+w/.92+SW)/5 for x in (t,m))) for w in MOD.values())))
print('chip power that would still fit 7.5 W with a class 2 module: %.2f W'%((7.5-BRIDGE-REST-SW-1.5/.92)*.88))
print('1.2 V current, one port, maximum: %.1f A'%((4.5-.21)/1.2))
A=(2*51.7*18.95+2*51.7*35)*1e-6
for h in (12,14):print('outside part of the case %.0f cm2, %d W/m2K: %.0f C per W with no heat into the laptop'%(A*1e4,h,1/(A*h)))
print('PCIe: Gen2 x2 %.1f, Gen2 x4 %.1f Gbit/s after 8b/10b, before packet overhead'%(5*2*.8,5*4*.8))
