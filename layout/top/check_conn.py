"""Connectivity check of top_routed.gds (opens and shorts), metal only (li1..met4 + cuts, no devices).
For every net in pins.csv the pin points must all lie on ONE extracted metal net (else OPEN), and two different nets must not share one (else SHORT).
Hierarchy is flattened. Pin point = label position and layer from pins.csv; tile pins use the LEF rectangle centre.
usage: python3 -I check_conn.py [gds]"""
import sys, csv, collections, os, re
import klayout.db as db
H = os.path.dirname(os.path.abspath(__file__)) + '/'
g = sys.argv[1] if len(sys.argv) > 1 else H + 'top_routed.gds'
ly = db.Layout(); ly.read(g); top = ly.top_cell(); top.flatten(True)
L = {'capm': (89, 44), 'li1': (67, 20), 'mcon': (67, 44), 'met1': (68, 20), 'via1': (68, 44), 'met2': (69, 20), 'via2': (69, 44), 'met3': (70, 20), 'via3': (70, 44), 'met4': (71, 20)}
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
R = {}
for n, k in L.items():
    i = ly.find_layer(*k); R[n] = l2n.make_layer(ly.layer(*k) if i is None else i, n) if i is not None else None
# via3 over a MIM top plate (capm) lands on the capm plate, not on the met3 bottom plate underneath
V3C = R['via3'] & R['capm']; V3M = R['via3'] - R['capm']
for a, c, b in (('li1', 'mcon', 'met1'), ('met1', 'via1', 'met2'), ('met2', 'via2', 'met3')):
    l2n.connect(R[a]); l2n.connect(R[c]); l2n.connect(R[b]); l2n.connect(R[a], R[c]); l2n.connect(R[c], R[b])
l2n.connect(R['met3']); l2n.connect(V3M); l2n.connect(R['met4']); l2n.connect(R['met3'], V3M); l2n.connect(V3M, R['met4'])
l2n.connect(R['capm']); l2n.connect(V3C); l2n.connect(R['met4'], V3C); l2n.connect(V3C, R['capm'])
l2n.extract_netlist()
lef = open(H + 'tile_template.lef').read(); TILE = {}
for m in re.finditer(r'PIN (\S+)(.*?)END \1', lef, re.S):
    r = re.findall(r'RECT ([-\d. ]+);', m.group(2))[0].split(); TILE[m.group(1)] = [round(float(v) * 1000) for v in r]
by = collections.defaultdict(list)
for r in csv.DictReader(open(H + 'pins.csv')):
    if r['inst'] == 'TOP' and r['pin'] in TILE:
        b = TILE[r['pin']]; x, y = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    else: x, y = round(float(r['x_um']) * 1000), round(float(r['y_um']) * 1000)
    by[r['net']].append((r['inst'] + '.' + r['pin'], r['layer'], x, y))
ids = {}; bad = 0; short = collections.defaultdict(set)
for n, pl in by.items():
    got = collections.defaultdict(list)
    for (nm, lay_, x, y) in pl:
        if R[lay_] is None: got[None].append(nm); continue
        net = None
        for dx, dy in ((0, 0), (0, 10), (0, -10), (10, 0), (-10, 0), (0, 30), (0, -30)):
            net = l2n.probe_net(R[lay_], db.Point(x + dx, y + dy))
            if net: break
        got[net.cluster_id if net else None].append(nm)
    ok = [k for k in got if k is not None]
    if len(ok) != 1 or None in got:
        bad += 1; print('OPEN', n, {str(k): v for k, v in got.items()})
    for k in ok: short[k].add(n)
for k, ns in short.items():
    if len(ns) > 1: bad += 1; print('SHORT', sorted(ns))
print('nets', len(by), 'problems', bad)
sys.exit(1 if bad else 0)
