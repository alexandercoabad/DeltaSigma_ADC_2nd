"""Closed-loop SNDR of the extracted 1x2 tile (analog part: OTA, Cs/Ci, 6 transmission gates, vcm replica, StrongARM comparator, all routing parasitics of tile.gds)
with the standard-cell clock generator (schematic, layout/clkgen_sc; env CLK=hard: the 94-cell generator as hardened in layout/dec_clk, hardened_clk.py) driving the phase nets p1a..p2b, cc, and ideal sources for vin, vrp, vrn.
Same arguments as dsm1/sim/run_sndr.py.   env: REPO (repo root), SKY130PR, PEX (default: tile_pex.spice next to this file), CDEC (decimator load on q, F).
Not in the loop: the decimator and the clock generator inside the hardened macro (their placement and wiring in the tile), wire resistance (capacitance-only extraction)."""
import os, sys
REPO = os.environ['REPO']; H = os.path.dirname(os.path.abspath(__file__)); SC = REPO + '/layout/clkgen_sc'
os.environ.setdefault('DEVSET', '1v8')
sys.path[:0] = [REPO + '/dsm1/sim', REPO + '/analog', REPO + '/common', SC]
import mylib, cells, clkgen_sc, dsm1
if os.environ.get('CLK') == 'hard':                           # clock generator as hardened in layout/dec_clk (94 cells incl. the flow's buffers), see hardened_clk.py
    sys.path.insert(0, H); import hardened_clk
    clkgen_sc.clockgen_sc = lambda n, clk, vdd='vdda', **k: hardened_clk.clockgen_hard(n, clk, vdd)
import numpy as np, analyze                                    # save the 4096-bit stream next to the json (sim/pex_<corner>_M<bin>_bits.npy)
_bf = analyze.bits_from
def _bits(*a, **k):
    b = _bf(*a, **k)
    if len(sys.argv) > 5: np.save(sys.argv[5].replace('.json', '_bits.npy'), np.asarray(b))
    return b
analyze.bits_from = _bits
PEX = os.environ.get('PEX', os.path.join(H, 'tile_pex.spice'))
_lib = mylib.lib
def lib2(c, rc=None):
    R = mylib.R
    return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n.include "{SC}/sclib.spice"\n'
mylib.lib = lib2
def netlist(fclk=1.024e6, vdd=1.8, vref=0.4, vin_amp=0.2, fin=1.9375e3, hold_cycles=1024, rleak=1e10, vin_levels=None, **ignored):
    T = 1.0 / fclk
    s = f"Vdda vdda 0 {vdd}\n"
    s += f"Vclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n" + clkgen_sc.clockgen_sc('g', 'clk')
    s += f'.include "{PEX}"\n'
    s += f"Rleak out g {rleak}\nCdec q 0 {os.environ.get('CDEC', '5e-15')}\n"
    s += f"Bvin vin 0 V = v(vcm) + {vin_amp}*sin(2*3.14159265358979*{fin}*time)\n"
    s += f"Bvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n"
    return s
dsm1.netlist = netlist
sys.argv[0] = REPO + '/dsm1/sim/run_sndr.py'
exec(compile(open(sys.argv[0]).read(), sys.argv[0], 'exec'))
