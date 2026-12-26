"""Behavioural 2nd-order loop (ideal switches, ideal comparator, no noise) with each OTA replaced by a measured STATIC curve F(e) (out - vcm against g - vcm, or the differential equivalents).
Fast what-if tool (about 1 s per 8192 points); checked on 26 Dec against transistor level: control curve -74.2 dBc here against -74.1 real, L1_W80 curve -76.6 against -77.5."""
import numpy as np
def load(f):
    d=np.loadtxt(f); return d[:,0], d[:,1]          # dv, out-vcm (V)
def tanh_curve(A=117., lim=0.9):
    dv=np.linspace(-0.15,0.15,30001); return dv, -lim*np.tanh(A*dv/lim)
class Stage:
    def __init__(s, curve, cs, ci, dvmax=0.02):
        dv,F=curve; s.cs,s.ci=cs,ci
        e=np.linspace(dv[0],dv[-1],60001); Fe=np.interp(e,dv,F)
        s.e=e; s.Fe=Fe; s.G=ci*(e-Fe)+cs*e           # monotonic increasing
    def step(s, x_old, e_old, u, d):
        rhs=s.ci*(e_old-x_old)-s.cs*u+s.cs*d
        e=np.interp(rhs,s.G,s.e); return np.interp(e,s.e,s.Fe), e
def run(curve, N=8192, M=7, amp=0.15, vref=0.3, cs1=3.5, ci1=10., cs2=2., ci2=4., uoff=0.0, noise=0.0, seed=1, curve2=None):
    rng=np.random.default_rng(seed)
    st1=Stage(curve,cs1,ci1); st2=Stage(curve2 or curve,cs2,ci2)
    # start at the closed-loop rest point (e at out = 0)
    x1=x2=0.0; e1=e2=float(st1.e[np.argmin(abs(st1.Fe))])
    ncyc=N+128; y=np.empty(ncyc)
    for i in range(ncyc):
        u=amp*np.sin(2*np.pi*M*i/N)+uoff
        b=1. if x2>=0 else -1.; d=b*vref; y[i]=b
        nz=noise*rng.standard_normal(2)
        x2n,e2n=st2.step(x2,e2,x1+nz[1],d)      # stage 2 samples out1 (previous value)
        x1n,e1n=st1.step(x1,e1,u+nz[0],d)
        x1,e1,x2,e2=x1n,e1n,x2n,e2n
    return y[128:], 
def metrics(b, M=7, K=16):
    b=np.asarray(b,float); N=len(b); w=np.hanning(N+1)[:-1]; P=np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0]=0
    ks=[k for k in range(1,K+1) if not(M-1<=k<=M+1)]; t=P[M-1:M+2].sum(); h2=P[2*M-1:2*M+2].sum() if 2*M<=K+1 else np.nan
    # HD2 level always measured at 2M even beyond band
    h2=P[2*M-1:2*M+2].sum()
    return dict(strict=10*np.log10(t/P[ks].sum()), HD2=10*np.log10(h2/t), noHD2=10*np.log10(t/(P[ks].sum()-(h2 if 2*M<=K else 0))))
