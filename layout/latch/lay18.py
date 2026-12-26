"""Row generator for small 1.8 V (01v8, nf = 1) analog/digital cells: PDK pcells, two rows (N bottom, P top), channel between them.
Wiring: strip stubs and gate stubs on metal2, horizontal tracks on metal3, gate jog on metal1.  Units: 1 = 5 nm.
Per device: one strip pad at the end of the strip near the channel, the other at the far end (adjacent strips are only 0.44 um apart, so their pads are staggered in y);
gate contact on the channel side, jogged right on metal1 to a stub outside the ring; ring tie at the far corner, wired to the supply track."""
import os, re, sys, random, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import magparse as mp
DEV = '01v8'
def parse_netlist(path):
    devs = []
    for ln in open(path):
        if not ln.startswith('X'): continue
        t = ln.split(); d = dict(name=t[0][1:], d=t[1], g=t[2], s=t[3], b=t[4], model=t[5])
        for kv in t[6:]:
            k, v = kv.split('='); d[k] = float(v)
        d['kind'] = 'n' if 'nfet' in d['model'] else 'p'; devs.append(d)
    return devs
def gen_cells(devs, build, magic, env):
    keys = sorted({(d['kind'], d['w'], d['l']) for d in devs})
    tcl = ['proc mk {tag fet args} {', '  cellname create top_$tag; load top_$tag; box 0 0 0 0', '  eval magic::gencell sky130::$fet inst_$tag $args', '  save top_$tag',
           '  set child [lindex [cellname list children top_$tag] 0]', '  if {$child ne ""} { load $child; save $child }', '  puts "PCELL $tag $child"', '}',
           f'mk warm sky130_fd_pr__nfet_{DEV} w 2.0 l 0.15 nf 1 guard 1']
    for i, (k, w, l) in enumerate(keys):
        tcl.append(f'mk k{i} sky130_fd_pr__{"nfet" if k == "n" else "pfet"}_{DEV} w {w} l {l} nf 1 guard 1 conn_gates 0')
    tcl.append('quit -noprompt'); open(f'{build}/gen.tcl', 'w').write('\n'.join(tcl) + '\n')
    r = subprocess.run(f'cd {build} && timeout 300 {magic} gen.tcl < /dev/null', shell=True, capture_output=True, text=True, env=env).stdout
    names = dict(re.findall(r'PCELL (k\d+) (\S+)', r)); assert len(names) == len(keys), r[-500:]
    return {k: names[f'k{i}'] for i, k in enumerate(keys)}
