"""run_sndr.py (schematic loop: transistor-level OTA, switches, StrongARM comparator) with the clock generator AS HARDENED in layout/dec_clk (hardened_clk.py: 94 cells incl. the buffers
that the hardening flow added) instead of the standard-cell schematic. Same arguments as dsm1/sim/run_sndr.py (use ideal_clk=0 real_clk=1 real_comp=1).   env: REPO, SKY130PR, SC."""
import os, sys
REPO = os.environ['REPO']; H = os.path.dirname(os.path.abspath(__file__)); SC = REPO + '/layout/clkgen_sc'
sys.path[:0] = [REPO + '/dsm1/sim', REPO + '/analog', REPO + '/common', SC, H]
import mylib, cells, hardened_clk
_lib = mylib.lib
def lib2(c, rc=None):
    R = mylib.R
    return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n.include "{SC}/sclib.spice"\n'
mylib.lib = lib2
cells.clockgen = lambda n, clk, vdd='vdda', **dk: hardened_clk.clockgen_hard(n, clk, vdd)
sys.argv[0] = REPO + '/dsm1/sim/run_sndr.py'
exec(compile(open(sys.argv[0]).read(), sys.argv[0], 'exec'))
