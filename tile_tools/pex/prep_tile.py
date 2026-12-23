"""Analog part of the 1x2 tile for parasitic extraction: copy of ../tile.gds without the hardened decimator macro (digital part and clock generator),
all labels replaced by one label per net (names of the netlist in ../topdef.py), placed on a metal shape of a block pin of that net.
Run:  klayout -zz -r prep_tile.py     (writes tile_analog.gds, tile_analog_labels.json)"""
import pya, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
stub = os.path.join(H, '..', '..', 'blocks18', 'tt_um_cic2_decimator_crop.gds')
if not os.path.exists(stub):      # only the bounding box of the macro is needed here (topdef computes the floorplan origins from it); the real crop is made by sync_blocks.sh
    _l = pya.Layout(); _l.dbu = 0.001; _c = _l.create_cell('tt_um_cic2_decimator'); _c.shapes(_l.layer(235, 4)).insert(pya.Box(0, -240, 161000, 87040)); _l.write(stub); print('stub written', stub)
import topdef as T, top_geom as G
ly = pya.Layout(); ly.read(os.path.join(H, '..', 'tile.gds')); top = ly.top_cell()
# 1. drop the macro instances
mac = [c for c in ly.each_cell() if c.name.startswith('tt_um_cic2_decimator')]
for ins in list(top.each_inst()):
    if ins.cell.name.startswith('tt_um_cic2_decimator'): ins.delete()
# 2. delete every text (labels) in every cell
n = 0
for c in ly.each_cell():
    for li in ly.layer_indexes():
        for s in list(c.shapes(li).each()):
            if s.is_text(): s.delete(); n += 1
print('texts removed', n)
# 3. one label per net
gl, gtop, inst, bbox = G.load_top(); shapes = G.pin_shapes(gl, gtop, inst, bbox)
rename = {'vdd': 'vdda'}; labs = {}
for net, pins in T.NETS.items():
    for (i, p) in pins:
        if i in ('TOP', 'xdec') or (i, p) not in shapes: continue
        L, poly = shapes[(i, p)][0]
        b = poly.bbox(); cand = [b.center()] + [pya.Point(b.left + 1, b.bottom + 1)]
        pt = next((q for q in cand if poly.inside(q)), None)
        if pt is None:
            for q in pya.Region(poly).sized(-60).each():
                pt = next(q.each_point_hull()); break
        if pt is None: continue
        labs[rename.get(net, net)] = (L, pt.x, pt.y, i, p); break
for name, (L, x, y, i, p) in labs.items():
    li = ly.layer(G.LAYERNUM[L], 5); top.shapes(li).insert(pya.Text(name, x, y))
    print('%-6s %-5s (%.2f, %.2f) at %s.%s' % (name, L, x / 1e3, y / 1e3, i, p))
ly.write(os.path.join(H, 'tile_analog.gds')); json.dump({k: v[:3] for k, v in labs.items()}, open(os.path.join(H, 'tile_analog_labels.json'), 'w'))
