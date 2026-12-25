"""Diagnostic metrics from a saved run (bits .npy): tone, HD2, HD3 in dBc and noise+distortion up to bin K (default 64), against the behavioural loop with the same N, M.
usage: python3 sim/diag_metrics.py run1_bits.npy [M] [K] ..."""
import sys, numpy as np
def metrics(b, M, K=64):
    N = len(b); b = np.asarray(b, float); w = np.hanning(N+1)[:-1]; P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0
    sig = P[M-3:M+4].sum(); hd = lambda k: 10*np.log10(P[k*M-1:k*M+2].sum()/sig)
    nd = P[1:K+1].sum() - sig
    return dict(HD2=round(hd(2), 1), HD3=round(hd(3), 1), HD5=round(hd(5), 1), ND_to_bin_K=round(10*np.log10(sig/nd), 1))
def behav(N, M, a1=.35, a2=.5, sat=1.0, A=117, amp=.5):
    x1 = x2 = 0.0; y = np.empty(N); leak = 1-1/A
    for i in range(N):
        u = amp*np.sin(2*np.pi*M*i/N); bb = 1. if x2 >= 0 else -1.; y[i] = bb
        x1n = leak*x1+a1*(u-bb); x2n = leak*x2+a2*(x1-bb); x1 = min(max(x1n, -sat), sat); x2 = min(max(x2n, -sat), sat)
    return y
if __name__ == '__main__':
    M = int(sys.argv[2]) if len(sys.argv) > 2 else 3; K = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    for f in sys.argv[1].split(','):
        print(f.split('/')[-1], metrics(np.load(f), M, K))
    N = len(np.load(sys.argv[1].split(',')[0])); print('behavioural, ideal gain 117, no noise:', metrics(behav(N, M), M, K))
