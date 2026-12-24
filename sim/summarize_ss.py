"""Table for the dsm2-ss-diagnose workflow: HD2..HD5, total harmonic distortion, noise+distortion up to bin 64, swings. usage: python3 sim/summarize_ss.py res_dir"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag_metrics import metrics
M = 3
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*', '*_bits.npy')) if len(sys.argv) > 1 else []):
    name = os.path.basename(os.path.dirname(f)).replace('diag-', '')
    b = np.load(f).astype(float); N = len(b); w = np.hanning(N + 1)[:-1]
    P = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2; P[0] = 0; sig = P[M - 3:M + 4].sum()
    thd = 10 * np.log10(sum(P[k * M - 1:k * M + 2].sum() for k in (2, 3, 4, 5)) / sig)
    m = metrics(b, M, 64)
    try: j = json.load(open(f.replace('_bits.npy', '.json'))); sw = '%.2f / %.2f' % (j['out1_swing_vref'], j['out2_swing_vref']); vcm = '%.3f' % j['vcm']; mm = '%s / %s' % (j.get('n_feedback_mismatch', '?'), j.get('n_latch_midlevel', '?'))
    except Exception: sw = vcm = mm = ''
    r = N // 2048                                   # floor in N = 2048 bins (mean power per N = 2048 bin relative to the tone power), as in the pasted ss_* table
    fl = [10 * np.log10(P[lo * r:hi * r].sum() / (hi - lo) / P[M - 2:M + 3].sum()) for lo, hi in ((8, 16), (16, 32), (64, 128))]
    rows.append((name, m['HD2'], m['HD3'], m['HD5'], thd, m['ND_to_bin_K'], fl[0], fl[1], fl[2], sw, vcm, mm))
print('| case | HD2 dBc | HD3 dBc | HD5 dBc | THD(2..5) dBc | N+D to bin 64 dB | floor 8-16 | floor 16-32 | floor 64-128 (dBc/bin) | out1/out2 swing (Vref) | vcm V | latch: bit != feedback / mid-level |\n|---|---|---|---|---|---|---|---|---|---|---|---|')
for r in rows: print('| %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %s | %s | %s |' % r)
print('\nReference, N = 8192 expressed in N = 2048 bins: tt/27 floor -77.3 / -66.3 / -42.4, ff/-40 -73.3 / -66.8 / -42.4, ss/125 (the 50.5 dB run) -54.5 / -53.9 / -41.5. HD values at N = 2048 are single-bin: when the floor is white they just read the floor. Single-bin values at N = 2048 vary by +-5 dB or more.')
