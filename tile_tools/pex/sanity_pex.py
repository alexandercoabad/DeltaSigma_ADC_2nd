"""Short look at the extracted loop (about 3 min for 120 cycles): bit density, ranges of out, g and vcm, input-referred charge balance.  usage: python3 sanity_pex.py [ncyc] [corner] [temp] [vdd]"""
import os, sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
ncyc = int(sys.argv[1]) if len(sys.argv) > 1 else 120; corner = sys.argv[2] if len(sys.argv) > 2 else 'tt'; temp = float(sys.argv[3]) if len(sys.argv) > 3 else 27; vdd = float(sys.argv[4]) if len(sys.argv) > 4 else 1.8
sys.argv = ['x']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run_sndr_pex.py')).read().split("sys.argv[0] = REPO")[0]
exec(src)
import numpy as np, run_dsm, analyze
t, c, T = run_dsm.run(ncyc=ncyc, corner=corner, temp=temp, vdd=vdd, fclk=1.024e6, fin=1.75e3, vref=0.4, vin_amp=0.2)
sk = 30; b = analyze.bits_from(t, c['q'], T, vdd, ncyc - sk - 2, sk)
m = t > sk * T
print('cycles', ncyc, 'bit density', (b > 0).mean(), 'vcm', c['vcm'][-1], 'out', c['out'][m].min(), c['out'][m].max(), 'g', c['g'][m].min(), c['g'][m].max())
