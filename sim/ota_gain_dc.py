"""DC gain of one full-size OTA core (header, PMOS, NMOS, footer; gate swept around the vcm replica voltage, output open) for the sizing/threshold variants of dsm2-lvt, at ss/-40 (1.62 V) and tt/125 (1.8 V).
Prints the output range relative to vcm and the |dVout/dVin| at out = vcm, at -0.35 V and at +0.35 V (the loop's out1 swings about +-0.36 V). Needs SKY130PR and ngspice. DC only; 27 Dec 2026."""
import os,sys
assert os.environ.get('SKY130PR'), 'set SKY130PR'
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common')); sys.path.insert(0,HERE)
import amp_core, simlib, numpy as np
def ota(corner,temp,vdd,wp,wn,l=1.0,hdr=60,ftr=20,lp=False,ln=False):
    R=os.environ['SKY130PR']
    inc="".join(f'.include "{R}/cells/{d}/sky130_fd_pr__{d}__{corner}.corner.spice"\n.include "{R}/cells/{d}/sky130_fd_pr__{d}__mismatch.corner.spice"\n' for d in ("nfet_01v8_lvt","pfet_01v8_lvt")) if (lp or ln) else ""
    def m(name,kind,d,g,s,b,W,L,lvt):
        mod=('nfet' if kind=='n' else 'pfet')+'_01v8'+('_lvt' if lvt else ''); w,n=amp_core.split(W)
        return ''.join(f"X{name}_{i} {d} {g} {s} {b} sky130_fd_pr__{mod} w={w:.4f} l={L} nf=1\n" for i in range(n))
    # replica gives vcm; OTA 4x replica -> use full-size OTA with gate swept
    b=inc+f"Vdda vdda 0 {vdd}\n"+m("rhp",'p','rcp','0','vdda','vdda',hdr/4,0.5,False)+m("rp",'p','vcm','vcm','rcp','rcp',wp/4,l,lp)+m("rn",'n','vcm','vcm','rcn','0',wn/4,l,ln)+m("rhn",'n','rcn','vdda','0','0',ftr/4,0.5,False)
    b+=m("hp",'p','vcp','0','vdda','vdda',hdr,0.5,False)+m("p",'p','out','g','vcp','vcp',wp,l,lp)+m("n",'n','out','g','vcn','0',wn,l,ln)+m("hn",'n','vcn','vdda','0','0',ftr,0.5,False)
    b+="Vg g vcm 0\n.control\nop\nlet v0=v(vcm)\ndc Vg -0.03 0.03 0.0005\nwrdata OUT v(out) v(vcm)\n.endc\n"
    a,so=simlib.run(b,corner=corner,temp=temp,tag='gn',timeout=100); return a
for corner,temp,vdd in (('ss',-40,1.62),('tt',125,1.8)):
    print(corner,temp,vdd)
    for lab,kw in (('base 80/80',dict(wp=80,wn=80)),('A lvt 10/10',dict(wp=10,wn=10,lp=True,ln=True)),('B lvt 20/20',dict(wp=20,wn=20,lp=True,ln=True)),('C P-lvt 20 / N 80',dict(wp=20,wn=80,lp=True))):
        a=ota(corner,temp,vdd,**kw); dv=a[:,0]; o=a[:,1]; vcm=a[0,3]
        g=np.abs(np.gradient(o,dv)); o_c=o-vcm
        i0=np.argmin(abs(o_c)); 
        sel=lambda lo,hi: g[(o_c>lo)&(o_c<hi)]
        mid=sel(-0.05,0.05); lo=sel(-0.4,-0.3); hi=sel(0.3,0.4)
        print(f"  {lab:20s} out range {o.min()-vcm:+.2f}..{o.max()-vcm:+.2f}  gain at out=vcm {mid.mean() if len(mid) else float('nan'):.0f}  at -0.35 {lo.mean() if len(lo) else float('nan'):.0f}  at +0.35 {hi.mean() if len(hi) else float('nan'):.0f}  peak {g.max():.0f}")
