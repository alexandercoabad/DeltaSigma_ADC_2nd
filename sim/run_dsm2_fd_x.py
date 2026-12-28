"""run_dsm2_fd_vn.py (and so run_dsm2_fd.py) with solver-stability options (28 Dec 2026). Same arguments plus
   ncap=<farads>     explicit capacitor to ground on every OTA output (out1p/n, out2p/n) and every integrator virtual-ground node (g1p/n, g2p/n); 0 = off
   cshunt=<farads>   ngspice option CSHUNT: a capacitor from EVERY node to ground (checked to be accepted by ngspice 42); 0 = off
   rshunt=<ohm>      ngspice option RSHUNT: a resistor from every node to ground (a DC path for floating nodes); 0 = off
Why: dsm2-v33, v33m, v33n and v33f stop with 'timestep too small' at random clocks on all four retry settings (thick-oxide devices at warm corners). These options test whether very small stray capacitances or a DC path at every node remove the stops. They change the circuit slightly: ncap and cshunt add load (an OTA output already sees 0.5 to 10 pF of integrator capacitor, so 1 to 10 fF is 0.1 to 1 %), and rshunt of 1e12 ohm or more is below the 10 GOhm leak already in the loop. A result that finishes only with these options is a result of the loop with them; compare it with a run that finishes without them (same seed) before using it."""
import os, sys, re, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
ncap = cs = rs = 0.0; keep = []
for a in sys.argv[1:]:
    if a.startswith('ncap='): ncap = float(a.split('=')[1])
    elif a.startswith('cshunt='): cs = float(a.split('=')[1])
    elif a.startswith('rshunt='): rs = float(a.split('=')[1])
    else: keep.append(a)
os.environ.setdefault('DEVSET', '1v8')
import dsm2_fd
orig = dsm2_fd.netlist
def netlist(**kw):
    s = orig(**kw); extra = ""
    if ncap:
        for i in (1, 2):
            for sd in ('p', 'n'):
                for nd in (f"out{i}{sd}", f"g{i}{sd}"):
                    assert re.search(rf"(?<!\S){nd}(?!\S)", s), f"node {nd} not in the netlist"
                    extra += f"Cx_{nd} {nd} 0 {ncap:g}\n"
    if cs: extra += f".options cshunt={cs:g}\n"
    if rs: extra += f".options rshunt={rs:g}\n"
    i = s.rfind(".end"); return (s[:i] + extra + s[i:]) if i >= 0 else s + extra
dsm2_fd.netlist = netlist
sys.argv = [os.path.join(HERE, 'run_dsm2_fd_vn.py')] + keep
runpy.run_path(sys.argv[0], run_name='__main__')
