"""Statistics of repeated noisy runs: python3 sim/summarize_noise.py DIR   (reads DIR/**/*.json from sim/run_dsm2.py; groups by corner, temperature, nfac, sref, tg_scale, cvcm, real_latch)."""
import sys, os, glob, json, collections, numpy as np
d = sys.argv[1] if len(sys.argv) > 1 else '.'
G = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(d, '**', '*.json'), recursive=True)):
    j = json.load(open(f))
    if 'SNDR_dB' not in j: continue
    G[(j['corner'], j['temp'], j.get('nfac', 0), j.get('sref', 0)*1e6, j.get('tg_scale', 2), j.get('cvcm', 0)*1e12, int(j.get('real_latch', 0)))].append(j)
print('| corner | T (C) | nfac | sref (uV) | tg_scale | cvcm (pF) | latch | runs | SNDR mean (dB) | min | max | ENOB (mean) | mismatches (sum) |'); print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for k, v in sorted(G.items()):
    s = np.array([x['SNDR_dB'] for x in v])
    print('| %s | %g | %g | %g | %g | %g | %s | %d | %.1f | %.1f | %.1f | %.2f | %d |' % (k[0], k[1], k[2], k[3], k[4], k[5], 'StrongARM' if k[6] else 'tanh', len(v), s.mean(), s.min(), s.max(), (s.mean()-1.76)/6.02, sum(x.get('n_feedback_mismatch', 0) for x in v)))
print('\nSNDR over the 2 kHz band, tone 375 Hz at -6 dBFS, deterministic loop plus the stated noise; nfac = kT/C factor (2 = sampled in both phases), sref = rms reference noise per clock.')
