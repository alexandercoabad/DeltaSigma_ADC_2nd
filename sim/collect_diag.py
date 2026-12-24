"""Markdown table of loop runs: python3 sim/collect_diag.py DIR   (reads DIR/**/*.json written by sim/run_dsm2.py, plus the *_bits.npy next to each)."""
import os, sys, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import diag_metrics as dm
d = sys.argv[1] if len(sys.argv) > 1 else '.'
print('| run | corner | T (C) | N | tone bin | tg_scale | cvcm (pF) | SNDR (dB) | HD2 (dBc) | HD3 (dBc) | out1 swing (Vref) | out2 swing (Vref) |'); print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for f in sorted(glob.glob(os.path.join(d, '**', '*.json'), recursive=True)):
    j = json.load(open(f)); 
    if 'SNDR_dB' not in j: continue
    b = f[:-5] + '_bits.npy'; hd = dm.metrics(np.load(b), int(j['M'])) if os.path.exists(b) else dict(HD2=float('nan'), HD3=float('nan'))
    print('| %s | %s | %g | %d | %d | %g | %g | %.1f | %.1f | %.1f | %.2f | %.2f |' % (os.path.basename(f)[:-5], j['corner'], j['temp'], j['N'], j['M'], j.get('tg_scale', 2), j.get('cvcm', 0)*1e12, j['SNDR_dB'], hd['HD2'], hd['HD3'], j['out1_swing_vref'], j['out2_swing_vref']))
print('\nBehavioural reference (no noise, gain 117, a1 .35, a2 .5, sat 1.0): SNDR about 90.7 dB at N = 8192, tone bin 3; HD2 -84 / HD3 -80 dBc at N = 2048.')
print('SNDR is over the 2 kHz band (N/512 bins); with N = 2048 the band is only 4 bins, so use the HD columns for N = 2048 runs.')
