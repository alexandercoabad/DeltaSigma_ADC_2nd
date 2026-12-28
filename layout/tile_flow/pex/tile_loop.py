"""Closed-loop check of the extracted tile modulator (tile_pex_pruned.spice, wiring C, junction areas): bit density of q at three DC inputs against the ideal first-order value 0.5*(1 + vin/vref).
No bias element (g floating); 10 Gohm out-g path only if LEAK is set. 16 counted bits per level after 8 settling clocks.
Use SOLVEROPT='method=gear trtol=3' (as 'make tile-loop' does): with the default trapezoidal solver the ff corner gives a false density 0.875/1.0 (numerical, same as the pexn ff control).
usage: python3 tile_loop.py [corner temp vdd]   (default: tt 27 3.3)  -> one JSON line.  needs SKY130PR (Sky130 device models)."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'common')); import simlib
corner, temp, vdd = (sys.argv[1], float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else ('tt', 27.0, 3.3)
f, vref, hold, vins = 1.024e6, 0.8, 24, (0.0, 0.3, -0.4); T = 1 / f
pts = ','.join(f"{k*hold*T:.9g},{l},{(k+1)*hold*T-2e-9:.9g},{l}" for k, l in enumerate(vins))
b = f".include {os.environ.get('NETLIST') or os.path.join(HERE, 'tile_pex_pruned.spice')}\nVdda vdda 0 {vdd}\nVclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n"
b += f"Bvin vin 0 V = v(vcm) + pwl(time,{pts})\nBvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n"
if os.environ.get('LEAK'): b += f"Rleak out g {os.environ['LEAK']}\n"
b += "Xd vdda 0 clk vin vrp vrn vcm q qb g out dsm_top_pex\n"
b += f".options reltol=1e-4 vntol=1e-7 {os.environ.get('SOLVEROPT', '')}\n.control\nsave v(q) v(vcm)\ntran {T/50:.6g} {len(vins)*hold*T:.9g}\nwrdata OUT v(q) v(vcm)\n.endc\n"
a, so = simlib.run(b, corner, temp, tag='tile_loop', timeout=1200)
t = a[:, 0]; q = a[:, 1]; vcm = float(np.interp(0.5 * hold * T, t, a[:, 3]))
dens = []
for k, vin in enumerate(vins):
    bits = [np.interp((k * hold + c + 0.4) * T, t, q) > vdd / 2 for c in range(8, 24)]
    dens.append(round(float(np.mean(bits)), 3))
print(json.dumps(dict(corner=corner, temp=temp, vdd=vdd, vin=list(vins), density=dens, ideal=[round(0.5 * (1 + v / vref), 3) for v in vins], vcm=round(vcm, 3))))
