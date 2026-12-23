"""Layout of the standard-cell clock generator (86 sky130_fd_sc_hd cells, netlist clkgen_sc_ref.spice).
Two abutting cell rows (A below, B above) with a wiring channel between them, same wiring scheme as ../comp18 and ../clkgen18 (lay18.py):
  pin = mcon + metal1 pad + via1 + metal2 pad,  vertical metal2 stub to the net's metal3 track in the channel (via2),  tracks packed left-edge.
The ring (cross-coupled NOR core + early/late delay chains) is folded over both rows, the 48-cell comparator-clock delay chain forms the right part.
Run from this directory:  klayout -zz -r lay_sc.py     (writes clkgen_sc.gds, clkgen_sc_rects.json).  Units: nm.
"""
import pya, os, re, json, collections
HERE = os.environ.get('SCDIR', os.getcwd()); CD = os.path.join(HERE, 'route', 'cells')
GDS_OUT = os.path.join(HERE, 'clkgen_sc.gds')
TOP = 'clkgen_sc'
LY = {'li1': (67, 20), 'mcon': (67, 44), 'm1': (68, 20), 'v1': (68, 44), 'm2': (69, 20), 'v2': (69, 44), 'm3': (70, 20), 'm3lbl': (70, 5), 'm3pin': (70, 16)}
CELLH = 2720
# ---- geometry constants (nm) ----
PADH = 145            # half size of the metal1/metal2 pin pad
PADHY = 160           # metal1/metal2 pad 290 x 320: via1 enclosure 0.085 in the vertical direction (via.5a, met2.5)
MCON = 85; VIA1 = 75; STUB = 70
VIA2 = 100; M2T = 150; M2TY = 185; M3T = 170; TRKH = 170
TRK = 680             # track pitch (metal3: 0.30 wide, 0.38 gap)
XM = 600              # clearance between nets that share a track
COL = 370             # same-column test for metal2 stubs of opposite rows
TAPD = 14000          # maximum distance between tap cells
PORTX = -2480         # ports are metal3 stubs ending here, label at PORTX + 280
M3MIN = 262000        # metal3 minimum area 0.24 um2 plus margin

# ---------------------------------------------------------------- netlist
ref = open(os.path.join(HERE, 'clkgen_sc_ref.spice')).read(); lib = open(os.path.join(HERE, 'sclib.spice')).read()
pins_of = {m.group(1): m.group(2).split() for m in re.finditer(r'^\.subckt (sky130_fd_sc_hd__\S+) (.*)$', lib, re.M | re.I)}
PORTS = re.search(r'^\.subckt clkgen_sc (.*)$', ref, re.M).group(1).split()
POWER = ('VGND', 'VNB', 'VPB', 'VPWR')
inst = {}
for l in ref.splitlines():
    if l.startswith('X'):
        t = l.split(); cell = t[-1]; nets = t[1:-1]; pn = pins_of[cell]; assert len(pn) == len(nets), l
        inst[t[0][1:]] = (cell, dict(zip(pn, nets)))
assert len(inst) == 86

ringA = ['ge3', 'ge2', 'ge1'] + [f'gde{i}' for i in range(7, -1, -1)] + ['ga3', 'ga2', 'ga1', 'gn1', 'gck']
branchA = [f'gdc{i}' for i in range(0, 24)]
ringB = [f'gdg1{i}' for i in range(8)] + ['gn2', 'gb1', 'gb2', 'gb3'] + [f'gdg2{i}' for i in range(8)]
branchB = ['gcb', 'gcn'] + [f'gdc{i}' for i in range(47, 23, -1)]
ROWS = {'A': ringA + branchA, 'B': ringB + branchB}
assert sorted(ROWS['A'] + ROWS['B']) == sorted(inst), set(inst) ^ set(ROWS['A'] + ROWS['B'])

# ---------------------------------------------------------------- library cells
ly = pya.Layout(); ly.dbu = 0.001
width = {}
def load(cell):
    if cell in width: return
    ly.read(os.path.join(CD, cell + '.gds'))
    width[cell] = int(round(float(open(os.path.join(CD, cell + '.size')).read()) * 1000))
