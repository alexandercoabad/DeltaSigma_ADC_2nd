#!/usr/bin/env python3
"""Search for the extracted capacitors that make the low tones low: variants of tile_pex.spice with groups of the 303 parasitic capacitors removed.

Background (RESULTS.md, TESTS_RESULTS.md): with all 303 capacitors the extracted tile gives 41.64 dB at tone bin 9 and 40.76 dB at bin 11; the same netlist without them gives 56.87 and 62.21 dB.
This tool builds netlists in between. A capacitor line is  C<n> <node a> <node b> <value>  (all 303 are node-to-node, supply nets are the nodes 'gnd' and 'vdda').

usage: python3 capsearch.py list                              groups with number of capacitors and total fF (also written as markdown with 'list md')
       python3 capsearch.py make <rm|only> <group> <out.spice>  rm = remove the group's capacitors; only = remove all capacitors that are NOT in the group
       python3 capsearch.py tree <group>                      the two halves <group>.h1 / <group>.h2 with their sizes (bisection step)

groups (a name may be followed by .h1 / .h2 any number of times: first / second half of the group's capacitors, sorted by value, largest first):
  all, none            every capacitor / no capacitor
  net_<name>           capacitors touching the net <name> (g out t b vcm vin vrp vrn dac q qb cc p1a p1ab p1 p1b p2 p2b vdda gnd)
  pair_<a>_<b>         capacitors between the two nets (e.g. pair_g_out = the 194 fF across Ci, pair_t_b = the 96 fF across Cs)
  blk_<prefix>         capacitors touching a node inside an extracted block (prefix before the '/': comp18_0, vcm_replica_0, ota_core_0, ...)
  unnamed              capacitors touching an unlabelled metal fragment (m1_.../m4_...#)
  supply               touching vdda or gnd          sig       touching neither (signal to signal)       clock     touching p1a p1ab p1 p1b p2 p2b or cc
  big10 / mid / small  value >= 10 fF / 1 to 10 fF / < 1 fF
  top_<k>              the k largest        rank_<i>of_<K>   chunk i (1-based) of K equal-count chunks sorted by value, largest first
Nodes that were given a 1 Tohm resistor to gnd by clean_pex.py (the 'Rfl' lines) keep it, so a removal never leaves an isolated node.
"""
import os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('PEX_SRC', os.path.join(H, 'tile_pex.spice'))
NETS = 'g out t b vcm vin vrp vrn dac q qb cc p1a p1ab p1 p1b p2 p2b vdda gnd'.split(); CLK = 'p1a p1ab p1 p1b p2 p2b cc'.split(); SUP = ('vdda', 'gnd')


def fF(s):
    m = re.match(r'([0-9.eE+-]+)([a-zA-Z]*)', s); u = m.group(2).lower()[:1]
    return float(m.group(1)) * {'f': 1.0, 'a': 1e-3, 'p': 1e3, 'n': 1e6, '': 1e15}.get(u, 1.0)


def load():
    lines = open(SRC).read().split('\n'); caps = []
    for i, l in enumerate(lines):
        if l.startswith('C'):
            t = l.split(';')[0].split(); caps.append(dict(line=i, name=t[0], a=t[1], b=t[2], v=fF(t[3])))
    return lines, caps


def base_group(g, caps):
    ids = range(len(caps)); T = lambda c: {c['a'], c['b']}
    if g == 'all': return list(ids)
    if g == 'none': return []
    if g.startswith('net_'): n = g[4:]; return [i for i in ids if n in T(caps[i])]
    if g.startswith('pair_'): _, a, b = g.split('_', 2); return [i for i in ids if T(caps[i]) == {a, b}]
    if g.startswith('blk_'): p = g[4:] + '/'; return [i for i in ids if any(n.startswith(p) for n in T(caps[i]))]
    if g == 'unnamed': return [i for i in ids if any(re.match(r'm\d_\d+_\d+#', n) for n in T(caps[i]))]
    if g == 'supply': return [i for i in ids if T(caps[i]) & set(SUP)]
    if g == 'sig': return [i for i in ids if not T(caps[i]) & set(SUP)]
    if g == 'clock': return [i for i in ids if T(caps[i]) & set(CLK)]
    if g == 'big10': return [i for i in ids if caps[i]['v'] >= 10]
    if g == 'mid': return [i for i in ids if 1 <= caps[i]['v'] < 10]
    if g == 'small': return [i for i in ids if caps[i]['v'] < 1]
    order = sorted(ids, key=lambda i: (-caps[i]['v'], i))
    m = re.fullmatch(r'top_(\d+)', g)
    if m: return order[:int(m.group(1))]
    m = re.fullmatch(r'rank_(\d+)of_(\d+)', g)
    if m:
        i, K = int(m.group(1)), int(m.group(2)); assert 1 <= i <= K; n = len(order); a, b = (i - 1) * n // K, i * n // K; return order[a:b]
    raise SystemExit('unknown group ' + g)


def group(g, caps):
    parts = g.split('.'); ids = base_group(parts[0], caps)
    for h in parts[1:]:
        assert h in ('h1', 'h2'), 'bad suffix ' + h
        o = sorted(ids, key=lambda i: (-caps[i]['v'], i)); k = (len(o) + 1) // 2; ids = o[:k] if h == 'h1' else o[k:]
    return sorted(ids)


def make(mode, g, out):
    lines, caps = load(); sel = set(group(g, caps))
    drop = sel if mode == 'rm' else set(range(len(caps))) - sel
    kill = {caps[i]['line'] for i in drop}
    open(out, 'w').write('\n'.join(l for i, l in enumerate(lines) if i not in kill))
    tot = sum(c['v'] for c in caps); rem = sum(caps[i]['v'] for i in drop)
    return dict(mode=mode, group=g, caps_total=len(caps), caps_removed=len(drop), caps_kept=len(caps) - len(drop), fF_total=round(tot, 1), fF_removed=round(rem, 1), fF_kept=round(tot - rem, 1))


def listing(md=False):
    lines, caps = load(); names = ['all', 'supply', 'sig', 'clock', 'unnamed', 'big10', 'mid', 'small'] + ['net_' + n for n in NETS]
    names += ['pair_g_out', 'pair_t_b'] + sorted('blk_' + p for p in {n.split('/')[0] for c in caps for n in (c['a'], c['b']) if '/' in n})
    names += ['rank_%dof_8' % i for i in range(1, 9)]
    rows = []
    for g in names:
        ids = group(g, caps); rows.append((g, len(ids), sum(caps[i]['v'] for i in ids)))
    if md: print('| group | capacitors | total fF |\n|---|---|---|'); [print('| %s | %d | %.1f |' % r) for r in rows]
    else: [print('%-18s %4d caps %8.1f fF' % r) for r in rows]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['list']: listing(md=a[1:] == ['md'])
    elif a[:1] == ['make'] and len(a) == 4 and a[1] in ('rm', 'only'): import json; print(json.dumps(make(a[1], a[2], a[3])))
    elif a[:1] == ['tree'] and len(a) == 2:
        lines, caps = load()
        for g in (a[1], a[1] + '.h1', a[1] + '.h2'): ids = group(g, caps); print('%-24s %4d caps %8.1f fF' % (g, len(ids), sum(caps[i]['v'] for i in ids)))
    else: sys.exit(__doc__)
