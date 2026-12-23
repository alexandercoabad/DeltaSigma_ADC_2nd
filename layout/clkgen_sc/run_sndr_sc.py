"""run_sndr.py with the standard-cell clock generator (layout/clkgen_sc) in place of cells.clockgen. Same arguments as dsm1/sim/run_sndr.py.
env: REPO = repo root; SC = layout/clkgen_sc (sclib.spice, clkgen_sc.py)."""
import os, sys
REPO = os.environ['REPO']; SC = os.environ.get('SC', os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO + '/dsm1/sim', REPO + '/analog', REPO + '/common', SC]
import mylib, cells, clkgen_sc
_lib = mylib.lib
def lib2(c, rc=None):
    R = mylib.R
    return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n.include "{SC}/sclib.spice"\n'
mylib.lib = lib2
cells.clockgen = lambda n, clk, vdd='vdda', **dk: clkgen_sc.clockgen_sc(n, clk, vdd)
sys.argv[0] = REPO + '/dsm1/sim/run_sndr.py'
exec(compile(open(sys.argv[0]).read(), sys.argv[0], 'exec'))