TAP = 'sky130_fd_sc_hd__tapvpwrvgnd_1'
for c in {c for c, _ in inst.values()} | {TAP}: load(c)
def pin_points(cell):
    """one legal mcon/pad centre per signal pin: the mcon lies inside the pin's li1 polygon, the pads (metal1/2) keep 0.07 um from the cell edge
    (0.14 to the neighbour), 0.14 um from the power rails, and 0.15 um from the pads of the other pins of the cell"""
    c = ly.cell(cell); W = width[cell]
    li = ly.layer(*LY['li1']); lab = ly.layer(67, 5)
    reg = pya.Region(c.begin_shapes_rec(li)).merged()
    labels = [(s.text.string, s.text.x, s.text.y) for s in c.shapes(lab).each() if s.is_text() and s.text.string not in POWER]
    out = {}; pads = []
    for name in sorted({n for n, _, _ in labels}):
        lbs = [(x, y) for n, x, y in labels if n == name]
        lx, ly_ = lbs[0]
        poly = reg.interacting(pya.Region(pya.Box(lx - 1, ly_ - 1, lx + 1, ly_ + 1)))
        er = poly.sized(-MCON) & pya.Region(pya.Box(PADH + 70, 240 + 140 + PADHY, W - PADH - 70, 2480 - 140 - PADHY))
        polys = list(er.each()); best = None
        for lx, ly_ in lbs:
            for dx in range(-1000, 1001, 5):
                for dy in range(-700, 701, 5):
                    px, py = lx + dx, ly_ + dy
                    d = dx * dx + dy * dy
                    if best is not None and d >= best[0]: continue
                    if not any(p.inside(pya.Point(px, py)) for p in polys): continue
                    box = pya.Box(px - PADH, py - PADHY, px + PADH, py + PADHY)
                    if any(pya.Box(box.left - 150, box.bottom - 150, box.right + 150, box.top + 150).overlaps(b) for b in pads): continue
                    best = (d, px, py)
        assert best, (cell, name)
        out[name] = (best[1], best[2]); pads.append(pya.Box(best[1] - PADH, best[2] - PADHY, best[1] + PADH, best[2] + PADHY))
    return out
PINS = {c: pin_points(c) for c in {c for c, _ in inst.values()}}
print('pin points', {c.split('__')[1]: v for c, v in PINS.items()})

# ---------------------------------------------------------------- placement
place = {}       # name -> (cell, x, row)
taps = []        # (row, x)
rowx = {}
for r, names in ROWS.items():
    x = 0; last = None
    for n in names:
        w = width[inst[n][0]]
        if last is None or x + w - last > TAPD:
            taps.append((r, x)); last = x; x += width[TAP]
        place[n] = (inst[n][0], x, r); x += w
    taps.append((r, x)); x += width[TAP]
    rowx[r] = x
print('row widths um', {r: v / 1000 for r, v in rowx.items()}, 'taps', len(taps))

# ---------------------------------------------------------------- terminals
T = collections.defaultdict(list)      # net -> [(x, y_rel_to_row, row)]
for n, (cell, x, r) in place.items():
    for p, net in inst[n][1].items():
        if p in POWER: continue
        px, py = PINS[cell][p]; T[net].append((x + px, py, r))
