"""Resistance from each analog pin's own node (rnode "ua[n]") to every device terminal (.tN) of its net, from Magic extresist (tile_flat.res.ext).
usage: python3 pin_res.py [tile_flat.res.ext]"""
import re, heapq, collections, sys, json
path = sys.argv[1] if len(sys.argv) > 1 else 'tile_flat.res.ext'
g = collections.defaultdict(lambda: collections.defaultdict(list)); xy = {}
for ln in open(path):
    t = [a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', ln)]
    if not t: continue
    if t[0] == 'rnode': xy[t[1]] = (float(t[3]), float(t[4]))
    elif t[0] == 'resist':
        net = re.sub(r'\.(t|n)\d+$', '', t[1]); g[net][t[1]].append((t[2], float(t[3]))); g[net][t[2]].append((t[1], float(t[3])))
def dij(gr, s):
    d = {s: 0.0}; q = [(0.0, s)]
    while q:
        c, u = heapq.heappop(q)
        if c > d[u]: continue
        for v, r in gr[u]:
            if c + r < d.get(v, 1e18): d[v] = c + r; heapq.heappush(q, (c + r, v))
    return d
out = {}
for n in range(8):
    pin = f'ua[{n}]'
    if pin not in g: print(f'{pin}: no resistor network in extresist output (single-terminal net)'); continue
    d = dij(g[pin], pin); T = {k: v for k, v in d.items() if re.search(r'\.t\d+$', k)}
    if not T: print(pin, 'no terminals reached'); continue
    far = max(T, key=T.get); near = min(T, key=T.get)
    out[pin] = dict(terminals=len(T), min_ohm=round(T[near], 1), max_ohm=round(T[far], 1), farthest=far)
    print(f'{pin}: pin -> {len(T)} terminals, {T[near]:.1f} .. {T[far]:.1f} ohm (farthest {far})')
json.dump(out, open('pin_res.json', 'w'), indent=1)
