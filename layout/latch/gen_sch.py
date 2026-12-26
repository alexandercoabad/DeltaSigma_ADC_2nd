"""Reference netlist of the 1.8 V comparator: analog/cells.py strongarm() with DEVSET=1v8 (01v8 devices, L 0.15), 50 fF placeholder loads removed."""
import os, sys
os.environ['DEVSET'] = '1v8'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'analog'))
import cells
net = cells.strongarm('c', 'inp', 'inn', 'clk', 'q', 'qb', c_out=0)
PORTS = ('inp', 'inn', 'clk', 'q', 'qb', 'vdda', 'gnd')
sch = ['* Comparator reference (1.8 V): analog/cells.py strongarm() with DEVSET=1v8, placeholder loads removed', f'.subckt comp {" ".join(PORTS)}']
for ln in net.splitlines():
    if ln.startswith('X'):
        p = ln.split(); p[1:5] = [{'0': 'gnd'}.get(t, t) for t in p[1:5]]; sch.append(' '.join(p))
sch.append('.ends'); open(os.path.join(HERE, 'comp_sch.spice'), 'w').write('\n'.join(sch) + '\n')
