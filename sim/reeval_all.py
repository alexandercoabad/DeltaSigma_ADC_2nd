#!/usr/bin/env python3
"""Re-evaluate every saved *_bits.npy with the window-weighted mean (the bin-1 fix, docs/BIN1_FINDING.md).
usage: python3 sim/reeval_all.py [results_dir] > table.md
columns: SNDR_json = the number the run wrote at the time (old plain-mean definition for runs before 26 Dec),
         plain = recomputed with the plain mean, harness = window-weighted mean, tone window M-3..M+3 counted as signal (what run_dsm2.py reports now),
         strict = only M-1..M+1 is signal, bin1 = level of bin 1 against the tone (dBc)."""
import sys, os, glob, json, numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else 'results'
KEYS = ['corner', 'temp', 'tg_scale', 'cvcm', 'fclk', 'vref', 'vin', 'core', 'nfac', 'seed']
def sn(P, M, nb, k):
    sig = P[M-k:M+k+1].sum(); noi = P[1:nb+1].sum() - P[M-k:min(M+k, nb)+1].sum()
    return 10*np.log10(sig/noi)
rows = []
for f in sorted(glob.glob(os.path.join(root, '**', '*_bits.npy'), recursive=True)):
    b = np.load(f).astype(float); N = len(b); jf = f[:-9] + '.json'; d = {}
    if os.path.exists(jf):
        try: d = json.load(open(jf))
        except Exception: pass
    M = int(d.get('M', 3)); osr = int(d.get('osr', 256)); nb = N//(2*osr)
    if N < 1024 or M+3 > nb: continue
    w = np.hanning(N+1)[:-1]
    Pw = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; Pw[0] = 0
    Pp = np.abs(np.fft.rfft((b-b.mean())*w))**2; Pp[0] = 0
    t = Pw[M-1:M+2].sum(); bin1 = '%.1f' % (10*np.log10(Pw[1]/t)) if M-1 > 1 else '-'
    par = ' '.join('%s=%s' % (k, d[k]) for k in KEYS if k in d)
    js = d.get('SNDR_dB'); jt = ('%.1f' % js) if isinstance(js, (int, float)) else '-'
    rows.append((os.path.relpath(f, root)[:-9], par, N, M, jt, sn(Pp, M, nb, 3), sn(Pw, M, nb, 3), sn(Pw, M, nb, 1), bin1))
print('| run | settings | N | tone bin | SNDR_json | plain-mean | harness (weighted) | strict | bin 1 dBc |\n|---|---|---|---|---|---|---|---|---|')
for r in rows: print('| %s | %s | %d | %d | %s | %.1f | %.1f | %.1f | %s |' % r)
print('\n%d bit streams.' % len(rows))
