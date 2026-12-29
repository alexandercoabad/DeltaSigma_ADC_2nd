"""Grid router for the 3.3 V tile top (met3/met4 over the blocks).  python3 -I route_top.py [nets...]   writes top_routed.gds, route_report.txt
Steps: (1) obstacle regions from top_placed.gds; (2) terminals = pin polygons under the label positions in pins.csv (+ tile pin rectangles from tile_template.lef);
(3) pin access: a via stack from the pin layer up to met3 (met4 pins: pad on met4) inside the pin polygon, plus a short jog to a grid node; (4) maze routing on met3/met4 (pitch 0.68, width 0.34);
(5) write the geometry.  No guarantee; the result is checked by the KLayout DRC and by check_conn.py."""
import os, sys, re, time, heapq, collections, csv
import numpy as np
sys.path.insert(0, D0 := __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from rt_common import *
t0 = time.time()
lay, top, R = load_regions()
DIE = (319240, 225760); P = 680; X0 = 500; Y0 = 500
NX = (DIE[0] - 2 * X0) // P + 1; NY = (DIE[1] - 2 * Y0) // P + 1
HW = 170   # half wire width
rows = load_pins()
# tile pins from the LEF
lef = open(D + 'tile_template.lef').read(); TILE = {}
for m in re.finditer(r'PIN (\S+)(.*?)END \1', lef, re.S):
    r = re.findall(r'RECT ([-\d. ]+);', m.group(2))[0].split(); TILE[m.group(1)] = db.Box(*[int(round(float(v) * 1000)) for v in r])
netid = {}
for r in rows: netid.setdefault(r['net'], len(netid) + 1)
# --- terminals
term = collections.OrderedDict(); miss = []
for r in rows:
    ly = r['layer']; n = r['net']; x = int(round(float(r['x_um']) * 1000)); y = int(round(float(r['y_um']) * 1000))
    if r['inst'] == 'TOP' and r['pin'] not in ('VAPWR', 'VDPWR', 'VGND'):
        poly = db.Polygon(TILE[r['pin']]); key = (n, ly, poly.bbox().to_s()); term.setdefault(key, [n, ly, poly, r['inst'], r['pin']]); continue
    reg = R[ly].interacting(db.Region(db.Box(x - 5, y - 5, x + 5, y + 5)))
    if reg.is_empty(): miss.append((n, r['inst'], r['pin'])); continue
    for p in reg.each(): term.setdefault((n, ly, p.bbox().to_s()), [n, ly, p, r['inst'], r['pin']])
for pin in ('VAPWR', 'VDPWR', 'VGND'):   # the three stripes, as one terminal each (all pins of the net on the stripes' boxes)
    pass
print('terminals', len(term), 'missing', miss, 'grid', NX, NY)
# --- grid obstacles
def raster(region, nlay_arr, val, bloat):
    """mark nodes whose centre lies within the region bloated by `bloat` (square)"""
    for p in region.sized(bloat, bloat, 2).each_merged() if False else region.sized(bloat, bloat, 2).merged().each():
        pass
OWN = [np.zeros((NX, NY), np.int16) for _ in range(2)]   # 0 free, k net id, -1 static obstacle
LOCK = [np.zeros((NX, NY), np.int16) for _ in range(2)]  # access nodes: reserved for their net whatever the later bloat says
def mark_box(arr, b, val, strict=False):
    i0 = max(0, -(-(b.left - X0) // P)); i1 = min(NX - 1, (b.right - X0) // P)
    j0 = max(0, -(-(b.bottom - Y0) // P)); j1 = min(NY - 1, (b.top - Y0) // P)
    if i0 > i1 or j0 > j1: return
    s = arr[i0:i1 + 1, j0:j1 + 1]
    if val == -1: s[:] = -1
    else:
        m = (s == 0); s[m] = val; m2 = (s != 0) & (s != val) & (s != -1); s[m2] = -1   # contested -> blocked
BL = {'met3': 400 + HW, 'met4': 400 + HW}
term_polys = {'met3': [], 'met4': []}
termreg = {'met3': db.Region(), 'met4': db.Region()}
for key, (n, ly, poly, inst, pin) in term.items():
    if ly in termreg: termreg[ly].insert(poly)
for li, ly in enumerate(('met3', 'met4')):
    base = (R[ly] - termreg[ly]) + R['via3'].sized(100, 100, 2)
    for p in base.sized(BL[ly], BL[ly], 2).merged().each():
        for q in [p] if p.is_box() else [pp.bbox() for pp in db.Region(p).decompose_trapezoids_to_region().each()]:
            mark_box(OWN[li], q.bbox() if hasattr(q, 'bbox') else q, -1)
    if ly == 'met3':   # capm.2b_a: met3 stays 1.2 um from the met3 bottom plate of every MIM cap (and m3.3cd 0.4 um from wide met3)
        plates = R['met3'].interacting(R['capm']).sized(0, 0, 2)
        for p in plates.sized(1200 + HW + 20, 1200 + HW + 20, 2).merged().each():
            for q in [p] if p.is_box() else [pp.bbox() for pp in db.Region(p).decompose_trapezoids_to_region().each()]:
                mark_box(OWN[li], q.bbox() if hasattr(q, 'bbox') else q, -1)
    # keep-out frame
    mark_box(OWN[li], db.Box(-10**6, -10**6, 250, 10**7), -1); mark_box(OWN[li], db.Box(DIE[0] - 250, -10**6, 10**7, 10**7), -1)
    mark_box(OWN[li], db.Box(-10**6, -10**6, 10**7, 250), -1) if False else None
    mark_box(OWN[li], db.Box(-10**6, DIE[1] - 250, 10**7, 10**7), -1)
    # terminal polygons of nets: reserve for the owner
    for key, (n, ly2, poly, inst, pin) in term.items():
        if ly2 == ly:
            reg = db.Region(poly).sized(BL[ly], BL[ly], 2)
            for q in reg.decompose_trapezoids_to_region().each(): mark_box(OWN[li], q.bbox(), netid[n])
print('obstacles done', round(time.time() - t0, 1), 's; free nodes met3/met4', int((OWN[0] == 0).sum()), int((OWN[1] == 0).sum()))

# ---------------- pin access
LI = {'met3': 0, 'met4': 1}
ORDER = ['li1', 'met1', 'met2', 'met3', 'met4']
used = {l: collections.defaultdict(list) for l in ORDER + ['mcon', 'via1', 'via2', 'via3']}      # bucket -> [(box, netid)]
BK = 5000
def used_add(l, b, n):
    for i in range(b.left // BK, b.right // BK + 1):
        for j in range(b.bottom // BK, b.top // BK + 1): used[l][(i, j)].append((b, n))
def used_conf(l, b, n, space):
    q = b.enlarged(space, space)
    for i in range(q.left // BK, q.right // BK + 1):
        for j in range(q.bottom // BK, q.top // BK + 1):
            for (bb, nn) in used[l].get((i, j), ()):
                if nn != n and bb.overlaps(q): return True
    return False
shape_idx = {l: lay.find_layer(*GDS[l]) for l in GDS}
def static_conf(l, b, own, space):
    """any block shape (other than the own terminal polygon region `own`) within `space` of box b"""
    q = b.enlarged(space, space)
    loc = db.Region(top.begin_shapes_rec_overlapping(shape_idx[l], q)).merged()
    if loc.is_empty(): return False
    if own is not None: loc = loc - own
    return not loc.interacting(db.Region(q)).is_empty() and any(True for _ in loc.interacting(db.Region(q)).each())
# Pad rule (KLayout sky130A_mr deck): an error is flagged where TWO ADJACENT edges of a pad both enclose the cut by less than 0.085 um (via.5a, m2.5, via2.5; mcon: 0.06 for m1.5).
# So the two short sides must be opposite: the pad is a rectangle, long (enclosure >= 0.09 on both sides) in one direction and short (>= the single-edge rule) in the other.
PADOFF = {'li1': (125, 125), 'met1': (175, 145), 'met2': (190, 150), 'met3': (190, 165), 'met4': (190, 165)}   # (half extent in the long direction, half extent in the short direction)
PADSYM = {'li1': 250, 'met1': 350, 'met2': 380, 'met3': 380, 'met4': 380}
def padbox(l, x, y, o):
    """o = 0: long in x, 1: long in y, 4 (or anything else): symmetric, long both ways"""
    if o == 0: a, b = PADOFF[l]; return db.Box(x - a, y - b, x + a, y + b)
    if o == 1: a, b = PADOFF[l]; return db.Box(x - b, y - a, x + b, y + a)
    h = PADSYM[l] // 2; return db.Box(x - h, y - h, x + h, y + h)
def cutbox(c, x, y): return db.Box(x - c // 2, y - c // 2, x + c // 2, y + c // 2)
def stack_ok(n, ly, poly, own, x, y, target):
    """geometry list [(layer, box)] of a via stack at (x, y) from ly to target, or None; tries 4 oriented pads, then symmetric pads"""
    i0 = ORDER.index(ly); i1 = ORDER.index(target); pr = db.Region(poly)
    for o in (0, 1, 4):
        geo = []; ok = True
        for k in range(i0, i1 + 1):
            l = ORDER[k]; pb = padbox(l, x, y, o)
            if k == i0:
                if (db.Region(pb) & pr).area() < min(pb.width(), pb.height()) * 90: ok = False; break
                if used_conf(l, pb, n, SPACE[l]) or static_conf(l, pb, own, SPACE[l]): ok = False; break
            else:
                if static_conf(l, pb, None, SPACE[l]) or used_conf(l, pb, n, SPACE[l]): ok = False; break
            geo.append((l, pb))
            if k < i1:
                cn, cs, csp = CUT[(l, ORDER[k + 1])]; cb = cutbox(cs, x, y)
                if static_conf(cn, cb, None, csp) or used_conf(cn, cb, n, csp): ok = False; break
                geo.append((cn, cb))
        if ok: return geo
    return None
def cand_points(poly, target):
    """candidate stack centres: grid nodes inside the eroded polygon first (no jog), then a lattice over and just around the polygon, nearest to a free node first"""
    er = db.Region(poly).sized(-85, -85, 2)
    pts = []; lat = []
    for q in er.decompose_trapezoids_to_region().each():
        bb = q.bbox()
        for ix in range(max(0, -(-(bb.left - X0) // P)), min(NX - 1, (bb.right - X0) // P) + 1):
            for iy in range(max(0, -(-(bb.bottom - Y0) // P)), min(NY - 1, (bb.top - Y0) // P) + 1): pts.append((X0 + ix * P, Y0 + iy * P))
    for q in db.Region(poly).decompose_trapezoids_to_region().each():
        bb = q.bbox().enlarged(200, 200)
        for x in range(bb.left, bb.right + 1, 85):
            for y in range(bb.bottom, bb.top + 1, 85): lat.append((x, y))
    def dist(p):
        ix, iy = round((p[0] - X0) / P), round((p[1] - Y0) / P); return abs(p[0] - (X0 + ix * P)) + abs(p[1] - (Y0 + iy * P))
    pr = db.Region(poly)
    lat = [p for p in set(lat) if (db.Region(padbox('li1', p[0], p[1], 4)) & pr).area() >= 250 * 90 or (db.Region(padbox('met1', p[0], p[1], 4)) & pr).area() >= 290 * 90]
    lat = sorted(lat, key=dist)[:400]
    return pts[:200], lat
def jog_ok(n, tl, own, pt, node):
    """met3/met4 jog from pt to node (L-shape); returns list of boxes or None"""
    (x, y), (nx_, ny_) = pt, node; boxes = []
    if x != nx_: boxes.append(db.Box(min(x, nx_) - HW, y - HW, max(x, nx_) + HW, y + HW))
    if y != ny_: boxes.append(db.Box(nx_ - HW, min(y, ny_) - HW, nx_ + HW, max(y, ny_) + HW))
    for b in boxes:
        if static_conf(tl, b, own, SPACE[tl]) or used_conf(tl, b, n, SPACE[tl]): return None
    return boxes
import json
BAN = []
if os.path.exists(D + 'ban.json'): BAN = json.load(open(D + 'ban.json'))
IGN = [False]
def banned(p): return (not IGN[0]) and any(abs(p[0] - q[0]) < 150 and abs(p[1] - q[1]) < 150 for q in BAN)
access = {}     # terminal key -> list of dict(node=(li,ix,iy), geo=[(layer, box)])
fails = []
def owner_ok(li, ix, iy, nid): return 0 <= ix < NX and 0 <= iy < NY and OWN[li][ix, iy] in (0, nid)
def reserve(geo, n, nid):
    for l, b in geo:
        used_add(l, b, nid)
        if l in LI: mark_box(OWN[LI[l]], b.enlarged(300 + HW - 1, 300 + HW - 1) if False else db.Box(b.left - 520, b.bottom - 520, b.right + 520, b.top + 520), nid)
def allocate(key, want):
    n, ly, poly, inst, pin = term[key]; nid = netid[n]
    own = db.Region(poly) if True else None
    tl = ly if ly in ('met3', 'met4') else 'met3'; li = LI[tl]
    pts, lat = cand_points(poly, tl)
    got = []
    # (a) met3/met4 terminals: nodes whose pad lies inside the polygon need no geometry
    if ly in LI:
        inside = [p for p in pts if (db.Region(padbox(ly, p[0], p[1], 4)) - own).is_empty()]
        step = max(1, len(inside) // want)
        for p in inside[::step][:want]:
            ix, iy = (p[0] - X0) // P, (p[1] - Y0) // P
            if owner_ok(li, ix, iy, nid): LOCK[li][ix, iy] = nid; got.append(dict(node=(li, ix, iy), geo=[]))
        if got: return got
    for p in pts + lat:
        if len(got) >= want: break
        if banned(p): continue
        geo = stack_ok(n, ly, poly, own, p[0], p[1], tl) if ly not in LI else ([(tl, padbox(tl, p[0], p[1], 4))] if (db.Region(padbox(tl, p[0], p[1], 4)) & own).area() > 0 else None)
        if geo is None: continue
        # nearest free nodes
        ix0, iy0 = round((p[0] - X0) / P), round((p[1] - Y0) / P); done = False
        for dx, dy in sorted([(a, b) for a in range(-3, 4) for b in range(-3, 4)], key=lambda d: abs(d[0]) + abs(d[1])):
            ix, iy = ix0 + dx, iy0 + dy
            if not owner_ok(li, ix, iy, nid): continue
            node = (X0 + ix * P, Y0 + iy * P); jb = jog_ok(n, tl, own, p, node)
            if jb is None: continue
            g2 = geo + [(tl, b) for b in jb]
            # the stack and jog must not collide with what the same net already holds? (same net: fine)
            reserve(g2, n, nid); LOCK[li][ix, iy] = nid; got.append(dict(node=(li, ix, iy), geo=g2, p=p, net=n, inst=inst, pin=pin)); done = True; break
    return got
order = sorted(term, key=lambda k: (term[k][2].area() > 5e6, term[k][2].area()))
want_n = lambda k: 1 if term[k][2].area() < 8e6 else 4
t1 = time.time()
for k in order:
    a = allocate(k, want_n(k))
    if not a and BAN: IGN[0] = True; a = allocate(k, want_n(k)); IGN[0] = False     # every candidate banned: take the best of the banned ones
    access[k] = a
    if not a: fails.append(k)
print('access done', round(time.time() - t1, 1), 's; terminals without access:', len(fails))
cnt = collections.Counter(term[k][1] for k in fails); print(dict(cnt))
for k in fails[:40]: print('  FAIL', term[k][0], term[k][3], term[k][4], term[k][1], term[k][2].bbox().to_s())

# ---------------- maze routing
bynet = collections.OrderedDict()
for k, (n, ly, poly, inst, pin) in term.items(): bynet.setdefault(n, []).append(k)
def hpwl(n):
    xs = []; ys = []
    for k in bynet[n]:
        bb = term[k][2].bbox(); xs += [bb.left, bb.right]; ys += [bb.bottom, bb.top]
    return (max(xs) - min(xs)) + (max(ys) - min(ys))
POWER = ('gnd', 'vdda', 'vddl')
nets_order = sorted(bynet, key=lambda n: (n in POWER, hpwl(n)))
only = [a for a in sys.argv[1:]]
if only: nets_order = [n for n in nets_order if n in only]
CV, CW = 6.0, 2.5
def astar(nid, sources, targets, box):
    ix0, iy0, ix1, iy1 = box
    tset = set(targets); tx = [t[1] for t in targets]; ty = [t[2] for t in targets]
    cx, cy = sum(tx) // len(tx), sum(ty) // len(ty)
    def h(ix, iy): return min(abs(ix - t[1]) + abs(iy - t[2]) for t in (targets if len(targets) < 8 else [(0, cx, cy)]))
    dist = {}; prev = {}; pq = []
    for s_ in sources:
        dist[s_] = 0.0; heapq.heappush(pq, (h(s_[1], s_[2]), 0.0, s_))
    while pq:
        f, g, u = heapq.heappop(pq)
        if g > dist.get(u, 1e18): continue
        if u in tset: 
            path = [u]
            while path[-1] in prev: path.append(prev[path[-1]])
            return path[::-1]
        l, ix, iy = u
        for (nl, nxx, nyy, c) in ((l, ix + 1, iy, 1 if l == 1 else CW), (l, ix - 1, iy, 1 if l == 1 else CW), (l, ix, iy + 1, 1 if l == 0 else CW), (l, ix, iy - 1, 1 if l == 0 else CW), (1 - l, ix, iy, CV)):
            if nxx < ix0 or nxx > ix1 or nyy < iy0 or nyy > iy1: continue
            o = OWN[nl][nxx, nyy]
            if o != 0 and o != nid and LOCK[nl][nxx, nyy] != nid: continue
            v = (nl, nxx, nyy); ng = g + c
            if ng < dist.get(v, 1e18):
                dist[v] = ng; prev[v] = u; heapq.heappush(pq, (ng + h(nxx, nyy), ng, v))
    return None
STK = []
routes = {}; geo_out = collections.defaultdict(list); failed = []
t2 = time.time()
for n in nets_order:
    nid = netid[n]; keys = bynet[n]
    if len(keys) < 2: continue
    # start with the terminal of the most distant... take the first
    done = {keys[0]}; tree = set(a['node'] for a in access[keys[0]]); used_geo = list(g for a in access[keys[0]] for g in a['geo']); paths = []
    for a in access[keys[0]]: OWN[a['node'][0]][a['node'][1], a['node'][2]] = nid
    todo = [k for k in keys if k not in done]; okn = True
    while todo:
        # nearest terminal to the tree (by node distance)
        def td(k): return min(abs(a['node'][1] - t[1]) + abs(a['node'][2] - t[2]) for a in access[k] for t in tree)
        k = min(todo, key=td); targets = [a['node'] for a in access[k]]
        path = None
        for margin in (60, 200, 10**4):
            xs = [t[1] for t in tree] + [t[1] for t in targets]; ys = [t[2] for t in tree] + [t[2] for t in targets]
            box = (max(0, min(xs) - margin), max(0, min(ys) - margin), min(NX - 1, max(xs) + margin), min(NY - 1, max(ys) + margin))
            path = astar(nid, list(tree), targets, box)
            if path: break
        if not path: okn = False; failed.append((n, term[k][3], term[k][4])); todo.remove(k); continue
        for (l, ix, iy) in path: OWN[l][ix, iy] = nid; tree.add((l, ix, iy))
        paths.append(path)
        for a in access[k]:
            used_geo += a['geo']; tree.add(a['node']); OWN[a['node'][0]][a['node'][1], a['node'][2]] = nid
        todo.remove(k)
    pn = set(v for p in paths for v in p)          # emit only the pin-access stacks whose grid node is on a routed path (unused extra access points left isolated met3 pads: m3.6)
    STK.extend([dict(net=a['net'], inst=a['inst'], pin=a['pin'], p=a['p'], box=[min(b.left for _, b in a['geo']), min(b.bottom for _, b in a['geo']), max(b.right for _, b in a['geo']), max(b.top for _, b in a['geo'])]) for k in keys for a in access[k] if a['node'] in pn and a.get('geo') and 'p' in a])
    routes[n] = paths; geo_out[n] = [g for k in keys for a in access[k] if a['node'] in pn for g in a['geo']]
    print(f'{n:8s} terminals {len(keys):3d} paths {len(paths):3d} ok={okn} t={time.time()-t2:.0f}s', flush=True)
print('failed connections:', failed)
# ---------------- geometry
LYIDX = {l: lay.layer(*GDS[l]) for l in GDS}
def nxy(ix, iy): return X0 + ix * P, Y0 + iy * P
nwires = 0
for n, paths in routes.items():
    for path in paths:
        for (u, v) in zip(path, path[1:]):
            (l, ix, iy), (l2, jx, jy) = u, v
            x, y = nxy(ix, iy); x2, y2 = nxy(jx, jy)
            if l == l2:
                top.shapes(LYIDX['met3' if l == 0 else 'met4']).insert(db.Box(min(x, x2) - HW, min(y, y2) - HW, max(x, x2) + HW, max(y, y2) + HW)); nwires += 1
            else:
                top.shapes(LYIDX['met3']).insert(padbox('met3', x, y, 4)); top.shapes(LYIDX['met4']).insert(padbox('met4', x, y, 4))
                top.shapes(LYIDX['via3']).insert(cutbox(200, x, y))
        if len(path) == 1:
            x, y = nxy(path[0][1], path[0][2]); top.shapes(LYIDX['met3' if path[0][0] == 0 else 'met4']).insert(cutbox(340, x, y))
for n, geo in geo_out.items():
    for l, b in geo: top.shapes(LYIDX[l]).insert(b)
# tile pins (LEF rectangles) as met4 shapes
for pn, b in TILE.items():
    if pn not in ('VAPWR', 'VDPWR', 'VGND'): top.shapes(LYIDX['met4']).insert(b)

# ---- minimum-area fix (m3.6 0.24 um2): grow any small merged met3/met4 polygon that holds router geometry
def area_fix(lname, amin=250000 * 1000 // 1000):
    li = LYIDX[lname]; full = db.Region(top.begin_shapes_rec(li)).merged(); fixed = 0; unfixed = []
    for poly in full.each():
        if poly.area() >= 245000: continue
        others = full - db.Region(poly); b = poly.bbox(); done = False
        w, h = b.width(), b.height()
        for horiz in (True, False):
            need = 252000 // (h if horiz else w) + 1 - (w if horiz else h)          # extra length needed
            if need <= 0: continue
            for side in (1, -1, 0):
                e1, e2 = (need if side >= 0 else 0), (need if side <= 0 else 0)
                if side == 0: e1 = e2 = need // 2 + 1
                e1, e2 = -(-e1 // 5) * 5, -(-e2 // 5) * 5
                nb = db.Box(b.left - (e2 if horiz else 0), b.bottom - (e2 if not horiz else 0), b.right + (e1 if horiz else 0), b.top + (e1 if not horiz else 0))
                if not others.interacting(db.Region(nb.enlarged(SPACE[lname], SPACE[lname]))).is_empty(): continue
                if nb.left < 600 or nb.right > DIE[0] - 600 or nb.bottom < 600 or nb.top > DIE[1] - 600: continue
                top.shapes(li).insert(nb); done = True; fixed += 1; break
            if done: break
        if not done: unfixed.append(b.to_s())
    print('area fix', lname, 'fixed', fixed, 'unfixed', len(unfixed), unfixed[:5])
area_fix('met3'); area_fix('met4')

# ---- notch fill: spacing violations INSIDE one merged polygon (a wire running beside a pin of its own net) are closed by filling the gap; shapes of other nets are never touched by this
def notch_fill(lname, space):
    li = LYIDX[lname]; n = 0
    for _ in range(2):
        full = db.Region(top.begin_shapes_rec(li)).merged(); added = 0
        for ep in full.notch_check(space, True).each():
            b = ep.bbox()
            if (db.Region(b) - full).is_empty(): continue
            top.shapes(li).insert(b); added += 1
        n += added
        if not added: break
    print('notch fill', lname, n)
for _l in ('li1', 'met1', 'met2', 'met3', 'met4'): notch_fill(_l, SPACE[_l])
json.dump(STK, open(D + 'stacks.json', 'w'))
lay.write(D + 'top_routed.gds')
rep = [f'nets routed {len(routes)}, wire boxes {nwires}, failed connections {len(failed)}', str(failed)]
open(D + 'route_report.txt', 'w').write('\n'.join(rep) + '\n'); print('written', round(time.time() - t0), 's')
