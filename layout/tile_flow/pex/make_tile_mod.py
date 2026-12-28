"""tile_mod.gds = the tile GDS with the decimator macro and both level shifters removed (only the modulator and its routing remain). usage: klayout -b -r make_tile_mod.py -rd src=../../../gds/tt_um_alexandercoabad_dsm_adc.gds -rd dst=tile_mod.gds"""
import pya
l = pya.Layout(); l.read(src); t = l.top_cell(); n = 0
cells = {c.name: c.cell_index() for c in l.each_cell()}
drop = {cells[k] for k in cells if k == 'tt_um_cic2_decimator' or k.startswith('levelshift')}
for inst in list(t.each_inst()):
    if inst.cell_index in drop: t.erase(inst); n += 1
l.write(dst); print('erased', n, 'instances')
