"""Adds assumed random mismatch to the flat extracted tile netlist and writes a new netlist.
ngspice cannot draw a separate PDK mismatch sample per instance (the model's sample is one global parameter; dsm1/analog/mismatch.py works around that by copying models, used for the comparator study). Here the mismatch is instead a simple ASSUMED Pelgrom model, not PDK data:
  * every nfet/pfet_g5v0d10v5 gets a series DC source at its gate = N(0,1) * AVT / sqrt(w*l)  (w, l in um as written in the netlist; AVT in V*um)
  * every cap_mim_m3_1 unit gets its width scaled by (1 + N(0,1) * SIGC)
usage: python3 mm_netlist.py <seed> <out.spice> [AVT=0.020] [SIGC=0.01]   (netlist = tile_pexp pruned in this directory)"""
import sys, os, re, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
seed = int(sys.argv[1]); out = sys.argv[2]; AVT = float(sys.argv[3]) if len(sys.argv) > 3 else 0.020; SIGC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.01
rng = random.Random(seed); lines = open(os.path.join(HERE, 'tile_pex_pruned.spice')).read().split('\n'); o = []; srcs = []; k = 0; sv = []
for ln in lines:
    t = ln.split()
    if t and t[0].startswith('X') and ('pfet_g5v0d10v5' in ln or 'nfet_g5v0d10v5' in ln):
        w = float(re.search(r'\bw=([\d.eE+-]+)', ln).group(1)); l = float(re.search(r'\bl=([\d.eE+-]+)', ln).group(1))
        dv = rng.gauss(0, 1) * AVT / math.sqrt(w * l); sv.append(dv); k += 1
        g = t[2]; ng = f"mm_g{k}"; t[2] = ng; o.append(' '.join(t)); srcs.append(f"Vmm{k} {g} {ng} dc {dv:.6g}")
    elif t and t[0].startswith('X') and 'cap_mim_m3_1' in ln:
        s = 1 + rng.gauss(0, 1) * SIGC; m = re.search(r'\bw=([\d.eE+-]+)', ln); o.append(ln.replace(m.group(0), f"w={float(m.group(1)) * s:.5g}"))
    else: o.append(ln)
# the sources go inside the subckt, before .ends
i = max(j for j, x in enumerate(o) if x.strip().lower().startswith('.ends')); o[i:i] = srcs
open(out, 'w').write('\n'.join(o))
print(f"seed {seed}: {k} gate offsets, sigma(dv) range {min(sv)*1e3:.1f}..{max(sv)*1e3:.1f} mV, rms {math.sqrt(sum(x*x for x in sv)/len(sv))*1e3:.2f} mV")
