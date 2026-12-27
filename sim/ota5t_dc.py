"""Static screen of a 5-transistor differential OTA (the topology of the tt-vco-adc integrator, NMOS-input; and a PMOS-input version) as a candidate for the SC integrators of the 2nd-order loop.
usage: SKY130PR=... python3 ota5t_dc.py corner temp vdd type(n|p) itail_uA
1) unity-gain follower (out tied to inn): input common-mode range where out follows the input within 20 mV, with the tail and pair saturated; 2) open-loop gain at the balance point.
Sizes as in tt-vco-adc ota5t: pair 48/3, mirror load 16/2, tail 8/2; tail current from an ideal-reference mirror (1:1 diode of the tail size). DC only."""
import os, sys
os.environ.setdefault('DEVSET','1v8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common'))
import numpy as np, amp_core, simlib
corner,temp,vdd,typ,it=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],float(sys.argv[5])*1e-6
m=amp_core.mos
def core(inp,inn,out):
    if typ=='n':
        s=m("m1",'n','x',inp,'t','0',48,3)+m("m2",'n',out,inn,'t','0',48,3)+m("m3",'p','x','x','vdda','vdda',16,2)+m("m4",'p',out,'x','vdda','vdda',16,2)
        s+=m("m5",'n','t','vbn','0','0',8,2)+m("mbn",'n','vbn','vbn','0','0',8,2)+f"Ib vdda vbn {it:.6g}\n"
    else:
        s=m("m1",'p','x',inp,'t','vdda',48,3)+m("m2",'p',out,inn,'t','vdda',48,3)+m("m3",'n','x','x','0','0',16,2)+m("m4",'n',out,'x','0','0',16,2)
        s+=m("m5",'p','t','vbp','vdda','vdda',8,2)+m("mbp",'p','vbp','vbp','vdda','vdda',8,2)+f"Ib vbp 0 {it:.6g}\n"
    return s
# 1) follower sweep of the input common mode
b=f"Vdda vdda 0 {vdd}\n"+core('in','out','out')+"Vin in 0 0\n.control\nsave all\ndc Vin 0.2 "+f"{vdd-0.2:.3f}"+" 0.02\nwrdata OUT v(in) v(out) i(Vdda)\nquit\n.endc\n"
a,_=simlib.run(b,corner=corner,temp=temp,tag='f5')
vin,vout,idd=a[:,1],a[:,3],-a[:,5]
ok=abs(vout-vin)<0.02; i0=np.median(idd[ok]) if ok.any() else float('nan')
good=ok&(abs(idd-i0)<0.15*i0)
rng=(vin[good].min(),vin[good].max()) if good.any() else None
print(f"{typ}-input 5T {corner}/{temp:.0f}C/{vdd}V, tail {it*1e6:.0f} uA: supply current {i0*1e6:.1f} uA; input CM range (follows within 20 mV, current within 15 %): "+(f"{rng[0]:.2f} to {rng[1]:.2f} V" if rng else "none"))
# 2) open-loop gain at the middle of that range
if rng:
    cm=0.5*(rng[0]+rng[1]); 
    for cmv in (rng[0]+0.05, cm, rng[1]-0.05):
        j=np.argmin(abs(vin-cmv)); vb=vout[j]
        b=f"Vdda vdda 0 {vdd}\n"+core('inp','inn','out')+f"Vn inn 0 {vb}\nVp inp 0 {vb}\n.control\nsave all\nalter Vp dc = {vb-0.01}\ndc Vp {vb-0.01} {vb+0.01} 0.0002\nwrdata OUT v(inp) v(out)\nquit\n.endc\n"
        try:
            a,_=simlib.run(b,corner=corner,temp=temp,tag='g5'); x,y=a[:,1],a[:,3]; g=np.gradient(y,x)
            k=np.argmin(abs(y-vb)); print(f"  input CM {vin[j]:.2f} V: open-loop gain at balance {abs(g[k]):.0f}, peak {abs(g).max():.0f}, output at balance {y[k]:.2f} V, output range over +-10 mV {y.min():.2f} to {y.max():.2f} V")
        except Exception as e: print("  gain run failed",str(e)[:80])
