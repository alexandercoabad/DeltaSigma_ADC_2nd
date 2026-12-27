"""Static transfer curve of the common-source OTA with a PMOS current-source load (dsm2_fd.py, ota_cs > 0) and of the old inverter OTA, at one corner; the same curves feed sim/bm_static.py.
usage: SKY130PR=... [OTA_L= OTA_WN=] python3 ota_cs_dc.py corner temp vdd topo(inv|cs) [ib_uA] [cs_wp] [cs_l] out.txt
Prints: quiescent current of the stage, vcm, peak |gain|, gain at out-vcm = -0.3 / 0 / +0.3 V, and the behavioural-loop HD3/HD2 (single-ended loop, bm_static) at 0.15 and 0.25 V per side.
DC operating point and static curve only (no settling, noise, charge injection)."""
import os, sys
os.environ.setdefault('DEVSET','1v8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common')); sys.path.insert(0,HERE)
import numpy as np, amp_core, simlib
try: import bm_static
except ImportError: bm_static=None
corner,temp,vdd,topo=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
ib=float(sys.argv[5])*1e-6 if len(sys.argv)>6 else 0.0; cwp=float(sys.argv[6]) if len(sys.argv)>7 else 40.0; cl=float(sys.argv[7]) if len(sys.argv)>8 else 1.0
outf=sys.argv[-1]; m=amp_core.mos; k=4.0; R=8.0
s=f"Vdda vdda 0 {vdd}\n"
if topo=='cs':
    s+=m("bpref",'p','vbp','vbp','vdda','vdda',cwp/R,cl)+(f"Ibp vbp 0 {ib/R:.6g}\n" if not float(os.environ.get('REF_R','0')) else f"Rref vdda rfn {os.environ['REF_R']}\n"+m("rfd",'n','rfn','rfn','0','0',10.0,2.0)+m("rfo",'n','vbp','rfn','0','0',10.0,2.0))
    s+=m("rlp",'p','vcm','vbp','vdda','vdda',cwp/k,cl)+m("rn",'n','vcm','vcm','0','0',amp_core.WN/k,amp_core.L)
    s+=m("clo",'p','out','vbp','vdda','vdda',cwp,cl)+m("cdo",'n','out','g','0','0',amp_core.WN,amp_core.L)
    s+="Vsense vdda vdda2 0\n"; s=s.replace("Vdda vdda 0","Vdda vdda 0",1)
else:
    s+=m("rhp",'p','rcp','0','vdda','vdda',amp_core.HDR_W/k,0.5)+m("rp",'p','vcm','vcm','rcp','rcp',amp_core.WP/k,amp_core.L)
    s+=m("rn",'n','vcm','vcm','rcn','0',amp_core.WN/k,amp_core.L)+m("rhn",'n','rcn','vdda','0','0',amp_core.FTR_W/k,0.5)
    s+=m("hp1",'p','vcp','0','vdda','vdda',amp_core.HDR_W,0.5)+m("p1",'p','out','g','vcp','vcp',amp_core.WP,amp_core.L)
    s+=m("n1",'n','out','g','vcn','0',amp_core.WN,amp_core.L)+m("hn1",'n','vcn','vdda','0','0',amp_core.FTR_W,0.5)
s=s.replace("Vsense vdda vdda2 0\n","")
s+="Vdv dv 0 0\nBg g 0 V = v(vcm) + v(dv)\n"
s+=".control\nsave all\ndc Vdv -0.02 0.02 0.0001\nwrdata OUT v(dv) v(out) v(vcm) i(Vdda)\nquit\n.endc\n"
a,_=simlib.run(s,corner=corner,temp=temp,tag='otcs')
dv,out,vcm,idd=a[:,1],a[:,3],a[:,5],-a[:,7]; y=out-vcm; i0=len(dv)//2
# current of the stage: total supply current minus the replica branch (replica = 1/4 stage, plus the bias branch 1/R): stage ~ (I - I_rep - I_bias)/1 ; report total and the replica-scaled estimate
print(f"topo {topo} {corner}/{temp:.0f}C/{vdd}V: supply current at dv=0: {idd[i0]*1e6:.1f} uA (stage + 1/4 replica + bias), vcm {vcm[i0]:.3f} V, out(dv=0)-vcm {y[i0]*1e3:.0f} mV")
dvz=dv[np.argmin(abs(y))]; g=np.gradient(y,dv)
def gat(v): j=np.argmin(abs(y-v)); return g[j]
print(f"  dv at out=vcm {dvz*1e3:.2f} mV; peak |gain| {abs(g).max():.0f}; gain at out-vcm -0.3/0/+0.3 V: {gat(-0.3):.0f} / {gat(0.0):.0f} / {gat(0.3):.0f}")
dvx=np.concatenate([[-0.15],dv,[0.15]]); yx=np.concatenate([[y[0]],y,[y[-1]]]); np.savetxt(outf,np.c_[dvx,yx],fmt='%.7g')
c=bm_static.load(outf) if bm_static else None
for amp in ((0.15,0.25) if bm_static else ()):
    b=bm_static.run(c,N=8192,M=7,amp=amp)[0]; N=len(b); w=np.hanning(N+1)[:-1]; P=np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; sig=P[6:9].sum()
    h=lambda kk:10*np.log10(P[kk-1:kk+2].sum()/sig)
    print(f"  behavioural loop {amp} V: HD2 {h(14):.1f} dBc  HD3 {h(21):.1f} dBc")
