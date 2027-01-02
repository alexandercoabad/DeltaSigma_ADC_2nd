"""run_dsm2_fd_pex.py with the six switch phases (p1, p1b, p1a, p1ab, p2, p2b) replaced by trapezoids fitted to the waveforms simulated for the 3.3 V clock path
(1.8 V clock generator -> four 1.8 V to 3.3 V up shifters -> the 20 switch gates as load, wire C from the extraction; sim/clk33/tb_clk33.py).
usage: same arguments as run_dsm2_fd_pex.py plus   slew_min=<ns> (optional floor for all edge times, 0 = as fitted)  clk=<sim/clk33/pwl_*.csv>  (optional: without it the ideal phases are kept, which gives the like-for-like control for vcm_lag_us)   (made by tools/clk_pwl.py; one clock period).
Each phase becomes a PULSE source whose two edges have the simulated 50 % crossing times and the simulated 10-90 % transition times (scaled to 0-100 %), levels 0 and VDD,
so the non-overlap gaps and the skews of the generator are kept; the overshoot of a few tens of mV and the edge shape are not. (A PWL table of the whole period repeated with r=0
made ngspice stop with 'timestep too small' within 9 to 1000 clocks, see docs/V33_CLOCK_LOOP.md.) The latch phases pl / plb stay ideal.
The fitted parameters are printed to stderr.
vcm_lag_us=<us>  (2 Jan 2027) the behavioural input and reference sources Bvinp/Bvinn/Bvrp/Bvrn are written as v(vcm) + ..., i.e. they follow the on-chip vcm node with ZERO delay. In v33k
                 ngspice stopped with 'Timestep too small ... trouble with node bvinn#branch' (or bvrn) at the p1a/p1ab edge in 4 of 6 runs. With vcm_lag_us > 0 the four sources follow a
                 low-passed copy of vcm (ideal source, 1 kohm, C = tau/1 kohm) instead: the pin voltages no longer react to the chip's own vcm within a clock, which is also what external
                 pins do; the DC common mode is unchanged. Default 0 = unchanged netlist."""
import os, sys, re, runpy, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
keep = []; clk = None; lag = 0.0; slew_min = 0.0; pin_r = 0.0; rshunt = 0.0     # ns; floor for the edge times, 0 = as fitted
for a in sys.argv[1:]:
    if a.startswith('clk='): clk = a.split('=', 1)[1]
    elif a.startswith('rshunt='): rshunt = float(a.split('=', 1)[1])    # ohm, ngspice .options rshunt: a resistor from every node to ground (floating nodes in the dead time)
    elif a.startswith('pin_r='): pin_r = float(a.split('=', 1)[1])      # ohm, series resistor between each behavioural pin source and its pin (0 = none)
    elif a.startswith('slew_min='): slew_min = float(a.split('=', 1)[1])
    elif a.startswith('vcm_lag_us='): lag = float(a.split('=', 1)[1])*1e-6      # 2 Jan 2027: see the docstring note below (default 0 = off, as in v33k)
    else: keep.append(a)
if clk:
    rows = list(csv.DictReader(open(clk if os.path.isabs(clk) else os.path.join(os.getcwd(), clk))))
    tns = np.array([float(r['t_ns']) for r in rows]); TNS = float(tns[-1])
    NAMES = ('p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b'); W = {n: np.array([float(r[n]) for r in rows]) for n in NAMES}
    def cross(t, v, thr):
        """(time, direction) of every crossing of thr, linear interpolation"""
        out = []
        for i in np.where(np.diff(np.sign(v - thr)) != 0)[0]:
            out.append((t[i] + (thr - v[i])/(v[i+1] - v[i])*(t[i+1] - t[i]), 1 if v[i+1] > v[i] else -1))
        return out
    def fit(n):
        v = W[n]; lo, hi = float(v.min()), float(v.max()); vd = hi - lo
        c = cross(tns, v, lo + 0.5*vd)
        assert len(c) == 2 and c[0][1] != c[1][1], f'{n}: expected one pulse per period, got {c}'
        def slew(tc, d):                                     # 10-90 % time of the edge near tc, scaled to a 0-100 % ramp
            a = [t for t, dd in cross(tns, v, lo + 0.1*vd) if dd == d and abs(t - tc) < 20]; b = [t for t, dd in cross(tns, v, lo + 0.9*vd) if dd == d and abs(t - tc) < 20]
            return abs(b[0] - a[0])/0.8
        (t1, d1), (t2, d2) = c; s1, s2 = max(slew(t1, d1), slew_min), max(slew(t2, d2), slew_min)   # slew_min: 50 % crossing times stay, only the ramps get slower
        return dict(first=d1, t1=t1, s1=s1, t2=t2, s2=s2)
    P = {n: fit(n) for n in NAMES}
