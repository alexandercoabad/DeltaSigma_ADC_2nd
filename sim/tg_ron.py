"""On-resistance of the loop's transmission gate vs input voltage and corner (the 1.8 V TG has a hole at mid-supply when both devices are weak: cold and slow).
usage: SKY130PR=... python3 sim/tg_ron.py [width_multiple (default 4 = nfet 2 / pfet 6 um)]"""
import os, sys
os.environ.setdefault('DEVSET','1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'common'))
import numpy as np, amp_core, simlib
sc=float(sys.argv[1]) if len(sys.argv)>1 else 4.0
m=amp_core.mos
def ron(corner,temp):
    s="Vdda vdda 0 1.8\nVen en 0 1.8\nVenb enb 0 0\nVv v 0 0.9\nVa a v 0.005\nVb b v -0.005\n"
    s+=m("n",'n','a','en','b','0',0.5*sc,0.15)+m("p",'p','a','enb','b','vdda',1.5*sc,0.15)
    s+=".control\ndc Vv 0.2 1.6 0.1\nwrdata OUT i(Va)\nquit\n.endc\n"
    a,_=simlib.run(s,corner=corner,temp=temp,tag='ron',timeout=60)
    return a[:,0],0.010/np.abs(a[:,1])
print(f"TG on-resistance (kohm), width {sc:g}x (nfet {0.5*sc:g} / pfet {1.5*sc:g} um), enable 1.8 V; vin = 0.4 0.5 0.6 0.7 0.8 0.9 1.0 1.1 1.2 1.4 V")
for c,T in [('tt',27),('ss',125),('ff',-40),('tt',-40),('ss',-40)]:
    v,r=ron(c,T); print(f"{c}/{T:>4}:"," ".join(f"{r[np.argmin(abs(v-x))]/1e3:7.1f}" for x in (0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.4)))
