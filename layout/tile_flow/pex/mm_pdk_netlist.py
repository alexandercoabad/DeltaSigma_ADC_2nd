"""Whole-loop mismatch with the PDK's own per-device model: every thick-oxide transistor of the extracted tile draws its own N(0,1) samples of toxe, vth0, voff and nfactor
(analog/mismatch.py patches a copy of the PDK model tree, $MM_PR, so that the samples are instance parameters; run `python3 analog/mismatch.py` once). Capacitors: the PDK states
sigma(C)/C = 0.028/sqrt(area in um2) for cap_mim_m3_1; each unit gets its width scaled by N(1, that sigma).
usage: SKY130PR=<original clone> MM_PR=<patched copy> python3 mm_pdk_netlist.py <seed> <out.spice>"""
import sys, os, re, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'analog')); import mismatch
seed = int(sys.argv[1]); rng = np.random.default_rng(seed)
net = open(os.path.join(HERE, 'tile_pex_pruned.spice')).read()
net = mismatch.inject(net, rng)
def cap(m):
    w = float(m.group(2)); l = float(re.search(r'\bl=([\d.eE+-]+)', m.group(0)).group(1)); s = 1 + rng.normal() * 0.028 / math.sqrt(w * l)
    return m.group(1) + f"w={w * s:.5g}"
net = re.sub(r'(^X\S+ [^\n]*sky130_fd_pr__cap_mim_m3_1[^\n]*? l=[\d.eE+-]+ )w=([\d.eE+-]+)', lambda m: m.group(1) + f"w={float(m.group(2)) * (1 + rng.normal() * 0.028 / math.sqrt(float(m.group(2)) * float(re.search(r' l=([\d.eE+-]+)', m.group(1)).group(1)))):.5g}", net, flags=re.M)
open(sys.argv[2], 'w').write(net)
print(f"seed {seed}: {len(re.findall('s_toxe=', net))} devices with PDK mismatch samples")