def phases_src(vdd):
    s = ''
    for n in NAMES:
        f = P[n]; lo, hi = (0.0, vdd) if f['first'] > 0 else (vdd, 0.0)
        td = (f['t1'] - f['s1']/2) % TNS; pw = (f['t2'] - f['s2']/2) - (f['t1'] + f['s1']/2) if f['t2'] > f['t1'] else 0
        s += f"V{n} {n} 0 PULSE({lo} {hi} {td*1e-9:.6g} {f['s1']*1e-9:.4g} {f['s2']*1e-9:.4g} {pw*1e-9:.6g} {TNS*1e-9:.8g})\n"
    return s
if clk:
    for n in NAMES: print('[clk]', n, {k: round(float(x), 3) for k, x in P[n].items()}, file=sys.stderr)
os.environ.setdefault('DEVSET', '1v8')
import dsm2_fd
orig = dsm2_fd.phases
def phases(T, vdd, *a, **k):
    s = orig(T, vdd, *a, **k)
    s = re.sub(r'^V(p1a|p1ab|p1|p1b|p2|p2b) .*\n', '', s, flags=re.M)        # ideal sources of the six switch phases (one line each)
    return s + phases_src(vdd)
if clk: dsm2_fd.phases = phases
if lag > 0:
    orig_nl = dsm2_fd.netlist
    def netlist_lag(**kw):
        t = orig_nl(**kw)
        t, n = re.subn(r'^(B(?:vinp|vinn|vrp|vrn) \S+ \S+ V = )v\(vcm\)', r'\1v(vcml)', t, flags=re.M); assert n == 4, n
        ex = f"* vcm_lag_us: low-passed vcm for the pin sources\nBvcml0 vcml0 0 V = v(vcm)\nRvcml vcml0 vcml 1k\nCvcml vcml 0 {lag/1e3:.6g}\n"
        i = t.rfind('.end'); return (t[:i] + ex + t[i:]) if i >= 0 else t + ex
    dsm2_fd.netlist = netlist_lag
    print(f'[clk] vcm_lag_us = {lag*1e6:g}', file=sys.stderr)
if pin_r > 0:
    orig_nl2 = dsm2_fd.netlist
    def netlist_pin(**kw):
        t = orig_nl2(**kw)
        t, n = re.subn(r'^(B(vinp|vinn|vrp|vrn)) (\S+) 0 V =', lambda m: f'{m.group(1)} {m.group(3)}_s 0 V =', t, flags=re.M); assert n == 4, n
        ex = ''.join(f'Rpin_{x} {x}_s {x} {pin_r:g}\n' for x in ('vinp', 'vinn', 'vrp', 'vrn'))
        i = t.rfind('.end'); return (t[:i] + '* pin_r: series resistance of the pin sources\n' + ex + t[i:]) if i >= 0 else t + ex
    dsm2_fd.netlist = netlist_pin
    print(f'[clk] pin_r = {pin_r:g} ohm', file=sys.stderr)
if rshunt > 0:
    orig_nl3 = dsm2_fd.netlist
    def netlist_rs(**kw):
        t = orig_nl3(**kw); ex = f'.options rshunt={rshunt:g}\n'
        i = t.rfind('.end'); return (t[:i] + ex + t[i:]) if i >= 0 else t + ex
    dsm2_fd.netlist = netlist_rs
    print(f'[clk] rshunt = {rshunt:g} ohm', file=sys.stderr)
# 2 Jan: keep the ngspice output of every call (the runner throws it away), so an aborted run says WHY it stopped.
import simlib
_run = simlib.run; _k = [0]
def run_logged(body, *a, **kw):
    _k[0] += 1; od = os.environ.get('NGLOG_DIR', os.getcwd()); tag = f'ngspice_attempt{_k[0]:02d}'
    try:
        r = _run(body, *a, **kw)
    except Exception as e:
        open(os.path.join(od, tag + '.txt'), 'w').write(str(e)); raise
    t_end = float(r[0][-1, 0])
    clean = re.sub(r'Reference value : *\S+', ' ', r[1]); msgs = re.findall(r'[^\n]*(?:Timestep too small|trouble with|singular matrix|aborted)[^\n]*', clean)
    open(os.path.join(od, tag + '.txt'), 'w').write(f'last time point {t_end:.6e} s ({t_end*1.024e6:.2f} clocks)\n--- ngspice messages (the "Reference value" lines are removed) ---\n' + '\n'.join(m.strip() for m in msgs[-20:]) + '\n--- ngspice stdout, last 3000 characters without blank lines ---\n' + re.sub(r'\n\s*\n+', '\n', clean)[-3000:])
    return r
simlib.run = run_logged
if clk: print('[clk] slew_min', slew_min, 'ns', file=sys.stderr)
sys.argv = [os.path.join(HERE, 'run_dsm2_fd_pex.py')] + keep
runpy.run_path(sys.argv[0], run_name='__main__')
