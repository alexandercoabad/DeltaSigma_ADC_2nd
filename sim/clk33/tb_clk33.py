"""Clock-phase path at 3.3 V: 1.8 V clkgen_sc (standard cells) -> four 1.8 V to 3.3 V up shifters (as in the tile) -> the 20 transmission gates of the loop as loads.
usage: python3 tb_clk33.py corner temp vdda vddl [wire=1]   (env SKY130PR, HERE = this folder; edge times in ns)"""
import os, sys, re, subprocess, json, csv, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'common')); import mylib
corner, temp, vdda, vddl = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); wire = int(sys.argv[5]) if len(sys.argv) > 5 else 1
R = mylib.R
inc = mylib.lib(corner) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{corner}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n'
wc = {}
if wire:
    for r in csv.DictReader(open(os.path.join(HERE, '..', 'pex', 'pex1_nets.csv'))): wc[r['net']] = float(r['to_supply_or_ground_fF']) + float(r['to_unlabelled_nodes_fF'])
tg = ''
# (enb, en, terminal a): loads as in the tile
T = [('p1b','p1'),('p1ab','p1a'),('p2b','p2'),('p2b','p2'),('p1b','p1'),('p1ab','p1a'),('p2b','p2'),('p2b','p2')]*2
for i, (enb, en) in enumerate(T): tg += f'Xtg{i} {enb} gnd vdda ta{i} {en} tb{i} tg\nVa{i} ta{i} 0 dc {vdda/2}\nVb{i} tb{i} 0 dc {vdda/2}\n'
cw = ''.join(f'Cw_{n} {n} 0 {wc.get(n, 0)*1e-15:.4e}\n' for n in ('p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b', 'cc')) if wire else ''
cl = ''.join(f'Cl_{n} {n}_l 0 20f\n' for n in ('p1a', 'p1', 'p2', 'cc'))
net = f"""* clock-phase path
{inc}
.include "{HERE}/sclib.spice"
.include "{HERE}/blocks.spice"
.include "{HERE}/clkgen_sc_ref.spice"
Vdda vdda 0 {vdda}
Vddl vddl 0 {vddl}
Vclk clk 0 PULSE(0 {vddl} 100n 1n 1n 488.28n 976.56n)
Xclk clk p1a_l p1ab_l p1_l p1b_l p2_l p2b_l cc_l vddl 0 clkgen_sc
Xup1a vddl p1ab vdda 0 p1a_l p1a up
Xup1 vddl p1b vdda 0 p1_l p1 up
Xup2 vddl p2b vdda 0 p2_l p2 up
Xupcc vddl ccb vdda 0 cc_l cc up
{tg}{cw}{cl}
.temp {temp}
.tran 0.05n 3.2u
.options method=gear reltol=1e-4
.control
run
wrdata {HERE}/out_{corner}_{temp}_{vdda}_{vddl}.dat v(p1) v(p1b) v(p1a) v(p1ab) v(p2) v(p2b) v(cc) v(clk) i(Vdda) i(Vddl)
quit
.endc
.end
"""
open(f'{HERE}/tb.cir', 'w').write(net)
subprocess.run(['ngspice', '-b', f'{HERE}/tb.cir'], capture_output=True, timeout=600)
d = np.loadtxt(f'{HERE}/out_{corner}_{temp}_{vdda}_{vddl}.dat'); t = d[:, 0]*1e9
names = ['p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b', 'cc', 'clk']; V = {n: d[:, 1+2*i] for i, n in enumerate(names)}
def edges(n, thr):
    v = V[n]; idx = np.where(np.diff(np.sign(v - thr)) != 0)[0]; out = []
    for i in idx:
        if t[i] < 1100: continue                  # second cycle onwards (clk edge at 100 ns + 976 ns)
        tc = t[i] + (thr - v[i])/(v[i+1] - v[i])*(t[i+1] - t[i]); out.append(('r' if v[i+1] > v[i] else 'f', tc))
    return out
def cross(v, thr, rising, t0=1100):
    s = np.sign(v - thr); idx = np.where((np.diff(s) > 0) if rising else (np.diff(s) < 0))[0]
    return [t[j] + (thr - v[j])/(v[j+1] - v[j])*(t[j+1] - t[j]) for j in idx if t[j] > t0]
def window(a, b, mode, after):
    """conduction window (start, end) of a TG whose nfet gate is a and pfet gate is b (both in ns), first one starting after `after`."""
    if mode == 'mid': tn, tp = vdda/2, vdda/2
    else: tn, tp = vdda/2 + VT, vdda/2 - VT              # nfet on above tn, pfet on below tp (source at mid supply, body effect in VT)
    s = min(x for x in cross(V[a], tn, True) + cross(V[b], tp, False) if x > after)
    e = max(x for x in cross(V[a], tn, False) + cross(V[b], tp, True) if x > s and x < s + 600)   # last turn-off of the two within the phase
    # a phase is on while EITHER gate conducts: end = when both have stopped = max over the turn-off edges that follow s
    return s, e
VT = float(os.environ.get('VT', '1.2'))
r = dict(corner=corner, temp=temp, vdda=vdda, vddl=vddl, wire=wire)
try:
    for mode in ('mid', 'vt'):
        p2s, p2e = window('p2', 'p2b', mode, 1100)
        p1as, p1ae = window('p1a', 'p1ab', mode, p2e)
        p1s, p1e = window('p1', 'p1b', mode, p2e)
        p2s2, p2e2 = window('p2', 'p2b', mode, p1e)
        r[mode] = dict(gap_p2_to_p1a=round(p1as - p2e, 2), gap_p1_to_p2=round(p2s2 - p1e, 2), p1a_opens_before_p1=round(p1e - p1ae, 2), p1a_on=round(p1ae - p1as, 1), p1_on=round(p1e - p1s, 1), p2_on=round(p2e - p2s, 1))
    ccr = cross(V['cc'], vdda/2, True); p2f = cross(V['p2'], vdda/2, False)
    r['cc_rise_after_p2_fall'] = round(min(x for x in ccr if x > min(x for x in p2f if x > 1100)) - min(x for x in p2f if x > 1100), 1)
    r['vmax'] = {n: round(float(V[n][t > 1100].max()), 3) for n in ('p1', 'p1a', 'p2', 'cc')}; r['vmin'] = {n: round(float(V[n][t > 1100].min()), 3) for n in ('p1', 'p1a', 'p2', 'cc')}
    r['i_vdda_avg_uA'] = round(float(-np.mean(d[t > 1100, 17])*1e6), 2); r['i_vddl_avg_uA'] = round(float(-np.mean(d[t > 1100, 19])*1e6), 2)
except (StopIteration, ValueError) as e:
    r['error'] = repr(e)
print(json.dumps(r))
