"""Recompute SNDR from saved *_bits.npy with a stricter definition and show the low bins.
usage: python3 sim/resndr.py DIR [M]      (M from the run's JSON if there is one, else 3; N from the file, OSR 256, band bins N/(2*OSR))
harness  = run_dsm2.py: tone window M-3..M+3 counted as SIGNAL (for M = 3 that is bins 0..6, so HD2 at bin 6 and any content at bins 1, 2, 5 is not counted as noise)
strict   = only M-1..M+1 is signal (a coherent tone under a periodic Hann window occupies exactly these three bins); everything else in bins 1..nb is noise or distortion
bin1/bin2 = power at those bins relative to the tone in dBc (printed only when they are outside the tone lobe, otherwise shown as -)
"""
import sys, os, glob, json, numpy as np
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '**', '*_bits.npy'), recursive=True)):
    b = np.load(f).astype(float); N = len(b); jf = f[:-9] + '.json'; M = int(sys.argv[2]) if len(sys.argv) > 2 else 3; osr = 256
    if os.path.exists(jf):
        d = json.load(open(jf)); M = int(d.get('M', M)); osr = int(d.get('osr', osr))
    w = np.hanning(N+1)[:-1]; P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0; nb = N//(2*osr)
    if M+3 > nb: continue
    t = P[M-1:M+2].sum()
    ks = [k for k in range(1, nb+1)]
    harness = [k for k in ks if not (M-3 <= k <= M+3)]
    strict = [k for k in ks if not (M-1 <= k <= M+1)]
    s_h = 10*np.log10(P[M-3:M+4].sum()/P[harness].sum()); s_s = 10*np.log10(P[M-1:M+2].sum()/P[strict].sum())
    lo = lambda k: ('%.1f' % (10*np.log10(P[k]/t))) if not (M-1 <= k <= M+1) else '-'
    rows.append((os.path.relpath(f, sys.argv[1])[:-9], N, M, s_h, s_s, lo(1), lo(2)))
print('| run | N | tone bin | SNDR harness (dB) | SNDR strict (dB) | bin 1 (dBc) | bin 2 (dBc) |\n|---|---|---|---|---|---|---|')
for r in rows: print(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]:.1f} | {r[4]:.1f} | {r[5]} | {r[6]} |')
