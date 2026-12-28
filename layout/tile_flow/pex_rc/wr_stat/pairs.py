"""Paired SNDR comparison: wire resistance (rcs) vs resistors shorted (rcs0), same tone.  python3 pairs.py [results dir]"""
import json, glob, os, sys, numpy as np
d = sys.argv[1] if len(sys.argv) > 1 else 'results'
rows = []
for f in sorted(glob.glob(os.path.join(d, 'wr_rcs_bin*.json'))):
    b = json.load(open(f))['fin_bin']; g = os.path.join(d, f'wr_rcs0_bin{b}.json')
    if os.path.exists(g): rows.append((b, json.load(open(f))['sndr_dB'], json.load(open(g))['sndr_dB']))
for b, a, c in rows: print(f'bin {b}: rcs {a:.2f}  rcs0 {c:.2f}  diff {a-c:+.2f} dB')
if rows:
    x = np.array([r[1]-r[2] for r in rows]); n = len(x)
    print(f'n={n} mean diff {x.mean():+.2f} dB' + (f', SE {x.std(ddof=1)/np.sqrt(n):.2f}, positive in {int((x>0).sum())} of {n}' if n > 1 else ''))