tapA = [x + width[TAP] // 2 for r, x in taps if r == 'A']; dropped = []
cnt = {'A': 0, 'B': 0}
for r, x in taps:
    xc = x + width[TAP] // 2
    k = cnt[r]; cnt[r] += 1       # alternate: even taps strap the VGND rail (bottom), odd taps the VPWR rail (top); a stub passes over the other rail's via, so a tap carries only one
    if r == 'B' and any(abs(xc - xa) < COL for xa in tapA): dropped.append(xc); continue     # a tap of each row would need opposite track orders: the row-B stub is left out
    if k % 2 == 0: T['gnd'].append((xc, 0, r))
    else: T['vdda'].append((xc, CELLH, r))
print('row-B tap stubs dropped', len(dropped))
side = {'A': +1, 'B': -1}
nets = [n for n in T if len(T[n]) > 1 or n in PORTS]
own = [n for n in nets if n in PORTS]
span = {}
for n in nets:
    xs = [x for x, _, _ in T[n]]; a = min(xs) - M3T; b = max(xs) + M3T
    if (b - a) * 2 * TRKH < M3MIN: m = -(-((M3MIN // (2 * TRKH) - (b - a) + 1) // 2 + 5) // 5) * 5; a -= m; b += m
    if n in PORTS: a = PORTX
    span[n] = (a, b)
# ---- column constraints between row-A stubs (rising) and row-B stubs (falling)
nst = [(n, x) for n in nets for x, _, r in T[n] if r == 'A']; pst = [(n, x) for n in nets for x, _, r in T[n] if r == 'B']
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
assert len(topo) == len(nets), 'cyclic stub constraints: ' + str([n for n in nets if n not in topo])
trk_of = {}; tracks = []
for n in topo:
    t = max([trk_of[p_] + 1 for p_ in pred[n]] or [0])
    while True:
        if t >= len(tracks): tracks.append([])
        tk = tracks[t]
        if n in own:
            if not tk: tk.append(n); break
        elif not any(m in own for m in tk) and all(span[n][0] > span[m][1] + XM or span[n][1] < span[m][0] - XM for m in tk): tk.append(n); break
        t += 1
    trk_of[n] = t
Y0 = CELLH + 240 + 400
ytr = {n: Y0 + k * TRK for k, tk in enumerate(tracks) for n in tk}
ytop = Y0 + (len(tracks) - 1) * TRK
YB = ytop + 600 + 240
print('tracks', len(tracks), 'nets', len(nets), 'channel um', (YB - CELLH) / 1000)
rowy = {'A': 0, 'B': YB}

# ---------------------------------------------------------------- shapes
R = collections.defaultdict(list); LAB = []
def rect(l, x1, y1, x2, y2): R[l].append(pya.Box(int(min(x1, x2)), int(min(y1, y2)), int(max(x1, x2)), int(max(y1, y2))))
for net in nets:
    yt = ytr[net]
    for x, yrel, r in T[net]:
        y = rowy[r] + yrel
        power = net in ('gnd', 'vdda')
        if power:      # rail tap: via1 on the metal1 rail, metal2 pad
            rect('v1', x - VIA1, y - VIA1, x + VIA1, y + VIA1); rect('m2', x - PADH, y - PADHY, x + PADH, y + PADHY)
        else:
            rect('mcon', x - MCON, y - MCON, x + MCON, y + MCON); rect('m1', x - PADH, y - PADHY, x + PADH, y + PADHY)
            rect('v1', x - VIA1, y - VIA1, x + VIA1, y + VIA1); rect('m2', x - PADH, y - PADHY, x + PADH, y + PADHY)
        rect('m2', x - STUB, min(y, yt), x + STUB, max(y, yt))
        rect('v2', x - VIA2, yt - VIA2, x + VIA2, yt + VIA2); rect('m2', x - M2T, yt - M2TY, x + M2T, yt + M2TY); rect('m3', x - M3T, yt - M3T, x + M3T, yt + M3T)
    a, b = span[net]; rect('m3', a, yt - TRKH, b, yt + TRKH)
    if net in PORTS: LAB.append((net, PORTX + 280, yt))

# ---------------------------------------------------------------- write GDS
top = ly.create_cell(TOP)
for n, (cell, x, r) in place.items():
    top.insert(pya.CellInstArray(ly.cell(cell).cell_index(), pya.Trans(x, rowy[r])))
for r, x in taps: top.insert(pya.CellInstArray(ly.cell(TAP).cell_index(), pya.Trans(x, rowy[r])))
for l, bs in R.items():
    li = ly.layer(*LY[l])
    for b in bs: top.shapes(li).insert(b)
for net, x, y in LAB:
    top.shapes(ly.layer(*LY['m3lbl'])).insert(pya.Text(net, x, y)); top.shapes(ly.layer(*LY['m3pin'])).insert(pya.Box(x - 60, y - 60, x + 60, y + 60))
# the placement boundary (prBoundary 235/4) of the macro
W = max(rowx.values()); H = YB + CELLH
top.shapes(ly.layer(235, 4)).insert(pya.Box(0, 0, W, H))
ly.write(GDS_OUT)
bb = top.bbox()
print('bbox um', bb.left / 1000, bb.bottom / 1000, bb.right / 1000, bb.top / 1000, ' size', (bb.width()) / 1000, 'x', (bb.height()) / 1000)
json.dump({'tracks': {n: ytr[n] for n in ytr}, 'rowy': rowy, 'W': W}, open(os.path.join(HERE, 'clkgen_sc_rects.json'), 'w'))
