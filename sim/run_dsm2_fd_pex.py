"""run_dsm2_fd.py with the Magic-extracted tile parasitic capacitances added (31 Dec 2026). Same arguments as run_dsm2_fd.py plus
   pex=<0|1|2>   0 = off (control), 1 = all extracted C, 2 = all except the MIM-associated pairs (g-out, t-b of each integrator side), which
                 may duplicate the cap_mim device itself (default 1)
   dc=<0|1>      1 = DC input: the sine of the input sources is removed and vin_amp (signed, V per side) is the DC level (INL sweep; analyse bits with the CIC3 model)
   pex_min=<fF>  smallest coupling kept (default 0.2)
Source: sim/pex/pex1_nets.csv, pex1_pairs.csv (tools/pex_parasitics.py on the flat extraction of the tile, ext2spice cthresh 0, rthresh infinite).
Mapping: each extracted net that is a free node of the sim netlist gets its ground cap (to supply/ground + to unlabelled nodes); a coupling between two
sim free nodes becomes a floating cap; a coupling to a net that is an ideal source or is not in the sim (clock buffers, qd, cc, ena...) becomes a ground cap
on the other node. Not covered: wire resistance, parasitics inside the OTA/TG/latch cells beyond what the extraction places on these nets, the layout comparator's own timing."""
import os, sys, re, csv, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
keep = []; mode = 1; cmin = 0.2; dc = 0
for a in sys.argv[1:]:
    if a.startswith('dc='): dc = int(a.split('=')[1])
    elif a.startswith('pex_min='): cmin = float(a.split('=')[1])
    elif a.startswith('pex='): mode = int(a.split('=')[1])
    else: keep.append(a)
os.environ.setdefault('DEVSET', '1v8')
import dsm2_fd
SRC = {'p1','p1a','p1ab','p1b','p2','p2b','vinp','vinn','vrp','vrn','vdda','vddl','gnd','0'}
def mim(a, b):
    m = lambda x, y: re.fullmatch(r'g(\d[pn])', x) and y == 'out' + x[1:] or re.fullmatch(r't(\d[pn])', x) and y == 'b' + x[1:]
    return bool(m(a, b) or m(b, a))
orig0 = dsm2_fd.netlist
def netlist0(**kw):
    s = orig0(**kw)
    if dc: s = re.sub(r'\*sin\([^)]*\)', '', s)
    return s
dsm2_fd.netlist = netlist0
if mode:
    orig = dsm2_fd.netlist
    def netlist(**kw):
        s = orig(**kw)
        nodes = set()
        for ln in s.split("\n"):
            if ln[:1] in "RCXMVIE" and ln.strip(): nodes.update(ln.split()[1:5])
        free = {n for n in nodes if n not in SRC}
        gnd = {}; flo = {}
        for r in csv.DictReader(open(os.path.join(HERE, 'pex', 'pex1_nets.csv'))):
            n = r['net']
            if n in free: gnd[n] = gnd.get(n, 0) + float(r['to_supply_or_ground_fF']) + float(r['to_unlabelled_nodes_fF'])
        for r in csv.DictReader(open(os.path.join(HERE, 'pex', 'pex1_pairs.csv'))):
            a, b, c = r['net_a'], r['net_b'], float(r['fF'])
            if c < cmin or (mode == 2 and mim(a, b)): continue
            fa, fb = a in free, b in free
            if fa and fb: flo[(a, b)] = flo.get((a, b), 0) + c
            elif fa: gnd[a] = gnd.get(a, 0) + c
            elif fb: gnd[b] = gnd.get(b, 0) + c
        ex = f"* extracted parasitics (pex={mode})\n"
        ex += "".join(f"Cpxg_{n} {n} 0 {c*1e-15:.6e}\n" for n, c in sorted(gnd.items()))
        ex += "".join(f"Cpxc_{a}_{b} {a} {b} {c*1e-15:.6e}\n" for (a, b), c in sorted(flo.items()))
        print(f"[pex] mode {mode}: {len(gnd)} ground caps ({sum(gnd.values()):.0f} fF), {len(flo)} coupling caps ({sum(flo.values()):.0f} fF)", file=sys.stderr)
        i = s.rfind(".end"); return (s[:i] + ex + s[i:]) if i >= 0 else s + ex
    dsm2_fd.netlist = netlist
sys.argv = [os.path.join(HERE, 'run_dsm2_fd.py')] + keep
runpy.run_path(sys.argv[0], run_name='__main__')
