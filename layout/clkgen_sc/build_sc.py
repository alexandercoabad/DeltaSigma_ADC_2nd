"""Place the 86 sky130_fd_sc_hd cells of clkgen_sc_ref.spice in four abutting rows (rows 1 and 3 mirrored so that the power rails are shared), add tap and fill cells,
and write route/topdef_data.json for the tile router (route/top_route.py, a copy of layout/tile1v8/top_route.py with a topdef for this macro).
usage: python3 build_sc.py   (needs SKY130SC = skywater-pdk-libs-sky130_fd_sc_hd checkout, only for the first run: the 10 cell GDS files are copied into route/cells/)"""
import os, re, json, shutil, sys
import klayout.db as pya
HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.environ.get('SKY130SC', '/home/claude/skywater-pdk-libs-sky130_fd_sc_hd')
CELLH = 2720; NROW = 4; TAPSP = 26000     # cell height, rows, tap distance (nm)
POW = ('VGND', 'VNB', 'VPB', 'VPWR')
cdir = os.path.join(HERE, 'route', 'cells'); os.makedirs(cdir, exist_ok=True)
def sizeof(cell):
    t = cell.split('__')[1]; base = re.sub(r'_\d+$', '', t) if not t.startswith('dlygate') else t.rsplit('_', 1)[0]
    return base
def ensure(cell):
    """copy the library GDS (original and mirrored copy) into route/cells"""
    g = os.path.join(cdir, cell + '.gds')
    if not os.path.exists(g):
        base = cell.split('__')[1]; d = sizeof(cell)
        shutil.copy(os.path.join(SC, 'cells', d, f'{cell}.gds'), g)
        lef = open(os.path.join(SC, 'cells', d, f'{cell}.lef')).read()
        open(os.path.join(cdir, cell + '.size'), 'w').write(re.search(r'SIZE\s+([\d.]+)\s+BY', lef).group(1))
        l = pya.Layout(); l.read(g); t = l.top_cell(); m = pya.Layout(); m.dbu = l.dbu; mt = m.create_cell(t.name); mt.copy_tree(t)
        mt.transform(pya.Trans(0, True, 0, CELLH))
        m.write(os.path.join(cdir, cell + '_mx.gds'))
    return int(round(float(open(os.path.join(cdir, cell + '.size')).read()) * 1000))
# ---- netlist
ref = open(os.path.join(HERE, 'clkgen_sc_ref.spice')).read(); lib = open(os.path.join(HERE, 'sclib.spice')).read()
pins = {m.group(1): m.group(2).split() for m in re.finditer(r'^\.subckt (sky130_fd_sc_hd__\S+) (.*)$', lib, re.M | re.I)}
PORTS = re.search(r'^\.subckt clkgen_sc (.*)$', ref, re.M).group(1).split()
inst = []
for l in ref.splitlines():
    if l.startswith('X'):
        t = l.split(); cell = t[-1]; nets = t[1:-1]; pn = pins[cell]; assert len(pn) == len(nets), l
        inst.append((t[0][1:], cell, dict(zip(pn, nets))))
assert len(inst) == 86
# ---- placement: sequence of cells in netlist order (chains stay together), taps inserted, cut into NROW rows
widths = {c: ensure(c) for c in {c for _, c, _ in inst} | {'sky130_fd_sc_hd__tapvpwrvgnd_1', 'sky130_fd_sc_hd__fill_1', 'sky130_fd_sc_hd__fill_2', 'sky130_fd_sc_hd__fill_4'}}
GAP = int(os.environ.get('GAP', 1))      # fill_1 cells (0.46 um) after every logic cell: air for the via stacks of neighbouring pins
total = sum(widths[c] + GAP * 460 for _, c, _ in inst); target = total / NROW * 1.03
rows = [[] for _ in range(NROW)]; r = 0; x = 0; lastp = -10**9
def put(r, name, cell):
    global x
    rows[r].append((name, cell, x)); x += widths[cell]
