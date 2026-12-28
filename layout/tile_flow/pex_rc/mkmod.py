import pya
l=pya.Layout(); l.read('/home/claude/cc/dsm_adc/gds/tt_um_alexandercoabad_dsm_adc.gds'); t=l.top_cell()
for inst in list(t.each_inst()):
    n=l.cell(inst.cell_index).name
    if n.startswith('tt_um_cic2_decimator') or n.startswith('levelshift'): print('erase',n); t.erase(inst)
l.write('/home/claude/rc/tile_mod.gds')
# port boxes for q, qb, g, t, b
import sys; sys.path.insert(0,'/home/claude/cc/dsm_adc/layout/tile2x2')
import top_geom as G, topdef as T
ly,top,inst,bbox=G.load_top(); ps=G.pin_shapes(ly,top,inst,bbox)
for k in (('xdp','en'),('xdn','en'),('xota','g'),('xst1','b'),('xsin','b')):
    for ln,poly in ps[k]: print(k,ln,poly.bbox())
