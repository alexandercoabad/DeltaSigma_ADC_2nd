"""Capacitance report of tile_pex.spice: for the signal nets, total wire capacitance to ground (substrate, supplies) and the largest couplings to other nets (fF).  Excludes the MIM capacitors (devices)."""
import re, collections
names = ['g', 't', 'b', 'out', 'vcm', 'dac', 'vin', 'vrp', 'vrn', 'q', 'qb', 'cc', 'p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b']
def val(s):
    m = re.match(r'([0-9.eE+-]+)([afpnu]?)', s); return float(m.group(1)) * {'a': 1e-3, 'f': 1, 'p': 1e3, 'n': 1e6, 'u': 1e9, '': 1e15}[m.group(2)]
C = collections.defaultdict(lambda: collections.defaultdict(float))
for l in open('tile_pex.spice'):
    t = l.split()
    if t and t[0][0] == 'C':
        a, b, v = t[1], t[2], val(t[3]); C[a][b] += v; C[b][a] += v
print('%-5s %9s %9s   largest couplings (fF)' % ('net', 'to gnd', 'to vdda'))
for n in names:
    g = C[n].get('gnd', 0) + C[n].get('0', 0); v = C[n].get('vdda', 0)
    oth = sorted(((x, y) for x, y in C[n].items() if x not in ('gnd', '0', 'vdda')), key=lambda z: -z[1])[:4]
    print('%-5s %9.2f %9.2f   %s' % (n, g, v, ', '.join('%s %.2f' % (x.split('/')[-1][:14], y) for x, y in oth)))
