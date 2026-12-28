"""run_dsm2_fd.py with OTA input-referred noise stand-ins (28 Dec 2026). Same arguments as run_dsm2_fd.py plus
   ota_vn=<multiplier>     (0 or absent = off; 1 = the .noise result of one 3.3 V stage at OTA_SCALE 0.5; 2 = twice the amplitude, a sensitivity case)
   ota_vn_seed=<int>       (default 1000*seed+77; the noise draws are independent of the kT/C and reference draws, which keep their seeds)
Mechanism: after dsm2_fd.netlist() has built the netlist, the gate of each main-OTA core device (Xp{i}{side}_*, Xn{i}{side}_*) is moved to a new node gq{i}{side} and a series PWL source gq-g carries the noise (one value per clock, sim/ota_noise_psd.py).
The OTA noise scales as 1/sqrt(OTA_SCALE/0.5) (1/f and thermal both about 1/sqrt(W L)): an assumption. Only DEVSET=5v0 has a noise table."""
import os, sys, re, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
args = sys.argv[1:]; vn = 0.0; vseed = None; keep = []
for a in args:
    if a.startswith('ota_vn_seed='): vseed = int(float(a.split('=')[1]))
    elif a.startswith('ota_vn='): vn = float(a.split('=')[1])
    else: keep.append(a)
corner = keep[0] if keep else 'tt'; kv = {k: v for k, v in (a.split('=') for a in keep[4:])}
temp = float(kv.get('temp', 27.0)); seed = int(float(kv.get('seed', 1))); fclk = float(kv.get('fclk', 1.024e6))
os.environ.setdefault('DEVSET', '1v8')
import dsm2_fd, ota_noise_psd
if vn:
    assert os.environ['DEVSET'] == '5v0', "ota_vn has a noise table for DEVSET=5v0 only"
    osc = float(os.environ.get('OTA_SCALE', '0.5')); scl = vn*(0.5/osc)**0.5
    orig = dsm2_fd.netlist
    def netlist(**kw):
        s = orig(**kw); T = 1.0/kw.get('fclk', fclk); n = int(kw.get('ncyc', 0)) + 2
        out = []; extra = ""; k = 0
        for sd in ('p', 'n'):
            for i in (1, 2):
                x = ota_noise_psd.sequence(n, corner, temp, kw.get('fclk', fclk), scl, (vseed if vseed is not None else 1000*seed + 77) + 10*i + (0 if sd == 'p' else 1))
                pts = [f"{j*T:.9g} {x[j]:.9e} {(j+1)*T-3e-9:.9g} {x[j]:.9e}" for j in range(n)]
                extra += f"Vq{i}{sd} gq{i}{sd} g{i}{sd} PWL(\n" + "".join("+ " + " ".join(pts[j:j+4]) + "\n" for j in range(0, n, 4)) + "+ )\n"
        cnt = 0
        for ln in s.split("\n"):
            m = re.match(r"^X([pn])([12])([pn])_\d+ (\S+) (g[12][pn]) ", ln)
            if m and m.group(2) + m.group(3) == m.group(5)[1:]:
                ln = ln.replace(f" {m.group(5)} ", f" gq{m.group(5)[1:]} ", 1); cnt += 1
            out.append(ln)
        assert cnt >= 8, f"expected the core devices of 4 OTAs, found {cnt}"
        s = "\n".join(out)
        i = s.rfind(".end"); return (s[:i] + extra + s[i:]) if i >= 0 else s + extra
    dsm2_fd.netlist = netlist
sys.argv = [os.path.join(HERE, 'run_dsm2_fd.py')] + keep
runpy.run_path(sys.argv[0], run_name='__main__')
