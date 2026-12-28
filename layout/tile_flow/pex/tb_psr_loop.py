"""Closed-loop check of the extracted modulator with different integrator bias elements between out and g, including a power-up from 0 V.
usage: tb_psr_loop.py <leak: res|none|pair|pairn> <start: dc|powerup> [ncyc] [g0]   -> one JSON line
 res   : ideal 10 Gohm (what all earlier results used)        none : nothing (floating g)
 pair  : two anti-parallel diode-connected sky130 5 V pfets (W=5, L=0.5), n-well to vdda     pairn: same with nfets, p-well to gnd
 powerup: Vdda ramps 0 -> 3.3 V in 2 us, the clock starts at 4 us, g starts at g0 (default 0 V) (uic)."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'common')); import simlib
leak, start = sys.argv[1], sys.argv[2]; ncyc = int(sys.argv[3]) if len(sys.argv) > 3 else 48; g0 = sys.argv[4] if len(sys.argv) > 4 else '0'
f = 1.024e6; T = 1/f; vref = 0.8; vdd = 3.3; vins = (0.0, 0.3, -0.4); hold = ncyc; t0 = 4e-6 if start == 'powerup' else 0.0
inc = os.environ.get('NETLIST') or os.path.join(HERE, 'tile_pex_pruned.spice')
pts = ','.join(f"{t0 + k*hold*T:.9g},{l},{t0 + (k+1)*hold*T-2e-9:.9g},{l}" for k, l in enumerate(vins))
b = f".include {inc}\n"
b += (f"Vdda vdda 0 PWL(0 0 2u {vdd})\nVclk clk 0 PULSE(0 {vdd} 4u {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n" if start == 'powerup' else f"Vdda vdda 0 {vdd}\nVclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n")
b += f"Bvin vin 0 V = v(vcm) + pwl(time,{('0,0,' if t0 else '') + pts})\nBvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n"
if leak == 'res': b += "Rleak out g 1e10\n"
elif leak == 'pair': b += "XL1 out out g vdda sky130_fd_pr__pfet_g5v0d10v5 w=5 l=0.5\nXL2 g g out vdda sky130_fd_pr__pfet_g5v0d10v5 w=5 l=0.5\n"
elif leak == 'pairn': b += "XL1 out out g 0 sky130_fd_pr__nfet_g5v0d10v5 w=5 l=0.5\nXL2 g g out 0 sky130_fd_pr__nfet_g5v0d10v5 w=5 l=0.5\n"
b += "Xd vdda 0 clk vin vrp vrn vcm q qb g out dsm_top_pex\n"
if start == 'powerup': b += f".ic v(g)={g0} v(vdda)=0\n"
b += f".options reltol=1e-4 vntol=1e-7 {os.environ.get('SOLVEROPT', '')}\n.control\ntran {T/50:.6g} {t0 + len(vins)*hold*T:.6g} 0 {T/50:.6g}{' uic' if start == 'powerup' else ''}\nwrdata OUT v(q) v(out) v(vcm) v(g)\n.endc\n"
a, _ = simlib.run(b, 'tt', 27, tag='psrloop', timeout=3400); t = a[:, 0]; q = a[:, 1]; out = a[:, 3]; vc = a[:, 5]; g = a[:, 7]
res = dict(leak=leak, start=start, ncyc=ncyc, vcm_V=round(float(vc[-1]), 3))
for k, l in enumerate(vins):
    bits = [float(np.interp(t0 + (k*hold + c + 0.4)*T, t, q)) > vdd/2 for c in range(hold)][16:]
    res[f'vin_{l:+.1f}'] = dict(density=round(float(np.mean(bits)), 3), ideal=round(0.5*(1 + l/vref), 3))
m = t > t0 + 16*T
res['out_swing_V'] = [round(float(out[m].min()), 2), round(float(out[m].max()), 2)]; res['g_range_V'] = [round(float(g[m].min()), 3), round(float(g[m].max()), 3)]
print(json.dumps(res))
