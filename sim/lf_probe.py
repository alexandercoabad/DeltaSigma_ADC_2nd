"""Low-frequency content of saved *_bits.npy, in dB re a full-scale (+-1) sine, so runs with no tone can be compared.
usage: python3 sim/lf_probe.py DIR     prints bins 1..4 (Hann, mean removed) and the mean of the bits over 8 equal segments (a slow drift shows as a trend or a bump there)."""
import sys, os, glob, numpy as np
print('| run | bin1 | bin2 | bin3 | bin4 | segment means x1e3 (8 segments) |\n|---|---|---|---|---|---|')
for f in sorted(glob.glob(os.path.join(sys.argv[1], '**', '*_bits.npy'), recursive=True)):
    b = np.load(f).astype(float); N = len(b); w = np.hanning(N+1)[:-1]
    A = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))/(w.sum()/2)          # amplitude of a sine at that bin, full scale = 1
    seg = [b[i*N//8:(i+1)*N//8].mean()*1e3 for i in range(8)]
    print('| %s | %s | %s |' % (os.path.relpath(f, sys.argv[1])[:-9], ' | '.join('%.1f' % (20*np.log10(A[k]+1e-30)) for k in (1, 2, 3, 4)), ' '.join('%.1f' % s for s in seg)))