def pin_info(build, cell):
    d = mp.parse(f'{build}/{cell}.mag'); L = d['layers']
    dc = [k for k in L if k.endswith('diffc') and 'subdiff' not in k][0]
    xs = sorted((r[0] + r[2]) // 2 for r in L[dc]); ys = (min(r[1] for r in L[dc]), max(r[3] for r in L[dc]))
    ring = [k for k in L if 'subdiffcont' in k][0]; rr = mp.bbox({ring: L[ring]})
    pc = L['polycont']; gx = (pc[0][0] + pc[0][2]) // 2; gy = max((r[1] + r[3]) // 2 for r in pc)
    return dict(xs=xs, ys=ys, rr=rr, gx=gx, gy=gy, cp=L.get('checkpaint', [None])[0])
class Cfg: pass
def build(devs, B, magic, env, name, ports, gap=300, gap_p=560, trk=140, order=None, seed=1):
    cells = gen_cells(devs, B, magic, env); info = {k: pin_info(B, c) for k, c in cells.items()}
    inf = lambda d: info[(d['kind'], d['w'], d['l'])]
    hw = lambda d: max(abs(inf(d)['rr'][0]), abs(inf(d)['rr'][2]))
    # ---- placement order: annealing on the x-extent of nets ----
    rows = {'n': [d for d in devs if d['kind'] == 'n'], 'p': [d for d in devs if d['kind'] == 'p']}
    if order: rows = {k: [next(d for d in devs if d['name'] == n) for n in order[k]] for k in rows}
    power = ('vdda', 'gnd')
    def xpos(row):
        x = 0; pos = {}; g = gap if row and row[0]['kind'] == 'n' else gap_p
        for d in row: h = hw(d); pos[d['name']] = x + h; x += 2 * h + g
        return pos, x
    def terms(d, cx):
        i = inf(d); return [(d['d'], cx + i['xs'][0]), (d['s'], cx + i['xs'][1]), (d['g'], cx + i['gx'] + 229)]
    def cost(rn, rp):
        pn, wn = xpos(rn); pp, wp = xpos(rp); pos = {**pn, **pp}; ext = collections.defaultdict(lambda: [1e9, -1e9])
        for d in rn + rp:
            for net, x in terms(d, pos[d['name']]):
                if net in power: continue
                e = ext[net]; e[0] = min(e[0], x); e[1] = max(e[1], x)
        return sum(b - a for a, b in ext.values() if b > a) + 3 * abs(wn - wp)
    if not order:
        rnd = random.Random(seed); rn, rp = rows['n'][:], rows['p'][:]; c = cost(rn, rp); best = (c, rn[:], rp[:]); T = c * 0.05
        for it in range(40000):
            T *= 0.9997; row = rn if rnd.random() < 0.5 else rp; i, j = rnd.sample(range(len(row)), 2); row[i], row[j] = row[j], row[i]; c2 = cost(rn, rp)
            if c2 <= c or rnd.random() < pow(2.718281828, (c - c2) / max(T, 1e-9)): c = c2
            else: row[i], row[j] = row[j], row[i]
            if c < best[0]: best = (c, rn[:], rp[:])
        _, rn, rp = best
    else: rn, rp = rows['n'], rows['p']
    print('order N', [d['name'] for d in rn]); print('order P', [d['name'] for d in rp])
    pn, wn = xpos(rn); pp, wp = xpos(rp)
    ntop = max(inf(d)['rr'][3] for d in rn); pbot = max(-inf(d)['rr'][1] for d in rp)
    # ---- terminals per net ----
    R = []; LAB = []; uses = ''
    ctx = ['']
    TAGS = []
    def rect(l, x1, y1, x2, y2): R.append((l, int(min(x1, x2)), int(min(y1, y2)), int(max(x1, x2)), int(max(y1, y2)))); TAGS.append(ctx[0])      # corners may come in any order (far-side gate pad of the N row is drawn downwards)
    T = collections.defaultdict(list)       # net -> [(x, y_pad_end, side)]  side +1: from N row (below), -1: from P row (above)
    y0 = ntop + 250
    def stubs(d, cx, cy, side):
        i = inf(d); yl, yh = i['ys']; ctx[0] = d['name'] + ':strip'
        near = (yh - 60) if side > 0 else (yl + 60); far = (yl + 60) if side > 0 else (yh - 60)
        out = []
        for net, x, y in ((d['s'], cx + i['xs'][1], near), (d['d'], cx + i['xs'][0], far)):
            rect('metal1', x-26, cy+y-40, x+26, cy+y+40); rect('via1', x-26, cy+y-26, x+26, cy+y+26); rect('metal2', x-26, cy+y-40, x+26, cy+y+40)
            out.append((net, x, cy + y))
        ctx[0] = d['name'] + ':gate'
        # gate: pad is at gy on the channel side; metal1 jog to the right, stub outside the ring
        gy = i['gy'] * side; gx = cx + i['gx']; xj = gx + 229
        rect('metal1', gx-29, cy+gy-23, xj+30, cy+gy+23)
        fy = -gy; sg = 1 if fy > 0 else -1; rect('metal1', gx-29, cy+fy-23, gx+29, cy+fy+sg*(23+70))   # far-side gate pad (unused): enlarge it (metal1 minimum area)
        rect('via1', xj-26, cy+gy-26, xj+26, cy+gy+26); rect('metal2', xj-26, cy+gy-40, xj+26, cy+gy+40); rect('metal1', xj-26, cy+gy-40, xj+26, cy+gy+40)
        out.append((d['g'], xj, cy + gy))
        ctx[0] = d['name'] + ':ring'
        # ring tie at the far corner, left
        rr = i['rr']; tx = cx + rr[0] + 26; ty = cy + (rr[1] + 20 if side > 0 else rr[3] - 20)
        rect('locali', tx-70, ty-70, tx+70, ty+70); rect('viali', tx-29, ty-29, tx+29, ty+29)
        rect('metal1', tx-60, ty-60, tx+60, ty+60); rect('via1', tx-26, ty-26, tx+26, ty+26); rect('metal2', tx-60, ty-60, tx+60, ty+60)
        out.append((d['b'], tx, ty)); return out
    pcy = {}
    # y of the P row depends on the number of tracks: first collect x only (tracks need x), so place P row later; N stubs need y now
    nstubs = []
    for d in rn:
        cx = pn[d['name']]; nstubs.append((d, cx))
    for d, cx in nstubs:
        for net, x, y in stubs(d, cx, 0, +1): T[net].append((x, y, +1))
    # P-row stubs need the final row y: compute with a provisional y, then shift (store relative, rebuild after track count)
    ptmp = []
    for d in rp:
        cx = pp[d['name']]; i = inf(d); yl, yh = i['ys']
        xs = [cx + i['xs'][1], cx + i['xs'][0], cx + i['gx'] + 229, cx + i['rr'][0] + 26]
        nets = [d['s'], d['d'], d['g'], d['b']]
        for net, x in zip(nets, xs): T[net].append((x, None, -1))
    # ---- track assignment: left-edge packing; port nets and supply nets get their own track ----
    span = {n: (min(t[0] for t in v), max(t[0] for t in v)) for n, v in T.items()}
    nets = [n for n in T if len(T[n]) > 1 or n in ports]
    XM = 160
    own = [n for n in nets if n in ports or n in power]; rest = sorted([n for n in nets if n not in own], key=lambda n: span[n][0])
    # Order constraints: a vertical metal2 stub of the N row (net a, rising to its track) and one of the P row (net b, falling to its track) in the same column would overlap
    # unless track(a) < track(b) (N stubs end below P stubs).  "Same column" = closer than a pad width plus spacing.  Nets are placed level by level in topological order.
    COL = 79
    nst = [(n, x) for n, v in T.items() if n in nets for x, _, sd in v if sd > 0]; pst = [(n, x) for n, v in T.items() if n in nets for x, _, sd in v if sd < 0]
    pred = collections.defaultdict(set)
    for a_, xa in nst:
        for b_, xb in pst:
            if a_ != b_ and abs(xa - xb) < COL: pred[b_].add(a_)
    indeg = {n: len(pred[n]) for n in nets}; succ = collections.defaultdict(set)
    for n in nets:
        for p_ in pred[n]: succ[p_].add(n)
    ready = sorted([n for n in nets if indeg[n] == 0], key=lambda n: span[n][0]); topo = []
    while ready:
        n = ready.pop(0); topo.append(n)
        for m in sorted(succ[n]):
            indeg[m] -= 1
            if indeg[m] == 0: ready.append(m)
    assert len(topo) == len(nets), 'cyclic N/P stub constraints: ' + str([n for n in nets if n not in topo])
    trk_of = {}; tracks = []
    for n in topo:
        lo = max([trk_of[p_] + 1 for p_ in pred[n]] or [0]); t = lo
        while True:
            if t >= len(tracks): tracks.append([]); 
            tk = tracks[t]
            if n in own:
                if not tk: tk.append(n); break
            elif not any(m in own for m in tk) and all(span[n][0] > span[m][1] + XM or span[n][1] < span[m][0] - XM for m in tk): tk.append(n); break
            t += 1
        trk_of[n] = t
    ytr = {n: y0 + k * trk for k, tk in enumerate(tracks) for n in tk}
    ytop = y0 + len(tracks) * trk; ycp = ytop + 250 + pbot
    print('tracks', len(tracks), 'nets', len(nets), 'channel um', (ytop - y0) * 0.005, 'width um', max(wn, wp) * 0.005)
    # P row stubs now at final y
    T2 = collections.defaultdict(list)
    for net, v in T.items():
        for x, y, s in v:
            if s > 0: T2[net].append((x, y, s))
    for d in rp:
        cx = pp[d['name']]
        for net, x, y in stubs(d, cx, ycp, -1): T2[net].append((x, y, -1))
    # ---- vertical stubs and track junctions ----
    for net, v in T2.items():
        if net not in ytr: continue
        ctx[0] = 'net:' + net
        yt = ytr[net]
        for x, y, s in v:
            rect('metal2', x-14, min(y, yt), x+14, max(y, yt))
            rect('via2', x-28, yt-28, x+28, yt+28); rect('metal2', x-37, yt-37, x+37, yt+37); rect('metal3', x-36, yt-40, x+36, yt+40)
        xs = [x for x, _, _ in v]; a = min(xs); b = max(xs)
        if net in ports: a = min(a, -500)
        rect('metal3', a-36, yt-40, b+36, yt+40)
        if net in ports: LAB.append(('metal3', a + 60, yt, net, True))
    for d in rn:
        cx = pn[d['name']]; k = (d['kind'], d['w'], d['l']); c = info[k]['cp']
        uses += f"use {cells[k]}  {d['name']}\ntimestamp 0\ntransform 1 0 {cx} 0 1 0\nbox {c[0]} {c[1]} {c[2]} {c[3]}\n"
    for d in rp:
        cx = pp[d['name']]; k = (d['kind'], d['w'], d['l']); c = info[k]['cp']
        uses += f"use {cells[k]}  {d['name']}\ntimestamp 0\ntransform 1 0 {cx} 0 1 {ycp}\nbox {c[0]} {c[1]} {c[2]} {c[3]}\n"
    import json; json.dump([list(r) + [t] for r, t in zip(R, TAGS)], open(f'{B}/rects.json', 'w'))
    out = ['magic', 'tech sky130A', 'magscale 1 2', 'timestamp 0', '<< checkpaint >>', 'rect -2000 -2000 2000 2000']
    by = {}
    for l, a, b, c, d in R: by.setdefault(l, []).append((a, b, c, d))
    for l, rs in by.items(): out.append(f'<< {l} >>'); out += [f'rect {a} {b} {c} {d}' for a, b, c, d in rs]
    out.append('<< labels >>'); pn_ = 0
    for (l, x, y, t, isp) in LAB:
        out.append(f'flabel {l} {x} {y} {x} {y} 0 FreeSans 120 0 0 0 {t}')
        if isp: pn_ += 1; out.append(f'port {pn_} nsew')
    out.append('<< end >>'); txt = '\n'.join(out) + '\n'; head, rest_ = txt.split('<< checkpaint >>', 1)
    open(f'{B}/{name}.mag', 'w').write(head + uses + '<< checkpaint >>' + rest_)
    return dict(width=max(wn, wp) * 0.005, height=(ycp + ntop) * 0.005)
