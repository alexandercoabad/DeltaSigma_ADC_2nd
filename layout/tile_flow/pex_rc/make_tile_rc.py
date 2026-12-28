"""Tile modulator RC netlist (wire resistance) from tile_rc.spice (Magic flat `extresist`, tolerance 10 ohm, rthresh 0, cthresh 0; rc.tcl) -> tile_rcs_pruned.spice (subckt dsm_top_pex, ports vdda gnd clk vin vrp vrn vcm q qb g out).
Same treatment as layout/top_compact/pex/make_rc_netlist.py --lump: the supply nets (VAPWR, VGND) and the two wide-device diffusion nets ota_core_0.hp.D30 / vcm_replica_0.hp.D0 are lumped to one node each (their wire R is shorted),
cap_array plate overlap removed pair by pair (ca_pex.spice), couplings < 1 fF between non-ground nodes lumped to ground.  Signal nets keep their resistor networks; pad nodes are the bare names."""
import re, collections, sys
SC = {'f': 1e-15, 'p': 1e-12, 'a': 1e-18, 'n': 1e-9, '': 1}
def val(s): m = re.match(r'([\d.eE+-]+)([a-z]?)$', s); return float(m.group(1)) * SC[m.group(2)]
REN = {'VAPWR': 'vdda', 'VGND': 'gnd', 'ua[0]': 'vin', 'ua[1]': 'vrp', 'ua[2]': 'vrn', 'ua[3]': 'vcm', 'ua[4]': 'clk', 'ua[5]': 'out',
       'comp_compact_0.q': 'q', 'comp_compact_0.qb': 'qb', 'ota_core_0.g': 'g', 'cap_array_0.cs_t': 't', 'cap_array_0.cs_b': 'b'}
LUMP = {'VAPWR', 'VGND', 'VSUBS', 'ota_core_0.hp.D30', 'ota_core_0.hp.D0', 'vcm_replica_0.hp.D0'}
INTERNAL = {'q', 'qb', 'g'}                                  # no pad: the port is tied to the first terminal of the net by a 1 mohm resistor
base = lambda n: re.sub(r'\.(t|n)\d+$', '', n)
def node(n):
    b = base(n)
    if b in LUMP: return REN.get(b, 'gnd' if b == 'VSUBS' else b.replace('.', '_'))
    if n == b: return REN.get(b, b)                           # bare = pad node (or an unsplit net)
    return n.replace('[', '_').replace(']', '_')
net = lambda n: REN.get(base(n), base(n))
amap = {'cs_t': 't', 'cs_b': 'b', 'g': 'g', 'ci_b': 'out'}; sub = {}
for ln in open('ca_pex.spice'):
    t = ln.split()
    if t and t[0][0] == 'C' and 'VSUBS' not in t[1:3] and t[1] in amap and t[2] in amap: sub[frozenset((amap[t[1]], amap[t[2]]))] = val(t[3])
src = [l.split() for l in open('tile_rc.spice') if l.strip() and not l.startswith(('*', '.'))]
dev = []; caps = []
for t in src:
    if t[0][0] == 'X':
        ne = next(i for i, w in enumerate(t) if w.startswith('sky130_fd_pr__')); dev.append(' '.join([t[0]] + [node(x) for x in t[1:ne]] + t[ne:]))
    elif t[0][0] == 'R':
        a, b = node(t[1]), node(t[2])
        if a != b: dev.append('%s %s %s %s' % (t[0], a, b, t[3]))
    elif t[0][0] == 'C': caps.append((t[1], t[2], val(t[3])))
    else: dev.append(' '.join(t))
tot = collections.defaultdict(float)
for a, b, v in caps:
    k = frozenset((net(a), net(b)))
    if len(k) == 2 and k in sub: tot[k] += v
fac = {k: max(0.0, (tot[k] - sub[k]) / tot[k]) for k in tot}; removed = sum(min(tot[k], sub[k]) for k in tot)
coup = []; gnd = collections.defaultdict(float); nsm = 0
for a, b, v in caps:
    k = frozenset((net(a), net(b)))
    if k in fac: v *= fac[k]
    na, nb = node(a), node(b)
    if na == nb or v == 0: continue
    if nb == 'gnd': gnd[na] += v
    elif na == 'gnd': gnd[nb] += v
    elif abs(v) < 1e-15: nsm += 1; gnd[na] += v; gnd[nb] += v
    else: coup.append((na, nb, v))
ports = {}
for n in (n for t in src for n in t[1:3]):
    pass
out = ['* tile modulator with wire resistance (Magic extresist), supplies lumped, plate overlap removed (%.1f fF), couplings < 1 fF lumped' % (removed * 1e15),
       '.subckt dsm_top_pex vdda gnd clk vin vrp vrn vcm q qb g out'] + dev
used = {x for l in dev for x in l.split()[1:3]}
for p, first in (('q', 'comp_compact_0.q.t0'), ('qb', 'comp_compact_0.qb.t0'), ('g', 'ota_core_0.g.t0')):
    out.append('Rport_%s %s %s 1m' % (p, p, node(first)))
out += ['Cc%d %s %s %.5gf' % (i, a, b, v * 1e15) for i, (a, b, v) in enumerate(coup)] + ['Cg%d %s gnd %.5gf' % (i, n, v * 1e15) for i, (n, v) in enumerate(sorted(gnd.items())) if n != 'gnd' and v > 0] + ['.ends']
open('tile_rcs_pruned.spice', 'w').write('\n'.join(out) + '\n')
print('R', sum(1 for l in dev if l.startswith('R')), 'devices', sum(1 for l in dev if l[0] == 'X'), 'removed overlap %.1f fF' % (removed * 1e15), 'small couplings', nsm, 'kept', len(coup), 'total C %.0f fF' % (sum(v for _, _, v in caps) * 1e15))