for name, cell, _ in inst:
    if x + widths[cell] + GAP * 460 > target and r < NROW - 1: r += 1; x = 0; lastp = -10**9
    if x - lastp >= TAPSP or x == 0: put(r, f'tap_{r}_{x}', 'sky130_fd_sc_hd__tapvpwrvgnd_1'); lastp = x
    put(r, name, cell)
    for g in range(GAP): put(r, f'sp{g}_{name}', 'sky130_fd_sc_hd__fill_1')
    if cell.startswith('sky130_fd_sc_hd__dlygate') is False and False: pass
W = max(sum(widths[c] for _, c, _ in row) for row in rows)
for r, row in enumerate(rows):                        # end tap, then fill to the common width
    xe = sum(widths[c] for _, c, _ in row)
    x = xe; put(r, f'tap_{r}_end', 'sky130_fd_sc_hd__tapvpwrvgnd_1') if W - xe >= 460 else None
    xe = sum(widths[c] for _, c, _ in rows[r]); k = 0
    while xe < W:
        for f, w in (('fill_4', 1840), ('fill_2', 920), ('fill_1', 460)):
            if W - xe >= w: x = xe; put(r, f'fill_{r}_{k}', 'sky130_fd_sc_hd__' + f); k += 1; xe += w; break
        else: raise SystemExit('row width not a multiple of 0.46')
# the placed rows are re-packed contiguously: x was assigned while building; recompute from order to be safe
M = 3000                                              # margin (nm) of the routing frame around the macro (the router keeps 2 grid pitches inside)
M = 4200
fp = {}; types = {}
for r, row in enumerate(rows):
    xx = 0; seq = row if r % 2 == 0 else row[::-1]    # serpentine: odd rows run right to left (the netlist order continues from the right end)
    for name, cell, _ in (row if r % 2 == 0 else row[::-1]):
        cname = cell + ('_mx' if r % 2 else '')
        fp[name] = (cname, M + xx, M + r * CELLH); xx += widths[cell]; types[cname] = cell
    assert xx == W
WID = W; HEI = NROW * CELLH
# ---- ports -> pads on the top edge, ordered by x of their pins
pos = {n: (fp[n][1] + widths[types[fp[n][0]]] // 2) for n in fp}
nets = {}
for name, cell, conn in inst:
    for p, n in conn.items():
        if p in POW: continue
        nets.setdefault(n, []).append((name, p))
PAD = 1200; padx = {}
ordered = sorted([p for p in PORTS if p not in ('vdda', 'gnd')], key=lambda p: sum(pos[i] for i, _ in nets[p]) / len(nets[p]))
last = -10**9
for p in ordered:
    cx = sum(pos[i] for i, _ in nets[p]) / len(nets[p]); cx = max(cx, last + 3600, M + 1500); padx[p] = int(round(cx / 10) * 10); last = padx[p]
padx_max = max(padx.values()); WID_FR = max(M + WID + M, padx_max + 1500 + M)
PADY = M + HEI + 2600
DIEX = WID_FR; DIEY = M + HEI + 2600 + PAD + M
ports = {p: (padx[p] / 1000 - PAD / 2000, PADY / 1000 - PAD / 2000, padx[p] / 1000 + PAD / 2000, PADY / 1000 + PAD / 2000) for p in ordered}
NETS = {}
for n, lst in nets.items():
    if n in ports: NETS[n] = lst + [('TOP', n)]
    elif len(lst) >= 2: NETS[n] = lst
data = dict(DIE=[DIEX / 1000, DIEY / 1000], FLOORPLAN={k: [c, x / 1000, y / 1000] for k, (c, x, y) in fp.items()}, NETS=NETS, PORTS=ports, ORIGIN=[M / 1000, M / 1000], W=WID / 1000, H=HEI / 1000,
            TYPES=types, ROWS=[[n for n, _, _ in row] for row in rows])
json.dump(data, open(os.path.join(HERE, 'route', 'topdef_data.json'), 'w'), indent=0)
print('cells', len(fp), 'of which logic', len(inst), 'rows width um', W / 1000, 'height', HEI / 1000, 'die', DIEX / 1000, DIEY / 1000, 'nets routed', len(NETS), 'ports', list(ports))
