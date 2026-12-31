"""Parasitic capacitances of the design nets from the Magic flat extraction of the 3.3 V tile (labels NET_<net> added at every pin of pins.csv by pex_label.py).
usage: python3 -I pex_parasitics.py tile_pex.spice out_prefix"""
import re, sys, csv, collections
PORT = {'VAPWR': 'vdda', 'VGND': 'gnd', 'VDPWR': 'vddl', 'ua[0]': 'vinp', 'ua[1]': 'vinn', 'ua[2]': 'vrp', 'ua[3]': 'vrn', 'clk': 'clk', 'ui_in[1]': 'clkg', 'ena': 'ena', 'rst_n': 'rst_n', 'uo_out[0]': 'sdo', 'uo_out[1]': 'fs'}
def val(s):
    m = re.match(r'([0-9.eE+-]+)([afpnumkgM]?)', s); sc = {'a': 1e-18, 'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'k': 1e3, '': 1, 'g': 1e9, 'M': 1e6}
    return float(m.group(1))*sc[m.group(2)]
def net(n): return n[4:] if n.startswith('NET_') else PORT.get(n)
gnds = {'gnd'}; sup = {'vdda', 'vddl', 'gnd'}
pair = collections.defaultdict(float); tog = collections.defaultdict(float); toint = collections.defaultdict(float); n = 0
txt = open(sys.argv[1]).read().replace('\n+', ' ')
for ln in txt.split('\n'):
    w = ln.split()
    if not w or not w[0].startswith('C') or len(w) < 4: continue
    a, b, c = net(w[1]), net(w[2]), val(w[3]); n += 1
    if a and b:
        if a == b: continue
        if a in sup and b in sup: continue
        if b in sup: tog[a] += c
        elif a in sup: tog[b] += c
        else: pair[tuple(sorted((a, b)))] += c
    elif a and not b: toint[a] += c
    elif b and not a: toint[b] += c
print(n, 'caps read')
nets = sorted(set(tog) | set(toint) | {x for p in pair for x in p})
with open(sys.argv[2]+'_nets.csv', 'w') as f:
    f.write('net,to_supply_or_ground_fF,to_unlabelled_nodes_fF,coupling_to_other_design_nets_fF\n')
    for x in nets:
        cp = sum(c for p, c in pair.items() if x in p)
        f.write(f'{x},{tog[x]*1e15:.3f},{toint[x]*1e15:.3f},{cp*1e15:.3f}\n')
with open(sys.argv[2]+'_pairs.csv', 'w') as f:
    f.write('net_a,net_b,fF\n')
    for (a, b), c in sorted(pair.items(), key=lambda z: -z[1]): f.write(f'{a},{b},{c*1e15:.3f}\n')
