"""tile_pex.spice (Magic flat C extraction of the tile with the decimator and level shifters removed) -> tile_pex_pruned.spice, subckt dsm_top_pex (same ports as the SMACD modulator).
Same two corrections as layout/top_compact/pex/make_pex_netlist.py + prune_pex.py: cap_array plate-overlap capacitance (measured on the standalone array, ca_pex.spice) is removed pair by pair,
couplings < 1 fF between non-ground nodes are lumped to ground."""
import re, collections
SC = {'f': 1e-15, 'p': 1e-12, 'a': 1e-18, 'n': 1e-9, '': 1}
def val(s): m = re.match(r'([\d.eE+-]+)([a-z]?)$', s); return float(m.group(1)) * SC[m.group(2)]
REN = {'VAPWR': 'vdda', 'VGND': 'gnd', 'ua[4]': 'clk', 'ua[0]': 'vin', 'ua[1]': 'vrp', 'ua[2]': 'vrn', 'ua[3]': 'vcm', 'ua[5]': 'out', 'tg_x0p5_mf_1/en': 'q', 'tg_x0p5_mf_0/en': 'qb', 'ota_core_0/g': 'g',
       'tg_x0p5_mf_4/b': 't', 'tg_x0p5_mf_5/b': 'b'}   # tg_5 = xsin (b), tg_4 = xst1 (t), tg_1 = xdp (en = q), tg_0 = xdn (en = qb): from the .ext `use` positions
amap = {'cs_t': 't', 'cs_b': 'b', 'g': 'g', 'ci_b': 'out'}
sub = {}
for ln in open('ca_pex.spice'):
    t = ln.split()
    if t and t[0][0] == 'C' and 'VSUBS' not in t[1:3] and t[1] in amap and t[2] in amap: sub[frozenset((amap[t[1]], amap[t[2]]))] = val(t[3])
ren = lambda n: REN.get(n, n)
dev = []; caps = []; removed = 0.0
for ln in open('tile_pex.spice'):
    t = ln.split()
    if not t or t[0].startswith('*') or t[0] in ('.end', '.ends'): continue
    if t[0][0] == 'C':
        a, b, v = ren(t[1]), ren(t[2]), val(t[3]); k = frozenset((a, b))
        if k in sub: s = sub[k]; removed += min(v, s); v -= s
        if v < 0.01e-15: continue
        caps.append((a, b, v))
    elif t[0][0] == 'X':
        n = len(t); dev.append(' '.join([t[0]] + [ren(x) if '=' not in x and not x.startswith('sky130') and not re.match(r'^[lw]=', x) else x for x in t[1:]]))
    else: dev.append(' '.join(t))
coup = []; gnd = collections.defaultdict(float); ns = 0; vs = 0.0
for a, b, v in caps:
    if 'gnd' in (a, b): gnd[a if b == 'gnd' else b] += v
    elif v < 1e-15: ns += 1; vs += v; gnd[a] += v; gnd[b] += v
    else: coup.append((a, b, v))
out = ['* tile modulator (decimator and level shifters removed), Magic flat C extraction, plate overlap removed (%.1f fF), couplings < 1 fF lumped to ground' % (removed * 1e15),
       '.subckt dsm_top_pex vdda gnd clk vin vrp vrn vcm q qb g out'] + dev
out += ['Cc%d %s %s %.5gf' % (i, a, b, v * 1e15) for i, (a, b, v) in enumerate(coup)] + ['Cg%d %s gnd %.5gf' % (i, n, v * 1e15) for i, (n, v) in enumerate(sorted(gnd.items()))] + ['.ends']
open('tile_pex_pruned.spice', 'w').write('\n'.join(out) + '\n')
tot = sum(v for _, _, v in caps)
print('removed %.1f fF plate overlap; %d couplings <1fF (%.0f fF) lumped; %d couplings + %d ground lumps; total C %.0f fF' % (removed * 1e15, ns, vs * 1e15, len(coup), len(gnd), tot * 1e15))
