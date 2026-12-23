import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
K=1.380649e-23*300
def bits(N=2**19, OSR=512, Cs=4e-12, a1=.35, a2=.5, A=117, sat=1.0, amp=.5, nfac=2.0, seed=1):
    rng=np.random.default_rng(seed); vref=.4; nb=int(N/(2*OSR)); M=int(nb*.1)|1
    u=amp*np.sin(2*np.pi*M*np.arange(N)/N); vn=np.sqrt(nfac*K/Cs)/vref*np.sqrt(2)
    n1=rng.normal(0,vn,N); n2=rng.normal(0,vn,N); leak=1-1/A; x1=x2=0.0; y=np.empty(N)
    for i in range(N):
        b=1. if x2>=0 else -1.; y[i]=b
        x1n=leak*x1+a1*(u[i]-b)+a1*n1[i]; x2n=leak*x2+a2*(x1-b)+a2*n2[i]
        x1=min(max(x1n,-sat),sat); x2=min(max(x2n,-sat),sat)
    return y,M
def cic(y,R,order):
    h=np.ones(R)
    for _ in range(order-1): h=np.convolve(h,np.ones(R))
    Y=np.fft.irfft(np.fft.rfft(y)*np.fft.rfft(h,len(y)),len(y))/R**order    # circular, so the output has exactly N/R samples and the tone stays coherent
    return Y[R-1::R]
def sndr(z,M,B,win=True):
    n=len(z); S=np.abs(np.fft.rfft((z-z.mean())*(np.hanning(n) if win else 1)))**2
    sig=S[M-2:M+3].sum(); return 10*np.log10(sig/(S[1:B+1].sum()-S[M-2:M+3].sum()))
R=512
res={}
for seed in (1,2):
    y,M=bits(seed=seed)
    nb=len(y)//(2*R)
    print('seed',seed,'modulator bits, 4 kHz band:', round(sndr(y,M,nb),1))
    for order in (1,2,3,4):
        z=cic(y*np.hanning(len(y)),R,order); n=len(z)   # window first: the bit stream is not periodic, so filtering it circularly first leaks the end step into band
        # output FFT length differs from N/R after skipping start; use coherent bins: tone is at M cycles per N/R samples -> same bin if n==N/R, else rescale
        Mo=M
        print('  CIC%d  0-4 kHz %.1f   0-3.4 kHz %.1f' % (order, sndr(z,Mo,n//2,False), sndr(z,Mo,int(n*3.4/8),False)))
