"""Input-referred voltage noise of one self-biased inverter OTA stage (thick-oxide 5v0 set by default), ngspice .noise, ONE stage, no switches.
usage: SKY130PR=.. DEVSET=5v0 OTA_L=2 OTA_WN=16 OTA_WP=64 python3 v33_noise.py corner temp vdd
Prints en (nV/rtHz) at 100 Hz, 1 kHz, 10 kHz, 100 kHz, 1 MHz and the integrated rms over 1 Hz-2 kHz and 1 Hz-512 kHz.
Static small-signal noise of the stage at its self-biased point; not a loop noise simulation (no sampling, no folding, no CMFB)."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common'))
import numpy as np, amp_core, simlib
corner,temp,vdd=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); m=amp_core.mos
s=f"Vdda vdda 0 {vdd}\n"
s+=m("hp1",'p','vcp','0','vdda','vdda',amp_core.HDR_W,0.5)+m("p1",'p','out','g','vcp','vcp',amp_core.WP,amp_core.L)
s+=m("n1",'n','out','g','vcn','0',amp_core.WN,amp_core.L)+m("hn1",'n','vcn','vdda','0','0',amp_core.FTR_W,0.5)
s+="Rleak out g 1e10\nCin g sig 1u\nVs sig 0 0 ac 1\nCl out 0 1p\n.control\nsave all\nnoise v(out) Vs dec 10 1 1e7\nsetplot noise1\nwrdata OUT inoise_spectrum\nquit\n.endc\n"
a,so=simlib.run(s,corner=corner,temp=temp,tag='v33n')
f=a[:,0]; en=a[:,1]
def at(x): return en[np.argmin(abs(f-x))]*1e9
def rms(f2): k=f<=f2; return np.sqrt(np.trapezoid(en[k]**2,f[k]))*1e6 if hasattr(np,'trapezoid') else np.sqrt(np.trapz(en[k]**2,f[k]))*1e6
print(f"{corner}/{temp:.0f}C/{vdd}V {amp_core.DEV} L{amp_core.L} WN{amp_core.WN} WP{amp_core.WP}: en nV/rtHz @100Hz {at(100):.1f} @1k {at(1e3):.1f} @10k {at(1e4):.1f} @100k {at(1e5):.1f} @1M {at(1e6):.1f}; rms 1Hz-2kHz {rms(2e3):.1f} uV, 1Hz-512kHz {rms(5.12e5):.1f} uV")
