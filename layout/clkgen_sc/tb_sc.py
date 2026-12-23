import sys, os, json
S = os.environ['SC']; REPO = os.environ['REPO']
sys.path.insert(0, REPO + '/analog'); sys.path.insert(0, REPO + '/common'); sys.path.insert(0, S)
import mylib, cells, clkgen_sc, tb_clk
_lib = mylib.lib
def lib2(c, rc=None):
    R = mylib.R
    return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n.include "{S}/sclib.spice"\n'
mylib.lib = lib2
def run(corner, temp, vdd, **kw):
    cells.clockgen = lambda n, clk, vdd='vdda', **dk: clkgen_sc.clockgen_sc(n, clk, vdd, **kw)
    return tb_clk.main(corner, temp, vdd)
if __name__ == '__main__':
    kw = {k: (int(v) if v.isdigit() else v) for k, v in (a.split('=') for a in sys.argv[4:])}
    print(json.dumps(run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), **kw)))
