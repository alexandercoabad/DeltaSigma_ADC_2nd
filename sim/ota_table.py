"""Static transfer curve of the loop's inverter OTA (same cells as dsm2_sc.py): out - vcm against dv = v(g) - vcm, unloaded, at the replica vcm.
usage: SKY130PR=... [OTA_L= OTA_WN= OTA_WP= OTA_HDR= OTA_FTR=] python3 ota_table.py corner temp out.txt
Writes two columns (dv, out - vcm) in volts, 0.1 mV steps over +-20 mV (the OTA is saturated beyond that), plus flat end points at +-0.15 V.
Used by dsm2_sc.py with ideal_ota=1 and the environment variable OTA_TBL=<file>: the OTA is replaced by an ideal static (memoryless, zero-impedance) copy of this curve."""
import os, sys
os.environ.setdefault('DEVSET','1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'common'))
import numpy as np, amp_core, simlib
corner, temp, outf = sys.argv[1], float(sys.argv[2]), sys.argv[3]
k=4.0; s="Vdda vdda 0 1.8\n"
s+=amp_core.mos("rhp",'p','rcp','0','vdda','vdda',amp_core.HDR_W/k,0.5)+amp_core.mos("rp",'p','vcm','vcm','rcp','rcp',amp_core.WP/k,amp_core.L)
s+=amp_core.mos("rn",'n','vcm','vcm','rcn','0',amp_core.WN/k,amp_core.L)+amp_core.mos("rhn",'n','rcn','vdda','0','0',amp_core.FTR_W/k,0.5)
s+=amp_core.mos("hp1",'p','vcp','0','vdda','vdda',amp_core.HDR_W,0.5)+amp_core.mos("p1",'p','out','g','vcp','vcp',amp_core.WP,amp_core.L)
s+=amp_core.mos("n1",'n','out','g','vcn','0',amp_core.WN,amp_core.L)+amp_core.mos("hn1",'n','vcn','vdda','0','0',amp_core.FTR_W,0.5)
s+="Vdv dv 0 0\nBg g 0 V = v(vcm) + v(dv)\n"
s+=".control\nsave all\ndc Vdv -0.02 0.02 0.0001\nwrdata OUT v(dv) v(out) v(vcm)\nquit\n.endc\n"
a,_=simlib.run(s,corner=corner,temp=temp,tag='otbl')
dv,out,vcm=a[:,1],a[:,3],a[:,5]; y=out-vcm
dv=np.concatenate([[-0.15],dv,[0.15]]); y=np.concatenate([[y[0]],y,[y[-1]]])
np.savetxt(outf,np.c_[dv,y],fmt='%.7g')
g=np.gradient(y[1:-1],dv[1:-1]); print('points',len(dv),'peak |gain|',abs(g).max(),'out-vcm range',y.min(),y.max(),'dv at out=vcm (mV)',dv[1:-1][np.argmin(abs(y[1:-1]))]*1e3)
