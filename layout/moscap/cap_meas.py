"""small-signal capacitance of the extracted moscap vs Vg, per corner.  usage: SKY130PR=... python3 cap_meas.py moscap_ext.spice area_um2"""
import os,sys,math
sys.path.insert(0,'/home/claude/cs/work/sim/common'); os.environ.setdefault('DEVSET','5v0')
import simlib, numpy as np
ext=open(sys.argv[1]).read(); import re; top=re.findall(r"\.subckt (\S+) gnd vcm",ext)[-1]; area=float(sys.argv[2])
f=1e5
for c,t in [('tt',27),('ss',-40),('ff',125),('tt',125),('ss',125),('ff',-40)]:
    row=[]
    for vg in (0.8,1.0,1.2,1.4,1.65,1.9,2.1):
        s=ext+f"Xc 0 vcm {top}\nVg vcm 0 dc {vg} ac 1\n.control\nac lin 1 {f} {f}\nwrdata OUT i(Vg)\nquit\n.endc\n"
        try: a,_=simlib.run(s,corner=c,temp=t,tag='cm')
        except Exception as e: row.append('ERR'); continue
        im=a.reshape(-1)[2]
        row.append(abs(im)/(2*math.pi*f)*1e12)
    print(c,t,' '.join(f"{v:.3f}" if not isinstance(v,str) else v for v in row),'pF at Vg 0.8 1.0 1.2 1.4 1.65 1.9 2.1')
