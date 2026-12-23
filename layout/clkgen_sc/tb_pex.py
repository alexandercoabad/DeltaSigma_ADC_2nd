"""Same bench as tb_sc.py, with the extracted layout (lay/clkgen_sc_pex.spice: parasitic capacitance to substrate and coupling, no wire resistance) instead of the schematic.
usage: SC=$PWD REPO=<repo root> python3 tb_pex.py tt 27 1.8"""
import sys, os, json
S = os.environ['SC']; REPO = os.environ['REPO']
sys.path.insert(0, REPO + '/analog'); sys.path.insert(0, REPO + '/common'); sys.path.insert(0, S)
import mylib, cells, tb_clk
_lib = mylib.lib
PEX = os.environ.get('PEX', S + '/lay/clkgen_sc_pex.spice')
def lib2(c, rc=None):
    R = mylib.R
    return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n'
mylib.lib = lib2
def clk_pex(n, clk, vdd='vdda', **dk):
    # extracted ports: p1 p1b p1a p1ab clk p2 p2b cc gnd vdda
    return f'.include "{PEX}"\nXclkpex p1 p1b p1a p1ab {clk} p2 p2b cc 0 {vdd} clkgen_sc_flat\n'
def run(corner, temp, vdd):
    cells.clockgen = clk_pex
    return tb_clk.main(corner, temp, vdd)
if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))))
