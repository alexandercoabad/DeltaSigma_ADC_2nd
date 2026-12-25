"""Table for the dsm2-gap workflow: SNDR, ENOB, harmonics and in-band floor per (corner, temperature), from run_dsm2 JSONs and their *_bits.npy.
usage: python3 sim/summarize_gap.py DIR"""
import sys, os, glob, json, numpy as np
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '**', '*.json'), recursive=True)):
    d = json.load(open(f)); bf = f[:-5] + '_bits.npy'
    if 'SNDR_dB' not in d: continue
    h2 = h3 = fl = float('nan')
    if os.path.exists(bf):
        b = np.load(bf).astype(float); N = len(b); M = int(d.get('M', 3)); w = np.hanning(N+1)[:-1]; P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0
        sig = P[M-3:M+4].sum(); nb = int(d.get('band_bins', 16)); hd = lambda k: 10*np.log10(max(P[k*M-1:k*M+2].sum(), 1e-30)/sig)
        h2, h3 = hd(2), hd(3); m = np.ones(nb+1, bool); m[0] = False
        for k in (1, 2, 3, 4, 5): m[max(k*M-1, 0):min(k*M+2, nb+1)] = False
        fl = 10*np.log10(P[:nb+1][m].sum()/sig)
    rows.append((os.path.basename(f)[:-5], d['corner'], d['temp'], d['SNDR_dB'], d['ENOB'], h2, h3, fl, d.get('n_feedback_mismatch', ''), d.get('out1_swing_vref', ''), d.get('out2_swing_vref', ''), d.get('fclk', 1.024e6)/1e6, d.get('Idd_uA_mean', '')))
print('| run | corner | T (C) | SNDR (dB) | ENOB | HD2 (dBc) | HD3 (dBc) | in-band floor excl. harmonics (dBc) | mismatches | out1 / out2 swing (Vref) | fclk (MHz) | mean analog supply current (uA) |\n|---|---|---|---|---|---|---|---|---|---|---|---|')
for r in sorted(rows, key=lambda r: (r[0].split('_')[0], r[1], r[2])):
    sw = f'{r[9]:.2f} / {r[10]:.2f}' if r[9] != '' else ''
    print(f'| {r[0]} | {r[1]} | {r[2]:g} | {r[3]:.1f} | {r[4]:.2f} | {r[5]:.1f} | {r[6]:.1f} | {r[7]:.1f} | {r[8]} | {sw} | {r[11]:g} | {('%.0f' % r[12]) if r[12] != '' else ''} |')
print('\nSettings differ per run name (see the workflow header); N is as given in the run, StrongARM latch unless the run says otherwise. Supply current = mean over the run of the Vdda source (OTAs, vcm replica, latch; the ideal clock pulses are not on it); empty where the run did not record it. Process and temperature are varied separately: if the gap follows the temperature column, it is temperature (OTA gain, leakage, switch resistance); if it follows the process column, it is the slow devices.')
