import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.getcwd(), 'common')); import mylib
corner = sys.argv[1]; temp = sys.argv[2]; vdd = float(sys.argv[3]); tstop = float(sys.argv[4]); extra = sys.argv[5] if len(sys.argv) > 5 else ''
inc = os.path.join(os.getcwd(), os.environ.get('NETL', 'tile_pex_pruned.spice')); f = 1.024e6; T = 1/f; N = 4096; A = 0.4; vref = 0.8; fin = float(os.environ.get('FIN', 7*f/N)); DIV = 50
b = f".include {inc}\nVdda vdda 0 {vdd}\nVclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n"
b += f"Bvin vin 0 V = v(vcm) + {A}*sin(2*3.14159265358979*{fin:.9g}*time)\nBvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n"
b += (f"Rleak out g {os.environ['LEAK']}\n" if os.environ.get("LEAK") else "")
b += f"Xd vdda 0 clk vin vrp vrn vcm q qb g out dsm_top_pex\n.options reltol=1e-4 vntol=1e-7 {extra}\n.control\nsave v(q) v(out) v(g)\ntran {T/DIV:.6g} {tstop} 0 {T/DIV:.6g}\nwrdata OUT v(q) v(out) v(g)\n.endc\n"
d = tempfile.mkdtemp(dir=os.environ.get('SIMTMP')); out = os.path.join(d, 'out.txt')
net = "* diag\n" + mylib.lib(corner) + f".temp {temp}\n" + b.replace('OUT', out) + "\n.end\n"
p = os.path.join(d, 't.cir'); open(p, 'w').write(net)
try:
    r = subprocess.run(['ngspice', '-b', p], capture_output=True, text=True, timeout=int(os.environ.get('TMO', '400')))
    so = r.stdout
except subprocess.TimeoutExpired as e:
    so = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or ''); print('TIMEOUT')
import numpy as np
if os.path.exists(out):
    a = np.loadtxt(out); print('last time %.6g s, rows %d' % (a[-1, 0], len(a)))
else: print('no output file')
open('diag_last.out','w').write(so)
lines = so.splitlines(); print(len(lines), 'stdout lines'); 
for i, l in enumerate(lines):
    if 'too small' in l.lower() or 'abort' in l.lower() or 'singular' in l.lower() or 'iteration' in l.lower() or 'doAnalyses' in l: print(i, l[:150]); 
print('\n'.join(lines[int(os.environ.get('LA','0')):int(os.environ.get('LB','40'))]))
