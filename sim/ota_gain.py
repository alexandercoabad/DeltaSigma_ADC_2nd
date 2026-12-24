"""Open-loop DC gain, quiescent current and output resistance of the loop's inverter OTA (the same cells as dsm2_sc.py) vs corner/temperature.
The gate sits at the replica vcm + dv; gain = |d vout / d dv| where vout = vcm (the closed-loop operating point of the integrator). No load, no feedback: this is the amplifier's own DC gain (a lower bound on what the loop needs).
usage: SKY130PR=... python3 ota_gain.py [corner:temp ...]"""
import os, sys
os.environ.setdefault('DEVSET','1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'common'))
import numpy as np, amp_core, simlib
def one(corner,temp):
    k=4.0; s="Vdda vdda 0 1.8\n"
    s+=amp_core.mos("rhp",'p','rcp','0','vdda','vdda',amp_core.HDR_W/k,0.5)+amp_core.mos("rp",'p','vcm','vcm','rcp','rcp',amp_core.WP/k,amp_core.L)
    s+=amp_core.mos("rn",'n','vcm','vcm','rcn','0',amp_core.WN/k,amp_core.L)+amp_core.mos("rhn",'n','rcn','vdda','0','0',amp_core.FTR_W/k,0.5)
    s+=amp_core.mos("hp1",'p','vcp','0','vdda','vdda',amp_core.HDR_W,0.5)+amp_core.mos("p1",'p','out','g','vcp','vcp',amp_core.WP,amp_core.L)
    s+=amp_core.mos("n1",'n','out','g','vcn','0',amp_core.WN,amp_core.L)+amp_core.mos("hn1",'n','vcn','vdda','0','0',amp_core.FTR_W,0.5)
    s+="Vdv dv 0 0\nBg g 0 V = v(vcm) + v(dv)\n"
    s+=".control\nsave all\ndc Vdv -0.15 0.15 0.0005\nwrdata OUT v(dv) v(out) v(vcm) i(Vdda)\nquit\n.endc\n"
    a,_=simlib.run(s,corner=corner,temp=temp,tag='otag')
    dv,out,vcm,idd=a[:,1],a[:,3],a[:,5],a[:,7]
    sl=np.gradient(out,dv); i0=int(np.argmin(abs(out-vcm)))   # operating point: output = vcm (closed-loop, self-biased)
    return dict(corner=corner,temp=temp,vcm=float(vcm[i0]),dv_at_out_eq_vcm_mV=float(dv[i0]*1e3),gain_at_out_eq_vcm=float(abs(sl[i0])),gain_peak=float(abs(sl).max()),Iq_uA=float(-idd[i0]*1e6))
if __name__=="__main__":
    cases=[tuple(c.split(':')) for c in sys.argv[1:]] or [('tt','27'),('ss','125'),('ff','-40'),('ss','27'),('tt','125'),('ss','-40')]
    for c,t in cases:
        try: r=one(c,float(t)); print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()},flush=True)
        except Exception as e: print(c,t,'failed',str(e)[-200:])
