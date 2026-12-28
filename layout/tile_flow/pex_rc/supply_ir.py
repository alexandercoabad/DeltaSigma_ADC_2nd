"""Effective DC resistance from the supply stripe pin (rnode VAPWR / VGND) to the supply terminals (.tN) inside each block, from Magic extresist (tile_flat.res.ext, modulator only).
Terminals of a block are shorted together (current shared by all of them), so the number is the resistance the block's supply current sees.  Block boxes from the tile GDS instances.
IR drop = R_eff x block supply current (schematic currents: OTA 487, vcm 61, clock generator 51, comparator 6 uA).  usage (in the directory holding tile_flat.res.ext, see PIN_SUPPLY_R.md): python3 supply_ir.py"""
import re, collections, sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, scipy.sparse.csgraph as csg
import os, klayout.db as pya
HERE = os.path.dirname(os.path.abspath(__file__))
path = 'tile_flat.res.ext'; U = 0.2   # extresist coordinates: 1/200 um = 5 nm
xy = {}; edges = []
for ln in open(path):
    t = [a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', ln)]
    if not t: continue
    if t[0] == 'rnode': xy[t[1]] = (float(t[4]) / 200, float(t[5]) / 200)
    elif t[0] == 'resist': edges.append((t[1], t[2], float(t[3])))
ly = pya.Layout(); ly.read(os.path.join(HERE, '..', '..', '..', 'gds', 'tt_um_alexandercoabad_dsm_adc.gds')); top = ly.top_cell(); boxes = {}
for inst in top.each_inst():
    n = inst.cell.name; b = inst.bbox()
    if n.startswith(('ota_core', 'vcm_replica', 'clkgen', 'comp_compact', 'cap_array')): boxes[n.split('$')[0]] = (b.left/1000, b.bottom/1000, b.right/1000, b.top/1000)
CUR = {'ota_core': 487e-6, 'vcm_replica': 61e-6, 'clkgen': 51e-6, 'comp_compact': 6e-6}
for net, pin in (('VAPWR', 'VAPWR'), ('VGND', 'VGND')):
    nodes = sorted({a for a, b, r in edges if a.split('.')[0] == net} | {b for a, b, r in edges if b.split('.')[0] == net})
    idx = {n: i for i, n in enumerate(nodes)}
    if pin not in idx: print(net, 'pin node not in network'); continue
    rows, cols, vals = [], [], []
    for a, b, r in edges:
        if a in idx and b in idx and r > 0:
            g = 1/r; i, j = idx[a], idx[b]; rows += [i, j, i, j]; cols += [i, j, j, i]; vals += [g, g, -g, -g]
    G = sp.csr_matrix((vals, (rows, cols)), shape=(len(nodes),)*2); n = len(nodes)
    ncomp, lab = csg.connected_components(abs(G), directed=False); inpin = lab == lab[idx[pin]]
    print(f'{net}: {n} nodes in {ncomp} components ({int(inpin.sum())} connected to the pin node); pin node at x={xy[pin][0]:.1f} y={xy[pin][1]:.1f} um')
    for name, (x0, y0, x1, y1) in boxes.items():
        T0 = [k for k in nodes if re.search(r'\.t\d+$', k) and k in xy and x0 <= xy[k][0] <= x1 and y0 <= xy[k][1] <= y1]
        T = [k for k in T0 if inpin[idx[k]]]
        if not T: print(f'  {name:14s} no {net} terminals inside the block box' + (f' ({len(T0)} not connected to the pin)' if T0 else '')); continue
        # unit current injected at the pin, extracted equally from the block terminals; ground the pin: R_eff = mean potential drop
        b = np.zeros(n); b[idx[pin]] = 1.0
        for k in T: b[idx[k]] -= 1.0/len(T)
        Gm = G; keep = [i for i in range(n) if i != idx[pin] and inpin[i]]
        v = np.zeros(n); v[keep] = sla.spsolve(Gm[keep][:, keep].tocsc(), b[keep])      # pin grounded; the block sinks 1 A, so the terminals sit at -R_eff
        Reff = float(np.mean([-v[idx[k]] for k in T])); I = CUR.get(name, 0)
        print(f'  {name:14s} {len(T):3d}/{len(T0)} terminals connected  R_eff pin->block {Reff:8.1f} ohm   x {I*1e6:5.0f} uA = {Reff*I*1e3:6.1f} mV')
