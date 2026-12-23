import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import dsm2_settle as d
from multiprocessing import Pool
with Pool(2) as p:
    print('Base: OSR 512 (4.1 MHz), Cs 4 pF, a1 0.35, sat 1.0, gain 117, CL 5 pF, beta 0.7, gm 0.5 mS, I 36 uA, nfac 2 ->', round(d.med(p),1))
    print('   same with ideal OTA (gm 1 S, I 1 A), nfac 2:', round(d.med(p,gm=1,I=1),1), ' nfac 1:', round(d.med(p,gm=1,I=1,nfac=1),1), ' nfac 4:', round(d.med(p,gm=1,I=1,nfac=4),1))
    print('\nS5: clock rate (OSR x 8 kHz), OTA gm 0.5 mS, I 36 uA  [tau = 14.3 ns, SR = 7.2 V/us]')
    for osr in (128,256,512,1024):
        print('OSR %4d  %.1f MHz  Tint/tau %.1f  SNDR %.1f' % (osr, osr*8e-3, 0.45/(osr*8e3)/(5e-12/(0.7*0.5e-3)), d.med(p,OSR=osr)))
    print('\nS6: OSR 512 (4.1 MHz): gm (rows, mS) x bias current (cols, uA)')
    print('gm\\I   ' + '  '.join('%5d' % i for i in (18,36,72,144)))
    for gm in (0.25,0.5,1.0,2.0):
        print('%4.2f  ' % gm + '  '.join('%5.1f' % d.med(p,gm=gm*1e-3,I=i*1e-6) for i in (18,36,72,144)))
    print('\nS7: CL (pF) at gm 0.5 mS, I 36 uA, OSR 512:', {cl: round(d.med(p,CL=cl*1e-12),1) for cl in (2,5,10,20)})
    print('S7b: OSR 256 (2.0 MHz) same OTA:', round(d.med(p,OSR=256),1), ' OSR 256, Cs 8 pF:', round(d.med(p,OSR=256,Cs=8e-12),1))
