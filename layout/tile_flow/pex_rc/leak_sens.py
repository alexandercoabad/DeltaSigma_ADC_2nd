"""Leak sensitivity of the tile loop: same bench as tb_top_sndr.py (0.4 V, 1.75 kHz coherent for N = 4096), but only the first 64+K clocks, with the out-to-g leak set by LEAK (ohm).
Reports g and out ranges and how many of the first K bits differ from the saved 10 GOhm run.  usage: LEAK=1e12 [K=1000] [DIV=25] leak_sens.py -> results/leak_<LEAK>.json"""
import sys, os, json, numpy as np
sys.path.insert(0, "/home/claude/cc/dsm_adc/common"); import simlib
HERE = os.path.dirname(os.path.abspath(__file__)); LEAK = os.environ['LEAK']; K = int(os.environ.get('K', 1000)); DIV = int(os.environ.get('DIV', 25))
f = 1.024e6; T = 1/f; N = 4096; A = 0.4; vref = 0.8; fin = 7*f/N; start = 64; ncyc = start + K; vdd = 3.3
b = f".include {os.path.join(HERE, 'tile_pex_pruned.spice')}\nVdda vdda 0 {vdd}\nVclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n"
b += f"Bvin vin 0 V = v(vcm) + {A}*sin(2*3.14159265358979*{fin:.9g}*time)\nBvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\nRleak out g {LEAK}\n"
b += f"Xd vdda 0 clk vin vrp vrn vcm q qb g out dsm_top_pex\n.options reltol=1e-4 vntol=1e-7 {os.environ.get("SOLVEROPT", "")}\n.control\nsave v(q) v(out) v(g)\ntran {T/DIV:.6g} {ncyc*T:.6g} 0 {T/DIV:.6g}\nwrdata OUT v(q) v(out) v(g)\n.endc\n"
a, so = simlib.run(b, 'tt', 27, tag='leak', timeout=20000); t = a[:, 0]
r = dict(leak_ohm=LEAK, K=K, DIV=DIV, reached_s=float(t[-1]), wanted_s=ncyc*T)
if t[-1] >= ncyc*T*0.999:
    bits = np.array([float(np.interp((c + 0.4)*T, t, a[:, 1])) > vdd/2 for c in range(start, ncyc)])
    ref = np.array([int(c) for c in open(os.path.join(HERE, '..', 'rcrun', 'results', 'top_bits_pexp_tt_dt25_dt25.txt')).read().strip()])[:K] if False else np.array([int(c) for c in open('/home/claude/u5/dsm_adc-main/layout/tile2x2/pex/results/top_bits_pexp_tt_r1e10.txt').read().strip()])[:K]
    m = (t >= start*T)
    r.update(bits_differ_vs_1e10=int((bits != ref).sum()), density=round(float(bits.mean()), 4), g_V=[round(float(a[m, 3].min()), 4), round(float(a[m, 3].max()), 4)], out_V=[round(float(a[m, 2].min()), 3), round(float(a[m, 2].max()), 3)])
else:
    r.update(note='ngspice stopped early (timestep too small)', g_V_so_far=[round(float(a[:, 3].min()), 4), round(float(a[:, 3].max()), 4)])
print(json.dumps(r)); json.dump(r, open(os.path.join(HERE, 'results', f'leak_{LEAK}' + os.environ.get('TAG', '') + '.json'), 'w'), indent=1)
