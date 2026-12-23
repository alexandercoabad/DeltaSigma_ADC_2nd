"""Switched-cap sampling-stage test: how nonlinear is the charge a real switch set transfers? One SC integrator branch (Cs, Ci, ideal high-gain amplifier), single-ended, 4.096 MHz clock."""
import os, subprocess, sys, numpy as np
R=os.environ.get("SKY130PR","./skywater-pdk-libs-sky130_fd_pr")   # git clone https://github.com/google/skywater-pdk-libs-sky130_fd_pr
def lib(c):
    return "\n".join(f'.include "{R}/{x}"' for x in [f"cells/nfet_01v8/sky130_fd_pr__nfet_01v8__{c}.corner.spice",f"cells/pfet_01v8/sky130_fd_pr__pfet_01v8__{c}.corner.spice",
      f"models/corners/{c}/nonfet.spice","r+c/res_typical__cap_typical.spice","models/all.spice",
      "cells/nfet_01v8/sky130_fd_pr__nfet_01v8__mismatch.corner.spice","cells/pfet_01v8/sky130_fd_pr__pfet_01v8__mismatch.corner.spice"]).replace(f'{R}/r+c/',f'{R}/models/r+c/')
T=float(os.environ.get("TP",976e-9)); N=int(os.environ.get("NN",1024)); M=int(os.environ.get("MM",1)); NC=int(os.environ.get("NC",N+30)); VCM=0.9
def sw(name,a,b,en,enb,kind,sc,ron=1000.0):
    if kind=='ideal':
        m=f'mid{name}'; return f"S{name} {a} {m} {en} 0 SWM\nR{name} {m} {b} 1k\n"
    wn,wp=0.5*sc,1.5*sc
    return (f"Xn{name} {a} {en} {b} 0 sky130_fd_pr__nfet_01v8 w={wn} l=0.15 nf=1\n"
            f"Xp{name} {a} {enb} {b} vdd sky130_fd_pr__pfet_01v8 w={wp} l=0.15 nf=1\n")
def pulse(name,delay,width,inv=False):
    lo,hi=(1.8,0) if inv else (0,1.8)
    return f"V{name} {name} 0 pulse({lo} {hi} {delay} 1n 1n {width} {T})\n"
def run(tag,kind='tg',kinds=None,sc=1.0,scs=None,early=True,A=0.4,corner='tt',cs=4e-12,dummy=False,temp=27):
    d1=4e-9; w1=0.44*T; we=w1-(8e-9 if early else 0); d2=0.52*T; w2=0.42*T
    s=f"* {tag}\n"+lib(corner)+"\n.model SWM sw vt=0.9 vh=0.01 ron=1k roff=1e13\n"
    s+="Vdd vdd 0 1.8\n"+f"Vcm vcm 0 {VCM}\n"
    s+=f"Vin vin 0 sin({VCM} {A} {M/N/T})\n"
    for n,dl,wd in (("p1",d1,w1),("p1e",d1,we),("p2",d2,w2)):
        s+=pulse(n,dl,wd)+pulse(n+"b",dl,wd,True)
    kk=kinds or [kind]*4
    s+=sw("1","vin","top","p1","p1b",kk[0],(scs or [sc]*4)[0])
    s+=sw("2","bot","vcm","p1e","p1eb",kk[1],(scs or [sc]*4)[1])
    s+=sw("3","top","vcm","p2","p2b",kk[2],(scs or [sc]*4)[2])
    s+=sw("4","bot","vg","p2","p2b",kk[3],(scs or [sc]*4)[3])
    s+=f"Cs top bot {cs}\nCi vg out {2*cs}\nRb vg out 1e10\n"
    s+="Eop out 0 value={0.9+1e4*(0.9-V(vg))}\n"
    s+=f".temp {temp}\n.ic v(vg)=0.9\n.options reltol=1e-3\n.tran 1n {NC*T} uic\n"
    s+=f".control\nrun\nwrdata {tag}.dat v(out) v(top) v(bot) v(vg) v(vin)\nquit\n.endc\n.end\n"
    open(f"{tag}.cir","w").write(s)
    r=subprocess.run(["ngspice","-b",f"{tag}.cir"],capture_output=True,text=True,timeout=400)
    d=np.loadtxt(f"{tag}.dat")
    t,v=d[:,0],d[:,1]
    tk=np.arange(NC)*T+d2+w2-3e-9
    o=np.interp(tk,t,v)
    x=np.diff(o)[20:20+N]; assert len(x)==N
    x=x-x.mean(); X=np.abs(np.fft.rfft(x))
    f=X[M]; hd2=20*np.log10(X[2*M]/f); hd3=20*np.log10(X[3*M]/f)
    rest=np.sqrt(np.sum(np.delete(X[1:N//2],[M-1,2*M-1,3*M-1])**2))
    return hd2,hd3,20*np.log10(rest/f),np.abs(x).max()
if __name__=="__main__":
    for tag,kw in [("ideal",dict(kind='ideal')),("tg_simul",dict(early=False)),("tg_bp",dict(early=True))]:
        r=run(tag,**kw); print(f"{tag:10s} HD2 {r[0]:7.1f} HD3 {r[1]:7.1f} rest {r[2]:7.1f} dBc  max step {r[3]:.3f} V",flush=True)
