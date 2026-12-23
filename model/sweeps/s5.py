import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'s4.py')).read().split('\nR=512')[0]
exec(src[src.index('def cic'):])
def bits1(N=2**17, OSR=128, amp=.5, a1=.5, seed=1):
    rng=np.random.default_rng(seed); nb=int(N/(2*OSR)); M=int(nb*.1)|1
    u=amp*np.sin(2*np.pi*M*np.arange(N)/N); x=rng.uniform(-.5,.5); y=np.empty(N)
    for i in range(N):
        b=1. if x>=0 else -1.; y[i]=b; x=x+a1*(u[i]-b)
    return y,M
R=128
for seed in (1,2,3):
    y,M=bits1(seed=seed); nb=len(y)//(2*R)
    out=['mod %.1f' % sndr(y,M,nb)]
    for order in (2,3,4):
        z=cic(y*np.hanning(len(y)),R,order); n=len(z)
        out.append('CIC%d %.1f' % (order, sndr(z,M,n//2,False)))
    print('seed',seed,'1st order OSR128 (ideal, -6 dBFS), 4 kHz band:',' | '.join(out))
