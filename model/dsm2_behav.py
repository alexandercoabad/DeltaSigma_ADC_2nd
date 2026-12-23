#!/usr/bin/env python3
"""Behavioural sketch: 1-bit 2nd-order switched-cap DSM (Boser-Wooley style).
All signals normalised to Vref. Not a circuit simulation."""
import numpy as np
K=1.380649e-23*300
def run(N=2**16, M=None, amp=0.5, a1=0.5, a2=0.5, A=1e9, Cs=2e-12, vref=0.4,
        sat=1.5, offset=0.0, seed=1, OSR=128):
    rng=np.random.default_rng(seed)
    if M is None: M=int(N/(2*OSR)*0.1)|1   # tone at ~10% of band, odd bin
    n=np.arange(N); u=amp*np.sin(2*np.pi*M*n/N)
    vn=np.sqrt(K/Cs)/vref*np.sqrt(2)       # kT/C of sample + ref phases
    leak=1-1/A; x1=x2=0.0; y=np.empty(N)
    for i in range(N):
        b=1.0 if x2+offset>=0 else -1.0
        y[i]=b
        n1=rng.normal(0,vn)
        x1n=leak*x1+a1*(u[i]-b)+a1*n1
        x2n=leak*x2+a2*(x1-b)+a2*rng.normal(0,vn)
        x1=np.clip(x1n,-sat,sat); x2=np.clip(x2n,-sat,sat)
    w=np.hanning(N); S=np.abs(np.fft.rfft(y*w))**2
    nb=int(N/(2*OSR)); sig=S[M-2:M+3].sum()
    noise=S[1:nb+1].sum()-S[max(M-2,1):M+3].sum()
    return 10*np.log10(sig/noise), x1, x2
if __name__=="__main__":
    print("case, SNDR dB (median of 5 seeds)")
    def med(**k): return np.median([run(seed=s,**k)[0] for s in range(1,6)])
    print("ideal, amp 0.5      ",round(med(),1))
    print("amp 0.25 (-12 dBFS) ",round(med(amp=0.25),1))
    print("kT/C Cs=2pF         ",round(med(A=1e9),1))
    for A in (30,100,300,1000): print(f"OTA gain {A:5d} (+kTC) ",round(med(A=A),1))
    for Cs in (0.5e-12,1e-12,4e-12): print(f"Cs {Cs*1e12:.1f} pF         ",round(med(Cs=Cs),1))
    print("offset 20 mV/0.4 V  ",round(med(offset=0.05),1))
    print("a1=a2=0.25          ",round(med(a1=.25,a2=.25),1))
    print("sat +-1.0           ",round(med(sat=1.0),1))
