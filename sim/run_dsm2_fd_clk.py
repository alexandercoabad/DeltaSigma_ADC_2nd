"""run_dsm2_fd_pex.py with the six switch phases (p1, p1b, p1a, p1ab, p2, p2b) replaced by the waveforms simulated for the 3.3 V clock path
(1.8 V clock generator -> four 1.8 V to 3.3 V up shifters -> the 20 switch gates as load, wire C from the extraction; sim/clk33/tb_clk33.py).
usage: same arguments as run_dsm2_fd_pex.py plus   clk=<sim/clk33/pwl_*.csv>   (made by tools/clk_pwl.py; one clock period, repeated).
The latch phases pl / plb stay ideal, so the comparator clock of the layout is still not covered. Everything else (extracted C, seeds, ...) as in the pex runs."""
import os, sys, re, runpy, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
keep = []; clk = None
for a in sys.argv[1:]:
    if a.startswith('clk='): clk = a.split('=', 1)[1]
    else: keep.append(a)
assert clk, 'clk=<csv> is required'
rows = list(csv.DictReader(open(clk if os.path.isabs(clk) else os.path.join(os.getcwd(), clk))))
MINDT = float(os.environ.get('CLK_MINDT_NS', 0.1))   # ns; points closer than this are dropped (ngspice breakpoints)
_r = []
for r in rows:                                   # PWL times must strictly increase
    if not _r or float(r['t_ns']) > float(_r[-1]['t_ns']) + MINDT: _r.append(r)
if float(rows[-1]['t_ns']) != float(_r[-1]['t_ns']): _r[-1] = rows[-1]        # keep the closing point
rows = _r
os.environ.setdefault('DEVSET', '1v8')
import dsm2_fd
orig = dsm2_fd.phases
def phases(*a, **k):
    s = orig(*a, **k)
    s = re.sub(r'^V(p1a|p1ab|p1|p1b|p2|p2b) .*\n', '', s, flags=re.M)        # ideal sources of the six switch phases (one line each)
    for n in ('p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b'):
        pts = ' '.join(f"{float(r['t_ns'])*1e-9:.10g} {float(r[n]):.5g}" for r in rows)
        s += f"V{n} {n} 0 PWL({pts} r=0)\n"
    return s
dsm2_fd.phases = phases
sys.argv = [os.path.join(HERE, 'run_dsm2_fd_pex.py')] + keep
runpy.run_path(sys.argv[0], run_name='__main__')
