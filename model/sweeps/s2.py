import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import dsm2_explore as e
from multiprocessing import Pool
N=65536; OSR=512; kw=dict(Cs=4e-12)
with Pool(2) as p:
    print('Base: OSR 512 (4.1 MHz), Cs 4 pF single-ended, gain 117, sat 1.5, a1=a2=0.5, amp 0.5 ->', round(e.med(p,N,OSR,**kw),1))
    print('\nS2: coefficients (a1,a2) x integrator limit (+-sat x Vref), amp 0.5')
    print('(a1,a2)      ' + '  '.join('sat%.1f' % s for s in (0.8,1.0,1.2,1.5)))
    for a1,a2 in ((.5,.5),(.35,.5),(.25,.5),(.35,.35),(.25,.25),(.5,.25)):
        print('(%.2f,%.2f)    ' % (a1,a2) + '  '.join('%6.1f' % e.med(p,N,OSR,a1=a1,a2=a2,sat=s,**kw) for s in (0.8,1.0,1.2,1.5)))
    print('\nS2b: largest input amplitude (x Vref) that keeps SNDR within 3 dB of its peak, (a1,a2)=(0.5,0.5) and (0.25,0.5), sat 1.0 / 1.5')
    for a1,a2,sat in ((.5,.5,1.5),(.5,.5,1.0),(.25,.5,1.0),(.25,.25,1.0)):
        r=[(amp, round(e.med(p,N,OSR,a1=a1,a2=a2,sat=sat,amp=amp,**kw),1)) for amp in (0.3,0.5,0.6,0.7,0.8,0.9)]
        print((a1,a2,sat), r)
    print('\nS3: OTA DC gain (a1=a2=0.5, sat 1.5)')
    print({A: round(e.med(p,N,OSR,A=A,**kw),1) for A in (18,30,60,100,117,200)})
    print('\nS4: white reference noise per clock (V rms), no PSRR filtering')
    print({s: round(e.med(p,N,OSR,sref=s,**kw),1) for s in (0,20e-6,50e-6,100e-6,200e-6,500e-6)})
    print('   same at OSR 256:', {s: round(e.med(p,N,256,sref=s,**kw),1) for s in (0,50e-6,100e-6,200e-6)})
