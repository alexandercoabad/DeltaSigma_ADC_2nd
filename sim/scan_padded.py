#!/usr/bin/env python3
"""Find saved bit streams whose tail is a constant run (a padded record from a solver stop).
usage: python3 sim/scan_padded.py [results_dir] [min_run]
A 1-bit loop with a few-percent input does not hold one value for 64 clocks; a padded tail is constant until the end of the record."""
import sys, glob, os, json, numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else 'results'; thr = int(sys.argv[2]) if len(sys.argv) > 2 else 64
bad = []; n = 0
for f in sorted(glob.glob(os.path.join(root, '**', '*_bits.npy'), recursive=True)):
    b = np.load(f); n += 1
    if b.ndim != 1 or len(b) < 256: continue
    r = 1
    while r < len(b) and b[-1 - r] == b[-1]: r += 1
    m = 1; best = 1
    for i in range(1, len(b)):
        m = m + 1 if b[i] == b[i - 1] else 1; best = max(best, m)
    j = f[:-9] + '.json'; sndr = ''
    if os.path.exists(j):
        try: d = json.load(open(j)); sndr = d.get('SNDR_dB', '')
        except Exception: pass
    if r >= thr or best >= 4 * thr: bad.append((f, len(b), r, best, sndr))
print('%d bit files scanned, %d with a constant run >= %d at the tail (or >= %d anywhere)' % (n, len(bad), thr, 4 * thr))
for f, L, r, best, s in bad: print('%-70s N=%d tail run %d longest run %d SNDR %s' % (f, L, r, best, ('%.1f' % s) if s != '' else ''))
