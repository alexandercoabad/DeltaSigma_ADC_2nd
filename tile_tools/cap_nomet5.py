"""Cap array for the tile: the Tiny Tapeout analog template forbids met5, so the two met5 stripes (cs_b, cs_t) and their via4 are removed and their pin labels move
to the met4 pads in the row gap (y = 13.5 um), the same change as the 3.3 V tile (layout/blocks/cap_array.gds).  usage: python3 cap_nomet5.py in.gds out.gds"""
import sys, klayout.db as pya
l = pya.Layout(); l.read(sys.argv[1]); t = l.top_cell()
for lay in ((72, 20), (71, 44)):
    i = l.find_layer(*lay)
    if i is not None: t.shapes(i).clear()
i5 = l.find_layer(72, 5); i4 = l.layer(71, 5)
for s in list(t.shapes(i5).each()):
    if s.is_text() and s.text.string in ('cs_b', 'cs_t'):
        x = s.text.trans.disp.x; t.shapes(i4).insert(pya.Text(s.text.string, pya.Trans(x, 13500))); t.shapes(i5).erase(s)
l.write(sys.argv[2])
