import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import dsm2_explore as e
from multiprocessing import Pool
N=65536
with Pool(2) as p:
    print('S1: OSR x Cs, single-ended (SE) / differential (D), a1=a2=0.5, sat 1.5, gain 117, -6 dBFS, median of 3')
    print('OSR  fclk     ' + '   '.join('Cs%gpF SE  D ' % c for c in (1,2,4,8)))
    for osr in (128,256,512,1024):
        row=[]
        for cs in (1,2,4,8):
            row.append('%5.1f %5.1f' % (e.med(p,N,osr,Cs=cs*1e-12), e.med(p,N,osr,Cs=cs*1e-12,diff=True)))
        print('%4d %4.1f MHz  %s' % (osr, osr*8e3/1e6, '   '.join(row)))
