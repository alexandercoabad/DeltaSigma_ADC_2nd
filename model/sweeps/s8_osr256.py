import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
"""Primary target: OSR 256, fclk 1.024 MHz, 2 kHz band, 12 bit (about 74 dB SNDR) with margin.
Everything is a behavioural model, N=65536, median of 3 seeds, -6 dBFS, single-ended (Vref 0.4 V) unless noted."""
import dsm2_explore as e, dsm2_settle as st, dsm2_behav as b
from multiprocessing import Pool
N=65536; OSR=256
with Pool(3) as p:
    print('S8a: OTA DC gain (leak 1-1/A), a1=a2=0.5, sat 1.5, Cs 4 pF, OSR 256')
    for A in (13,18,24,30,60,100,117,300):
        print('  gain %4d: %5.1f dB%s' % (A, e.med(p,N,OSR,Cs=4e-12,A=A), '   <- standard-cell inverter range' if A<=24 else ''))
    print('S8b: Cs (kT/C), gain 117; SE / differential')
    for cs in (0.5,1,2,4,8):
        print('  Cs %4.1f pF: %5.1f / %5.1f' % (cs, e.med(p,N,OSR,Cs=cs*1e-12), e.med(p,N,OSR,Cs=cs*1e-12,diff=True)))
    print('S8c: coefficients and integrator swing, Cs 4 pF, gain 117')
    for a1,a2,sat in ((.5,.5,1.5),(.5,.5,1.0),(.35,.5,1.0),(.35,.5,0.8),(.25,.25,1.0),(.25,.25,0.8)):
        print('  a1=%.2f a2=%.2f sat %.1f: %5.1f' % (a1,a2,sat,e.med(p,N,OSR,Cs=4e-12,a1=a1,a2=a2,sat=sat)))
    print('S8d: input amplitude (a1=a2=0.5, sat 1.5, Cs 4 pF)')
    for amp in (.1,.25,.5,.6,.7,.8):
        print('  amp %.2f (%.1f dBFS): %5.1f' % (amp, 20*__import__('math').log10(amp), e.med(p,N,OSR,Cs=4e-12,amp=amp)))
    print('S8e: white reference noise, rms volts per clock, Cs 4 pF')
    for sr in (0,50e-6,100e-6,200e-6,500e-6):
        print('  sref %3.0f uV: %5.1f' % (sr*1e6, e.med(p,N,OSR,Cs=4e-12,sref=sr)))
    print('S8f: comparator/DC offset (units of Vref, 2nd integrator input), gain 117, Cs 4 pF')
    for off in (0,0.01,0.05,0.1):
        r=sorted(p.starmap(b.run,[(N,None,.5,.5,.5,117,4e-12,.4,1.5,off,s,OSR) for s in (1,2,3)]), key=lambda t: t if not isinstance(t,tuple) else t[0])
        print('  offset %.2f: %s' % (off, r[1] if not isinstance(r[1],tuple) else r[1][0]))
print('S8g: OTA settling+slew (ASSUMED gm 0.5 mS, I 36 uA, CL 5 pF, beta 0.7, 45 percent of period), a1=a2=0.5, sat 1.5, gain 117, kT/C with nfac 2')
for fb,lab in ((4e3,'1.024 MHz, 2 kHz band (primary)'),(8e3,'2.048 MHz, 4 kHz band (later test)')):
    st.FBAND=fb
    with Pool(3) as p:
        for cs in (2,4,8):
            for gm,I in ((0.5e-3,36e-6),(1e-3,72e-6)):
                print('  %-36s Cs %d pF gm %.1f mS: %5.1f' % (lab,cs,gm*1e3, st.med(p,N,OSR,Cs=cs*1e-12,gm=gm,I=I,a1=.5,a2=.5,sat=1.5)))
